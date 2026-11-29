## NLU — out-of-template (150 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  74.0%       |  74.0%              |
|   95% CI (Wilson)                            | [66.4, 80.4] | [66.4, 80.4]        |
| intents                                      |  90.7%       |  86.7%              |
| target (right product / list / none)         |  94.0%       |  87.3%              |
| slot quantity                                |  99.3%       |  97.3%              |
| slot city                                    |  98.0%       | 100.0%              |
| slot promo_code                              |  99.3%       |  99.3%              |
| slot order_id                                |  98.7%       | 100.0%              |
| slot max_price                               |  98.0%       |  98.0%              |
| slot for_whom                                |  96.7%       | 100.0%              |
| slot wants_more                              |  94.7%       |  94.7%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 13          | 0              | 1              | 137      | 1                | 3                |
| city       | 14          | 0              | 0              | 136      | 3                | 0                |
| promo_code | 6           | 1              | 1              | 144      | 0                | 0                |
| order_id   | 6           | 0              | 0              | 144      | 2                | 0                |
| max_price  | 6           | 3              | 3              | 144      | 0                | 0                |
| for_whom   | 6           | 0              | 0              | 144      | 5                | 0                |
| wants_more | 6           | 6              | 6              | 144      | 2                | 2                |

### Fully correct per category

| category          | n | model only | + code checks |
|-------------------|---|------------|---------------|
| back_by_name      | 6 |  16.7%     |  16.7%        |
| browse_feature    | 6 | 100.0%     | 100.0%        |
| browse_more       | 6 |   0.0%     |   0.0%        |
| browse_price      | 6 |  33.3%     |  33.3%        |
| browse_type       | 6 |  66.7%     | 100.0%        |
| browse_who        | 6 | 100.0%     | 100.0%        |
| change_city       | 6 |  83.3%     |  83.3%        |
| change_qty        | 6 |  50.0%     |  83.3%        |
| compare_named     | 6 | 100.0%     |  83.3%        |
| compare_options   | 6 | 100.0%     |  66.7%        |
| greeting_request  | 6 |  66.7%     | 100.0%        |
| handoff           | 6 | 100.0%     |  66.7%        |
| info_after_pick   | 6 | 100.0%     | 100.0%        |
| info_last_feature | 6 | 100.0%     | 100.0%        |
| info_list_all     | 6 |  16.7%     |  16.7%        |
| info_name         | 6 | 100.0%     | 100.0%        |
| off_topic         | 6 |  16.7%     |  16.7%        |
| order_id          | 6 | 100.0%     | 100.0%        |
| order_no_id       | 6 | 100.0%     | 100.0%        |
| pick_option       | 6 | 100.0%     |  83.3%        |
| price_city_qty    | 6 | 100.0%     |  83.3%        |
| price_last        | 6 | 100.0%     | 100.0%        |
| promo             | 6 |  50.0%     |  83.3%        |
| smalltalk         | 6 | 100.0%     |  83.3%        |
| stock_last        | 6 |  50.0%     |  50.0%        |

NLU model call latency: p50 868 ms, p95 1256 ms | 'unclear' answers from the model: 0

### Same 150 cases, template wording (3b-fewshot) -> new wording

fully correct:  86.7% ->  74.0% | broken by the new wording 22, fixed 3 | McNemar exact p = 0.000
broken: back_by_name-t1-0, back_by_name-t1-1, back_by_name-t1-2, back_by_name-t2-0, browse_more-t1-0, browse_more-t1-1, browse_more-t1-2, browse_price-t2-0, browse_price-t2-1, change_city-t4-0, change_qty-t1-1, compare_named-t2-1, compare_options-t1-0, compare_options-t2-0, handoff-t1-0, handoff-t4-0, info_list_all-t1-1, info_list_all-t2-0, price_city_qty-t5-0, promo-t1-2, smalltalk-t5-0, stock_last-t1-0
