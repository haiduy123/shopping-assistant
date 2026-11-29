from __future__ import annotations

import ast
import json
import re
import uuid
from typing import Any, Iterable

_PRICE_RE = re.compile(r"(\d{1,3}(?:,\d{3})+(?:\.\d{1,2})?|\d+(?:\.\d{1,2})?)")
_BRAND_FROM_RE = re.compile(r"\bfrom\s+([A-Z][\w&'.]*(?:\s+[A-Z&][\w&'.]*){0,3})\s*(?:[-,|]|$)")


# ------------------------------------------------------------------ cleaning helpers (pure, unit-tested)
def parse_features(raw: Any) -> list[str]:
    if raw is None:
        return []
    if isinstance(raw, list):
        items = raw
    else:
        text = str(raw).strip()
        items = None
        if text.startswith("["):
            for parser in (ast.literal_eval, json.loads):
                try:
                    items = parser(text)
                    break
                except (ValueError, SyntaxError, json.JSONDecodeError):
                    continue
        if items is None:
            items = [text]
    return [str(x).strip() for x in items if str(x).strip()]


def parse_price(raw: Any) -> float | None:
    if isinstance(raw, (int, float)):
        return float(raw)
    if not raw:
        return None
    m = _PRICE_RE.search(str(raw))
    return float(m.group(1).replace(",", "")) if m else None


def extract_brand(raw: dict[str, Any]) -> str:
    for key in ("brand", "store"):
        if raw.get(key):
            return str(raw[key]).strip()
    title = raw.get("title", "")
    m = _BRAND_FROM_RE.search(title)
    if m:
        return m.group(1).strip()
    words = title.split()
    return words[0].strip(" ,.-") if words else "Unknown"


def point_id(asin: str, chunk_key: str) -> str:
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"{asin}:{chunk_key}"))


def build_record(raw: dict[str, Any], erp_prices: dict[str, float] | None = None) -> dict[str, Any]:
    """Clean one raw product. The ERP list price wins over the catalog string ("Updating quantity", "")."""
    asin = str(raw["asin"]).strip().upper()
    catalog_price = parse_price(raw.get("price"))
    erp_price = (erp_prices or {}).get(asin)
    return {
        "asin": asin,
        "title": raw.get("title", "").strip(),
        "brand": extract_brand(raw),  # heuristic: your data has no brand field
        "price": erp_price if erp_price is not None else catalog_price,
        "price_source": "erp" if erp_price is not None else ("catalog" if catalog_price is not None else None),
        "features": parse_features(raw.get("product_features") or raw.get("features")),
    }


def build_chunks(rec: dict[str, Any]) -> list[dict[str, str]]:
    """One overview chunk + one chunk per feature. Each chunk starts with its own content and ends with
    the product title, so if the embedder truncates (128 tokens for MiniLM) only the title is cut."""
    price = f"${rec['price']:.2f}" if rec["price"] is not None else "price not available"
    chunks = [{"key": "overview", "type": "overview",
               "text": f"{rec['title']}\nBrand: {rec['brand']} | Price: {price} | ASIN: {rec['asin']}"}]
    for i, feat in enumerate(rec["features"]):
        chunks.append({"key": f"feature_{i}", "type": "feature", "text": f"{feat}\nProduct: {rec['title']}"})
    return chunks


def batched(items: list, n: int) -> Iterable[list]:
    for i in range(0, len(items), n):
        yield items[i:i + n]
