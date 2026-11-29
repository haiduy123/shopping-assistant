from __future__ import annotations

import pytest

from evaluation.rag.common import bootstrap_ci, in_name, wilson
from evaluation.rag.compare import mcnemar_exact
from evaluation.rag.eval_conversations import check_turn, is_type, list_precision, looks_like_nlu_json


def test_wilson_contains_point_and_is_wide_for_small_n():
    lo, hi = wilson(34, 40)
    assert lo < 0.85 < hi
    assert hi - lo > 0.2                        # 40 conversations: +-10 points is the honest precision


def test_bootstrap_whole_groups():
    lo, hi = bootstrap_ci([[True] * 5] * 30 + [[False, True, True, True, True]] * 10, n_boot=500)
    assert lo <= 0.95 <= hi


def test_mcnemar():
    assert mcnemar_exact(2, 0) == pytest.approx(0.5)      # +2 conversations, nothing broken: still a coin flip
    assert mcnemar_exact(10, 0) < 0.01
    assert mcnemar_exact(0, 0) == 1.0


def test_type_in_name_not_in_tail():
    assert in_name("desk", "Vari Electric Standing Desk, 48 x 30")
    assert not in_name("desk", "4D Build Pokemon Pikachu 3D Puzzle Model Kit, Desk Decor")


def test_list_type_check():
    resp = {"retrieved_products": [{"title": "PowerXL Air Fryer"}, {"title": "Ninja AirFryer Max"},
                                   {"title": "Best Chess Set Ever"}]}
    assert is_type("Ninja AirFryer Max", "air fryer")
    assert check_turn({"list_type": "air fryer"}, resp) == {"list_type": False}
    assert list_precision({"list_type": "air fryer"}, resp) == pytest.approx(2 / 3)
    assert list_precision({}, resp) is None


def test_json_leak():
    assert looks_like_nlu_json('{"intents": ["browse"]}')
    assert not looks_like_nlu_json("The tent is waterproof.")


def test_retrieval_config(monkeypatch):
    pytest.importorskip("qdrant_client")
    from services.rag.retrieval.retriever import retrieval_config
    monkeypatch.delenv("RETRIEVAL_MODE", raising=False)
    monkeypatch.delenv("RETRIEVAL_RERANK", raising=False)
    assert retrieval_config() == ("hybrid", True)
    monkeypatch.setenv("RETRIEVAL_MODE", "dense")
    monkeypatch.setenv("RETRIEVAL_RERANK", "0")
    assert retrieval_config() == ("dense", False)
    monkeypatch.setenv("RETRIEVAL_MODE", "dnese")
    with pytest.raises(ValueError):
        retrieval_config()
