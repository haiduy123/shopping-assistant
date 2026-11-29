## Retrieval end to end (API) — all, 128 queries, retrieval hybrid+rerank, NLU Qwen/Qwen2.5-1.5B-Instruct

### Funnel: NLU -> retrieval (9 candidates) -> code (3 shown)

| stage      | metric                                | value       |
|------------|---------------------------------------|-------------|
| NLU / plan | answered with a list                  | 77.3        |
| NLU / plan | price cap read (constraint queries)   | 68.8        |
| retrieval  | cand strict P@9                       | 51.6        |
| retrieval  | cand fill@9 (upper bound of the list) | 70.8        |
| retrieval  | cand strict P@3 (no code re-ranking)  | 58.1        |
| code       | code gain on strict P@3               | +2.3        |
| shown      | P@3 (right type)                      | 69.8        |
| shown      | strict P@3 (meets every requirement)  | 60.4        |
| shown      | Hit@3                                 | 70.3        |
| shown      | in budget@3 (constraint queries)      | 89.6        |
| latency    | wall p50 / p95 ms                     | 1500 / 1918 |
| latency    | plan_and_search p50 / p95 ms          | 508 / 873   |

### Where the list lost grade-2 products (queries)

| cause        | queries | share |
|--------------|---------|-------|
| code ranking | 29      | 22.7  |
| no list      | 29      | 22.7  |
| retrieval    | 6       | 4.7   |

### By group

| group      | n  | list  | cand fill@9 | cand strict P@3 | shown strict P@3 | code gain | causes                                   |
|------------|----|-------|-------------|-----------------|------------------|-----------|------------------------------------------|
| chat       | 17 | 88.2  | 64.7        | 49.0            | 51.0             | +2.0      | retrieval 3, code ranking 5, no list 2   |
| constraint | 12 | 100.0 | 94.4        | 50.0            | 52.8             | +2.8      | code ranking 9                           |
| implicit   | 18 | 50.0  | 44.4        | 35.2            | 35.2             | +0.0      | code ranking 4, no list 9                |
| need       | 81 | 77.8  | 74.5        | 66.3            | 69.1             | +2.9      | code ranking 11, no list 18, retrieval 3 |

Retriever-only numbers on the RAW query: results/<version>/retrieval_needs_<tag>_<split>.md. The API searches NLU's search_query with NLU's price filter, so the two differ by exactly the NLU step.
