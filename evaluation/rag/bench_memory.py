"""
GPU memory of one configuration (vLLM + API must run): where the 8 GB go and how much room is left for users.

    python evaluation/rag/bench_memory.py --tag lora --vllm-log vllm_lora.log
    python evaluation/rag/bench_memory.py --tag q-awq --vllm-log vllm_awq.log --burst 16

Start vLLM with its output in a file so the weights / KV numbers can be read:
    vllm serve ... 2>&1 | tee vllm_<config>.log

Measures
  idle            nvidia-smi: total used, per process (vLLM, API = embedding + reranker + CUDA context), free
  vLLM log        model weights GiB, KV cache size (tokens), max concurrency at --max-model-len (as vLLM reports)
  vLLM /metrics   cache_config_info: KV blocks x block size = KV tokens (when the log is not given)
  burst           --burst N need-based queries sent at once through the API while sampling every 0.25 s:
                  peak used memory per process, peak KV-cache usage %, preemptions (KV full -> recompute)
Note: vLLM reserves --gpu-memory-utilization x total at start, so ITS process size is fixed by that flag; what
changes with quantization is how much of that reservation is weights and how much is KV cache (= concurrent users).
Writes results/<version>/memory_<tag>.json and .md.
"""
from __future__ import annotations

import argparse
import asyncio
import re
import subprocess
import sys
import time
import uuid
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import API_URL, DATA, RESULTS, read_jsonl, settings, table, write_json  # noqa: E402
from evaluation.rag.load_test import _vllm_metrics  # noqa: E402

MIB = 1024 ** 2


def _cmdline(pid: int) -> str:
    try:
        return Path(f"/proc/{pid}/cmdline").read_bytes().replace(b"\0", b" ").decode(errors="replace")
    except OSError:
        return ""


def _role(pid: int, name: str) -> str:
    cmd = (_cmdline(pid) or name).lower()
    if "vllm" in cmd or "enginecore" in cmd:
        return "vllm"
    if "uvicorn" in cmd or "rag_service" in cmd:
        return "api"
    return "other"


def gpu_snapshot() -> dict[str, Any]:
    """nvidia-smi: device total / used and used memory per process (MiB). Empty dict without nvidia-smi."""
    try:
        dev = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total,memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=5).stdout.strip().splitlines()[0]
        apps = subprocess.run(["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory",
                               "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=5).stdout
    except (OSError, IndexError, subprocess.SubprocessError):
        return {}
    name, total, used = [x.strip() for x in dev.split(",")]
    procs: dict[str, float] = {}
    for line in apps.strip().splitlines():
        parts = [x.strip() for x in line.split(",")]
        if len(parts) == 3 and parts[0].isdigit():
            role = _role(int(parts[0]), parts[1])
            procs[role] = procs.get(role, 0.0) + float(parts[2])
    return {"gpu": name, "total_mib": float(total), "used_mib": float(used), "procs_mib": procs}


def parse_vllm_log(path: Path | None) -> dict[str, Any]:
    """Weights / KV numbers from a vLLM log (message wording differs between versions: several patterns)."""
    if not path or not path.exists():
        return {}
    text = path.read_text(encoding="utf-8", errors="replace")
    out: dict[str, Any] = {}
    pats = {
        "weights_gib": [r"(?:Model loading|Loading model weights) took ([\d.]+) ?Gi?B"],
        "kv_tokens": [r"GPU KV cache size: ([\d,]+) tokens"],
        "max_concurrency": [r"Maximum concurrency for [\d,]+ tokens per request: ([\d.]+)x"],
        "gpu_blocks": [r"# GPU blocks: (\d+)", r"num_gpu_blocks[=:] ?(\d+)"],
        "kv_cache_gib": [r"Available KV cache memory: ([\d.]+) ?Gi?B", r"KV cache memory: ([\d.]+) ?Gi?B"],
        "quantization": [r"quantization=([\w-]+)"],
        "kv_cache_dtype": [r"kv_cache_dtype=([\w-]+)"],
        "dtype": [r"dtype=(torch\.\w+|\w+)"],
    }
    for key, rxs in pats.items():
        for rx in rxs:
            if found := re.findall(rx, text):
                v = found[-1].replace(",", "")                     # last start in the file = the current one
                try:
                    out[key] = float(v) if key not in ("quantization", "kv_cache_dtype", "dtype") else v
                except ValueError:
                    out[key] = v
                break
    return out


def vllm_cache_info() -> dict[str, Any]:
    """vllm:cache_config_info labels (block_size, num_gpu_blocks) from /metrics."""
    import urllib.request
    base = settings.LLM_BASE_URL.rstrip("/").removesuffix("/v1")
    try:
        with urllib.request.urlopen(f"{base}/metrics", timeout=3) as r:  # noqa: S310 (configured local URL)
            text = r.read().decode()
    except Exception:  # noqa: BLE001
        return {}
    for line in text.splitlines():
        if line.startswith("vllm:cache_config_info{"):
            labels = dict(re.findall(r'(\w+)="([^"]*)"', line))
            out = {k: labels[k] for k in ("block_size", "num_gpu_blocks", "cache_dtype", "gpu_memory_utilization")
                   if k in labels}
            if "block_size" in out and str(out.get("num_gpu_blocks", "")).isdigit():
                out["kv_tokens"] = int(out["block_size"]) * int(out["num_gpu_blocks"])
            return out
    return {}


async def burst(n: int, url: str) -> dict[str, Any]:
    import httpx
    rows = read_jsonl(DATA / "retrieval_needs.jsonl")[:n]
    samples: list[dict[str, Any]] = []
    stop = asyncio.Event()

    async def sampler() -> None:
        while not stop.is_set():
            snap, m = await asyncio.gather(asyncio.to_thread(gpu_snapshot), asyncio.to_thread(_vllm_metrics))
            samples.append({**snap, "kv": m.get("kv"), "preemptions": m.get("preemptions")})
            await asyncio.sleep(0.25)

    async with httpx.AsyncClient(timeout=180) as client:
        task = asyncio.create_task(sampler())
        t0 = time.perf_counter()
        resps = await asyncio.gather(*(client.post(f"{url}/api/v1/chat", json={
            "query": r["query"], "session_id": f"mem-{uuid.uuid4().hex[:8]}"}) for r in rows), return_exceptions=True)
        wall = time.perf_counter() - t0
        stop.set()
        await task
    ok = sum(1 for r in resps if not isinstance(r, Exception) and r.status_code == 200)
    pre = [s["preemptions"] for s in samples if s.get("preemptions") is not None]
    peak = {}
    for s in samples:
        for role, v in (s.get("procs_mib") or {}).items():
            peak[role] = max(peak.get(role, 0.0), v)
    return {"n": n, "ok": ok, "wall_s": wall,
            "peak_used_mib": max((s.get("used_mib", 0) for s in samples), default=None),
            "peak_procs_mib": peak,
            "peak_kv": max((s["kv"] for s in samples if s.get("kv") is not None), default=None),
            "preemptions": (max(pre) - min(pre)) if pre else None, "samples": len(samples)}


async def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True)
    ap.add_argument("--vllm-log", type=Path, help="file with the output of `vllm serve` (tee) for weights / KV")
    ap.add_argument("--burst", type=int, default=16, help="queries sent at once (0 = idle snapshot only)")
    ap.add_argument("--url", default=API_URL)
    args = ap.parse_args()

    idle = gpu_snapshot()
    if not idle:
        print("nvidia-smi not found: per-process memory is missing (vLLM numbers still recorded)")
    log = parse_vllm_log(args.vllm_log)
    if args.vllm_log and not log:
        print(f"no vLLM memory lines found in {args.vllm_log} (was it started with `2>&1 | tee`?)")
    cache = vllm_cache_info()
    b = await burst(args.burst, args.url) if args.burst else {}

    def gib(mib: float | None) -> str:
        return "-" if mib is None else f"{mib / 1024:.2f}"

    kv_tokens = log.get("kv_tokens") or cache.get("kv_tokens")
    if kv_tokens is None and log.get("gpu_blocks") and cache.get("block_size"):
        kv_tokens = log["gpu_blocks"] * int(cache["block_size"])
    procs = idle.get("procs_mib", {})
    rows = [
        ["GPU", idle.get("gpu", "-")],
        ["total GiB", gib(idle.get("total_mib"))],
        ["used at idle GiB (all processes)", gib(idle.get("used_mib"))],
        ["free at idle GiB", gib(idle["total_mib"] - idle["used_mib"]) if idle else "-"],
        ["vLLM process GiB (fixed by --gpu-memory-utilization)", gib(procs.get("vllm"))],
        ["API process GiB (embedding + reranker + CUDA context)", gib(procs.get("api"))],
        ["model weights GiB (vLLM log)", f"{log['weights_gib']:.2f}" if "weights_gib" in log else "-"],
        ["KV cache GiB (vLLM log)", f"{log['kv_cache_gib']:.2f}" if "kv_cache_gib" in log else "-"],
        ["KV cache tokens", f"{int(kv_tokens):,}" if kv_tokens else "-"],
        ["max concurrent requests at max-model-len (vLLM log)",
         f"{log['max_concurrency']:.1f}" if "max_concurrency" in log else "-"],
        ["quantization / KV dtype", f"{log.get('quantization', 'none')} / {log.get('kv_cache_dtype') or cache.get('cache_dtype', 'auto')}"],
    ]
    if b:
        rows += [
            [f"burst: {b['n']} queries at once, ok", f"{b['ok']}/{b['n']} in {b['wall_s']:.1f} s"],
            ["burst: peak used GiB (all processes)", gib(b["peak_used_mib"])],
            ["burst: peak API process GiB", gib(b["peak_procs_mib"].get("api"))],
            ["burst: peak KV-cache usage %", "-" if b["peak_kv"] is None else f"{100 * b['peak_kv']:.0f}"],
            ["burst: preemptions (KV full)", "-" if b["preemptions"] is None else f"{b['preemptions']:.0f}"],
        ]
    text = f"## GPU memory — {args.tag}\n\n" + table(["", "value"], rows)
    print("\n" + text)
    out = RESULTS / f"memory_{args.tag}.json"
    write_json(out, {"tag": args.tag, "idle": idle, "vllm_log": log, "vllm_cache": cache, "kv_tokens": kv_tokens,
                     "burst": b})
    out.with_suffix(".md").write_text(text + "\n", encoding="utf-8")
    print(f"saved {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
