## conv test: base-fewshot (A) vs lora (B)

dataset 6e86ad282448 | code A a8ce7a822182 | code B a8ce7a822182

### conversations (task success): A 37/60 -> B 52/60 (+25.0 points)
fixed by B: 17 | broken by B: 2 | McNemar exact p = 0.001 (significant at 5%)
  fixed : test-browsing-14, test-browsing-2, test-browsing-3, test-browsing-4, test-browsing-9, test-deep-dive-6, test-deep-dive-7, test-robustness-1, test-robustness-10, test-robustness-14, test-robustness-2, test-robustness-3, test-robustness-6, test-robustness-9, test-switching-4, test-switching-5, test-switching-7
  broken: test-browsing-7, test-switching-14

### turns (not independent within a conversation: read the p-value as optimistic): A 246/315 -> B 299/315 (+16.8 points)
fixed by B: 57 | broken by B: 4 | McNemar exact p = 0.000 (significant at 5%)
  fixed : test-browsing-14#3, test-browsing-2#1, test-browsing-2#3, test-browsing-3#3, test-browsing-4#3, test-browsing-9#1, test-browsing-9#2, test-deep-dive-6#1, test-deep-dive-6#2, test-deep-dive-6#3, test-deep-dive-6#4, test-deep-dive-6#5, test-deep-dive-6#6, test-deep-dive-7#1, test-deep-dive-7#2, test-deep-dive-7#3, test-deep-dive-7#4, test-deep-dive-7#5, test-deep-dive-7#6, test-robustness-1#1 ...
  broken: test-browsing-7#1, test-browsing-7#2, test-switching-14#1, test-switching-14#2
