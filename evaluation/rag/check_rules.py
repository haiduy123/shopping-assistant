"""
Property check of the code-level NLU checks (no GPU, no vLLM, ~2 s):

    python eval/check_rules.py            # dev + test
    python eval/check_rules.py --split dev

For every case it builds the IDEAL model answer from the gold label and checks two things:
  1. gold labels are reachable: the ideal answer, through dialogue.resolve(), scores 100%
     (a failure here means a wrong gold label in the dataset);
  2. the code checks do no harm: the full NLU pipeline (regex pre-checks + code checks) run on the ideal answer
     still scores 100%. A failure here is a BUG IN THE CODE CHECKS: they break an answer the model got right
     (e.g. dropping a quantity they do not recognise, or reading a model number like "RK952" as a promo code).

Run it after every change to nlu.py / dialogue.py, like a unit test over the whole dataset.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from collections import Counter
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import DATA, read_jsonl  # noqa: E402
from evaluation.rag.eval_nlu import _Replay, price_lookup  # noqa: E402
from evaluation.rag.scoring import score  # noqa: E402
from services.rag.agent.dialogue import DialogueState  # noqa: E402
from services.rag.agent.nlu import Understanding  # noqa: E402


def ideal_answer(case: dict[str, Any]) -> Understanding:
    """What a perfect NLU model would return for this case."""
    g, st = case["gold"], case["state"]
    u: dict[str, Any] = {"intents": g["intents"][0],
                         **{k: v for k, v in g["slots"].items() if v not in (None, False, "*")}}
    target, options = g["target"], [o["asin"] for o in st["options"]]
    current = st["discussed"][-1]["asin"] if st["discussed"] else None
    if target["kind"] == "asins":
        a = target["asins"]
        if len(a) == 1 and a[0] == current:
            u["product_ref"] = "last"
        elif len(a) == 1 and a[0] in options:
            u["product_ref"] = f"option_{options.index(a[0]) + 1}"
        elif sorted(a) == sorted(options):
            u["product_ref"] = "all_options"
        elif all(x in options for x in a):
            u["compare_refs"] = [f"option_{options.index(x) + 1}" for x in a]
        else:
            u.update(product_ref="none", mentioned=a)      # products of the conversation named in the message
    elif target["kind"] == "name":
        u.update(product_ref="new", product_name=" ".join(target["words"]))
    elif target["kind"] == "list":
        u.update(product_ref="none") if g["slots"].get("wants_more") else u.update(product_ref="new",
                                                                                   product_name="products")
    else:
        u["product_ref"] = "none"
    return Understanding(**u)


async def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=["dev", "test", "all"], default="all")
    args = ap.parse_args()
    splits = ["dev", "test"] if args.split == "all" else [args.split]
    prices = price_lookup()
    gold_bad, harmed = [], []
    n = 0
    for split in splits:
        for case in read_jsonl(DATA / f"nlu_{split}.jsonl"):
            n += 1
            u = ideal_answer(case)
            if not (await score(case, u, prices))["all_ok"]:
                gold_bad.append(case)
                continue
            full = await _Replay(u).understand(case["message"], DialogueState.from_dict(case["state"]),
                                               case["history"])
            s = await score(case, full, prices)
            if not s["all_ok"]:
                what = ([] if s["intents_ok"] else [f"intents -> {full.intents}"]) + \
                       ([] if s["target_ok"] else [f"target -> {s['resolved']['asins'] or 'no product'}"]) + \
                       [f"{k}: {v['want']!r} -> {v['have']!r}" for k, v in s["slots"].items() if not v["ok"]]
                harmed.append((case, what))

    print(f"1. gold labels reachable: {n - len(gold_bad)}/{n}")
    for c in gold_bad:
        print(f"   WRONG GOLD? [{c['id']}] {c['message']!r}")
    print(f"2. code checks keep a correct answer correct: {n - len(gold_bad) - len(harmed)}/{n - len(gold_bad)}")
    for c, what in harmed:
        print(f"   [{c['id']}] {c['message']!r}: {'; '.join(what)}")
    if harmed:
        print("   by category:", dict(Counter(c["category"] for c, _ in harmed)))
    return 1 if gold_bad or harmed else 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
