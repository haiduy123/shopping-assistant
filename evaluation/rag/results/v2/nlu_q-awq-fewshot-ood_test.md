## NLU — out-of-template (150 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  54.7%       |  64.0%              |
|   95% CI (Wilson)                            | [46.7, 62.4] | [56.1, 71.2]        |
| intents                                      |  70.7%       |  74.7%              |
| target (right product / list / none)         |  70.0%       |  76.7%              |
| slot quantity                                |  96.0%       |  96.7%              |
| slot city                                    |  98.7%       |  99.3%              |
| slot promo_code                              |  96.0%       | 100.0%              |
| slot order_id                                |  97.3%       | 100.0%              |
| slot max_price                               |  98.0%       |  98.0%              |
| slot for_whom                                |  97.3%       |  97.3%              |
| slot wants_more                              |  93.3%       |  94.7%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 13          | 4              | 2              | 137      | 2                | 3                |
| city       | 14          | 0              | 0              | 136      | 2                | 1                |
| promo_code | 6           | 4              | 0              | 144      | 2                | 0                |
| order_id   | 6           | 0              | 0              | 144      | 4                | 0                |
| max_price  | 6           | 2              | 2              | 144      | 1                | 1                |
| for_whom   | 6           | 4              | 4              | 144      | 0                | 0                |
| wants_more | 6           | 0              | 0              | 144      | 10               | 8                |

### Fully correct per category

| category          | n | model only | + code checks |
|-------------------|---|------------|---------------|
| back_by_name      | 6 |   0.0%     |  33.3%        |
| browse_feature    | 6 |  83.3%     |  83.3%        |
| browse_more       | 6 | 100.0%     | 100.0%        |
| browse_price      | 6 |  66.7%     |  50.0%        |
| browse_type       | 6 |  66.7%     |  66.7%        |
| browse_who        | 6 |  33.3%     |  33.3%        |
| change_city       | 6 |  50.0%     |  83.3%        |
| change_qty        | 6 |  50.0%     |  66.7%        |
| compare_named     | 6 | 100.0%     |  83.3%        |
| compare_options   | 6 |  50.0%     |  66.7%        |
| greeting_request  | 6 |  83.3%     |  83.3%        |
| handoff           | 6 | 100.0%     |  66.7%        |
| info_after_pick   | 6 |  83.3%     |  83.3%        |
| info_last_feature | 6 | 100.0%     | 100.0%        |
| info_list_all     | 6 |   0.0%     |   0.0%        |
| info_name         | 6 |  16.7%     |  83.3%        |
| off_topic         | 6 |   0.0%     |   0.0%        |
| order_id          | 6 | 100.0%     | 100.0%        |
| order_no_id       | 6 |  33.3%     |  66.7%        |
| pick_option       | 6 |  33.3%     |  16.7%        |
| price_city_qty    | 6 |  66.7%     |  66.7%        |
| price_last        | 6 |  33.3%     |  66.7%        |
| promo             | 6 |  16.7%     |  66.7%        |
| smalltalk         | 6 |  50.0%     |  83.3%        |
| stock_last        | 6 |  50.0%     |  50.0%        |

NLU model call latency: p50 670 ms, p95 985 ms | 'unclear' answers from the model: 0

### Same 150 cases, template wording (q-awq-fewshot) -> new wording

fully correct:  82.0% ->  64.0% | broken by the new wording 30, fixed 3 | McNemar exact p = 0.000
broken: back_by_name-t1-2, back_by_name-t2-0, browse_feature-t1-2, browse_price-t1-1, browse_price-t2-1, browse_price-t2-2, browse_type-t1-2, browse_type-t5-0, browse_who-t1-0, browse_who-t1-2, change_city-t4-0, change_qty-t2-0, compare_named-t2-1, compare_options-t1-0, compare_options-t2-0, handoff-t1-0, handoff-t4-0, info_after_pick-t1-2, info_list_all-t2-0, info_name-t1-1, order_no_id-t1-0, order_no_id-t2-2, pick_option-t1-0, pick_option-t5-0, price_city_qty-t4-0, price_city_qty-t5-0, promo-t4-0, promo-t5-0, stock_last-t1-1, stock_last-t1-2
