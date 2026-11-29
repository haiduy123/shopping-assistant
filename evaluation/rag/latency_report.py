"""
Latency per stage from the API's Prometheus endpoint (the chat_stage_seconds histogram), since the API started.

    python eval/latency_report.py                        # http://localhost:8000/metrics
    python eval/latency_report.py --url http://localhost:8000 --save

Run it right after eval/eval_conversations.py (or after a load test) to get p50 / p95 per stage:
  nlu        the NLU model call (+ code checks)
  retrieval  resolve + search + finalize (Qdrant + reranker)
  agent      tools + the LLM writing the answer (0 LLM time when the answer is written by code)
Quantiles come from histogram buckets (linear interpolation inside a bucket), so they are estimates;
eval_conversations.py also reports exact client-side numbers.
"""
from __future__ import annotations

import argparse
import re
import sys
import urllib.request
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import RESULTS, table  # noqa: E402

_LINE = re.compile(r'^chat_stage_seconds_bucket\{(?P<labels>[^}]*)\}\s+(?P<value>[\d.e+-]+)$')


def parse_buckets(text: str) -> dict[str, list[tuple[float, float]]]:
    """stage -> [(upper bound in s, cumulative count)], sorted by bound."""
    out: dict[str, list[tuple[float, float]]] = defaultdict(list)
    for line in text.splitlines():
        m = _LINE.match(line.strip())
        if not m:
            continue
        labels = dict(re.findall(r'(\w+)="([^"]*)"', m.group("labels")))
        le = float("inf") if labels.get("le") == "+Inf" else float(labels["le"])
        out[labels.get("stage", "?")].append((le, float(m.group("value"))))
    return {k: sorted(v) for k, v in out.items()}


def quantile(buckets: list[tuple[float, float]], q: float) -> float | None:
    """Prometheus-style histogram_quantile (q in 0..1), in seconds."""
    total = buckets[-1][1] if buckets else 0
    if not total:
        return None
    rank, prev_le, prev_c = q * total, 0.0, 0.0
    for le, c in buckets:
        if c >= rank:
            if le == float("inf"):
                return prev_le
            return prev_le + (le - prev_le) * ((rank - prev_c) / (c - prev_c) if c > prev_c else 0)
        prev_le, prev_c = le, c
    return prev_le


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--save", action="store_true", help="also write eval/results/latency.md")
    args = ap.parse_args()
    with urllib.request.urlopen(f"{args.url}/metrics", timeout=10) as r:      # noqa: S310 (local URL)
        text = r.read().decode()
    buckets = parse_buckets(text)
    if not buckets:
        raise SystemExit("No chat_stage_seconds samples yet: send some chats first (eval_conversations.py).")
    rows = []
    for stage, b in sorted(buckets.items()):
        p50, p95 = quantile(b, 0.5), quantile(b, 0.95)
        rows.append([stage, int(b[-1][1]), f"{1000 * p50:.0f}" if p50 is not None else "n/a",
                     f"{1000 * p95:.0f}" if p95 is not None else "n/a"])
    out = "## Latency per stage (Prometheus histogram, ms)\n\n" + table(["stage", "samples", "p50", "p95"], rows)
    print(out)
    if args.save:
        RESULTS.mkdir(parents=True, exist_ok=True)
        (RESULTS / "latency.md").write_text(out + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
