"""
Paired comparison of two runs on the SAME cases: is B really better than A, or is it noise?

    python evaluation/rag/compare.py --kind conv --a lora --b merged            # conversations, test split
    python evaluation/rag/compare.py --kind nlu  --a base-fewshot --b lora      # NLU, model + code checks
    python evaluation/rag/compare.py --kind nlu  --a base-fewshot --b lora --column model

With 60 conversations one conversation is 1.7 points, so "+2 conversations" can be noise. Both runs saw the same
cases, so only the DISAGREEING cases carry information: b = A wrong / B right, c = A right / B wrong.
McNemar's exact test asks whether b vs c is more lopsided than a coin flip. Also lists which cases flipped, so you
can read WHY (a change that fixes the error type it was made for, and breaks nothing, is the real evidence).
Refuses to compare runs built on different datasets; warns when the code differs in more than the experiment.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import RESULTS  # noqa: E402


def mcnemar_exact(b: int, c: int) -> float:
    """Two-sided exact McNemar p-value: P(as lopsided as observed | each disagreement is a fair coin)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def load(kind: str, tag: str, split: str) -> dict:
    path = RESULTS / f"{kind}_{tag}_{split}.json"
    if not path.exists():
        raise SystemExit(f"{path} not found")
    return json.loads(path.read_text(encoding="utf-8"))


def outcomes(kind: str, run: dict, column: str) -> dict[str, bool]:
    if kind == "nlu":
        return {r["id"]: bool(r[column]["all_ok"]) for r in run["records"]}
    return {c["id"]: bool(c["ok"]) for c in run["conversations"]}


def turn_outcomes(run: dict) -> dict[str, bool]:
    return {f"{c['id']}#{i}": bool(t["ok"]) for c in run["conversations"] for i, t in enumerate(c["turns"], 1)}


def paired(a: dict[str, bool], b: dict[str, bool]) -> tuple[int, int, int, int, list[str], list[str]]:
    ids = sorted(set(a) & set(b))
    fixed = [i for i in ids if not a[i] and b[i]]
    broken = [i for i in ids if a[i] and not b[i]]
    return len(ids), sum(a[i] for i in ids), sum(b[i] for i in ids), len(fixed), fixed, broken


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kind", choices=["nlu", "conv"], required=True)
    ap.add_argument("--a", required=True, help="tag of the reference run")
    ap.add_argument("--b", required=True, help="tag of the new run")
    ap.add_argument("--split", choices=["dev", "test"], default="test")
    ap.add_argument("--column", choices=["pipeline", "model"], default="pipeline", help="NLU only")
    args = ap.parse_args()

    ra, rb = load(args.kind, args.a, args.split), load(args.kind, args.b, args.split)
    ma, mb = ra.get("manifest", {}), rb.get("manifest", {})
    if ma.get("dataset") != mb.get("dataset"):
        raise SystemExit(f"different datasets ({ma.get('dataset')} vs {mb.get('dataset')}): not comparable")
    lines = [f"## {args.kind} {args.split}: {args.a} (A) vs {args.b} (B)"
             + (f", column {args.column}" if args.kind == "nlu" else "") + "\n",
             f"dataset {ma.get('dataset')} | code A {ma.get('code', {}).get('all')} | code B "
             f"{mb.get('code', {}).get('all')}"]
    if ma.get("code", {}).get("all") != mb.get("code", {}).get("all"):
        lines.append("NOTE: the code differs between the runs: the difference may come from more than the experiment "
                     f"(services {ma.get('code', {}).get('services')} vs {mb.get('code', {}).get('services')}).")

    def block(name: str, a: dict[str, bool], b: dict[str, bool]) -> None:
        n, ka, kb, _, fixed, broken = paired(a, b)
        p = mcnemar_exact(len(fixed), len(broken))
        verdict = "significant at 5%" if p < 0.05 else "NOT significant: could be noise"
        lines.extend([f"\n### {name}: A {ka}/{n} -> B {kb}/{n} ({100 * (kb - ka) / n:+.1f} points)",
                      f"fixed by B: {len(fixed)} | broken by B: {len(broken)} | McNemar exact p = {p:.3f} ({verdict})"])
        if fixed:
            lines.append("  fixed : " + ", ".join(fixed[:20]) + (" ..." if len(fixed) > 20 else ""))
        if broken:
            lines.append("  broken: " + ", ".join(broken[:20]) + (" ..." if len(broken) > 20 else ""))

    block("conversations (task success)" if args.kind == "conv" else "cases (fully correct)",
          outcomes(args.kind, ra, args.column), outcomes(args.kind, rb, args.column))
    if args.kind == "conv":
        block("turns (not independent within a conversation: read the p-value as optimistic)",
              turn_outcomes(ra), turn_outcomes(rb))
    text = "\n".join(lines)
    print(text)
    out = RESULTS / f"compare_{args.kind}_{args.a}_vs_{args.b}_{args.split}.md"
    out.write_text(text + "\n", encoding="utf-8")
    print(f"\nsaved {out}")


if __name__ == "__main__":
    main()
