## Load test — lora-think20

| users | think s | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | vLLM waiting max | KV cache max % | preemptions | API CPU % |
|-------|---------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|------------------|----------------|-------------|-----------|
| 16    | 20      | 168   | 0.40    | 3457   | 29694  | 41030  | 14           | 0   | 0      | 95.2%         | 0       | 10               | 100            | 1           | -         |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).
