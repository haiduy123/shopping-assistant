## NLU — test (252 cases)

| metric                                       | model only | model + code checks |
|----------------------------------------------|------------|---------------------|
| fully correct (intents + target + all slots) |  73.8%     |  79.4%              |
| intents                                      |  90.5%     |  91.3%              |
| target (right product / list / none)         |  92.9%     |  93.3%              |
| slot quantity                                |  98.8%     |  95.2%              |
| slot city                                    |  94.8%     | 100.0%              |
| slot promo_code                              |  99.6%     |  99.2%              |
| slot order_id                                |  99.6%     | 100.0%              |
| slot max_price                               |  98.4%     |  98.4%              |
| slot for_whom                                |  98.0%     | 100.0%              |
| slot wants_more                              |  95.2%     |  97.2%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 27          | 0              | 12             | 225      | 3                | 0                |
| city       | 30          | 0              | 0              | 222      | 13               | 0                |
| promo_code | 12          | 1              | 1              | 240      | 0                | 1                |
| order_id   | 12          | 0              | 0              | 240      | 1                | 0                |
| max_price  | 6           | 4              | 4              | 246      | 0                | 0                |
| for_whom   | 6           | 0              | 0              | 246      | 5                | 0                |
| wants_more | 12          | 12             | 7              | 240      | 0                | 0                |

### Fully correct per category

| category          | n  | model only | + code checks |
|-------------------|----|------------|---------------|
| back_by_name      | 6  |  33.3%     |  66.7%        |
| browse_feature    | 6  |  83.3%     |  83.3%        |
| browse_more       | 12 |   0.0%     |  41.7%        |
| browse_price      | 6  |  33.3%     |  33.3%        |
| browse_type       | 12 |  91.7%     | 100.0%        |
| browse_who        | 6  | 100.0%     | 100.0%        |
| change_city       | 12 |  75.0%     | 100.0%        |
| change_qty        | 12 |  33.3%     |   0.0%        |
| compare_named     | 6  | 100.0%     | 100.0%        |
| compare_options   | 12 |  83.3%     | 100.0%        |
| greeting_request  | 6  | 100.0%     | 100.0%        |
| handoff           | 12 | 100.0%     | 100.0%        |
| info_after_pick   | 6  |  83.3%     |  83.3%        |
| info_last_feature | 12 |  91.7%     | 100.0%        |
| info_list_all     | 12 |  58.3%     |  50.0%        |
| info_name         | 12 | 100.0%     |  91.7%        |
| off_topic         | 12 |  25.0%     |  25.0%        |
| order_id          | 12 | 100.0%     | 100.0%        |
| order_no_id       | 6  | 100.0%     | 100.0%        |
| pick_option       | 12 |  66.7%     |  66.7%        |
| price_city_qty    | 12 | 100.0%     | 100.0%        |
| price_last        | 12 | 100.0%     | 100.0%        |
| promo             | 12 |  41.7%     |  91.7%        |
| smalltalk         | 12 | 100.0%     | 100.0%        |
| stock_last        | 12 |  66.7%     |  66.7%        |

NLU model call latency: p50 1801 ms, p95 3166 ms | 'unclear' answers from the model: 0
