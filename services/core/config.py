from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _env(name: str, default: str) -> str:
    return os.getenv(name, default)


class Settings(BaseModel):
    # ---- data
    DATA_DIR: Path = Path(_env("DATA_DIR", str(PROJECT_ROOT / "data")))

    @property
    def PRODUCTS_DIR(self) -> Path:
        return self.DATA_DIR / "rag/local_amazon_data"

    @property
    def ERP_DIR(self) -> Path:
        return self.DATA_DIR / "rag/erp"

    # ---- vector store: set QDRANT_URL to use a Qdrant server (recommended), otherwise local folder mode
    QDRANT_URL: str | None = os.getenv("QDRANT_URL") or None
    QDRANT_STORAGE_PATH: str = _env("QDRANT_STORAGE_PATH", str(PROJECT_ROOT / "data/rag/qdrant_local_storage"))
    QDRANT_COLLECTION_NAME: str = _env("QDRANT_COLLECTION_NAME", "amazon_products")

    # ---- retrieval models (multilingual, so Vietnamese questions work; small enough for CPU)
    DENSE_MODEL: str = _env("DENSE_MODEL", "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
    SPARSE_MODEL: str = _env("SPARSE_MODEL", "Qdrant/bm25")
    RERANKER_MODEL: str = _env("RERANKER_MODEL", "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1")
    EMBED_DEVICE: str = _env("EMBED_DEVICE", "cuda")  # keep the 8 GB GPU for the LLM; "cuda" if you have spare VRAM
    PREFETCH_LIMIT: int = int(_env("PREFETCH_LIMIT", "30"))
    MAX_TOP_K: int = int(_env("MAX_TOP_K", "10"))
    CONTEXT_CHARS_PER_DOC: int = int(_env("CONTEXT_CHARS_PER_DOC", "900"))

    # ---- self-hosted LLM: vLLM (default) or Ollama, both expose an OpenAI-style HTTP API on localhost
    LLM_BASE_URL: str = _env("LLM_BASE_URL", "http://localhost:8001/v1")
    LLM_MODEL: str = _env("LLM_MODEL", "Qwen/Qwen2.5-1.5B-Instruct")
    LLM_API_KEY: str = _env("LLM_API_KEY", "local-no-key")  # required by the client library, ignored by vLLM
    LLM_TEMPERATURE: float = float(_env("LLM_TEMPERATURE", "0.1"))
    LLM_MAX_TOKENS: int = int(_env("LLM_MAX_TOKENS", "256"))
    LLM_TIMEOUT_S: float = float(_env("LLM_TIMEOUT_S", "60"))
    AGENT_MAX_STEPS: int = int(_env("AGENT_MAX_STEPS", "6"))
    MAX_HISTORY_MESSAGES: int = int(_env("MAX_HISTORY_MESSAGES", "12"))  # 4k context window on 8 GB

    # ---- mock ERP
    ERP_LATENCY_SECONDS: float = float(_env("ERP_LATENCY_SECONDS", "0.05"))

    QUERY_REWRITE: bool = os.getenv("QUERY_REWRITE", "true").lower() == "true"
    INTENT_ROUTER: bool = os.getenv("INTENT_ROUTER", "true").lower() == "true"
    ROUTER_MIN_SCORE: float = float(os.getenv("ROUTER_MIN_SCORE", "0.45"))


settings = Settings()
