"""Experiment A: the code checks must not break correct model answers (quantity, model numbers, "it"/"they")."""
from services.rag.agent.dialogue import DialogueState
from services.rag.agent.names import NameIndex
from services.rag.agent.nlu import (Understanding, _mentioned, _repair_intents, _ground_slots,
                                    _standalone_numbers)
import services.rag.agent.names as names


def U(**kw):
    return Understanding(**{"intents": ["price_quote"], **kw})


def slots(msg, **kw):
    st = DialogueState(last_intents=["price_quote"])
    return _repair_intents(_ground_slots(U(**kw), msg), st, msg)


def test_quantity_the_model_read_is_kept_when_the_number_stands_alone():
    for msg, n in [("change it to 4", 4), ("oops, 4 not one", 4), ("let's do 3", 3), ("actually 3 pls", 3)]:
        assert slots(msg, quantity=n).quantity == n, msg
    assert slots("And how much were the JBL Tune Buds 2 to Hanoi?", quantity=2).quantity is None   # a name
    assert _standalone_numbers("Will my 16 inch laptop fit? under $35") == set()                    # size, price


def test_instead_is_a_new_quantity_not_a_stock_question():
    assert slots("can I get 3 instead?", quantity=3).intents == ["price_quote"]
    assert slots("Can I get 10 from Da Nang?", quantity=10).intents == ["price_quote", "stock_check"]


def test_model_numbers_are_not_promo_codes(monkeypatch):
    monkeypatch.setattr(names, "default_index", lambda: NameIndex(["Vornado VH202 Space Heater",
                                                                   "Royal Kludge RK952 Keyboard"]))
    u = slots("do you have the RK952 keyboard?", intents=["product_info"])
    assert u.promo_code is None and u.intents == ["product_info"]
    assert slots("and the Vornado VH202 heater, how much?", promo_code="VH202").promo_code is None
    assert slots("can I use VIP15?").promo_code == "VIP15"
    assert slots("my code is VH202", promo_code="VH202").promo_code == "VH202"     # said to be a code


def test_brand_names_a_product_despite_it_and_they_mean_the_list():
    talked = [{"asin": "A", "title": "Beelicious Large AirFryer, 12-in-1"},
              {"asin": "B", "title": "Horavie Single Serve Coffee Maker"},
              {"asin": "C", "title": "HUANUO Ergonomic Office Chair"}]
    st = DialogueState(discussed=talked, seen=talked)
    assert _mentioned("back to the Beelicious air fryer, hw much is it?", st, compare=False) == ["A"]
    listed = [{"asin": "X", "title": "AreShark Office Chair - Mesh"},
              {"asin": "Y", "title": "Perfect POSTURE Height Adjustable Standing Desk Converter"},
              {"asin": "Z", "title": "Oline ErgoAir Ergonomic Office Chair – Adjustable Lumbar"}]
    assert _mentioned("are they adjustable height?", DialogueState(options=listed), compare=False) == []
