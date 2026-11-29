## NLU — dev (180 cases)

| metric                                       | model only   | model + code checks |
|----------------------------------------------|--------------|---------------------|
| fully correct (intents + target + all slots) |  93.3%       |  98.9%              |
|   95% CI (Wilson)                            | [88.7, 96.1] | [96.0, 99.7]        |
| intents                                      |  98.9%       |  98.9%              |
| target (right product / list / none)         |  93.9%       |  99.4%              |
| slot quantity                                | 100.0%       | 100.0%              |
| slot city                                    | 100.0%       | 100.0%              |
| slot promo_code                              |  99.4%       | 100.0%              |
| slot order_id                                | 100.0%       | 100.0%              |
| slot max_price                               | 100.0%       | 100.0%              |
| slot for_whom                                | 100.0%       | 100.0%              |
| slot wants_more                              | 100.0%       | 100.0%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 20          | 0              | 0              | 160      | 0                | 0                |
| city       | 22          | 0              | 0              | 158      | 0                | 0                |
| promo_code | 11          | 1              | 0              | 169      | 0                | 0                |
| order_id   | 6           | 0              | 0              | 173      | 0                | 0                |
| max_price  | 8           | 0              | 0              | 172      | 0                | 0                |
| for_whom   | 7           | 0              | 0              | 173      | 0                | 0                |
| wants_more | 7           | 0              | 0              | 173      | 0                | 0                |

### Fully correct per category

| category          | n  | model only | + code checks |
|-------------------|----|------------|---------------|
| back_by_name      | 6  |   0.0%     | 100.0%        |
| browse_feature    | 6  | 100.0%     | 100.0%        |
| browse_more       | 6  | 100.0%     | 100.0%        |
| browse_price      | 6  | 100.0%     | 100.0%        |
| browse_type       | 6  | 100.0%     | 100.0%        |
| browse_who        | 6  | 100.0%     | 100.0%        |
| change_city       | 6  | 100.0%     | 100.0%        |
| change_qty        | 6  | 100.0%     | 100.0%        |
| compare_named     | 6  | 100.0%     | 100.0%        |
| compare_options   | 6  | 100.0%     | 100.0%        |
| greeting_request  | 6  | 100.0%     | 100.0%        |
| handoff           | 6  | 100.0%     | 100.0%        |
| info_after_pick   | 6  | 100.0%     | 100.0%        |
| info_last_feature | 6  | 100.0%     | 100.0%        |
| info_list_all     | 6  | 100.0%     | 100.0%        |
| info_name         | 6  | 100.0%     | 100.0%        |
| off_topic         | 6  | 100.0%     | 100.0%        |
| order_id          | 6  | 100.0%     | 100.0%        |
| order_no_id       | 6  | 100.0%     | 100.0%        |
| pick_option       | 6  | 100.0%     | 100.0%        |
| price_city_qty    | 6  | 100.0%     | 100.0%        |
| price_last        | 6  | 100.0%     | 100.0%        |
| promo             | 6  | 100.0%     | 100.0%        |
| real_log          | 30 |  80.0%     |  93.3%        |
| smalltalk         | 6  | 100.0%     | 100.0%        |
| stock_last        | 6  | 100.0%     | 100.0%        |

NLU model call latency: p50 1493 ms, p95 2287 ms | 'unclear' answers from the model: 0

### Pipeline errors (2, first 2)

- [real-07] 'no preference'
    gold: intents [['compare'], ['product_info']] target {'kind': 'asins', 'asins': ['B003JT8PKQ', 'B075G3RJDZ', 'B08G9K79FC']}
    got : intents ['stock_check'] ref all_options name None -> ['B003JT8PKQ', 'B075G3RJDZ', 'B08G9K79FC']
- [real-17] 'Can I use SAVE5 on the Fritaire air fryer too?'
    gold: intents [['price_quote']] target {'kind': 'asins', 'asins': ['B0D2Y6SRKY']}
    got : intents ['off_topic', 'price_quote'] ref none name None -> {'asins': [], 'product_name': None, 'topic': None, 'titles': [], 'browse': False, 'code_reply': False}
