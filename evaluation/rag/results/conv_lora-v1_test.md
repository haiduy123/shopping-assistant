## Conversations — test (40 conversations, 200 turns)

| metric                                     | value            |
|--------------------------------------------|------------------|
| conversations fully correct (task success) |  85.0% (34/40)   |
| turns correct                              |  94.5% (189/200) |
| answers with ungrounded money amounts      | 9                |
| answers written by code (no LLM call)      |  67.0%           |
| HTTP / server errors                       | 0                |

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 6             | 100.0% |
| browse     | 20            | 100.0% |
| code_reply | 40            | 100.0% |
| product    | 130           |  93.1% |
| products   | 10            | 100.0% |
| tools      | 200           |  96.5% |
| total      | 60            | 100.0% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 2628 | 15083 | 25868 |
| queue           | 0    | 0     | 2     |
| nlu             | 1764 | 3144  | 3605  |
| plan_and_search | 0    | 539   | 1426  |
| agent           | 51   | 12957 | 24965 |
