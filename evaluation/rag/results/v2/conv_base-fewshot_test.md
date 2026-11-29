## Conversations — test (60 conversations, 315 turns)

| metric                                     | value            | 95% CI       |
|--------------------------------------------|------------------|--------------|
| conversations fully correct (task success) |  61.7% (37/60)   | [49.0, 72.9] |
| turns correct                              |  78.1% (246/315) | [69.5, 86.5] |
| listed products of the asked type (P@3)    | 93.3%            |              |
| answers with ungrounded money amounts      | 2                |              |
| answers that look like NLU JSON            | 0                |              |
| answers written by code (no LLM call)      |  77.1%           |              |
| HTTP / server errors                       | 0                |              |

Task success CI: Wilson; turns CI: bootstrap over whole conversations (turns of one conversation depend on each other).

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 14            | 100.0% |
| browse     | 30            | 100.0% |
| code_reply | 60            | 100.0% |
| list_type  | 30            |  90.0% |
| product    | 210           |  73.8% |
| products   | 15            |  53.3% |
| tools      | 315           |  89.8% |
| total      | 90            |  83.3% |

### Latency per turn (ms)

| stage           | p50  | p95  | max   |
|-----------------|------|------|-------|
| total (client)  | 1105 | 8556 | 13723 |
| queue           | 0    | 0    | 0     |
| nlu             | 848  | 1308 | 2089  |
| plan_and_search | 0    | 468  | 667   |
| agent           | 51   | 7564 | 12852 |
