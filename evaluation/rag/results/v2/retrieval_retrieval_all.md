## Retrieval — all (221 queries: {'name': 80, 'typo': 72, 'type': 69})

| config        | name R@1 | name R@5 | name R@9 | name MRR | typo R@5 | typo R@9 | type P@3 | type P@5 | type P@9 | p50 ms | p95 ms |
|---------------|----------|----------|----------|----------|----------|----------|----------|----------|----------|--------|--------|
| dense         | 35.0     | 60.0     | 71.2     | 0.466    | 36.1     | 40.3     | 60.4     | 59.1     | 56.5     | 48     | 49     |
| sparse        | 96.2     | 97.5     | 98.8     | 0.968    | 41.7     | 47.2     | 81.6     | 82.0     | 78.1     | 334    | 415    |
| hybrid        | 63.7     | 97.5     | 98.8     | 0.806    | 48.6     | 55.6     | 75.8     | 71.0     | 68.8     | 357    | 415    |
| dense+rerank  | 76.2     | 80.0     | 80.0     | 0.781    | 56.9     | 56.9     | 69.1     | 68.1     | 64.4     | 89     | 109    |
| hybrid+rerank | 97.5     | 100.0    | 100.0    | 0.988    | 63.9     | 63.9     | 71.5     | 70.7     | 70.7     | 409    | 467    |

R = recall (%), MRR@10 in [0, 1], P@k = precision of the top k (%). The API uses hybrid+rerank and fetches 9 candidates when a product is named or a list is shown: name R@9 and type P@9 are what its code works with, type P@3 is the list the customer sees (before code re-ranking).
