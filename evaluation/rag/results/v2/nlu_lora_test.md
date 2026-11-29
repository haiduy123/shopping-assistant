## NLU — test (252 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  96.4%       |  98.8%              |
|   95% CI (Wilson)                            | [93.4, 98.1] | [96.6, 99.6]        |
| intents                                      |  98.8%       |  98.8%              |
| target (right product / list / none)         |  96.4%       |  98.8%              |
| slot quantity                                | 100.0%       | 100.0%              |
| slot city                                    | 100.0%       | 100.0%              |
| slot promo_code                              | 100.0%       | 100.0%              |
| slot order_id                                | 100.0%       | 100.0%              |
| slot max_price                               | 100.0%       | 100.0%              |
| slot for_whom                                | 100.0%       | 100.0%              |
| slot wants_more                              |  98.8%       |  98.8%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 27          | 0              | 0              | 225      | 0                | 0                |
| city       | 30          | 0              | 0              | 222      | 0                | 0                |
| promo_code | 12          | 0              | 0              | 240      | 0                | 0                |
| order_id   | 12          | 0              | 0              | 240      | 0                | 0                |
| max_price  | 6           | 0              | 0              | 246      | 0                | 0                |
| for_whom   | 6           | 0              | 0              | 246      | 0                | 0                |
| wants_more | 12          | 0              | 0              | 240      | 3                | 3                |

### Fully correct per category

| category          | n  | model only | + code checks |
|-------------------|----|------------|---------------|
| back_by_name      | 6  |   0.0%     | 100.0%        |
| browse_feature    | 6  | 100.0%     | 100.0%        |
| browse_more       | 12 | 100.0%     | 100.0%        |
| browse_price      | 6  | 100.0%     | 100.0%        |
| browse_type       | 12 | 100.0%     | 100.0%        |
| browse_who        | 6  | 100.0%     | 100.0%        |
| change_city       | 12 | 100.0%     | 100.0%        |
| change_qty        | 12 | 100.0%     | 100.0%        |
| compare_named     | 6  | 100.0%     | 100.0%        |
| compare_options   | 12 | 100.0%     | 100.0%        |
| greeting_request  | 6  | 100.0%     | 100.0%        |
| handoff           | 12 | 100.0%     | 100.0%        |
| info_after_pick   | 6  | 100.0%     | 100.0%        |
| info_last_feature | 12 | 100.0%     | 100.0%        |
| info_list_all     | 12 |  75.0%     |  75.0%        |
| info_name         | 12 | 100.0%     | 100.0%        |
| off_topic         | 12 | 100.0%     | 100.0%        |
| order_id          | 12 | 100.0%     | 100.0%        |
| order_no_id       | 6  | 100.0%     | 100.0%        |
| pick_option       | 12 | 100.0%     | 100.0%        |
| price_city_qty    | 12 | 100.0%     | 100.0%        |
| price_last        | 12 | 100.0%     | 100.0%        |
| promo             | 12 | 100.0%     | 100.0%        |
| smalltalk         | 12 | 100.0%     | 100.0%        |
| stock_last        | 12 | 100.0%     | 100.0%        |

NLU model call latency: p50 1030 ms, p95 1379 ms | 'unclear' answers from the model: 0
