## GPU memory — base-fewshot

|                                                       | value                         |
|-------------------------------------------------------|-------------------------------|
| GPU                                                   | NVIDIA GeForce RTX 2080 SUPER |
| total GiB                                             | 8.00                          |
| used at idle GiB (all processes)                      | 4.29                          |
| free at idle GiB                                      | 3.71                          |
| vLLM process GiB (fixed by --gpu-memory-utilization)  | 3.55                          |
| API process GiB (embedding + reranker + CUDA context) | 0.57                          |
| model weights GiB (vLLM log)                          | 2.89                          |
| KV cache GiB (vLLM log)                               | 0.25                          |
| KV cache tokens                                       | 9,344                         |
| max concurrent requests at max-model-len (vLLM log)   | 2.3                           |
| quantization / KV dtype                               | None / auto                   |
| burst: 16 queries at once, ok                         | 16/16 in 16.9 s               |
| burst: peak used GiB (all processes)                  | 6.32                          |
| burst: peak API process GiB                           | 2.60                          |
| burst: peak KV-cache usage %                          | 26                            |
| burst: preemptions (KV full)                          | 0                             |
