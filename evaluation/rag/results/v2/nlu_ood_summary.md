## NLU: template wording vs new wording (same 150 cases, same gold; model + code checks)

| config        | model                          | few-shot | template wording | new wording [95% CI] | gap (points) | broken / fixed by new wording | McNemar p |
|---------------|--------------------------------|----------|------------------|----------------------|--------------|-------------------------------|-----------|
| 3b-fewshot    | Qwen/Qwen2.5-3B-Instruct-AWQ   | yes      |  86.7%           |  74.0% [66.4, 80.4]  | -12.7        | 22 / 3                        | 0.000     |
| base-fewshot  | Qwen/Qwen2.5-1.5B-Instruct     | yes      |  84.0%           |  73.3% [65.7, 79.8]  | -10.7        | 25 / 9                        | 0.009     |
| lora          | nlu-lora                       | no       |  99.3%           |  87.3% [81.1, 91.7]  | -12.0        | 19 / 1                        | 0.000     |
| q-awq-fewshot | Qwen/Qwen2.5-1.5B-Instruct-AWQ | yes      |  82.0%           |  64.0% [56.1, 71.2]  | -18.0        | 30 / 3                        | 0.000     |

The LoRA was trained on the template wording; the other configs never saw it. A gap near 0 means the config does not depend on the wording it was tuned or trained on.
