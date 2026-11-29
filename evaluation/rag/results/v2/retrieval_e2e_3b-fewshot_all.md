## Retrieval end to end (API) — all, 128 queries, retrieval hybrid+rerank, NLU Qwen/Qwen2.5-3B-Instruct-AWQ

### Funnel: NLU -> retrieval (9 candidates) -> code (3 shown)

| stage      | metric                                | value       |
|------------|---------------------------------------|-------------|
| NLU / plan | answered with a list                  | 85.9        |
| NLU / plan | price cap read (constraint queries)   | 87.5        |
| retrieval  | cand strict P@9                       | 59.0        |
| retrieval  | cand fill@9 (upper bound of the list) | 79.7        |
| retrieval  | cand strict P@3 (no code re-ranking)  | 67.7        |
| code       | code gain on strict P@3               | +2.6        |
| shown      | P@3 (right type)                      | 76.6        |
| shown      | strict P@3 (meets every requirement)  | 70.3        |
| shown      | Hit@3                                 | 81.2        |
| shown      | in budget@3 (constraint queries)      | 93.8        |
| latency    | wall p50 / p95 ms                     | 1692 / 2486 |
| latency    | plan_and_search p50 / p95 ms          | 506 / 920   |

### Where the list lost grade-2 products (queries)

| cause        | queries | share |
|--------------|---------|-------|
| code ranking | 29      | 22.7  |
| no list      | 18      | 14.1  |
| retrieval    | 7       | 5.5   |

### By group

| group      | n  | list  | cand fill@9 | cand strict P@3 | shown strict P@3 | code gain | causes                                   |
|------------|----|-------|-------------|-----------------|------------------|-----------|------------------------------------------|
| chat       | 17 | 88.2  | 70.6        | 60.8            | 64.7             | +3.9      | retrieval 3, code ranking 2, no list 2   |
| constraint | 12 | 100.0 | 100.0       | 88.9            | 91.7             | +2.8      | code ranking 3                           |
| implicit   | 18 | 83.3  | 68.5        | 40.7            | 46.3             | +5.6      | code ranking 10, no list 3, retrieval 1  |
| need       | 81 | 84.0  | 81.1        | 72.0            | 73.7             | +1.6      | code ranking 14, no list 13, retrieval 3 |

Retriever-only numbers on the RAW query: results/<version>/retrieval_needs_<tag>_<split>.md. The API searches NLU's search_query with NLU's price filter, so the two differ by exactly the NLU step.
