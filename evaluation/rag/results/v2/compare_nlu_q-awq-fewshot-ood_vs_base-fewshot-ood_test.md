## nlu test: q-awq-fewshot-ood (A) vs base-fewshot-ood (B), column pipeline

dataset 6e86ad282448 | code A a8ce7a822182 | code B a8ce7a822182

### cases (fully correct): A 96/150 -> B 110/150 (+9.3 points)
fixed by B: 22 | broken by B: 8 | McNemar exact p = 0.016 (significant at 5%)
  fixed : browse_price-t2-1, browse_price-t2-2, browse_type-t5-0, browse_who-t1-2, browse_who-t2-1, change_qty-t2-0, info_after_pick-t1-2, info_list_all-t4-0, info_list_all-t5-0, info_name-t1-1, pick_option-t1-0, pick_option-t1-1, pick_option-t4-0, price_city_qty-t4-0, price_last-t2-0, price_last-t4-0, promo-t4-0, promo-t5-0, smalltalk-t2-0, stock_last-t1-1 ...
  broken: back_by_name-t2-2, browse_more-t1-0, browse_more-t1-1, browse_more-t1-2, browse_who-t1-1, handoff-t2-0, price_city_qty-t1-2, smalltalk-t1-0
