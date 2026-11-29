## Retrieval — all (222 queries: {'name': 80, 'typo': 73, 'type': 69})

| config        | name R@1 | name R@5 | name MRR | typo R@1 | typo R@5 | type P@5 | p50 ms | p95 ms |
|---------------|----------|----------|----------|----------|----------|----------|--------|--------|
| hybrid+rerank | 97.5     | 100.0    | 0.985    | 56.2     | 58.9     | 70.7     | 401    | 468    |

R = recall (%), MRR@10 in [0, 1], P@5 = precision of the top 5 (%). The API uses hybrid+rerank.
