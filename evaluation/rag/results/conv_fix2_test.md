## Conversations — test (40 conversations, 200 turns)

| metric                                     | value            |
|--------------------------------------------|------------------|
| conversations fully correct (task success) |  32.5% (13/40)   |
| turns correct                              |  69.0% (138/200) |
| answers with ungrounded money amounts      | 5                |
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
| tools      | 200           |  76.0% |
| total      | 60            |  53.3% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 1562 | 12349 | 53443 |
| nlu             | 1265 | 2387  | 40436 |
| plan_and_search | 0    | 610   | 1034  |
| agent           | 53   | 8898  | 25011 |
