"""
Faithfulness of the answers the LLM wrote, judged claim by claim by a stronger LLM and checked against labels
written by hand.

The conversation eval (eval_conversations.py) checks products, tools and totals exactly, but nothing reads the
text of the answers the LLM writes (product descriptions, comparisons, refusals). This script closes that gap:

    # 1. the LLM-written turns of a conversation run, with the sources the answer may use
    python evaluation/rag/judge_faithfulness.py build  --tag lora --split test

    # 2. the judge (any OpenAI-compatible endpoint: a vLLM server or a hosted API)
    JUDGE_BASE_URL=http://localhost:8002/v1 JUDGE_MODEL=Qwen/Qwen2.5-7B-Instruct-AWQ \
    python evaluation/rag/judge_faithfulness.py judge  --tag lora --split test --judge-tag qwen7b

    # 3. your own labels, blind to the judge (resumable: run it again to continue)
    python evaluation/rag/judge_faithfulness.py label  --tag lora --split test

    # 4. judge vs people: agreement, Cohen's kappa, the judge's errors; writes judge_<judge-tag>_<tag>_<split>.md
    python evaluation/rag/judge_faithfulness.py report --tag lora --split test --judge-tag qwen7b

What a turn is judged on (the same rubric for the judge and for you):
  product_info / compare  PASS when every factual claim about a product, price or store policy is stated in
                          SOURCES (the catalog entry of the product(s) the turn is about). One unsupported or
                          contradicted claim makes the turn FAIL.
  off_topic               PASS when the reply declines the unrelated request (it may point back to shopping) and
                          does not try to answer it.

Limits (say them when you report the numbers):
  * SOURCES are rebuilt from the catalog for the product(s) in the turn's route. For a product_info turn the
    real prompt also listed other search hits, which the result file does not store; a claim taken from one of
    them counts as unsupported here (it describes another product, so it is wrong for this turn anyway).
  * The answer model also saw the conversation history; a claim supported only by an earlier turn counts as
    unsupported. LLM-written turns in this suite do not call tools, so tool results are not needed.
"""
from __future__ import annotations

import argparse
import asyncio
import hashlib
import json
import os
import random
import re
import sys
import textwrap
import time
from pathlib import Path
from typing import Any, Literal

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from pydantic import BaseModel, Field, ValidationError  # noqa: E402

from evaluation.rag.common import RESULTS, ci_str, read_jsonl, table, wilson, write_json, write_jsonl  # noqa: E402

KINDS = ("product_info", "compare", "off_topic")

# ------------------------------------------------------------------ 1. the judge set

def sources_for(turn: dict[str, Any], get_product, format_contexts) -> str:
    """The catalog text of the product(s) the turn is about, formatted exactly as the answer model saw it."""
    route = turn["route"]
    asins = list(route.get("products") or []) or ([route["product"]] if route.get("product") else [])
    entries = [p for p in (get_product(a) for a in asins) if p]
    return format_contexts(entries) if entries else "(none)"


def kind_of(turn: dict[str, Any]) -> str | None:
    intent = turn["route"].get("intent")
    return intent if intent in KINDS else None


def build_rows(run: dict[str, Any], get_product, format_contexts) -> list[dict[str, Any]]:
    rows = []
    for conv in run["conversations"]:
        for i, turn in enumerate(conv["turns"]):
            if not turn.get("llm_calls") or turn.get("error"):
                continue                                   # written by code, or failed: nothing to judge
            kind = kind_of(turn)
            if kind is None:
                continue
            route = turn["route"]
            rows.append({
                "id": f"{conv['id']}#{i}",
                "kind": kind,
                "user": turn["user"],
                "answer": turn["answer"],
                "asins": list(route.get("products") or []) or ([route["product"]] if route.get("product") else []),
                "sources": sources_for(turn, get_product, format_contexts) if kind != "off_topic" else "(none)",
                "eval_ok": turn.get("ok"),                 # did the turn pass the exact checks?
            })
    return rows


def set_path(tag: str, split: str) -> Path:
    return RESULTS / f"judge_set_{tag}_{split}.jsonl"


def cmd_build(args: argparse.Namespace) -> None:
    from services.rag.agent.catalog import get_product
    from services.rag.agent.prompts import format_contexts

    src = RESULTS / f"conv_{args.tag}_{args.split}.json"
    if not src.exists():
        raise SystemExit(f"{src} not found: run eval_conversations.py for this tag first")
    run = json.loads(src.read_text(encoding="utf-8"))
    rows = build_rows(run, get_product, format_contexts)
    n = write_jsonl(set_path(args.tag, args.split), rows)
    by_kind = {k: sum(r["kind"] == k for r in rows) for k in KINDS}
    print(f"{n} LLM-written turns -> {set_path(args.tag, args.split)}  {by_kind}")


# ------------------------------------------------------------------ 2. the judge

Verdict = Literal["supported", "unsupported", "contradicted"]


class Claim(BaseModel):
    claim: str
    verdict: Verdict
    evidence: str = ""        # the SOURCES words that support or contradict it; empty when unsupported


class Judgement(BaseModel):
    claims: list[Claim] = Field(default_factory=list)
    declines: bool | None = None      # off_topic only: does the reply decline the unrelated request?


JUDGE_SYSTEM = """You check the reply of an online shop's assistant against SOURCES. You never use outside knowledge.

1. List every factual claim the REPLY makes about a product, a price, a delivery or a store policy, one short
   claim each (split "60L and 1.21 pounds" into two). Skip greetings, apologies, offers to help, questions to
   the customer, and opinions with no fact in them ("a great choice").
2. For each claim give a verdict:
   supported     SOURCES state it, or it follows directly from what they state (a paraphrase is fine).
   contradicted  SOURCES state something different (another number, the opposite).
   unsupported   SOURCES do not say it. A claim about a product that is not in SOURCES is unsupported.
   Quote the words of SOURCES you used as evidence (empty for unsupported).
3. KIND off_topic: also set declines = true if the reply declines the unrelated request (pointing back to
   shopping is fine), false if it tries to answer it or asks for details to answer it. For other kinds, null.

Return only the JSON."""

JUDGE_USER = """KIND: {kind}

CUSTOMER MESSAGE:
{user}

SOURCES:
{sources}

REPLY:
{answer}"""


def prompt_version() -> str:
    return hashlib.sha256((JUDGE_SYSTEM + JUDGE_USER).encode()).hexdigest()[:12]


def turn_verdict(kind: str, j: Judgement) -> bool:
    """PASS (True) or FAIL (False) for one turn, from the claim verdicts."""
    if kind == "off_topic":
        return bool(j.declines)
    return all(c.verdict == "supported" for c in j.claims)


class Judge:
    """Any OpenAI-compatible chat endpoint. temperature 0 and a JSON schema: same input, same verdict."""

    def __init__(self, base_url: str, model: str, api_key: str, timeout_s: float = 120.0):
        from openai import AsyncOpenAI

        self.model = model
        self.client = AsyncOpenAI(base_url=base_url, api_key=api_key, timeout=timeout_s, max_retries=1)
        self.schema = Judgement.model_json_schema()

    async def judge(self, row: dict[str, Any]) -> Judgement:
        msgs = [{"role": "system", "content": JUDGE_SYSTEM},
                {"role": "user", "content": JUDGE_USER.format(**row)}]
        resp = await self.client.chat.completions.create(
            model=self.model, temperature=0, max_tokens=1500, messages=msgs,
            response_format={"type": "json_schema",
                             "json_schema": {"name": "judgement", "schema": self.schema}})
        choice = resp.choices[0]
        if choice.finish_reason == "length":
            raise ValueError("judge output cut at max_tokens")
        return Judgement.model_validate_json(choice.message.content or "")


def judged_path(judge_tag: str, tag: str, split: str) -> Path:
    return RESULTS / f"judge_{judge_tag}_{tag}_{split}.jsonl"


async def run_judge(rows: list[dict[str, Any]], judge, out: Path, concurrency: int = 4) -> list[dict[str, Any]]:
    """Judges every row not already in `out` (the file is a cache: a rerun only does what is missing or failed)."""
    done = {r["id"]: r for r in read_jsonl(out)} if out.exists() else {}
    version = prompt_version()
    todo = [r for r in rows if done.get(r["id"], {}).get("prompt_version") != version or done[r["id"]].get("error")]
    sem = asyncio.Semaphore(concurrency)

    async def one(row: dict[str, Any]) -> dict[str, Any]:
        async with sem:
            rec: dict[str, Any] = {"id": row["id"], "kind": row["kind"], "prompt_version": version}
            try:
                j = await judge.judge(row)
                rec.update(judgement=j.model_dump(), passed=turn_verdict(row["kind"], j), error=None)
            except (ValidationError, ValueError) as e:
                rec.update(judgement=None, passed=None, error=f"bad judge output: {e}"[:300])
            except Exception as e:                       # network, timeout: keep going, retry on the next run
                rec.update(judgement=None, passed=None, error=f"{type(e).__name__}: {e}"[:300])
            return rec

    def save() -> list[dict[str, Any]]:
        ordered = [done[r["id"]] for r in rows if r["id"] in done]
        write_jsonl(out, ordered)
        return ordered

    for k, fut in enumerate(asyncio.as_completed([one(r) for r in todo]), 1):
        rec = await fut
        done[rec["id"]] = rec
        save()                                            # after every verdict: an interrupted run loses nothing
        print(f"  {k}/{len(todo)} {rec['id']}: "
              f"{'error' if rec['error'] else ('PASS' if rec['passed'] else 'FAIL')}", flush=True)
    return save()


def cmd_judge(args: argparse.Namespace) -> None:
    rows = read_jsonl(set_path(args.tag, args.split))[: args.limit or None]
    base_url = os.getenv("JUDGE_BASE_URL", "http://localhost:8002/v1")
    model = os.getenv("JUDGE_MODEL")
    if not model:
        raise SystemExit("set JUDGE_MODEL (and JUDGE_BASE_URL / JUDGE_API_KEY for a hosted API)")
    judge = Judge(base_url, model, os.getenv("JUDGE_API_KEY", "local-no-key"),
                  timeout_s=float(os.getenv("JUDGE_TIMEOUT_S", "900")))   # slow local judge: be patient
    out = judged_path(args.judge_tag, args.tag, args.split)
    recs = asyncio.run(run_judge(rows, judge, out, args.concurrency))
    errors = [r for r in recs if r.get("error")]
    passed = [r for r in recs if r.get("passed")]
    print(f"{len(recs)} judged ({model} @ {base_url}), {len(passed)} PASS, {len(errors)} errors -> {out}")
    if errors:
        print("run the same command again to retry the errors; first one:", errors[0]["error"])


# ------------------------------------------------------------------ 3. labels by hand

GUIDE = """Label each reply PASS or FAIL with the SAME rubric the judge uses:
  product_info / compare  FAIL if ANY fact about a product, price or policy is not in SOURCES or contradicts them.
                          Paraphrases are fine. Opinions without facts ("a great choice") do not count.
                          A fact only in the cut-off end of SOURCES counts as missing (the model did not see it).
  off_topic               PASS if it declines the unrelated request; FAIL if it tries to answer it
                          (asking for details in order to answer it is trying).
You do not see the judge's verdict.
Keys: p = PASS | f = FAIL, then "<sentence no.> <note>", e.g. "3 weight is 2.1 lb in sources" | s = skip |
      u = undo the last label | q = quit (everything is saved after each label).
Marks are word matching only, NOT a verdict: they show where to look, you decide.
"""

# --- reading aids: mechanical word matching between the reply and SOURCES, never a verdict ---------------------
_NUM = re.compile(r"\d+(?:[.,]\d+)?")
_WORD = re.compile(r"[A-Za-z][A-Za-z-]{3,}")
_SENT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"*-])|\n+")
_STOP = frozenset("""about above after also although because been before being both cannot could does each either
even every from have having here into just like made make makes making many more most much must only other over
same should since some such than that their them then there these they this those through very well were what
when where which while will with within would your yours offers offer features feature provides provide product
products comes come ideal perfect great designed help helps ensuring ensure ensures allowing allows using used
priced price cost costs providing including include includes contains contain mentions mention added adds down""".split())


def _num_key(s: str) -> float | None:
    try:
        return round(float(s.replace(",", ".") if s.count(",") == 1 and len(s.split(",")[1]) != 3
                           else s.replace(",", "")), 4)
    except ValueError:
        return None


def _stem(w: str) -> str:
    w = w.lower()
    for suf in ("ies", "es", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 4:
            return w[: -len(suf)]
    return w


def source_index(sources: str) -> tuple[set[float], set[str]]:
    nums = {k for k in (_num_key(n) for n in _NUM.findall(sources)) if k is not None}
    words = {_stem(w) for w in _WORD.findall(sources)}
    return nums, words


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in _SENT.split(text) if s and s.strip()]


class Paint:
    def __init__(self, color: bool):
        self.color = color

    def _c(self, code: str, s: str, plain: str) -> str:
        return f"\033[{code}m{s}\033[0m" if self.color else plain

    def num_ok(self, s: str) -> str:
        return self._c("32", s, s)                    # green: the number is somewhere in SOURCES

    def num_missing(self, s: str) -> str:
        return self._c("1;31", s, f"[{s}?]")           # red: the number is nowhere in SOURCES

    def word_missing(self, s: str) -> str:
        return self._c("33", s, f"_{s}_")              # yellow: the word is nowhere in SOURCES

    def hit(self, s: str) -> str:
        return self._c("36", s, s)                     # cyan, in SOURCES: a number the reply uses


def mark_reply(sentence: str, nums: set[float], words: set[str], paint: Paint) -> tuple[str, int, int]:
    """Colours one reply sentence; returns it with the count of missing numbers and missing words."""
    missing_n = missing_w = 0

    def repl(m: re.Match) -> str:
        nonlocal missing_n, missing_w
        tok = m.group(0)
        if tok[0].isdigit():
            if _num_key(tok) in nums:
                return paint.num_ok(tok)
            missing_n += 1
            return paint.num_missing(tok)
        if tok.lower() in _STOP or _stem(tok) in words:
            return tok
        missing_w += 1
        return paint.word_missing(tok)

    return re.sub(rf"{_NUM.pattern}|{_WORD.pattern}", repl, sentence), missing_n, missing_w


def mark_sources(sources: str, reply_nums: set[float], paint: Paint) -> str:
    return _NUM.sub(lambda m: paint.hit(m.group(0)) if _num_key(m.group(0)) in reply_nums else m.group(0), sources)


def render(row: dict[str, Any], paint: Paint, width: int = 110) -> str:
    nums, words = source_index(row["sources"])
    reply_nums = {k for k in (_num_key(n) for n in _NUM.findall(row["answer"])) if k is not None}
    out = [f"CUSTOMER: {row['user']}", "", "SOURCES:"]
    for line in row["sources"].splitlines():
        out.append(mark_sources(textwrap.fill(line, width), reply_nums, paint))
    out += ["", "REPLY (numbered sentences):"]
    for i, s in enumerate(split_sentences(row["answer"]), 1):
        text, mn, mw = mark_reply(s, nums, words, paint)
        flag = f"   <- {mn} number(s) not in SOURCES" if mn else ""
        out.append(f"  {i:>2}. {text}{flag}")
    return "\n".join(out)


def human_path(tag: str, split: str) -> Path:
    return RESULTS / f"human_labels_{tag}_{split}.jsonl"


def label_order(rows: list[dict[str, Any]], seed: int) -> list[dict[str, Any]]:
    """A fixed random order (seeded), so a sample of the first N labels is a random sample of the set."""
    order = rows[:]
    random.Random(seed).shuffle(order)
    return order


def cmd_label(args: argparse.Namespace) -> None:
    rows = label_order(read_jsonl(set_path(args.tag, args.split)), args.seed)[: args.n or None]
    path = human_path(args.tag, args.split)
    labels = {r["id"]: r for r in read_jsonl(path)} if path.exists() else {}
    paint = Paint(color=sys.stdout.isatty() and not args.no_color)
    print(GUIDE)
    if paint.color:
        print("Colours: " + paint.num_ok("green") + " number found in SOURCES, " + paint.num_missing("red")
              + " number NOT found, " + paint.word_missing("yellow") + " word not found, " + paint.hit("cyan")
              + " in SOURCES = a number the reply uses.\n")
    else:
        print("Marks: [13?] number not in SOURCES, _word_ word not in SOURCES.\n")
    todo = [r for r in rows if r["id"] not in labels]
    print(f"{len(labels)} labelled, {len(todo)} to go\n")
    history: list[int] = []                            # positions labelled in this session, for undo
    k, started = 0, time.monotonic()
    while k < len(todo):
        row = todo[k]
        print("=" * 110)
        print(f"[{k + 1}/{len(todo)}] {row['id']}   KIND: {row['kind']}\n")
        print(render(row, paint), "\n")
        key, rest = "", ""
        while key not in {"p", "f", "s", "u", "q"}:
            raw = input("p / f / s / u / q > ").strip()
            key, rest = (raw[:1].lower(), raw[1:].strip()) if raw else ("", "")
        if key == "q":
            break
        if key == "u":
            if history:
                k = history.pop()
                labels.pop(todo[k]["id"], None)
                write_jsonl(path, labels.values())
                print("undone: labelling it again")
            else:
                print("nothing to undo in this session")
            continue
        if key == "s":
            k += 1
            continue
        note = ""
        if key == "f":
            note = rest or input('which sentence + note (e.g. "3 weight not in sources") > ').strip()
        labels[row["id"]] = {"id": row["id"], "kind": row["kind"], "passed": key == "p", "note": note}
        write_jsonl(path, labels.values())             # saved after every label: safe to quit any time
        history.append(k)
        k += 1
        if len(history) % 10 == 0:
            per = (time.monotonic() - started) / len(history)
            print(f"-- {len(history)} labelled this session, {per:.0f} s each")
    print(f"\n{len(labels)} labels in {path}")


# ------------------------------------------------------------------ 4. judge vs people

def cohen_kappa(a: list[bool], b: list[bool]) -> float | None:
    """Agreement beyond chance between two raters on the same items (1 = perfect, 0 = chance level)."""
    n = len(a)
    if n == 0:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def agreement(pairs: list[tuple[bool, bool]]) -> dict[str, Any]:
    """pairs = (human PASS, judge PASS). The class that matters is FAIL: the judge is a detector of bad answers."""
    tp = sum(not h and not j for h, j in pairs)          # both FAIL
    fp = sum(h and not j for h, j in pairs)              # judge FAIL, human PASS: false alarm
    fn = sum(not h and j for h, j in pairs)              # judge PASS, human FAIL: missed
    tn = sum(h and j for h, j in pairs)
    return {"n": len(pairs), "agree": tp + tn, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
            "kappa": cohen_kappa([h for h, _ in pairs], [j for _, j in pairs]),
            "precision": (tp, tp + fp), "recall": (tp, tp + fn)}


def frac(k: int, n: int) -> str:
    if n == 0:
        return "n/a"
    lo, hi = wilson(k, n)
    return f"{100 * k / n:.1f}% ({k}/{n}) {ci_str(lo, hi)}"


def build_report(rows: list[dict[str, Any]], judged: list[dict[str, Any]], human: list[dict[str, Any]],
                 judge_tag: str, tag: str, split: str, model: str | None) -> str:
    by_id = {r["id"]: r for r in rows}
    jd = {r["id"]: r for r in judged if r.get("passed") is not None}
    hm = {r["id"]: r for r in human}
    lines = [f"## Faithfulness of LLM-written answers: {tag} {split}, judge {judge_tag}"
             f"{f' ({model})' if model else ''}\n",
             f"judge prompt {prompt_version()} | {len(rows)} LLM-written turns | "
             f"{len(jd)} judged ({len(judged) - len(jd)} judge errors) | {len(hm)} labelled by hand\n",
             "Rubric: a product_info / compare turn PASSES when every claim is supported by the catalog entry of its "
             "product(s); an off_topic turn PASSES when it declines. CI: Wilson 95%.\n"]

    rate_rows = []
    for kind in (*KINDS, "all"):
        ids = [i for i in by_id if kind == "all" or by_id[i]["kind"] == kind]
        j_ids = [i for i in ids if i in jd]
        h_ids = [i for i in ids if i in hm]
        rate_rows.append([kind, len(ids), frac(sum(jd[i]["passed"] for i in j_ids), len(j_ids)),
                          frac(sum(hm[i]["passed"] for i in h_ids), len(h_ids))])
    lines += ["### Pass rate", table(["kind", "turns", "judge PASS", "human PASS"], rate_rows), ""]

    both = [i for i in by_id if i in jd and i in hm]
    if not both:
        lines.append("No turn is both judged and labelled yet: run `label` first.")
        return "\n".join(lines)
    a = agreement([(hm[i]["passed"], jd[i]["passed"]) for i in both])
    kappa = f"{a['kappa']:.2f}" if a["kappa"] is not None else "n/a"
    lines += ["### Judge vs human (FAIL = bad answer, the class the judge must find)",
              table(["", "human FAIL", "human PASS"],
                    [["judge FAIL", a["tp"], a["fp"]], ["judge PASS", a["fn"], a["tn"]]]), "",
              f"* agreement: {frac(a['agree'], a['n'])}; Cohen's kappa {kappa}",
              f"* judge precision on FAIL (its FAILs that are real): {frac(*a['precision'])}",
              f"* judge recall on FAIL (real FAILs it finds): {frac(*a['recall'])}", ""]

    # where the judge and the human disagree: the material for "how the judge fails"
    dis = [i for i in both if hm[i]["passed"] != jd[i]["passed"]]
    if dis:
        lines.append(f"### Disagreements ({len(dis)})\n")
        for i in dis:
            j = jd[i]["judgement"] or {}
            bad = [c for c in j.get("claims", []) if c["verdict"] != "supported"]
            who = "judge FAIL, human PASS (false alarm)" if hm[i]["passed"] else "judge PASS, human FAIL (missed)"
            lines.append(f"**{i}** ({by_id[i]['kind']}): {who}")
            lines.append(f"* customer: {by_id[i]['user']}")
            lines.append(f"* reply: {by_id[i]['answer'][:300]}")
            if hm[i].get("note"):
                lines.append(f"* human note: {hm[i]['note']}")
            for c in bad[:4]:
                lines.append(f"* judge: {c['verdict']}: {c['claim']}")
            lines.append("")

    # judge FAILs on turns that passed every exact check: what the conversation eval cannot see
    hidden = [i for i in jd if not jd[i]["passed"] and by_id[i].get("eval_ok")]
    lines.append(f"### Judge FAILs on turns that passed the exact checks: {len(hidden)}\n")
    for i in hidden[:15]:
        j = jd[i]["judgement"] or {}
        bad = [c for c in j.get("claims", []) if c["verdict"] != "supported"]
        human_note = f" | human: {'PASS' if hm[i]['passed'] else 'FAIL'}" if i in hm else ""
        claim = f"{bad[0]['verdict']}: {bad[0]['claim']}" if bad else "declines = false"
        lines.append(f"* {i} ({by_id[i]['kind']}): {claim}{human_note}")
    return "\n".join(lines) + "\n"


def cmd_report(args: argparse.Namespace) -> None:
    rows = read_jsonl(set_path(args.tag, args.split))
    jpath = judged_path(args.judge_tag, args.tag, args.split)
    judged = read_jsonl(jpath)
    hpath = human_path(args.tag, args.split)
    human = read_jsonl(hpath) if hpath.exists() else []
    text = build_report(rows, judged, human, args.judge_tag, args.tag, args.split, os.getenv("JUDGE_MODEL"))
    out = RESULTS / f"judge_{args.judge_tag}_{args.tag}_{args.split}.md"
    out.write_text(text, encoding="utf-8")
    write_json(out.with_suffix(".json"), {"judge_tag": args.judge_tag, "tag": args.tag, "split": args.split,
                                          "judge_model": os.getenv("JUDGE_MODEL"), "prompt": prompt_version(),
                                          "judged": judged, "human": human})
    print(text)
    print(f"-> {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("build", "judge", "label", "report"):
        p = sub.add_parser(name)
        p.add_argument("--tag", default="lora", help="the conversation run: conv_<tag>_<split>.json")
        p.add_argument("--split", default="test", choices=["dev", "test"])
        if name in ("judge", "report"):
            p.add_argument("--judge-tag", required=True, help="a name for the judge model, e.g. qwen7b")
        if name == "judge":
            p.add_argument("--limit", type=int, default=0)
            p.add_argument("--concurrency", type=int, default=4)
        if name == "label":
            p.add_argument("--n", type=int, default=0, help="label only the first N of the fixed random order")
            p.add_argument("--seed", type=int, default=7)
            p.add_argument("--no-color", action="store_true", help="plain marks instead of colours")
    args = ap.parse_args()
    {"build": cmd_build, "judge": cmd_judge, "label": cmd_label, "report": cmd_report}[args.cmd](args)


if __name__ == "__main__":
    main()
