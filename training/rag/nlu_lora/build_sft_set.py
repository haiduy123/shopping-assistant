from __future__ import annotations

import argparse
import asyncio
import json
import random
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from evaluation.rag.build_nlu_set import CITIES, TEMPLATES, TYPES, Builder, real_log_cases  # noqa: E402
from evaluation.rag.check_rules import ideal_answer  # noqa: E402
from evaluation.rag.common import DATA, read_jsonl, words, write_jsonl  # noqa: E402
from evaluation.rag.eval_nlu import _Replay, price_lookup  # noqa: E402
from evaluation.rag.scoring import score  # noqa: E402
from services.rag.agent.dialogue import DialogueState  # noqa: E402
from services.rag.agent.nlu import NLU_SYSTEM, Understanding, _user_turn, state_summary  # noqa: E402

OUT = Path(__file__).resolve().parent / "data"

# extra phrasings for training only (same placeholders as the category's templates; never a test template)
EXTRA: dict[str, list[str]] = {
    "browse_type": ["got any {types}?", "i want to buy a {type}", "which {types} do you carry?"],
    "browse_who": ["a {type} for {who}, any suggestions?", "shopping for {who}, need a {type}"],
    "browse_price": ["{types} under ${price} please", "my budget is ${price} for a {type}"],
    "browse_feature": ["need a {type} with {feat}", "{feat} {types} please"],
    "browse_more": ["more please", "show me other ones", "got anything else?"],
    "info_name": ["can you describe the {name}?", "info about the {name}", "is the {name} any good?"],
    "info_last_feature": ["does it come with {feat}?", "is that one {feat}?"],
    "info_list_all": ["which ones have {feat}?", "do they all have {feat}?"],
    "pick_option": ["let's go with the {ord} one", "number {num} please", "option {num}"],
    "info_after_pick": ["is that {feat}?", "does that one have {feat}?"],
    "price_last": ["how much?", "what's the total cost?", "cost?"],
    "price_city_qty": ["{n} units to {city}, total?", "send {n} to {city}, how much?"],
    "promo": ["here's my code {code}", "apply the coupon {code}"],
    "change_qty": ["{n} please", "make that {n}", "I'll take {n} instead", "no wait, {n}"],
    "change_city": ["ship it to {city} instead", "how about {city}?"],
    "stock_last": ["is it in stock in {city}?", "is there stock?", "are {n} available in {city}?"],
    "back_by_name": ["how much was the {nameA}?", "back to the {nameA}, any stock?"],
    "compare_options": ["compare 2 and 3", "which of these is better?", "1 or 2, which is better?"],
    "compare_named": ["which is better, the {typeA} or the {typeB}?", "{typeA} or {typeB}?"],
    "order_id": ["check {order} please", "where's {order}?"],
    "order_no_id": ["where's my package?", "is my order on the way?"],
    "handoff": ["I need to speak to someone", "my item is damaged, refund please"],
    "smalltalk": ["hey", "thanks a lot", "ok thanks"],
    "off_topic": ["what's the capital of France?", "tell me a story"],
    "greeting_request": ["hey there, do you have {types}?", "hi, I want a {type}"],
}

_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'+-]*")


def span(message: str, want: set[str]) -> str | None:
    """Shortest piece of the message that contains all these words (same normalization as the scorer)."""
    toks = [(m.start(), m.end(), next(iter(words(m.group(0))), "")) for m in _TOKEN.finditer(message)]
    best = None
    for i in range(len(toks)):
        seen: set[str] = set()
        for j in range(i, len(toks)):
            seen.add(toks[j][2])
            if want <= seen:
                if best is None or toks[j][1] - toks[i][0] < best[1] - best[0]:
                    best = (toks[i][0], toks[j][1])
                break
    return message[best[0]:best[1]] if best else None


def product_type(message: str) -> str | None:
    said = words(message)
    found = [t for t in TYPES if words(t) <= said]
    return max(found, key=len) if found else None


def target_json(case: dict[str, Any]) -> dict[str, Any]:
    """What a perfect NLU returns, written the way the customer wrote it (names, cities, features)."""
    u = ideal_answer(case)
    d = u.model_dump(exclude={"mentioned"})
    msg, kind = case["message"], case["gold"]["target"]["kind"]
    if kind == "name":
        d["product_name"] = span(msg, set(case["gold"]["target"]["words"])) or d["product_name"]
    elif kind == "list" and d.get("product_ref") == "new":
        t = product_type(msg)
        d["product_name"] = span(msg, set(words(t))) if t else None
        d["product_ref"] = "new" if d["product_name"] else "none"
    if d.get("city"):                                          # gold is a hub code: write the city as said
        said = next((c for c in CITIES.get(d["city"], []) if c.lower() in msg.lower()), None)
        if said:
            d["city"] = msg[msg.lower().index(said.lower()):][:len(said)]
    d["features"] = [f for fs in TYPES.values() for f in fs if f.lower() in msg.lower()]
    d["features"] = list(dict.fromkeys(d["features"]))
    keep = {"intents", "product_ref"}
    return {k: v for k, v in d.items() if k in keep or v not in (None, False, [], "")}


def example(case: dict[str, Any], target: dict[str, Any]) -> dict[str, Any]:
    st = DialogueState.from_dict(case["state"])
    return {"id": case["id"], "category": case["category"], "messages": [
        {"role": "system", "content": NLU_SYSTEM},
        {"role": "user", "content": _user_turn(state_summary(st), case["message"], case["history"])},
        {"role": "assistant", "content": json.dumps(target, ensure_ascii=False)}]}


def test_asins() -> set[str]:
    out: set[str] = set()
    for c in read_jsonl(DATA / "nlu_test.jsonl"):
        st = c["state"]
        out |= {p["asin"] for p in [*st["options"], *st["discussed"], *st["seen"]]}
        out |= set(c["gold"]["target"].get("asins") or [])
    for c in read_jsonl(DATA / "conversations_test.jsonl"):
        for t in c["turns"]:
            e = t["expect"]
            out |= {a for a in [e.get("product"), *(e.get("products") or [])] if a}
            out |= {x["args"].get("product_id") for x in e.get("tools", []) if x["args"].get("product_id")}
    return out


async def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--per-template", type=int, default=30)
    ap.add_argument("--noise", type=float, default=0.3)
    ap.add_argument("--val", type=float, default=0.1, help="share kept for validation loss")
    args = ap.parse_args()

    test_templates = {tpl for tpls in TEMPLATES.values() for i, tpl in enumerate(tpls) if i % 3 != 0}
    for tpls in EXTRA.values():
        clash = set(tpls) & test_templates
        assert not clash, f"training template equals a test template: {clash}"

    b = Builder(args.seed)
    banned = test_asins()
    b.by_type = {t: [p for p in ps if p["asin"] not in banned] for t, ps in b.by_type.items()}
    b.by_type = {t: ps for t, ps in b.by_type.items() if len(ps) >= 4}
    print(f"product pools without test products: {sum(map(len, b.by_type.values()))} products, "
          f"{len(b.by_type)} types ({len(banned)} test ASINs removed)")

    cases = list(real_log_cases(b.cat))                       # real dev conversations (never in test)
    for category, templates in TEMPLATES.items():
        train_tpls = [t for i, t in enumerate(templates) if i % 3 == 0] + EXTRA.get(category, [])
        for ti, template in enumerate(train_tpls):
            for k in range(args.per_template):
                try:
                    c = b.case(category, template, noise=b.rng.random() < args.noise)
                except (ValueError, IndexError, KeyError):
                    continue
                c.update(id=f"train-{category}-{ti}-{k}", split="train", template=template)
                cases.append(c)

    prices = price_lookup()
    examples, dropped = [], 0
    for c in cases:
        target = target_json(c)
        # checked like the API uses it: model answer -> code checks (mentioned names, slots) -> resolve
        full = await _Replay(Understanding(**target)).understand(c["message"], DialogueState.from_dict(c["state"]),
                                                                 c["history"])
        s = await score(c, full, prices)
        if s["all_ok"]:
            examples.append(example(c, target))
        else:
            dropped += 1
    rng = random.Random(args.seed)
    rng.shuffle(examples)
    n_val = max(1, int(len(examples) * args.val))
    OUT.mkdir(parents=True, exist_ok=True)
    write_jsonl(OUT / "val.jsonl", examples[:n_val])
    write_jsonl(OUT / "train.jsonl", examples[n_val:])
    print(f"{len(examples)} examples ({dropped} dropped: target did not match the gold) -> "
          f"{len(examples) - n_val} train / {n_val} val in {OUT}")
    print("example:", json.dumps(examples[0]["messages"][1:], ensure_ascii=False)[:600])


if __name__ == "__main__":
    asyncio.run(main())
