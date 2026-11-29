"""Product lookup by ASIN from the local catalog files (+ ERP list price), in the same shape as search results.

Used to put the product the customer is asking about first in PRODUCTS, even when the search ranked it lower.
"""
from __future__ import annotations

import json
from functools import lru_cache
from typing import Any

from services.core.config import settings
from services.rag.agent.features import as_feature_list


@lru_cache(maxsize=1)
def _erp_prices() -> dict[str, float]:
    path = settings.ERP_DIR / "inventory.json"
    if not path.exists():
        return {}
    return {k: v["list_price_usd"] for k, v in json.loads(path.read_text(encoding="utf-8")).items()}


@lru_cache(maxsize=4096)
def get_product(asin: str) -> dict[str, Any] | None:
    path = settings.PRODUCTS_DIR / f"{asin}.json"
    if not path.exists():
        return None
    d = json.loads(path.read_text(encoding="utf-8"))
    features = as_feature_list(d.get("product_features") or d.get("features"))   # often a string holding a list
    return {"asin": d.get("asin", asin), "title": d.get("title"), "brand": d.get("brand"),
            "price": _erp_prices().get(asin), "features": features,
            "score": None}
