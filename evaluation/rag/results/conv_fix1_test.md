## Conversations — test (40 conversations, 200 turns)

| metric                                     | value            |
|--------------------------------------------|------------------|
| conversations fully correct (task success) |  32.5% (13/40)   |
| turns correct                              |  62.5% (125/200) |
| answers with ungrounded money amounts      | 7                |
| answers written by code (no LLM call)      |  38.5%           |
| HTTP / server errors                       | 0                |

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 6             | 100.0% |
| browse     | 20            | 100.0% |
| code_reply | 40            | 100.0% |
| product    | 130           |  70.0% |
| products   | 10            |  50.0% |
| tools      | 200           |  72.5% |
| total      | 60            |  46.7% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 6917 | 18620 | 30784 |
| nlu             | 1470 | 2997  | 4729  |
| plan_and_search | 1298 | 2648  | 3295  |
| agent           | 4340 | 15711 | 28626 |
