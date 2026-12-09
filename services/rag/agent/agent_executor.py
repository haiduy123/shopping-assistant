from __future__ import annotations

import asyncio
import json
import re
import sys
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path
from typing import Annotated, Any, AsyncIterator, TypedDict

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, AnyMessage, HumanMessage, SystemMessage, ToolMessage
from langchain_core.tools import BaseTool, StructuredTool
from langgraph.errors import GraphRecursionError
from langgraph.graph import END, START, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from loguru import logger
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[3]  # services/rag/agent/agent_executor.py -> project root
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from services.core.config import settings  
from services.rag.agent.dialogue import DialogueState, Plan  
from services.rag.agent.guardrails import answer_policy, money_amounts, ungrounded_amounts  
from services.rag.agent.prompts import SYSTEM_PROMPT, format_contexts  
from services.rag.agent.replies import fact_reply, facts_only  
from services.rag.agent.sessions import SessionStore, ToolCache, _MemoryKV  
from services.rag.agent.tools import acts_for_customer, run_tool  
from services.rag.integrations.erp_client import MockERPClient

STEP_LIMIT_MESSAGE = "Sorry, I couldn't complete that request. Could you ask about one product at a time?"


class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]
    contexts: list[dict[str, Any]]                         # replaced every turn: PRODUCTS for the prompt
    focus: str                                             # replaced every turn: what this turn is about
    allowed_tools: list[str]                               # replaced every turn: tools the LLM may call itself
    dialogue: dict[str, Any]                               # replaced every turn: DialogueState (see dialogue.py)


class SearchProductsInput(BaseModel):
    query: str = Field(..., description="What the customer is looking for, in their words")
    max_price: float | None = Field(None, description="Maximum price in USD, if the customer gave a budget")
    min_price: float | None = Field(None, description="Minimum price in USD")
    brand: str | None = Field(None, description="Exact brand name, only if the customer named one")


@dataclass
class AgentResult:
    answer: str
    tools: list[dict[str, Any]] = field(default_factory=list)
    ungrounded_amounts: list[float] = field(default_factory=list)
    policy_flags: list[str] = field(default_factory=list)   # output policy hits (link, payment data, order claim)
    llm_calls: int = 0
    latency_ms: int = 0


def build_local_llm() -> BaseChatModel:
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(model=settings.LLM_MODEL, base_url=settings.LLM_BASE_URL, api_key=settings.LLM_API_KEY,
                      temperature=settings.LLM_TEMPERATURE, max_tokens=settings.LLM_MAX_TOKENS,
                      timeout=settings.LLM_TIMEOUT_S, max_retries=1)


def _trim_history(messages: list[AnyMessage]) -> list[AnyMessage]:
    trimmed = messages[-settings.MAX_HISTORY_MESSAGES:]
    while trimmed and isinstance(trimmed[0], ToolMessage):
        trimmed = trimmed[1:]
    return trimmed

_SENTENCE = re.compile(r"[^\n.!?]*(?:\$\s?\d[\d,]*(?:\.\d+)?)[^\n]*?(?:[.!?](?=\s|$)|\n|$)")


POLICY_FALLBACK = "Sorry, I can't help with that here. Ask me about our products, prices, stock or your order."


def strip_ungrounded(answer: str, amounts: list[float]) -> str:
    """Remove sentences with a money amount no tool or product gave. A wrong price is worse than no price."""
    if not amounts:
        return answer

    def bad(sentence: str) -> bool:
        return any(round(a, 2) in amounts for a in money_amounts(sentence))

    kept = _SENTENCE.sub(lambda m: "" if bad(m.group(0)) else m.group(0), answer)
    kept = re.sub(r"\n{3,}", "\n\n", kept).strip()
    offer = "I can check the exact price for you: just ask."
    return f"{kept}\n\n{offer}" if kept else offer


def _answer_note(messages: list[AnyMessage]) -> SystemMessage:
    """Placed right before the model writes its answer (not saved): the question + each tool's summary sentence,
    so a small model answers every part and copies the numbers instead of interpreting raw JSON."""
    start = max(i for i, m in enumerate(messages) if isinstance(m, HumanMessage))
    facts = []
    for m in messages[start + 1:]:
        if isinstance(m, ToolMessage):
            try:
                data = json.loads(str(m.content))
                facts.append(f"- {data.get('title', '')}: {data.get('summary') or data.get('message') or m.content}")
            except (ValueError, AttributeError):  # not JSON, or a list (search_products)
                facts.append(f"- {str(m.content)[:300]}")
    return SystemMessage(content=(
        f'Now answer the customer\'s message: "{messages[start].content}"\n'
        "Answer EVERY part of it. Product details come from PRODUCTS. Prices, stock and orders come only from "
        "these tool results (copy the numbers exactly):\n" + "\n".join(facts)))


def _discussed_text(dialogue: DialogueState) -> str:
    return "\n".join(f"- ASIN {d['asin']} | {d['title'][:80]}" for d in dialogue.discussed) or "(none)"


class RAGAgentExecutor:
    """The LangGraph graph is stateless: each turn loads the session (messages + DialogueState) from the
    SessionStore, runs, and saves it back. With Redis, any API worker can serve any turn of any conversation."""

    def __init__(self, retriever: Any | None = None, llm: BaseChatModel | None = None,
                 erp: MockERPClient | None = None, sessions: SessionStore | None = None,
                 cache: ToolCache | None = None):
        self.erp = erp
        self.tools: list[BaseTool] = [self._search_tool(retriever)] if retriever is not None else []
        self.llm = llm or build_local_llm()
        self._bound: dict[tuple[str, ...], Any] = {}  # cache: allowed tool names -> model with only those tools
        self.sessions = sessions or SessionStore(_MemoryKV())
        self.cache = cache                             # None: every tool call goes to the ERP
        self.app = self._build_graph()

    # ---------------------------------------------------------------- graph
    @staticmethod
    def _search_tool(retriever: Any) -> BaseTool:
        from services.rag.retrieval.retriever import SearchFilters

        async def _search(query: str, max_price: float | None = None, min_price: float | None = None,
                          brand: str | None = None) -> str:
            hits = await retriever.asearch(query, top_k=5, filters=SearchFilters(
                brand=brand, max_price=max_price, min_price=min_price))
            return json.dumps([{k: h.get(k) for k in ("asin", "title", "price")} for h in hits], ensure_ascii=False)

        return StructuredTool.from_function(
            coroutine=_search, name="search_products", args_schema=SearchProductsInput,
            description="Search the catalog when the product is not in PRODUCTS, optionally with a price range or brand.")

    def _build_graph(self):
        g = StateGraph(AgentState)
        g.add_node("agent", self._call_model)
        g.add_edge(START, "agent")
        if self.tools:
            g.add_node("tools", ToolNode(self.tools, handle_tool_errors=True))
            g.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
            g.add_edge("tools", "agent")
        else:
            g.add_edge("agent", END)
        return g.compile()                              # no checkpointer: state lives in self.sessions

    def _llm_for(self, allowed: list[str]):
        """The model with only the allowed tools; [] -> no tools, so it cannot call one."""
        key = tuple(sorted(set(allowed)))
        if not key:
            return self.llm
        if key not in self._bound:
            self._bound[key] = self.llm.bind_tools([t for t in self.tools if t.name in key])
        return self._bound[key]

    async def _call_model(self, state: AgentState) -> dict[str, Any]:
        dialogue = DialogueState.from_dict(state.get("dialogue"))
        system = SystemMessage(content=SYSTEM_PROMPT.format(
            context=format_contexts(state.get("contexts", [])), discussed=_discussed_text(dialogue),
            focus=state.get("focus") or "(none)"))
        messages = [system, *_trim_history(state["messages"])]
        if isinstance(state["messages"][-1], ToolMessage):
            # tool results are in: write the answer now, with the question and the facts restated, no more tools
            messages.append(_answer_note(state["messages"]))
            llm = self.llm
        else:
            llm = self._llm_for(state.get("allowed_tools") or [])
        response = await llm.ainvoke(messages)
        for tc in getattr(response, "tool_calls", None) or []:
            logger.info(f"[agent] model tool call {tc['name']}({tc['args']})")
        return {"messages": [response]}

    # ---------------------------------------------------------------- helpers
    @staticmethod
    def _config() -> dict[str, Any]:
        return {"recursion_limit": settings.AGENT_MAX_STEPS * 2 + 1}

    async def _values(self, session_id: str | None) -> dict[str, Any]:
        return await self.sessions.load(session_id)

    async def get_dialogue(self, session_id: str | None) -> DialogueState:
        return DialogueState.from_dict((await self._values(session_id)).get("dialogue"))

    async def recent_turns(self, session_id: str | None, n: int = 4) -> str:
        """Last n customer/assistant texts, for the NLU (tool messages skipped)."""
        msgs = [m for m in (await self._values(session_id)).get("messages", [])
                if isinstance(m, HumanMessage) or (isinstance(m, AIMessage) and m.content)]
        return " | ".join(f"{'Customer' if isinstance(m, HumanMessage) else 'Assistant'}: "
                          f"{' '.join(str(m.content).split())[:160]}" for m in msgs[-n:])

    async def _run_tools(self, calls: list[dict[str, Any]], customer_id: str | None = None) -> list[AnyMessage]:
        if not calls:
            return []
        calls = [{"name": c["name"], "args": c["args"], "id": f"call_{uuid.uuid4().hex[:12]}"} for c in calls]
        results = await asyncio.gather(*(self._tool(c["name"], c["args"], customer_id) for c in calls),
                                       return_exceptions=True)
        msgs: list[AnyMessage] = [AIMessage(content="", tool_calls=calls)]
        for c, r in zip(calls, results, strict=True):
            if isinstance(r, Exception):
                logger.opt(exception=r).error(f"[tools] {c['name']} failed")
                r = {"error": "tool_failed", "message": "This information is temporarily unavailable."}
            logger.info(f"[tools] {c['name']}({c['args']}) -> {str(r.get('summary') or r)[:160]}")
            msgs.append(ToolMessage(content=json.dumps(r, ensure_ascii=False), tool_call_id=c["id"], name=c["name"]))
        return msgs

    async def _tool(self, name: str, args: dict[str, Any], customer_id: str | None = None) -> dict[str, Any]:
        # a tool that acts for the customer is cached PER customer: one customer's order must never be served
        # from the cache to another (the args alone, an order ID, are the same for both)
        key = {**args, "_customer": customer_id} if acts_for_customer(name) else args
        if self.cache is not None:
            hit = await self.cache.get(name, key)
            if hit is not None:
                return hit
        result = await run_tool(name, args, erp=self.erp, customer_id=customer_id)
        if self.cache is not None and "error" not in result:
            await self.cache.set(name, key, result)
        return result

    @staticmethod
    def _summarize(new_messages: list[AnyMessage], contexts: list[dict[str, Any]]) -> AgentResult:
        tool_out = {m.tool_call_id: m.content for m in new_messages if isinstance(m, ToolMessage)}
        tools = []
        for m in new_messages:
            if isinstance(m, AIMessage):
                for tc in m.tool_calls:
                    raw = tool_out.get(tc["id"])
                    try:
                        result = json.loads(raw) if isinstance(raw, str) else raw
                    except json.JSONDecodeError:
                        result = raw
                    tools.append({"name": tc["name"], "args": tc["args"], "result": result})
        ais = [m for m in new_messages if isinstance(m, AIMessage) and not m.tool_calls]
        llm_calls = sum(1 for m in new_messages if isinstance(m, AIMessage) and m.response_metadata)
        answer = ais[-1].content if ais and isinstance(ais[-1].content, str) else ""
        # money is grounded by the tools and the ERP list price only: a price written in a seller's listing text
        # ("now $4.99!") is not a source, or an injected price would pass the check
        prices = [f"list price {c['price']}" for c in contexts if isinstance(c.get("price"), (int, float))]
        sources = [str(v) for v in tool_out.values()] + prices
        ungrounded = ungrounded_amounts(answer, sources)
        if ungrounded:
            logger.warning(f"[guardrail] removed ungrounded amounts {ungrounded} from the answer")
            answer = strip_ungrounded(answer, ungrounded)
        policy: list[str] = []
        if llm_calls:                                   # answers written by code are trusted text
            answer, policy = answer_policy(answer)
            if policy:
                logger.warning(f"[guardrail] removed sentences of the answer: {policy}")
                answer = answer or POLICY_FALLBACK
        return AgentResult(answer=answer, tools=tools, llm_calls=llm_calls, ungrounded_amounts=ungrounded,
                           policy_flags=policy)

    async def _prepare_turn(self, query: str, contexts: list[dict[str, Any]], session_id: str | None,
                            plan: Plan, dialogue: DialogueState,
                            customer_id: str | None = None) -> tuple[dict[str, Any], dict[str, Any], int]:
        history = (await self._values(session_id))["messages"]
        pre = await self._run_tools(plan.tool_calls, customer_id)
        inputs = {"messages": [*history, HumanMessage(content=query), *pre], "contexts": contexts,
                  "focus": plan.focus, "allowed_tools": plan.allowed_tools, "dialogue": dialogue.to_dict()}
        return self._config(), inputs, len(history)

    async def _save_turn(self, session_id: str | None, new: list[AnyMessage], dialogue: DialogueState) -> None:
        """Append this turn's messages to the session (read again: another worker may have saved meanwhile)."""
        if session_id:
            history = (await self._values(session_id))["messages"]
            await self.sessions.save(session_id, [*history, *new], dialogue.to_dict())

    async def _reply_by_code(self, query: str, session_id: str | None, plan: Plan, dialogue: DialogueState) -> None:
        """Save a turn answered by code (clarifying question, missing info) without calling the LLM."""
        await self._save_turn(session_id, [HumanMessage(content=query), AIMessage(content=plan.reply)], dialogue)

    async def _answer_facts_by_code(self, query: str, contexts: list[dict[str, Any]], session_id: str | None,
                                    plan: Plan, dialogue: DialogueState,
                                    customer_id: str | None = None) -> AgentResult:
        """Price / stock / order turn: run the tools and write the answer from their results (no LLM call).
        Saved like a normal turn (question, tool calls, tool results, answer), so the next turn's history and
        the LLM see the same conversation as if the model had answered."""
        pre = await self._run_tools(plan.tool_calls, customer_id)
        results = []
        for m in pre:
            if isinstance(m, ToolMessage):
                try:
                    results.append((m.name, json.loads(str(m.content))))
                except ValueError:
                    results.append((m.name, None))
        answer = AIMessage(content=fact_reply(results))
        new = [HumanMessage(content=query), *pre, answer]
        await self._save_turn(session_id, new, dialogue)
        return self._summarize(new, contexts)                       # llm_calls = 0 (no response_metadata)

    # ---------------------------------------------------------------- public API
    async def run_turn(self, query: str, contexts: list[dict[str, Any]], session_id: str | None,
                       plan: Plan, dialogue: DialogueState, customer_id: str | None = None) -> AgentResult:
        t0 = time.perf_counter()
        if plan.reply is not None:
            await self._reply_by_code(query, session_id, plan, dialogue)
            return AgentResult(answer=plan.reply, latency_ms=int((time.perf_counter() - t0) * 1000))
        if facts_only(plan.intents, plan.tool_calls, plan.asked_features):
            result = await self._answer_facts_by_code(query, contexts, session_id, plan, dialogue, customer_id)
            result.latency_ms = int((time.perf_counter() - t0) * 1000)
            return result
        config, inputs, n_before = await self._prepare_turn(query, contexts, session_id, plan, dialogue,
                                                            customer_id)
        try:
            final = await self.app.ainvoke(inputs, config)
        except GraphRecursionError:
            logger.warning("agent hit the step limit")
            return AgentResult(answer=STEP_LIMIT_MESSAGE, latency_ms=int((time.perf_counter() - t0) * 1000))
        new = final["messages"][n_before:]
        await self._save_turn(session_id, new, dialogue)
        result = self._summarize(new, contexts)
        result.latency_ms = int((time.perf_counter() - t0) * 1000)
        return result

    async def stream_turn(self, query: str, contexts: list[dict[str, Any]], session_id: str | None,
                          plan: Plan, dialogue: DialogueState,
                          customer_id: str | None = None) -> AsyncIterator[dict[str, Any]]:
        """Yields {"type": "token" | "tool_start" | "tool_end" | "done", ...} events for SSE."""
        t0 = time.perf_counter()
        if plan.reply is not None:
            await self._reply_by_code(query, session_id, plan, dialogue)
            yield {"type": "token", "content": plan.reply}
            yield {"type": "done", "answer": plan.reply, "tools": [], "ungrounded_amounts": [],
                   "latency_ms": int((time.perf_counter() - t0) * 1000)}
            return
        for c in plan.tool_calls:
            yield {"type": "tool_start", "name": c["name"], "args": c["args"]}
        if facts_only(plan.intents, plan.tool_calls, plan.asked_features):
            result = await self._answer_facts_by_code(query, contexts, session_id, plan, dialogue, customer_id)
            for c in plan.tool_calls:
                yield {"type": "tool_end", "name": c["name"]}
            yield {"type": "token", "content": result.answer}
            yield {"type": "done", "answer": result.answer, "tools": result.tools,
                   "ungrounded_amounts": result.ungrounded_amounts,
                   "latency_ms": int((time.perf_counter() - t0) * 1000)}
            return
        config, inputs, n_before = await self._prepare_turn(query, contexts, session_id, plan, dialogue,
                                                            customer_id)
        for c in plan.tool_calls:
            yield {"type": "tool_end", "name": c["name"]}
        final: dict[str, Any] | None = None
        try:
            async for ev in self.app.astream_events(inputs, config, version="v2"):
                kind = ev["event"]
                if kind == "on_chain_end" and not ev.get("parent_ids"):     # the graph itself finished
                    output = ev["data"].get("output")
                    if isinstance(output, dict) and "messages" in output:
                        final = output
                elif kind == "on_chat_model_stream":
                    text = ev["data"]["chunk"].content
                    if isinstance(text, str) and text:
                        yield {"type": "token", "content": text}
                elif kind == "on_tool_start":
                    yield {"type": "tool_start", "name": ev["name"], "args": ev["data"].get("input")}
                elif kind == "on_tool_end":
                    yield {"type": "tool_end", "name": ev["name"]}
        except GraphRecursionError:
            yield {"type": "done", "answer": STEP_LIMIT_MESSAGE, "tools": [], "ungrounded_amounts": [],
                   "latency_ms": int((time.perf_counter() - t0) * 1000)}
            return
        if final is None:                                   # no final state event: stop without saving
            logger.error("[stream] the graph ended without a final state")
            yield {"type": "done", "answer": STEP_LIMIT_MESSAGE, "tools": [], "ungrounded_amounts": [],
                   "latency_ms": int((time.perf_counter() - t0) * 1000)}
            return
        new = final["messages"][n_before:]
        await self._save_turn(session_id, new, dialogue)
        result = self._summarize(new, contexts)
        yield {"type": "done", "answer": result.answer, "tools": result.tools,
               "ungrounded_amounts": result.ungrounded_amounts,
               "latency_ms": int((time.perf_counter() - t0) * 1000)}
