## nlu test: 3b-fewshot-ood (A) vs lora-ood (B), column pipeline

dataset 6e86ad282448 | code A a8ce7a822182 | code B a8ce7a822182

### cases (fully correct): A 111/150 -> B 131/150 (+13.3 points)
fixed by B: 24 | broken by B: 4 | McNemar exact p = 0.000 (significant at 5%)
  fixed : back_by_name-t1-1, back_by_name-t1-2, back_by_name-t2-2, browse_more-t1-0, browse_more-t1-1, browse_more-t1-2, browse_more-t2-0, browse_more-t4-0, browse_more-t5-0, browse_price-t2-0, browse_price-t2-1, browse_price-t2-2, info_list_all-t1-0, info_list_all-t2-0, info_list_all-t4-0, info_list_all-t5-0, off_topic-t1-1, off_topic-t2-0, off_topic-t5-0, promo-t1-2 ...
  broken: compare_options-t5-0, handoff-t1-1, handoff-t1-2, order_no_id-t2-0
