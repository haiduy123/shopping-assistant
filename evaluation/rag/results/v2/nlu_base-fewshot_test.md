## NLU — test (252 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  72.6%       |  82.9%              |
|   95% CI (Wilson)                            | [66.8, 77.8] | [77.8, 87.1]        |
| intents                                      |  88.9%       |  90.1%              |
| target (right product / list / none)         |  89.7%       |  93.3%              |
| slot quantity                                |  96.8%       |  97.6%              |
| slot city                                    |  96.0%       | 100.0%              |
| slot promo_code                              |  98.8%       | 100.0%              |
| slot order_id                                |  99.2%       | 100.0%              |
| slot max_price                               |  99.6%       |  99.6%              |
| slot for_whom                                |  99.2%       |  99.2%              |
| slot wants_more                              |  96.0%       |  98.0%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 27          | 6              | 6              | 225      | 2                | 0                |
| city       | 30          | 0              | 0              | 222      | 9                | 0                |
| promo_code | 12          | 0              | 0              | 240      | 3                | 0                |
| order_id   | 12          | 0              | 0              | 240      | 2                | 0                |
| max_price  | 6           | 0              | 0              | 246      | 1                | 1                |
| for_whom   | 6           | 2              | 2              | 246      | 0                | 0                |
| wants_more | 12          | 7              | 5              | 240      | 3                | 0                |

### Fully correct per category

| category          | n  | model only | + code checks |
|-------------------|----|------------|---------------|
| back_by_name      | 6  |   0.0%     |  50.0%        |
| browse_feature    | 6  |  83.3%     |  83.3%        |
| browse_more       | 12 |  41.7%     |  58.3%        |
| browse_price      | 6  | 100.0%     | 100.0%        |
| browse_type       | 12 |  83.3%     |  83.3%        |
| browse_who        | 6  |  66.7%     |  66.7%        |
| change_city       | 12 |  91.7%     | 100.0%        |
| change_qty        | 12 |  25.0%     |  50.0%        |
| compare_named     | 6  | 100.0%     | 100.0%        |
| compare_options   | 12 |  58.3%     | 100.0%        |
| greeting_request  | 6  | 100.0%     | 100.0%        |
| handoff           | 12 |  75.0%     | 100.0%        |
| info_after_pick   | 6  | 100.0%     | 100.0%        |
| info_last_feature | 12 | 100.0%     | 100.0%        |
| info_list_all     | 12 |  50.0%     |  50.0%        |
| info_name         | 12 |  91.7%     | 100.0%        |
| off_topic         | 12 |   0.0%     |   0.0%        |
| order_id          | 12 | 100.0%     | 100.0%        |
| order_no_id       | 6  | 100.0%     | 100.0%        |
| pick_option       | 12 | 100.0%     | 100.0%        |
| price_city_qty    | 12 | 100.0%     | 100.0%        |
| price_last        | 12 |  58.3%     |  91.7%        |
| promo             | 12 |  91.7%     | 100.0%        |
| smalltalk         | 12 |  75.0%     | 100.0%        |
| stock_last        | 12 |  58.3%     |  58.3%        |

NLU model call latency: p50 733 ms, p95 1031 ms | 'unclear' answers from the model: 0
