## conv test: base-fewshot (A) vs q-awq-fewshot (B)

dataset 6e86ad282448 | code A a8ce7a822182 | code B a8ce7a822182

### conversations (task success): A 37/60 -> B 15/60 (-36.7 points)
fixed by B: 0 | broken by B: 22 | McNemar exact p = 0.000 (significant at 5%)
  broken: test-browsing-0, test-browsing-1, test-browsing-10, test-browsing-12, test-browsing-13, test-browsing-5, test-browsing-6, test-browsing-7, test-browsing-8, test-deep-dive-0, test-deep-dive-11, test-deep-dive-12, test-deep-dive-14, test-deep-dive-3, test-deep-dive-4, test-deep-dive-8, test-deep-dive-9, test-robustness-0, test-robustness-13, test-switching-0 ...

### turns (not independent within a conversation: read the p-value as optimistic): A 246/315 -> B 187/315 (-18.7 points)
fixed by B: 3 | broken by B: 62 | McNemar exact p = 0.000 (significant at 5%)
  fixed : test-switching-4#5, test-switching-4#6, test-switching-7#5
  broken: test-browsing-0#3, test-browsing-1#3, test-browsing-10#3, test-browsing-12#3, test-browsing-13#1, test-browsing-13#2, test-browsing-13#3, test-browsing-2#2, test-browsing-4#1, test-browsing-4#2, test-browsing-5#1, test-browsing-5#2, test-browsing-5#3, test-browsing-6#3, test-browsing-7#3, test-browsing-8#3, test-browsing-9#3, test-deep-dive-0#1, test-deep-dive-0#2, test-deep-dive-0#3 ...
