"""
LLM speed on THIS server, for the two kinds of calls the API makes (vLLM must run; the API does not have to).

    python evaluation/rag/bench_llm.py --tag eager          # before a vLLM change
    python evaluation/rag/bench_llm.py --tag graphs         # after (same prompts, same settings)

  nlu     the real NLU call (NLU._ask_model: few-shot prompt + JSON schema) on dev messages
  answer  an answer-like call: system prompt + one product description, streamed, max_tokens = LLM_MAX_TOKENS
For each: latency p50 / p95, time to first token (TTFT, answer only), output tokens and decode speed (tok/s).
Decode speed is what --enforce-eager / CUDA graphs change; TTFT is what prefix caching and prompt length change.
Writes evaluation/rag/results/bench_<tag>.json.
"""
from __future__ import annotations

import argparse
import asyncio
import os
import sys
import time
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import DATA, RESULTS, percentile, read_jsonl, settings, table, write_json  # noqa: E402
from evaluation.rag.eval_nlu import preflight  # noqa: E402
from services.rag.agent.dialogue import DialogueState  # noqa: E402

ANSWER_SYSTEM = ("You are the shopping assistant of an online store. Answer only from PRODUCTS. Reply in English, "
                 "briefly.\n\nPRODUCTS:\n- {title} | list price ${price}\n  {features}")
QUESTIONS = ["Tell me about this product.", "Is it good for daily use?", "What are its main features?",
             "Who is it for?", "What comes in the box?"]


async def bench_nlu(model: str, n: int) -> dict[str, Any]:
    from services.rag.agent.nlu import NLU
    nlu = NLU(settings.LLM_BASE_URL, settings.LLM_API_KEY, model)
    cases = read_jsonl(DATA / "nlu_dev.jsonl")[:n]
    lat = []
    for c in cases:                                            # one at a time: latency, not throughput
        t0 = time.perf_counter()
        await nlu._ask_model(c["message"], DialogueState.from_dict(c["state"]), c["history"])
        lat.append((time.perf_counter() - t0) * 1000)
    return {"n": len(lat), "p50_ms": percentile(lat, 50), "p95_ms": percentile(lat, 95)}


async def bench_answer(model: str, n: int, max_tokens: int) -> dict[str, Any]:
    from openai import AsyncOpenAI

    from services.rag.agent import catalog
    client = AsyncOpenAI(base_url=settings.LLM_BASE_URL, api_key=settings.LLM_API_KEY)
    asins = sorted({a for c in read_jsonl(DATA / "conversations_dev.jsonl") for t in c["turns"]
                    for a in [t["expect"].get("product")] if a})
    products = [p for p in (catalog.get_product(a) for a in asins) if p][:n]
    rows = []
    for i, p in enumerate(products):
        system = ANSWER_SYSTEM.format(title=p["title"], price=p.get("price"),
                                      features=" ".join(p.get("features") or [])[:1500])
        t0 = time.perf_counter()
        first = None
        tokens = 0
        stream = await client.chat.completions.create(
            model=model, temperature=0, max_tokens=max_tokens, stream=True,
            stream_options={"include_usage": True},
            messages=[{"role": "system", "content": system}, {"role": "user", "content": QUESTIONS[i % 5]}])
        async for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content and first is None:
                first = time.perf_counter()
            if chunk.usage:
                tokens = chunk.usage.completion_tokens
        end = time.perf_counter()
        decode = tokens / (end - first) if first and end > first else 0.0
        rows.append({"ms": (end - t0) * 1000, "ttft_ms": ((first or end) - t0) * 1000, "tokens": tokens,
                     "tok_s": decode})
    return {"n": len(rows),
            **{f"{k}_{q}": percentile([r[k] for r in rows], v) for k in ("ms", "ttft_ms") for q, v in
               (("p50", 50), ("p95", 95))},
            "tokens_p50": percentile([r["tokens"] for r in rows], 50),
            "tok_s_p50": percentile([r["tok_s"] for r in rows], 50)}


async def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", required=True, help="name of the configuration, e.g. eager / graphs")
    ap.add_argument("--model", default=os.getenv("NLU_MODEL", settings.LLM_MODEL), help="model of the NLU call")
    ap.add_argument("--answer-model", default=settings.LLM_MODEL,
                    help="model of the answer-writing call (the base model, also when the NLU uses a LoRA adapter)")
    ap.add_argument("--n", type=int, default=20, help="calls per benchmark")
    ap.add_argument("--max-tokens", type=int, default=settings.LLM_MAX_TOKENS)
    args = ap.parse_args()
    preflight(settings.LLM_BASE_URL, settings.LLM_API_KEY, args.model)
    await bench_nlu(args.model, 2)                             # warm-up (prefix cache, CUDA graphs)
    nlu = await bench_nlu(args.model, args.n)
    ans = await bench_answer(args.answer_model, args.n, args.max_tokens)
    text = "\n".join([
        f"## LLM speed — {args.tag} (NLU model {args.model}, answer model {args.answer_model}, "
        f"answer max_tokens {args.max_tokens})\n",
        table(["call", "p50 ms", "p95 ms", "TTFT p50 ms", "output tokens p50", "decode tok/s p50"],
              [["nlu (JSON)", f"{nlu['p50_ms']:.0f}", f"{nlu['p95_ms']:.0f}", "-", "-", "-"],
               ["answer (stream)", f"{ans['ms_p50']:.0f}", f"{ans['ms_p95']:.0f}", f"{ans['ttft_ms_p50']:.0f}",
                f"{ans['tokens_p50']:.0f}", f"{ans['tok_s_p50']:.0f}"]])])
    print(text)
    write_json(RESULTS / f"bench_{args.tag}.json", {"tag": args.tag, "model": args.model,
                                                     "answer_model": args.answer_model, "nlu": nlu, "answer": ans,
                                                     "max_tokens": args.max_tokens})
    print(f"saved {RESULTS / f'bench_{args.tag}.json'}")


if __name__ == "__main__":
    asyncio.run(main())
