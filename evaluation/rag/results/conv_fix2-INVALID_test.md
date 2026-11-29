## Conversations — test (40 conversations, 200 turns)

| metric                                     | value           |
|--------------------------------------------|-----------------|
| conversations fully correct (task success) |   0.0% (0/40)   |
| turns correct                              |  15.0% (30/200) |
| answers with ungrounded money amounts      | 0               |
| answers written by code (no LLM call)      |  37.5%          |
| HTTP / server errors                       | 125             |

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 6             | 100.0% |
| code_reply | 20            | 100.0% |
| http       | 125           |   0.0% |
| product    | 45            |  44.4% |
| tools      | 75            |  58.7% |
| total      | 12            |  16.7% |

### Latency per turn (ms)

| stage           | p50  | p95  | max  |
|-----------------|------|------|------|
| total (client)  | 1353 | 1706 | 2158 |
| nlu             | 447  | 618  | 691  |
| plan_and_search | 0    | 525  | 916  |
| agent           | 17   | 82   | 104  |
