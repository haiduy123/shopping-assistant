## Retrieval, need-based set — all (128 queries; groups {'chat': 17, 'constraint': 12, 'implicit': 18, 'need': 81}; price filter on)

| config        | nDCG@10 | P@3  | strict P@3 | Hit@3 | strict P@9 | fill@9 | in budget@3 | p50 ms | p95 ms |
|---------------|---------|------|------------|-------|------------|--------|-------------|--------|--------|
| dense         | 0.702   | 87.8 | 65.4       | 87.5  | 54.6       | 87.5   | 100.0       | 48     | 281    |
| sparse        | 0.759   | 84.6 | 77.3       | 93.0  | 66.1       | 94.5   | 100.0       | 364    | 564    |
| hybrid        | 0.762   | 88.0 | 73.4       | 92.2  | 63.4       | 94.5   | 100.0       | 430    | 845    |
| dense+rerank  | 0.796   | 88.3 | 81.0       | 95.3  | 66.8       | 93.5   | 100.0       | 92     | 321    |
| hybrid+rerank | 0.811   | 88.3 | 81.8       | 95.3  | 70.7       | 95.3   | 100.0       | 480    | 896    |

type-random baseline (3 random products of the right type): strict P@3 = 35.2


### nDCG@10 / strict P@3 by group

| config        | chat (n=17)  | constraint (n=12) | implicit (n=18) | need (n=81)  |
|---------------|--------------|-------------------|-----------------|--------------|
| dense         | 0.647 / 56.9 | 0.683 / 58.3      | 0.531 / 50.0    | 0.754 / 71.6 |
| sparse        | 0.743 / 70.6 | 0.814 / 75.0      | 0.489 / 48.1    | 0.814 / 85.6 |
| hybrid        | 0.735 / 64.7 | 0.754 / 72.2      | 0.535 / 50.0    | 0.820 / 80.7 |
| dense+rerank  | 0.764 / 78.4 | 0.772 / 75.0      | 0.620 / 63.0    | 0.845 / 86.4 |
| hybrid+rerank | 0.788 / 76.5 | 0.777 / 77.8      | 0.602 / 59.3    | 0.867 / 88.5 |

### nDCG@10 vs hybrid+rerank (paired bootstrap over queries)

| config       | delta  | 95% CI           | significant |
|--------------|--------|------------------|-------------|
| dense        | -0.109 | [-0.136, -0.082] | yes         |
| sparse       | -0.052 | [-0.074, -0.031] | yes         |
| hybrid       | -0.048 | [-0.067, -0.030] | yes         |
| dense+rerank | -0.015 | [-0.033, +0.002] | no          |

Grades: 2 = right type and the listing states every requirement, 1 = right type only, 0 = other. Labels are rule-based from title + features (one author) and hand-reviewed on a sample.
