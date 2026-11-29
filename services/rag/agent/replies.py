from __future__ import annotations

from typing import Any

from services.rag.agent.tools import HUB_CITY

FACT_INTENTS = {"price_quote", "stock_check", "order_status"}
FACT_TOOLS = {"calculate_price_quote", "check_multi_warehouse_stock", "get_order_status"}


def facts_only(intents: list[str], tool_calls: list[dict[str, Any]], asked_features: list[str]) -> bool:
    """True when every part of the turn is answered by the tool results alone."""
    return (bool(tool_calls) and bool(intents) and set(intents) <= FACT_INTENTS and not asked_features
            and all(c["name"] in FACT_TOOLS for c in tool_calls))


def _usd(x: float | None) -> str:
    return f"${x:.2f}" if x is not None else "?"


def _days(eta: Any) -> str:
    if isinstance(eta, (list, tuple)) and len(eta) == 2:
        return f"{eta[0]}-{eta[1]} days"
    return f"{eta} days"


def _hub(code: str | None) -> str:
    return HUB_CITY.get(code or "", code or "?")


def price_reply(r: dict[str, Any]) -> str:
    title, q = r.get("title", "This product"), r.get("quantity", 1)
    if r.get("total") is None:                                   # no delivery city yet
        each = f"{_usd(r.get('unit_price'))} per unit" + (f" ({_usd(r.get('subtotal'))} for {q})" if q > 1 else "")
        return (f"{title} costs {each}. Which city should I deliver to (Hanoi, Da Nang or Ho Chi Minh City)? "
                "Then I can give you the total with VAT and shipping.")
    code, status = r.get("promo_code"), r.get("promo_status") or ""
    if not code:
        promo = ""
    elif status == "applied":
        promo = (f" Code {code} applied: -{_usd(r.get('discount'))}." if r.get("discount")
                 else f" Code {code} applied: free shipping.")
    elif status == "expired":
        promo = f" Code {code} has expired, so it was not applied."
    elif status == "invalid_code":
        promo = f" Code {code} is not valid, so it was not applied."
    elif status.startswith("minimum_not_met"):
        need = status.split("$", 1)[1].rstrip(")") if "$" in status else ""
        promo = (f" Code {code} needs a subtotal of at least ${need}, so it was not applied." if need
                 else f" Code {code} could not be applied to this order.")
    else:
        promo = f" Code {code} was not applied."
    return (f"{title}: {q} x {_usd(r.get('unit_price'))} = {_usd(r.get('subtotal'))}.{promo} "
            f"VAT {_usd(r.get('vat'))}, shipping {_usd(r.get('shipping_fee'))} to {r.get('hub_city') or _hub(r.get('hub'))}. "
            f"Total: {_usd(r.get('total'))}, delivery in {_days(r.get('estimated_delivery_days'))}.")


def stock_reply(r: dict[str, Any]) -> str:
    title, q = r.get("title", "This product"), r.get("quantity", 1)
    stock: dict[str, int] = r.get("stock_by_hub") or {}
    where = ", ".join(f"{_hub(h)} {n}" for h, n in stock.items())
    rec = r.get("recommendation") or {}
    action = rec.get("action")
    if action == "ship_from_hub":
        tail = f"{q} unit(s) can ship from {_hub(rec.get('hub'))}."
    elif action == "split_shipment":
        parts = ", ".join(f"{n} from {_hub(h)}" for h, n in (rec.get("plan") or {}).items())
        tail = f"No single warehouse has {q}, but we can split the shipment: {parts}."
    else:
        eta = rec.get("restock_eta_days")
        tail = (f"Only {r.get('total_available', 0)} in stock in total, not enough for {q}."
                + (f" Restock expected in {eta} days." if eta else ""))
    return f"{title} stock: {where}. {tail} (This is availability only, not an order.)"


def order_reply(r: dict[str, Any]) -> str:
    items = "; ".join(f"{i['quantity']} x {i['title'][:60]}" for i in r.get("items") or [])
    parts = [f"Order {r['order_id']}: {r.get('status_text', r.get('status', ''))}",
             f"Shipped from {_hub(r.get('fulfillment_hub'))}." if r.get("fulfillment_hub") else "",
             f"Items: {items}." if items else ""]
    if r.get("delivered_at"):
        parts.append(f"Delivered on {r['delivered_at']}.")
    elif r.get("estimated_delivery"):
        parts.append(f"Estimated delivery: {r['estimated_delivery']}.")
    if r.get("tracking_number"):
        parts.append(f"Tracking number: {r['tracking_number']}.")
    return " ".join(p for p in parts if p)


_WRITERS = {"calculate_price_quote": price_reply, "check_multi_warehouse_stock": stock_reply,
            "get_order_status": order_reply}


def fact_reply(results: list[tuple[str, dict[str, Any]]]) -> str:
    """One answer for all tool results of the turn: [(tool name, result dict), ...]."""
    lines = []
    for name, r in results:
        if not isinstance(r, dict):
            lines.append("This information is temporarily unavailable.")
        elif r.get("error"):
            lines.append(str(r.get("message") or "This information is temporarily unavailable."))
        else:
            lines.append(_WRITERS[name](r))
    return "\n".join(lines)