## Load test — merged-think20

| users | think s | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | vLLM waiting max | KV cache max % | preemptions | API CPU % |
|-------|---------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|------------------|----------------|-------------|-----------|
| 16    | 20      | 168   | 0.52    | 2216   | 20540  | 33064  | 15           | 0   | 0      | 95.2%         | 0       | 11               | 96             | 0           | -         |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).
