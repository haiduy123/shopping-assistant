## nlu test: base-fewshot-ood (A) vs lora-ood (B), column pipeline

dataset 6e86ad282448 | code A a8ce7a822182 | code B a8ce7a822182

### cases (fully correct): A 110/150 -> B 131/150 (+14.0 points)
fixed by B: 25 | broken by B: 4 | McNemar exact p = 0.000 (significant at 5%)
  fixed : back_by_name-t1-1, back_by_name-t1-2, back_by_name-t2-2, browse_feature-t1-2, browse_more-t1-0, browse_more-t1-1, browse_more-t1-2, browse_type-t1-2, browse_who-t1-0, browse_who-t1-1, browse_who-t2-0, greeting_request-t1-1, handoff-t2-0, info_list_all-t1-0, info_list_all-t1-2, info_list_all-t2-0, off_topic-t1-1, off_topic-t2-0, off_topic-t4-0, off_topic-t5-0 ...
  broken: compare_options-t5-0, handoff-t1-1, handoff-t1-2, order_no_id-t2-0
