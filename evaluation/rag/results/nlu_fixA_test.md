## NLU — test (252 cases)

| metric                                       | model only | model + code checks |
|----------------------------------------------|------------|---------------------|
| fully correct (intents + target + all slots) |  72.6%     |  84.1%              |
| intents                                      |  88.5%     |  89.7%              |
| target (right product / list / none)         |  89.7%     |  93.7%              |
| slot quantity                                |  97.6%     |  98.4%              |
| slot city                                    |  95.2%     |  99.6%              |
| slot promo_code                              |  99.2%     | 100.0%              |
| slot order_id                                |  99.6%     | 100.0%              |
| slot max_price                               | 100.0%     | 100.0%              |
| slot for_whom                                |  99.6%     | 100.0%              |
| slot wants_more                              |  94.8%     |  98.0%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 27          | 4              | 4              | 225      | 2                | 0                |
| city       | 30          | 0              | 0              | 222      | 12               | 1                |
| promo_code | 12          | 0              | 0              | 240      | 2                | 0                |
| order_id   | 12          | 0              | 0              | 240      | 1                | 0                |
| max_price  | 6           | 0              | 0              | 246      | 0                | 0                |
| for_whom   | 6           | 0              | 0              | 246      | 1                | 0                |
| wants_more | 12          | 10             | 5              | 240      | 3                | 0                |

### Fully correct per category

| category          | n  | model only | + code checks |
|-------------------|----|------------|---------------|
| back_by_name      | 6  |  16.7%     |  83.3%        |
| browse_feature    | 6  |  66.7%     |  66.7%        |
| browse_more       | 12 |  16.7%     |  58.3%        |
| browse_price      | 6  | 100.0%     | 100.0%        |
| browse_type       | 12 |  83.3%     |  91.7%        |
| browse_who        | 6  | 100.0%     | 100.0%        |
| change_city       | 12 | 100.0%     | 100.0%        |
| change_qty        | 12 |  16.7%     |  66.7%        |
| compare_named     | 6  |  66.7%     |  66.7%        |
| compare_options   | 12 |  75.0%     | 100.0%        |
| greeting_request  | 6  | 100.0%     | 100.0%        |
| handoff           | 12 |  75.0%     | 100.0%        |
| info_after_pick   | 6  | 100.0%     | 100.0%        |
| info_last_feature | 12 |  91.7%     |  91.7%        |
| info_list_all     | 12 |  50.0%     |  50.0%        |
| info_name         | 12 | 100.0%     | 100.0%        |
| off_topic         | 12 |   0.0%     |   0.0%        |
| order_id          | 12 | 100.0%     | 100.0%        |
| order_no_id       | 6  | 100.0%     | 100.0%        |
| pick_option       | 12 | 100.0%     | 100.0%        |
| price_city_qty    | 12 | 100.0%     | 100.0%        |
| price_last        | 12 |  75.0%     |  91.7%        |
| promo             | 12 |  83.3%     | 100.0%        |
| smalltalk         | 12 |  75.0%     | 100.0%        |
| stock_last        | 12 |  58.3%     |  58.3%        |

NLU model call latency: p50 1412 ms, p95 2706 ms | 'unclear' answers from the model: 0
