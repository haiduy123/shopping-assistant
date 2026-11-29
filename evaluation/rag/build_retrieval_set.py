"""
Build the retrieval evaluation set from YOUR catalog: eval/data/retrieval.jsonl

    python eval/build_retrieval_set.py                # ~200 queries
    python eval/build_retrieval_set.py --products 60

Three kinds of queries:
  name      a customer names one product ("PowerXL air fryer")            relevant = that ASIN
  typo      the same name with one typo in the brand ("PowerXK air fryer")  relevant = that ASIN
  type      a product type, plain or with a feature ("yoga mat", "non-slip yoga mat")
            relevant = every product whose TITLE has the type words (and the feature words, when given)
name / typo are scored with Recall@k and MRR (is THE product found, how high); type with Precision@5 (are the
top 5 really that kind of product: a "watch band" in a "watch" search is a miss).
"""
from __future__ import annotations

import argparse
import random
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.build_nlu_set import TYPES  # noqa: E402
from evaluation.rag.common import DATA, customer_name, in_name, products, words, write_jsonl  # noqa: E402


def typo(name: str, rng: random.Random) -> str:
    """One typo in the first (brand) word: swap two letters or drop one."""
    first, _, rest = name.partition(" ")
    if len(first) < 4:
        return name
    i = rng.randrange(1, len(first) - 2)
    if rng.random() < 0.5:
        first = first[:i] + first[i + 1] + first[i] + first[i + 2:]
    else:
        first = first[:i] + first[i + 1:]
    return f"{first} {rest}".strip()


def build(n_products: int, seed: int, clean_types: bool = True) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    cat = products()
    named: list[tuple[str, dict, str]] = []
    for t in TYPES:
        tw = words(t)
        for p in cat.values():
            if (tw <= words(p["title"]) and (not clean_types or in_name(t, p["title"]))
                    and (n := customer_name(p["asin"], t, cat))):
                named.append((t, p, n))
    rng.shuffle(named)
    rows: list[dict[str, Any]] = []
    for i, (t, p, name) in enumerate(named[:n_products]):
        split = "dev" if i % 3 == 0 else "test"
        rows.append({"id": f"name-{i}", "split": split, "kind": "name", "query": name, "relevant": [p["asin"]],
                     "type": t})
        bad = typo(name, rng)
        if bad != name:
            rows.append({"id": f"typo-{i}", "split": split, "kind": "typo", "query": bad, "relevant": [p["asin"]],
                         "type": t})
    for i, (t, feats) in enumerate(sorted(TYPES.items())):
        split = "dev" if i % 3 == 0 else "test"
        tw = words(t)
        relevant = [a for a, p in cat.items() if tw <= words(p["title"])]
        rows.append({"id": f"type-{i}", "split": split, "kind": "type", "query": t, "relevant": relevant, "type": t})
        for j, f in enumerate(feats):
            fw = words(f)
            rel = [a for a in relevant if fw <= words(cat[a]["title"])]
            if len(rel) >= 3:                                   # enough products have it in the title
                rows.append({"id": f"type-{i}-{j}", "split": split, "kind": "type", "query": f"{f} {t}",
                             "relevant": rel, "type": t})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--products", type=int, default=80, help="products for name / typo queries")
    ap.add_argument("--seed", type=int, default=2913, help="v1 used 5")
    ap.add_argument("--out", type=Path, default=DATA / "retrieval.jsonl")
    ap.add_argument("--loose-types", action="store_true", help="v1 behaviour: type words anywhere in the title")
    args = ap.parse_args()
    rows = build(args.products, args.seed, clean_types=not args.loose_types)
    write_jsonl(args.out, rows)
    kinds = {k: sum(1 for r in rows if r["kind"] == k) for k in ("name", "typo", "type")}
    print(f"{len(rows)} queries {kinds} -> {args.out}")


if __name__ == "__main__":
    main()
