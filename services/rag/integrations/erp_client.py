from __future__ import annotations

import asyncio
import json
from functools import cached_property
from pathlib import Path
from typing import Any

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
    
from services.core.config import settings


class NotFoundError(LookupError):
    pass


class MockERPClient:
    def __init__(self, erp_dir: Path | None = None, latency_s: float | None = None):
        self._dir = erp_dir or settings.ERP_DIR
        self._latency = settings.ERP_LATENCY_SECONDS if latency_s is None else latency_s

    def _load(self, name: str) -> dict[str, Any]:
        path = self._dir / f"{name}.json"
        if not path.exists():
            raise FileNotFoundError(f"{path} not found. Run: python scripts/generate_fake_data.py")
        return json.loads(path.read_text(encoding="utf-8"))

    @cached_property
    def _inventory(self) -> dict[str, Any]:
        return self._load("inventory")

    @cached_property
    def _hubs(self) -> dict[str, Any]:
        return self._load("hubs")

    @cached_property
    def _promotions(self) -> dict[str, Any]:
        return self._load("promotions")

    @cached_property
    def _orders(self) -> dict[str, Any]:
        return self._load("orders")

    async def _sleep(self) -> None:
        if self._latency:
            await asyncio.sleep(self._latency)  # simulate network latency

    @property
    def hub_codes(self) -> list[str]:
        return list(self._hubs)

    async def get_product(self, product_id: str) -> dict[str, Any]:
        await self._sleep()
        rec = self._inventory.get(product_id.strip().upper())
        if rec is None:
            raise NotFoundError(product_id)
        return rec

    async def get_hub(self, code: str) -> dict[str, Any]:
        hub = self._hubs.get(code)
        if hub is None:
            raise NotFoundError(code)
        return hub

    async def get_promotion(self, code: str) -> dict[str, Any] | None:
        return self._promotions.get(code.strip().upper())

    async def get_order(self, order_id: str) -> dict[str, Any]:
        await self._sleep()
        order = self._orders.get(order_id.strip().upper().replace(" ", ""))
        if order is None:
            raise NotFoundError(order_id)
        return order

    def list_price_lookup(self) -> dict[str, float]:
        """Synchronous helper for ingestion: ASIN -> authoritative list price."""
        return {k: v["list_price_usd"] for k, v in self._inventory.items()}


_default: MockERPClient | None = None


def get_erp_client() -> MockERPClient:
    global _default
    if _default is None:
        _default = MockERPClient()
    return _default
