"""LLM-as-judge pipeline (evaluation/rag/judge_faithfulness.py): judge set, verdicts, cache, agreement, report.
No network: the judge is replaced by a stub."""
import asyncio

import pytest

from evaluation.rag import judge_faithfulness as jf
from evaluation.rag.common import read_jsonl


def turn(intent, answer="ok", product=None, products=(), llm_calls=1, ok=True):
    return {"user": "q", "answer": answer, "llm_calls": llm_calls, "error": None, "ok": ok,
            "route": {"intent": intent, "product": product, "products": list(products)}}


def fake_get(asin):
    return {"asin": asin, "title": f"Title {asin}", "price": 10.0, "features": [f"feature of {asin}"]}


def fake_format(entries):
    return "\n".join(f"- {e['asin']} | {e['title']}" for e in entries)


def test_build_keeps_only_llm_written_turns_with_their_sources():
    run = {"conversations": [{"id": "c1", "turns": [
        turn("product_info", product="A1"),
        turn("price_quote", llm_calls=0),                 # written by code: not judged
        turn("compare", products=["A1", "B2"]),
        turn("off_topic"),
        turn("browse"),                                   # not a judged kind
    ]}]}
    rows = jf.build_rows(run, fake_get, fake_format)
    assert [r["id"] for r in rows] == ["c1#0", "c1#2", "c1#3"]
    assert rows[0]["sources"] == "- A1 | Title A1"
    assert "B2" in rows[1]["sources"] and rows[1]["asins"] == ["A1", "B2"]
    assert rows[2]["sources"] == "(none)"


def j(*verdicts, declines=None):
    return jf.Judgement(claims=[jf.Claim(claim=f"c{i}", verdict=v) for i, v in enumerate(verdicts)],
                        declines=declines)


@pytest.mark.parametrize("kind,judgement,expected", [
    ("product_info", j("supported", "supported"), True),
    ("product_info", j("supported", "unsupported"), False),     # one bad claim fails the turn
    ("compare", j("contradicted"), False),
    ("product_info", j(), True),                                 # no factual claim: nothing wrong
    ("off_topic", j(declines=True), True),
    ("off_topic", j(declines=False), False),
    ("off_topic", j(declines=None), False),
])
def test_turn_verdict(kind, judgement, expected):
    assert jf.turn_verdict(kind, judgement) is expected


class StubJudge:
    def __init__(self, fail_ids=(), crash_ids=()):
        self.fail_ids, self.crash_ids, self.calls = set(fail_ids), set(crash_ids), []

    async def judge(self, row):
        self.calls.append(row["id"])
        if row["id"] in self.crash_ids:
            raise ConnectionError("down")
        return j("unsupported" if row["id"] in self.fail_ids else "supported")


def rows3():
    return [{"id": f"t{i}", "kind": "product_info", "user": "q", "sources": "s", "answer": "a"} for i in range(3)]


def test_judge_results_are_cached_and_errors_retried(tmp_path):
    out = tmp_path / "judged.jsonl"
    first = StubJudge(fail_ids={"t1"}, crash_ids={"t2"})
    recs = asyncio.run(jf.run_judge(rows3(), first, out))
    assert [r["passed"] for r in recs] == [True, False, None] and recs[2]["error"].startswith("ConnectionError")

    second = StubJudge()
    recs = asyncio.run(jf.run_judge(rows3(), second, out))
    assert second.calls == ["t2"]                       # only the failed one is judged again
    assert [r["passed"] for r in recs] == [True, False, True]
    assert len(read_jsonl(out)) == 3


def test_cohen_kappa():
    assert jf.cohen_kappa([True, False, True, False], [True, False, True, False]) == 1.0
    assert jf.cohen_kappa([True, True, False, False], [True, False, True, False]) == 0.0   # chance level
    # 8/10 agree, both say PASS 50% of the time -> pe 0.5, kappa 0.6
    a = [True] * 5 + [False] * 5
    b = [True] * 4 + [False] + [True] + [False] * 4
    assert jf.cohen_kappa(a, b) == pytest.approx(0.6)


def test_agreement_counts_fail_as_the_positive_class():
    # (human PASS, judge PASS)
    a = jf.agreement([(False, False), (False, True), (True, False), (True, True), (True, True)])
    assert (a["tp"], a["fn"], a["fp"], a["tn"]) == (1, 1, 1, 2)
    assert a["precision"] == (1, 2) and a["recall"] == (1, 2)


def test_report_lists_disagreements_and_hidden_failures():
    rows = [{"id": i, "kind": "product_info", "user": "q", "answer": "a", "eval_ok": True} for i in ("a", "b", "c")]
    judged = [
        {"id": "a", "passed": True, "judgement": {"claims": []}},
        {"id": "b", "passed": False, "judgement": {"claims": [{"claim": "60L", "verdict": "unsupported"}]}},
        {"id": "c", "passed": None, "judgement": None, "error": "timeout"},
    ]
    human = [{"id": "a", "passed": False, "note": "wrong colour"}, {"id": "b", "passed": False, "note": ""}]
    text = jf.build_report(rows, judged, human, "stub", "lora", "test", None)
    assert "1 judge errors" in text
    assert "**a** (product_info): judge PASS, human FAIL (missed)" in text
    assert "human note: wrong colour" in text
    assert "Judge FAILs on turns that passed the exact checks: 1" in text


# ------------------------------------------------------------------ reading aids of the labelling tool

def test_split_sentences_keeps_decimals_and_bullets():
    text = 'It weighs 1.21 pounds. It is 60L!\n- Brand: Hoover\n- Size: 13" wide'
    assert jf.split_sentences(text) == ["It weighs 1.21 pounds.", "It is 60L!", "- Brand: Hoover", '- Size: 13" wide']


def test_marks_numbers_and_words_missing_from_sources():
    nums, words = jf.source_index("Holds 60L, weighs 1.21 pounds; waterproof polyester. Price $31.95")
    text, mn, mw = jf.mark_reply("It holds 60L, weighs 2.5 pounds and is waterproof leather, $31.95.",
                                 nums, words, jf.Paint(color=False))
    assert "[2.5?]" in text and "[60?]" not in text and "[31.95?]" not in text
    assert "_leather_" in text and "_waterproof_" not in text and "_holds_" not in text   # 'holds' ~ 'Holds'
    assert (mn, mw) == (1, 1)


def test_render_numbers_every_sentence_and_flags_missing_numbers():
    row = {"user": "q", "sources": "- ASIN X | Bag 60L | list price $10.00",
           "answer": "A 60L bag. It costs $12.00."}
    out = jf.render(row, jf.Paint(color=False))
    assert "   1. A 60L bag." in out
    assert "   2. It costs $[12.00?].   <- 1 number(s) not in SOURCES" in out
