## Conversations — test (60 conversations, 315 turns)

| metric                                     | value            | 95% CI       |
|--------------------------------------------|------------------|--------------|
| conversations fully correct (task success) |  25.0% (15/60)   | [15.8, 37.2] |
| turns correct                              |  59.4% (187/315) | [50.6, 68.1] |
| listed products of the asked type (P@3)    | 74.4%            |              |
| answers with ungrounded money amounts      | 4                |              |
| answers that look like NLU JSON            | 0                |              |
| answers written by code (no LLM call)      |  80.0%           |              |
| HTTP / server errors                       | 0                |              |

Task success CI: Wilson; turns CI: bootstrap over whole conversations (turns of one conversation depend on each other).

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 14            | 100.0% |
| browse     | 30            | 100.0% |
| code_reply | 60            | 100.0% |
| list_type  | 30            |  66.7% |
| product    | 210           |  51.4% |
| products   | 15            |  46.7% |
| tools      | 315           |  81.6% |
| total      | 90            |  73.3% |

### Latency per turn (ms)

| stage           | p50 | p95  | max  |
|-----------------|-----|------|------|
| total (client)  | 964 | 4197 | 6592 |
| queue           | 0   | 0    | 0    |
| nlu             | 751 | 1030 | 1332 |
| plan_and_search | 0   | 512  | 654  |
| agent           | 51  | 3035 | 5289 |
