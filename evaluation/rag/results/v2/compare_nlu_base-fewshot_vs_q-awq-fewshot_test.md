## nlu test: base-fewshot (A) vs q-awq-fewshot (B), column pipeline

dataset 6e86ad282448 | code A a8ce7a822182 | code B a8ce7a822182

### cases (fully correct): A 209/252 -> B 202/252 (-2.8 points)
fixed by B: 14 | broken by B: 21 | McNemar exact p = 0.311 (NOT significant: could be noise)
  fixed : back_by_name-t1-2, back_by_name-t2-2, browse_feature-t1-2, browse_more-t2-0, browse_more-t2-1, browse_more-t5-0, browse_more-t5-1, browse_more-t5-2, change_qty-t2-0, change_qty-t2-2, off_topic-t4-2, price_last-t5-0, stock_last-t1-0, stock_last-t1-2
  broken: back_by_name-t1-1, greeting_request-t1-0, greeting_request-t1-1, info_last_feature-t2-2, info_list_all-t2-1, info_list_all-t4-0, info_list_all-t4-1, info_name-t2-0, pick_option-t1-1, pick_option-t2-0, pick_option-t4-0, pick_option-t4-2, price_last-t2-0, price_last-t4-0, price_last-t4-1, price_last-t4-2, promo-t2-0, promo-t2-1, smalltalk-t2-0, smalltalk-t2-1 ...
