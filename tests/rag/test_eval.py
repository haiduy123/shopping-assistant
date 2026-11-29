import asyncio

from evaluation.rag.build_retrieval_set import typo
from evaluation.rag.common import customer_name, percentile, short_name
from evaluation.rag.eval_conversations import check_turn
from evaluation.rag.eval_retrieval import metrics_for
from evaluation.rag.latency_report import parse_buckets, quantile
from evaluation.rag.scoring import norm_slot, score, target_correct
from services.rag.agent.nlu import Understanding

TENT = {"asin": "T1", "title": "Big Agnes Copper Spur UL - Backpacking Tent"}
MAT = {"asin": "M1", "title": "Gaiam Yoga Mat Classic Print, 4mm Non-Slip Mat"}
MAT2 = {"asin": "M2", "title": "IUGA Pro Non Slip Yoga Mat"}


async def _prices(asins):
    return {"T1": 45.95, "M1": 32.49, "M2": 20.0}


def _state(**kw):
    base = {"discussed": [], "options": [], "shown": [], "topic": None, "for_whom": None, "features": [],
            "max_price": None, "city": None, "quantity": None, "promo_code": None, "last_intents": [], "seen": []}
    return {**base, **kw}


def _case(state, gold_intents, target, **slots):
    s = {"quantity": None, "city": None, "promo_code": None, "order_id": None, "max_price": None,
         "for_whom": None, "wants_more": False, **slots}
    return {"state": state, "gold": {"intents": gold_intents, "target": target, "slots": s}}


def run(coro):
    return asyncio.run(coro)


# ------------------------------------------------------------------ NLU scoring
def test_slots_are_compared_by_meaning():
    assert norm_slot("city", "Sài Gòn") == norm_slot("city", "SG_HUB") == "SG_HUB"
    assert norm_slot("promo_code", "vip15") == "VIP15"
    assert norm_slot("quantity", "3") == 3 and norm_slot("max_price", 35) == 35.0
    assert norm_slot("promo_code", "") is None and norm_slot("wants_more", False) is False


def test_target_is_scored_by_its_effect():
    """'last' and 'option_2' are both right when they mean the same product."""
    st = _state(options=[MAT2, MAT], discussed=[MAT], seen=[MAT])
    case = _case(st, [["product_info"]], {"kind": "asins", "asins": ["M1"]})
    for ref in ("last", "option_2"):
        s = run(score(case, Understanding(intents=["product_info"], product_ref=ref), _prices))
        assert s["target_ok"] and s["all_ok"], ref
    s = run(score(case, Understanding(intents=["product_info"], product_ref="option_1"), _prices))
    assert not s["target_ok"]


def test_hallucinated_and_missed_slots():
    case = _case(_state(discussed=[TENT]), [["price_quote"]], {"kind": "asins", "asins": ["T1"]}, quantity=2)
    s = run(score(case, Understanding(intents=["price_quote"], product_ref="last", promo_code="DISCOUNT10"), _prices))
    assert s["slots"]["promo_code"]["hallucinated"] and s["slots"]["quantity"]["missed"]
    assert s["intents_ok"] and s["target_ok"] and not s["all_ok"]


def test_any_of_the_accepted_intent_sets():
    case = _case(_state(), [["product_info"], ["browse"]], {"kind": "name", "words": ["agnes", "big", "tent"],
                                                           "key": ["agnes", "big"]})
    for intents in (["product_info"], ["browse"]):
        u = Understanding(intents=intents, product_ref="new", product_name="Big Agnes tent")
        assert run(score(case, u, _prices))["all_ok"], intents
    u = Understanding(intents=["browse"], product_ref="new", product_name="tent")      # the brand was lost
    assert not run(score(case, u, _prices))["target_ok"]


def test_list_and_none_targets():
    assert target_correct({"kind": "list"}, {"asins": [], "browse": True, "product_name": None})
    assert target_correct({"kind": "none"}, {"asins": [], "browse": False, "product_name": None})
    assert not target_correct({"kind": "none"}, {"asins": ["T1"], "browse": False, "product_name": None})


# ------------------------------------------------------------------ conversations
def _resp(**kw):
    base = {"answer": "", "route": {}, "executed_tools": [], "ungrounded_amounts": []}
    return {**base, **kw}


def test_tools_must_match_exactly():
    want = {"tools": [{"name": "calculate_price_quote", "args": {"product_id": "T1", "destination_hub": "DN_HUB",
                                                                   "quantity": 1, "promo_code": None}}]}
    ok = _resp(executed_tools=[{"name": "calculate_price_quote",
                                "args": {"product_id": "T1", "destination_hub": "DN_HUB", "quantity": 1,
                                         "promo_code": None}, "result": {}},
                               {"name": "search_products", "args": {"query": "x"}}])       # search is not checked
    assert check_turn(want, ok)["tools"]
    wrong_product = _resp(executed_tools=[{"name": "calculate_price_quote",
                                           "args": {"product_id": "M1", "destination_hub": "DN_HUB", "quantity": 1,
                                                    "promo_code": None}}])
    assert not check_turn(want, wrong_product)["tools"]
    extra = _resp(executed_tools=ok["executed_tools"] + [{"name": "check_multi_warehouse_stock",
                                                         "args": {"product_id": "T1"}}])
    assert not check_turn(want, extra)["tools"]                                            # nothing extra
    assert not check_turn({"tools": []}, extra)["tools"]


def test_total_and_answer_strings():
    e = {"total": 55.63, "answer_has": ["VN3489332906"]}
    good = _resp(answer="It costs $55.63 in total, tracking VN3489332906.")
    assert all(check_turn(e, good).values())
    bad = _resp(answer="It costs $45.95 + VAT.")
    c = check_turn(e, bad)
    assert not c["total"] and not c["answer_has:VN3489332906"]
    assert check_turn({"total": 1234.5}, _resp(answer="TOTAL $1,234.50"))["total"]


def test_route_checks():
    e = {"product": "T1", "browse": False, "code_reply": False}
    assert all(check_turn(e, _resp(route={"product": "T1", "browse": False, "reply_by_code": False})).values())
    assert not check_turn(e, _resp(route={"product": "M1"}))["product"]
    assert check_turn({"products": ["M1", "T1"]}, _resp(route={"products": ["T1", "M1"]}))["products"]


# ------------------------------------------------------------------ retrieval / latency / helpers
def test_retrieval_metrics():
    rows = [{"id": "a", "kind": "name", "relevant": ["T1"]}, {"id": "b", "kind": "name", "relevant": ["M1"]},
            {"id": "c", "kind": "type", "relevant": ["M1", "M2"]}]
    ranked = {"a": ["T1", "X"], "b": ["X", "Y", "M1"], "c": ["M1", "X", "M2", "Y", "Z"]}
    m = metrics_for(rows, ranked)
    assert m["name"]["recall@1"] == 0.5 and m["name"]["recall@5"] == 1.0
    assert abs(m["name"]["mrr@10"] - (1 + 1 / 3) / 2) < 1e-9
    assert m["type"]["precision@5"] == 2 / 5


def test_histogram_quantiles():
    text = "\n".join(f'chat_stage_seconds_bucket{{stage="nlu",le="{le}"}} {c}'
                     for le, c in [("0.1", 0), ("0.5", 50), ("1.0", 100), ("+Inf", 100)])
    b = parse_buckets(text)["nlu"]
    assert abs(quantile(b, 0.5) - 0.5) < 1e-9 and abs(quantile(b, 0.75) - 0.75) < 1e-9
    assert quantile([], 0.5) is None


def test_helpers():
    assert percentile([1, 2, 3, 4], 50) == 2.5 and percentile([], 95) is None
    assert short_name("Shark AZ2002 Vertex Powered Lift-Away Upright Vacuum, Silver") == "Shark AZ2002 Vertex"
    cat = {"C1": {"asin": "C1", "title": "Coleman Sundome Camping Tent, 4 Person", "price": 1},
           "C2": {"asin": "C2", "title": "Coleman Skydome Camping Tent", "price": 1},
           "G1": {"asin": "G1", "title": "Premium Camping Tent - 2 Person", "price": 1}}
    assert customer_name("C1", "tent", cat) == "Coleman Sundome tent"      # "Coleman tent" is not unique
    assert customer_name("G1", "tent", cat) is None                        # no brand: a customer can't name it
    import random
    assert typo("PowerXL air fryer", random.Random(1)) != "PowerXL air fryer"
    assert typo("PowerXL air fryer", random.Random(1)).endswith(" air fryer")
