from __future__ import annotations

import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Awaitable, Callable, Literal

from loguru import logger
from pydantic import BaseModel, Field

PROJECT_ROOT = Path(__file__).resolve().parents[3]  # services/rag/agent/tools.py -> project root
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from services.rag.integrations.erp_client import MockERPClient, NotFoundError, get_erp_client  # noqa: E402

HubCode = Literal["HN_HUB", "DN_HUB", "SG_HUB"]
HUB_CITY = {"HN_HUB": "Hanoi", "DN_HUB": "Da Nang", "SG_HUB": "Ho Chi Minh City"}  # SG = Saigon, not Singapore

ORDER_STATUS_TEXT = {
    "processing": "The order was received and is being prepared.",
    "packed": "The order is packed and waiting for the carrier.",
    "shipped": "The order is on its way.",
    "delivered": "The order was delivered.",
    "cancelled": "The order was cancelled.",
    "returned": "The order was returned.",
}



class PriceQuoteInput(BaseModel):
    product_id: str = Field(..., description="Product ASIN only, e.g. 'B0ABC12345'")
    destination_hub: HubCode | None = Field(
        None, description="Hub closest to the customer: HN_HUB (Hanoi/North), DN_HUB (Da Nang/Central), "
                          "SG_HUB (Ho Chi Minh City/South). Leave empty if the customer gave no city.")
    quantity: int = Field(1, ge=1, le=100, description="Number of units. Use 1 if the customer did not say a number; do not ask.")
    promo_code: str | None = Field(None, description="Promo code, only if the customer gave one")



class StockCheckInput(BaseModel):
    product_id: str = Field(..., description="Product ASIN only, e.g. 'B0ABC12345'")
    quantity: int = Field(1, ge=1, le=1000, description="Quantity the customer wants")
    preferred_hub: HubCode | None = Field(None, description="Hub closest to the customer, if known")



class OrderStatusInput(BaseModel):
    order_id: str = Field(..., description="Order ID given by the customer, e.g. 'ORD123456'")


def _error(code: str, message: str, **extra: Any) -> dict[str, Any]:
    return {"error": code, "message": message, **extra}


def normalize_asin(value: object) -> str:
    """'ASIN:B0FNC6FVCN' -> 'B0FNC6FVCN' (the model sometimes copies the label from the prompt)."""
    m = re.search(r"\b([A-Z0-9]{10})\b", str(value).upper())
    return m.group(1) if m else str(value).strip().upper()


def _title(product: dict[str, Any], max_chars: int = 80) -> str:
    """Product name from the ERP record (scripts/add_titles_to_inventory.py adds it), shortened for the prompt."""
    title = str(product.get("title") or product["product_id"])
    return title if len(title) <= max_chars else title[:max_chars].rsplit(" ", 1)[0]


def _r(x: float) -> float:
    return round(x + 1e-9, 2)


async def calculate_price_quote(product_id: str, destination_hub: str | None = None, quantity: int = 1,
                                promo_code: str | None = None, erp: MockERPClient | None = None) -> dict[str, Any]:
    """Final price: ERP list price x quantity, optional promo code, VAT and shipping from a hub."""
    erp = erp or get_erp_client()
    product_id = normalize_asin(product_id)
    try:
        product = await erp.get_product(product_id)
        hub = await erp.get_hub(destination_hub) if destination_hub else None
    except NotFoundError as e:
        return _error("not_found", f"Unknown product or hub: {e}", valid_hubs=erp.hub_codes)

    if hub is None:  # no city yet: give the product price, ask for the city for shipping and the total
        return {
            "product_id": product["product_id"],
            "title": _title(product),
            "summary": (f"Price: ${_r(product['list_price_usd'])} per unit"
                        + (f", ${_r(product['list_price_usd'] * quantity)} for {quantity}" if quantity > 1 else "")
                        + ". VAT, shipping and the total depend on the delivery city: ask which city."),
            "quantity": quantity,
            "currency": "USD",
            "unit_price": _r(product["list_price_usd"]),
            "subtotal": _r(product["list_price_usd"] * quantity),
            "shipping_fee": None,
            "total": None,
        }

    subtotal = product["list_price_usd"] * quantity
    shipping = hub["base_fee_usd"] + hub["per_kg_usd"] * product["weight_kg"] * quantity
    discount, promo_status = 0.0, None

    if promo_code:
        promo = await erp.get_promotion(promo_code)
        if promo is None:
            promo_status = "invalid_code"
        elif not promo["active"]:
            promo_status = "expired"
        elif subtotal < promo["min_subtotal"]:
            promo_status = f"minimum_not_met (needs a subtotal of ${promo['min_subtotal']:.2f})"
        else:
            promo_status = "applied"
            if promo["type"] == "percent":
                discount = subtotal * promo["value"] / 100
            elif promo["type"] == "fixed":
                discount = min(promo["value"], subtotal)
            elif promo["type"] == "free_shipping":
                shipping = 0.0

    taxable = subtotal - discount
    vat = taxable * hub["vat_rate"]
    total = taxable + vat + shipping
    eta = hub.get("eta_days")
    eta_text = "-".join(map(str, eta)) if isinstance(eta, list) else str(eta)
    promo_text = ""
    if promo_status == "applied":
        promo_text = f", code {promo_code.upper()} applied" + (f" -${_r(discount)}" if discount else " (free shipping)")
    elif promo_status:
        promo_text = f", code {promo_code} not applied ({promo_status})"
    summary = (f"{quantity} x ${_r(product['list_price_usd'])} = ${_r(subtotal)}{promo_text}, VAT ${_r(vat)}, "
               f"shipping ${_r(shipping)} to {hub.get('city', destination_hub)}: TOTAL ${_r(total)}, "
               f"delivery in {eta_text} days.")
    return {
        "product_id": product["product_id"],
        "title": _title(product),           # the answer must name THIS product (not the last one discussed)
        "summary": summary,                 # ready-made sentence for the answer
        "hub": destination_hub,
        "hub_city": hub.get("city", HUB_CITY.get(destination_hub, destination_hub)),
        "quantity": quantity,
        "currency": "USD",
        "unit_price": _r(product["list_price_usd"]),
        "subtotal": _r(subtotal),
        "discount": _r(discount),
        "promo_code": promo_code.upper() if promo_code else None,
        "promo_status": promo_status,
        "vat_rate_percent": round(hub["vat_rate"] * 100, 1),
        "vat": _r(vat),
        "shipping_fee": _r(shipping),
        "free_shipping": shipping == 0,     # explicit, so a small model doesn't claim free shipping
        "total": _r(total),
        "estimated_delivery_days": hub["eta_days"],
        "in_stock_at_hub": product["stock"].get(destination_hub, 0) >= quantity,
    }


async def check_multi_warehouse_stock(product_id: str, quantity: int = 1, preferred_hub: str | None = None,
                                      erp: MockERPClient | None = None) -> dict[str, Any]:
    """Stock per hub and a fulfillment recommendation."""
    erp = erp or get_erp_client()
    product_id = normalize_asin(product_id)
    try:
        product = await erp.get_product(product_id)
    except NotFoundError:
        return _error("not_found", f"No product with ID {product_id}.")

    stock: dict[str, int] = product["stock"]
    able = [h for h, q in stock.items() if q >= quantity]
    total = sum(stock.values())

    if preferred_hub in able:
        rec = {"action": "ship_from_hub", "hub": preferred_hub}
    elif able:
        rec = {"action": "ship_from_hub", "hub": max(able, key=lambda h: stock[h])}
    elif total >= quantity:
        plan, left = {}, quantity
        for h in sorted(stock, key=stock.get, reverse=True):
            take = min(stock[h], left)
            if take:
                plan[h], left = take, left - take
            if not left:
                break
        rec = {"action": "split_shipment", "plan": plan}
    else:
        rec = {"action": "insufficient_stock", "restock_eta_days": product.get("restock_eta_days")}

    where = ", ".join(f"{HUB_CITY.get(h, h)} {n}" for h, n in stock.items())
    if rec["action"] == "ship_from_hub":
        summary = (f"{quantity} unit(s) can ship from {HUB_CITY.get(rec['hub'], rec['hub'])} "
                   f"({rec['hub']}). This is availability only, not an order.")
    elif rec["action"] == "split_shipment":
        summary = (f"No single warehouse has {quantity}; split: "
                   + ", ".join(f"{n} from {HUB_CITY.get(h, h)}" for h, n in rec["plan"].items()) + ".")
    else:
        eta = rec.get("restock_eta_days")
        summary = f"Only {total} in stock in total, not enough for {quantity}." + (f" Restock in {eta} days." if eta else "")

    return {
        "product_id": product["product_id"],
        "title": _title(product),
        "summary": f"In stock: {where} (total {total}). {summary}",  # ready-made sentence for the answer
        "quantity": quantity,
        "stock_by_hub": stock,
        "total_available": total,
        "recommendation": rec,
    }


SIGN_IN_MESSAGE = "Order details are only shown to the customer who placed the order. Please sign in first."


async def get_order_status(order_id: str, erp: MockERPClient | None = None,
                           customer_id: str | None = None) -> dict[str, Any]:
    """Order status, items, delivery estimate and tracking number, for the order's OWN customer only.

    customer_id is the signed-in customer, passed by code from the request, never by the model (it is not in
    OrderStatusInput, so the model cannot set it). Without it: sign in first. An order of another customer gets
    the SAME answer as an unknown ID, so the tool cannot be used to find out which order IDs exist."""
    if not customer_id:
        return _error("sign_in_required", SIGN_IN_MESSAGE)
    erp = erp or get_erp_client()
    not_found = _error("order_not_found", f"No order with ID {order_id} on this account. "
                                          "Ask the customer to double-check it.")
    try:
        o = await erp.get_order(order_id)
    except NotFoundError:
        return not_found
    if o.get("customer_id") != customer_id:
        logger.warning(f"[tools] order {order_id} asked by another customer")   # audit trail, no details
        return not_found
    items = "; ".join(f"{i['quantity']} x {i['title'][:60]}" for i in o["items"])
    return {
        "order_id": o["order_id"],
        "summary": (f"Order {o['order_id']}: {ORDER_STATUS_TEXT[o['status']]} From {HUB_CITY.get(o['fulfillment_hub'], o['fulfillment_hub'])}. "
                    f"Items: {items}. Estimated delivery: {o['estimated_delivery']}. Tracking: {o['tracking_number']}."),
        "status": o["status"],
        "status_text": ORDER_STATUS_TEXT[o["status"]],
        "created_at": o["created_at"],
        "fulfillment_hub": o["fulfillment_hub"],
        "items": [{"product_id": i["product_id"], "title": i["title"], "quantity": i["quantity"]} for i in o["items"]],
        "estimated_delivery": o["estimated_delivery"],
        "delivered_at": o["delivered_at"],
        "tracking_number": o["tracking_number"],
    }


@dataclass(frozen=True)
class ToolSpec:
    name: str
    description: str
    args_schema: type[BaseModel]
    coroutine: Callable[..., Awaitable[dict[str, Any]]]
    acts_for_customer: bool = False    # gets the signed-in customer_id from code (on-behalf-of), not from the model


TOOL_SPECS: list[ToolSpec] = [
    ToolSpec("calculate_price_quote",
             "Final price a customer pays for a product: list price, promo code, VAT, shipping fee and delivery "
             "time from a hub. Use for any question about total cost, tax, shipping or discounts.",
             PriceQuoteInput, calculate_price_quote),
    ToolSpec("check_multi_warehouse_stock",
             "Real-time stock of a product in each warehouse (Hanoi, Da Nang, Ho Chi Minh City) and where to "
             "ship from. Use for availability and quantity questions.",
             StockCheckInput, check_multi_warehouse_stock),
    ToolSpec("get_order_status",
             "Status, items, delivery estimate and tracking number of an existing order. Use when the customer "
             "gives an order ID.",
             OrderStatusInput, get_order_status, acts_for_customer=True),
]
TOOLS_BY_NAME = {t.name: t for t in TOOL_SPECS}


async def run_tool(name: str, args: dict[str, Any], erp: MockERPClient | None = None,
                   customer_id: str | None = None) -> dict[str, Any]:
    """Validate args with the tool's schema and run it. customer_id (the signed-in customer, from the request)
    goes only to tools that act for the customer; the args come from the plan or the model and never carry it."""
    spec = TOOLS_BY_NAME.get(name)
    if spec is None:
        return _error("unknown_tool", f"Tool {name} does not exist.", valid_tools=list(TOOLS_BY_NAME))
    validated = spec.args_schema.model_validate(args)
    extra = {"customer_id": customer_id} if spec.acts_for_customer else {}
    return await spec.coroutine(**validated.model_dump(), erp=erp, **extra)


def acts_for_customer(name: str) -> bool:
    spec = TOOLS_BY_NAME.get(name)
    return bool(spec and spec.acts_for_customer)


def openai_tool_schemas() -> list[dict[str, Any]]:
    """Tool definitions in function-calling format (chat template for fine-tuning, docs)."""
    return [{"type": "function", "function": {"name": t.name, "description": t.description,
                                               "parameters": t.args_schema.model_json_schema()}}
            for t in TOOL_SPECS]