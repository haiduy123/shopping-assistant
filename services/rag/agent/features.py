from __future__ import annotations

import ast
import json
import re
from collections import OrderedDict
from typing import Any, Protocol

import numpy as np

_SPLIT = re.compile(r"(?<=[.;!?])\s+|\s*[|•【]\s*|\s+-\s+")


class FeatureMatcher(Protocol):
    def check(self, products: list[dict[str, Any]], features: list[str]) -> list[list[bool]]:
        """For each product, for each feature: is it mentioned?"""


def as_feature_list(value: Any) -> list[str]:
    """product_features comes as a list, or as a STRING holding a list ('["a", "b"]'): always return list[str]."""
    if value is None:
        return []
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if str(v).strip()]
    text = str(value).strip()
    if text.startswith("["):
        for parse in (json.loads, ast.literal_eval):
            try:
                parsed = parse(text)
            except (ValueError, SyntaxError):
                continue
            if isinstance(parsed, list):
                return [str(v).strip() for v in parsed if str(v).strip()]
    return [text] if text else []


def segments(product: dict[str, Any], max_segments: int = 24) -> list[str]:
    """Title + each sentence of the feature bullets, short enough to compare one fact at a time."""
    parts = [str(product.get("title") or "")]
    for bullet in as_feature_list(product.get("features")):
        bullet = bullet.replace("】", ": ")                       # Amazon style "【Waterproof】IP68 ..."
        parts += [s.strip(" :") for s in _SPLIT.split(bullet) if len(s.strip(" :")) > 3]
    return [p[:200] for p in parts if p][:max_segments]


def _compact(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def literal_mentions(product: dict[str, Any], feature: str) -> bool:
    """The feature is written in the product text: "non-slip" matches "Non-Slip", "NON SLIP" and "nonslip"."""
    text = " ".join(segments(product)).lower()
    words = re.findall(r"[a-z0-9]+", feature.lower())
    return bool(words) and (_compact(feature) in _compact(text) or all(w in text for w in words))


class LiteralFeatureMatcher:
    """Fallback without an embedder (and for unit tests): the feature is written in the product text."""

    def check(self, products: list[dict[str, Any]], features: list[str]) -> list[list[bool]]:
        return [[literal_mentions(p, f) for f in features] for p in products]


class EmbeddingFeatureMatcher:
    def __init__(self, encoder: Any, threshold: float = 0.6, cache_size: int = 2048):
        """encoder: the retrieval SentenceTransformer (anything with .encode(list, normalize_embeddings=True))."""
        self.encoder = encoder
        self.threshold = threshold
        self.cache_size = cache_size
        self._cache: OrderedDict[str, np.ndarray] = OrderedDict()   # product -> segment vectors

    def _encode(self, texts: list[str]) -> np.ndarray:
        return np.asarray(self.encoder.encode(texts, normalize_embeddings=True), dtype=np.float32)

    def _product_vectors(self, product: dict[str, Any]) -> np.ndarray:
        key = str(product.get("asin") or product.get("title"))
        if key in self._cache:
            self._cache.move_to_end(key)
            return self._cache[key]
        vectors = self._encode(segments(product))
        self._cache[key] = vectors
        if len(self._cache) > self.cache_size:
            self._cache.popitem(last=False)
        return vectors

    def similarities(self, products: list[dict[str, Any]], features: list[str]) -> list[list[float]]:
        """Best similarity of each feature with each product (for calibration and debugging)."""
        if not products or not features:
            return [[0.0] * len(features) for _ in products]
        f = self._encode(features)                                   # (F, d), unit vectors
        return [(f @ self._product_vectors(p).T).max(axis=1).round(3).tolist() for p in products]

    def check(self, products: list[dict[str, Any]], features: list[str]) -> list[list[bool]]:
        """Written in the text (exact, always right) OR close in meaning (paraphrases: "fragrance-free" ~
        "no added perfume"). A short phrase vs a long sentence scores low with MiniLM, so meaning alone misses
        "non-slip" in "STICKY NON SLIP TEXTURE: ..."."""
        sims = self.similarities(products, features)
        return [[literal_mentions(p, f) or s >= self.threshold for f, s in zip(features, row, strict=True)]
                for p, row in zip(products, sims, strict=True)]


def count_hits(matcher: FeatureMatcher, products: list[dict[str, Any]], features: list[str]) -> dict[str, int]:
    """ASIN -> number of requested features the product mentions (used to rank browse results)."""
    if not features or not products:
        return {}
    return {p["asin"]: sum(row) for p, row in zip(products, matcher.check(products, features), strict=True)}


def feature_report(products: list[dict[str, Any]], features: list[str], checks: list[list[bool]]) -> str:
    """One line for the prompt: what the descriptions say about each asked feature, per product."""
    rows = []
    for i, (p, row) in enumerate(zip(products, checks, strict=True), 1):
        said = ", ".join(f"{f}: {'mentioned' if ok else 'not mentioned'}" for f, ok in zip(features, row, strict=True))
        rows.append(f"{i}. {str(p.get('title'))[:50]} -> {said}")
    return " Feature check from the product descriptions (use it, do not guess): " + "; ".join(rows) + "."