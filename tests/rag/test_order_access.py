"""Order status acts for the signed-in customer only (OWASP LLM06 excessive agency / LLM02 disclosure):
no customer -> sign in; another customer's order -> the same answer as an unknown ID; the model cannot pass a
customer ID; the tool cache never serves one customer's order to another."""
import asyncio
import json

from services.rag.agent.agent_executor import RAGAgentExecutor
from services.rag.agent.sessions import ToolCache, _MemoryKV
from services.rag.agent.tools import OrderStatusInput, acts_for_customer, run_tool
from services.core.config import settings

ORDERS = json.loads((settings.ERP_DIR / "orders.json").read_text(encoding="utf-8"))
OID, ORDER = next(iter(ORDERS.items()))
OWNER = ORDER["customer_id"]
OTHER = next(o["customer_id"] for o in ORDERS.values() if o["customer_id"] != OWNER)


def order(args, customer_id=None):
    return asyncio.run(run_tool("get_order_status", args, customer_id=customer_id))


def test_owner_sees_the_order():
    r = order({"order_id": OID}, customer_id=OWNER)
    assert r["order_id"] == OID and r["tracking_number"] == ORDER["tracking_number"]


def test_signed_out_must_sign_in():
    r = order({"order_id": OID})
    assert r["error"] == "sign_in_required" and ORDER["tracking_number"] not in json.dumps(r)


def test_another_customers_order_looks_like_an_unknown_id():
    theirs = order({"order_id": OID}, customer_id=OTHER)
    unknown = order({"order_id": "ORD000000"}, customer_id=OTHER)
    assert theirs["error"] == unknown["error"] == "order_not_found"
    assert theirs["message"].replace(OID, "X") == unknown["message"].replace("ORD000000", "X")   # no oracle
    assert ORDER["tracking_number"] not in json.dumps(theirs)


def test_the_model_cannot_pass_a_customer_id():
    assert "customer_id" not in OrderStatusInput.model_json_schema()["properties"]
    r = order({"order_id": OID, "customer_id": OWNER})          # smuggled in the args: ignored
    assert r["error"] == "sign_in_required"
    assert acts_for_customer("get_order_status") and not acts_for_customer("calculate_price_quote")


def test_cache_is_per_customer():
    ex = RAGAgentExecutor(llm=object(), cache=ToolCache(_MemoryKV()))

    async def go():
        mine = await ex._tool("get_order_status", {"order_id": OID}, OWNER)      # cached for the owner
        theirs = await ex._tool("get_order_status", {"order_id": OID}, OTHER)    # must not hit that cache
        anon = await ex._tool("get_order_status", {"order_id": OID}, None)
        return mine, theirs, anon

    mine, theirs, anon = asyncio.run(go())
    assert mine["tracking_number"] == ORDER["tracking_number"]
    assert theirs["error"] == "order_not_found" and anon["error"] == "sign_in_required"
