from __future__ import annotations

import json
import time
from collections import OrderedDict
from typing import Any

from loguru import logger

try:                                                      # optional: the API exposes it at /metrics
    from prometheus_client import Counter
    CACHE = Counter("tool_cache_total", "Tool result cache lookups", ["tool", "result"])
except ImportError:                                       # unit tests without prometheus_client
    CACHE = None

SESSION_PREFIX, CACHE_PREFIX, QUOTA_PREFIX = "sess:", "tool:", "quota:"
# seconds a tool result may be reused: stock changes fastest; an order's status changes during the day
TOOL_TTL_S = {"calculate_price_quote": 300, "check_multi_warehouse_stock": 30, "get_order_status": 60}


# ------------------------------------------------------------------ message (de)serialization
def dump_messages(messages: list[Any]) -> list[dict[str, Any]]:
    """LangChain messages -> plain dicts (only the fields the agent uses)."""
    out = []
    for m in messages:
        d = {"type": m.type, "content": m.content, "id": getattr(m, "id", None)}
        if getattr(m, "tool_calls", None):
            d["tool_calls"] = [{"name": c["name"], "args": c["args"], "id": c["id"]} for c in m.tool_calls]
        if m.type == "tool":
            d["tool_call_id"], d["name"] = m.tool_call_id, getattr(m, "name", None)
        out.append(d)
    return out


def load_messages(data: list[dict[str, Any]]) -> list[Any]:
    from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
    out: list[Any] = []
    for d in data:
        kw = {"content": d.get("content", ""), "id": d.get("id")}
        if d["type"] == "human":
            out.append(HumanMessage(**kw))
        elif d["type"] == "ai":
            out.append(AIMessage(**kw, tool_calls=d.get("tool_calls") or []))
        elif d["type"] == "tool":
            out.append(ToolMessage(**kw, tool_call_id=d["tool_call_id"], name=d.get("name")))
        elif d["type"] == "system":
            out.append(SystemMessage(**kw))
    return out


# ------------------------------------------------------------------ backends
class _MemoryKV:
    """The few Redis commands used here, in this process (LRU-bounded, with expiry)."""

    def __init__(self, max_keys: int = 50_000):
        self._data: OrderedDict[str, tuple[float | None, str]] = OrderedDict()
        self._max = max_keys

    def _alive(self, key: str) -> str | None:
        item = self._data.get(key)
        if item is None:
            return None
        expires, value = item
        if expires is not None and expires < time.monotonic():
            del self._data[key]
            return None
        self._data.move_to_end(key)
        return value

    async def get(self, key: str) -> str | None:
        return self._alive(key)

    async def set(self, key: str, value: str, ex: int | None = None) -> None:
        self._data[key] = (time.monotonic() + ex if ex else None, value)
        self._data.move_to_end(key)
        while len(self._data) > self._max:
            self._data.popitem(last=False)

    async def incr_with_ttl(self, key: str, ttl: int) -> int:
        value = int(self._alive(key) or 0) + 1
        expires = self._data[key][0] if key in self._data else time.monotonic() + ttl
        self._data[key] = (expires, str(value))
        return value

    async def ping(self) -> bool:
        return True


class _RedisKV:
    def __init__(self, client: Any):
        self.r = client

    async def get(self, key: str) -> str | None:
        return await self.r.get(key)

    async def set(self, key: str, value: str, ex: int | None = None) -> None:
        await self.r.set(key, value, ex=ex)

    async def incr_with_ttl(self, key: str, ttl: int) -> int:
        async with self.r.pipeline(transaction=True) as p:     # atomic: every worker sees the same count
            p.incr(key)
            p.expire(key, ttl, nx=True)                          # the window starts at the first request
            count, _ = await p.execute()
        return int(count)

    async def ping(self) -> bool:
        try:
            return bool(await self.r.ping())
        except Exception:
            return False


# ------------------------------------------------------------------ the three users of the store
class SessionStore:
    def __init__(self, kv: Any, ttl_s: int = 24 * 3600, max_messages: int = 40):
        self.kv, self.ttl_s, self.max_messages = kv, ttl_s, max_messages

    async def load(self, session_id: str | None) -> dict[str, Any]:
        """{"messages": [LangChain messages], "dialogue": dict} ({} parts for a new session)."""
        if not session_id:
            return {"messages": [], "dialogue": {}}
        raw = await self.kv.get(SESSION_PREFIX + session_id)
        if not raw:
            return {"messages": [], "dialogue": {}}
        data = json.loads(raw)
        return {"messages": load_messages(data.get("messages", [])), "dialogue": data.get("dialogue") or {}}

    async def save(self, session_id: str | None, messages: list[Any], dialogue: dict[str, Any]) -> None:
        if not session_id:
            return
        kept = messages[-self.max_messages:]
        while kept and kept[0].type == "tool":              # never start with a tool result (no matching call)
            kept = kept[1:]
        value = json.dumps({"messages": dump_messages(kept), "dialogue": dialogue}, ensure_ascii=False,
                           default=str)
        await self.kv.set(SESSION_PREFIX + session_id, value, ex=self.ttl_s)


class ToolCache:
    def __init__(self, kv: Any, ttl_s: dict[str, int] | None = None):
        self.kv, self.ttl_s = kv, ttl_s if ttl_s is not None else dict(TOOL_TTL_S)

    @staticmethod
    def _key(name: str, args: dict[str, Any]) -> str:
        return CACHE_PREFIX + name + ":" + json.dumps(args, sort_keys=True, default=str)

    async def get(self, name: str, args: dict[str, Any]) -> dict[str, Any] | None:
        if not self.ttl_s.get(name):
            return None
        raw = await self.kv.get(self._key(name, args))
        if CACHE is not None:
            CACHE.labels(name, "hit" if raw else "miss").inc()
        return json.loads(raw) if raw else None

    async def set(self, name: str, args: dict[str, Any], result: dict[str, Any]) -> None:
        ttl = self.ttl_s.get(name)
        if ttl and isinstance(result, dict) and not result.get("error"):     # never cache an error
            await self.kv.set(self._key(name, args), json.dumps(result, ensure_ascii=False, default=str), ex=ttl)


class RateLimiter:
    """Fixed window: the first request of a key starts a window of window_s seconds."""

    def __init__(self, kv: Any, limit: int, window_s: int = 60):
        self.kv, self.limit, self.window_s = kv, limit, window_s

    async def hit(self, key: str) -> tuple[bool, int]:
        """(allowed, requests in this window). limit <= 0 turns the quota off."""
        if self.limit <= 0:
            return True, 0
        count = await self.kv.incr_with_ttl(QUOTA_PREFIX + key, self.window_s)
        return count <= self.limit, count


class Backends:
    def __init__(self, kv: Any, kind: str, rate_limit: int, session_ttl_s: int):
        self.kv, self.kind = kv, kind
        self.sessions = SessionStore(kv, ttl_s=session_ttl_s)
        self.cache = ToolCache(kv)
        self.quota = RateLimiter(kv, limit=rate_limit)


async def build_backends(redis_url: str | None, rate_limit: int = 30, session_ttl_s: int = 24 * 3600,
                         required: bool = False) -> Backends:
    """Redis if REDIS_URL is set and answers; otherwise in-process memory (or an error when required)."""
    if redis_url:
        try:
            import redis.asyncio as aioredis
            client = aioredis.from_url(redis_url, decode_responses=True, socket_timeout=2)
            await client.ping()
            logger.info(f"Shared state in Redis at {redis_url}")
            return Backends(_RedisKV(client), "redis", rate_limit, session_ttl_s)
        except Exception as e:
            if required:
                raise RuntimeError(f"Redis required but not reachable at {redis_url}: {e}") from e
            logger.warning(f"Redis not reachable at {redis_url} ({e}): using in-process memory "
                           "(conversations are lost on restart and not shared between workers)")
    return Backends(_MemoryKV(), "memory", rate_limit, session_ttl_s)
