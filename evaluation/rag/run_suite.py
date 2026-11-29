"""
Run the evaluation suite for ONE configuration of the system, on the frozen dataset of EVAL_VERSION (default v2).

    python evaluation/rag/run_suite.py --config lora   --steps offline retrieval     # API stopped
    python evaluation/rag/run_suite.py --config lora   --steps nlu bench             # vLLM up
    python evaluation/rag/run_suite.py --config lora   --steps conv                  # vLLM + API up
    python evaluation/rag/run_suite.py --config merged --steps nlu bench conv
    python evaluation/rag/run_suite.py --config ret-dense --steps conv needs         # API with RETRIEVAL_MODE=dense
    python evaluation/rag/run_suite.py --report

The configuration is a NAME (the tag of every result file). What it means is set by the environment you start
vLLM / the API / this script with (see evaluation/rag/README.md). Before each step the script checks that the
running services really are in that configuration (vLLM serves the NLU model; the API's /health reports the same
LLM, NLU model, few-shot and retrieval settings as this shell): a run against a wrongly started API is refused
instead of silently measuring the wrong thing.

Steps (all on the SAME code and data; each writes results/<version>/<kind>_<config>_<split>.json + .md):
  offline    pytest + check_rules.py (no GPU)
  retrieval  eval_retrieval.py, all 5 retriever configs, lookup set + need-based set (+ need set without the price
             filter, API config only)  (Qdrant local mode: the API must be STOPPED)
  nlu        eval_nlu.py dev (8 parallel calls) + test (1 call at a time: per-request latency)
  bench      bench_llm.py (NLU call + answer call with the base model)
  conv       eval_conversations.py dev + test (one conversation at a time on test: comparable latency)
  memory     bench_memory.py: GPU memory per process, weights / KV cache (--vllm-log), 16-query burst peak
  needs      eval_retrieval_e2e.py: the need-based queries through the API (NLU -> 9 candidates -> 3 shown)
  load       load_test.py on the test conversations: 1/4/8/16 users closed loop, then 16 users with think time
"""
from __future__ import annotations

import argparse
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import API_URL, DATA, EVAL_VERSION, RESULTS, ROOT, settings, write_json  # noqa: E402

HERE = Path(__file__).resolve().parent
STEPS = ["offline", "retrieval", "nlu", "bench", "memory", "conv", "needs", "load"]


def _get(url: str) -> dict | None:
    try:
        with urllib.request.urlopen(url, timeout=3) as r:  # noqa: S310 (configured local URL)
            return json.loads(r.read().decode())
    except Exception:  # noqa: BLE001
        return None


def _port_open(url: str) -> bool:
    host, port = url.split("//")[-1].split("/")[0].split(":")
    with socket.socket() as s:
        s.settimeout(1)
        return s.connect_ex((host, int(port))) == 0


def expected() -> dict:
    """What this shell says the configuration is (the API must report the same)."""
    return {"llm_model": settings.LLM_MODEL,
            "nlu_model": os.getenv("NLU_MODEL", settings.LLM_MODEL),
            "nlu_few_shot": os.getenv("NLU_FEW_SHOT", "1") != "0",
            "retrieval": {"mode": os.getenv("RETRIEVAL_MODE", "hybrid").lower(),
                          "rerank": os.getenv("RETRIEVAL_RERANK", "1").lower() not in ("0", "false", "no", "off")}}


def check_vllm() -> None:
    models = _get(f"{settings.LLM_BASE_URL.rstrip('/')}/models")
    if not models:
        raise SystemExit(f"vLLM not reachable at {settings.LLM_BASE_URL}: start it first")
    served = {m["id"] for m in models.get("data", [])}
    want = {expected()["nlu_model"], settings.LLM_MODEL}
    if missing := want - served:
        raise SystemExit(f"vLLM serves {sorted(served)} but this configuration needs {sorted(missing)}. "
                         "Check LLM_MODEL / NLU_MODEL in this shell and the vLLM command.")
    print(f"vLLM ok: serves {sorted(served)}")


def check_api() -> None:
    health = _get(f"{API_URL}/health")
    if not health:
        raise SystemExit(f"API not reachable at {API_URL}: start uvicorn first")
    exp = expected()
    got = {k: health.get(k) for k in exp}
    if "nlu_few_shot" not in health or "retrieval" not in health:
        raise SystemExit("The API is an older version (no nlu_few_shot / retrieval in /health): restart it with "
                         "the current code, otherwise the run measures other code than the manifest says.")
    if got != exp:
        diff = {k: (got[k], exp[k]) for k in exp if got[k] != exp[k]}
        raise SystemExit(f"The API runs another configuration than this shell: {diff} (API, shell). Start the API "
                         "and this script with the same environment variables.")
    if health.get("status") != "ok":
        raise SystemExit(f"API not healthy: {health}")
    print(f"API ok: {got}")


def check_api_stopped() -> None:
    if settings.QDRANT_URL:
        return                                       # Qdrant server: several processes can open it
    if _port_open(API_URL):
        raise SystemExit("Qdrant runs in local mode and only one process may open it: stop the API (uvicorn) "
                         "before the retrieval step, or set QDRANT_URL to a Qdrant server.")


def run(args: list[str], env: dict[str, str]) -> None:
    print("\n$ " + " ".join(args), flush=True)
    t0 = time.time()
    res = subprocess.run([sys.executable, *args], cwd=ROOT, env=env)
    if res.returncode != 0:
        raise SystemExit(f"step failed (exit {res.returncode}) after {time.time() - t0:.0f} s: {' '.join(args)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", help="name of the configuration = tag of the result files")
    ap.add_argument("--steps", nargs="+", choices=STEPS, default=[])
    ap.add_argument("--report", action="store_true", help="write results/<version>/SUMMARY.md")
    ap.add_argument("--load-users", type=int, nargs="+", default=[1, 4, 8, 16])
    ap.add_argument("--vllm-log", type=Path, help="memory step: output of `vllm serve ... 2>&1 | tee <file>`")
    ap.add_argument("--think-s", type=float, default=20.0, help="think time of the extra load-test level")
    ap.add_argument("--test-only", action="store_true", help="skip the dev split (ablations: test is what you report)")
    args = ap.parse_args()
    if not (DATA / "MANIFEST.json").exists():
        raise SystemExit(f"{DATA} is not built: python evaluation/rag/build_all.py")
    if args.steps and not args.config:
        raise SystemExit("--config is required with --steps")

    env = {**os.environ, "EVAL_VERSION": EVAL_VERSION, "EVAL_CONFIG": args.config or ""}
    py = lambda name: str(HERE / name)  # noqa: E731
    log = {"config": args.config, "version": EVAL_VERSION, "expected": expected(), "steps": []}
    for step in [s for s in STEPS if s in args.steps]:          # always in the safe order
        t0 = time.time()
        if step == "offline":
            run(["-m", "pytest", "-q", "tests/rag"], env)
            run([py("check_rules.py")], env)
        elif step == "retrieval":
            check_api_stopped()
            run([py("eval_retrieval.py"), "--tag", args.config], env)
            if (DATA / "retrieval_needs.jsonl").exists():
                run([py("eval_retrieval.py"), "--dataset", "needs", "--tag", args.config], env)
                run([py("eval_retrieval.py"), "--dataset", "needs", "--no-price-filter", "--configs", "hybrid+rerank",
                     "--tag", args.config], env)
            else:
                print("  (no retrieval_needs.jsonl: python evaluation/rag/build_retrieval_needs.py)")
        elif step == "nlu":
            check_vllm()
            if not args.test_only:
                run([py("eval_nlu.py"), "--split", "dev", "--tag", args.config, "--concurrency", "8"], env)
            run([py("eval_nlu.py"), "--split", "test", "--tag", args.config, "--concurrency", "1"], env)
        elif step == "bench":
            check_vllm()
            run([py("bench_llm.py"), "--tag", args.config], env)
        elif step == "conv":
            check_vllm()
            check_api()
            if not args.test_only:
                run([py("eval_conversations.py"), "--split", "dev", "--tag", args.config, "--concurrency", "2"], env)
            run([py("eval_conversations.py"), "--split", "test", "--tag", args.config, "--concurrency", "1"], env)
        elif step == "memory":
            check_vllm()
            check_api()
            run([py("bench_memory.py"), "--tag", args.config, "--burst", "16",
                 *(["--vllm-log", str(args.vllm_log)] if args.vllm_log else [])], env)
        elif step == "needs":
            check_vllm()
            check_api()
            run([py("eval_retrieval_e2e.py"), "--tag", args.config, "--concurrency", "1"], env)
        elif step == "load":
            check_vllm()
            check_api()
            run([py("load_test.py"), "--tag", f"{args.config}-closed", "--split", "test",
                 "--users", *map(str, args.load_users)], env)
            run([py("load_test.py"), "--tag", f"{args.config}-think{args.think_s:g}", "--split", "test",
                 "--users", str(max(args.load_users)), "--think-s", str(args.think_s)], env)
        log["steps"].append({"step": step, "seconds": round(time.time() - t0)})
        print(f"== {step} done in {time.time() - t0:.0f} s")
    if args.steps:
        write_json(RESULTS / f"suite_{args.config}_{int(time.time())}.json", log)
    if args.report:
        run([py("report.py"), "--split", "test"], env)


if __name__ == "__main__":
    main()
