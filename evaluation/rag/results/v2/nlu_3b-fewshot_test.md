## NLU — test (252 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  75.0%       |  85.7%              |
|   95% CI (Wilson)                            | [69.3, 79.9] | [80.9, 89.5]        |
| intents                                      |  90.9%       |  92.1%              |
| target (right product / list / none)         |  94.8%       |  94.8%              |
| slot quantity                                |  99.6%       | 100.0%              |
| slot city                                    |  94.0%       | 100.0%              |
| slot promo_code                              |  99.6%       |  99.6%              |
| slot order_id                                |  98.8%       | 100.0%              |
| slot max_price                               |  98.4%       |  98.4%              |
| slot for_whom                                |  97.6%       | 100.0%              |
| slot wants_more                              |  95.6%       |  97.2%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 27          | 0              | 0              | 225      | 1                | 0                |
| city       | 30          | 0              | 0              | 222      | 14               | 0                |
| promo_code | 12          | 1              | 1              | 240      | 0                | 0                |
| order_id   | 12          | 0              | 0              | 240      | 3                | 0                |
| max_price  | 6           | 4              | 4              | 246      | 0                | 0                |
| for_whom   | 6           | 0              | 0              | 246      | 6                | 0                |
| wants_more | 12          | 11             | 7              | 240      | 0                | 0                |

### Fully correct per category

| category          | n  | model only | + code checks |
|-------------------|----|------------|---------------|
| back_by_name      | 6  |  50.0%     |  83.3%        |
| browse_feature    | 6  | 100.0%     | 100.0%        |
| browse_more       | 12 |   8.3%     |  41.7%        |
| browse_price      | 6  |  33.3%     |  33.3%        |
| browse_type       | 12 |  83.3%     | 100.0%        |
| browse_who        | 6  | 100.0%     | 100.0%        |
| change_city       | 12 |  91.7%     | 100.0%        |
| change_qty        | 12 |  16.7%     | 100.0%        |
| compare_named     | 6  | 100.0%     | 100.0%        |
| compare_options   | 12 |  91.7%     | 100.0%        |
| greeting_request  | 6  | 100.0%     | 100.0%        |
| handoff           | 12 | 100.0%     | 100.0%        |
| info_after_pick   | 6  | 100.0%     | 100.0%        |
| info_last_feature | 12 | 100.0%     | 100.0%        |
| info_list_all     | 12 |  58.3%     |  58.3%        |
| info_name         | 12 | 100.0%     | 100.0%        |
| off_topic         | 12 |  25.0%     |  25.0%        |
| order_id          | 12 | 100.0%     | 100.0%        |
| order_no_id       | 6  | 100.0%     | 100.0%        |
| pick_option       | 12 |  75.0%     |  75.0%        |
| price_city_qty    | 12 | 100.0%     | 100.0%        |
| price_last        | 12 | 100.0%     | 100.0%        |
| promo             | 12 |  33.3%     |  91.7%        |
| smalltalk         | 12 | 100.0%     | 100.0%        |
| stock_last        | 12 |  50.0%     |  50.0%        |

NLU model call latency: p50 881 ms, p95 1217 ms | 'unclear' answers from the model: 1
