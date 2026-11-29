## GPU memory — q-awq-fewshot

|                                                       | value                         |
|-------------------------------------------------------|-------------------------------|
| GPU                                                   | NVIDIA GeForce RTX 2080 SUPER |
| total GiB                                             | 8.00                          |
| used at idle GiB (all processes)                      | 4.45                          |
| free at idle GiB                                      | 3.55                          |
| vLLM process GiB (fixed by --gpu-memory-utilization)  | 3.72                          |
| API process GiB (embedding + reranker + CUDA context) | 0.57                          |
| model weights GiB (vLLM log)                          | 1.10                          |
| KV cache GiB (vLLM log)                               | 2.04                          |
| KV cache tokens                                       | 76,224                        |
| max concurrent requests at max-model-len (vLLM log)   | 18.6                          |
| quantization / KV dtype                               | awq / auto                    |
| burst: 16 queries at once, ok                         | 16/16 in 30.3 s               |
| burst: peak used GiB (all processes)                  | 6.72                          |
| burst: peak API process GiB                           | 2.65                          |
| burst: peak KV-cache usage %                          | 4                             |
| burst: preemptions (KV full)                          | 0                             |
