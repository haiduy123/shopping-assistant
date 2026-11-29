# Evaluation v2

One frozen dataset, one code version, one command per configuration. Every result file carries a **manifest**
(code fingerprint, dataset fingerprint, served models, env flags, the API's /health), so a number can always be
traced to exactly what produced it, and `report.py` / `compare.py` refuse or flag comparisons across datasets
or code versions.

Why v2: the v1 runs were made with different code versions (baseline, fix2, fixA, LoRA...) and the v1 test cases
were read during the error analysis, so they are no longer a blind test. v1 files stay in `data/` and
`results/` (use `EVAL_VERSION=v1` to read them); v2 lives in `data/v2/` and `results/v2/`.

## What changed in the v2 dataset

| | v1 | v2 |
|---|---|---|
| seeds | 13 / 21 / 5 | 2911 / 2912 / 2913 (new cases) |
| products in test seen by the LoRA training | removed only the then-test ASINs | **none**: every product found in `training/rag/nlu_lora/data/*.jsonl` is excluded |
| product type | type words anywhere in the title (a puzzle kit with "Desk Décor" counted as a desk) | type words must be in the product **name** |
| conversations (test) | 40 (4 scripts x 10), one phrasing per turn | **60** (4 x 15, ~315 turns), **3 phrasings** per scripted turn |
| browsing | only "is it a list" | + listed products must be of the asked type (**list P@3**), + **"the second one"** pick whose gold is the list the API really showed |
| statistics | point estimates | 95% CI (Wilson / bootstrap over conversations), paired McNemar test in `compare.py` |
| retrieval | R@1/5, MRR, P@5 | + **name R@9 / typo R@9** (the API fetches 9 candidates and keeps the named one: what decides the result) and **type P@3 / P@9** |
| latency | runs used different parallelism | test NLU and test conversations run **one at a time**; parallelism is stored in the result |
| load test | GPU % (always ~100% with continuous batching) | + vLLM requests waiting, KV-cache max %, preemptions, a level with think time |

## 0. Build the dataset once

```bash
python evaluation/rag/build_all.py          # -> evaluation/rag/data/v2/ + MANIFEST.json (refuses to overwrite)
```
Run it on the machine that runs the API (expected totals come from YOUR tools.py and ERP files). Commit
`data/v2/`. Never rebuild it after the first run; a later dataset is `EVAL_VERSION=v3`.

## 1. The configurations

A configuration is a name (the tag of its result files) plus how vLLM and the API are started. Start the API
**and** `run_suite.py` from the same shell environment: the suite compares its env with the API's `/health` and
stops if they differ.

| config | vLLM | API / suite env | what it answers |
|---|---|---|---|
| `base-fewshot` | base model, no LoRA | `NLU_FEW_SHOT=1` | baseline with the current code |
| `lora` | base + `--enable-lora --lora-modules nlu-lora=...` | `NLU_MODEL=nlu-lora NLU_FEW_SHOT=0` | current production |
| `merged` | merged model, **no** `--enable-lora` | `LLM_MODEL=NLU_MODEL=qwen-nlu-merged NLU_FEW_SHOT=0` | merge decision: speed vs answer quality |
| `ret-dense` | as `lora` | `lora` env + `RETRIEVAL_MODE=dense RETRIEVAL_RERANK=0` | end-to-end value of hybrid + reranker |
| `ret-hybrid-norr` | as `lora` | `lora` env + `RETRIEVAL_RERANK=0` | end-to-end value of the reranker |
| `ret-dense-rr` | as `lora` | `lora` env + `RETRIEVAL_MODE=dense` | end-to-end value of BM25 |

Common API env (same for every config): `MAX_CONCURRENT_TURNS=16 QUEUE_TIMEOUT_S=20 EMBED_DEVICE=cuda` (+ your
`REDIS_URL`). vLLM flags (same for every config): `--dtype float16 --gpu-memory-utilization 0.6
--max-model-len 4096 --enforce-eager --enable-prefix-caching --port 8001`.

## 2. Run order (fewest restarts)

```bash
export EVAL_VERSION=v2

# a) no GPU, API stopped (Qdrant local mode allows one process)
python evaluation/rag/run_suite.py --config retrieval --steps offline retrieval

# b) base-fewshot
vllm serve Qwen/Qwen2.5-1.5B-Instruct <common vLLM flags>                                  # terminal 1
NLU_FEW_SHOT=1 uvicorn serving.rag_service.main:app --port 8000                           # terminal 2
NLU_FEW_SHOT=1 python evaluation/rag/run_suite.py --config base-fewshot --steps nlu bench conv

# c) lora (production) + the retrieval ablations (restart only the API between them)
vllm serve Qwen/Qwen2.5-1.5B-Instruct <common vLLM flags> --enable-lora --max-lora-rank 16 \
    --lora-modules "nlu-lora=$PWD/models/nlu-lora-v1"
export NLU_MODEL=nlu-lora NLU_FEW_SHOT=0
uvicorn serving.rag_service.main:app --port 8000
python evaluation/rag/run_suite.py --config lora --steps nlu bench conv load
RETRIEVAL_MODE=dense RETRIEVAL_RERANK=0 uvicorn ...    # and the suite with the same two variables:
RETRIEVAL_MODE=dense RETRIEVAL_RERANK=0 python evaluation/rag/run_suite.py --config ret-dense --steps conv --test-only
RETRIEVAL_RERANK=0 ...                                  --config ret-hybrid-norr --steps conv --test-only
RETRIEVAL_MODE=dense ...                                --config ret-dense-rr   --steps conv --test-only

# d) merge the adapter (vLLM and the API stopped: it uses the GPU)
python training/rag/nlu_lora/merge_lora.py --adapter models/nlu-lora-v1 --out models/nlu-merged-v1 \
    --device cuda --check 50

# e) merged
vllm serve models/nlu-merged-v1 --served-model-name qwen-nlu-merged <common vLLM flags>
export LLM_MODEL=qwen-nlu-merged NLU_MODEL=qwen-nlu-merged NLU_FEW_SHOT=0
unset RETRIEVAL_MODE RETRIEVAL_RERANK
uvicorn serving.rag_service.main:app --port 8000
python evaluation/rag/run_suite.py --config merged --steps nlu bench conv load

# f) compare and summarize
python evaluation/rag/compare.py --kind nlu  --a base-fewshot --b lora                 # value of the LoRA (+code)
python evaluation/rag/compare.py --kind nlu  --a base-fewshot --b lora --column model  # value of the LoRA (raw)
python evaluation/rag/compare.py --kind conv --a lora --b merged                       # does merging hurt?
python evaluation/rag/compare.py --kind conv --a ret-dense --b lora                    # value of hybrid + rerank
python evaluation/rag/run_suite.py --report                                            # results/v2/SUMMARY.md
```
Rough durations: retrieval ~3 min, NLU ~2 min dev + ~7 min test (one call at a time), conversations
~5 min dev + ~20 min test, bench ~2 min, load ~15 min.

## 3. The merge decision (write it down BEFORE running `merged`)

Merge if, versus `lora`, on the v2 test split:
* NLU fully correct (+code) drops by at most 0.5 points;
* task success is not significantly lower (`compare.py` McNemar p >= 0.05 with more broken than fixed => no);
* answers that look like NLU JSON = 0, ungrounded answers do not rise;
* and the latency gain is real (`bench`: answer decode tok/s; `conv`: turn p95).

## 4. Rules that keep the numbers honest

* **dev** is for working (its errors are printed). **test** is for reporting: do not read its errors while
  changing code; `compare.py` lists flipped case ids for the analysis AFTER the decision.
* Change **one thing per configuration**. `compare.py` notes when two runs differ in code as well.
* A conversation run with more than 5% HTTP errors is saved as `<tag>-INVALID` and ignored.
* Latency is comparable only at the same parallelism (stored in each result).

## 5. How things are scored

**NLU target** is scored by its effect: the predicted JSON goes through `dialogue.resolve()` with the case's state,
and the plan must point at the right product(s), keep the brand/model words of a named product, list products or
point at none. Intents: the set must equal one of the accepted sets. Slots: by meaning (city by hub). **Invented**
= in the output, not in the message; **missed** = in the message, not in the output. Both columns use ONE model
call: "model only" is the raw JSON, "+ code checks" the same JSON after the API's checks.

**Conversation turn** is correct when every expectation of the turn holds: product / products of the route,
browse / reply by code, the exact price, stock and order tool calls (nothing missing, nothing extra), the stated
TOTAL, required strings (tracking number), the listed products' type (`list_type`), and for "the second one" the
2nd item of the list the API showed before. Task success = every turn of the conversation correct.

**Retrieval**: `name`/`typo` have one relevant product; `type` counts every product whose title has the type
(and feature) words. Note: the relevance of `type` is itself word matching, which favours BM25.

## Files

```
evaluation/rag/
  build_all.py           builds data/<version>/ and freezes it with MANIFEST.json
  build_nlu_set.py       NLU cases (templates x products + real-log dev cases), dev/test split by phrasing
  build_conversations.py dev scenarios + test conversations from 4 scripts (3 phrasings per turn)
  build_retrieval_set.py name / typo / type queries
  run_suite.py           runs the steps of one configuration, checks services match the configuration
  compare.py             paired comparison of two runs (McNemar), flipped cases
  report.py              results/<version>/SUMMARY.md with fingerprints and CIs
  eval_nlu.py, eval_conversations.py, eval_retrieval.py, bench_llm.py, load_test.py, check_rules.py
  common.py              paths (versioned), manifest, statistics, product pools
training/rag/nlu_lora/merge_lora.py   merges the adapter + checks it against base + adapter
```
