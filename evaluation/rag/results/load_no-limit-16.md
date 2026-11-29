## Load test — no-limit-16

| users | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | GPU % | API CPU % |
|-------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|-------|-----------|
| 8     | 70    | 0.57    | 4419   | 22733  | 25960  | 0            | 0   | 0      | 97.1%         | 1       | 93    | 31        |
| 16    | 140   | 0.93    | 4919   | 25312  | 38686  | 0            | 0   | 0      | 97.1%         | 2       | 94    | 50        |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core.
