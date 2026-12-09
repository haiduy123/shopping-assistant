"""
Load test: N virtual users chat at the same time; how do throughput, latency and answer quality change?

    # API started with the limit you want to test (MAX_CONCURRENT_TURNS=0 -> no limit)
    python evaluation/rag/load_test.py --tag no-limit --users 1 2 4 8
    python evaluation/rag/load_test.py --tag limit-4  --users 1 2 4 8 --api-pid $(pgrep -f "uvicorn serving")

Each virtual user runs whole conversations of the eval set (turns in order, a new session per conversation),
one after another, until it has done --conversations of them. Per level (number of users) it reports:
  throughput        answered turns per second (all users together)
  p50 / p95 / max   latency of ANSWERED turns, as the client sees it (includes waiting for a slot)
  503 / errors      turns refused by admission control / other failures (timeouts, 5xx)
  turns correct     share of answered turns that pass the eval checks (quality under load)
  unclear           NLU fell back to "unclear" (a timeout under load shows up here)
  GPU / API CPU     mean GPU utilization (nvidia-smi) and CPU of the API process (--api-pid), if available
Writes evaluation/rag/results/load_<tag>.json and .md. Accuracy here is a side metric: use eval_conversations.py
for accuracy; this script is about behaviour under concurrency.
"""
from __future__ import annotations

import argparse
import asyncio
import random
import os
import shutil
import sys
import time
import uuid
from itertools import cycle
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import DATA, RESULTS, customer_headers, percentile, read_jsonl, settings, table, write_json  # noqa: E402
from evaluation.rag.eval_conversations import check_turn  # noqa: E402


async def run_conversation(client: Any, url: str, conv: dict[str, Any], tag: str,
                           think_s: float = 0.0) -> list[dict[str, Any]]:
    import httpx
    session = f"load-{tag}-{conv['id']}-{uuid.uuid4().hex[:6]}"
    out = []
    for t in conv["turns"]:
        t0 = time.perf_counter()
        status, resp = 0, {}
        try:
            r = await client.post(f"{url}/api/v1/chat", json={"query": t["user"], "session_id": session},
                                      headers=customer_headers(conv))
            status = r.status_code
            resp = r.json() if status == 200 else {}
        except httpx.HTTPError:
            status = -1                                         # client timeout / connection error
        wall = (time.perf_counter() - t0) * 1000
        ok = status == 200
        checks = check_turn(t["expect"], resp) if ok else {}
        out.append({"status": status, "wall_ms": wall, "correct": ok and all(checks.values()),
                    "queue_ms": (resp.get("timings_ms") or {}).get("queue", 0) if ok else None,
                    "unclear": ok and (resp.get("nlu") or {}).get("intents") == ["unclear"]})
        if status == 503:
            await asyncio.sleep(1)                              # a polite client backs off before the next turn
        elif think_s:                                           # a person reads the answer and types: 50-150 %
            await asyncio.sleep(think_s * random.uniform(0.5, 1.5))
    return out


async def sample_gpu(stop: asyncio.Event, out: list[float]) -> None:
    if not shutil.which("nvidia-smi"):
        return
    while not stop.is_set():
        proc = await asyncio.create_subprocess_exec(
            "nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits",
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        text, _ = await proc.communicate()
        try:
            out.append(float(text.decode().split()[0]))
        except (ValueError, IndexError):
            pass
        await asyncio.sleep(1)


def _vllm_metrics() -> dict[str, float]:
    """Saturation signals from vLLM's /metrics (GPU utilization is ~100% under any load, so it says nothing):
    requests waiting, requests running, KV-cache usage, preemptions (counter). Names differ between versions."""
    import urllib.request
    base = settings.LLM_BASE_URL.rstrip("/").removesuffix("/v1")
    try:
        with urllib.request.urlopen(f"{base}/metrics", timeout=2) as r:  # noqa: S310 (configured local URL)
            text = r.read().decode()
    except Exception:  # noqa: BLE001
        return {}
    out: dict[str, float] = {}
    for line in text.splitlines():
        if line.startswith("#") or " " not in line:
            continue
        name, value = line.split("{")[0].split(" ")[0], line.rsplit(" ", 1)[-1]
        key = {"vllm:num_requests_waiting": "waiting", "vllm:num_requests_running": "running",
               "vllm:gpu_cache_usage_perc": "kv", "vllm:kv_cache_usage_perc": "kv",
               "vllm:num_preemptions_total": "preemptions"}.get(name)
        if key:
            try:
                out[key] = out.get(key, 0.0) + float(value)
            except ValueError:
                pass
    return out


async def sample_vllm(stop: asyncio.Event, out: list[dict[str, float]]) -> None:
    while not stop.is_set():
        if m := await asyncio.to_thread(_vllm_metrics):
            out.append(m)
        await asyncio.sleep(1)


def cpu_seconds(pid: int | None) -> float | None:
    """utime + stime of a process (Linux /proc), in seconds."""
    if not pid:
        return None
    try:
        fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
        return (int(fields[11]) + int(fields[12])) / os.sysconf("SC_CLK_TCK")
    except (OSError, IndexError, ValueError):
        return None


async def run_level(url: str, convs: list[dict[str, Any]], users: int, per_user: int, tag: str,
                    timeout: float, api_pid: int | None, think_s: float = 0.0) -> dict[str, Any]:
    import httpx
    source = cycle(convs)
    plan = [[next(source) for _ in range(per_user)] for _ in range(users)]

    async def user(conversations: list[dict[str, Any]]) -> list[dict[str, Any]]:
        turns = []
        for c in conversations:
            turns += await run_conversation(client, url, c, f"{tag}-u{users}", think_s)
        return turns

    stop, gpu = asyncio.Event(), []
    limits = httpx.Limits(max_connections=users + 4)
    async with httpx.AsyncClient(timeout=timeout, limits=limits) as client:
        sampler = asyncio.create_task(sample_gpu(stop, gpu))
        vllm: list[dict[str, float]] = []
        vsampler = asyncio.create_task(sample_vllm(stop, vllm))
        cpu0, t0 = cpu_seconds(api_pid), time.perf_counter()
        results = await asyncio.gather(*(user(p) for p in plan))
        elapsed, cpu1 = time.perf_counter() - t0, cpu_seconds(api_pid)
        stop.set()
        await sampler
        await vsampler
    turns = [t for r in results for t in r]
    ok = [t for t in turns if t["status"] == 200]
    wall = [t["wall_ms"] for t in ok]
    return {
        "users": users, "turns": len(turns), "answered": len(ok), "seconds": round(elapsed, 1),
        "throughput": len(ok) / elapsed if elapsed else 0.0,
        "p50_ms": percentile(wall, 50), "p95_ms": percentile(wall, 95), "max_ms": max(wall, default=None),
        "queue_p95_ms": percentile([t["queue_ms"] for t in ok if t["queue_ms"] is not None], 95),
        "rejected_503": sum(t["status"] == 503 for t in turns),
        "errors": sum(t["status"] not in (200, 503) for t in turns),
        "correct": sum(t["correct"] for t in ok) / len(ok) if ok else 0.0,
        "unclear": sum(t["unclear"] for t in ok),
        "gpu_util": sum(gpu) / len(gpu) if gpu else None,
        "api_cpu": (cpu1 - cpu0) / elapsed * 100 if cpu0 is not None and cpu1 is not None else None,
        "think_s": think_s,
        "vllm_waiting_max": max((m.get("waiting", 0) for m in vllm), default=None),
        "vllm_running_max": max((m.get("running", 0) for m in vllm), default=None),
        "vllm_kv_max": max((m.get("kv", 0) for m in vllm), default=None),
        "vllm_preemptions": (vllm[-1].get("preemptions", 0) - vllm[0].get("preemptions", 0)) if len(vllm) > 1
        else None,
    }


def report(tag: str, rows: list[dict[str, Any]]) -> str:
    def f(x: Any, fmt: str) -> str:
        return "-" if x is None else format(x, fmt)
    return "\n".join([
        f"## Load test — {tag}\n",
        table(["users", "think s", "turns", "turns/s", "p50 ms", "p95 ms", "max ms", "queue p95 ms", "503", "errors",
               "turns correct", "unclear", "vLLM waiting max", "KV cache max %", "preemptions", "API CPU %"],
              [[r["users"], f(r.get("think_s"), "g"), r["turns"], f(r["throughput"], ".2f"), f(r["p50_ms"], ".0f"),
                f(r["p95_ms"], ".0f"), f(r["max_ms"], ".0f"), f(r["queue_p95_ms"], ".0f"), r["rejected_503"],
                r["errors"], f(r["correct"] * 100, ".1f") + "%", r["unclear"], f(r.get("vllm_waiting_max"), ".0f"),
                f(None if r.get("vllm_kv_max") is None else 100 * r["vllm_kv_max"], ".0f"),
                f(r.get("vllm_preemptions"), ".0f"), f(r["api_cpu"], ".0f")]
               for r in rows]),
        "\nLatency = answered turns only, as the client sees it (waiting for a slot included). "
        "API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. "
        "Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).",
    ])


async def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True, help="e.g. no-limit / limit-4")
    ap.add_argument("--url", default="http://localhost:8000")
    ap.add_argument("--split", choices=["dev", "test"], default="dev")
    ap.add_argument("--users", type=int, nargs="+", default=[1, 2, 4, 8])
    ap.add_argument("--conversations", type=int, default=2, help="conversations per user and level")
    ap.add_argument("--timeout", type=float, default=120, help="client timeout per turn (s)")
    ap.add_argument("--api-pid", type=int, default=None, help="uvicorn PID, to measure its CPU")
    ap.add_argument("--think-s", type=float, default=0.0,
                    help="mean pause between a user's turns (0 = closed loop, the harshest; ~20 = a person)")
    args = ap.parse_args()

    import httpx
    try:
        health = httpx.get(f"{args.url}/health", timeout=5).json()
    except httpx.HTTPError as e:
        print(f"API not reachable at {args.url}: {e!r}")
        return 1
    if not health.get("llm_reachable", True):
        print("vLLM is not reachable: start it first.")
        return 1
    print(f"API: {health}")
    convs = read_jsonl(DATA / f"conversations_{args.split}.jsonl")
    rows = []
    for n in args.users:
        print(f"... {n} user(s) x {args.conversations} conversation(s)", flush=True)
        rows.append(await run_level(args.url, convs, n, args.conversations, args.tag, args.timeout, args.api_pid,
                                    args.think_s))
        await asyncio.sleep(3)                                  # let the queue drain between levels
    text = report(args.tag, rows)
    print("\n" + text)
    write_json(RESULTS / f"load_{args.tag}.json", {"tag": args.tag, "split": args.split, "health": health,
                                                   "conversations_per_user": args.conversations, "levels": rows})
    (RESULTS / f"load_{args.tag}.md").write_text(text + "\n", encoding="utf-8")
    print(f"saved {RESULTS / f'load_{args.tag}.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
