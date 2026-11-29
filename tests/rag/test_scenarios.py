"""One test per scenario in SCENARIOS.md. No LLM, no GPU: the NLU output is written by hand (Understanding(...)),
everything after it (resolve -> finalize) is the real code."""
import asyncio

import pytest

from services.rag.agent.dialogue import (CLARIFY_END, HANDOFF_REPLY, ORDER, PRICE, SEARCH, SMALLTALK_REPLY, STOCK,
                                         DialogueState, finalize, hub_for, named_matches, resolve)
from services.rag.agent.features import LiteralFeatureMatcher, count_hits
from services.rag.agent.nlu import Understanding as U


def P(asin, title, price=None, features=()):
    return {"asin": asin, "title": title, "price": price, "features": list(features)}


# real products from the catalog (ERP list prices)
O = P("B0F99FR3NW", "Sweetcrispy Office Desk Chair, Small Home Vanity Chair, Lumbar Support", 44.95)
C = P("B0FNC6FVCN", "Sweetcrispy Criss Cross Chair, Armless Office Desk Chair", 40.95)
E = P("B0H3JKZGF9", "Sweetcrispy Ergonomic Computer Desk Chair, Mesh Office Chair", 55.99)
GE = P("B0DSC72873", "Garmin Instinct® E, Rugged GPS Smartwatch, 45mm, Charcoal", 33.49)
G3 = P("B0DSC8JF59", "Garmin Instinct® 3 AMOLED, Rugged GPS Smartwatch, 45mm, Black", 80.0)
UK = P("B01N0FSG7G", "Everjoys Soprano Ukulele Beginner Kit 21 Inch w/Free Online Lesson Gig Bag", 11.99)
W = P("B0DFM5C66G", 'Fitpolo Smart Watch for Women,1.32" AMOLED Fitness Tracker (Rose Gold)', 72.99,
      ["Always-on AMOLED display", "Sleep and heart rate tracking"])
MA = P("B0C4DFSMVN", "Fitpolo Smart Watches for Men Android & iPhone, Alexa Built-in [1.8\" HD Screen] IP68 Waterproof",
       57.49, ["IP68 waterproof", "steps and sleep tracking"])
MB = P("B0GZLZKVLY", "Fitpolo Smart Watch for Men Android & iPhone (2 Bands Jet Black)", 32.49,
       ["Bluetooth calling", "fitness tracker with steps"])
X1 = P("B0XXXXXXX1", "Amazfit Bip Smart Watch for Men, 5ATM Water Resistant, Activity Tracker", 39.0,
       ["5 ATM water resistant", "activity tracking"])
X2 = P("B0XXXXXXX2", "Casio Classic Watch for Men, Analog", 25.0, ["Stainless steel"])
ALL = [O, C, E, GE, G3, UK, W, MA, MB, X1, X2]
PRICES = {p["asin"]: p["price"] for p in ALL if p["price"]}


async def prices(asins):
    return {a: PRICES[a] for a in asins if a in PRICES}


def brief(*ps):
    return [{"asin": p["asin"], "title": " ".join(p["title"].split())} for p in ps]


def turn(u, st, contexts=()):
    """Same steps as main._prepare (word matcher instead of the embedder, so no model is needed)."""
    plan, st2 = asyncio.run(resolve(u, st, prices))
    hits = count_hits(LiteralFeatureMatcher(), list(contexts), st2.features) if st2.features else {}
    return finalize(plan, st2, list(contexts), lambda asin: None, hits)


def asins(items):
    return [p["asin"] for p in items]


# ---------------------------------------------------------------- A. browsing
def test_a1_browse_topic():
    plan, st, ctx = turn(U(intents=["browse"], product_ref="new", product_name="fitpolo watches"),
                         DialogueState(), [W, MA, MB])
    assert plan.browse and st.topic == "fitpolo watches" and plan.allowed_tools == []
    assert asins(st.options) == asins(ctx) == asins([W, MA, MB]) and "list the PRODUCTS" in plan.focus


def test_a2_browse_with_constraints():
    u = U(intents=["browse"], product_ref="new", product_name="watch", for_whom="men",
          features=["water-resistant"], max_price=40)
    plan, st, ctx = turn(u, DialogueState(), [W, X2, MB, MA, X1])
    assert st.max_price == 40 and st.for_whom == "men" and st.features == ["water-resistant"]
    assert W not in ctx and MA not in ctx                  # over budget / for women filtered or ranked out
    assert ctx[0]["asin"] == X1["asin"]                    # men + water resistant + under $40 first
    assert "water-resistant" in plan.focus


def test_a2_search_query_includes_constraints():
    plan, _ = asyncio.run(resolve(U(intents=["browse"], product_ref="new", product_name="watch", for_whom="men",
                                    features=["water-resistant"]), DialogueState(), prices))
    assert plan.search_query == "watch for men water-resistant"


def test_a3_refine_keeps_topic():
    _, st, _ = turn(U(intents=["browse"], product_ref="new", product_name="fitpolo watches"), DialogueState(), [MA, MB, W])
    plan, st, ctx = turn(U(intents=["browse"], for_whom="women"), st, [MA, W, MB])
    assert st.topic == "fitpolo watches" and plan.search_query == "fitpolo watches for women" and ctx[0] == W


def test_a4_new_budget():
    _, st, _ = turn(U(intents=["browse"], product_ref="new", product_name="fitpolo watches"), DialogueState(), [W, MA, MB])
    _, st, ctx = turn(U(intents=["browse"], max_price=40), st, [W, MA, MB])
    assert st.max_price == 40 and asins(ctx) == [MB["asin"]]


def test_a5_show_more_excludes_shown():
    _, st, _ = turn(U(intents=["browse"], product_ref="new", product_name="watch"), DialogueState(), [W, MA, MB, X1, X2])
    plan, st, ctx = turn(U(intents=["browse"], wants_more=True), st, [W, MA, MB, X1, X2])
    assert asins(ctx) == asins([X1, X2]) and set(st.shown) == set(asins([W, MA, MB, X1, X2]))


def test_a6_no_results_is_said_by_code():
    _, st, _ = turn(U(intents=["browse"], product_ref="new", product_name="fitpolo watches"), DialogueState(), [W, MA, MB])
    plan, _, _ = turn(U(intents=["browse"], max_price=10), st, [W, MA, MB])
    assert plan.reply.startswith("Sorry, I couldn't find fitpolo watches under $10")


def test_a7_unknown_product_offers_closest():
    plan, st, ctx = turn(U(intents=["product_info"], product_ref="new", product_name="Fitpolo XYZ-9000 drone"),
                         DialogueState(), [MB, W])
    assert plan.browse and "No product exactly matches" in plan.focus and asins(st.options) == asins([MB, W])
    plan, _, _ = turn(U(intents=["product_info"], product_ref="new", product_name="quantum blender"), DialogueState(), [O])
    assert plan.reply.startswith("Sorry, I couldn't find")


# ---------------------------------------------------------------- B. one product
def test_b1_exact_name():
    plan, st, ctx = turn(U(intents=["product_info"], product_ref="new", product_name="Garmin Instinct E"),
                         DialogueState(), [G3, GE])
    assert plan.product["asin"] == GE["asin"] and ctx[0]["asin"] == GE["asin"] and st.current["asin"] == GE["asin"]


def test_b2_ambiguous_name_asks():
    plan, st, _ = turn(U(intents=["product_info"], product_ref="new", product_name="Sweetcrispy office chair"),
                       DialogueState(), [O, C, E])
    assert plan.reply.endswith(CLARIFY_END) and asins(st.options) == asins([O, C, E])


def test_b3_pick_from_list():
    st = DialogueState(options=brief(O, C, E), last_intents=["product_info"])
    plan, st, _ = turn(U(intents=["product_info"], product_ref="option_2"), st, [C])
    assert plan.product["asin"] == C["asin"] and st.current["asin"] == C["asin"]


def test_b4_feature_question_about_current():
    st = DialogueState(discussed=brief(MA))
    plan, _, ctx = turn(U(intents=["product_info"], product_ref="last", features=["waterproof"]), st, [MA])
    assert plan.product["asin"] == MA["asin"] and "They ask about: waterproof" in plan.focus and plan.tool_calls == []


def test_b5_it_after_list_means_all_listed():
    _, st, _ = turn(U(intents=["browse"], product_ref="new", product_name="watch", for_whom="men"),
                    DialogueState(), [X1, MB, X2])
    plan, st2, ctx = turn(U(intents=["product_info"], product_ref="last", features=["track daily activities"]), st)
    assert asins(plan.products) == asins([X1, MB, X2]) and "answer for EACH" in plan.focus
    assert "track daily activities" in plan.focus and st2.discussed == []   # nothing chosen yet


def test_b6_and_the_other_product():
    _, st, _ = turn(U(intents=["product_info"], product_ref="new", product_name="Garmin Instinct E"), DialogueState(), [GE])
    plan, st, _ = turn(U(intents=["product_info"], product_ref="new", product_name="Everjoys Soprano Ukulele"), st, [UK])
    assert asins(st.discussed) == asins([GE, UK])


def test_b7_first_discussed():
    st = DialogueState(discussed=brief(GE, UK))
    plan, st, _ = turn(U(intents=["price_quote"], product_ref="first_discussed", city="Hanoi"), st, [GE])
    assert plan.tool_calls == [{"name": PRICE, "args": {"product_id": GE["asin"], "destination_hub": "HN_HUB",
                                                         "quantity": 1, "promo_code": None}}]


def test_b8_the_other_one():
    plan, _, _ = turn(U(intents=["product_info"], product_ref="other"), DialogueState(discussed=brief(GE, UK)), [GE])
    assert plan.product["asin"] == GE["asin"]


def test_b9_cheaper_for_men():
    plan, _, _ = turn(U(intents=["product_info"], product_ref="cheapest", for_whom="men"),
                      DialogueState(options=brief(W, MA, MB)), [MB])
    assert plan.product["asin"] == MB["asin"]
    women_only = DialogueState(options=brief(W), discussed=brief(W), topic="fitpolo watches")
    plan, _, _ = turn(U(intents=["product_info"], product_ref="cheapest", for_whom="men"), women_only, [MA, MB, W])
    assert plan.product["asin"] == MB["asin"]                # searched, then compared prices


def test_b10_it_with_nothing_asks():
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last"), DialogueState())
    assert plan.reply == "Which product do you mean? You can tell me its name."


# ---------------------------------------------------------------- C. price, stock, slots
def test_c1_price_without_city():
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last"), DialogueState(discussed=brief(O)), [O])
    assert plan.tool_calls[0]["args"]["destination_hub"] is None and plan.allowed_tools == []


@pytest.mark.parametrize("city,hub", [("Hanoi", "HN_HUB"), ("ha noi", "HN_HUB"), ("Saigon", "SG_HUB"), ("HCMC", "SG_HUB"),
                                      ("Ho Chi Minh City", "SG_HUB"), ("Da Nang", "DN_HUB"), ("Hue", "DN_HUB"),
                                      ("Can Tho", "SG_HUB"), ("Paris", None), (None, None)])
def test_c2_city_to_hub(city, hub):
    assert hub_for(city) == hub


def test_c2_price_with_city_and_quantity():
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last", quantity=1, city="HCMC"),
                      DialogueState(discussed=brief(MB)), [MB])
    assert plan.tool_calls[0]["args"] == {"product_id": MB["asin"], "destination_hub": "SG_HUB", "quantity": 1,
                                          "promo_code": None}


def test_c3_slot_change_keeps_others():
    st = DialogueState(discussed=brief(O))
    _, st, _ = turn(U(intents=["price_quote"], product_ref="last", quantity=25, city="Hanoi"), st, [O])
    _, st, _ = turn(U(intents=["price_quote"], product_ref="last", promo_code="vip15"), st, [O])
    plan, st, _ = turn(U(intents=["price_quote"], product_ref="last", quantity=2), st, [O])
    assert plan.tool_calls[0]["args"] == {"product_id": O["asin"], "destination_hub": "HN_HUB", "quantity": 2,
                                          "promo_code": "VIP15"}
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last", city="Da Nang"), st, [O])
    assert plan.tool_calls[0]["args"]["destination_hub"] == "DN_HUB" and plan.tool_calls[0]["args"]["quantity"] == 2


def test_c4_promo_added():
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last", promo_code="FREESHIP"),
                      DialogueState(discussed=brief(O), city="HN_HUB", quantity=2), [O])
    assert plan.tool_calls[0]["args"]["promo_code"] == "FREESHIP"


def test_c5_new_product_resets_quote():
    st = DialogueState(discussed=brief(O), city="DN_HUB", quantity=3, promo_code="VIP15")
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="new", product_name="Sweetcrispy Criss Cross Chair"), st, [C])
    assert plan.tool_calls[0]["args"] == {"product_id": C["asin"], "destination_hub": "DN_HUB", "quantity": 1,
                                          "promo_code": None}


def test_c6_stock_with_quantity():
    plan, _, _ = turn(U(intents=["stock_check"], product_ref="last", quantity=25), DialogueState(discussed=brief(O)), [O])
    assert plan.tool_calls == [{"name": STOCK, "args": {"product_id": O["asin"], "quantity": 25, "preferred_hub": None}}]


def test_c7_three_questions_in_one():
    plan, _, _ = turn(U(intents=["product_info", "price_quote", "stock_check"], product_ref="new",
                        product_name="Sweetcrispy Office Desk Chair, Small Home Vanity Chair"), DialogueState(), [O, E])
    assert [c["name"] for c in plan.tool_calls] == [PRICE, STOCK] and plan.product["asin"] == O["asin"]


def test_c8_price_of_all_listed():
    plan, _, ctx = turn(U(intents=["price_quote"], product_ref="all_options"),
                        DialogueState(options=brief(W, MA, MB)))
    assert [c["args"]["product_id"] for c in plan.tool_calls] == asins([W, MA, MB]) and asins(ctx) == asins([W, MA, MB])


def test_c9_unknown_city_asked():
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last", city="Paris"), DialogueState(discussed=brief(O)), [O])
    assert "Hanoi, Da Nang or Ho Chi Minh City" in plan.reply


# ---------------------------------------------------------------- D. compare
def test_d1_compare_two_options():
    plan, _, ctx = turn(U(intents=["compare"], compare_refs=["option_1", "option_3"]),
                        DialogueState(options=brief(W, MA, MB)))
    assert asins(plan.products) == asins([W, MB]) and "compare them side by side" in plan.focus


def test_d2_compare_all_listed():
    plan, _, _ = turn(U(intents=["compare"]), DialogueState(options=brief(W, MA, MB)))
    assert asins(plan.products) == asins([W, MA, MB])


def test_d3_compare_discussed():
    plan, _, _ = turn(U(intents=["compare"], product_ref="last", compare_refs=["first_discussed"]),
                      DialogueState(discussed=brief(GE, UK, MB)))
    assert asins(plan.products) == asins([MB, GE])


def test_d4_compare_nothing_asks():
    plan, _, _ = turn(U(intents=["compare"]), DialogueState())
    assert plan.reply.startswith("Which products would you like to compare?")


# ---------------------------------------------------------------- E. orders
def test_e1_order_with_id():
    plan, _, ctx = turn(U(intents=["order_status"], order_id="ord716031"), DialogueState(discussed=brief(O)))
    assert plan.tool_calls == [{"name": ORDER, "args": {"order_id": "ORD716031"}}] and ctx == []


def test_e2_order_without_id_asks():
    plan, _, _ = turn(U(intents=["order_status"]), DialogueState())
    assert "order ID" in plan.reply


# ---------------------------------------------------------------- F. conversation and safety
def test_f1_smalltalk_and_f4_handoff_by_code():
    st = DialogueState(discussed=brief(O), last_intents=["price_quote"])
    plan, st2, _ = turn(U(intents=["smalltalk"]), st)
    assert plan.reply == SMALLTALK_REPLY and st2.last_intents == ["price_quote"]
    plan, _, _ = turn(U(intents=["handoff"]), st)
    assert plan.reply == HANDOFF_REPLY


def test_f2_off_topic_keeps_memory():
    st = DialogueState(discussed=brief(O), city="HN_HUB")
    plan, st, ctx = turn(U(intents=["off_topic"]), st, [O])
    assert plan.tool_calls == [] and ctx == [] and "decline politely" in plan.focus
    plan, _, _ = turn(U(intents=["stock_check"], product_ref="last"), st, [O])
    assert plan.tool_calls[0]["args"] == {"product_id": O["asin"], "quantity": 1, "preferred_hub": "HN_HUB"}


def test_f5_unclear_falls_back_to_search():
    plan, _, ctx = turn(U(intents=["unclear"]), DialogueState(), [O])
    assert plan.allowed_tools == [SEARCH] and plan.reply is None and ctx == [O]


# ---------------------------------------------------------------- state helpers
def test_options_are_dropped_when_the_customer_moves_on():
    _, st, _ = turn(U(intents=["product_info"], product_ref="new", product_name="Everjoys Soprano Ukulele"),
                    DialogueState(options=brief(O, C, E)), [UK])
    assert st.options == []


def test_named_matches_keeps_short_words_and_plurals():
    assert named_matches("Garmin Instinct E", [G3, GE]) == [GE]
    assert named_matches("fitpolo watches", [W, MA, MB, O]) == [W, MA, MB]


def test_state_round_trip():
    st = DialogueState(discussed=brief(O), options=brief(O, C), city="HN_HUB", quantity=2, features=["gps"])
    assert DialogueState.from_dict(st.to_dict()) == st and DialogueState.from_dict(None) == DialogueState()


def test_a2_product_type_ranks_before_other_matches():
    backpack = P("B0GY8XLBKV", "Tactical Backpack for Men, Waterproof", 37.99, ["waterproof"])
    _, st, ctx = turn(U(intents=["browse"], product_ref="new", product_name="watch", for_whom="men",
                        features=["water-resistant"], max_price=40), DialogueState(), [backpack, MB, X1])
    assert asins(ctx) == asins([X1, MB, backpack])        # watches first, the backpack last


def test_browse_list_is_written_by_code():
    from services.rag.agent.dialogue import browse_reply
    from services.rag.agent.features import LiteralFeatureMatcher
    u = U(intents=["browse"], product_ref="new", product_name="watch", for_whom="men", features=["water resistant"])
    plan, st, ctx = turn(u, DialogueState(), [X1, MB, X2])
    text = browse_reply(plan, st, ctx, LiteralFeatureMatcher().check(ctx, st.features))
    lines = text.splitlines()
    assert lines[0] == "Here are options for watch for men:"
    assert lines[1].startswith("1. Amazfit Bip Smart Watch for Men") and "$39.00" in lines[1]
    assert "(mentions: water resistant)" in lines[1] and "(does not mention: water resistant)" in lines[2]
    assert [ln.split(".")[0] for ln in lines[1:4]] == ["1", "2", "3"] and asins(st.options) == asins(ctx)
    assert lines[-1].startswith("Which one would you like")


def test_browse_list_says_when_the_name_was_not_found():
    from services.rag.agent.dialogue import browse_reply
    plan, st, ctx = turn(U(intents=["product_info"], product_ref="new", product_name="Garmin XYZ-9000 drone"),
                         DialogueState(), [GE, G3])
    assert browse_reply(plan, st, ctx).startswith('I couldn\'t find an exact match for "Garmin XYZ-9000 drone"')


LUB1 = P("B075G3RJDZ", "Lubriderm Daily Moisture Body Lotion, Fragrance Free, 24 fl. oz", 33.49)
LUB2 = P("B003JT8PKQ", "Lubriderm Daily Moisture Body Lotion + Pro-Ceramide, 24 fl. oz", 21.49)
OLAY = P("B0FHJ74M5T", "Olay Body Lotion for Women, Tone Enhancing with AHA Serum", 39.95)
AVE = P("B001459IEE", "Aveeno Daily Moisturizing Body Lotion, Fragrance-Free", 71.49)


def test_a_named_product_not_on_screen_is_searched():
    """Real log: after a list of lotions, 'Do you have Lubriderm lotion?' -> model: product_ref=last."""
    st = DialogueState(options=brief(OLAY, AVE))
    plan, st, ctx = turn(U(intents=["product_info"], product_ref="last", product_name="Lubriderm lotion"), st,
                         [LUB1, LUB2, OLAY])
    assert plan.search_query == "Lubriderm lotion" and plan.products == []
    assert "Lubriderm" in plan.reply and asins(st.options) == asins([LUB1, LUB2])   # asks which Lubriderm


def test_a_named_product_on_screen_is_that_option():
    st = DialogueState(options=brief(OLAY, AVE, LUB1))
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last", product_name="the Aveeno"), st, [])
    assert asins([plan.product]) == asins([AVE])
    plan, _, _ = turn(U(intents=["product_info"], product_ref="last", product_name="body lotion"), st, [])
    assert asins(plan.products) == asins([OLAY, AVE, LUB1])     # every option matches: the whole list
    plan, _, _ = turn(U(intents=["product_info"], product_ref="last", product_name="it"), st, [])
    assert asins(plan.products) == asins([OLAY, AVE, LUB1])     # "it" is not a name


def test_real_log_promo_code_prices_the_current_product():
    st = DialogueState(options=brief(LUB2, LUB1), discussed=brief(LUB1), city="HN_HUB", quantity=3)
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="none", promo_code="WELCOME10"), st, [LUB1])
    assert [(c["name"], c["args"]["product_id"], c["args"]["promo_code"], c["args"]["quantity"])
            for c in plan.tool_calls] == [(PRICE, LUB1["asin"], "WELCOME10", 3)]


KORU = P("B08KSL7JCH", "Koru Fold & Roll Yoga Mat - Patented Design, Cleaner Alternative to Traditional Yoga Mats", 24.95,
         ["Dimensions: 24 x 68 x 6mm"])
STAKT = P("B0STAKT001", "Stakt Foldable Yoga Mat Pro - Non-Slip 2-in-1 Fitness Exercise Mat", 31.95, ["Non-slip grip"])
GAIAM = P("B0D4MD7RBF", "Gaiam Yoga Mat Classic Print, 4mm Non-Slip Mat", 32.49, ["non-slip texture"])
GAIAM2 = P("B01GORFTZ8", "Gaiam Yoga Mat - Premium 6mm Print Reversible Non-Slip", 66.95, ["non-slip"])


def _after_koru():
    """Real log: 'Is the Koru yoga mat in stock?' then 'How much is it?'."""
    _, st, _ = turn(U(intents=["stock_check"], product_ref="new", product_name="Koru yoga mat"), DialogueState(), [KORU])
    _, st, _ = turn(U(intents=["price_quote"], product_ref="last"), st, [KORU])
    return st


def test_real_log_browse_other_after_a_product():
    """'ok then show me other non-slip yoga mats under $35' -> model: browse, product_ref=all_options, no name."""
    st = _after_koru()
    plan, st, ctx = turn(U(intents=["browse"], product_ref="all_options", features=["non-slip"], max_price=35), st,
                         [KORU, STAKT, GAIAM, GAIAM2])
    assert plan.browse and plan.product is None
    assert asins(ctx) == asins([STAKT, GAIAM])          # not the Koru, nothing over $35
    from services.rag.agent.dialogue import browse_reply
    text = browse_reply(plan, st, ctx)
    assert text.startswith("Here are options for yoga mat under $35:") and "Koru" not in text


def test_real_log_show_me_more_after_browse():
    st = _after_koru()
    _, st, _ = turn(U(intents=["browse"], product_ref="all_options", features=["non-slip"], max_price=35), st,
                    [KORU, STAKT])
    plan, st, ctx = turn(U(intents=["browse"], product_ref="none", wants_more=True), st, [KORU, STAKT, GAIAM])
    assert plan.browse and asins(ctx) == asins([GAIAM])


def test_compare_the_products_named():
    st = DialogueState(discussed=brief(GE, UK, W))
    plan, _, _ = turn(U(intents=["compare"], mentioned=[UK["asin"], W["asin"]]), st)
    assert asins(plan.products) == asins([UK, W])


def test_real_log_full_product_name_labelled_browse_shows_the_product():
    tent = P("B0DSLZBQYR", "Big Agnes Copper Spur UL - Backpacking Tent", 45.95)
    unp = P("B0GK6H23J5", "UNP Camping Tent 8 Person Waterproof Big Tunnel Tent with Screen Porch", 20.95)
    plan, st, ctx = turn(U(intents=["browse"], product_ref="new", product_name="Big Agnes Copper Spur tent"),
                         DialogueState(), [tent, unp])
    assert plan.product["asin"] == tent["asin"] and not plan.browse and asins(st.discussed) == [tent["asin"]]
    plan, st, ctx = turn(U(intents=["browse"], product_ref="new", product_name="tent"), DialogueState(), [tent, unp])
    assert plan.browse                                          # a product type: still a list


def test_named_conversation_product_wins_over_last():
    st = DialogueState(discussed=brief(GE, UK, W))
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last", mentioned=[GE["asin"]]), st)
    assert plan.product["asin"] == GE["asin"]


def test_seen_keeps_ten_products_for_names():
    st = DialogueState()
    for i in range(12):
        st.remember({"asin": f"A{i}", "title": f"Product {i}"})
    assert [p["asin"] for p in st.discussed] == ["A9", "A10", "A11"] and len(st.seen) == 10
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="last", mentioned=["A3"]), st)
    assert plan.product["asin"] == "A3"


def test_back_to_a_discussed_product_by_a_shorter_name():
    """product_name 'Shark vacuum' matches 3 Shark vacuums in the catalog, but one was discussed: that one."""
    shark = P("B089TQB1RB", "Shark AZ2002 Vertex Powered Lift-Away Upright Vacuum with DuoClean PowerFins", 73.49)
    gevi = P("B0HBVJCKKW", "Gevi 14-Cup Drip Coffee Maker, Programmable With Glass Carafe", 27.99)
    st = DialogueState(discussed=brief(shark, gevi), seen=brief(shark, gevi))
    plan, _, _ = turn(U(intents=["price_quote"], product_ref="new", product_name="Shark vacuum",
                        mentioned=[shark["asin"]]), st)
    assert plan.product["asin"] == shark["asin"] and plan.reply is None


def test_conv_eval_full_name_while_another_product_is_discussed():
    """Conversation eval: 'I also need earbuds. Tell me about the JBL Tune Buds 2' (the tent being discussed) showed a
    list, because browsing excludes the current product and the full-name rule required an empty exclude list."""
    tent = P("B0DSLZBQYR", "Big Agnes Copper Spur UL - Backpacking Tent", 45.95)
    buds2 = P("B0DW9B9L7G", "JBL Tune Buds 2 - Noise Cancelling Earbuds - Black", 45.49)
    buds1 = P("B0C1QWWZR4", "JBL Tune Buds - Noise Cancelling Earbuds - Black", 35.99)
    st = DialogueState(discussed=brief(tent), seen=brief(tent))
    plan, st, ctx = turn(U(intents=["browse"], product_ref="new", product_name="JBL Tune Buds 2"), st,
                         [buds2, buds1, tent])
    assert plan.product["asin"] == buds2["asin"] and not plan.browse and st.current["asin"] == buds2["asin"]
    _, st, _ = turn(U(intents=["browse"], product_ref="none", wants_more=True), st, [buds1, tent])   # "show me more"
    assert st.current["asin"] == buds2["asin"]