## Conversations — dev (8 conversations, 70 turns)

| metric                                     | value          |
|--------------------------------------------|----------------|
| conversations fully correct (task success) |  50.0% (4/8)   |
| turns correct                              |  80.0% (56/70) |
| answers with ungrounded money amounts      | 1              |
| answers written by code (no LLM call)      |  20.0%         |
| HTTP / server errors                       | 0              |

### Checks

| check      | turns checked | passed |
|------------|---------------|--------|
| answer_has | 2             | 100.0% |
| browse     | 4             | 100.0% |
| code_reply | 12            |  91.7% |
| product    | 48            |  85.4% |
| products   | 3             |  66.7% |
| tools      | 70            |  92.9% |
| total      | 20            |  60.0% |

### Latency per turn (ms)

| stage           | p50  | p95   | max   |
|-----------------|------|-------|-------|
| total (client)  | 8214 | 18273 | 49040 |
| nlu             | 1555 | 3250  | 4621  |
| plan_and_search | 1378 | 2305  | 2822  |
| agent           | 5594 | 16521 | 47981 |

### Failed turns (14, first 14)

- [dev-tent #5] 'Can I get 10 from Da Nang?' failed ['total']
    expected: {'total': 538.25, 'product': 'B0DSLZBQYR', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'DN_HUB', 'quantity': 10, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DSLZBQYR', 'quantity': 10, 'preferred_hub': 'DN_HUB'}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'DN_HUB', 'quantity': 10, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DSLZBQYR', 'quantity': 10, 'preferred_hub': 'DN_HUB'}}]
    nlu     : {'intents': ['price_quote', 'stock_check'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 10, 'city': 'Da Nang', 'mentioned': []}
    answer  : 'Unfortunately, we do not have enough inventory to fulfill your request for 10 units of the Big Agnes Copper Spur UL - Backpacking Tent from Da Nang. We recommend shipping from Hanoi (HN_HUB) as it has sufficient stock av'
- [dev-blender #4] 'And the NutriBullet Pro 900?' failed ['code_reply']
    expected: {'code_reply': True, 'tools': []}
    got     : product B0855B5Z6F products [] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'last', 'compare_refs': [], 'features': ['dual-blade', 'powerful'], 'wants_more': False, 'mentioned': []}
    answer  : "I'm sorry, but I couldn't find any product matching those specifications. Could you please provide more details or confirm the exact model number?"
- [dev-blender #5] 'the Special Edition one' failed ['product']
    expected: {'product': 'B0BT8QCPHZ', 'tools': []}
    got     : product None products [] browse True code_reply True tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'last', 'compare_refs': [], 'product_name': 'Special Edition Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701', 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'I couldn\'t find an exact match for "Special Edition Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701", but here are the closest products:\n1. Ninja BN751 Professional Plus DUO Blender, 1400 Peak Watts,'
- [dev-blender #6] 'compare it with the Ninja' failed ['products']
    expected: {'products': ['B0855B5Z6F', 'B0BT8QCPHZ'], 'tools': []}
    got     : product None products ['B0BMGSZMW9', 'B0GZ8VRB2G', 'B0855B5Z6F'] browse False code_reply False tools []
    nlu     : {'intents': ['compare'], 'product_ref': 'none', 'compare_refs': ['option_3'], 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : "Sure! Let's compare the Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701 with the Ninja BN751 Professional Plus DUO Blender, 1400 Peak Watts, 3 Auto-IQ Programs...\n1. **Power**: Both have similar powe"
- [dev-blender #7] 'How much is the NutriBullet to Saigon with code SAVE5?' failed ['product', 'tools', 'total']
    expected: {'total': 57.82, 'product': 'B0BT8QCPHZ', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BT8QCPHZ', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'SAVE5'}}]}
    got     : product B0855B5Z6F products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0855B5Z6F', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'SAVE5'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'city': 'SG_HUB', 'promo_code': 'SAVE5', 'mentioned': []}
    answer  : 'With the code SAVE5 applied, the total cost for the Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701 to Saigon via SGD_HUB would be $18.49. This includes a subtotal of $14.95 before applying the disco'
- [dev-blender #8] 'what about 2 of them with VIP15' failed ['product', 'tools', 'total']
    expected: {'total': 107.01, 'product': 'B0BT8QCPHZ', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BT8QCPHZ', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}]}
    got     : product None products ['B0BMGSZMW9', 'B0GZ8VRB2G', 'B0855B5Z6F'] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BMGSZMW9', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}, {'name': 'calculate_price_quote', 'args': {'product_id': 'B0GZ8VRB2G', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}, {'name': 'calculate_price_quote', 'args': {'product_id': 'B0855B5Z6F', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'VIP15'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'all_options', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'promo_code': 'VIP15', 'mentioned': []}
    answer  : 'For two Ninja Professional Plus Blenders, Auto-iQ, 1400W, 72oz Pitcher, BN701 with the VIP15 promotion:\n\n1. **Product:** Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701BLBRN\n   - Price: $38.49 per un'
- [dev-blender #9] 'and SUMMER20?' failed ['product', 'tools', 'total']
    expected: {'total': 125.14, 'product': 'B0BT8QCPHZ', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0BT8QCPHZ', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'SUMMER20'}}]}
    got     : product B0855B5Z6F products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0855B5Z6F', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': 'SUMMER20'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'promo_code': 'SUMMER20', 'mentioned': []}
    answer  : 'The Ninja Professional Plus Blender, Auto-iQ, 1400W, 72oz Pitcher, BN701 with the SUMMER20 promotion has expired. Therefore, the total cost remains unchanged at $35.49, including a subtotal of $29.90 before applying the '
- [dev-multi-product #6] 'Can I get 2 shipped from Hanoi?' failed ['total']
    expected: {'total': 104.99, 'product': 'B0DW9B9L7G', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DW9B9L7G', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DW9B9L7G', 'quantity': 2, 'preferred_hub': 'HN_HUB'}}]}
    got     : product B0DW9B9L7G products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DW9B9L7G', 'destination_hub': 'HN_HUB', 'quantity': 2, 'promo_code': None}}, {'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DW9B9L7G', 'quantity': 2, 'preferred_hub': 'HN_HUB'}}]
    nlu     : {'intents': ['price_quote', 'stock_check'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'city': 'Hanoi', 'mentioned': []}
    answer  : 'Unfortunately, we do not have enough inventory to fulfill your request for two units of JBL Tune Buds 2 - Noise Cancelling Earbuds - Black to be shipped from Hanoi. We recommend shipping from Ho Chi Minh City (SG_HUB) in'
- [dev-multi-product #8] 'Is it easy to clean?' failed ['product']
    expected: {'product': 'B0D2Y6SRKY', 'tools': []}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools []
    nlu     : {'intents': ['product_info'], 'product_ref': 'first_discussed', 'compare_refs': [], 'features': ['cleaning instructions'], 'wants_more': False, 'mentioned': []}
    answer  : 'The Fritaire Glass Air Fryer Non Toxic, 9-in-1 Pro, Rotisserie, Self-Cleaning is relatively easy to clean. Here’s how:\n\n1. **Cleaning Instructions**: \n   - Remove any food residue before washing.\n   - Wipe down the exter'
- [dev-multi-product #9] 'How much for 2 to Ho Chi Minh City?' failed ['product', 'tools', 'total']
    expected: {'total': 85.91, 'product': 'B0D2Y6SRKY', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0D2Y6SRKY', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': None}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0DSLZBQYR', 'destination_hub': 'SG_HUB', 'quantity': 2, 'promo_code': None}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'quantity': 2, 'city': 'Ho Chi Minh City', 'mentioned': []}
    answer  : 'For two units of the Big Agnes Copper Spur UL - Backpacking Tent to be shipped to Ho Chi Minh City, the total cost would be $108.13. This includes a subtotal of $91.9, plus VAT of $9.19, and shipping fee of $7.04. The es'
- [dev-multi-product #10] 'Going back to the Big Agnes tent, is it in stock in Da Nang?' failed ['tools']
    expected: {'product': 'B0DSLZBQYR', 'tools': [{'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DSLZBQYR', 'quantity': 1, 'preferred_hub': 'DN_HUB'}}]}
    got     : product B0DSLZBQYR products [] browse False code_reply False tools [{'name': 'check_multi_warehouse_stock', 'args': {'product_id': 'B0DSLZBQYR', 'quantity': 2, 'preferred_hub': 'DN_HUB'}}]
    nlu     : {'intents': ['stock_check'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'city': 'Da Nang', 'mentioned': ['B0DSLZBQYR']}
    answer  : 'The Big Agnes Copper Spur UL - Backpacking Tent is currently in stock at Da Nang Hub (DN_HUB). You can purchase two units here. Total available quantity is 167 units.'
- [dev-multi-product #12] 'One more thing, I need a backpack for my laptop. Tell me about the Osprey Ozone' failed ['product']
    expected: {'product': 'B0FC3Z6PRV', 'tools': []}
    got     : product None products [] browse True code_reply True tools []
    nlu     : {'intents': ['browse'], 'product_ref': 'new', 'compare_refs': [], 'product_name': 'Osprey Ozone', 'features': [], 'wants_more': False, 'mentioned': []}
    answer  : 'Here are options for Osprey Ozone:\n1. Osprey Ozone Laptop Backpack with Ventilated AirScape Backpanel, Black OS - $41.49\n2. Osprey Daylite Expandable 26+6 Travel Pack, Black OS - $21.49\n3. Indoor Electric Portable Space '
- [dev-multi-product #15] 'Can I use SAVE5 on the Fritaire air fryer too?' failed ['total']
    expected: {'total': 43.65, 'product': 'B0D2Y6SRKY', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0D2Y6SRKY', 'destination_hub': 'HN_HUB', 'quantity': 1, 'promo_code': 'SAVE5'}}]}
    got     : product B0D2Y6SRKY products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B0D2Y6SRKY', 'destination_hub': 'HN_HUB', 'quantity': 1, 'promo_code': 'SAVE5'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'promo_code': 'SAVE5', 'mentioned': ['B0D2Y6SRKY']}
    answer  : 'Unfortunately, the Fritaire Glass Air Fryer Non Toxic, 9-in-1 Pro, Rotisserie, Self Cleaning does not qualify for the SAVE5 promotion since its current subtotal is below the minimum required amount of $40.00. Therefore, '
- [dev-new-apartment #9] 'back to the Shark vacuum, can I use VIP15 on it?' failed ['total']
    expected: {'total': 82.83, 'product': 'B089TQB1RB', 'tools': [{'name': 'calculate_price_quote', 'args': {'product_id': 'B089TQB1RB', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'VIP15'}}]}
    got     : product B089TQB1RB products [] browse False code_reply False tools [{'name': 'calculate_price_quote', 'args': {'product_id': 'B089TQB1RB', 'destination_hub': 'SG_HUB', 'quantity': 1, 'promo_code': 'VIP15'}}]
    nlu     : {'intents': ['price_quote'], 'product_ref': 'last', 'compare_refs': [], 'features': [], 'wants_more': False, 'promo_code': 'VIP15', 'mentioned': ['B089TQB1RB']}
    answer  : 'Unfortunately, the current subtotal for the Shark AZ2002 Vertex Powered Lift-Away Upright Vacuum with DuoClean PowerFins is below the minimum required amount of $100.00 to apply the VIP15 promotion. Therefore, the discou'
