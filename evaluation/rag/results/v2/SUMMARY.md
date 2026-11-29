# Evaluation summary — dataset v2, test split

## NLU (model only -> with code checks)

| run               | model                          | few-shot | n   | fully correct    | 95% CI (+code) | target           | invented slots   | p50 / p95 ms      | code         | data         |
|-------------------|--------------------------------|----------|-----|------------------|----------------|------------------|------------------|-------------------|--------------|--------------|
| 3b-fewshot-ood    | Qwen/Qwen2.5-3B-Instruct-AWQ   | yes      | 150 |  74.0% ->  74.0% | [66.4, 80.4]   |  94.0% ->  87.3% |   1.3% ->   0.5% | 868 / 1256 (c=1)  | a8ce7a822182 | 6e86ad282448 |
| 3b-fewshot        | Qwen/Qwen2.5-3B-Instruct-AWQ   | yes      | 252 |  75.0% ->  85.7% | [80.9, 89.5]   |  94.8% ->  94.8% |   1.4% ->   0.0% | 881 / 1217 (c=1)  | a8ce7a822182 | 6e86ad282448 |
| base-fewshot-ood  | Qwen/Qwen2.5-1.5B-Instruct     | yes      | 150 |  70.7% ->  73.3% | [65.7, 79.8]   |  84.0% ->  84.0% |   0.7% ->   0.5% | 719 / 1075 (c=1)  | a8ce7a822182 | 6e86ad282448 |
| base-fewshot      | Qwen/Qwen2.5-1.5B-Instruct     | yes      | 252 |  72.6% ->  82.9% | [77.8, 87.1]   |  89.7% ->  93.3% |   1.2% ->   0.1% | 733 / 1031 (c=1)  | a8ce7a822182 | 6e86ad282448 |
| lora-ood          | nlu-lora                       | no       | 150 |  91.3% ->  87.3% | [81.1, 91.7]   |  94.7% ->  93.3% |   0.3% ->   0.4% | 979 / 1311 (c=1)  | a8ce7a822182 | 6e86ad282448 |
| lora              | nlu-lora                       | no       | 252 |  96.4% ->  98.8% | [96.6, 99.6]   |  96.4% ->  98.8% |   0.2% ->   0.2% | 1030 / 1379 (c=1) | a8ce7a822182 | 6e86ad282448 |
| merged            | qwen-nlu-merged                | no       | 252 |  96.4% ->  98.8% | [96.6, 99.6]   |  96.4% ->  98.8% |   0.2% ->   0.2% | 453 / 607 (c=1)   | a8ce7a822182 | 6e86ad282448 |
| q-awq-fewshot-ood | Qwen/Qwen2.5-1.5B-Instruct-AWQ | yes      | 150 |  54.7% ->  64.0% | [56.1, 71.2]   |  70.0% ->  76.7% |   2.1% ->   1.3% | 670 / 985 (c=1)   | a8ce7a822182 | 6e86ad282448 |
| q-awq-fewshot     | Qwen/Qwen2.5-1.5B-Instruct-AWQ | yes      | 252 |  63.9% ->  80.2% | [74.8, 84.6]   |  80.6% ->  86.9% |   2.7% ->   0.9% | 674 / 904 (c=1)   | a8ce7a822182 | 6e86ad282448 |

## Multi-turn conversations (end to end through the API)

| run           | conversations correct [95% CI] | turns correct [95% CI] | list P@3 | by code | ungrounded / JSON-like | turn p50 / p95 ms | retrieval | code         | data         |
|---------------|--------------------------------|------------------------|----------|---------|------------------------|-------------------|-----------|--------------|--------------|
| 3b-fewshot    | 29/60 [36.2, 60.7]             |  76.5% [68.7, 83.9]    | 90%      |  73.0%  | 10 / 1                 | 1293 / 5503       | hybrid+rr | a8ce7a822182 | 6e86ad282448 |
| base-fewshot  | 37/60 [49.0, 72.9]             |  78.1% [69.5, 86.5]    | 93%      |  77.1%  | 2 / 0                  | 1105 / 8619       | hybrid+rr | a8ce7a822182 | 6e86ad282448 |
| lora          | 52/60 [75.8, 93.1]             |  94.9% [91.4, 98.1]    | 96%      |  64.1%  | 4 / 0                  | 1443 / 11874      | hybrid+rr | a8ce7a822182 | 6e86ad282448 |
| merged        | 52/60 [75.8, 93.1]             |  94.9% [91.4, 98.1]    | 96%      |  64.1%  | 2 / 86                 | 836 / 8579        | hybrid+rr | a8ce7a822182 | 6e86ad282448 |
| q-awq-fewshot | 15/60 [15.8, 37.2]             |  59.4% [50.6, 68.1]    | 74%      |  80.0%  | 4 / 0                  | 964 / 4261        | hybrid+rr | a8ce7a822182 | 6e86ad282448 |

## Retrieval (ablation, component level)

| run       | config        | name R@1 | name R@9 | name MRR | typo R@9 | type P@3 | type P@9 | p50 / p95 ms | code         | data         |
|-----------|---------------|----------|----------|----------|----------|----------|----------|--------------|--------------|--------------|
| lora      | dense         | 35.0     | 71.2     | 0.466    | 40.3     | 60.4     | 56.5     | 48 / 48      | e8fc01c53cc4 | 6e86ad282448 |
| lora      | sparse        | 96.2     | 98.8     | 0.968    | 47.2     | 81.6     | 78.1     | 303 / 362    | e8fc01c53cc4 | 6e86ad282448 |
| lora      | hybrid        | 63.7     | 98.8     | 0.806    | 55.6     | 75.8     | 68.8     | 364 / 423    | e8fc01c53cc4 | 6e86ad282448 |
| lora      | dense+rerank  | 76.2     | 80.0     | 0.781    | 56.9     | 69.1     | 64.4     | 89 / 109     | e8fc01c53cc4 | 6e86ad282448 |
| lora      | hybrid+rerank | 97.5     | 100.0    | 0.988    | 63.9     | 71.5     | 70.7     | 417 / 474    | e8fc01c53cc4 | 6e86ad282448 |
| retrieval | dense         | 35.0     | 71.2     | 0.466    | 40.3     | 60.4     | 56.5     | 48 / 49      | 9033b0fe055b | 6e86ad282448 |
| retrieval | sparse        | 96.2     | 98.8     | 0.968    | 47.2     | 81.6     | 78.1     | 334 / 415    | 9033b0fe055b | 6e86ad282448 |
| retrieval | hybrid        | 63.7     | 98.8     | 0.806    | 55.6     | 75.8     | 68.8     | 357 / 415    | 9033b0fe055b | 6e86ad282448 |
| retrieval | dense+rerank  | 76.2     | 80.0     | 0.781    | 56.9     | 69.1     | 64.4     | 89 / 109     | 9033b0fe055b | 6e86ad282448 |
| retrieval | hybrid+rerank | 97.5     | 100.0    | 0.988    | 63.9     | 71.5     | 70.7     | 409 / 467    | 9033b0fe055b | 6e86ad282448 |

## Retrieval, need-based queries (graded labels)

| run  | config        | price filter | nDCG@10 | P@3  | strict P@3 | Hit@3 | in budget@3 | nDCG by group                                         | type-random strict P@3 | p50 / p95 ms | needs file   | code         | data         |
|------|---------------|--------------|---------|------|------------|-------|-------------|-------------------------------------------------------|------------------------|--------------|--------------|--------------|--------------|
| lora | dense         | on           | 0.702   | 87.8 | 65.4       | 87.5  | 100.0       | chat 0.647 constraint 0.683 implicit 0.531 need 0.754 | 35.2                   | 48 / 281     | 983215a2f6f9 | e8fc01c53cc4 | 6e86ad282448 |
| lora | sparse        | on           | 0.759   | 84.6 | 77.3       | 93.0  | 100.0       | chat 0.743 constraint 0.814 implicit 0.489 need 0.814 | 35.2                   | 364 / 564    | 983215a2f6f9 | e8fc01c53cc4 | 6e86ad282448 |
| lora | hybrid        | on           | 0.762   | 88.0 | 73.4       | 92.2  | 100.0       | chat 0.735 constraint 0.754 implicit 0.535 need 0.820 | 35.2                   | 430 / 845    | 983215a2f6f9 | e8fc01c53cc4 | 6e86ad282448 |
| lora | dense+rerank  | on           | 0.796   | 88.3 | 81.0       | 95.3  | 100.0       | chat 0.764 constraint 0.772 implicit 0.620 need 0.845 | 35.2                   | 92 / 321     | 983215a2f6f9 | e8fc01c53cc4 | 6e86ad282448 |
| lora | hybrid+rerank | on           | 0.811   | 88.3 | 81.8       | 95.3  | 100.0       | chat 0.788 constraint 0.777 implicit 0.602 need 0.867 | 35.2                   | 480 / 896    | 983215a2f6f9 | e8fc01c53cc4 | 6e86ad282448 |
| lora | hybrid+rerank | OFF          | 0.762   | 82.0 | 76.3       | 92.2  | 45.8        | chat 0.763 constraint 0.343 implicit 0.566 need 0.867 | 35.2                   | 468 / 509    | 983215a2f6f9 | e8fc01c53cc4 | 6e86ad282448 |

## Need-based queries end to end (API: NLU -> 9 candidates -> 3 shown)

| run           | retrieval     | list | price read | cand fill@9 | cand strict P@3 | code gain | shown P@3 | shown strict P@3 | Hit@3 | in budget@3 | lost by                                  | needs file   | code         | data         |
|---------------|---------------|------|------------|-------------|-----------------|-----------|-----------|------------------|-------|-------------|------------------------------------------|--------------|--------------|--------------|
| 3b-fewshot    | hybrid+rerank | 85.9 | 87.5       | 79.7        | 67.7            | +2.6      | 76.6      | 70.3             | 81.2  | 93.8        | code ranking 29, retrieval 7, no list 18 | 983215a2f6f9 | a8ce7a822182 | 6e86ad282448 |
| base-fewshot  | hybrid+rerank | 77.3 | 68.8       | 70.8        | 58.1            | +2.3      | 69.8      | 60.4             | 70.3  | 89.6        | code ranking 29, retrieval 6, no list 29 | 983215a2f6f9 | a8ce7a822182 | 6e86ad282448 |
| lora          | hybrid+rerank | 97.7 | 68.8       | 85.9        | 72.1            | +0.8      | 84.4      | 72.9             | 86.7  | 79.2        | code ranking 36, retrieval 15, no list 3 | 983215a2f6f9 | a8ce7a822182 | 6e86ad282448 |
| merged        | hybrid+rerank | 97.7 | 75.0       | 86.5        | 72.4            | +0.8      | 84.9      | 73.2             | 86.7  | 83.3        | code ranking 37, retrieval 14, no list 3 | 983215a2f6f9 | a8ce7a822182 | 6e86ad282448 |
| q-awq-fewshot | hybrid+rerank | 71.9 | 81.2       | 64.6        | 52.6            | +0.8      | 65.9      | 53.4             | 61.7  | 89.6        | no list 36, code ranking 27, retrieval 7 | 983215a2f6f9 | a8ce7a822182 | 6e86ad282448 |

## GPU memory

| config        | quant | weights GiB | KV tokens | max conc. | vLLM GiB | API GiB | idle used GiB | burst peak GiB | burst KV % | preempt. | code         | data         |
|---------------|-------|-------------|-----------|-----------|----------|---------|---------------|----------------|------------|----------|--------------|--------------|
| 3b-fewshot    | awq   | 1.95        | 34,384    | 8.4       | 3.61     | 0.57    | 4.34          | 6.75           | 8          | 0        | a8ce7a822182 | 6e86ad282448 |
| base-fewshot  | None  | 2.89        | 9,344     | 2.3       | 3.55     | 0.57    | 4.29          | 6.32           | 26         | 0        | a8ce7a822182 | 6e86ad282448 |
| lora          | None  | 2.92        | 8,032     | 2.0       | 3.66     | 0.57    | 4.39          | 7.19           | 16         | 0        | a8ce7a822182 | 6e86ad282448 |
| merged        | None  | 2.89        | 9,344     | 2.3       | 3.58     | 0.57    | 4.31          | 7.16           | 14         | 0        | a8ce7a822182 | 6e86ad282448 |
| q-awq-fewshot | awq   | 1.10        | 76,224    | 18.6      | 3.72     | 0.57    | 4.45          | 6.72           | 4          | 0        | a8ce7a822182 | 6e86ad282448 |

## LLM speed (bench_llm.py)

| run           | NLU model                      | answer model                   | NLU p50 / p95 ms | answer TTFT ms | decode tok/s | answer p50 / p95 ms | code         | data         |
|---------------|--------------------------------|--------------------------------|------------------|----------------|--------------|---------------------|--------------|--------------|
| 3b-fewshot    | Qwen/Qwen2.5-3B-Instruct-AWQ   | Qwen/Qwen2.5-3B-Instruct-AWQ   | 998 / 1493       | 148            | 53           | 1183 / 4340         | a8ce7a822182 | 6e86ad282448 |
| base-fewshot  | Qwen/Qwen2.5-1.5B-Instruct     | Qwen/Qwen2.5-1.5B-Instruct     | 770 / 1120       | 85             | 54           | 1584 / 2722         | a8ce7a822182 | 6e86ad282448 |
| lora          | nlu-lora                       | Qwen/Qwen2.5-1.5B-Instruct     | 1153 / 1573      | 106            | 42           | 1946 / 3856         | a8ce7a822182 | 6e86ad282448 |
| merged        | qwen-nlu-merged                | qwen-nlu-merged                | 502 / 690        | 104            | 45           | 1799 / 5147         | a8ce7a822182 | 6e86ad282448 |
| q-awq-fewshot | Qwen/Qwen2.5-1.5B-Instruct-AWQ | Qwen/Qwen2.5-1.5B-Instruct-AWQ | 679 / 867        | 93             | 65           | 1564 / 3072         | a8ce7a822182 | 6e86ad282448 |

## Load test — lora-closed

| users | think s | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | vLLM waiting max | KV cache max % | preemptions | API CPU % |
|-------|---------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|------------------|----------------|-------------|-----------|
| 1     | 0       | 12    | 0.29    | 1572   | 11065  | 12527  | 0            | 0   | 0      | 100.0%        | 0       | 0                | 22             | 0           | -         |
| 4     | 0       | 42    | 0.47    | 3371   | 20885  | 30820  | 1            | 0   | 0      | 95.2%         | 0       | 0                | 57             | 0           | -         |
| 8     | 0       | 84    | 0.70    | 4175   | 26609  | 31043  | 3            | 0   | 0      | 95.2%         | 0       | 3                | 84             | 0           | -         |
| 16    | 0       | 168   | 0.90    | 5383   | 40663  | 52068  | 9            | 0   | 0      | 95.2%         | 0       | 10               | 100            | 10          | -         |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).


## Load test — lora-think20

| users | think s | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | vLLM waiting max | KV cache max % | preemptions | API CPU % |
|-------|---------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|------------------|----------------|-------------|-----------|
| 16    | 20      | 168   | 0.40    | 3457   | 29694  | 41030  | 14           | 0   | 0      | 95.2%         | 0       | 10               | 100            | 1           | -         |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).


## Load test — merged-closed

| users | think s | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | vLLM waiting max | KV cache max % | preemptions | API CPU % |
|-------|---------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|------------------|----------------|-------------|-----------|
| 1     | 0       | 12    | 0.55    | 905    | 4382   | 5029   | 0            | 0   | 0      | 100.0%        | 0       | 0                | 18             | 0           | -         |
| 4     | 0       | 42    | 0.73    | 2670   | 10615  | 18495  | 2            | 0   | 0      | 95.2%         | 0       | 0                | 40             | 0           | -         |
| 8     | 0       | 84    | 0.88    | 3769   | 23209  | 32774  | 6            | 0   | 0      | 95.2%         | 0       | 3                | 78             | 0           | -         |
| 16    | 0       | 168   | 1.42    | 5239   | 24902  | 40016  | 1108         | 0   | 0      | 95.2%         | 0       | 9                | 99             | 2           | -         |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).


## Load test — merged-think20

| users | think s | turns | turns/s | p50 ms | p95 ms | max ms | queue p95 ms | 503 | errors | turns correct | unclear | vLLM waiting max | KV cache max % | preemptions | API CPU % |
|-------|---------|-------|---------|--------|--------|--------|--------------|-----|--------|---------------|---------|------------------|----------------|-------------|-----------|
| 16    | 20      | 168   | 0.52    | 2216   | 20540  | 33064  | 15           | 0   | 0      | 95.2%         | 0       | 11               | 96             | 0           | -         |

Latency = answered turns only, as the client sees it (waiting for a slot included). API CPU 100% = one full core. 'unclear' = NLU fell back (timeout under load) although HTTP was 200. Little's law: mean latency ~= users / throughput (with think time: users / throughput - think).

