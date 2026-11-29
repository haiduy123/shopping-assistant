"""
Retrieval evaluation + ablation: the same queries through 5 configurations of the retriever.

    # Qdrant local mode allows ONE process: stop uvicorn first (or set QDRANT_URL to a Qdrant server)
    python eval/eval_retrieval.py --tag baseline
    python eval/eval_retrieval.py --split test --configs hybrid hybrid+rerank

Configurations (RAGRetriever.search(mode=..., rerank=...), nothing else changes):
  dense, sparse (BM25), hybrid (RRF fusion), dense+rerank, hybrid+rerank (what the API uses)
Metrics:
  name / typo queries  Recall@1, Recall@5, Recall@10, MRR@10 of THE named product
  type queries         Precision@5: share of the top 5 whose title has the type (and feature) words
  latency              p50 / p95 per query (encoding + Qdrant + reranker)
Writes eval/results/retrieval_<tag>_<split>.json and .md.

NEED-based set (realistic queries, graded labels 0/1/2, see build_retrieval_needs.py):
    python evaluation/rag/eval_retrieval.py --dataset needs --tag baseline
    python evaluation/rag/eval_retrieval.py --dataset needs --no-price-filter     # what the Qdrant filter is worth
  nDCG@10       graded ranking quality of the top 10 (gain 2^g - 1; ideal = all labelled products)
  P@3           share of the 3 shown products that are the right type (grade >= 1)
  strict P@3    share of the 3 shown products that meet EVERY requirement (grade 2)
  Hit@3         at least one grade-2 product in the top 3
  strict P@9    grade-2 share of the top 9 = the candidates the API's code re-ranks when browsing
  fill@9        how many of the 3 shown slots code COULD fill with grade 2 from those 9 (upper bound of the list)
  in budget@3   share of the top 3 within the price cap (constraint queries only)
  type-random   strict P@3 of picking 3 random products of the right type = the value of knowing ONLY the type
Breakdown by group (need / constraint / implicit / chat); paired bootstrap 95% CI of the
nDCG difference of every config vs hybrid+rerank (the API).
Writes results/retrieval_needs_<tag>_<split>.json and .md.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import math  # noqa: E402
import random  # noqa: E402

from evaluation.rag.common import (DATA, RESULTS, percentile, products, read_jsonl, settings, sha256_file,  # noqa: E402
                                   table, write_json)

CONFIGS = {"dense": ("dense", False), "sparse": ("sparse", False), "hybrid": ("hybrid", False),
           "dense+rerank": ("dense", True), "hybrid+rerank": ("hybrid", True)}


def metrics_for(rows: list[dict[str, Any]], ranked: dict[str, list[str]]) -> dict[str, Any]:
    known = [r for r in rows if r["kind"] in ("name", "typo")]
    types = [r for r in rows if r["kind"] == "type"]
    out: dict[str, Any] = {}
    for kind in ("name", "typo"):
        rs = [r for r in known if r["kind"] == kind]
        if not rs:
            continue
        ranks = []
        for r in rs:
            got = ranked[r["id"]]
            ranks.append(got.index(r["relevant"][0]) + 1 if r["relevant"][0] in got else None)
        n = len(rs)
        # recall@9: the API fetches 9 candidates for a named product and keeps the one whose title has the name,
        # so "is it in the top 9" decides the end result, not its exact rank (MRR)
        out[kind] = {"n": n, **{f"recall@{k}": sum(1 for x in ranks if x and x <= k) / n for k in (1, 3, 5, 9, 10)},
                     "mrr@10": sum(1 / x for x in ranks if x and x <= 10) / n}
    if types:
        out["type"] = {"n": len(types)}
        for k in (3, 5, 9):        # 3 = the list a customer sees; 9 = the candidate pool code re-ranks from
            pk = [sum(1 for a in ranked[r["id"]][:k] if a in set(r["relevant"])) / k for r in types]
            out["type"][f"precision@{k}"] = sum(pk) / len(pk)
    return out


# ------------------------------------------------------------------ need-based set (graded labels)
API_CONFIG = "hybrid+rerank"


def ndcg(ranked: list[str], qrels: dict[str, int], k: int = 10) -> float:
    dcg = sum((2 ** qrels.get(a, 0) - 1) / math.log2(i + 2) for i, a in enumerate(ranked[:k]))
    ideal = sorted(qrels.values(), reverse=True)[:k]
    idcg = sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


def need_scores(row: dict[str, Any], ranked: list[str], prices: dict[str, float | None]) -> dict[str, float | None]:
    q = row["qrels"]
    top3 = ranked[:3]
    cap = row.get("filters", {}).get("max_price")
    n2, n1 = row["n_rel2"], row["n_rel1"]
    top9 = ranked[:9]
    good9 = sum(q.get(a, 0) == 2 for a in top9)
    return {
        "ndcg@10": ndcg(ranked, q),
        "p@3": sum(q.get(a, 0) >= 1 for a in top3) / 3,
        "strict_p@3": sum(q.get(a, 0) == 2 for a in top3) / 3,
        "hit@3": float(any(q.get(a, 0) == 2 for a in top3)),
        # the API fetches 9 when browsing and code picks the 3 it shows from them:
        "strict_p@9": good9 / 9,
        "fill@9": min(3, good9) / min(3, n2) if n2 else 0.0,   # share of the 3 shown slots code CAN fill with grade 2
        "in_budget@3": (sum(1 for a in top3 if (prices.get(a) or 0) <= cap) / max(1, len(top3))) if cap else None,
        "type_random": n2 / (n2 + n1) if n2 + n1 else 0.0,
    }


def mean(xs: list[float]) -> float | None:
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def paired_delta_ci(a: list[float], b: list[float], n_boot: int = 2000, seed: int = 0) -> tuple[float, float, float]:
    """Mean of (a - b) and its 95% bootstrap CI over queries (paired: same query in both)."""
    d = [x - y for x, y in zip(a, b)]
    rng = random.Random(seed)
    boots = sorted(sum(rng.choice(d) for _ in d) / len(d) for _ in range(n_boot))
    return sum(d) / len(d), boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot) - 1]


def run_needs(args: argparse.Namespace) -> None:
    from services.rag.retrieval.retriever import RAGRetriever, SearchFilters
    path = DATA / "retrieval_needs.jsonl"
    if not path.exists():
        sys.exit(f"{path} missing: run python evaluation/rag/build_retrieval_needs.py")
    rows = [r for r in read_jsonl(path) if args.split in ("all", r["split"])][: args.limit or None]
    prices = {a: p["price"] for a, p in products().items()}
    retriever = RAGRetriever()
    k = min(10, settings.MAX_TOP_K)
    retriever.search("warm up", top_k=k)

    results: dict[str, Any] = {}
    for name in args.configs:
        mode, rerank = CONFIGS[name]
        per_q, ranked_all, lat = {}, {}, []
        for r in rows:
            cap = r.get("filters", {}).get("max_price")
            filters = SearchFilters(max_price=cap) if cap is not None and not args.no_price_filter else None
            t0 = time.perf_counter()
            hits = retriever.search(r["query"], top_k=k, filters=filters, mode=mode, rerank=rerank)
            lat.append((time.perf_counter() - t0) * 1000)
            ranked_all[r["id"]] = [h["asin"] for h in hits]
            per_q[r["id"]] = need_scores(r, ranked_all[r["id"]], prices)
        results[name] = {"per_query": per_q, "ranked": ranked_all,
                         "latency_ms": {"p50": percentile(lat, 50), "p95": percentile(lat, 95)}}
        print(f"{name:14} done ({len(rows)} queries, nDCG@10 {mean([v['ndcg@10'] for v in per_q.values()]):.3f})")

    metrics = ["ndcg@10", "p@3", "strict_p@3", "hit@3", "strict_p@9", "fill@9", "in_budget@3"]

    def agg(cfg: str, subset: list[dict[str, Any]]) -> dict[str, float | None]:
        pq = results[cfg]["per_query"]
        return {m: mean([pq[r["id"]][m] for r in subset]) for m in metrics} | {"n": len(subset)}

    def fmt(v: float | None, m: str) -> str:
        return "n/a" if v is None else f"{v:.3f}" if m == "ndcg@10" else f"{100 * v:.1f}"

    groups = sorted({r["group"] for r in rows})
    summary = {c: {"all": agg(c, rows),
                   **{f"group:{g}": agg(c, [r for r in rows if r["group"] == g]) for g in groups}}
               for c in args.configs}
    type_random = mean([need_scores(r, [], prices)["type_random"] for r in rows])

    lines = [f"## Retrieval, need-based set — {args.split} ({len(rows)} queries; groups "
             f"{ {g: sum(r['group'] == g for r in rows) for g in groups} }; price filter "
             f"{'OFF' if args.no_price_filter else 'on'})\n",
             table(["config", "nDCG@10", "P@3", "strict P@3", "Hit@3", "strict P@9", "fill@9", "in budget@3",
                    "p50 ms", "p95 ms"],
                   [[c] + [fmt(summary[c]["all"][m], m) for m in metrics]
                    + [f"{results[c]['latency_ms']['p50']:.0f}", f"{results[c]['latency_ms']['p95']:.0f}"]
                    for c in args.configs]),
             f"\ntype-random baseline (3 random products of the right type): strict P@3 = {100 * type_random:.1f}\n"]
    for title, keys in (("group", [f"group:{g}" for g in groups]),):
        lines += [f"\n### nDCG@10 / strict P@3 by {title}\n",
                  table(["config"] + [f"{k.split(':')[1]} (n={summary[args.configs[0]][k]['n']})" for k in keys],
                        [[c] + [f"{fmt(summary[c][k]['ndcg@10'], 'ndcg@10')} / {fmt(summary[c][k]['strict_p@3'], 'p')}"
                                for k in keys] for c in args.configs])]
    deltas = {}
    if API_CONFIG in results:
        base = [results[API_CONFIG]["per_query"][r["id"]]["ndcg@10"] for r in rows]
        drows = []
        for c in args.configs:
            if c == API_CONFIG:
                continue
            other = [results[c]["per_query"][r["id"]]["ndcg@10"] for r in rows]
            d, lo, hi = paired_delta_ci(other, base)
            deltas[c] = {"delta_ndcg": d, "ci95": [lo, hi]}
            drows.append([c, f"{d:+.3f}", f"[{lo:+.3f}, {hi:+.3f}]", "yes" if lo > 0 or hi < 0 else "no"])
        lines += [f"\n### nDCG@10 vs {API_CONFIG} (paired bootstrap over queries)\n",
                  table(["config", "delta", "95% CI", "significant"], drows)]
    lines.append("\nGrades: 2 = right type and the listing states every requirement, 1 = right type only, 0 = other. "
                 "Labels are rule-based from title + features (one author) and hand-reviewed on a sample.")
    text = "\n".join(lines)
    print("\n" + text)
    suffix = "_nofilter" if args.no_price_filter else ""
    out = RESULTS / f"retrieval_needs_{args.tag}{suffix}_{args.split}.json"
    write_json(out, {"tag": args.tag, "split": args.split, "price_filter": not args.no_price_filter,
                     "needs_sha256": sha256_file(path)[:12],
                     "summary": summary, "type_random_strict_p@3": type_random, "delta_vs_api": deltas,
                     "results": results})
    out.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(f"saved {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=["dev", "test", "all"], default="all")
    ap.add_argument("--tag", default="baseline")
    ap.add_argument("--configs", nargs="+", default=list(CONFIGS), choices=list(CONFIGS))
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dataset", choices=["lookup", "needs"], default="lookup",
                    help="lookup = retrieval.jsonl (name / typo / type), needs = retrieval_needs.jsonl (graded)")
    ap.add_argument("--no-price-filter", action="store_true", help="needs set: do not pass max_price to Qdrant")
    args = ap.parse_args()
    if args.dataset == "needs":
        run_needs(args)
        return

    from services.rag.retrieval.retriever import RAGRetriever    # loads the models + opens Qdrant
    rows = [r for r in read_jsonl(DATA / "retrieval.jsonl") if args.split in ("all", r["split"])]
    rows = rows[: args.limit or None]
    retriever = RAGRetriever()
    k = min(10, settings.MAX_TOP_K)
    retriever.search("warm up", top_k=k)                          # first call loads / compiles: not timed

    results: dict[str, Any] = {}
    for name in args.configs:
        mode, rerank = CONFIGS[name]
        ranked, lat = {}, []
        for r in rows:
            t0 = time.perf_counter()
            hits = retriever.search(r["query"], top_k=k, mode=mode, rerank=rerank)
            lat.append((time.perf_counter() - t0) * 1000)
            ranked[r["id"]] = [h["asin"] for h in hits]
        results[name] = {"metrics": metrics_for(rows, ranked),
                         "latency_ms": {"p50": percentile(lat, 50), "p95": percentile(lat, 95)},
                         "ranked": ranked}
        print(f"{name:14} done ({len(rows)} queries, p50 {percentile(lat, 50):.0f} ms)")

    def cell(cfg: str, kind: str, metric: str) -> str:
        v = results[cfg]["metrics"].get(kind, {}).get(metric)
        return "n/a" if v is None else f"{100 * v:.1f}" if metric != "mrr@10" else f"{v:.3f}"

    n_by = {kind: sum(1 for r in rows if r["kind"] == kind) for kind in ("name", "typo", "type")}
    text = "\n".join([
        f"## Retrieval — {args.split} ({len(rows)} queries: {n_by})\n",
        table(["config", "name R@1", "name R@5", "name R@9", "name MRR", "typo R@5", "typo R@9", "type P@3",
               "type P@5", "type P@9", "p50 ms", "p95 ms"],
              [[c, cell(c, "name", "recall@1"), cell(c, "name", "recall@5"), cell(c, "name", "recall@9"),
                cell(c, "name", "mrr@10"), cell(c, "typo", "recall@5"), cell(c, "typo", "recall@9"),
                cell(c, "type", "precision@3"), cell(c, "type", "precision@5"), cell(c, "type", "precision@9"),
                f"{results[c]['latency_ms']['p50']:.0f}", f"{results[c]['latency_ms']['p95']:.0f}"]
               for c in args.configs]),
        "\nR = recall (%), MRR@10 in [0, 1], P@k = precision of the top k (%). The API uses hybrid+rerank and fetches "
        "9 candidates when a product is named or a list is shown: name R@9 and type P@9 are what its code works with, "
        "type P@3 is the list the customer sees (before code re-ranking)."])
    print("\n" + text)
    path = RESULTS / f"retrieval_{args.tag}_{args.split}.json"
    write_json(path, {"tag": args.tag, "split": args.split, "results": results})
    (RESULTS / f"retrieval_{args.tag}_{args.split}.md").write_text(text + "\n", encoding="utf-8")
    print(f"saved {path}")


if __name__ == "__main__":
    main()
