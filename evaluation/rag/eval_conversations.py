"""
End-to-end evaluation of multi-turn conversations through the running API (uvicorn + vLLM + Qdrant).

    python evaluation/rag/eval_conversations.py --split dev --tag baseline
    python evaluation/rag/eval_conversations.py --split test --tag baseline --url http://localhost:8000

Each conversation gets its own session; turns are sent in order. A turn is correct when every expectation holds:
  product      route.product is the expected ASIN (products: the expected set, for compare / lists)
  browse       route.browse as expected        code_reply   route.reply_by_code as expected
  tools        exactly the expected price / stock / order calls (name + args), no other one
  total        the answer states the TOTAL of the price tool (+-0.01)
  answer_has   the answer contains these strings (e.g. the tracking number)
A conversation succeeds when all its turns are correct. Also reported: answers with money amounts that are not in
any tool result (ungrounded_amounts), answers written by code vs the LLM, and latency per stage (p50 / p95).

Writes evaluation/rag/results/conv_<tag>_<split>.json and .md.
"""
from __future__ import annotations

import argparse
import asyncio
import re
import sys
import time
import uuid
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import (DATA, RESULTS, bootstrap_ci, ci_str, customer_headers, pct, percentile,  # noqa: E402
                                   read_jsonl, table, wilson, words, write_json)

CHECKED_TOOLS = {"calculate_price_quote", "check_multi_warehouse_stock", "get_order_status"}
_NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")


def _norm_args(args: dict[str, Any]) -> dict[str, Any]:
    out = {}
    for k, v in (args or {}).items():
        if k in ("promo_code", "order_id") and v:
            v = str(v).upper()
        if k == "quantity" and v is not None:
            v = int(v)
        out[k] = v
    return out


def check_turn(expect: dict[str, Any], resp: dict[str, Any]) -> dict[str, bool]:
    """Every expectation of one turn -> passed or not (only the keys the turn defines)."""
    route = resp.get("route") or {}
    answer = resp.get("answer") or ""
    checks: dict[str, bool] = {}
    if "product" in expect:
        checks["product"] = route.get("product") == expect["product"]
    if "products" in expect:
        got = sorted(route.get("products") or ([route["product"]] if route.get("product") else []))
        checks["products"] = got == sorted(expect["products"])
    if "browse" in expect:
        checks["browse"] = bool(route.get("browse")) == expect["browse"]
    if "code_reply" in expect:
        checks["code_reply"] = bool(route.get("reply_by_code")) == expect["code_reply"]
    if "tools" in expect:
        ran = [(t["name"], _norm_args(t.get("args"))) for t in resp.get("executed_tools") or []
               if t.get("name") in CHECKED_TOOLS]
        want = [(t["name"], _norm_args(t["args"])) for t in expect["tools"]]
        remaining = list(ran)
        ok = True
        for name, args in want:
            match = next((r for r in remaining if r[0] == name and all(r[1].get(k) == v for k, v in args.items())),
                         None)
            if match is None:
                ok = False
            else:
                remaining.remove(match)
        checks["tools"] = ok and not remaining                       # nothing missing, nothing extra
    if "total" in expect:
        nums = {round(float(n.replace(",", "")), 2) for n in _NUM.findall(answer)}
        checks["total"] = any(abs(n - expect["total"]) < 0.011 for n in nums)
    for s in expect.get("answer_has", []):
        checks[f"answer_has:{s}"] = s.lower() in answer.lower()
    if "list_type" in expect:                      # v2: the listed products must be of the asked type
        shown = (resp.get("retrieved_products") or [])[:3]
        checks["list_type"] = bool(shown) and all(is_type(p.get("title"), expect["list_type"]) for p in shown)
    return checks


def is_type(title: str | None, type_name: str) -> bool:
    """The title names the type: all its words, or the words written together ('AirFryer' is an air fryer)."""
    title = title or ""
    return words(type_name) <= words(title) or type_name.replace(" ", "").lower() in title.replace(" ", "").lower()


def looks_like_nlu_json(answer: str | None) -> bool:
    """An answer that is (or contains) the NLU's JSON: the risk of serving a merged LoRA for answer writing."""
    a = (answer or "").strip()
    return a.startswith("{") or any(k in a for k in ('"intents"', '"product_ref"', '"wants_more"'))


def list_precision(expect: dict[str, Any], resp: dict[str, Any]) -> float | None:
    """Share of the 3 list places holding a product of the asked type: P@3 of the list the customer sees
    (an empty or short list counts the missing places as misses)."""
    if "list_type" not in expect:
        return None
    shown = (resp.get("retrieved_products") or [])[:3]
    return sum(is_type(p.get("title"), expect["list_type"]) for p in shown) / 3


async def run_conversation(client: Any, url: str, conv: dict[str, Any], sem: asyncio.Semaphore) -> dict[str, Any]:
    import httpx
    session = f"eval-{conv['id']}-{uuid.uuid4().hex[:6]}"
    turns = []
    last_list: list[str] = []                     # ASINs of the last list shown (what "the second one" refers to)
    async with sem:
        for t in conv["turns"]:
            expect = dict(t["expect"])
            if "pick" in expect:                  # gold known only now: the n-th item of the list shown before
                n = expect.pop("pick")
                expect["product"] = last_list[n - 1] if len(last_list) >= n else "(no list with that many items)"
            t = {**t, "expect": expect}
            t0 = time.perf_counter()
            try:
                r = await client.post(f"{url}/api/v1/chat", json={"query": t["user"], "session_id": session},
                                      headers=customer_headers(conv))
                resp = r.json() if r.status_code == 200 else {"error": f"HTTP {r.status_code}: {r.text[:200]}"}
            except httpx.HTTPError as e:
                resp = {"error": repr(e)}
            wall = (time.perf_counter() - t0) * 1000
            checks = check_turn(t["expect"], resp) if "error" not in resp else {"http": False}
            route = resp.get("route") or {}
            if route.get("browse") and resp.get("retrieved_products"):
                last_list = [p["asin"] for p in resp["retrieved_products"][:3]]
            turns.append({"user": t["user"], "expect": t["expect"], "checks": checks, "ok": all(checks.values()),
                          "list_p3": list_precision(t["expect"], resp),
                          "wall_ms": round(wall), "timings_ms": resp.get("timings_ms", {}),
                          "llm_calls": resp.get("llm_calls"), "ungrounded": resp.get("ungrounded_amounts", []),
                          "route": resp.get("route"), "nlu": resp.get("nlu"), "answer": resp.get("answer"),
                          "tools": [{"name": x.get("name"), "args": x.get("args")}
                                    for x in resp.get("executed_tools") or []], "error": resp.get("error")})
    return {"id": conv["id"], "ok": all(t["ok"] for t in turns), "turns": turns}


def report(convs: list[dict[str, Any]], split: str, show_errors: int) -> str:
    turns = [t for c in convs for t in c["turns"]]
    n_t, n_c = len(turns), len(convs)
    failed_checks = Counter(k.split(":")[0] for t in turns for k, v in t["checks"].items() if not v)
    tried = Counter(k.split(":")[0] for t in turns for k in t["checks"])
    by_code = sum(1 for t in turns if t["llm_calls"] == 0)
    n_ok_c, n_ok_t = sum(c["ok"] for c in convs), sum(t["ok"] for t in turns)
    p3 = [t["list_p3"] for t in turns if t.get("list_p3") is not None]
    out = [f"## Conversations — {split} ({n_c} conversations, {n_t} turns)\n",
           table(["metric", "value", "95% CI"],
                 [["conversations fully correct (task success)", f"{pct(n_ok_c, n_c)} ({n_ok_c}/{n_c})",
                   ci_str(*wilson(n_ok_c, n_c))],
                  ["turns correct", f"{pct(n_ok_t, n_t)} ({n_ok_t}/{n_t})",
                   ci_str(*bootstrap_ci([[t["ok"] for t in c["turns"]] for c in convs]))],
                  ["listed products of the asked type (P@3)", f"{100 * sum(p3) / len(p3):.1f}%" if p3 else "n/a", ""],
                  ["answers with ungrounded money amounts", f"{sum(1 for t in turns if t['ungrounded'])}", ""],
                  ["answers that look like NLU JSON", f"{sum(looks_like_nlu_json(t['answer']) for t in turns)}", ""],
                  ["answers written by code (no LLM call)", f"{pct(by_code, n_t)}", ""],
                  ["HTTP / server errors", f"{sum(1 for t in turns if t['error'])}", ""]]),
           "\nTask success CI: Wilson; turns CI: bootstrap over whole conversations (turns of one conversation "
           "depend on each other).",
           "\n### Checks\n",
           table(["check", "turns checked", "passed"],
                 [[k, tried[k], pct(tried[k] - failed_checks[k], tried[k])] for k in sorted(tried)])]
    stages: dict[str, list[float]] = defaultdict(list)
    for t in turns:
        stages["total (client)"].append(t["wall_ms"])
        for k, v in (t["timings_ms"] or {}).items():
            stages[k].append(v)
    out += ["\n### Latency per turn (ms)\n",
            table(["stage", "p50", "p95", "max"],
                  [[k, f"{percentile(v, 50):.0f}", f"{percentile(v, 95):.0f}", f"{max(v):.0f}"]
                   for k, v in stages.items() if v])]
    bad = [(c["id"], i, t) for c in convs for i, t in enumerate(c["turns"], 1) if not t["ok"]]
    if show_errors and bad:
        out.append(f"\n### Failed turns ({len(bad)}, first {min(show_errors, len(bad))})\n")
        for cid, i, t in bad[:show_errors]:
            failed = [k for k, v in t["checks"].items() if not v]
            route = t["route"] or {}
            out.append(f"- [{cid} #{i}] {t['user']!r} failed {failed}\n"
                       f"    expected: {t['expect']}\n"
                       f"    got     : product {route.get('product')} products {route.get('products')} browse "
                       f"{route.get('browse')} code_reply {route.get('reply_by_code')} tools {t['tools']}\n"
                       f"    nlu     : {t['nlu']}\n"
                       f"    answer  : {(t['answer'] or t['error'] or '')[:220]!r}")
    return "\n".join(out)


async def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=["dev", "test"], default="dev")
    ap.add_argument("--tag", default="baseline")
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--concurrency", type=int, default=2,
                    help="conversations in parallel (turns stay in order); latency is comparable only between runs "
                         "with the same value (run_suite.py uses 1 on test)")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--data", default=None, help="another conversations file (e.g. the rewritten set); results "
                                                 "are still named conv_<tag>_<split>")
    ap.add_argument("--timeout", type=float, default=120)
    ap.add_argument("--show-errors", type=int, default=None, help="default: 30 on dev, 0 on test")
    args = ap.parse_args()

    import httpx
    src = Path(args.data) if args.data else DATA / f"conversations_{args.split}.jsonl"
    convs = read_jsonl(src)[: args.limit or None]
    async with httpx.AsyncClient(timeout=args.timeout) as client:
        try:
            health = (await client.get(f"{args.url}/health")).json()
        except httpx.HTTPError as e:
            print(f"API not reachable at {args.url}: {e!r}. Start it: uvicorn serving.rag_service.main:app")
            return 1
        print(f"API: {health}")
        if not health.get("llm_reachable", True) or not health.get("api_ready", True):
            print("The API is up but vLLM is not reachable (or the API is not ready): every answer would be a "
                  "fallback. Start vLLM, then run again.")
            return 1
        sem = asyncio.Semaphore(args.concurrency)
        t0 = time.perf_counter()
        results = await asyncio.gather(*(run_conversation(client, args.url, c, sem) for c in convs))
    show = args.show_errors if args.show_errors is not None else (30 if args.split == "dev" else 0)
    text = report(list(results), args.split, show)
    print(text)
    print(f"\n{len(results)} conversations in {time.perf_counter() - t0:.0f}s")
    turns = [t for c in results for t in c["turns"]]
    errors = sum(1 for t in turns if t["error"])
    tag = args.tag
    if errors > 0.05 * len(turns):          # vLLM / the API died during the run: accuracy AND latency are wrong
        tag = f"{args.tag}-INVALID"
        print(f"\n!! {errors}/{len(turns)} turns failed with HTTP / server errors. This run is NOT valid: "
              f"saved as '{tag}' (report.py ignores it). Check the vLLM and uvicorn logs, then run again.")
    path = RESULTS / f"conv_{tag}_{args.split}.json"
    write_json(path, {"tag": tag, "split": args.split, "health": health, "concurrency": args.concurrency,
                      "conversations": list(results)})
    (RESULTS / f"conv_{tag}_{args.split}.md").write_text(text + "\n", encoding="utf-8")
    print(f"saved {path}")
    return 2 if tag != args.tag else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
