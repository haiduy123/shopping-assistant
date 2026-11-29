"""
NLU evaluation against the vLLM server (the API does not need to run; vLLM does).

    python evaluation/rag/eval_nlu.py --split dev  --tag baseline     # tune on dev: errors are printed
    python evaluation/rag/eval_nlu.py --split test --tag baseline     # report: no per-case errors printed
    NLU_MODEL=nlu-lora python evaluation/rag/eval_nlu.py --split test --tag lora     # same set, another model / adapter
    python evaluation/rag/eval_nlu.py --split dev --no-history --tag no-history      # experiment: NLU without history

For every case ONE model call is made, then two columns are scored:
  model     the raw JSON from Qwen (what the model alone understood)
  pipeline  NLU.understand(): regex pre-checks + the same model JSON + the code-level checks
            (exactly what the API uses)
The target of both columns goes through dialogue.resolve(), so it scores the EFFECT (which product, a list, ...).

Writes evaluation/rag/results/nlu_<tag>_<split>.json (summary + every case) and prints Markdown tables.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import (DATA, RESULTS, ci_str, pct, percentile, read_jsonl, settings,  # noqa: E402
                                   table, wilson, write_json)
from evaluation.rag.scoring import SLOTS, score, summarize  # noqa: E402
from services.rag.agent.dialogue import DialogueState  # noqa: E402
from services.rag.agent.nlu import NLU, Understanding  # noqa: E402


class _Replay(NLU):
    """NLU whose model call returns a given JSON: runs the pipeline on the model output we already have."""

    def __init__(self, raw: Understanding):  # noqa: D107 (no client: the model is not called again)
        self._raw = raw

    async def _ask_model(self, message: str, state: DialogueState, history: str) -> Understanding:
        return self._raw


def preflight(base_url: str, api_key: str, model: str) -> None:
    """Stop BEFORE running when vLLM is not reachable or does not serve this model (or LoRA adapter).
    Without this, NLU._ask_model() turns every failed call into "unclear" (the API's safe fallback) and the run
    produces meaningless numbers instead of an error."""
    req = urllib.request.Request(f"{base_url.rstrip('/')}/models", headers={"Authorization": f"Bearer {api_key}"})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:          # noqa: S310 (configured local URL)
            served = [m["id"] for m in json.loads(r.read().decode()).get("data", [])]
    except (urllib.error.URLError, OSError, ValueError) as e:
        raise SystemExit(f"vLLM is not reachable at {base_url} ({e}).\n"
                         f"Start it first, e.g.: vllm serve {model} --port 8001") from e
    if model not in served:
        raise SystemExit(f"vLLM at {base_url} does not serve {model!r}. It serves: {served}.\n"
                         "Use --model with one of them (or NLU_MODEL=...), or start vLLM with that model / "
                         "--enable-lora --lora-modules <name>=<path>.")
    print(f"vLLM OK at {base_url}: serving {served}")


def count_failures(nlu: NLU) -> list[str]:
    """Record every failed model call (NLU._ask_model() hides them behind an "unclear" answer)."""
    errors: list[str] = []
    create = nlu.client.chat.completions.create

    async def counted(*args: Any, **kwargs: Any) -> Any:
        try:
            return await create(*args, **kwargs)
        except Exception as e:
            errors.append(f"{type(e).__name__}: {e}"[:200])
            raise
    nlu.client.chat.completions.create = counted
    return errors


def price_lookup():
    from services.rag.integrations.erp_client import MockERPClient
    prices = MockERPClient().list_price_lookup()

    async def lookup(asins: list[str]) -> dict[str, float]:
        return {a: prices[a] for a in asins if a in prices}
    return lookup


async def run_case(nlu: NLU, case: dict[str, Any], prices, sem: asyncio.Semaphore, history: bool) -> dict[str, Any]:
    state = DialogueState.from_dict(case["state"])
    hist = case["history"] if history else ""
    async with sem:
        t0 = time.perf_counter()
        raw = await nlu._ask_model(case["message"], state, hist)
        ms = (time.perf_counter() - t0) * 1000
    full = await _Replay(raw).understand(case["message"], state, hist)
    return {"id": case["id"], "category": case["category"], "source": case["source"], "message": case["message"],
            "latency_ms": round(ms, 1), "fallback": raw.intents == ["unclear"],
            "model": await score(case, raw, prices), "pipeline": await score(case, full, prices),
            "gold": case["gold"]}


def report(records: list[dict[str, Any]], split: str, show_errors: int) -> str:
    m, p = summarize(records, "model"), summarize(records, "pipeline")
    n = m["n"]
    out = [f"## NLU — {split} ({n} cases)\n",
           table(["metric", "model only", "model + code checks"],
                 [["fully correct (intents + target + all slots)", pct(m["all_ok"], n), pct(p["all_ok"], n)],
                  ["  95% CI (Wilson)", ci_str(*wilson(m["all_ok"], n)), ci_str(*wilson(p["all_ok"], n))],
                  ["intents", pct(m["intents_ok"], n), pct(p["intents_ok"], n)],
                  ["target (right product / list / none)", pct(m["target_ok"], n), pct(p["target_ok"], n)],
                  *[[f"slot {s}", pct(m["slots"][s]["ok"], m["slots"][s]["n"]),
                     pct(p["slots"][s]["ok"], p["slots"][s]["n"])] for s in SLOTS]]),
           "\n### Hallucinated / missed slots\n",
           table(["slot", "said in msg", "missed (model)", "missed (+code)", "not said", "invented (model)",
                  "invented (+code)"],
                 [[s, m["slots"][s]["said"], m["slots"][s]["missed"], p["slots"][s]["missed"],
                   m["slots"][s]["not_said"], m["slots"][s]["hallucinated"], p["slots"][s]["hallucinated"]]
                  for s in SLOTS])]
    by_cat: dict[str, list[dict]] = defaultdict(list)
    for r in records:
        by_cat[r["category"]].append(r)
    out += ["\n### Fully correct per category\n",
            table(["category", "n", "model only", "+ code checks"],
                  [[c, len(rs), pct(sum(r["model"]["all_ok"] for r in rs), len(rs)),
                    pct(sum(r["pipeline"]["all_ok"] for r in rs), len(rs))] for c, rs in sorted(by_cat.items())])]
    lat = [r["latency_ms"] for r in records]
    out.append(f"\nNLU model call latency: p50 {percentile(lat, 50):.0f} ms, p95 {percentile(lat, 95):.0f} ms | "
               f"'unclear' answers from the model: {sum(r['fallback'] for r in records)}")
    wrong = [r for r in records if not r["pipeline"]["all_ok"]]
    if show_errors and wrong:
        out.append(f"\n### Pipeline errors ({len(wrong)}, first {min(show_errors, len(wrong))})\n")
        for r in wrong[:show_errors]:
            pl = r["pipeline"]
            bad = [s for s, v in pl["slots"].items() if not v["ok"]]
            out.append(f"- [{r['id']}] {r['message']!r}\n"
                       f"    gold: intents {r['gold']['intents']} target {r['gold']['target']}\n"
                       f"    got : intents {pl['pred']['intents']} ref {pl['pred']['product_ref']} "
                       f"name {pl['pred']['product_name']!r} -> {pl['resolved']['asins'] or pl['resolved']}"
                       + (f"\n    slots wrong: {[(s, pl['slots'][s]['want'], pl['slots'][s]['have']) for s in bad]}"
                          if bad else ""))
    return "\n".join(out)


async def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=["dev", "test"], default="dev")
    ap.add_argument("--tag", default="baseline", help="name of this run (model / prompt / experiment)")
    ap.add_argument("--model", default=os.getenv("NLU_MODEL", settings.LLM_MODEL), help="vLLM model or LoRA name")
    ap.add_argument("--base-url", default=settings.LLM_BASE_URL)
    ap.add_argument("--limit", type=int, default=0, help="only the first N cases (smoke test)")
    ap.add_argument("--concurrency", type=int, default=8,
                    help="parallel calls; latency is only comparable between runs with the SAME value (use 1 for "
                         "per-request latency, run_suite.py does)")
    ap.add_argument("--no-history", action="store_true", help="send no conversation history to the NLU")
    ap.add_argument("--show-errors", type=int, default=None,
                    help="print the first N pipeline errors (default: 25 on dev, 0 on test)")
    args = ap.parse_args()

    cases = read_jsonl(DATA / f"nlu_{args.split}.jsonl")[: args.limit or None]
    preflight(args.base_url, settings.LLM_API_KEY, args.model)
    nlu = NLU(args.base_url, settings.LLM_API_KEY, args.model)
    errors = count_failures(nlu)
    prices = price_lookup()
    sem = asyncio.Semaphore(args.concurrency)
    t0 = time.perf_counter()
    records = await asyncio.gather(*(run_case(nlu, c, prices, sem, not args.no_history) for c in cases))
    secs = time.perf_counter() - t0
    if errors:
        print(f"\n{len(errors)} model call(s) FAILED, e.g. {errors[0]}")
        if len(errors) > 0.05 * len(cases):
            print("More than 5% of the calls failed: results NOT saved (they would measure the outage, not the "
                  "model). Fix vLLM and run again.")
            sys.exit(1)

    show = args.show_errors if args.show_errors is not None else (25 if args.split == "dev" else 0)
    text = report(list(records), args.split, show)
    print(text)
    print(f"\n{len(records)} cases in {secs:.0f}s | model {args.model} | history {'off' if args.no_history else 'on'}")
    path = RESULTS / f"nlu_{args.tag}_{args.split}.json"
    write_json(path, {"tag": args.tag, "split": args.split, "model": args.model, "history": not args.no_history,
                      "concurrency": args.concurrency, "few_shot": len(nlu.prefix) > 1,
                      "failed_calls": len(errors),
                      "summary": {"model": summarize(list(records), "model"),
                                  "pipeline": summarize(list(records), "pipeline")},
                      "latency_ms": {"p50": percentile([r["latency_ms"] for r in records], 50),
                                     "p95": percentile([r["latency_ms"] for r in records], 95)},
                      "records": list(records)})
    (RESULTS / f"nlu_{args.tag}_{args.split}.md").write_text(text + "\n", encoding="utf-8")
    print(f"saved {path}")


if __name__ == "__main__":
    asyncio.run(main())
