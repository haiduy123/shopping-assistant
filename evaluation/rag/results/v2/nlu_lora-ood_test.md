## NLU — out-of-template (150 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  91.3%       |  87.3%              |
|   95% CI (Wilson)                            | [85.7, 94.9] | [81.1, 91.7]        |
| intents                                      |  97.3%       |  92.7%              |
| target (right product / list / none)         |  94.7%       |  93.3%              |
| slot quantity                                |  99.3%       |  96.7%              |
| slot city                                    | 100.0%       | 100.0%              |
| slot promo_code                              | 100.0%       | 100.0%              |
| slot order_id                                | 100.0%       | 100.0%              |
| slot max_price                               | 100.0%       | 100.0%              |
| slot for_whom                                |  98.7%       | 100.0%              |
| slot wants_more                              | 100.0%       | 100.0%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 13          | 0              | 1              | 137      | 1                | 4                |
| city       | 14          | 0              | 0              | 136      | 0                | 0                |
| promo_code | 6           | 0              | 0              | 144      | 0                | 0                |
| order_id   | 6           | 0              | 0              | 144      | 0                | 0                |
| max_price  | 6           | 0              | 0              | 144      | 0                | 0                |
| for_whom   | 6           | 0              | 0              | 144      | 2                | 0                |
| wants_more | 6           | 0              | 0              | 144      | 0                | 0                |

### Fully correct per category

| category          | n | model only | + code checks |
|-------------------|---|------------|---------------|
| back_by_name      | 6 |   0.0%     |  66.7%        |
| browse_feature    | 6 | 100.0%     | 100.0%        |
| browse_more       | 6 | 100.0%     | 100.0%        |
| browse_price      | 6 | 100.0%     |  83.3%        |
| browse_type       | 6 |  83.3%     | 100.0%        |
| browse_who        | 6 | 100.0%     | 100.0%        |
| change_city       | 6 | 100.0%     |  83.3%        |
| change_qty        | 6 | 100.0%     |  83.3%        |
| compare_named     | 6 | 100.0%     |  83.3%        |
| compare_options   | 6 |  83.3%     |  50.0%        |
| greeting_request  | 6 |  83.3%     | 100.0%        |
| handoff           | 6 |  66.7%     |  33.3%        |
| info_after_pick   | 6 | 100.0%     | 100.0%        |
| info_last_feature | 6 | 100.0%     | 100.0%        |
| info_list_all     | 6 | 100.0%     |  83.3%        |
| info_name         | 6 | 100.0%     | 100.0%        |
| off_topic         | 6 |  83.3%     |  66.7%        |
| order_id          | 6 | 100.0%     | 100.0%        |
| order_no_id       | 6 |  83.3%     |  83.3%        |
| pick_option       | 6 | 100.0%     |  83.3%        |
| price_city_qty    | 6 | 100.0%     |  83.3%        |
| price_last        | 6 | 100.0%     | 100.0%        |
| promo             | 6 | 100.0%     | 100.0%        |
| smalltalk         | 6 | 100.0%     | 100.0%        |
| stock_last        | 6 | 100.0%     | 100.0%        |

NLU model call latency: p50 979 ms, p95 1311 ms | 'unclear' answers from the model: 0

### Same 150 cases, template wording (lora) -> new wording

fully correct:  99.3% ->  87.3% | broken by the new wording 19, fixed 1 | McNemar exact p = 0.000
broken: back_by_name-t1-0, back_by_name-t2-0, browse_price-t1-1, change_city-t4-0, change_qty-t1-1, compare_named-t2-1, compare_options-t1-0, compare_options-t2-0, compare_options-t5-0, handoff-t1-0, handoff-t1-1, handoff-t1-2, handoff-t4-0, info_list_all-t1-1, off_topic-t1-0, off_topic-t1-2, order_no_id-t2-0, pick_option-t2-0, price_city_qty-t5-0
