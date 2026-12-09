"""
Synthetic test generation: an LLM rewrites every customer message of the test conversations the way another
shopper would say it, code filters the rewrites, and the conversation eval runs on the result. The expectations
(products, tools, totals) stay the same, so any conversation that passed before and fails now is a failure the
template-based test set could not find: a robustness bug.

    # 1. rewrite (a model that is NOT the system under test, e.g. the 7B judge server)
    PARA_BASE_URL=http://localhost:8002/v1 PARA_MODEL=Qwen/Qwen2.5-7B-Instruct-AWQ \
        python evaluation/rag/gen_paraphrases.py generate
    # 2. check a random sample of rewrites by hand: same request, same meaning?
    python evaluation/rag/gen_paraphrases.py audit --n 20
    # 3. the conversation eval on the rewritten set (API of the config under test running)
    python evaluation/rag/eval_conversations.py --split test --tag lora-para \
        --data evaluation/rag/data/synthetic/conversations_para_test.jsonl
    # 4. what the rewrites broke (and fixed) compared with the original run -> results/<version>/para_lora.md
    python evaluation/rag/gen_paraphrases.py report --tag lora

Filters (a rewrite is rejected, then tried once more, then the original message is kept):
  missing_protected  a word that carries the request is gone: numbers, order IDs, promo codes, cities, ordinals
                     ("second", "cheapest"), product-name words that are in the expected product's title
  new_number         the rewrite adds a number the customer did not write (it would change the request)
  too_similar        almost the same text (difflib ratio >= 0.85): no new test
  bad_length         empty, multi-line, longer than 3x the original + 20 characters
"""
from __future__ import annotations

import argparse
import asyncio
import difflib
import json
import os
import random
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import (DATA, RESULTS, ci_str, products, read_jsonl, table, wilson,  # noqa: E402
                                   write_json, write_jsonl)

try:
    import readline  # noqa: F401  (line editing in input())
except ImportError:
    pass

SYN = Path(__file__).resolve().parent / "data" / "synthetic"
OUT = SYN / "conversations_para_test.jsonl"
CACHE = SYN / "para_raw_test.jsonl"
CITIES = ["hanoi", "ha noi", "hcmc", "ho chi minh", "saigon", "sai gon", "da nang", "danang", "hn", "sg"]
ORDINALS = ["first", "second", "third", "last", "cheapest", "most expensive", "both", "all", "other", "another"]
STOP = frozenset("the and for with that this what how much does have about some also show tell more any are can "
                 "you your there here want need looking like one ones them they its it's".split())

# ------------------------------------------------------------------ which words must survive


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.lower()).strip()


def protected_tokens(text: str, expect: dict[str, Any], catalog: dict[str, dict[str, Any]]) -> list[str]:
    low = _norm(text)
    keep: list[str] = []
    keep += re.findall(r"\bORD\d+\b", text, re.IGNORECASE)
    keep += [c for c in re.findall(r"\b[A-Z]{2,}\d+\b", text) if not c.upper().startswith("ORD")]   # VIP15
    keep += re.findall(r"(?<![\w.])\d+(?:\.\d+)?(?![\w.])", text)
    keep += [c for c in CITIES if re.search(rf"\b{re.escape(c)}\b", low)]
    keep += [o for o in ORDINALS if re.search(rf"\b{re.escape(o)}\b", low)]
    asins = [expect["product"]] if isinstance(expect.get("product"), str) else []
    asins += [a for a in expect.get("products") or [] if isinstance(a, str)]
    title_words = set()
    for a in asins:
        title_words |= set(re.findall(r"[a-z0-9]+", ((catalog.get(a) or {}).get("title") or "").lower()))
    for w in re.findall(r"[A-Za-z][A-Za-z0-9'-]+", text):
        if w.lower() in title_words and w.lower() not in STOP and len(w) >= 3:
            keep.append(w)
    seen, out = set(), []
    for k in keep:
        if k.lower() not in seen:
            seen.add(k.lower())
            out.append(k)
    return out


def check_rewrite(original: str, rewrite: str, protected: list[str]) -> str | None:
    """None if the rewrite is usable, else the reason it is rejected."""
    r = (rewrite or "").strip()
    if not r or "\n" in r or len(r) > 3 * len(original) + 20:
        return "bad_length"
    low = _norm(r)
    for p in protected:
        if not re.search(rf"(?<![\w]){re.escape(p.lower())}(?![\w])", low):
            return "missing_protected"
    orig_nums = set(re.findall(r"\d+(?:\.\d+)?", original))
    if any(n not in orig_nums for n in re.findall(r"\d+(?:\.\d+)?", r)):
        return "new_number"
    if difflib.SequenceMatcher(None, _norm(original), low).ratio() >= 0.85:
        return "too_similar"
    return None


# ------------------------------------------------------------------ 1. generate

SYSTEM = """You write test data for an online shop's chat assistant. Rewrite the customer's LAST message the way a
different real shopper might type it: change the wording and the sentence structure; it may be casual, short, or
more polite. Keep exactly the same request and meaning. Do not add anything new (no new numbers, products, places
or questions). Keep these words exactly as they are: {protected}. English, one line. Return only the JSON."""

USER = """Earlier messages of this customer:
{history}

LAST message to rewrite:
{message}"""


async def rewrite(client: Any, model: str, history: list[str], message: str, protected: list[str],
                  temperature: float) -> str:
    resp = await client.chat.completions.create(
        model=model, temperature=temperature, max_tokens=120,
        messages=[{"role": "system", "content": SYSTEM.format(protected=", ".join(protected) or "(none)")},
                  {"role": "user", "content": USER.format(history="\n".join(f"- {h}" for h in history) or "(none)",
                                                          message=message)}],
        response_format={"type": "json_schema", "json_schema": {"name": "rewrite", "schema": {
            "type": "object", "properties": {"rewrite": {"type": "string"}}, "required": ["rewrite"]}}})
    return json.loads(resp.choices[0].message.content or "{}").get("rewrite", "")


async def generate(convs: list[dict[str, Any]], client: Any, model: str, concurrency: int) -> list[dict[str, Any]]:
    catalog = products()
    done = {r["turn_id"]: r for r in read_jsonl(CACHE)} if CACHE.exists() else {}
    sem = asyncio.Semaphore(concurrency)
    jobs = []
    for conv in convs:
        users = [t["user"] for t in conv["turns"]]
        for i, t in enumerate(conv["turns"]):
            tid = f"{conv['id']}#{i}"
            if tid in done and done[tid].get("status") != "error":
                continue
            jobs.append((tid, users[:i], t["user"], protected_tokens(t["user"], t["expect"], catalog)))

    async def one(tid: str, history: list[str], msg: str, prot: list[str]) -> dict[str, Any]:
        async with sem:
            tries = []
            for temp in (0.8, 1.0):
                try:
                    text = await rewrite(client, model, history, msg, prot, temp)
                except Exception as e:                                  # network, bad JSON: retried next run
                    return {"turn_id": tid, "original": msg, "protected": prot, "tries": tries,
                            "status": "error", "error": f"{type(e).__name__}: {e}"[:200]}
                reason = check_rewrite(msg, text, prot)
                tries.append({"text": text, "rejected": reason})
                if reason is None:
                    return {"turn_id": tid, "original": msg, "protected": prot, "tries": tries,
                            "status": "ok", "rewrite": text}
            return {"turn_id": tid, "original": msg, "protected": prot, "tries": tries, "status": "kept_original"}

    total = len(jobs)
    for k, fut in enumerate(asyncio.as_completed([one(*j) for j in jobs]), 1):
        rec = await fut
        done[rec["turn_id"]] = rec
        write_jsonl(CACHE, done.values())
        print(f"  {k}/{total} {rec['turn_id']}: {rec['status']}", flush=True)
    return list(done.values())


def build_set(convs: list[dict[str, Any]], raw: dict[str, dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for conv in convs:
        turns = []
        for i, t in enumerate(conv["turns"]):
            r = raw.get(f"{conv['id']}#{i}") or {}
            new = r.get("rewrite") if r.get("status") == "ok" else None
            turns.append({**t, "user": new or t["user"], "orig_user": t["user"], "rewritten": bool(new)})
        out.append({"id": f"{conv['id']}~para", "orig_id": conv["id"], "turns": turns})
    return out


def filter_stats(raw: list[dict[str, Any]]) -> dict[str, Any]:
    tries = [t for r in raw for t in r.get("tries", [])]
    reasons: dict[str, int] = {}
    for t in tries:
        if t["rejected"]:
            reasons[t["rejected"]] = reasons.get(t["rejected"], 0) + 1
    status: dict[str, int] = {}
    for r in raw:
        status[r["status"]] = status.get(r["status"], 0) + 1
    return {"turns": len(raw), "generated": len(tries), "rejected_by": reasons, "status": status}


def cmd_generate(args: argparse.Namespace) -> None:
    from openai import AsyncOpenAI

    model = os.getenv("PARA_MODEL") or os.getenv("JUDGE_MODEL")
    url = os.getenv("PARA_BASE_URL") or os.getenv("JUDGE_BASE_URL", "http://localhost:8002/v1")
    if not model:
        raise SystemExit("set PARA_MODEL (a model that is not the system under test) and PARA_BASE_URL")
    client = AsyncOpenAI(base_url=url, api_key=os.getenv("PARA_API_KEY", "local-no-key"), timeout=900,
                         max_retries=1)
    convs = read_jsonl(DATA / "conversations_test.jsonl")[: args.limit or None]
    raw = asyncio.run(generate(convs, client, model, args.concurrency))
    data = build_set(read_jsonl(DATA / "conversations_test.jsonl"), {r["turn_id"]: r for r in raw})
    write_jsonl(OUT, data)
    stats = filter_stats(raw)
    write_json(SYN / "para_stats_test.json", {**stats, "model": model})
    print(json.dumps(stats, indent=1))
    print(f"-> {OUT}")


# ------------------------------------------------------------------ 2. audit by hand

def audit_path() -> Path:
    return SYN / "para_audit_test.jsonl"


def cmd_audit(args: argparse.Namespace) -> None:
    raw = [r for r in read_jsonl(CACHE) if r.get("status") == "ok"]
    random.Random(args.seed).shuffle(raw)
    raw = raw[: args.n]
    done = {r["turn_id"]: r for r in read_jsonl(audit_path())} if audit_path().exists() else {}
    print("Same request and same meaning as the original? y = yes, n = no (then a short note), q = quit\n")
    for k, r in enumerate([r for r in raw if r["turn_id"] not in done], 1):
        print(f"[{k}] {r['turn_id']}\n  ORIGINAL: {r['original']}\n  REWRITE : {r['rewrite']}")
        key = ""
        while key not in {"y", "n", "q"}:
            key = input("y / n / q > ").strip().lower()[:1]
        if key == "q":
            break
        note = input("note > ").strip() if key == "n" else ""
        done[r["turn_id"]] = {"turn_id": r["turn_id"], "same_meaning": key == "y", "note": note}
        write_jsonl(audit_path(), done.values())
    ok = sum(d["same_meaning"] for d in done.values())
    lo, hi = wilson(ok, len(done))
    print(f"\n{ok}/{len(done)} rewrites keep the meaning {ci_str(lo, hi)}")


# ------------------------------------------------------------------ 4. what the rewrites found

def compare(orig: dict[str, Any], para: dict[str, Any]) -> dict[str, Any]:
    o = {c["id"]: c for c in orig["conversations"]}
    p = {c["id"].removesuffix("~para"): c for c in para["conversations"]}
    ids = [i for i in o if i in p]
    broken = [i for i in ids if o[i]["ok"] and not p[i]["ok"]]
    fixed = [i for i in ids if not o[i]["ok"] and p[i]["ok"]]
    return {"n": len(ids), "orig_ok": sum(o[i]["ok"] for i in ids), "para_ok": sum(p[i]["ok"] for i in ids),
            "broken": broken, "fixed": fixed, "o": o, "p": p}


def mcnemar_p(b: int, c: int) -> float:
    from math import comb
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def cmd_report(args: argparse.Namespace) -> None:
    orig = json.loads((RESULTS / f"conv_{args.tag}_test.json").read_text(encoding="utf-8"))
    para = json.loads((RESULTS / f"conv_{args.tag}-para_test.json").read_text(encoding="utf-8"))
    c = compare(orig, para)
    stats = json.loads((SYN / "para_stats_test.json").read_text()) if (SYN / "para_stats_test.json").exists() else {}
    audit = read_jsonl(audit_path()) if audit_path().exists() else []
    lines = [f"## Rewritten test conversations: {args.tag}\n"]
    if stats:
        st = stats["status"]
        lines.append(f"Rewrites by {stats.get('model')}: {stats['turns']} customer messages, {stats['generated']} "
                     f"rewrites generated, rejected by the filters: {stats['rejected_by']}; used: {st.get('ok', 0)}, "
                     f"kept the original: {st.get('kept_original', 0)}, errors: {st.get('error', 0)}.\n")
    if audit:
        ok = sum(a["same_meaning"] for a in audit)
        lo, hi = wilson(ok, len(audit))
        lines.append(f"Checked by hand: {ok}/{len(audit)} rewrites keep the request and meaning {ci_str(lo, hi)}.\n")
    lo1, hi1 = wilson(c["orig_ok"], c["n"])
    lo2, hi2 = wilson(c["para_ok"], c["n"])
    lines += [table(["set", "conversations correct"],
                    [["original", f"{c['orig_ok']}/{c['n']} {ci_str(lo1, hi1)}"],
                     ["rewritten", f"{c['para_ok']}/{c['n']} {ci_str(lo2, hi2)}"]]), "",
              f"Paired: {len(c['broken'])} broken by the rewrites, {len(c['fixed'])} fixed, "
              f"McNemar exact p = {mcnemar_p(len(c['broken']), len(c['fixed'])):.3f}.\n",
              "### Failures found by the rewrites (passed with the template wording, fail rewritten)\n"]
    for i in c["broken"]:
        pt = c["p"][i]["turns"]
        k = next((j for j, t in enumerate(pt) if not t["ok"]), None)
        if k is None:
            continue
        failed = [name for name, v in (pt[k].get("checks") or {}).items() if not v]
        lines.append(f"* **{i}** turn {k}: failed {failed}")
        lines.append(f"  * template: {c['o'][i]['turns'][k]['user']}")
        lines.append(f"  * rewrite : {pt[k]['user']}")
    out = RESULTS / f"para_{args.tag}.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print(f"-> {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("--concurrency", type=int, default=8)
    g.add_argument("--limit", type=int, default=0, help="first N conversations only (a quick try)")
    a = sub.add_parser("audit")
    a.add_argument("--n", type=int, default=20)
    a.add_argument("--seed", type=int, default=11)
    r = sub.add_parser("report")
    r.add_argument("--tag", default="lora")
    args = ap.parse_args()
    {"generate": cmd_generate, "audit": cmd_audit, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    main()
