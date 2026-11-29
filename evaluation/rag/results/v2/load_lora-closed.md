## Load test — lora-closed

| users | think s | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | vLLM waiting max | KV cache max % | preemptions | API CPU % |
|-------|---------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|------------------|----------------|-------------|-----------|
| 1     | 0       | 12    | 0.29    | 1572   | 11065  | 12527  | 0            | 0   | 0      | 100.0%        | 0       | 0                | 22             | 0           | -         |
| 4     | 0       | 42    | 0.47    | 3371   | 20885  | 30820  | 1            | 0   | 0      | 95.2%         | 0       | 0                | 57             | 0           | -         |
| 8     | 0       | 84    | 0.70    | 4175   | 26609  | 31043  | 3            | 0   | 0      | 95.2%         | 0       | 3                | 84             | 0           | -         |
| 16    | 0       | 168   | 0.90    | 5383   | 40663  | 52068  | 9            | 0   | 0      | 95.2%         | 0       | 10               | 100            | 10          | -         |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).
