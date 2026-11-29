# Shopping Assistant: self-hosted LLM with code-verified answers

![tests](https://github.com/haiduy123/shopping-assistant/actions/workflows/tests.yml/badge.svg)

A multi-turn shopping assistant over a 4,000-product Amazon catalog, running on one 8 GB GPU (RTX 2080 SUPER)
with Qwen2.5-1.5B served by vLLM. The LLM is used where language is needed (understanding the message, writing a
description); everything that must be correct (which product, which price, which list) is decided by code and
checked against the catalog or a tool.

English only. Prices, stock and orders come from a mock ERP (JSON files), so the numbers are real for this
catalog but the shop is simulated.

## How a turn works

```mermaid
flowchart LR
    U[User message] --> Q[Quota + admission<br/>429 / 503]
    Q --> N[NLU: Qwen2.5-1.5B + LoRA<br/>JSON schema]
    N --> C[Code checks<br/>slots, references, names]
    C --> D[Dialogue state<br/>which product / list]
    D --> R[Hybrid retrieval<br/>dense + BM25, RRF,<br/>cross-encoder, price filter]
    D --> T[Tools: price quote,<br/>stock, order status]
    R --> P[Code picks products]
    T --> A{Answer}
    P --> A
    A -->|lists, prices, stock| AC[Written by code]
    A -->|descriptions, comparisons| AL[Written by the LLM<br/>+ guardrail on amounts]
    S[(Redis: sessions,<br/>tool cache, quota)] -.-> D
```

* **NLU** returns intents and slots (product reference, budget, city, quantity...) as schema-constrained JSON.
  Code then checks every slot against the message and the conversation, so a hallucinated city or "option 2"
  that the user never said is dropped.
* **Retrieval**: dense + BM25 fused with RRF, then a cross-encoder reranks; the budget is a Qdrant filter, not
  a hope that the ranking respects it.
* **Tools** are called by code from the plan (not chosen by the LLM). Quotes and totals come from the tools,
  and on price / stock / order turns the answer itself is written by code (64% of test turns need no LLM call).
* **Guardrail**: money amounts in LLM-written answers that no tool or product entry gave are removed.

## Results (test split, dataset v2)

Full tables, confidence intervals and per-category breakdowns: [`evaluation/rag/results/v2/SUMMARY.md`](evaluation/rag/results/v2/SUMMARY.md).

**NLU and dialogues** (252 single-turn cases, 150 hand-rewritten out-of-distribution cases, 60 dialogues / 315 turns)

| config | NLU (model → with code checks) | OOD wording (with code checks) | dialogues fully correct |
|---|---|---|---|
| Qwen2.5-1.5B + **LoRA** (r=16, 2,954 synthetic examples) | 96.4% → **98.8%** | **87.3%** | **52/60** |
| Qwen2.5-1.5B, few-shot | 72.6% → 82.9% | 73.3% | 37/60 |
| Qwen2.5-3B-AWQ, few-shot (largest that fits) | 75.0% → 85.7% | 74.0% | 29/60 |
| Qwen2.5-1.5B-AWQ, few-shot | 63.9% → 80.2% | 64.0% | 15/60 |

LoRA vs few-shot on dialogues: 17 fixed / 2 broken, McNemar p ≈ 0.001.

**Retrieval** (128 need-based queries with graded labels, price filter on)

| config | nDCG@10 | strict P@3 | p50 ms |
|---|---|---|---|
| dense | 0.702 | 65.4 | 48 |
| BM25 | 0.759 | 77.3 | 364 |
| hybrid (RRF) | 0.762 | 73.4 | 430 |
| **hybrid + reranker** | **0.811** | **81.8** | 480 |

Strict P@3 = share of the top 3 that are the right type *and* state every requirement. Random products of the
right type score 35.2. Turning the price filter off drops "in budget" in the top 3 from 100% to 45.8%.

**Serving** (RTX 2080 SUPER, `--gpu-memory-utilization 0.6`)

| | LoRA adapter | merged LoRA | 1.5B AWQ |
|---|---|---|---|
| NLU p50 | 1,030 ms | 453 ms | 674 ms |
| KV cache | 8,032 tokens | 9,344 tokens | 76,224 tokens |
| answers that leak NLU JSON | 0 | 86 | 0 |

## What the measurements changed

* **AWQ looked fine on single turns and failed in dialogues.** On the base model it cost under 3 points of
  single-turn NLU (not significant) but dropped dialogues from 37/60 to 15/60: wrong turns came early (a named
  product read as "browse", "the second one") and the rest of the dialogue followed them. Dialogue evaluation is
  now the gate for any model change.
* **Merging the LoRA halved NLU latency but the merged model also writes the answers**, and its NLU habit leaked
  JSON into 86 of them, so the adapter is served on the base model instead.
* **The bottleneck under load is the KV cache, not the API.** At 16 concurrent users the cache is full,
  10 requests are preempted and p95 reaches ~41 s, while the API queue stays near 0.
* **Code checks help in-template and cost a little out-of-template** (OOD: 91.3% model alone vs 87.3% with
  checks); they are kept because they fix the dialogue failures that matter more.

## Repository

```
services/rag/agent/      NLU, dialogue state, tools, guardrail, sessions (Redis)
services/rag/retrieval/  ingestion, Qdrant (dense + BM25), reranker
serving/rag_service/     FastAPI app: /api/v1/chat, /chat/stream, /health, /metrics
training/rag/nlu_lora/   synthetic SFT set, LoRA training, merge
evaluation/rag/          datasets (v2), evaluation scripts, results
evaluation/ood/          150 hand-written out-of-distribution rewrites
tests/rag/               unit tests (no GPU), run in CI
```

## Run it

Two environments: the API from `requirements.txt`, the vLLM server from `requirements-vllm.txt`
(vLLM pins its own torch / CUDA versions). The LoRA adapter is not in the repo (`models/` is git-ignored).

```bash
# 1) vLLM: base model + NLU adapter
vllm serve Qwen/Qwen2.5-1.5B-Instruct --dtype float16 --gpu-memory-utilization 0.6 \
  --max-model-len 4096 --enforce-eager --enable-prefix-caching --port 8001 \
  --enable-lora --max-lora-rank 16 --lora-modules "nlu-lora=$PWD/models/nlu-lora-v1"

# 2) index the catalog once (Qdrant local folder; set QDRANT_URL for a server)
python services/rag/retrieval/ingestion.py --recreate

# 3) API (optional: REDIS_URL=redis://localhost:6379/0, otherwise in-process memory)
NLU_MODEL=nlu-lora NLU_FEW_SHOT=0 uvicorn serving.rag_service.main:app --port 8000

# 4) chat in the terminal
python services/rag/scripts/chat.py
```

Reproduce the evaluation: see [`evaluation/rag/README.md`](evaluation/rag/README.md)
(one command per configuration; every result file stores code and data fingerprints).
Unit tests: `pip install -r requirements-dev.txt && python -m pytest -q`.

## Known limitations

* Single GPU: about 16 concurrent conversations already fill the KV cache.
* Mock ERP; `session_id` comes from the client (no login), so the quota is per conversation.
* Redis errors at runtime are not yet handled as fail-open (quota, cache) / degraded (sessions).
* `/api/v1/ingest` has no authentication: keep it internal.
* The guardrail checks that an amount appears in the sources, not that it belongs to the right product.
## Docker

```bash
docker compose -f deploy/docker-compose.yml up -d      # vLLM + Qdrant + Redis + API (needs the NVIDIA container toolkit)
docker compose -f deploy/docker-compose.yml exec api python services/rag/retrieval/ingestion.py --recreate
```

The API image is built and import-checked in CI on every push (`.github/workflows/docker.yml`).
