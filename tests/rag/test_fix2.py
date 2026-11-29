"""fix2: references need a word for them; catalog brand names found by code (no GPU, no ERP files)."""
from services.rag.agent.dialogue import DialogueState
from services.rag.agent.names import NameIndex
from services.rag.agent.nlu import Understanding, _ground_names, _ground_refs, _name_phrase

TITLES = [
    "NutriBullet Special Edition NutriBullet Pro 900 - Watt Blender (White)",
    "nutribullet Pro Personal Blender, 32 Ounce Cup, 900 Watts",
    "nutribullet Personal Blender for Shakes, 24 Ounces",
    "Osprey Ozone Laptop Backpack with Ventilated AirScape Backpanel, Black OS",
    "Osprey Daylite Expandable 26+6 Travel Pack, Black OS",
    "Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701",
    "Fitpolo Smart Watch for Men", "Fitpolo Smart Watch for Women", "Fitpolo Kids Watch",
    "Good Housekeeping Laptop Backpack", "Lenovo Laptop Backpack B210, 15.6-Inch",
    *[f"Generic Laptop Backpack model {i}" for i in range(15)],
    *[f"Smart Watch Band {i}" for i in range(15)],
]
IX = NameIndex(TITLES)
NINJA = {"asin": "B0855B5Z6F", "title": TITLES[5]}
TENT = {"asin": "B0DSLZBQYR", "title": "Big Agnes Copper Spur UL - Backpacking Tent"}
BUDS2 = {"asin": "B0DW9B9L7G", "title": "JBL Tune Buds 2 - Noise Cancelling Earbuds - Black"}
VIBE = {"asin": "B0BQPZ7DMV", "title": "JBL Vibe Buds - True Wireless Earbuds - Black"}
FRYER = {"asin": "B0D2Y6SRKY", "title": "Fritaire Glass Air Fryer Non Toxic, 9-in-1 Pro, Rotisserie, Self Cleaning"}


def U(**kw):
    return Understanding(**{"intents": ["product_info"], **kw})


def test_index_brands_skip_common_words():
    assert {"nutribullet", "osprey", "ninja", "fitpolo"} <= IX.brands
    assert "good" not in IX.brands and "smart" not in IX.brands and "generic" in IX.brands
    assert IX.is_model_name("osprey", {"osprey", "ozone"})
    assert not IX.is_model_name("fitpolo", {"fitpolo", "watch"})          # brand + type: browsing


def test_name_phrase_stops_at_punctuation_and_function_words():
    assert _name_phrase("And the NutriBullet Pro 900?", "nutribullet") == "NutriBullet Pro 900"
    assert _name_phrase("Tell me about the Osprey Ozone", "osprey") == "Osprey Ozone"
    assert _name_phrase("is the Ninja blender in stock?", "ninja") == "Ninja blender"


def test_new_brand_the_model_missed_becomes_a_new_name():
    st = DialogueState(discussed=[NINJA], options=[NINJA])
    u = _ground_names(U(product_ref="last", features=["powerful"]), "And the NutriBullet Pro 900?", st, IX)
    assert (u.product_ref, u.product_name, u.intents) == ("new", "NutriBullet Pro 900", ["product_info"])


def test_brand_plus_model_word_is_a_product_not_browsing():
    st = DialogueState(discussed=[TENT, BUDS2, FRYER])
    msg = "One more thing, I need a backpack for my laptop. Tell me about the Osprey Ozone"
    for raw in (U(intents=["browse"], product_ref="new", product_name="backpack"),
                U(intents=["browse"], product_ref="new", product_name="Osprey Ozone")):
        u = _ground_names(raw, msg, st, IX)
        assert (u.product_ref, u.product_name, u.intents) == ("new", "Osprey Ozone", ["product_info"])


def test_brand_and_type_stays_browsing_and_known_brands_are_left_alone():
    u = _ground_names(U(intents=["browse"], product_ref="new", product_name="fitpolo watches"),
                      "do u sell fitpolo watches?", DialogueState(), IX)
    assert u.intents == ["browse"] and u.product_name == "fitpolo watches"
    st = DialogueState(discussed=[NINJA, {"asin": "B0BT8QCPHZ", "title": TITLES[0]}])
    raw = U(intents=["price_quote"], product_ref="last", promo_code="SAVE5")
    assert _ground_names(raw, "How much is the NutriBullet to Saigon with code SAVE5?", st, IX) == raw
    assert _ground_names(U(intents=["compare"]), "compare it with the Osprey Ozone", st, IX).product_name is None
    assert _ground_names(raw, "anything", st, NameIndex([])) == raw                    # no catalog: no change


def test_position_and_price_references_need_a_word():
    st = DialogueState(discussed=[TENT, BUDS2, FRYER])
    assert _ground_refs(U(product_ref="first_discussed"), "Is it easy to clean?", st).product_ref == "last"
    assert _ground_refs(U(product_ref="most_expensive"), "Is it easy to clean?", st).product_ref == "last"
    assert _ground_refs(U(product_ref="first_discussed"), "how much is the first one?", st).product_ref == \
        "first_discussed"
    assert _ground_refs(U(product_ref="cheapest", for_whom="men"), "what about the cheaper one for men?",
                        st).product_ref == "cheapest"
    assert _ground_refs(U(product_ref="most_expensive"), "and the pricier one?", st).product_ref == "most_expensive"


def test_the_other_one_without_a_list():
    st = DialogueState(discussed=[BUDS2, VIBE])                      # no options on screen
    u = _ground_refs(U(intents=["price_quote"], product_ref="option_2"), "the other one, how much to Saigon?", st)
    assert u.product_ref == "other"
    u = _ground_refs(U(intents=["price_quote"], product_ref="option_2"), "how much to Saigon?", st)
    assert u.product_ref == "last"                                   # no list and no "second": not an option
    u = _ground_refs(U(product_ref="option_2"), "the second one?", st)
    assert u.product_ref == "option_2"