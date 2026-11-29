from __future__ import annotations

import asyncio
import os
from typing import Any, Literal

from loguru import logger
from pydantic import BaseModel, Field
from qdrant_client.http import models

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
    
from services.core.config import settings
from services.rag.retrieval.vector_store import get_dense_encoder, get_qdrant_client, get_reranker, get_sparse_encoder

Mode = Literal["dense", "sparse", "hybrid"]

class RetrievalError(RuntimeError):
    pass

class SearchFilters(BaseModel):
    brand: str | None = Field(None, description="Exact brand name")
    min_price: float | None = Field(None, ge=0)
    max_price: float | None = Field(None, ge=0)

    def to_qdrant(self) -> models.Filter | None:
        must: list[Any] = []
        if self.brand:
            must.append(models.FieldCondition(key="brand", match=models.MatchValue(value=self.brand)))
        if self.min_price is not None or self.max_price is not None:
            must.append(models.FieldCondition(key="price", range=models.Range(gte=self.min_price, lte=self.max_price)))
        return models.Filter(must=must) if must else None
    
class RAGRetriever:
    def __init__(self):
        logger.info("Initializing hybrid retriever ...")
        self.qdrant = get_qdrant_client()
        self.encoder = get_dense_encoder()
        self.sparse_encoder = get_sparse_encoder()
        self.reranker = get_reranker()
        
    def _candidates(self, query: str, mode: Mode, qfilter: models.Filter | None) -> list[Any]:
        name, limit = settings.QDRANT_COLLECTION_NAME, settings.PREFETCH_LIMIT
        dense = sparse = None
        if mode in ("dense", "hybrid"):
            dense = self.encoder.encode(query, normalize_embeddings=True).tolist()
        if mode in ("sparse", "hybrid"):
            emb = next(iter(self.sparse_encoder.query_embed(query)))
            sparse = models.SparseVector(indices=emb.indices.tolist(), values=emb.values.tolist())

        if mode == "dense":
            return self.qdrant.query_points(name, query=dense, using="dense_vector", query_filter=qfilter,
                                            limit=limit, with_payload=True).points
        if mode == "sparse":
            return self.qdrant.query_points(name, query=sparse, using="sparse_vector", query_filter=qfilter,
                                            limit=limit, with_payload=True).points
        return self.qdrant.query_points(
            name,
            prefetch=[models.Prefetch(query=dense, using="dense_vector", filter=qfilter, limit=limit),
                      models.Prefetch(query=sparse, using="sparse_vector", filter=qfilter, limit=limit)],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=limit, with_payload=True,
        ).points
    
    def search(self, query: str, top_k: int = 3, filters: SearchFilters | None = None,
               mode: Mode = "hybrid", rerank: bool = True) -> list[dict[str, Any]]:
        top_k = max(1, min(top_k, settings.MAX_TOP_K))
        try:
            hits = self._candidates(query, mode, filters.to_qdrant() if filters else None)
        except Exception as e:
            logger.exception("Vector search failed")
            raise RetrievalError(str(e)) from e
        if not hits:
            return []

        if rerank:
            scores = [float(s) for s in self.reranker.predict([(query, h.payload.get("content", "")) for h in hits],
                                                               batch_size=32)]
            ranked = sorted(zip(hits, scores), key=lambda x: x[1], reverse=True)
        else:
            ranked = [(h, float(h.score)) for h in hits]  # already sorted by Qdrant

        # group chunks by product; a product's score is its best chunk's score
        products: dict[str, dict[str, Any]] = {}
        for hit, score in ranked:
            p = hit.payload
            item = products.setdefault(p["asin"], {
                "asin": p["asin"], "title": p.get("title"), "brand": p.get("brand"), "price": p.get("price"),
                "features": p.get("features", []), "score": score, "matched_chunks": [],
            })
            if len(item["matched_chunks"]) < 2:
                item["matched_chunks"].append(p.get("content", ""))
        return list(products.values())[:top_k]

    async def asearch(self, query: str, top_k: int = 3, filters: SearchFilters | None = None) -> list[dict[str, Any]]:
        """Runs the CPU-heavy work in a thread so FastAPI's event loop stays free.
        Mode and reranker come from RETRIEVAL_MODE / RETRIEVAL_RERANK (default hybrid + rerank): set them only to
        measure retrieval end to end (ablation), e.g. RETRIEVAL_MODE=dense RETRIEVAL_RERANK=0."""
        mode, rerank = retrieval_config()
        return await asyncio.to_thread(self.search, query, top_k, filters, mode, rerank)


def retrieval_config() -> tuple[Mode, bool]:
    """(mode, rerank) used by the API. Read at call time so a test can change it; invalid values fail loudly."""
    mode = os.getenv("RETRIEVAL_MODE", "hybrid").strip().lower()
    if mode not in ("dense", "sparse", "hybrid"):
        raise ValueError(f"RETRIEVAL_MODE must be dense, sparse or hybrid, not {mode!r}")
    rerank = os.getenv("RETRIEVAL_RERANK", "1").strip().lower() not in ("0", "false", "no", "off")
    return mode, rerank

