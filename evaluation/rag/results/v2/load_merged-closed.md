## Load test — merged-closed

| users | think s | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | vLLM waiting max | KV cache max % | preemptions | API CPU % |
|-------|---------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|------------------|----------------|-------------|-----------|
| 1     | 0       | 12    | 0.55    | 905    | 4382   | 5029   | 0            | 0   | 0      | 100.0%        | 0       | 0                | 18             | 0           | -         |
| 4     | 0       | 42    | 0.73    | 2670   | 10615  | 18495  | 2            | 0   | 0      | 95.2%         | 0       | 0                | 40             | 0           | -         |
| 8     | 0       | 84    | 0.88    | 3769   | 23209  | 32774  | 6            | 0   | 0      | 95.2%         | 0       | 3                | 78             | 0           | -         |
| 16    | 0       | 168   | 1.42    | 5239   | 24902  | 40016  | 1108         | 0   | 0      | 95.2%         | 0       | 9                | 99             | 2           | -         |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).
