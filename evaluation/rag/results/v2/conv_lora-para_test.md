## Conversations — test (60 conversations, 315 turns)

| metric                                     | value            | 95% CI       |
|--------------------------------------------|------------------|--------------|
| conversations fully correct (task success) |  80.0% (48/60)   | [68.2, 88.2] |
| turns correct                              |  94.0% (296/315) | [90.5, 97.2] |
| listed products of the asked type (P@3)    | 96.7%            |              |
| answers with ungrounded money amounts      | 6                |              |
| answers that look like NLU JSON            | 0                |              |
| answers written by code (no LLM call)      |  67.0%           |              |
| HTTP / server errors                       | 0                |              |

Task success CI: Wilson; turns CI: bootstrap over whole conversations (turns of one conversation depend on each other).

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 14            | 100.0% |
| browse     | 30            | 100.0% |
| code_reply | 60            | 100.0% |
| list_type  | 30            |  96.7% |
| product    | 210           |  92.4% |
| products   | 15            |  93.3% |
| tools      | 315           |  97.8% |
| total      | 90            |  96.7% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 2685 | 17819 | 29213 |
| queue           | 0    | 0     | 0     |
| nlu             | 1867 | 3151  | 4288  |
| plan_and_search | 0    | 543   | 1295  |
| agent           | 51   | 16016 | 27986 |
