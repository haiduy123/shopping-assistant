"""Shared state: session store, tool cache, quota (services/rag/agent/sessions.py) and a stateless agent graph.

No GPU. The Redis tests run only when a Redis server answers (REDIS_URL or localhost:6379); the agent test needs
langgraph + langchain_core (installed in the API environment) and uses a fake chat model.
"""
import asyncio
import os
import uuid

import pytest

from services.rag.agent.sessions import RateLimiter, SessionStore, ToolCache, _MemoryKV, _RedisKV


def run(coro):
    return asyncio.run(coro)


def test_quota_blocks_after_the_limit_and_resets_with_the_window():
    async def go():
        q = RateLimiter(_MemoryKV(), limit=3, window_s=1)
        got = [(await q.hit("s:a"))[0] for _ in range(4)]
        other = (await q.hit("s:b"))[0]                      # another session has its own count
        await asyncio.sleep(1.1)
        return got, other, (await q.hit("s:a"))[0]
    got, other, after = run(go())
    assert got == [True, True, True, False] and other and after
    assert run(RateLimiter(_MemoryKV(), limit=0).hit("x"))[0]          # 0 = quota off


def test_tool_cache_keeps_results_not_errors():
    async def go():
        c = ToolCache(_MemoryKV(), ttl_s={"calculate_price_quote": 60})
        args = {"product_id": "B0X", "destination_hub": "HN_HUB", "quantity": 1, "promo_code": None}
        await c.set("calculate_price_quote", args, {"total": 12.5})
        await c.set("calculate_price_quote", {**args, "quantity": 2}, {"error": "not_found"})
        await c.set("get_order_status", {"order_id": "ORD1"}, {"status": "shipped"})   # no TTL: not cached
        return (await c.get("calculate_price_quote", dict(reversed(list(args.items())))),   # key order ignored
                await c.get("calculate_price_quote", {**args, "quantity": 2}),
                await c.get("get_order_status", {"order_id": "ORD1"}))
    assert run(go()) == ({"total": 12.5}, None, None)


def test_session_round_trip_keeps_messages_and_dialogue():
    pytest.importorskip("langchain_core")
    from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

    async def go():
        s = SessionStore(_MemoryKV(), max_messages=4)
        msgs = [HumanMessage(content="hi"), AIMessage(content="hello"),
                HumanMessage(content="price?"),
                AIMessage(content="", tool_calls=[{"name": "calculate_price_quote", "args": {"product_id": "B0X"},
                                                   "id": "call_1"}]),
                ToolMessage(content='{"total": 1}', tool_call_id="call_1", name="calculate_price_quote"),
                AIMessage(content="Total: $1.00")]
        await s.save("s1", msgs, {"city": "HN_HUB"})
        return await s.load("s1"), await s.load("unknown")
    loaded, empty = run(go())
    types = [m.type for m in loaded["messages"]]
    assert types == ["human", "ai", "tool", "ai"]                     # the last 4 messages
    assert loaded["messages"][1].tool_calls[0]["id"] == "call_1"
    assert loaded["dialogue"] == {"city": "HN_HUB"} and empty == {"messages": [], "dialogue": {}}


def test_stateless_graph_conversation_survives_a_new_worker():
    pytest.importorskip("langgraph")
    from langchain_core.language_models.fake_chat_models import GenericFakeChatModel
    from langchain_core.messages import AIMessage

    from services.rag.agent.agent_executor import RAGAgentExecutor
    from services.rag.agent.dialogue import DialogueState, Plan

    store = SessionStore(_MemoryKV())

    async def go():
        a = RAGAgentExecutor(llm=GenericFakeChatModel(messages=iter([AIMessage(content="first answer")])),
                             sessions=store)
        r1 = await a.run_turn("hello there", [], "s1", Plan(intents=["product_info"]), DialogueState(city="HN_HUB"))
        b = RAGAgentExecutor(llm=GenericFakeChatModel(messages=iter([AIMessage(content="second answer")])),
                             sessions=store)                           # another worker / after a restart
        dialogue = await b.get_dialogue("s1")
        turns = await b.recent_turns("s1")
        r2 = await b.run_turn("and then?", [], "s1", Plan(intents=["product_info"]), dialogue)
        plan = Plan(intents=["product_info"])
        plan.reply = "Which one do you mean?"
        await b.run_turn("the blender", [], "s1", plan, dialogue)
        return r1, r2, dialogue, turns, await store.load("s1")
    r1, r2, dialogue, turns, saved = run(go())
    assert r1.answer == "first answer" and r2.answer == "second answer"
    assert dialogue.city == "HN_HUB" and "hello there" in turns and "first answer" in turns
    assert [m.content for m in saved["messages"]] == ["hello there", "first answer", "and then?", "second answer",
                                                     "the blender", "Which one do you mean?"]


@pytest.mark.integration
def test_redis_shared_by_two_clients():
    redis = pytest.importorskip("redis.asyncio")
    url = os.getenv("REDIS_URL", "redis://localhost:6379/0")

    async def go():
        c1, c2 = redis.from_url(url, decode_responses=True), redis.from_url(url, decode_responses=True)
        try:
            await c1.ping()
        except Exception:
            pytest.skip(f"no Redis at {url}")
        key = f"test-{uuid.uuid4().hex[:8]}"
        q1, q2 = RateLimiter(_RedisKV(c1), limit=3), RateLimiter(_RedisKV(c2), limit=3)
        hits = [(await q.hit(key))[0] for q in (q1, q2, q1, q2)]        # two "workers", one count
        s1, s2 = SessionStore(_RedisKV(c1), ttl_s=60), SessionStore(_RedisKV(c2), ttl_s=60)
        await s1.save(key, [], {"city": "DN_HUB"})
        loaded = await s2.load(key)
        ttl = await c1.ttl("sess:" + key)
        await c1.delete("sess:" + key, "quota:" + key)
        await c1.aclose()
        await c2.aclose()
        return hits, loaded, ttl
    hits, loaded, ttl = run(go())
    assert hits == [True, True, True, False]
    assert loaded["dialogue"] == {"city": "DN_HUB"} and 0 < ttl <= 60
