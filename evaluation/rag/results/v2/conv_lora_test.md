## Conversations — test (60 conversations, 315 turns)

| metric                                     | value            | 95% CI       |
|--------------------------------------------|------------------|--------------|
| conversations fully correct (task success) |  86.7% (52/60)   | [75.8, 93.1] |
| turns correct                              |  94.9% (299/315) | [91.4, 98.1] |
| listed products of the asked type (P@3)    | 95.6%            |              |
| answers with ungrounded money amounts      | 4                |              |
| answers that look like NLU JSON            | 0                |              |
| answers written by code (no LLM call)      |  64.1%           |              |
| HTTP / server errors                       | 0                |              |

Task success CI: Wilson; turns CI: bootstrap over whole conversations (turns of one conversation depend on each other).

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 14            | 100.0% |
| browse     | 30            | 100.0% |
| code_reply | 60            | 100.0% |
| list_type  | 30            |  93.3% |
| product    | 210           |  93.3% |
| products   | 15            | 100.0% |
| tools      | 315           |  97.8% |
| total      | 90            |  97.8% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 1443 | 11848 | 20615 |
| queue           | 0    | 0     | 0     |
| nlu             | 1099 | 1616  | 1707  |
| plan_and_search | 0    | 462   | 502   |
| agent           | 51   | 10422 | 19729 |
