from __future__ import annotations

import argparse
import json
from pathlib import Path

from loguru import logger
from qdrant_client import QdrantClient
from qdrant_client.http import models

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
    
from services.core.config import settings
from services.rag.retrieval.preprocessing import batched, build_chunks, build_record, point_id

class ProductRAGIngestion:
    def __init__(self, client: QdrantClient | None = None):
        from services.rag.retrieval.vector_store import get_dense_encoder, get_qdrant_client, get_sparse_encoder
        self.qdrant = client or get_qdrant_client()
        self.dense_encoder = get_dense_encoder()
        self.sparse_encoder = get_sparse_encoder()
        self.dim = self.dense_encoder.get_sentence_embedding_dimension()

    def ensure_collection(self, recreate: bool = False) -> None:
        name = settings.QDRANT_COLLECTION_NAME
        exists = self.qdrant.collection_exists(name)
        if exists and recreate:
            self.qdrant.delete_collection(name)
            exists = False
        if exists:
            size = self.qdrant.get_collection(name).config.params.vectors["dense_vector"].size
            if size != self.dim:
                raise ValueError(f"Collection '{name}' has dim {size} but {settings.DENSE_MODEL} produces {self.dim}. "
                                 "Re-run ingestion with --recreate.")
            return
        
        self.qdrant.create_collection(
            collection_name=name,
            vectors_config={"dense_vector": models.VectorParams(size=self.dim, distance=models.Distance.COSINE)},
            sparse_vectors_config={"sparse_vector": models.SparseVectorParams(modifier=models.Modifier.IDF)},
        )
        for field, schema in [("asin", models.PayloadSchemaType.KEYWORD), ("brand", models.PayloadSchemaType.KEYWORD),
                              ("price", models.PayloadSchemaType.FLOAT)]:
            try:
                self.qdrant.create_payload_index(name, field_name=field, field_schema=schema)
            except Exception as e:  # local mode ignores indexes
                logger.debug(f"Payload index {field} skipped: {e}")
        logger.info(f"Created collection {name} (dim={self.dim})")


    @staticmethod
    def _erp_prices() -> dict[str, float]:
        path = settings.ERP_DIR / "inventory.json"
        if not path.exists():
            return {}
        return {k: v["list_price_usd"] for k, v in json.loads(path.read_text(encoding="utf-8")).items()}
    
    def run_ingestion(self, products_dir: Path | None = None, recreate: bool = False, batch_size: int = 128) -> dict[str, int]:
        products_dir = products_dir or settings.PRODUCTS_DIR
        if not products_dir.exists():
            raise FileNotFoundError(f"{products_dir} not found. Run scripts/generate_fake_data.py first.")

        self.ensure_collection(recreate=recreate)
        erp_prices = self._erp_prices()

        records, failed = [], 0

        for path in sorted(products_dir.glob("*.json")):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                if not raw.get("asin"):
                    logger.warning(f"{path.name}: missing asin, skipped")
                    continue
                records.append(build_record(raw, erp_prices))
            except Exception as e:
                failed += 1
                logger.error(f"{path.name}: {e}")

        chunk_rows = []
        for rec in records:
            payload_base = {k: rec[k] for k in ("asin", "title", "brand", "price", "price_source", "features")}
            for ch in build_chunks(rec):
                chunk_rows.append((point_id(rec["asin"], ch["key"]),
                                    {**payload_base, "chunk_type": ch["type"], "content": ch["text"]}))
                
        name = settings.QDRANT_COLLECTION_NAME

        asins = [r["asin"] for r in records]

        for group in batched(asins, 500):
            self.qdrant.delete(name, points_selector=models.FilterSelector(filter=models.Filter(
                must=[models.FieldCondition(key="asin", match=models.MatchAny(any=group))]
            )))

        for batch in batched(chunk_rows, batch_size):
            texts = [p["content"] for _, p in batch]
            dense = self.dense_encoder.encode(texts, batch_size=batch_size, normalize_embeddings=True)
            sparse = list(self.sparse_encoder.embed(texts, batch_size=batch_size))
            points = [
                models.PointStruct(
                    id=pid,
                    vector={"dense_vector": d.tolist(),
                            "sparse_vector": models.SparseVector(indices=s.indices.tolist(), values=s.values.tolist())},
                    payload=payload,
                )
                for (pid, payload), d, s in zip(batch, dense, sparse)
            ]
            self.qdrant.upsert(collection_name=name, points=points)

        stats = {"products": len(records), "chunks": len(chunk_rows), "failed_files": failed}
        logger.info(f"Ingestion finished: {stats}")
        return stats


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--recreate", action="store_true", help="drop and rebuild the collection")
    args = ap.parse_args()
    ingestion = ProductRAGIngestion()
    try:
        ingestion.run_ingestion(recreate=args.recreate)
    finally:
        ingestion.qdrant.close()