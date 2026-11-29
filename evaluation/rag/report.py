"""
One summary of every evaluation run of one dataset version, ready for the README: results/<version>/SUMMARY.md

    python evaluation/rag/report.py                 # test split of EVAL_VERSION (default v2)
    python evaluation/rag/report.py --split dev

Rows = runs (tags = configurations: base-fewshot, lora, merged, ret-dense, ...), side by side. Every row shows the
code and dataset fingerprints from the run manifest: numbers are comparable only on the same dataset, and a
difference between two runs is caused by the experiment only if the code fingerprint is the same.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import EVAL_VERSION, RESULTS, bootstrap_ci, ci_str, pct, table, wilson  # noqa: E402
from evaluation.rag.eval_conversations import looks_like_nlu_json  # noqa: E402


def _load(pattern: str) -> list[dict]:
    return [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RESULTS.glob(pattern))]


def _fp(r: dict) -> tuple[str, str]:
    m = r.get("manifest") or {}
    return (m.get("code") or {}).get("all", "-"), m.get("dataset") or "-"


def _api(r: dict) -> dict:
    h = (r.get("manifest") or {}).get("api_health")
    return h if isinstance(h, dict) and "unreachable" not in h else {}


def nlu_rows(split: str) -> list[list[str]]:
    rows = []
    for r in _load(f"nlu_*_{split}.json"):
        m, p = r["summary"]["model"], r["summary"]["pipeline"]
        n = m["n"]
        inv_m = sum(s["hallucinated"] for s in m["slots"].values())
        inv_p = sum(s["hallucinated"] for s in p["slots"].values())
        not_said = sum(s["not_said"] for s in m["slots"].values())
        rows.append([r["tag"], r["model"], {True: "yes", False: "no"}.get(r.get("few_shot"), "?"), str(n),
                     f"{pct(m['all_ok'], n)} -> {pct(p['all_ok'], n)}", ci_str(*wilson(p["all_ok"], n)),
                     f"{pct(m['target_ok'], n)} -> {pct(p['target_ok'], n)}",
                     f"{pct(inv_m, not_said)} -> {pct(inv_p, not_said)}",
                     f"{r['latency_ms']['p50']:.0f} / {r['latency_ms']['p95']:.0f} (c={r.get('concurrency', '?')})",
                     *_fp(r)])
    return rows


def conv_rows(split: str) -> list[list[str]]:
    rows = []
    for r in _load(f"conv_*_{split}.json"):
        if r["tag"].endswith("-INVALID"):                  # vLLM / API died during that run
            continue
        convs = r["conversations"]
        turns = [t for c in convs for t in c["turns"]]
        wall = sorted(t["wall_ms"] for t in turns)
        p95 = wall[min(len(wall) - 1, int(0.95 * len(wall)))] if wall else 0
        k_c, k_t = sum(c["ok"] for c in convs), sum(t["ok"] for t in turns)
        p3 = [t["list_p3"] for t in turns if t.get("list_p3") is not None]
        ret = _api(r).get("retrieval") or {}
        rows.append([r["tag"], f"{k_c}/{len(convs)} {ci_str(*wilson(k_c, len(convs)))}",
                     f"{pct(k_t, len(turns))} {ci_str(*bootstrap_ci([[t['ok'] for t in c['turns']] for c in convs]))}",
                     f"{100 * sum(p3) / len(p3):.0f}%" if p3 else "-",
                     pct(sum(1 for t in turns if t["llm_calls"] == 0), len(turns)),
                     f"{sum(1 for t in turns if t['ungrounded'])} / {sum(looks_like_nlu_json(t['answer']) for t in turns)}",
                     f"{wall[len(wall) // 2] if wall else 0:.0f} / {p95:.0f}",
                     f"{ret.get('mode', '?')}{'+rr' if ret.get('rerank') else ''}" if ret else "?",
                     *_fp(r)])
    return rows


def retrieval_rows(split: str) -> list[list[str]]:
    rows = []
    for r in _load(f"retrieval_*_{split}.json"):
        if "summary" in r:                       # retrieval_needs_* / retrieval_e2e_*: their own tables
            continue
        for cfg, v in r["results"].items():
            m = v["metrics"]

            def g(kind: str, key: str, scale: float = 100, fmt: str = ".1f") -> str:
                x = m.get(kind, {}).get(key)
                return "-" if x is None else format(scale * x, fmt)
            rows.append([r["tag"], cfg, g("name", "recall@1"), g("name", "recall@9"), g("name", "mrr@10", 1, ".3f"),
                         g("typo", "recall@9"), g("type", "precision@3"), g("type", "precision@9"),
                         f"{v['latency_ms']['p50']:.0f} / {v['latency_ms']['p95']:.0f}", *_fp(r)])
    return rows


def needs_rows(split: str) -> list[list[str]]:
    rows = []
    for r in _load(f"retrieval_needs_*_{split}.json"):
        if "results" not in r:
            continue
        for cfg, sm in r["summary"].items():
            a = sm["all"]

            def f(x: float | None, nd: bool = False) -> str:
                return "-" if x is None else f"{x:.3f}" if nd else f"{100 * x:.1f}"
            groups = " ".join(f"{k.split(':')[1]} {f(v['ndcg@10'], True)}" for k, v in sm.items() if k.startswith("group:"))
            lat = r["results"][cfg]["latency_ms"]
            rows.append([r["tag"], cfg, "on" if r.get("price_filter", True) else "OFF", f(a["ndcg@10"], True),
                         f(a["p@3"]), f(a["strict_p@3"]), f(a["hit@3"]), f(a["in_budget@3"]), groups,
                         f(r.get("type_random_strict_p@3")), f"{lat['p50']:.0f} / {lat['p95']:.0f}",
                         r.get("needs_sha256", "-"), *_fp(r)])
    return rows


def e2e_rows(split: str) -> list[list[str]]:
    rows = []
    for r in _load(f"retrieval_e2e_*_{split}.json"):
        a = r["summary"]["all"]

        def f(x: float | None, signed: bool = False) -> str:
            return "-" if x is None else f"{100 * x:+.1f}" if signed else f"{100 * x:.1f}"
        ret = r.get("retrieval") or {}
        rows.append([r["tag"], f"{ret.get('mode', '?')}{'+rerank' if ret.get('rerank') else ''}", f(a["listed"]),
                     f(a["price_read"]), f(a["cand_fill@9"]), f(a["cand_strict_p@3"]), f(a.get("code_gain"), True),
                     f(a["p@3"]), f(a["strict_p@3"]), f(a["hit@3"]), f(a["in_budget@3"]),
                     ", ".join(f"{k} {v}" for k, v in a["causes"].items()) or "-", r.get("needs_sha256", "-"), *_fp(r)])
    return rows


def memory_rows() -> list[list[str]]:
    rows = []
    for r in _load("memory_*.json"):
        idle, log, b = r.get("idle") or {}, r.get("vllm_log") or {}, r.get("burst") or {}
        procs = idle.get("procs_mib") or {}

        def gib(x: float | None) -> str:
            return "-" if x is None else f"{x / 1024:.2f}"
        rows.append([r["tag"], log.get("quantization", "none"), f"{log['weights_gib']:.2f}" if "weights_gib" in log else "-",
                     f"{int(r['kv_tokens']):,}" if r.get("kv_tokens") else "-",
                     f"{log['max_concurrency']:.1f}" if "max_concurrency" in log else "-",
                     gib(procs.get("vllm")), gib(procs.get("api")), gib(idle.get("used_mib")),
                     gib(b.get("peak_used_mib")),
                     "-" if b.get("peak_kv") is None else f"{100 * b['peak_kv']:.0f}",
                     "-" if b.get("preemptions") is None else f"{b['preemptions']:.0f}", *_fp(r)])
    return rows


def bench_rows() -> list[list[str]]:
    rows = []
    for r in _load("bench_*.json"):
        a, n = r["answer"], r["nlu"]
        rows.append([r["tag"], r["model"], r.get("answer_model", r["model"]), f"{n['p50_ms']:.0f} / {n['p95_ms']:.0f}",
                     f"{a['ttft_ms_p50']:.0f}", f"{a['tok_s_p50']:.0f}", f"{a['ms_p50']:.0f} / {a['ms_p95']:.0f}",
                     *_fp(r)])
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", choices=["dev", "test"], default="test")
    args = ap.parse_args()
    s = args.split
    parts = [f"# Evaluation summary — dataset {EVAL_VERSION}, {s} split\n"]
    fps: set[str] = set()
    if rows := nlu_rows(s):
        fps |= {r[-1] for r in rows}
        parts += ["## NLU (model only -> with code checks)\n",
                  table(["run", "model", "few-shot", "n", "fully correct", "95% CI (+code)", "target",
                         "invented slots", "p50 / p95 ms", "code", "data"], rows), ""]
    if rows := conv_rows(s):
        fps |= {r[-1] for r in rows}
        parts += ["## Multi-turn conversations (end to end through the API)\n",
                  table(["run", "conversations correct [95% CI]", "turns correct [95% CI]", "list P@3",
                         "by code", "ungrounded / JSON-like", "turn p50 / p95 ms", "retrieval", "code", "data"], rows), ""]
    if rows := retrieval_rows("all") or retrieval_rows(s):
        fps |= {r[-1] for r in rows}
        parts += ["## Retrieval (ablation, component level)\n",
                  table(["run", "config", "name R@1", "name R@9", "name MRR", "typo R@9", "type P@3", "type P@9",
                         "p50 / p95 ms", "code", "data"], rows), ""]
    if rows := needs_rows("all") or needs_rows(s):
        parts += ["## Retrieval, need-based queries (graded labels)\n",
                  table(["run", "config", "price filter", "nDCG@10", "P@3", "strict P@3", "Hit@3", "in budget@3",
                         "nDCG by group", "type-random strict P@3", "p50 / p95 ms", "needs file",
                         "code", "data"], rows), ""]
    if rows := e2e_rows("all") or e2e_rows(s):
        parts += ["## Need-based queries end to end (API: NLU -> 9 candidates -> 3 shown)\n",
                  table(["run", "retrieval", "list", "price read", "cand fill@9", "cand strict P@3", "code gain",
                         "shown P@3", "shown strict P@3", "Hit@3", "in budget@3", "lost by", "needs file", "code",
                         "data"], rows), ""]
    if rows := memory_rows():
        parts += ["## GPU memory\n",
                  table(["config", "quant", "weights GiB", "KV tokens", "max conc.", "vLLM GiB", "API GiB",
                         "idle used GiB", "burst peak GiB", "burst KV %", "preempt.", "code", "data"], rows), ""]
    if rows := bench_rows():
        parts += ["## LLM speed (bench_llm.py)\n",
                  table(["run", "NLU model", "answer model", "NLU p50 / p95 ms", "answer TTFT ms", "decode tok/s",
                         "answer p50 / p95 ms", "code", "data"], rows), ""]
    for f in sorted(RESULTS.glob("load_*.md")):
        parts += [f.read_text(encoding="utf-8"), ""]
    if len(parts) == 1:
        raise SystemExit(f"No results in {RESULTS}: run evaluation/rag/run_suite.py first (see README).")
    fps.discard("-")
    if len(fps) > 1:
        parts.insert(1, f"**WARNING: runs on different datasets {sorted(fps)}: do not compare them.**\n")
    text = "\n".join(parts)
    (RESULTS / "SUMMARY.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"saved {RESULTS / 'SUMMARY.md'}")


if __name__ == "__main__":
    main()
