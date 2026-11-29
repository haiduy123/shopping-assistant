from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import (DATA, RESULTS, ci_str, pct, percentile, read_jsonl, settings, table,  # noqa: E402
                                   wilson, write_json)
from evaluation.rag.compare import mcnemar_exact  # noqa: E402
from evaluation.rag.eval_nlu import count_failures, preflight, price_lookup, report, run_case  # noqa: E402
from evaluation.rag.scoring import summarize  # noqa: E402

OOD_FILE = DATA / "nlu_ood.jsonl"


def paired_vs_template(tag: str, ood_records: list[dict], column: str = "pipeline") -> dict | None:
    path = RESULTS / f"nlu_{tag}_test.json"
    if not path.exists():
        return None
    tmpl = {r["id"]: bool(r[column]["all_ok"]) for r in json.loads(path.read_text(encoding="utf-8"))["records"]}
    ood = {r["id"]: bool(r[column]["all_ok"]) for r in ood_records}
    ids = sorted(set(tmpl) & set(ood))
    b = sum(1 for i in ids if not tmpl[i] and ood[i])
    c = sum(1 for i in ids if tmpl[i] and not ood[i])
    return {"n": len(ids), "template_ok": sum(tmpl[i] for i in ids), "ood_ok": sum(ood[i] for i in ids),
            "fixed_by_new_wording": b, "broken_by_new_wording": c, "mcnemar_p": mcnemar_exact(b, c),
            "broken_ids": [i for i in ids if tmpl[i] and not ood[i]]}


def summary_table() -> str:
    rows = []
    for path in sorted(RESULTS.glob("nlu_*-ood_test.json")):
        r = json.loads(path.read_text(encoding="utf-8"))
        tag = r["tag"].removesuffix("-ood")
        p = r.get("paired_vs_template") or paired_vs_template(tag, r["records"])
        n = r["summary"]["pipeline"]["n"]
        ok = r["summary"]["pipeline"]["all_ok"]
        if p:
            gap = 100 * (p["ood_ok"] - p["template_ok"]) / p["n"]
            rows.append([tag, r["model"], "yes" if r.get("few_shot") else "no", pct(p["template_ok"], p["n"]),
                         f"{pct(ok, n)} {ci_str(*wilson(ok, n))}", f"{gap:+.1f}",
                         f"{p['broken_by_new_wording']} / {p['fixed_by_new_wording']}", f"{p['mcnemar_p']:.3f}"])
        else:
            rows.append([tag, r["model"], "yes" if r.get("few_shot") else "no", "-",
                         f"{pct(ok, n)} {ci_str(*wilson(ok, n))}", "-", "-", "-"])
    text = ("## NLU: template wording vs new wording (same 150 cases, same gold; model + code checks)\n\n"
            + table(["config", "model", "few-shot", "template wording", "new wording [95% CI]", "gap (points)",
                     "broken / fixed by new wording", "McNemar p"], rows)
            + "\n\nThe LoRA was trained on the template wording; the other configs never saw it. A gap near 0 means "
              "the config does not depend on the wording it was tuned or trained on.")
    return text


async def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", help="config name, e.g. lora / base-fewshot (results: nlu_<tag>-ood_test.json)")
    ap.add_argument("--model", default=os.getenv("NLU_MODEL", settings.LLM_MODEL))
    ap.add_argument("--base-url", default=settings.LLM_BASE_URL)
    ap.add_argument("--concurrency", type=int, default=1, help="1 = latency comparable with run_suite's test runs")
    ap.add_argument("--table", action="store_true", help="only print / save the table of all configs")
    args = ap.parse_args()

    if args.table:
        text = summary_table()
        print(text)
        (RESULTS / "nlu_ood_summary.md").write_text(text + "\n", encoding="utf-8")
        print(f"saved {RESULTS / 'nlu_ood_summary.md'}")
        return
    if not args.tag:
        sys.exit("--tag is required (or --table)")
    if not OOD_FILE.exists():
        sys.exit(f"{OOD_FILE} missing: run python evaluation/ood/build_nlu_ood.py")

    from services.rag.agent.nlu import NLU
    cases = read_jsonl(OOD_FILE)
    preflight(args.base_url, settings.LLM_API_KEY, args.model)
    nlu = NLU(args.base_url, settings.LLM_API_KEY, args.model)
    errors = count_failures(nlu)
    prices = price_lookup()
    sem = asyncio.Semaphore(args.concurrency)
    t0 = time.perf_counter()
    records = list(await asyncio.gather(*(run_case(nlu, c, prices, sem, True) for c in cases)))
    if errors and len(errors) > 0.05 * len(cases):
        sys.exit(f"{len(errors)} model calls failed (e.g. {errors[0]}): results NOT saved")

    text = report(records, "out-of-template", 0)
    tag = f"{args.tag}-ood"
    pv = paired_vs_template(args.tag, records)
    if pv:
        text += (f"\n\n### Same {pv['n']} cases, template wording ({args.tag}) -> new wording\n\n"
                 f"fully correct: {pct(pv['template_ok'], pv['n'])} -> {pct(pv['ood_ok'], pv['n'])} | broken by the new "
                 f"wording {pv['broken_by_new_wording']}, fixed {pv['fixed_by_new_wording']} | McNemar exact p = "
                 f"{pv['mcnemar_p']:.3f}" + (f"\nbroken: {', '.join(pv['broken_ids'][:30])}" if pv["broken_ids"] else ""))
    else:
        text += f"\n\n(no results/…/nlu_{args.tag}_test.json: run the template test for this config to get the gap)"
    print(text)
    print(f"\n{len(records)} cases in {time.perf_counter() - t0:.0f}s | model {args.model} | few-shot "
          f"{len(nlu.prefix) > 1}")
    path = RESULTS / f"nlu_{tag}_test.json"
    write_json(path, {"tag": tag, "split": "test", "dataset_file": OOD_FILE.name, "model": args.model,
                      "history": True, "concurrency": args.concurrency, "few_shot": len(nlu.prefix) > 1,
                      "failed_calls": len(errors), "paired_vs_template": pv,
                      "summary": {"model": summarize(records, "model"), "pipeline": summarize(records, "pipeline")},
                      "latency_ms": {"p50": percentile([r["latency_ms"] for r in records], 50),
                                     "p95": percentile([r["latency_ms"] for r in records], 95)},
                      "records": records})
    path.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(f"saved {path}")


if __name__ == "__main__":
    asyncio.run(main())
