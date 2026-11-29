## Retrieval — all (222 queries: {'name': 80, 'typo': 73, 'type': 69})

| config        | name R@1 | name R@5 | name MRR | typo R@1 | typo R@5 | type P@5 | p50 ms | p95 ms |
|---------------|----------|----------|----------|----------|----------|----------|--------|--------|
| dense         | 35.0     | 65.0     | 0.478    | 19.2     | 32.9     | 59.1     | 44     | 46     |
| sparse        | 97.5     | 98.8     | 0.981    | 27.4     | 38.4     | 82.0     | 317    | 400    |
| hybrid        | 62.5     | 100.0    | 0.807    | 26.0     | 47.9     | 71.0     | 363    | 423    |
| dense+rerank  | 81.2     | 81.2     | 0.812    | 58.9     | 63.0     | 68.1     | 705    | 1181   |
| hybrid+rerank | 97.5     | 100.0    | 0.985    | 56.2     | 58.9     | 70.7     | 1034   | 1493   |

R = recall (%), MRR@10 in [0, 1], P@5 = precision of the top 5 (%). The API uses hybrid+rerank.
