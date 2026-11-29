## Conversations — test (40 conversations, 200 turns)

| metric                                     | value            |
|--------------------------------------------|------------------|
| conversations fully correct (task success) |  62.5% (25/40)   |
| turns correct                              |  81.5% (163/200) |
| answers with ungrounded money amounts      | 7                |
| answers written by code (no LLM call)      |  76.5%           |
| HTTP / server errors                       | 0                |

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 6             | 100.0% |
| browse     | 20            | 100.0% |
| code_reply | 40            | 100.0% |
| product    | 130           |  76.9% |
| products   | 10            |  80.0% |
| tools      | 200           |  88.5% |
| total      | 60            |  83.3% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 1980 | 12907 | 26057 |
| queue           | 0    | 0     | 0     |
| nlu             | 1525 | 2811  | 3463  |
| plan_and_search | 0    | 594   | 1167  |
| agent           | 51   | 10667 | 24292 |
