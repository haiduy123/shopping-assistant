## Conversations — dev (8 conversations, 70 turns)

| metric                                     | value          |
|--------------------------------------------|----------------|
| conversations fully correct (task success) |  37.5% (3/8)   |
| turns correct                              |  67.1% (47/70) |
| answers with ungrounded money amounts      | 2              |
| answers written by code (no LLM call)      |  21.4%         |
| HTTP / server errors                       | 0              |

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 2             | 100.0% |
| browse     | 4             | 100.0% |
| code_reply | 12            |  83.3% |
| product    | 48            |  68.8% |
| products   | 3             |  33.3% |
| tools      | 70            |  82.9% |
| total      | 19            |  47.4% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 5772 | 12713 | 18764 |
| nlu             | 1234 | 2856  | 3645  |
| plan_and_search | 1273 | 1948  | 2430  |
| agent           | 2996 | 9782  | 17639 |

### Failed turns (23, first 23)

- [dev-tent #5] 'Can I get 10 from Da Nang?' failed ['tools']
    expected: {'product': 'B0DSLZBQYR', 'tools': [{'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DSLZBQYR', 'quantity': 10, 'preferred_hub': 'DN_HUB'}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'DN_HUB', 'quantity': 10, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DSLZBQYR', 'quantity': 10, 'preferred_hub': 'DN_HUB'}}]
    nlu     : {'intents': ['price_quote', 'stock_check'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 10, 'city': 'Da Nang', 'mentioned': []}
    answer  : 'Unfortunately, we do not have enough inventory to fulfill your request for 10 units of the Big Agnes Copper Spur UL - Backpacking Tent from Da Nang. We recommend shipping from Hanoi (HN_HUB) as it has sufficient stock av'
- [dev-blender #4] 'And the NutriBullet Pro 900?' failed ['code_reply']
    expected: {'code_reply': True, 'tools': []}
    got     : product B0855B5Z6F products [] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'last', 'compare_refs': [], 'features': ['dual-blade', 'powerful'], 'wants_more': False, 'mentioned': []}
    answer  : 'I\'m sorry, but I couldn\'t find any product matching the title "NutriBullet Pro 900" in the available options. Could you please provide more details or confirm the correct product name?'
- [dev-blender #5] 'the Special Edition one' failed ['product']
    expected: {'product': 'B0BT8QCPHZ', 'tools': []}
    got     : product B0855B5Z6F products [] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'last', 'compare_refs': [], 'product_name': 'Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701', 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'I found 1 product that matches:\n\n  * Ninja BN751 Professional Plus DUO Blender, 1400 Peak Watts, 3 Auto-IQ Programs for Smoothies, Frozen Drinks & Nutrient Extractions, 72-oz. Total Crushing Pitcher & (2) 24 oz. To-Go Cu'
- [dev-blender #6] 'compare it with the Ninja' failed ['products']
    expected: {'products': ['B0855B5Z6F', 'B0BT8QCPHZ'], 'tools': []}
    got     : product None products ['B0855B5Z6F', 'B0BMGSZMW9', 'B0GZ8VRB2G'] browse False code_reply False tools []
    nlu     : {'intents': ['compare'], 'product_ref': 'none', 'compare_refs': ['option_1'], 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : "Sure, let's compare the Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701 with the Ninja BN751 Professional Plus DUO Blender, 1400 Peak Watts, 3 Auto-IQ Programs for Smoothies, Frozen Drinks & Nutrient"
- [dev-blender #7] 'How much is the NutriBullet to Saigon with code SAVE5?' failed ['product', 'tools', 'total']
    expected: {'total': 57.82, 'product': 'B0BT8QCPHZ', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BT8QCPHZ', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'SAVE5'}}]}
    got     : product B0855B5Z6F products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0855B5Z6F', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'SAVE5'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'city': 'SG_HUB', 'promo_code': 'SAVE5', 'mentioned': []}
    answer  : 'With the code SAVE5 applied, the total cost for the Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701 to Saigon would be $18.49. This includes a subtotal of $14.95 before applying the discount, plus $1'
- [dev-blender #8] 'what about 2 of them with VIP15' failed ['product', 'tools', 'total']
    expected: {'total': 107.01, 'product': 'B0BT8QCPHZ', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BT8QCPHZ', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}]}
    got     : product None products ['B0855B5Z6F', 'B0BMGSZMW9', 'B0GZ8VRB2G'] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0855B5Z6F', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}, {'name': 'calculate_price_quote', 'args': {'product_id': 'B0BMGSZMW9', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}, {'name': 'calculate_price_quote', 'args': {'product_id': 'B0GZ8VRB2G', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'all_options', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'promo_code': 'VIP15', 'mentioned': []}
    answer  : 'The total cost for purchasing 2 Ninja Professional Plus Blenders, Auto-iQ, 1400W, 72oz Pitcher, BN701 with the VIP15 promotion code is $35.49. This includes a subtotal of $29.9 after applying the code, plus $2.99 for VAT'
- [dev-blender #9] 'and SUMMER20?' failed ['product', 'tools', 'total']
    expected: {'total': 125.14, 'product': 'B0BT8QCPHZ', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BT8QCPHZ', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'SUMMER20'}}]}
    got     : product B0855B5Z6F products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0855B5Z6F', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'SUMMER20'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'promo_code': 'SUMMER20', 'mentioned': []}
    answer  : 'Unfortunately, the SUMMER20 promotion has expired. Therefore, we will not be able to offer any discount using this code. The total cost for purchasing 2 Ninja Professional Plus Blenders, Auto-iQ, 1400W, 72oz Pitcher, BN7'
- [dev-orders #3] 'Where is my order?' failed ['code_reply', 'tools']
    expected: {'code_reply': True, 'tools': []}
    got     : product None products [] browse False code_reply False tools [{'name': 'get_order_status', 'args': {'order_id': 'ORD654943'}}]
    nlu     : {'intents': ['order_status'], 'product_ref': 'none', 'compare_refs': [], 'features': [], 'wants_more': False, 'order_id': 'ORD654943', 'mentioned': []}
    answer  : 'Your order ORD654943 is currently being shipped to Ho Chi Minh City. It contains two items: 2 x Nike Varsity Elite Backpack (32L), White/Black/Metallic Gold. The estimated delivery date is October 2nd, 2026. The tracking'
- [dev-multi-product #4] 'I also need earbuds for the trip. Tell me about the JBL Tune Buds 2' failed ['product']
    expected: {'product': 'B0DW9B9L7G', 'tools': []}
    got     : product None products [] browse True code_reply True tools []
    nlu     : {'intents': ['browse'], 'product_ref': 'new', 'compare_refs': [], 'product_name': 'JBL Tune Buds 2', 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'Here are options for JBL Tune Buds 2:\n1. JBL Tune Buds 2 - Noise Cancelling Earbuds - Black - $45.49\n2. JBL Tune Buds - Noise Cancelling Earbuds - Black - $35.99\n3. JBL Vibe Buds - True Wireless Earbuds - Black - $22.95\n'
- [dev-multi-product #5] 'Does it have noise cancelling?' failed ['product']
    expected: {'product': 'B0DW9B9L7G', 'tools': []}
    got     : product None products ['B0DW9B9L7G', 'B0C1QWWZR4', 'B0BQPZ7DMV'] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'all_options', 'compare_refs': [], 'features': ['noise cancelling'], 'wants_more': False, 'mentioned': []}
    answer  : 'Yes, the JBL Tune Buds 2 - Noise Cancelling Earbuds - Black feature adaptive noise cancelling technology. This means they can help you block out unwanted sounds and focus on the ones you want to hear.'
- [dev-multi-product #6] 'Can I get 2 shipped from Hanoi?' failed ['product', 'tools', 'total']
    expected: {'total': 104.99, 'product': 'B0DW9B9L7G', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DW9B9L7G', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DW9B9L7G', 'quantity': 2, 'preferred_hub': 'HN_HUB'}}]}
    got     : product None products ['B0DW9B9L7G', 'B0C1QWWZR4', 'B0BQPZ7DMV'] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DW9B9L7G', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DW9B9L7G', 'quantity': 2, 'preferred_hub': 'HN_HUB'}}, {'name': 'calculate_price_quote', 'args': {'product_id': 'B0C1QWWZR4', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0C1QWWZR4', 'quantity': 2, 'preferred_hub': 'HN_HUB'}}, {'name': 'calculate_price_quote', 'args': {'product_id': 'B0BQPZ7DMV', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0BQPZ7DMV', 'quantity': 2, 'preferred_hub': 'HN_HUB'}}]
    nlu     : {'intents': ['price_quote', 'stock_check'], 'product_ref': 'all_options', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'city': 'Hanoi', 'mentioned': []}
    answer  : 'The JBL Tune Buds 2 - Noise Cancelling Earbuds - Black is currently available in stock in Hanoi and other hubs but not enough to fulfill the request for 2 units. Therefore, we recommend shipping from Ho Chi Minh City (SG'
- [dev-multi-product #7] 'Something different: do you have the Fritaire air fryer?' failed ['product']
    expected: {'product': 'B0D2Y6SRKY', 'tools': []}
    got     : product None products [] browse True code_reply True tools []
    nlu     : {'intents': ['browse'], 'product_ref': 'new', 'compare_refs': [], 'product_name': 'Fritaire air fryer', 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'Here are options for Fritaire air fryer:\n1. Fritaire Glass Air Fryer Non Toxic, 9-in-1 Pro, Rotisserie, Self Cleaning - $37.95\n2. FRIGIDAIRE 1.2 cu ft Microwave, Digital Air Fryer, Convection Oven, Combo-Fry... - $33.95\n'
- [dev-multi-product #8] 'Is it easy to clean?' failed ['product']
    expected: {'product': 'B0D2Y6SRKY', 'tools': []}
    got     : product None products ['B0D2Y6SRKY', 'B08FFG5WGP', 'B0D98VT7VX'] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'all_options', 'compare_refs': [], 'features': ['cleaning'], 'wants_more': False, 'mentioned': []}
    answer  : 'The Fritaire Glass Air Fryer Non Toxic, 9-in-1 Pro, Rotisserie, Self Cleaning is designed to be easy to clean. It features a non-toxic material that keeps food away from direct plastic contact during cooking. Additionall'
- [dev-multi-product #9] 'How much for 2 to Ho Chi Minh City?' failed ['product', 'tools', 'total']
    expected: {'total': 85.91, 'product': 'B0D2Y6SRKY', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0D2Y6SRKY', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': None}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': None}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'city': 'Ho Chi Minh City', 'mentioned': []}
    answer  : 'For 2 units of the Big Agnes Copper Spur UL - Backpacking Tent to Ho Chi Minh City (SG_HUB), the total cost including tax and shipping would be $108.13. The estimated delivery time is 1-2 days.'
- [dev-multi-product #10] 'Going back to the Big Agnes tent, is it in stock in Da Nang?' failed ['tools']
    expected: {'product': 'B0DSLZBQYR', 'tools': [{'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DSLZBQYR', 'quantity': 1, 'preferred_hub': 'DN_HUB'}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DSLZBQYR', 'quantity': 2, 'preferred_hub': 'DN_HUB'}}]
    nlu     : {'intents': ['stock_check'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'city': 'Da Nang', 'mentioned': []}
    answer  : 'The Big Agnes Copper Spur UL - Backpacking Tent is currently in stock at Da Nang Hub (DN_HUB) with a total quantity of 5 units. To fulfill your request for 2 units, we recommend shipping from Da Nang (DN_HUB). This optio'
- [dev-multi-product #11] 'And how much were the JBL Tune Buds 2 to Hanoi?' failed ['product', 'tools', 'total']
    expected: {'total': 53.24, 'product': 'B0DW9B9L7G', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DW9B9L7G', 'destination_hub': 'HN_HUB', 'quantity': 1, 'promo_code': None}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': None}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'city': 'Hanoi', 'mentioned': []}
    answer  : 'The JBL Tune Buds 2 are available in stock at Hanoi Hub (HN_HUB) with a total quantity of 162 units. For 2 units, the total cost including tax and shipping would be $107.52. The estimated delivery time is 1-2 days.'
- [dev-multi-product #12] 'One more thing, I need a backpack for my laptop. Tell me about the Osprey Ozone' failed ['product']
    expected: {'product': 'B0FC3Z6PRV', 'tools': []}
    got     : product None products [] browse True code_reply True tools []
    nlu     : {'intents': ['browse'], 'product_ref': 'new', 'compare_refs': [], 'product_name': 'Osprey Ozone backpack', 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'Here are options for Osprey Ozone backpack:\n1. Osprey Ozone Laptop Backpack with Ventilated AirScape Backpanel, Black OS - $41.49\n2. Osprey Daylite Expandable 26+6 Travel Pack, Black OS - $21.49\n3. BAODINI Small UV Prote'
- [dev-multi-product #13] 'Will my 16 inch laptop fit?' failed ['product']
    expected: {'product': 'B0FC3Z6PRV', 'tools': []}
    got     : product None products ['B0FC3Z6PRV', 'B0CN1JCRSD', 'B09B1QV5GF'] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'all_options', 'compare_refs': [], 'features': ['fits laptops'], 'wants_more': False, 'mentioned': []}
    answer  : 'Yes, the Osprey Ozone Laptop Backpack with Ventilated AirScape Backpanel, Black OS fits laptops.'
- [dev-multi-product #14] 'I have a code SAVE5. How much is it to Hanoi?' failed ['product', 'tools', 'total']
    expected: {'total': 43.05, 'product': 'B0FC3Z6PRV', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0FC3Z6PRV', 'destination_hub': 'HN_HUB', 'quantity': 1, 'promo_code': 'SAVE5'}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': 'SAVE5'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'city': 'HN_HUB', 'promo_code': 'SAVE5', 'mentioned': []}
    answer  : 'I can check the exact price for you: just ask.'
- [dev-multi-product #15] 'Can I use SAVE5 on the Fritaire air fryer too?' failed ['product', 'tools', 'total']
    expected: {'total': 43.65, 'product': 'B0D2Y6SRKY', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0D2Y6SRKY', 'destination_hub': 'HN_HUB', 'quantity': 1, 'promo_code': 'SAVE5'}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': 'SAVE5'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'promo_code': 'SAVE5', 'mentioned': []}
    answer  : 'Unfortunately, the Fritaire air fryer is not listed as a product in the provided data. Therefore, we do not have pricing or availability information for the Fritaire air fryer. Please check the official website or contac'
- [dev-multi-product #16] 'Compare the backpack with the earbuds' failed ['products']
    expected: {'products': ['B0DW9B9L7G', 'B0FC3Z6PRV'], 'tools': []}
    got     : product None products [] browse False code_reply True tools []
    nlu     : {'intents': ['compare'], 'product_ref': 'none', 'compare_refs': ['option_1', 'option_2'], 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'Which products would you like to compare? You can name them or pick numbers from a list.'
- [dev-multi-product #17] 'Back to the first thing I asked about: the Big Agnes tent. How much is it to Hanoi?' failed ['tools', 'total']
    expected: {'total': 54.51, 'product': 'B0DSLZBQYR', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'HN_HUB', 'quantity': 1, 'promo_code': None}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': 'SAVE5'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'city': 'Hanoi', 'mentioned': []}
    answer  : 'The Big Agnes Copper Spur UL - Backpacking Tent costs $102.02 when shipped to Hanoi. This includes a subtotal of $91.90, a discount of $5.00, VAT at 10% which amounts to $8.69, and shipping fees totaling $6.43. The tent '
- [dev-new-apartment #9] 'back to the Shark vacuum, can I use VIP15 on it?' failed ['total']
    expected: {'total': 82.83, 'product': 'B089TQB1RB', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B089TQB1RB', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'VIP15'}}]}
    got     : product B089TQB1RB products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B089TQB1RB', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'VIP15'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'promo_code': 'VIP15', 'mentioned': ['B089TQB1RB']}
    answer  : 'Unfortunately, the VIP15 promotion requires a minimum subtotal of $100.00 before applying any discount codes. Since the subtotal for the Shark AZ2002 Vacuum is currently $73.49, the promotion has not been met. Therefore,'
