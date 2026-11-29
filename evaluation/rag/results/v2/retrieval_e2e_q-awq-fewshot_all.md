## Retrieval end to end (API) — all, 128 queries, retrieval hybrid+rerank, NLU Qwen/Qwen2.5-1.5B-Instruct-AWQ

### Funnel: NLU -> retrieval (9 candidates) -> code (3 shown)

| stage      | metric                                | value       |
|------------|---------------------------------------|-------------|
| NLU / plan | answered with a list                  | 71.9        |
| NLU / plan | price cap read (constraint queries)   | 81.2        |
| retrieval  | cand strict P@9                       | 46.4        |
| retrieval  | cand fill@9 (upper bound of the list) | 64.6        |
| retrieval  | cand strict P@3 (no code re-ranking)  | 52.6        |
| code       | code gain on strict P@3               | +0.8        |
| shown      | P@3 (right type)                      | 65.9        |
| shown      | strict P@3 (meets every requirement)  | 53.4        |
| shown      | Hit@3                                 | 61.7        |
| shown      | in budget@3 (constraint queries)      | 89.6        |
| latency    | wall p50 / p95 ms                     | 1444 / 6232 |
| latency    | plan_and_search p50 / p95 ms          | 514 / 950   |

### Where the list lost grade-2 products (queries)

| cause        | queries | share |
|--------------|---------|-------|
| no list      | 36      | 28.1  |
| code ranking | 27      | 21.1  |
| retrieval    | 7       | 5.5   |

### By group

| group      | n  | list  | cand fill@9 | cand strict P@3 | shown strict P@3 | code gain | causes                                   |
|------------|----|-------|-------------|-----------------|------------------|-----------|------------------------------------------|
| chat       | 17 | 88.2  | 64.7        | 52.9            | 51.0             | -2.0      | retrieval 3, no list 2, code ranking 4   |
| constraint | 12 | 100.0 | 97.2        | 75.0            | 75.0             | +0.0      | code ranking 6                           |
| implicit   | 18 | 38.9  | 27.8        | 18.5            | 16.7             | -1.9      | no list 11, code ranking 4, retrieval 1  |
| need       | 81 | 71.6  | 67.9        | 56.8            | 58.8             | +2.1      | no list 23, code ranking 13, retrieval 3 |

Retriever-only numbers on the RAW query: results/<version>/retrieval_needs_<tag>_<split>.md. The API searches NLU's search_query with NLU's price filter, so the two differ by exactly the NLU step.
