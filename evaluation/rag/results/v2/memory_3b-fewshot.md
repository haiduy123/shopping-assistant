## GPU memory — 3b-fewshot

|                                                       | value                         |
|-------------------------------------------------------|-------------------------------|
| GPU                                                   | NVIDIA GeForce RTX 2080 SUPER |
| total GiB                                             | 8.00                          |
| used at idle GiB (all processes)                      | 4.34                          |
| free at idle GiB                                      | 3.66                          |
| vLLM process GiB (fixed by --gpu-memory-utilization)  | 3.61                          |
| API process GiB (embedding + reranker + CUDA context) | 0.57                          |
| model weights GiB (vLLM log)                          | 1.95                          |
| KV cache GiB (vLLM log)                               | 1.18                          |
| KV cache tokens                                       | 34,384                        |
| max concurrent requests at max-model-len (vLLM log)   | 8.4                           |
| quantization / KV dtype                               | awq / auto                    |
| burst: 16 queries at once, ok                         | 16/16 in 21.0 s               |
| burst: peak used GiB (all processes)                  | 6.75                          |
| burst: peak API process GiB                           | 3.08                          |
| burst: peak KV-cache usage %                          | 8                             |
| burst: preemptions (KV full)                          | 0                             |
