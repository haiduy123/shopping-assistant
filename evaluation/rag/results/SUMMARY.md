# Evaluation summary (test split)

## NLU (model only -> with code checks)

| run      | model                      | history | n   | fully correct    | intents          | target           | invented slots   | p50 / p95 ms |
|----------|----------------------------|---------|-----|------------------|------------------|------------------|------------------|--------------|
| baseline | Qwen/Qwen2.5-1.5B-Instruct | on      | 252 |  73.0% ->  80.2% |  88.5% ->  89.3% |  89.7% ->  92.1% |   1.3% ->   0.1% | 1319 / 2488  |
| fix2     | Qwen/Qwen2.5-1.5B-Instruct | on      | 252 |  73.4% ->  80.2% |  88.5% ->  89.3% |  89.7% ->  93.3% |   1.2% ->   0.1% | 1863 / 3612  |

## Multi-turn conversations (end to end through the API)

| run      | conversations correct | turns correct | ungrounded answers | turn p50 / p95 ms |
|----------|-----------------------|---------------|--------------------|-------------------|
| baseline | 13/40                 |  58.0%        | 10                 | 4782 / 12226      |
| fix1     | 13/40                 |  62.5%        | 7                  | 6928 / 18941      |
| fix2     | 13/40                 |  69.0%        | 5                  | 1563 / 12419      |

## Retrieval (ablation)

| run        | config        | name R@5 | name MRR | typo R@5 | type P@5 | p50 / p95 ms |
|------------|---------------|----------|----------|----------|----------|--------------|
| baseline   | dense         | 65.0     | 0.478    | 32.9     | 59.1     | 44 / 46      |
| baseline   | sparse        | 98.8     | 0.981    | 38.4     | 82.0     | 317 / 400    |
| baseline   | hybrid        | 100.0    | 0.807    | 47.9     | 71.0     | 363 / 423    |
| baseline   | dense+rerank  | 81.2     | 0.812    | 63.0     | 68.1     | 705 / 1181   |
| baseline   | hybrid+rerank | 100.0    | 0.985    | 58.9     | 70.7     | 1034 / 1493  |
| embed-cuda | hybrid+rerank | 100.0    | 0.985    | 58.9     | 70.7     | 401 / 468    |

## Latency per stage (Prometheus histogram, ms)

| stage     | samples | p50  | p95   |
|-----------|---------|------|-------|
| agent     | 150     | 2600 | 13846 |
| nlu       | 150     | 1305 | 3167  |
| retrieval | 150     | 1200 | 3211  |
