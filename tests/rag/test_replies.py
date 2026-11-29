"""Answers written by code from tool results (services/rag/agent/replies.py). No GPU, no ERP files."""
from services.rag.agent.replies import fact_reply, facts_only

QUOTE = {"product_id": "B0DSLZBQYR", "title": "Big Agnes Copper Spur UL - Backpacking Tent", "hub": "DN_HUB",
         "hub_city": "Da Nang", "quantity": 10, "unit_price": 45.95, "subtotal": 459.5, "discount": 0.0,
         "promo_code": None, "promo_status": None, "vat": 45.95, "shipping_fee": 32.8, "total": 538.25,
         "estimated_delivery_days": [2, 3]}
STOCK = {"product_id": "B0DSLZBQYR", "title": "Big Agnes Copper Spur UL - Backpacking Tent", "quantity": 10,
         "stock_by_hub": {"HN_HUB": 162, "DN_HUB": 5, "SG_HUB": 0}, "total_available": 167,
         "recommendation": {"action": "ship_from_hub", "hub": "HN_HUB"}}


def test_facts_only_needs_fact_intents_and_tools():
    calls = [{"name": "calculate_price_quote", "args": {}}]
    assert facts_only(["price_quote"], calls, [])
    assert facts_only(["price_quote", "stock_check"], calls + [{"name": "check_multi_warehouse_stock"}], [])
    assert not facts_only(["price_quote", "product_info"], calls, [])     # also a product question -> LLM
    assert not facts_only(["price_quote"], calls, ["waterproof"])         # asks about a feature -> LLM
    assert not facts_only(["price_quote"], [], [])                        # nothing fetched
    assert not facts_only(["compare"], calls, [])


def test_price_and_stock_state_the_total_and_the_stock():
    text = fact_reply([("calculate_price_quote", QUOTE), ("check_multi_warehouse_stock", STOCK)])
    assert "Total: $538.25" in text and "2-3 days" in text and "Da Nang" in text
    assert "Hanoi 162" in text and "Da Nang 5" in text and "can ship from Hanoi" in text


def test_promo_statuses():
    def promo(status, discount=0.0):
        return fact_reply([("calculate_price_quote", {**QUOTE, "promo_code": "VIP15", "promo_status": status,
                                                      "discount": discount})])
    assert "VIP15 applied: -$68.93" in promo("applied", 68.93)
    assert "expired" in promo("expired")
    assert "not valid" in promo("invalid_code")
    assert "at least $100.00" in promo("minimum_not_met (needs a subtotal of $100.00)")


def test_no_city_asks_for_it():
    text = fact_reply([("calculate_price_quote", {"title": "Koru Yoga Mat", "quantity": 1, "unit_price": 24.95,
                                                  "subtotal": 24.95, "total": None})])
    assert "$24.95 per unit" in text and "Which city" in text


def test_split_and_not_enough_stock():
    split = {**STOCK, "recommendation": {"action": "split_shipment", "plan": {"HN_HUB": 8, "DN_HUB": 2}}}
    assert "8 from Hanoi, 2 from Da Nang" in fact_reply([("check_multi_warehouse_stock", split)])
    short = {**STOCK, "total_available": 3, "recommendation": {"action": "insufficient_stock", "restock_eta_days": 14}}
    text = fact_reply([("check_multi_warehouse_stock", short)])
    assert "not enough for 10" in text and "14 days" in text


def test_orders_and_errors():
    order = {"order_id": "ORD654943", "status": "shipped", "status_text": "The order is on its way.",
             "fulfillment_hub": "SG_HUB", "items": [{"quantity": 1, "title": "Nike Varsity Elite Backpack"}],
             "estimated_delivery": "2026-10-02", "delivered_at": None, "tracking_number": "VN3489332906"}
    text = fact_reply([("get_order_status", order)])
    assert "VN3489332906" in text and "2026-10-02" in text and "on its way" in text
    cancelled = {**order, "status_text": "The order was cancelled.", "estimated_delivery": None,
                 "tracking_number": None}
    assert "Tracking" not in fact_reply([("get_order_status", cancelled)])
    missing = {"error": "order_not_found", "message": "No order with ID ORD999999. Ask the customer to double-check it."}
    assert "ORD999999" in fact_reply([("get_order_status", missing)])