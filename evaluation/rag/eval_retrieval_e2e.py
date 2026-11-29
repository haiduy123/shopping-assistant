"""
Need-based retrieval set END TO END through the API: what the customer is actually shown, and where it went wrong.

    # vLLM + API running (any retrieval config: RETRIEVAL_MODE / RETRIEVAL_RERANK, shown in /health)
    python evaluation/rag/eval_retrieval_e2e.py --tag lora
    python evaluation/rag/eval_retrieval_e2e.py --tag lora --split test --concurrency 4

eval_retrieval.py --dataset needs scores the RETRIEVER on the raw query. The API does more, and each step can lose
the good products. One message per query, fresh session, and the response gives every stage:

  1. NLU / plan      did it search and answer with a list (route.browse)? did it read the price cap?
                     search_query = what NLU turned the message into (the retriever never sees the raw message)
  2. retrieval       candidate_asins: up to 9 products from Qdrant + reranker, BEFORE code touched them
  3. code            _browse(): drops over-budget / already shown, re-ranks by type word in title, feature hits,
                     for whom -> the 3 shown = retrieved_products
Same graded labels as the retriever eval (2 = meets every requirement, 1 = right type, 0 = other).

Metrics
  list rate          share of queries answered with a product list
  price read         constraint queries: NLU max_price equals the cap in the query
  cand strict P@9    grade-2 share of the candidates; cand fill@9 = shown slots code could fill with grade 2
  cand strict P@3    the retriever's own top 3 (what the customer would see without code re-ranking)
  shown P@3 / strict P@3 / Hit@3 / in budget@3     the list the customer sees
  code gain          shown strict P@3 - cand strict P@3 (positive = code re-ranking helps)
Failure attribution, per query whose shown list has fewer grade-2 products than it could (min(3, grade-2 in catalog)):
  no list            NLU/plan did not produce a list (answered in text, picked one product, or no search)
  retrieval          the 9 candidates did not contain enough grade-2 products, code showed all it had
  code ranking       enough grade-2 candidates were there, code ranked them out of the 3 shown
Writes results/<version>/retrieval_e2e_<tag>_<split>.json and .md.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
import time
import uuid
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import (API_URL, DATA, RESULTS, percentile, products, read_jsonl, sha256_file,  # noqa: E402
                                   table, write_json)


def stage_scores(row: dict[str, Any], resp: dict[str, Any], prices: dict[str, float | None]) -> dict[str, Any]:
    q, n2 = row["qrels"], row["n_rel2"]
    cap = row.get("filters", {}).get("max_price")
    route = resp.get("route") or {}
    listed = bool(route.get("browse")) and bool(resp.get("retrieved_products"))
    shown = [p["asin"] for p in (resp.get("retrieved_products") or [])][:3] if listed else []
    cand = [a for a in (resp.get("candidate_asins") or []) if a][:9]
    g = lambda a: q.get(a, 0)  # noqa: E731
    good_cand, good_shown = sum(g(a) == 2 for a in cand), sum(g(a) == 2 for a in shown)
    can = min(3, n2)                                     # grade-2 products the list could hold at best
    if good_shown >= can:
        cause = None
    elif not listed:
        cause = "no list"
    elif good_shown >= min(can, good_cand):
        cause = "retrieval"
    else:
        cause = "code ranking"
    nlu_cap = (resp.get("nlu") or {}).get("max_price")
    return {
        "searched": bool(resp.get("search_query")), "listed": listed,
        "price_read": (nlu_cap is not None and abs(float(nlu_cap) - cap) < 0.01) if cap is not None else None,
        "cand_strict_p@9": good_cand / 9 if listed else 0.0,
        "cand_fill@9": (min(3, good_cand) / can if can else 0.0) if listed else 0.0,
        "cand_strict_p@3": sum(g(a) == 2 for a in cand[:3]) / 3 if listed else 0.0,
        "p@3": sum(g(a) >= 1 for a in shown) / 3,
        "strict_p@3": good_shown / 3,
        "hit@3": float(good_shown > 0),
        "in_budget@3": (sum((prices.get(a) or 0) <= cap for a in shown) / len(shown) if shown else 0.0)
        if cap is not None else None,
        "cause": cause,
    }


def mean(xs: list[Any]) -> float | None:
    xs = [float(x) for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


async def ask(client: Any, url: str, row: dict[str, Any], sem: asyncio.Semaphore) -> dict[str, Any]:
    import httpx
    async with sem:
        t0 = time.perf_counter()
        try:
            r = await client.post(f"{url}/api/v1/chat",
                                  json={"query": row["query"], "session_id": f"rneeds-{row['id']}-{uuid.uuid4().hex[:6]}"})
            resp = r.json() if r.status_code == 200 else {"error": f"HTTP {r.status_code}: {r.text[:200]}"}
        except httpx.HTTPError as e:
            resp = {"error": repr(e)}
        return {"resp": resp, "wall_ms": (time.perf_counter() - t0) * 1000}


async def main() -> int:
    import httpx
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=["dev", "test", "all"], default="all")
    ap.add_argument("--tag", default="baseline")
    ap.add_argument("--url", default=API_URL)
    ap.add_argument("--concurrency", type=int, default=1, help="1 = clean latency numbers")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    path = DATA / "retrieval_needs.jsonl"
    if not path.exists():
        sys.exit(f"{path} missing: run python evaluation/rag/build_retrieval_needs.py")
    rows = [r for r in read_jsonl(path) if args.split in ("all", r["split"])][: args.limit or None]
    prices = {a: p["price"] for a, p in products().items()}
    async with httpx.AsyncClient(timeout=120) as client:
        health = (await client.get(f"{args.url}/health")).json()
        if "candidate_asins" not in (await client.get(f"{args.url}/openapi.json")).text:
            sys.exit("The API is an older version (no candidate_asins in the chat response): restart it.")
        sem = asyncio.Semaphore(args.concurrency)
        answers = await asyncio.gather(*(ask(client, args.url, r, sem) for r in rows))

    per_q, errors = {}, 0
    for r, a in zip(rows, answers):
        resp = a["resp"]
        if "error" in resp:
            errors += 1
            s = {"error": resp["error"], "cause": "http error", "listed": False}
        else:
            s = stage_scores(r, resp, prices)
        per_q[r["id"]] = {**s, "group": r["group"], "query": r["query"], "search_query": resp.get("search_query"),
                          "nlu": resp.get("nlu"), "candidates": resp.get("candidate_asins"),
                          "shown": [p["asin"] for p in (resp.get("retrieved_products") or [])][:3],
                          "wall_ms": round(a["wall_ms"]),
                          "plan_and_search_ms": (resp.get("timings_ms") or {}).get("plan_and_search")}

    def agg(ids: list[str]) -> dict[str, Any]:
        v = [per_q[i] for i in ids]
        keys = ["listed", "price_read", "cand_strict_p@9", "cand_fill@9", "cand_strict_p@3", "p@3", "strict_p@3",
                "hit@3", "in_budget@3"]
        out = {k: mean([x.get(k) for x in v]) for k in keys}
        if out["strict_p@3"] is not None and out["cand_strict_p@3"] is not None:
            out["code_gain"] = out["strict_p@3"] - out["cand_strict_p@3"]
        out["causes"] = dict(Counter(x["cause"] for x in v if x.get("cause")))
        out["n"] = len(v)
        return out

    groups = sorted({r["group"] for r in rows})
    summary = {"all": agg([r["id"] for r in rows]),
               **{f"group:{g}": agg([r["id"] for r in rows if r["group"] == g]) for g in groups}}
    wall = [x["wall_ms"] for x in per_q.values()]
    pas = [x["plan_and_search_ms"] for x in per_q.values() if x.get("plan_and_search_ms") is not None]

    def f(x: float | None, signed: bool = False) -> str:
        return "-" if x is None else f"{100 * x:+.1f}" if signed else f"{100 * x:.1f}"

    a = summary["all"]
    ret = health.get("retrieval") or {}
    cfg = f"{ret.get('mode', '?')}{'+rerank' if ret.get('rerank') else ''}"
    lines = [f"## Retrieval end to end (API) — {args.split}, {len(rows)} queries, retrieval {cfg}, "
             f"NLU {health.get('nlu_model', '?')}{f', {errors} HTTP errors' if errors else ''}\n",
             "### Funnel: NLU -> retrieval (9 candidates) -> code (3 shown)\n",
             table(["stage", "metric", "value"], [
                 ["NLU / plan", "answered with a list", f(a["listed"])],
                 ["NLU / plan", "price cap read (constraint queries)", f(a["price_read"])],
                 ["retrieval", "cand strict P@9", f(a["cand_strict_p@9"])],
                 ["retrieval", "cand fill@9 (upper bound of the list)", f(a["cand_fill@9"])],
                 ["retrieval", "cand strict P@3 (no code re-ranking)", f(a["cand_strict_p@3"])],
                 ["code", "code gain on strict P@3", f(a.get("code_gain"), True)],
                 ["shown", "P@3 (right type)", f(a["p@3"])],
                 ["shown", "strict P@3 (meets every requirement)", f(a["strict_p@3"])],
                 ["shown", "Hit@3", f(a["hit@3"])],
                 ["shown", "in budget@3 (constraint queries)", f(a["in_budget@3"])],
                 ["latency", "wall p50 / p95 ms", f"{percentile(wall, 50):.0f} / {percentile(wall, 95):.0f}"],
                 ["latency", "plan_and_search p50 / p95 ms",
                  f"{percentile(pas, 50):.0f} / {percentile(pas, 95):.0f}" if pas else "-"],
             ]),
             "\n### Where the list lost grade-2 products (queries)\n",
             table(["cause", "queries", "share"],
                   [[c, n, f(n / len(rows))] for c, n in sorted(a["causes"].items(), key=lambda x: -x[1])]
                   or [["(none)", 0, "0.0"]]),
             "\n### By group\n",
             table(["group", "n", "list", "cand fill@9", "cand strict P@3", "shown strict P@3", "code gain", "causes"],
                   [[g, summary[f"group:{g}"]["n"], f(summary[f"group:{g}"]["listed"]),
                     f(summary[f"group:{g}"]["cand_fill@9"]), f(summary[f"group:{g}"]["cand_strict_p@3"]),
                     f(summary[f"group:{g}"]["strict_p@3"]), f(summary[f"group:{g}"].get("code_gain"), True),
                     ", ".join(f"{k} {v}" for k, v in summary[f"group:{g}"]["causes"].items()) or "-"]
                    for g in groups]),
             "\nRetriever-only numbers on the RAW query: results/<version>/retrieval_needs_<tag>_<split>.md. The API "
             "searches NLU's search_query with NLU's price filter, so the two differ by exactly the NLU step."]
    text = "\n".join(lines)
    print("\n" + text)
    out = RESULTS / f"retrieval_e2e_{args.tag}_{args.split}.json"
    write_json(out, {"tag": args.tag, "split": args.split, "retrieval": ret, "concurrency": args.concurrency,
                     "needs_sha256": sha256_file(path)[:12], "summary": summary, "per_query": per_q})
    out.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(f"saved {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
