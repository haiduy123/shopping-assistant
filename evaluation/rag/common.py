"""Shared helpers for the evaluation scripts: paths, JSONL files, catalog/ERP access, product names, statistics,
and the run manifest (which code, data and models produced a result file).

Datasets and results are versioned: EVAL_VERSION=v2 (default) reads evaluation/rag/data/v2/ and writes
evaluation/rag/results/v2/. EVAL_VERSION=v1 keeps the old flat folders (data/, results/) for the earlier runs.
"""
from __future__ import annotations

import datetime as _dt
import hashlib
import json
import math
import os
import platform
import random
import re
import subprocess
import sys
import urllib.request
from collections.abc import Iterable
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]           # project root (the folder with services/ and serving/)
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

EVAL_VERSION = os.getenv("EVAL_VERSION", "v2")
DATA_ROOT = ROOT / "evaluation/rag" / "data"
RESULTS_ROOT = ROOT / "evaluation/rag" / "results"
DATA = DATA_ROOT if EVAL_VERSION == "v1" else DATA_ROOT / EVAL_VERSION
RESULTS = RESULTS_ROOT if EVAL_VERSION == "v1" else RESULTS_ROOT / EVAL_VERSION
SFT_FILES = [ROOT / "training/rag/nlu_lora/data/train.jsonl", ROOT / "training/rag/nlu_lora/data/val.jsonl"]
API_URL = os.getenv("EVAL_API_URL", "http://localhost:8000")

from services.core.config import settings  # noqa: E402


# ------------------------------------------------------------------ files
def read_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise SystemExit(f"{path} not found. Build it first (see eval/README.md).")
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def write_jsonl(path: Path, rows: Iterable[dict[str, Any]]) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = list(rows)
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return len(rows)


def write_json(path: Path, data: Any) -> None:
    """Result files (under RESULTS) get a 'manifest': code fingerprint, dataset fingerprint, models, env flags."""
    path.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, dict) and "manifest" not in data and _inside(path, RESULTS):
        data = {**data, "manifest": run_manifest()}
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def _inside(path: Path, folder: Path) -> bool:
    try:
        path.resolve().relative_to(folder.resolve())
        return True
    except ValueError:
        return False


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


# ------------------------------------------------------------------ run manifest
CODE_DIRS = ("services", "serving", "evaluation/rag")
ENV_KEYS = ("LLM_MODEL", "NLU_MODEL", "NLU_FEW_SHOT", "LLM_BASE_URL", "LLM_TEMPERATURE", "LLM_MAX_TOKENS",
            "EMBED_DEVICE", "DENSE_MODEL", "RERANKER_MODEL", "PREFETCH_LIMIT", "RETRIEVAL_MODE", "RETRIEVAL_RERANK",
            "MAX_CONCURRENT_TURNS", "QUEUE_TIMEOUT_S", "REDIS_URL", "RATE_LIMIT_PER_MIN", "EVAL_CONFIG")


def code_fingerprint() -> dict[str, str]:
    """sha256 over every .py file of the code that produces the numbers (path + content), per folder and total.
    Two results with the same 'all' fingerprint were produced by exactly the same code."""
    out, total = {}, hashlib.sha256()
    for d in CODE_DIRS:
        h = hashlib.sha256()
        for p in sorted((ROOT / d).rglob("*.py")):
            if "__pycache__" in p.parts or "results" in p.parts:
                continue
            rel = p.relative_to(ROOT).as_posix().encode()
            body = p.read_bytes()
            h.update(rel + b"\0" + body + b"\0")
            total.update(rel + b"\0" + body + b"\0")
        out[d] = h.hexdigest()[:12]
    out["all"] = total.hexdigest()[:12]
    return out


def _get_json(url: str, timeout: float = 2.0) -> Any:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 (configured local URL)
            return json.loads(r.read().decode())
    except Exception as e:  # noqa: BLE001 (a manifest must never break a run)
        return {"unreachable": repr(e)[:120]}


def _git() -> dict[str, Any]:
    try:
        rev = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True,
                             timeout=3).stdout.strip()
        dirty = bool(subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True,
                                    timeout=3).stdout.strip())
        return {"commit": rev or None, "dirty": dirty}
    except Exception:  # noqa: BLE001
        return {"commit": None}


@lru_cache(maxsize=1)
def run_manifest() -> dict[str, Any]:
    models = _get_json(f"{settings.LLM_BASE_URL.rstrip('/')}/models")
    data_manifest = DATA / "MANIFEST.json"
    return {
        "eval_version": EVAL_VERSION,
        "created_utc": _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds"),
        "code": code_fingerprint(),
        "git": _git(),
        "dataset": json.loads(data_manifest.read_text(encoding="utf-8")).get("fingerprint")
        if data_manifest.exists() else None,
        "env": {k: os.getenv(k) for k in ENV_KEYS if os.getenv(k) is not None},
        "vllm_models": [m.get("id") for m in models.get("data", [])] if isinstance(models, dict) and "data" in models
        else models,
        "api_health": _get_json(f"{API_URL}/health"),
        "python": platform.python_version(),
    }


# ------------------------------------------------------------------ catalog / ERP
@lru_cache(maxsize=1)
def erp(name: str) -> dict[str, Any]:
    return json.loads((settings.ERP_DIR / f"{name}.json").read_text(encoding="utf-8"))


CUSTOMER_HEADER = os.getenv("CUSTOMER_HEADER", "x-customer-id")


def customer_headers(conv: dict[str, Any]) -> dict[str, str]:
    """The conversation's customer is signed in: the owner of the order(s) it asks about (the API shows an order
    only to its own customer). Conversations without an order lookup run signed out, as before."""
    orders = erp("orders")
    for t in conv.get("turns", []):
        for tool in (t.get("expect") or {}).get("tools", []):
            oid = tool.get("args", {}).get("order_id") if tool.get("name") == "get_order_status" else None
            owner = (orders.get(oid) or {}).get("customer_id") if oid else None
            if owner:
                return {CUSTOMER_HEADER: owner}
    return {}


@lru_cache(maxsize=1)
def products() -> dict[str, dict[str, Any]]:
    """ASIN -> {asin, title, price, stock} for products that are in the ERP AND have a catalog file."""
    out = {}
    for asin, v in erp("inventory").items():
        title = v.get("title")
        if title and (settings.PRODUCTS_DIR / f"{asin}.json").exists():
            out[asin] = {"asin": asin, "title": " ".join(str(title).split()), "price": v["list_price_usd"],
                         "stock": v.get("stock", {})}
    return out


def brief(p: dict[str, Any]) -> dict[str, str]:
    """The shape DialogueState stores."""
    return {"asin": p["asin"], "title": p["title"]}


_WORD = re.compile(r"[a-z0-9]+")


def words(text: str) -> frozenset[str]:
    """Lower-case words, plural 's' removed (same idea as dialogue._words). Cached: titles are compared often."""
    return _words_cached(text)


@lru_cache(maxsize=200_000)
def _words_cached(text: str) -> frozenset[str]:
    return frozenset(w[:-1] if len(w) > 3 and w.endswith("s") else w for w in _WORD.findall(text.lower()))


def name_part(title: str) -> str:
    """The product NAME: the title before the first ' - ', ',', '(' or ':'."""
    return re.split(r"\s[-–|]\s|,|\(|:", title)[0].strip()


def short_name(title: str, n: int = 3) -> str:
    """First n words of the name, without symbols: 'Shark AZ2002 Vertex Powered ...' -> 'Shark AZ2002 Vertex'."""
    return " ".join(re.sub(r"[^\w\s'&.-]", " ", name_part(title)).split()[:n])


GENERIC = {"smart", "classic", "winter", "summer", "premium", "new", "upgraded", "portable", "professional", "electric",
           "the", "mens", "womens", "men", "women", "kids", "large", "small", "mini", "extra", "ultra", "soft", "super",
           "pro", "original", "adjustable", "wireless", "waterproof", "heavy", "luxury", "natural", "organic", "set",
           "pack", "cotton", "black", "white", "big", "baby", "home", "office", "camping", "gaming", "travel", "best",
           "amazon", "military", "militrary"}


def customer_name(asin: str, type_name: str, catalog: dict[str, dict[str, Any]]) -> str | None:
    """How a customer would name this product: brand (+ model word) + type, e.g. 'PowerXL air fryer',
    'Fitpolo smart watch' -> only if those words match exactly this one product in the catalog."""
    tokens = [t.replace("'s", "") for t in re.findall(r"[A-Za-z][\w'&.-]*", name_part(catalog[asin]["title"]))]
    if not tokens or tokens[0].lower() in GENERIC or not (tokens[0][0].isupper() or tokens[0].isupper()):
        return None
    tw = words(type_name)
    candidates = [f"{tokens[0]} {type_name}"]
    model_word = len(tokens) > 1 and (tokens[1][0].isupper() or any(ch.isdigit() for ch in tokens[1]))
    if model_word and tokens[1].lower() not in tw and tokens[1].lower() not in GENERIC:
        candidates += [f"{tokens[0]} {tokens[1]} {type_name}", f"{tokens[0]} {tokens[1]}"]
    for name in candidates:
        w = words(name)
        if len(w) >= 2 and sum(1 for p in catalog.values() if w <= words(p["title"])) == 1:
            return name
    return None


def unique_short_name(asin: str, catalog: dict[str, dict[str, Any]], max_words: int = 5) -> str | None:
    """Shortest name prefix (2+ words) whose words appear in this product's title only: a name a customer could type
    that the catalog can resolve to exactly one product."""
    title = catalog[asin]["title"]
    for n in range(2, max_words + 1):
        name = short_name(title, n)
        w = words(name)
        if len(w) < 2:
            continue
        if sum(1 for p in catalog.values() if w <= words(p["title"])) == 1:
            return name
    return None


# ------------------------------------------------------------------ statistics
def percentile(values: list[float], q: float) -> float | None:
    """q in [0, 100], linear interpolation; None for an empty list."""
    if not values:
        return None
    v = sorted(values)
    k = (len(v) - 1) * q / 100
    lo, hi = math.floor(k), math.ceil(k)
    return v[lo] if lo == hi else v[lo] + (v[hi] - v[lo]) * (k - lo)


def pct(n: int, d: int) -> str:
    return f"{100 * n / d:5.1f}%" if d else "  n/a"


def table(header: list[str], rows: list[list[Any]]) -> str:
    """A Markdown table (prints fine in a terminal too)."""
    cells = [[str(c) for c in r] for r in [header, *rows]]
    widths = [max(len(r[i]) for r in cells) for i in range(len(header))]
    line = lambda r: "| " + " | ".join(c.ljust(widths[i]) for i, c in enumerate(r)) + " |"  # noqa: E731
    return "\n".join([line(cells[0]), "|" + "|".join("-" * (w + 2) for w in widths) + "|", *map(line, cells[1:])])


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson interval for a proportion k/n (better than +-1.96*SE for small n or p near 0/1)."""
    if not n:
        return (0.0, 0.0)
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def bootstrap_ci(groups: list[list[bool]], n_boot: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% bootstrap interval for the share of True over all items, resampling whole GROUPS (conversations):
    turns of one conversation depend on each other, so resampling single turns would be too optimistic."""
    if not groups:
        return (0.0, 0.0)
    rng = random.Random(seed)
    stats = []
    for _ in range(n_boot):
        sample = [groups[rng.randrange(len(groups))] for _ in groups]
        n = sum(len(g) for g in sample)
        stats.append(sum(sum(g) for g in sample) / n if n else 0.0)
    stats.sort()
    return (stats[int(0.025 * n_boot)], stats[int(0.975 * n_boot) - 1])


def ci_str(lo: float, hi: float) -> str:
    return f"[{100 * lo:.1f}, {100 * hi:.1f}]"


# ------------------------------------------------------------------ product pools for the v2 datasets
def in_name(type_name: str, title: str) -> bool:
    """The type words are in the product NAME, not only in the tail of the title: 'Desk Décor' at the end of a
    '4D Build ... Puzzle Model Kit, Desk Décor' title does not make it a desk (bug of the v1 test set)."""
    return words(type_name) <= words(name_part(title))


def trained_asins(catalog: dict[str, dict[str, Any]], type_names: Iterable[str],
                  files: Iterable[Path] = SFT_FILES) -> set[str]:
    """Products the LoRA adapter saw in training: its title (as the NLU prompt shows it, 60 chars) or the name a
    customer would use appears in the training prompts. Test sets must not contain them (leakage)."""
    text = []
    for f in files:
        if f.exists():
            for line in f.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    msgs = json.loads(line).get("messages", [])
                    text += [m["content"] for m in msgs if m.get("role") == "user"]
    if not text:
        return set()
    blob = "\n".join(text).lower()
    seen = {a for a, p in catalog.items() if p["title"][:60].lower() in blob}
    for t in type_names:
        tw = words(t)
        for a, p in catalog.items():
            if a not in seen and tw <= words(p["title"]):
                n = customer_name(a, t, catalog)
                if n and n.lower() in blob:
                    seen.add(a)
    return seen
