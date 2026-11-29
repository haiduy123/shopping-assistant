"""
Scoring of one NLU case (no model, no GPU: unit-tested in tests/test_eval.py).

A prediction (an Understanding) is scored on three things:
  intents  the set of intents equals one of the accepted sets;
  target   what the code does with it: the Understanding goes through dialogue.resolve() with the case's state, and
           the plan must point at the right products (asins), keep the product name (name), list products (list),
           or point at no product (none). This scores product_ref, product_name, compare_refs and mentioned by
           their EFFECT, so "last" and "option_1" both count when they mean the same product;
  slots    quantity, city (by delivery hub), promo_code, order_id, max_price, for_whom, wants_more.
A slot is "hallucinated" when the gold value is empty but the prediction has one (a code the customer never said,
a city copied from the history), and "missed" when the customer said it but the prediction is empty.
"""
from __future__ import annotations

from typing import Any

from services.rag.agent.dialogue import DialogueState, hub_for, resolve
from services.rag.agent.nlu import Understanding

SLOTS = ("quantity", "city", "promo_code", "order_id", "max_price", "for_whom", "wants_more")


def _words(text: str | None) -> set[str]:
    from evaluation.rag.common import words
    return words(text or "")


def norm_slot(name: str, value: Any) -> Any:
    """Compare slots by meaning: city by hub ("Saigon" == "SG_HUB"), codes upper-case, empty -> None."""
    if value in (None, "", [], False) and name != "wants_more":
        return None
    if name == "city":
        return hub_for(str(value)) or str(value).strip().lower()
    if name in ("promo_code", "order_id"):
        return str(value).strip().upper()
    if name == "max_price":
        return float(value)
    if name == "quantity":
        return int(value)
    if name == "wants_more":
        return bool(value)
    return value


def name_ok(gold: dict[str, Any], texts: list[str | None]) -> bool:
    """The name was kept: its key words (brand / model, e.g. "powerxl" in "PowerXL air fryer") are all in one of
    the texts the code uses (product_name, browse topic, title of the product it picked)."""
    key = set().union(*(_words(k) for k in gold.get("key") or gold["words"]))     # same stemming as the texts
    return any(key <= _words(t) for t in texts if t)


async def target_of(u: Understanding, state: dict[str, Any], prices) -> dict[str, Any]:
    """What the code makes of this Understanding (dialogue.resolve, before any search)."""
    plan, st = await resolve(u, DialogueState.from_dict(state), prices)
    chosen = [plan.product] if plan.product else list(plan.products)
    return {"asins": sorted(p["asin"] for p in chosen), "product_name": plan.product_name, "topic": st.topic,
            "titles": [p["title"] for p in chosen], "browse": plan.browse,
            "code_reply": plan.reply is not None and not set(u.intents) & {"smalltalk", "handoff"}}


def target_correct(gold: dict[str, Any], got: dict[str, Any]) -> bool:
    kind = gold["kind"]
    if kind == "asins":
        return got["asins"] == sorted(gold["asins"]) and not got["browse"]
    if kind == "name":
        return name_ok(gold, [got["product_name"], got["topic"], *got["titles"]])
    if kind == "list":
        return got["browse"]
    return not got["asins"] and not got["browse"] and got["product_name"] is None   # "none"


async def score(case: dict[str, Any], u: Understanding, prices) -> dict[str, Any]:
    g = case["gold"]
    pred_intents = sorted(set(u.intents))
    intents_ok = any(pred_intents == sorted(set(s)) for s in g["intents"])
    got = await target_of(u, case["state"], prices)
    target_ok = target_correct(g["target"], got)
    slots: dict[str, dict[str, Any]] = {}
    for name in SLOTS:
        want = g["slots"].get(name)
        if want == "*":
            continue
        have = norm_slot(name, getattr(u, name))
        want_n = norm_slot(name, want)
        empty_want = want_n in (None, False)
        empty_have = have in (None, False)
        slots[name] = {"ok": have == want_n, "hallucinated": empty_want and not empty_have,
                       "missed": not empty_want and empty_have, "want": want_n, "have": have}
    return {"intents_ok": intents_ok, "target_ok": target_ok, "slots": slots,
            "all_ok": intents_ok and target_ok and all(s["ok"] for s in slots.values()),
            "pred": {"intents": u.intents, "product_ref": u.product_ref, "product_name": u.product_name,
                     "compare_refs": list(u.compare_refs), "mentioned": list(u.mentioned),
                     **{s: getattr(u, s) for s in SLOTS}},
            "resolved": got}


def summarize(records: list[dict[str, Any]], column: str) -> dict[str, Any]:
    """Aggregate scores of one column ("model" or "pipeline") over records."""
    rows = [r[column] for r in records]
    n = len(rows)
    out: dict[str, Any] = {"n": n,
                           "all_ok": sum(r["all_ok"] for r in rows),
                           "intents_ok": sum(r["intents_ok"] for r in rows),
                           "target_ok": sum(r["target_ok"] for r in rows), "slots": {}}
    for name in SLOTS:
        scored = [r["slots"][name] for r in rows if name in r["slots"]]
        out["slots"][name] = {"n": len(scored), "ok": sum(s["ok"] for s in scored),
                              "said": sum(1 for s in scored if s["want"] not in (None, False)),
                              "not_said": sum(1 for s in scored if s["want"] in (None, False)),
                              "hallucinated": sum(s["hallucinated"] for s in scored),
                              "missed": sum(s["missed"] for s in scored)}
    return out
