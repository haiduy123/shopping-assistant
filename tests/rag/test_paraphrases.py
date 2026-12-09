"""Synthetic rewrites of the test conversations (evaluation/rag/gen_paraphrases.py): what must survive a rewrite,
the filters, the rewritten set, and the paired comparison. No model needed."""
from evaluation.rag import gen_paraphrases as gp

CATALOG = {"B0CMTFG7VQ": {"title": "Lyweem Travel Duffle Bag for Men 60L"}}


def test_protected_tokens_cover_what_carries_the_request():
    expect = {"product": "B0CMTFG7VQ"}
    prot = gp.protected_tokens("what would 2 of the Lyweem bag cost to hanoi with code VIP15?", expect, CATALOG)
    assert {"2", "Lyweem", "bag", "hanoi", "VIP15"} <= set(prot)
    assert gp.protected_tokens("any update on order ORD729502?", {}, {}) == ["ORD729502"]
    assert "second" in gp.protected_tokens("tell me about the second one", {}, {})


def test_filters():
    prot = ["2", "hanoi"]
    orig = "what would 2 cost to hanoi?"
    assert gp.check_rewrite(orig, "how much for 2 shipped to hanoi?", prot) is None
    assert gp.check_rewrite(orig, "how much for two shipped to hanoi?", prot) == "missing_protected"
    assert gp.check_rewrite(orig, "how much for 2 shipped to hanoi in 3 days?", prot) == "new_number"
    assert gp.check_rewrite(orig, "what would 2 cost to hanoi??", prot) == "too_similar"
    assert gp.check_rewrite(orig, "", prot) == "bad_length"
    assert gp.check_rewrite(orig, "ok\n2 to hanoi", prot) == "bad_length"


def test_build_set_keeps_expectations_and_marks_rewrites():
    convs = [{"id": "c1", "turns": [{"user": "a", "expect": {"product": "X"}}, {"user": "b", "expect": {}}]}]
    raw = {"c1#0": {"status": "ok", "rewrite": "A!"}, "c1#1": {"status": "kept_original"}}
    out = gp.build_set(convs, raw)[0]
    assert out["id"] == "c1~para" and out["orig_id"] == "c1"
    assert [t["user"] for t in out["turns"]] == ["A!", "b"]
    assert out["turns"][0]["expect"] == {"product": "X"} and out["turns"][0]["orig_user"] == "a"
    assert [t["rewritten"] for t in out["turns"]] == [True, False]


def test_compare_pairs_conversations_by_id():
    orig = {"conversations": [{"id": "a", "ok": True}, {"id": "b", "ok": False}, {"id": "c", "ok": True}]}
    para = {"conversations": [{"id": "a~para", "ok": False}, {"id": "b~para", "ok": True}, {"id": "c~para", "ok": True}]}
    c = gp.compare(orig, para)
    assert (c["n"], c["orig_ok"], c["para_ok"], c["broken"], c["fixed"]) == (3, 2, 2, ["a"], ["b"])
    assert gp.mcnemar_p(17, 2) < 0.01 and gp.mcnemar_p(0, 0) == 1.0


def test_filter_stats():
    raw = [{"status": "ok", "tries": [{"rejected": "too_similar"}, {"rejected": None}]},
           {"status": "kept_original", "tries": [{"rejected": "new_number"}, {"rejected": "new_number"}]}]
    s = gp.filter_stats(raw)
    assert s["generated"] == 4 and s["rejected_by"] == {"too_similar": 1, "new_number": 2}
    assert s["status"] == {"ok": 1, "kept_original": 1}
