## Retrieval end to end (API) — all, 128 queries, retrieval hybrid+rerank, NLU nlu-lora

### Funnel: NLU -> retrieval (9 candidates) -> code (3 shown)

| stage      | metric                                | value       |
|------------|---------------------------------------|-------------|
| NLU / plan | answered with a list                  | 97.7        |
| NLU / plan | price cap read (constraint queries)   | 68.8        |
| retrieval  | cand strict P@9                       | 61.7        |
| retrieval  | cand fill@9 (upper bound of the list) | 85.9        |
| retrieval  | cand strict P@3 (no code re-ranking)  | 72.1        |
| code       | code gain on strict P@3               | +0.8        |
| shown      | P@3 (right type)                      | 84.4        |
| shown      | strict P@3 (meets every requirement)  | 72.9        |
| shown      | Hit@3                                 | 86.7        |
| shown      | in budget@3 (constraint queries)      | 79.2        |
| latency    | wall p50 / p95 ms                     | 1964 / 2320 |
| latency    | plan_and_search p50 / p95 ms          | 548 / 821   |

### Where the list lost grade-2 products (queries)

| cause        | queries | share |
|--------------|---------|-------|
| code ranking | 36      | 28.1  |
| retrieval    | 15      | 11.7  |
| no list      | 3       | 2.3   |

### By group

| group      | n  | list  | cand fill@9 | cand strict P@3 | shown strict P@3 | code gain | causes                                  |
|------------|----|-------|-------------|-----------------|------------------|-----------|-----------------------------------------|
| chat       | 17 | 94.1  | 78.4        | 70.6            | 68.6             | -2.0      | code ranking 4, retrieval 3, no list 1  |
| constraint | 12 | 100.0 | 88.9        | 55.6            | 52.8             | -2.8      | code ranking 8, retrieval 1             |
| implicit   | 18 | 100.0 | 64.8        | 44.4            | 48.1             | +3.7      | retrieval 6, code ranking 7             |
| need       | 81 | 97.5  | 91.8        | 81.1            | 82.3             | +1.2      | code ranking 17, no list 2, retrieval 5 |

Retriever-only numbers on the RAW query: results/<version>/retrieval_needs_<tag>_<split>.md. The API searches NLU's search_query with NLU's price filter, so the two differ by exactly the NLU step.
