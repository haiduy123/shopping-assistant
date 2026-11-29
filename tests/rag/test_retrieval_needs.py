"""Need-based retrieval set: labelling rules and metrics (no models, no Qdrant)."""
from __future__ import annotations

import math

import pytest

from evaluation.rag import build_retrieval_needs as brn
from evaluation.rag.eval_retrieval import ndcg, need_scores, paired_delta_ci


@pytest.fixture
def texts(monkeypatch):
    t = {
        "A": "ucamp 4 person tent waterproof || rainfly included | sets up in 60 seconds",
        "B": "ucamp 2 person tent || lightweight | fits 4 people when packed tight",
        "C": "jearey 10x10 pop up canopy tent || waterproof roof",
        "D": "titanium apple watch band for men || fits 49mm",
    }
    monkeypatch.setattr(brn, "product_text", lambda a: t[a])
    return t


def p(asin, title, price):
    return {"asin": asin, "title": title, "price": price}


def test_grades(texts):
    need = brn.N("t", "need", "tent for 4 that stays dry", "tent",
                 {"4 person": "T:" + brn.PERSON4, "waterproof": r"waterproof|rain ?fly"}, exclude=brn.CAMPING)
    assert brn.grade(need, "A", p("A", "UCamp 4 Person Tent Waterproof", 40))[0] == 2
    # "4 people" only in the features does not count: capacity is read from the title
    g, miss = brn.grade(need, "B", p("B", "UCamp 2 Person Tent", 30))
    assert (g, miss) == (1, ["4 person", "waterproof"])
    assert brn.grade(need, "C", p("C", "JEAREY 10x10 Pop Up Canopy Tent", 20)) == (0, ["excluded sub-type"])


def test_price_cap_and_accessory(texts):
    need = brn.N("t", "constraint", "tent under $35", "tent", {}, 35)
    assert brn.grade(need, "A", p("A", "UCamp 4 Person Tent Waterproof", 40)) == (0, ["price"])
    assert brn.grade(need, "B", p("B", "UCamp 2 Person Tent", 30))[0] == 2
    watch = brn.N("w", "need", "smart watch", "watch")
    assert brn.grade(watch, "D", p("D", "Titanium Apple Watch Band for Men", 19))[0] == 0


def test_ids_unique():
    ids = [n.id for n in brn.NEEDS]
    assert len(ids) == len(set(ids)) and len(ids) >= 120


def test_ndcg():
    q = {"a": 2, "b": 1, "c": 2}
    assert ndcg(["a", "c", "b"], q) == pytest.approx(1.0)
    assert ndcg(["x", "y"], q) == 0.0
    worse = ndcg(["b", "a", "c"], q)
    assert 0 < worse < 1
    dcg = 1 / math.log2(2) + 3 / math.log2(3) + 3 / math.log2(4)
    idcg = 3 / math.log2(2) + 3 / math.log2(3) + 1 / math.log2(4)
    assert worse == pytest.approx(dcg / idcg)


def test_need_scores():
    row = {"qrels": {"a": 2, "b": 1, "c": 2}, "n_rel2": 2, "n_rel1": 1, "filters": {"max_price": 30}}
    s = need_scores(row, ["a", "b", "z"], {"a": 10, "b": 50, "z": 20})
    assert s["p@3"] == pytest.approx(2 / 3)
    assert s["strict_p@3"] == pytest.approx(1 / 3)
    assert s["hit@3"] == 1.0
    assert s["in_budget@3"] == pytest.approx(2 / 3)
    assert s["type_random"] == pytest.approx(2 / 3)
    assert need_scores({**row, "filters": {}}, ["a"], {})["in_budget@3"] is None


def test_paired_delta_ci():
    d, lo, hi = paired_delta_ci([0.5, 0.6, 0.7, 0.8], [0.4, 0.5, 0.6, 0.7])
    assert d == pytest.approx(0.1) and lo == pytest.approx(0.1) and hi == pytest.approx(0.1)


def _resp(cand, shown, browse=True, max_price=None):
    return {"route": {"browse": browse}, "search_query": "q", "candidate_asins": cand,
            "retrieved_products": [{"asin": a} for a in shown], "nlu": {"max_price": max_price}}


def test_e2e_attribution():
    from evaluation.rag.eval_retrieval_e2e import stage_scores
    row = {"qrels": {"a": 2, "b": 2, "c": 2, "d": 1}, "n_rel2": 3, "n_rel1": 1, "filters": {"max_price": 40}}
    prices = {"a": 10, "b": 20, "c": 30, "d": 50, "x": 5}
    ok = stage_scores(row, _resp(["d", "a", "b", "c"], ["a", "b", "c"], max_price=40), prices)
    assert ok["cause"] is None and ok["strict_p@3"] == 1 and ok["price_read"] is True
    assert ok["cand_strict_p@3"] == pytest.approx(2 / 3)          # code re-ranking moved "d" out
    # good candidates were there, code showed only one of them
    code = stage_scores(row, _resp(["a", "b", "c", "d", "x"], ["a", "d", "x"]), prices)
    assert code["cause"] == "code ranking" and code["price_read"] is False
    # retrieval found one grade-2 product, code showed it
    ret = stage_scores(row, _resp(["a", "d", "x"], ["a", "d", "x"]), prices)
    assert ret["cause"] == "retrieval" and ret["cand_fill@9"] == pytest.approx(1 / 3)
    nolist = stage_scores(row, _resp(["a"], ["a"], browse=False), prices)
    assert nolist["cause"] == "no list" and nolist["strict_p@3"] == 0


def test_vllm_log_parse(tmp_path):
    from evaluation.rag.bench_memory import parse_vllm_log
    log = tmp_path / "v.log"
    log.write_text("INFO quantization=awq, dtype=torch.float16, kv_cache_dtype=auto\n"
                   "INFO Model loading took 1.05 GiB and 3.2 seconds\n"
                   "INFO Available KV cache memory: 2.31 GiB\n"
                   "INFO GPU KV cache size: 86,512 tokens\n"
                   "INFO Maximum concurrency for 4,096 tokens per request: 21.12x\n")
    p = parse_vllm_log(log)
    assert p["weights_gib"] == 1.05 and p["kv_tokens"] == 86512 and p["max_concurrency"] == 21.12
    assert p["quantization"] == "awq" and p["kv_cache_gib"] == 2.31
    assert parse_vllm_log(tmp_path / "missing.log") == {}
