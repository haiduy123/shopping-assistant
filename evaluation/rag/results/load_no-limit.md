## Load test — no-limit

| users | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | GPU % | API CPU % |
|-------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|-------|-----------|
| 1     | 12    | 0.40    | 1122   | 6960   | 9640   | 0            | 0   | 0      | 100.0%        | 0       | 55    | 26        |
| 2     | 25    | 0.72    | 1649   | 7328   | 11103  | 0            | 0   | 0      | 92.0%         | 0       | 84    | 54        |
| 4     | 70    | 0.52    | 2456   | 14226  | 21362  | 0            | 0   | 0      | 97.1%         | 1       | 93    | 31        |
| 8     | 140   | 0.70    | 3704   | 18651  | 28593  | 0            | 0   | 0      | 97.1%         | 2       | 96    | 40        |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core.
