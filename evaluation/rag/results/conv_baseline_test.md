## Conversations — test (40 conversations, 200 turns)

| metric                                     | value            |
|--------------------------------------------|------------------|
| conversations fully correct (task success) |  32.5% (13/40)   |
| turns correct                              |  58.0% (116/200) |
| answers with ungrounded money amounts      | 10               |
| answers written by code (no LLM call)      |  42.0%           |
| HTTP / server errors                       | 0                |

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 6             | 100.0% |
| browse     | 20            | 100.0% |
| code_reply | 40            | 100.0% |
| product    | 130           |  65.4% |
| products   | 10            |   0.0% |
| tools      | 200           |  72.5% |
| total      | 60            |  46.7% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 4775 | 11894 | 21253 |
| nlu             | 1135 | 2026  | 8937  |
| plan_and_search | 1290 | 2689  | 3523  |
| agent           | 2038 | 8290  | 19616 |
