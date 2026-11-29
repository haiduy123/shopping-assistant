from __future__ import annotations

from functools import lru_cache

from loguru import logger
from qdrant_client import QdrantClient

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parents[3]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
    
from services.core.config import settings


def _device() -> str:
    """EMBED_DEVICE=cpu by default: on an 8 GB card the GPU belongs to the LLM."""
    if settings.EMBED_DEVICE.startswith("cuda"):
        try:
            import torch
            if torch.cuda.is_available():
                return settings.EMBED_DEVICE
        except ImportError:
            pass
        logger.warning("EMBED_DEVICE=cuda requested but CUDA is unavailable; using CPU")
    return "cpu"


@lru_cache(maxsize=1)
def get_qdrant_client() -> QdrantClient:
    if settings.QDRANT_URL:
        logger.info(f"Connecting to Qdrant server at {settings.QDRANT_URL}")
        return QdrantClient(url=settings.QDRANT_URL)
    logger.warning("Using Qdrant local folder mode (single process only). Set QDRANT_URL for a server.")
    return QdrantClient(path=settings.QDRANT_STORAGE_PATH)


@lru_cache(maxsize=1)
def get_dense_encoder():
    from sentence_transformers import SentenceTransformer
    logger.info(f"Loading dense encoder {settings.DENSE_MODEL}")
    return SentenceTransformer(settings.DENSE_MODEL, device=_device())


@lru_cache(maxsize=1)
def get_sparse_encoder():
    from fastembed import SparseTextEmbedding
    logger.info(f"Loading sparse encoder {settings.SPARSE_MODEL}")
    return SparseTextEmbedding(model_name=settings.SPARSE_MODEL)


@lru_cache(maxsize=1)
def get_reranker():
    from sentence_transformers import CrossEncoder
    logger.info(f"Loading reranker {settings.RERANKER_MODEL}")
    return CrossEncoder(settings.RERANKER_MODEL, max_length=512, device=_device())
