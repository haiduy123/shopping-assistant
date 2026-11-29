## GPU memory — lora

|                                                       | value                         |
|-------------------------------------------------------|-------------------------------|
| GPU                                                   | NVIDIA GeForce RTX 2080 SUPER |
| total GiB                                             | 8.00                          |
| used at idle GiB (all processes)                      | 4.39                          |
| free at idle GiB                                      | 3.61                          |
| vLLM process GiB (fixed by --gpu-memory-utilization)  | 3.66                          |
| API process GiB (embedding + reranker + CUDA context) | 0.57                          |
| model weights GiB (vLLM log)                          | 2.92                          |
| KV cache GiB (vLLM log)                               | 0.21                          |
| KV cache tokens                                       | 8,032                         |
| max concurrent requests at max-model-len (vLLM log)   | 2.0                           |
| quantization / KV dtype                               | None / auto                   |
| burst: 16 queries at once, ok                         | 16/16 in 19.2 s               |
| burst: peak used GiB (all processes)                  | 7.19                          |
| burst: peak API process GiB                           | 3.34                          |
| burst: peak KV-cache usage %                          | 16                            |
| burst: preemptions (KV full)                          | 0                             |
