## Load test — limit-2

| users | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | GPU % | API CPU % |
|-------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|-------|-----------|
| 1     | 12    | 0.36    | 1467   | 7666   | 8653   | 0            | 0   | 0      | 100.0%        | 0       | 84    | 24        |
| 2     | 25    | 0.47    | 2365   | 14784  | 18950  | 0            | 0   | 0      | 92.0%         | 0       | 92    | 35        |
| 4     | 70    | 0.37    | 5466   | 17359  | 23487  | 6852         | 3   | 0      | 94.0%         | 1       | 94    | 23        |
| 8     | 140   | 0.46    | 7899   | 19442  | 22439  | 9529         | 29  | 0      | 86.5%         | 1       | 96    | 27        |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core.
