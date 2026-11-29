## Conversations — dev (8 conversations, 70 turns)

| metric                                     | value          | 95% CI       |
|--------------------------------------------|----------------|--------------|
| conversations fully correct (task success) |  50.0% (4/8)   | [21.5, 78.5] |
| turns correct                              |  85.7% (60/70) | [79.1, 94.3] |
| listed products of the asked type (P@3)    | n/a            |              |
| answers with ungrounded money amounts      | 1              |              |
| answers that look like NLU JSON            | 0              |              |
| answers written by code (no LLM call)      |  62.9%         |              |
| HTTP / server errors                       | 0              |              |

Task success CI: Wilson; turns CI: bootstrap over whole conversations (turns of one conversation depend on each other).

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 2             | 100.0% |
| browse     | 4             | 100.0% |
| code_reply | 12            | 100.0% |
| product    | 48            |  87.5% |
| products   | 3             |  66.7% |
| tools      | 70            |  92.9% |
| total      | 20            |  85.0% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 2671 | 15326 | 19945 |
| queue           | 0    | 0     | 3     |
| nlu             | 1918 | 3395  | 5391  |
| plan_and_search | 0    | 796   | 1120  |
| agent           | 51   | 13645 | 19119 |

### Failed turns (10, first 10)

- [dev-blender #2] 'the cheapest one' failed ['product']
    expected: {'product': 'B0855B5Z6F', 'tools': []}
    got     : product None products ['B0855B5Z6F', 'B0BMGSZMW9', 'B0GZ8VRB2G'] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'all_options', 'compare_refs': [], 'features': ['cheapest'], 'wants_more': False, 'mentioned': []}
    answer  : 'The cheapest option among the three is the Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701, which has a list price of $14.95.'
- [dev-blender #3] 'Is it dishwasher safe?' failed ['product']
    expected: {'product': 'B0855B5Z6F', 'tools': []}
    got     : product None products ['B0855B5Z6F', 'B0BMGSZMW9', 'B0GZ8VRB2G'] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'all_options', 'compare_refs': [], 'features': ['dishwasher safe'], 'wants_more': False, 'mentioned': []}
    answer  : 'Yes, the Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701 is dishwasher safe.'
- [dev-blender #6] 'compare it with the Ninja' failed ['products']
    expected: {'products': ['B0855B5Z6F', 'B0BT8QCPHZ'], 'tools': []}
    got     : product None products ['B0BT8QCPHZ', 'B0FRH7FG25'] browse False code_reply False tools []
    nlu     : {'intents': ['compare'], 'product_ref': 'none', 'compare_refs': [], 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'Sure! Here are some comparisons between the NutriBullet Special Edition NutriBullet Pro 900 - Watt Blender (White) and the Ninja Professional Plus Blender:\n\n- **Power**: The NutriBullet Pro 900 offers 900 watts of power '
- [dev-earbuds #5] 'And the JBL Vibe Buds, is it water resistant?' failed ['product']
    expected: {'product': 'B0BQPZ7DMV', 'tools': []}
    got     : product B0DW9B9L7G products [] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'none', 'compare_refs': [], 'features': ['water resistant'], 'wants_more': False, 'mentioned': ['B0DW9B9L7G']}
    answer  : 'The JBL Vibe Buds are not explicitly mentioned as being water-resistant in the provided information. However, many modern wireless earbuds often claim to be sweat and waterproof, which typically means they are water-resi'
- [dev-earbuds #6] 'Is it in stock in Saigon?' failed ['product', 'tools']
    expected: {'product': 'B0BQPZ7DMV', 'tools': [{'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0BQPZ7DMV', 'quantity': 1, 'preferred_hub': 'SG_HUB'}}]}
    got     : product B0DW9B9L7G products [] browse False code_reply False tools [{'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DW9B9L7G', 'quantity': 1, 'preferred_hub': 'SG_HUB'}}]
    nlu     : {'intents': ['stock_check'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'city': 'Saigon', 'mentioned': []}
    answer  : 'JBL Tune Buds 2 - Noise Cancelling Earbuds - Black stock: Hanoi 0, Da Nang 10, Ho Chi Minh City 117. 1 unit(s) can ship from Ho Chi Minh City. (This is availability only, not an order.)'
- [dev-multi-product #5] 'Does it have noise cancelling?' failed ['product']
    expected: {'product': 'B0DW9B9L7G', 'tools': []}
    got     : product None products [] browse False code_reply True tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'none', 'compare_refs': [], 'features': ['noise cancelling'], 'wants_more': False, 'mentioned': []}
    answer  : 'Which product do you mean? You can tell me its name.'
- [dev-multi-product #6] 'Can I get 2 shipped from Hanoi?' failed ['tools', 'total']
    expected: {'total': 104.99, 'product': 'B0DW9B9L7G', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DW9B9L7G', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DW9B9L7G', 'quantity': 2, 'preferred_hub': 'HN_HUB'}}]}
    got     : product B0DW9B9L7G products [] browse False code_reply False tools [{'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DW9B9L7G', 'quantity': 2, 'preferred_hub': 'HN_HUB'}}]
    nlu     : {'intents': ['stock_check'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'city': 'Hanoi', 'mentioned': []}
    answer  : 'JBL Tune Buds 2 - Noise Cancelling Earbuds - Black stock: Hanoi 0, Da Nang 10, Ho Chi Minh City 117. 2 unit(s) can ship from Ho Chi Minh City. (This is availability only, not an order.)'
- [dev-multi-product #13] 'Will my 16 inch laptop fit?' failed ['tools']
    expected: {'product': 'B0FC3Z6PRV', 'tools': []}
    got     : product B0FC3Z6PRV products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0FC3Z6PRV', 'destination_hub': 'HN_HUB', 'quantity': 1, 'promo_code': None}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'mentioned': ['B0FC3Z6PRV']}
    answer  : 'Osprey Ozone Laptop Backpack with Ventilated AirScape Backpanel, Black OS: 1 x $41.49 = $41.49. VAT $4.15, shipping $2.91 to Hanoi. Total: $48.55, delivery in 1-2 days.'
- [dev-new-apartment #9] 'back to the Shark vacuum, can I use VIP15 on it?' failed ['product', 'tools', 'total']
    expected: {'total': 82.83, 'product': 'B089TQB1RB', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B089TQB1RB', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'VIP15'}}]}
    got     : product None products [] browse True code_reply True tools []
    nlu     : {'intents': ['price_quote'], 'product_ref': 'new', 'compare_refs': [], 'product_name': 'Shark AZ2002 Vertex Powered Lift-Away Upright Vacuum with Du', 'features': [], 'wants_more': False, 'promo_code': 'VIP15', 'mentioned': ['B089TQB1RB']}
    answer  : 'I couldn\'t find an exact match for "Shark AZ2002 Vertex Powered Lift-Away Upright Vacuum with Du", but here are the closest products:\n1. Shark NV752 Rotator Powered Lift-Away TruePet Upright Vacuum with HEPA Filter,... -'
- [dev-new-apartment #10] 'what if I buy 2 vacuums then?' failed ['tools', 'total']
    expected: {'total': 139.92, 'product': 'B089TQB1RB', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B089TQB1RB', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}]}
    got     : product B089TQB1RB products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B089TQB1RB', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': None}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'mentioned': ['B089TQB1RB']}
    answer  : 'Shark AZ2002 Vertex Powered Lift-Away Upright Vacuum with DuoClean PowerFins,: 2 x $73.49 = $146.98. VAT $14.70, shipping $2.49 to Ho Chi Minh City. Total: $164.17, delivery in 1-2 days.'
