## Conversations — dev (8 conversations, 70 turns)

| metric                                     | value          |
|--------------------------------------------|----------------|
| conversations fully correct (task success) |  87.5% (7/8)   |
| turns correct                              |  97.1% (68/70) |
| answers with ungrounded money amounts      | 2              |
| answers written by code (no LLM call)      |  61.4%         |
| HTTP / server errors                       | 0              |

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 2             | 100.0% |
| browse     | 4             | 100.0% |
| code_reply | 12            | 100.0% |
| product    | 48            |  97.9% |
| products   | 3             |  66.7% |
| tools      | 70            |  98.6% |
| total      | 20            | 100.0% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 1970 | 10187 | 21755 |
| nlu             | 1347 | 2591  | 3629  |
| plan_and_search | 0    | 1018  | 1365  |
| agent           | 53   | 8713  | 19841 |

### Failed turns (2, first 2)

- [dev-blender #6] 'compare it with the Ninja' failed ['products']
    expected: {'products': ['B0855B5Z6F', 'B0BT8QCPHZ'], 'tools': []}
    got     : product None products ['B0BT8QCPHZ', 'B0FRH7FG25'] browse False code_reply False tools []
    nlu     : {'intents': ['compare'], 'product_ref': 'none', 'compare_refs': ['option_1'], 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'Sure! Here are some comparisons between the NutriBullet Special Edition NutriBullet Pro 900 - Watt Blender (White) and the Ninja Professional Plus Blender:\n\n- **Power**: The NutriBullet Pro 900 has 900 watts of power com'
- [dev-blender #8] 'what about 2 of them with VIP15' failed ['product', 'tools']
    expected: {'total': 107.01, 'product': 'B0BT8QCPHZ', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BT8QCPHZ', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}]}
    got     : product None products ['B0BT8QCPHZ', 'B0FRH7FG25'] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BT8QCPHZ', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}, {'name': 'calculate_price_quote', 'args': {'product_id': 'B0FRH7FG25', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'all_options', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'promo_code': 'VIP15', 'mentioned': []}
    answer  : 'NutriBullet Special Edition NutriBullet Pro 900 - Watt Blender (White): 2 x $54.95 = $109.90. Code VIP15 applied: -$16.49. VAT $9.34, shipping $4.25 to Ho Chi Minh City. Total: $107.01, delivery in 1-2 days.\nnutribullet '
