## conv test: 3b-fewshot (A) vs lora (B)

dataset 6e86ad282448 | code A a8ce7a822182 | code B a8ce7a822182

### conversations (task success): A 29/60 -> B 52/60 (+38.3 points)
fixed by B: 24 | broken by B: 1 | McNemar exact p = 0.000 (significant at 5%)
  fixed : test-browsing-13, test-browsing-14, test-browsing-2, test-browsing-4, test-browsing-5, test-browsing-9, test-deep-dive-11, test-deep-dive-2, test-deep-dive-5, test-deep-dive-7, test-robustness-0, test-robustness-1, test-robustness-10, test-robustness-13, test-robustness-14, test-robustness-2, test-robustness-3, test-robustness-6, test-robustness-9, test-switching-12 ...
  broken: test-browsing-7

### turns (not independent within a conversation: read the p-value as optimistic): A 241/315 -> B 299/315 (+18.4 points)
fixed by B: 60 | broken by B: 2 | McNemar exact p = 0.000 (significant at 5%)
  fixed : test-browsing-13#1, test-browsing-13#2, test-browsing-13#3, test-browsing-14#3, test-browsing-2#3, test-browsing-4#3, test-browsing-4#5, test-browsing-5#1, test-browsing-5#2, test-browsing-9#3, test-deep-dive-11#1, test-deep-dive-2#6, test-deep-dive-5#6, test-deep-dive-7#6, test-robustness-0#1, test-robustness-0#3, test-robustness-1#1, test-robustness-1#3, test-robustness-10#1, test-robustness-10#3 ...
  broken: test-browsing-7#1, test-browsing-7#2
