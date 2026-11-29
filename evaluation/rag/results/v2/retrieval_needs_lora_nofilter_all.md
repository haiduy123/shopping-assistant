## Retrieval, need-based set — all (128 queries; groups {'chat': 17, 'constraint': 12, 'implicit': 18, 'need': 81}; price filter OFF)

| config        | nDCG@10 | P@3  | strict P@3 | Hit@3 | strict P@9 | fill@9 | in budget@3 | p50 ms | p95 ms |
|---------------|---------|------|------------|-------|------------|--------|-------------|--------|--------|
| hybrid+rerank | 0.762   | 82.0 | 76.3       | 92.2  | 66.3       | 92.7   | 45.8        | 468    | 509    |

type-random baseline (3 random products of the right type): strict P@3 = 35.2


### nDCG@10 / strict P@3 by group

| config        | chat (n=17)  | constraint (n=12) | implicit (n=18) | need (n=81)  |
|---------------|--------------|-------------------|-----------------|--------------|
| hybrid+rerank | 0.763 / 72.5 | 0.343 / 33.3      | 0.566 / 53.7    | 0.867 / 88.5 |

### nDCG@10 vs hybrid+rerank (paired bootstrap over queries)

| config | delta | 95% CI | significant |
|--------|-------|--------|-------------|

Grades: 2 = right type and the listing states every requirement, 1 = right type only, 0 = other. Labels are rule-based from title + features (one author) and hand-reviewed on a sample.
