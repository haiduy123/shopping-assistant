## Conversations — test (60 conversations, 315 turns)

| metric                                     | value            | 95% CI       |
|--------------------------------------------|------------------|--------------|
| conversations fully correct (task success) |  48.3% (29/60)   | [36.2, 60.7] |
| turns correct                              |  76.5% (241/315) | [68.7, 83.9] |
| listed products of the asked type (P@3)    | 90.0%            |              |
| answers with ungrounded money amounts      | 10               |              |
| answers that look like NLU JSON            | 1                |              |
| answers written by code (no LLM call)      |  73.0%           |              |
| HTTP / server errors                       | 0                |              |

Task success CI: Wilson; turns CI: bootstrap over whole conversations (turns of one conversation depend on each other).

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 14            | 100.0% |
| browse     | 30            | 100.0% |
| code_reply | 60            |  98.3% |
| list_type  | 30            |  86.7% |
| product    | 210           |  75.2% |
| products   | 15            |  53.3% |
| tools      | 315           |  89.5% |
| total      | 90            |  87.8% |

### Latency per turn (ms)

| stage           | p50  | p95  | max   |
|-----------------|------|------|-------|
| total (client)  | 1293 | 5479 | 11024 |
| queue           | 0    | 0    | 0     |
| nlu             | 963  | 1460 | 1926  |
| plan_and_search | 0    | 461  | 580   |
| agent           | 51   | 4555 | 9215  |
