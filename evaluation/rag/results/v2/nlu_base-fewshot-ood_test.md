## NLU — out-of-template (150 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  70.7%       |  73.3%              |
|   95% CI (Wilson)                            | [62.9, 77.4] | [65.7, 79.8]        |
| intents                                      |  82.7%       |  80.7%              |
| target (right product / list / none)         |  84.0%       |  84.0%              |
| slot quantity                                |  98.7%       |  97.3%              |
| slot city                                    |  98.7%       | 100.0%              |
| slot promo_code                              |  98.7%       | 100.0%              |
| slot order_id                                |  99.3%       | 100.0%              |
| slot max_price                               | 100.0%       | 100.0%              |
| slot for_whom                                |  97.3%       |  98.0%              |
| slot wants_more                              |  96.0%       |  96.7%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 13          | 1              | 1              | 137      | 1                | 3                |
| city       | 14          | 1              | 0              | 136      | 0                | 0                |
| promo_code | 6           | 1              | 0              | 144      | 1                | 0                |
| order_id   | 6           | 0              | 0              | 144      | 1                | 0                |
| max_price  | 6           | 0              | 0              | 144      | 0                | 0                |
| for_whom   | 6           | 3              | 3              | 144      | 1                | 0                |
| wants_more | 6           | 3              | 3              | 144      | 3                | 2                |

### Fully correct per category

| category          | n | model only | + code checks |
|-------------------|---|------------|---------------|
| back_by_name      | 6 |   0.0%     |  16.7%        |
| browse_feature    | 6 |  83.3%     |  83.3%        |
| browse_more       | 6 |  50.0%     |  50.0%        |
| browse_price      | 6 | 100.0%     |  83.3%        |
| browse_type       | 6 |  83.3%     |  83.3%        |
| browse_who        | 6 |  50.0%     |  50.0%        |
| change_city       | 6 |  83.3%     |  83.3%        |
| change_qty        | 6 |  66.7%     |  83.3%        |
| compare_named     | 6 | 100.0%     |  83.3%        |
| compare_options   | 6 |  83.3%     |  66.7%        |
| greeting_request  | 6 |  66.7%     |  83.3%        |
| handoff           | 6 |  83.3%     |  50.0%        |
| info_after_pick   | 6 | 100.0%     | 100.0%        |
| info_last_feature | 6 | 100.0%     | 100.0%        |
| info_list_all     | 6 |  33.3%     |  33.3%        |
| info_name         | 6 |  66.7%     | 100.0%        |
| off_topic         | 6 |   0.0%     |   0.0%        |
| order_id          | 6 | 100.0%     | 100.0%        |
| order_no_id       | 6 |  50.0%     |  66.7%        |
| pick_option       | 6 |  66.7%     |  66.7%        |
| price_city_qty    | 6 |  83.3%     |  66.7%        |
| price_last        | 6 |  66.7%     | 100.0%        |
| promo             | 6 |  83.3%     | 100.0%        |
| smalltalk         | 6 |  66.7%     |  83.3%        |
| stock_last        | 6 | 100.0%     | 100.0%        |

NLU model call latency: p50 719 ms, p95 1075 ms | 'unclear' answers from the model: 0

### Same 150 cases, template wording (base-fewshot) -> new wording

fully correct:  84.0% ->  73.3% | broken by the new wording 25, fixed 9 | McNemar exact p = 0.009
broken: back_by_name-t1-1, back_by_name-t2-0, browse_more-t1-0, browse_more-t1-1, browse_more-t1-2, browse_price-t1-1, browse_type-t1-2, browse_who-t1-0, browse_who-t1-1, change_city-t4-0, compare_named-t2-1, compare_options-t1-0, compare_options-t2-0, greeting_request-t1-1, handoff-t1-0, handoff-t2-0, handoff-t4-0, info_list_all-t2-0, order_no_id-t1-0, order_no_id-t2-2, pick_option-t2-0, pick_option-t5-0, price_city_qty-t1-2, price_city_qty-t5-0, smalltalk-t1-0
