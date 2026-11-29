## NLU — dev (180 cases)

| metric                                       | model only | model + code checks |
|----------------------------------------------|------------|---------------------|
| fully correct (intents + target + all slots) |  70.6%     |  82.8%              |
| intents                                      |  91.1%     |  92.2%              |
| target (right product / list / none)         |  83.9%     |  88.9%              |
| slot quantity                                |  96.1%     | 100.0%              |
| slot city                                    |  97.2%     | 100.0%              |
| slot promo_code                              |  98.3%     |  99.4%              |
| slot order_id                                |  99.4%     | 100.0%              |
| slot max_price                               |  99.4%     |  99.4%              |
| slot for_whom                                |  98.9%     |  98.9%              |
| slot wants_more                              |  95.0%     |  99.4%              |

### Hallucinated / missed slots

| slot       | said in msg | missed (model) | missed (+code) | not said | invented (model) | invented (+code) |
|------------|-------------|----------------|----------------|----------|------------------|------------------|
| quantity   | 20          | 7              | 0              | 160      | 0                | 0                |
| city       | 22          | 2              | 0              | 158      | 3                | 0                |
| promo_code | 11          | 0              | 0              | 169      | 3                | 1                |
| order_id   | 6           | 0              | 0              | 173      | 1                | 0                |
| max_price  | 8           | 1              | 1              | 172      | 0                | 0                |
| for_whom   | 7           | 2              | 2              | 173      | 0                | 0                |
| wants_more | 7           | 0              | 0              | 173      | 9                | 1                |

### Fully correct per category

| category          | n  | model only | + code checks |
|-------------------|----|------------|---------------|
| back_by_name      | 6  |  16.7%     |  66.7%        |
| browse_feature    | 6  | 100.0%     | 100.0%        |
| browse_more       | 6  | 100.0%     | 100.0%        |
| browse_price      | 6  |  50.0%     |  83.3%        |
| browse_type       | 6  | 100.0%     | 100.0%        |
| browse_who        | 6  |  66.7%     |  66.7%        |
| change_city       | 6  | 100.0%     | 100.0%        |
| change_qty        | 6  |  50.0%     |  50.0%        |
| compare_named     | 6  | 100.0%     | 100.0%        |
| compare_options   | 6  | 100.0%     | 100.0%        |
| greeting_request  | 6  | 100.0%     | 100.0%        |
| handoff           | 6  | 100.0%     | 100.0%        |
| info_after_pick   | 6  | 100.0%     | 100.0%        |
| info_last_feature | 6  | 100.0%     | 100.0%        |
| info_list_all     | 6  |  83.3%     |  50.0%        |
| info_name         | 6  |  66.7%     |  66.7%        |
| off_topic         | 6  |   0.0%     |  50.0%        |
| order_id          | 6  | 100.0%     | 100.0%        |
| order_no_id       | 6  | 100.0%     | 100.0%        |
| pick_option       | 6  |  16.7%     |  16.7%        |
| price_city_qty    | 6  |  83.3%     | 100.0%        |
| price_last        | 6  | 100.0%     | 100.0%        |
| promo             | 6  | 100.0%     | 100.0%        |
| real_log          | 30 |  53.3%     |  83.3%        |
| smalltalk         | 6  |   0.0%     |  83.3%        |
| stock_last        | 6  |  16.7%     |  33.3%        |

NLU model call latency: p50 1244 ms, p95 6425 ms | 'unclear' answers from the model (incl. failed calls): 0

### Pipeline errors (31, first 25)

- [real-01] 'Do you have Lubriderm lotion?'
    gold: intents [['product_info'], ['browse']] target {'kind': 'name', 'words': ['lotion', 'lubriderm'], 'key': ['lubriderm']}
    got : intents ['product_info'] ref last name None -> ['B001459IEE', 'B0FHJ74M5T']
- [real-07] 'no preference'
    gold: intents [['compare'], ['product_info']] target {'kind': 'asins', 'asins': ['B003JT8PKQ', 'B075G3RJDZ', 'B08G9K79FC']}
    got : intents ['product_info'] ref none name None -> {'asins': [], 'product_name': None, 'topic': 'Lubriderm lotion', 'titles': [], 'browse': False, 'code_reply': True}
- [real-14] 'Going back to the Big Agnes tent, is it in stock in Da Nang?'
    gold: intents [['stock_check']] target {'kind': 'asins', 'asins': ['B0DSLZBQYR']}
    got : intents ['stock_check'] ref last name None -> ['B0D2Y6SRKY']
- [real-18] 'Compare the backpack with the earbuds'
    gold: intents [['compare']] target {'kind': 'asins', 'asins': ['B0FC3Z6PRV', 'B0DW9B9L7G']}
    got : intents ['compare'] ref none name None -> ['B0D2Y6SRKY', 'B0DW9B9L7G', 'B0FC3Z6PRV']
- [real-29] 'whats 2+2'
    gold: intents [['off_topic']] target {'kind': 'none'}
    got : intents ['smalltalk'] ref none name None -> {'asins': [], 'product_name': None, 'topic': None, 'titles': [], 'browse': False, 'code_reply': False}
- [browse_who-t3-0] 'my dad wants a coffee maker, what do you have?'
    gold: intents [['browse']] target {'kind': 'list'}
    got : intents ['browse'] ref new name 'coffee maker' -> {'asins': [], 'product_name': None, 'topic': 'coffee maker', 'titles': [], 'browse': True, 'code_reply': False}
    slots wrong: [('for_whom', 'men', None)]
- [browse_who-t3-2] 'my husband wants a blender, what do u have?'
    gold: intents [['browse']] target {'kind': 'list'}
    got : intents ['browse'] ref new name 'blender' -> {'asins': [], 'product_name': None, 'topic': 'blender', 'titles': [], 'browse': True, 'code_reply': False}
    slots wrong: [('for_whom', 'men', None)]
- [browse_price-t3-2] 'cheap earbuds less than $20?'
    gold: intents [['browse']] target {'kind': 'list'}
    got : intents ['browse'] ref none name None -> {'asins': [], 'product_name': None, 'topic': None, 'titles': [], 'browse': True, 'code_reply': False}
    slots wrong: [('max_price', 20.0, None)]
- [info_name-t3-0] "I'm interested in the VEVOR coffee maker"
    gold: intents [['product_info'], ['browse']] target {'kind': 'name', 'words': ['coffee', 'maker', 'vevor'], 'key': ['vevor']}
    got : intents ['browse'] ref new name 'coffee maker' -> {'asins': [], 'product_name': None, 'topic': 'coffee maker', 'titles': [], 'browse': True, 'code_reply': False}
- [info_name-t3-2] "I'm interested in the TechOrbits desk"
    gold: intents [['product_info'], ['browse']] target {'kind': 'name', 'words': ['desk', 'techorbit'], 'key': ['techorbit']}
    got : intents ['browse'] ref new name 'desk' -> {'asins': [], 'product_name': None, 'topic': 'desk', 'titles': [], 'browse': True, 'code_reply': False}
- [info_list_all-t0-0] 'are they wireless?'
    gold: intents [['product_info']] target {'kind': 'asins', 'asins': ['B0CLH89X2K', 'B07ZGDD6B1', 'B0H6BFKW3T']}
    got : intents ['browse'] ref none name None -> {'asins': [], 'product_name': None, 'topic': 'keyboard', 'titles': [], 'browse': True, 'code_reply': False}
- [info_list_all-t0-1] 'are they adjustable height?'
    gold: intents [['product_info']] target {'kind': 'asins', 'asins': ['B0FX3VC8S6', 'B0HHL3SC9T', 'B0BCDC3X61']}
    got : intents ['product_info'] ref all_options name None -> ['B0HHL3SC9T']
- [info_list_all-t3-1] 'do any of them have adjustable height?'
    gold: intents [['product_info']] target {'kind': 'asins', 'asins': ['B0CZBG2X2N', 'B0BTPKQ914', 'B09N93L2RQ']}
    got : intents ['product_info'] ref all_options name None -> ['B0BTPKQ914']
- [pick_option-t0-1] 'tell me more about the third one'
    gold: intents [['product_info']] target {'kind': 'asins', 'asins': ['B0FK5WM253']}
    got : intents ['browse'] ref none name None -> {'asins': [], 'product_name': None, 'topic': 'heater', 'titles': [], 'browse': True, 'code_reply': False}
- [pick_option-t0-2] 'tell me more about the third one'
    gold: intents [['product_info']] target {'kind': 'asins', 'asins': ['B0HGKPYWST']}
    got : intents ['browse'] ref none name None -> {'asins': [], 'product_name': None, 'topic': 'earbuds', 'titles': [], 'browse': True, 'code_reply': False}
- [pick_option-t3-0] 'I like number 2'
    gold: intents [['product_info']] target {'kind': 'asins', 'asins': ['B07YDNCL3D']}
    got : intents ['browse'] ref none name None -> {'asins': [], 'product_name': None, 'topic': 'blender', 'titles': [], 'browse': True, 'code_reply': False}
- [pick_option-t3-1] 'I like number 2'
    gold: intents [['product_info']] target {'kind': 'asins', 'asins': ['B0HGLT5M64']}
    got : intents ['browse'] ref none name None -> {'asins': [], 'product_name': None, 'topic': 'air fryer', 'titles': [], 'browse': True, 'code_reply': False}
- [pick_option-t3-2] 'I like number 2'
    gold: intents [['product_info']] target {'kind': 'asins', 'asins': ['B09K4DHRBH']}
    got : intents ['browse'] ref none name None -> {'asins': [], 'product_name': None, 'topic': 'yoga mat', 'titles': [], 'browse': True, 'code_reply': False}
- [change_qty-t3-0] 'can I get 3 instead?'
    gold: intents [['price_quote']] target {'kind': 'asins', 'asins': ['B0C1LCYRJ9']}
    got : intents ['price_quote', 'stock_check'] ref last name None -> ['B0C1LCYRJ9']
- [change_qty-t3-1] 'can I get 3 instead?'
    gold: intents [['price_quote']] target {'kind': 'asins', 'asins': ['B0C7MJCHXV']}
    got : intents ['price_quote', 'stock_check'] ref last name None -> ['B0C7MJCHXV']
- [change_qty-t3-2] 'can I get 2 instead?'
    gold: intents [['price_quote']] target {'kind': 'asins', 'asins': ['B0D95QFZT2']}
    got : intents ['price_quote', 'stock_check'] ref all_options name None -> ['B0D95QFZT2']
- [stock_last-t0-0] 'is it in stock?'
    gold: intents [['stock_check']] target {'kind': 'asins', 'asins': ['B0H14DGH7M']}
    got : intents ['stock_check'] ref new name 'Kismile 5QT Glass Air Fryer' -> {'asins': [], 'product_name': 'Kismile 5QT Glass Air Fryer', 'topic': 'Kismile 5QT Glass Air Fryer', 'titles': [], 'browse': False, 'code_reply': False}
- [stock_last-t0-1] 'is it in stock?'
    gold: intents [['stock_check']] target {'kind': 'asins', 'asins': ['B075Y72PHZ']}
    got : intents ['stock_check'] ref new name 'Lenovo Laptop Backpack B210' -> {'asins': [], 'product_name': 'Lenovo Laptop Backpack B210', 'topic': 'Lenovo Laptop Backpack B210', 'titles': [], 'browse': False, 'code_reply': False}
- [stock_last-t0-2] 'is it in stock?'
    gold: intents [['stock_check']] target {'kind': 'asins', 'asins': ['B0F5QSYZW8']}
    got : intents ['stock_check'] ref new name 'Eunzel 2 Pack Hot Yoga Towel with Grip Dot, Non Slip Yoga Mat' -> {'asins': [], 'product_name': 'Eunzel 2 Pack Hot Yoga Towel with Grip Dot, Non Slip Yoga Mat', 'topic': 'Eunzel 2 Pack Hot Yoga Towel with Grip Dot, Non Slip Yoga Mat', 'titles': [], 'browse': False, 'code_reply': False}
- [stock_last-t3-1] 'do you have 5 in stock in Saigon?'
    gold: intents [['stock_check']] target {'kind': 'asins', 'asins': ['B0H7QWJ2K7']}
    got : intents ['stock_check'] ref new name 'VUSIGN desk chair' -> {'asins': [], 'product_name': 'VUSIGN desk chair', 'topic': 'VUSIGN desk chair', 'titles': [], 'browse': False, 'code_reply': False}
