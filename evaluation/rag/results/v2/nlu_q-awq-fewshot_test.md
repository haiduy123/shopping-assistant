## NLU — test (252 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  63.9%       |  80.2%              |
|   95% CI (Wilson)                            | [57.8, 69.6] | [74.8, 84.6]        |
| intents                                      |  84.5%       |  86.9%              |
| target (right product / list / none)         |  80.6%       |  86.9%              |
| slot quantity                                |  94.8%       |  98.4%              |
| slot city                                    |  95.2%       |  98.8%              |
| slot promo_code                              |  97.6%       |  99.6%              |
| slot order_id                                |  97.6%       | 100.0%              |
| slot max_price                               |  99.6%       |  99.6%              |
| slot for_whom                                |  99.2%       |  99.2%              |
| slot wants_more                              |  93.3%       |  95.6%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 27          | 6              | 4              | 225      | 7                | 0                |
| city       | 30          | 0              | 0              | 222      | 11               | 3                |
| promo_code | 12          | 3              | 1              | 240      | 3                | 0                |
| order_id   | 12          | 0              | 0              | 240      | 6                | 0                |
| max_price  | 6           | 0              | 0              | 246      | 1                | 1                |
| for_whom   | 6           | 2              | 2              | 246      | 0                | 0                |
| wants_more | 12          | 0              | 0              | 240      | 17               | 11               |

### Fully correct per category

| category          | n  | model only | + code checks |
|-------------------|----|------------|---------------|
| back_by_name      | 6  |  16.7%     |  66.7%        |
| browse_feature    | 6  | 100.0%     | 100.0%        |
| browse_more       | 12 | 100.0%     | 100.0%        |
| browse_price      | 6  | 100.0%     | 100.0%        |
| browse_type       | 12 |  83.3%     |  83.3%        |
| browse_who        | 6  |  66.7%     |  66.7%        |
| change_city       | 12 |  75.0%     | 100.0%        |
| change_qty        | 12 |  33.3%     |  66.7%        |
| compare_named     | 6  | 100.0%     | 100.0%        |
| compare_options   | 12 |  50.0%     | 100.0%        |
| greeting_request  | 6  |  66.7%     |  66.7%        |
| handoff           | 12 | 100.0%     | 100.0%        |
| info_after_pick   | 6  | 100.0%     | 100.0%        |
| info_last_feature | 12 |  91.7%     |  91.7%        |
| info_list_all     | 12 |  25.0%     |  25.0%        |
| info_name         | 12 |  41.7%     |  91.7%        |
| off_topic         | 12 |   8.3%     |   8.3%        |
| order_id          | 12 | 100.0%     | 100.0%        |
| order_no_id       | 6  |  33.3%     | 100.0%        |
| pick_option       | 12 |  66.7%     |  66.7%        |
| price_city_qty    | 12 |  83.3%     | 100.0%        |
| price_last        | 12 |  33.3%     |  66.7%        |
| promo             | 12 |  58.3%     |  83.3%        |
| smalltalk         | 12 |  25.0%     |  75.0%        |
| stock_last        | 12 |  75.0%     |  75.0%        |

NLU model call latency: p50 674 ms, p95 904 ms | 'unclear' answers from the model: 0
