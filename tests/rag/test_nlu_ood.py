"""Out-of-template NLU set: rewrites cover the picked cases and keep their slot values."""
from __future__ import annotations

import json
import re

import pytest

from evaluation.ood.paraphrases import OOD
from evaluation.rag.common import DATA


def test_150_rewrites_6_per_category():
    cats = {}
    for cid in OOD:
        cats.setdefault(cid.split("-t")[0], 0)
        cats[cid.split("-t")[0]] += 1
    assert len(OOD) == 150 and set(cats.values()) == {6} and len(cats) == 25


def test_rewrites_keep_slot_values():
    path = DATA / "nlu_test.jsonl"
    if not path.exists():
        pytest.skip("v2 data not built")
    cases = {json.loads(line)["id"]: json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()}
    words = {"two": 2, "three": 3, "four": 4, "five": 5, "hundred": 100}
    for cid, msg in OOD.items():
        slots = cases[cid]["gold"]["slots"]
        low = msg.lower()
        for name in ("promo_code", "order_id"):
            if slots.get(name):
                assert slots[name].lower() in low, (cid, name)
        for name in ("quantity", "max_price"):
            v = slots.get(name)
            if v:
                nums = {float(n) for n in re.findall(r"\d+(?:\.\d+)?", low)} | {float(n) for w, n in words.items()
                                                                               if re.search(rf"\b{w}\b", low)}
                assert float(v) in nums, (cid, name, v, msg)
        assert msg.strip() != cases[cid]["message"].strip(), cid


def test_paired_vs_template(tmp_path, monkeypatch):
    import evaluation.ood.eval_nlu_ood as e
    rec = lambda i, ok: {"id": i, "pipeline": {"all_ok": ok}}  # noqa: E731
    (tmp_path / "nlu_x_test.json").write_text(json.dumps({"records": [rec("a", True), rec("b", True),
                                                                        rec("c", False), rec("z", True)]}))
    monkeypatch.setattr(e, "RESULTS", tmp_path)
    p = e.paired_vs_template("x", [rec("a", True), rec("b", False), rec("c", True)])
    assert (p["n"], p["template_ok"], p["ood_ok"]) == (3, 2, 2)
    assert (p["broken_by_new_wording"], p["fixed_by_new_wording"], p["broken_ids"]) == (1, 1, ["b"])
