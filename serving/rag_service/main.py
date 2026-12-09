from __future__ import annotations

import asyncio
import contextlib
import json
import os
import sys
import time
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import httpx
from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import PlainTextResponse, StreamingResponse
from loguru import logger
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, generate_latest
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[2]  # serving/rag_service/main.py -> project root
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from services.core.config import settings  # noqa: E402
from services.rag.admission import Admission, Overloaded  # noqa: E402
from services.rag.agent.dialogue import Plan, browse_reply, finalize, resolve  # noqa: E402
from services.rag.agent.features import (EmbeddingFeatureMatcher, LiteralFeatureMatcher,  # noqa: E402
                                         count_hits, feature_report)
from services.rag.retrieval.retriever import RetrievalError, SearchFilters, retrieval_config  # noqa: E402

REQUESTS = Counter("chat_requests_total", "Chat requests", ["endpoint", "status"])
LATENCY = Histogram("chat_stage_seconds", "Latency per stage", ["stage"],
                    buckets=(0.01, 0.05, 0.1, 0.25, 0.5, 1, 2, 4, 8, 16, 32))
TOOL_CALLS = Counter("agent_tool_calls_total", "Tool calls", ["tool"])
UNGROUNDED = Counter("agent_ungrounded_answers_total", "Answers with money amounts not found in tool results/context")
INTENTS = Counter("nlu_intents_total", "Messages per NLU intent", ["intent"])
CODE_REPLIES = Counter("code_replies_total", "Turns answered by code without the LLM (clarifications, missing info)")
HANDOFFS = Counter("handoffs_total", "Conversations passed to human support")
RATE_LIMITED = Counter("chat_rate_limited_total", "Requests refused by the quota (HTTP 429)")
OVERLOADED = Counter("chat_overloaded_total", "Turns refused after waiting for a free slot (HTTP 503)")
QUEUE_WAIT = Histogram("chat_queue_wait_seconds", "Time a turn waited for a free slot",
                       buckets=(0.001, 0.01, 0.1, 0.5, 1, 2, 5, 10, 20))

REDIS_URL = os.getenv("REDIS_URL")                                   # e.g. redis://localhost:6379/0
REDIS_REQUIRED = os.getenv("REDIS_REQUIRED", "0") == "1"            # 1: refuse to start without Redis
RATE_LIMIT_PER_MIN = int(os.getenv("RATE_LIMIT_PER_MIN", "30"))     # per session (or client IP); 0 = off
SESSION_TTL_S = int(os.getenv("SESSION_TTL_S", str(24 * 3600)))
MAX_CONCURRENT_TURNS = int(os.getenv("MAX_CONCURRENT_TURNS", "4"))   # 0 = no limit; choose it with load_test.py
QUEUE_TIMEOUT_S = float(os.getenv("QUEUE_TIMEOUT_S", "10"))
NLU_MODEL = os.getenv("NLU_MODEL", settings.LLM_MODEL)  # e.g. a LoRA adapter name served by the same vLLM
FEATURE_MATCH_MIN = float(os.getenv("FEATURE_MATCH_MIN", "0.6"))  # calibrate: scripts/check_features.py
# The signed-in customer, for tools that act for the customer (order status). This demo has no login: the header is
# trusted as if an auth gateway in front of the API had verified the user (e.g. a JWT) and set it, removing any
# value the client sent. Without the gateway, anyone could claim any customer ID, so do NOT expose it directly.
CUSTOMER_HEADER = os.getenv("CUSTOMER_HEADER", "x-customer-id")

state: dict[str, Any] = {}
admission = Admission(MAX_CONCURRENT_TURNS, QUEUE_TIMEOUT_S)
Gauge("chat_turns_running", "Turns being processed").set_function(lambda: admission.running)
Gauge("chat_turns_waiting", "Turns waiting for a free slot").set_function(lambda: admission.waiting)


async def _erp_prices(asins: list[str]) -> dict[str, float]:
    """List prices for comparisons like 'the cheaper one' (dialogue.resolve)."""
    from services.rag.integrations.erp_client import NotFoundError, get_erp_client
    erp, out = get_erp_client(), {}
    for asin in asins:
        with contextlib.suppress(NotFoundError):
            out[asin] = (await erp.get_product(asin))["list_price_usd"]
    return out


def _feature_matcher(retriever: Any):
    """Feature checks by meaning with the retrieval embedder (already loaded: no extra memory); words if unavailable."""
    encoder = getattr(retriever, "encoder", None)
    if encoder is None:
        logger.warning("No embedder for feature matching: falling back to literal word matching")
        return LiteralFeatureMatcher()
    return EmbeddingFeatureMatcher(encoder, threshold=FEATURE_MATCH_MIN)


@asynccontextmanager
async def lifespan(app: FastAPI):
    from services.rag.agent import catalog
    from services.rag.agent.agent_executor import RAGAgentExecutor
    from services.rag.agent.nlu import NLU
    from services.rag.agent.sessions import build_backends
    from services.rag.retrieval.retriever import RAGRetriever

    mode, rerank = retrieval_config()                  # fail at startup, not at the first search, on a typo
    if (mode, rerank) != ("hybrid", True):
        logger.warning(f"ABLATION retrieval: mode={mode} rerank={rerank} (production is hybrid + rerank)")
    backends = await build_backends(REDIS_URL, rate_limit=RATE_LIMIT_PER_MIN, session_ttl_s=SESSION_TTL_S,
                                    required=REDIS_REQUIRED)
    retriever = await asyncio.to_thread(RAGRetriever)  # loads embedder + reranker once
    state.update(retriever=retriever, catalog_get=catalog.get_product, ingest_lock=asyncio.Lock(),
                 features=_feature_matcher(retriever), backends=backends,
                 nlu=NLU(settings.LLM_BASE_URL, settings.LLM_API_KEY, NLU_MODEL),
                 agent=RAGAgentExecutor(retriever=retriever, sessions=backends.sessions, cache=backends.cache))
    logger.info(f"API ready. LLM: {settings.LLM_MODEL} | NLU: {NLU_MODEL} at {settings.LLM_BASE_URL} | "
                f"shared state: {backends.kind} | quota: {RATE_LIMIT_PER_MIN}/min | "
                f"max turns at once: {MAX_CONCURRENT_TURNS or 'no limit'} (wait up to {QUEUE_TIMEOUT_S:g} s)")
    yield
    state.clear()


app = FastAPI(title="E-commerce RAG Agent (self-hosted LLM)", version="4.0", lifespan=lifespan)


@app.middleware("http")
async def request_id(request: Request, call_next):
    rid = request.headers.get("x-request-id") or uuid.uuid4().hex[:12]
    with logger.contextualize(request_id=rid):
        response = await call_next(request)
    response.headers["x-request-id"] = rid
    return response


class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=1000)
    session_id: str | None = Field(None, description="Reuse to keep conversation memory")
    top_k: int = Field(3, ge=1, le=5, description="Products put into the prompt (kept small for a 4k window)")
    filters: SearchFilters | None = None


class ChatResponse(BaseModel):
    answer: str
    session_id: str | None
    search_query: str                         # what was searched
    route: dict[str, Any] | None              # the plan: intents, product, tool_calls, reply_by_code
    nlu: dict[str, Any]                       # raw NLU output for this message
    executed_tools: list[dict[str, Any]]
    retrieved_products: list[dict[str, Any]]
    # what retrieval returned (up to 9 when browsing / naming a product) BEFORE code filtered and re-ranked it:
    # lets the evaluation split a bad list into "retrieval missed it" vs "code ranked it out"
    candidate_asins: list[str] = Field(default_factory=list)
    ungrounded_amounts: list[float]
    llm_calls: int
    timings_ms: dict[str, int]


async def _check_quota(req: ChatRequest, request: Request) -> None:
    """Quota per session (per client IP without a session): too many requests -> 429 before any LLM work."""
    key = f"s:{req.session_id}" if req.session_id else f"ip:{request.client.host if request.client else '?'}"
    allowed, count = await state["backends"].quota.hit(key)
    if not allowed:
        RATE_LIMITED.inc()
        logger.warning(f"[quota] {key}: {count} requests in the window, limit {RATE_LIMIT_PER_MIN}/min")
        raise HTTPException(status_code=429, detail="Too many messages. Please wait a minute and try again.",
                            headers={"Retry-After": str(state["backends"].quota.window_s)})


async def _admit() -> int:
    """Wait for a free slot (admission control). Returns the ms waited; 503 when none frees up in time."""
    try:
        waited = await admission.acquire()
    except Overloaded as e:
        OVERLOADED.inc()
        logger.warning(f"[overload] no free slot after {e.waited_s:.1f} s ({admission.running} running, "
                       f"{admission.waiting} waiting): 503")
        raise HTTPException(status_code=503, detail="The assistant is busy. Please try again in a few seconds.",
                            headers={"Retry-After": "5"}) from e
    QUEUE_WAIT.observe(waited)
    return int(waited * 1000)


async def _prepare(req: ChatRequest) -> dict[str, Any]:
    """NLU -> resolve -> search -> finalize. Returns everything the agent and the response need."""
    agent, timings = state["agent"], {}

    t0 = time.perf_counter()
    prev = await agent.get_dialogue(req.session_id)
    history = await agent.recent_turns(req.session_id)
    u = await state["nlu"].understand(req.query, prev, history)
    timings["nlu"] = int((time.perf_counter() - t0) * 1000)
    LATENCY.labels("nlu").observe(timings["nlu"] / 1000)
    for intent in u.intents:
        INTENTS.labels(intent).inc()

    t0 = time.perf_counter()
    plan, dialogue = await resolve(u, prev, prices=_erp_prices)
    contexts: list[dict[str, Any]] = []
    candidates: list[str] = []
    # a known product (or products) comes from the catalog by ASIN (finalize -> _entry): no Qdrant + reranker
    no_search = (plan.reply is not None or plan.product is not None or plan.products
                 or set(plan.intents) & {"off_topic", "order_status"})
    search_query = "" if no_search else (plan.search_query or req.query)
    if search_query:
        filters = req.filters
        if plan.browse and dialogue.max_price and filters is None:
            filters = SearchFilters(max_price=dialogue.max_price)
        # browsing / a new name: fetch more, so code can skip already-shown products and re-rank by who/features
        top_k = min(req.top_k * 3, settings.MAX_TOP_K) if plan.needs_wide_search else req.top_k
        try:
            contexts = await state["retriever"].asearch(search_query, top_k=top_k, filters=filters)
        except RetrievalError as e:
            raise HTTPException(status_code=503, detail="Product search is temporarily unavailable.") from e
        candidates = [c.get("asin") for c in contexts]
    hits: dict[str, int] = {}
    if dialogue.features and contexts and plan.product is None and not plan.products:   # browse: rank by features
        hits = await asyncio.to_thread(count_hits, state["features"], contexts, dialogue.features)
    plan, dialogue, contexts = finalize(plan, dialogue, contexts, state["catalog_get"], hits)
    contexts = contexts[:max(req.top_k, len(plan.products))]   # keep the prompt small (4k context window)
    if plan.browse and plan.reply is None and contexts:      # the list is written by code, not by the LLM
        checks = (await asyncio.to_thread(state["features"].check, contexts, dialogue.features)
                  if dialogue.features else None)
        plan.reply = browse_reply(plan, dialogue, contexts, checks)
    await _add_feature_check(plan, dialogue, contexts)
    timings["plan_and_search"] = int((time.perf_counter() - t0) * 1000)
    LATENCY.labels("retrieval").observe(timings["plan_and_search"] / 1000)

    logger.info(f"[nlu] {req.query!r} -> {u.model_dump(exclude_none=True)}")
    logger.info(f"[plan] product={plan.product and plan.product['asin']} browse={plan.browse} "
                f"tools={[c['name'] for c in plan.tool_calls]} search={search_query!r}"
                + (" reply_by_code" if plan.reply else ""))
    if plan.reply:
        CODE_REPLIES.inc()
    if "handoff" in plan.intents:
        HANDOFFS.inc()
        logger.info(f"[handoff] session {req.session_id}: {req.query!r}")   # a real system opens a support ticket
    return {"u": u, "plan": plan, "dialogue": dialogue, "contexts": contexts, "search_query": search_query,
            "candidates": candidates, "timings": timings}


def _customer(request: Request) -> str | None:
    return (request.headers.get(CUSTOMER_HEADER) or "").strip() or None


@app.post("/api/v1/chat", response_model=ChatResponse)
async def chat(req: ChatRequest, request: Request):
    await _check_quota(req, request)
    queued_ms = await _admit()
    try:
        p = await _prepare(req)
        plan: Plan = p["plan"]
        try:
            res = await state["agent"].run_turn(req.query, p["contexts"], req.session_id, plan, p["dialogue"],
                                                customer_id=_customer(request))
        except Exception as e:
            REQUESTS.labels("chat", "error").inc()
            logger.exception("agent failed")
            raise HTTPException(status_code=502,
                                detail="The language model is unavailable or failed. Please retry.") from e
    finally:
        admission.release()
    LATENCY.labels("agent").observe(res.latency_ms / 1000)
    _record(res.tools, res.ungrounded_amounts)
    REQUESTS.labels("chat", "ok").inc()
    return ChatResponse(answer=res.answer, session_id=req.session_id, search_query=p["search_query"],
                        route=plan.summary(), nlu=p["u"].model_dump(exclude_none=True), executed_tools=res.tools,
                        retrieved_products=_brief(p["contexts"]), candidate_asins=p["candidates"],
                        ungrounded_amounts=res.ungrounded_amounts,
                        llm_calls=res.llm_calls,                     # answer-writing calls (NLU timed separately)
                        timings_ms={"queue": queued_ms, **p["timings"], "agent": res.latency_ms})


@app.post("/api/v1/chat/stream")
async def chat_stream(req: ChatRequest, request: Request):
    """Server-Sent Events: products, then token / tool_start / tool_end events, then one `done` event."""
    await _check_quota(req, request)
    await _admit()
    try:
        p = await _prepare(req)
    except BaseException:
        admission.release()
        raise
    plan: Plan = p["plan"]

    async def events():
        first = {"type": "products", "search_query": p["search_query"], "route": plan.summary(),
                 "items": _brief(p["contexts"])}
        try:
            yield f"data: {json.dumps(first, ensure_ascii=False)}\n\n"
            async for ev in state["agent"].stream_turn(req.query, p["contexts"], req.session_id, plan, p["dialogue"],
                                                       customer_id=_customer(request)):
                if ev["type"] == "done":
                    _record(ev["tools"], ev["ungrounded_amounts"])
                yield f"data: {json.dumps(ev, ensure_ascii=False, default=str)}\n\n"
            REQUESTS.labels("stream", "ok").inc()
        except Exception:
            REQUESTS.labels("stream", "error").inc()
            logger.exception("stream failed")
            yield f"data: {json.dumps({'type': 'error', 'message': 'The language model failed.'})}\n\n"
        finally:
            admission.release()                     # also when the client disconnects mid-stream

    return StreamingResponse(events(), media_type="text/event-stream")


def _record(tools: list[dict[str, Any]], ungrounded: list[float]) -> None:
    for t in tools:
        TOOL_CALLS.labels(t["name"]).inc()
    if ungrounded:
        UNGROUNDED.inc()
        logger.warning(f"answer contained ungrounded amounts: {ungrounded}")


async def _add_feature_check(plan: Plan, dialogue: Any, contexts: list[dict[str, Any]]) -> None:
    """Tell the LLM what each product's description says about the asked features, so it never guesses."""
    if plan.reply is not None or not contexts:
        return
    if plan.products or plan.product:
        features, products = plan.asked_features, contexts[:max(1, len(plan.products))]
    elif plan.browse:
        features, products = dialogue.features, contexts
    else:
        return
    if not features or any("features" not in p for p in products):   # no description: can't say "not mentioned"
        return
    checks = await asyncio.to_thread(state["features"].check, products, features)
    plan.focus += feature_report(products, features, checks)


def _brief(contexts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [{k: c.get(k) for k in ("asin", "title", "price", "score")} for c in contexts]


@app.post("/api/v1/ingest")
async def ingest(recreate: bool = False):
    lock: asyncio.Lock = state["ingest_lock"]
    if lock.locked():
        raise HTTPException(status_code=409, detail="Ingestion already running.")
    async with lock:
        from services.rag.retrieval.ingestion import ProductRAGIngestion
        try:
            stats = await run_in_threadpool(lambda: ProductRAGIngestion().run_ingestion(recreate=recreate))
        except FileNotFoundError as e:
            raise HTTPException(status_code=400, detail=str(e)) from e
        except Exception as e:
            logger.exception("ingestion failed")
            raise HTTPException(status_code=500, detail="Ingestion failed; see server logs.") from e
    return {"status": "success", **stats}


@app.get("/health")
async def health():
    llm_ok = False
    try:
        async with httpx.AsyncClient(timeout=3) as client:
            llm_ok = (await client.get(f"{settings.LLM_BASE_URL}/models")).status_code == 200
    except httpx.HTTPError:
        pass
    ready = "agent" in state
    backends = state.get("backends")
    store_ok = bool(backends) and await backends.kv.ping()
    return {"status": "ok" if ready and llm_ok and store_ok else "degraded", "api_ready": ready,
            "llm_reachable": llm_ok, "llm_model": settings.LLM_MODEL, "nlu_model": NLU_MODEL,
            "nlu_few_shot": os.getenv("NLU_FEW_SHOT", "1") != "0",
            "retrieval": dict(zip(("mode", "rerank"), retrieval_config())), "embed_device": settings.EMBED_DEVICE,
            "shared_state": backends.kind if backends else None, "shared_state_ok": store_ok}


@app.get("/metrics")
async def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("serving.rag_service.main:app", host="0.0.0.0", port=8000)
