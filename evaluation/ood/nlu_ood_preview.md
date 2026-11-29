# Out-of-template NLU test: 150 rewrites (preview)

Same case, same state, history and gold answer; only the customer's message is rewritten. `train sim` = difflib ratio to the closest message in the LoRA training data (1.0 = identical).

| id | template message (nlu_test) | new message (nlu_ood) | gold intents | train sim |
|---|---|---|---|---|
| back_by_name-t1-0 | going back to the Wakeman tent, is it in stock? | forget the chair for now - is that Wakeman tent from before still in stock? | stock_check | 0.46 |
| back_by_name-t2-0 | what was the price of the Dell UltraSharp monitor again? | sorry I lost track, how much did you say the Dell UltraSharp was | price_quote | 0.45 |
| back_by_name-t1-1 | going back to the VOICE heater, is it in stock? | hmm let me circle back to the VOICE heater - do u still have it on hand? | stock_check | 0.51 |
| back_by_name-t1-2 | going back to the Fitvids dumbbell, is it in stock? | returning to the Fitvids dumbbells we talked about earlier: are there any left to buy? | stock_check | 0.42 |
| back_by_name-t2-1 | what was the price of the Sony WF-C510 headphones again? | remind me what the Sony WF-C510 costs? i forgot | price_quote | 0.60 |
| back_by_name-t2-2 | what was the price of the Lyweem backpack again? | the Lyweem bag you mentioned earlier, what was its price tag again | price_quote | 0.43 |
| browse_feature-t1-0 | i want a HEPA filter vacuum | my allergies are killing me so I'd like a vacuum cleaner that has a proper HEPA filter, what do you carry? | browse | 0.22 |
| browse_feature-t2-0 | looking for monitors with adjustable stand | I keep getting neck pain, got any screens where the stand height can be adjusted? | browse | 0.41 |
| browse_feature-t1-1 | i want a easy setup tent | first time camping next month, need a tent that isn't a nightmare to put up lol | browse | 0.41 |
| browse_feature-t1-2 | I want a programmable coffee maker | would love a coffee machine I can set the night before so coffee is ready when I wake up | browse | 0.41 |
| browse_feature-t2-1 | looking for coffee makers with auto shut off | I always forget to switch things off... any coffee makers that turn themselves off automatically? | browse | 0.40 |
| browse_feature-t2-2 | looking for air fryers with digital display | searching for an air fryer, ideally one with a digital screen rather than knobs | browse | 0.44 |
| browse_more-t1-0 | any others? | hmm not really feeling any of these, got anything else? | browse | 0.52 |
| browse_more-t2-0 | do u have other options? | none of those 3 are quite right for me, could you show a few different ones | browse | 0.43 |
| browse_more-t4-0 | can I see more headphones? | meh. keep going, show me some more pairs | browse | 0.62 |
| browse_more-t5-0 | what else do you have? | these don't fit my room, is that everything or are there more? | browse | 0.45 |
| browse_more-t1-1 | any others? | nope, next ones please | browse | 0.64 |
| browse_more-t1-2 | any others? | I'd like to see additional choices beyond these three | browse | 0.45 |
| browse_price-t1-0 | I need a blender, budget is $80 | shopping for a blender but I really can't spend more than 80 dollars | browse | 0.49 |
| browse_price-t2-0 | show me yoga mats below $40 | yoga mat recs? trying to keep it under 40 bucks | browse | 0.53 |
| browse_price-t1-1 | I need a keyboard, budget is $80 | my keyboard just died, what can I get for 80 dollars max | browse | 0.49 |
| browse_price-t1-2 | I need a headphones, budget is $30 | need some headphones, cheap ones tho, 30$ is my limit | browse | 0.55 |
| browse_price-t2-1 | show me watches below $100 | any watches that won't go over a hundred dollars? | browse | 0.48 |
| browse_price-t2-2 | show me headphones below $40 | headphones for less than $40, what have you got | browse | 0.62 |
| browse_type-t1-0 | I'm looking for a yoga mat | been getting into pilates lately and my floor is so hard, what yoga mats do you sell? | browse | 0.42 |
| browse_type-t2-0 | what sleeping bags do you have? | going on a hiking trip soon and I'm going to need a sleeping bag | browse | 0.60 |
| browse_type-t4-0 | can you recommend a good vacuum? | my old vacuum finally broke, which one should I get? | browse | 0.46 |
| browse_type-t5-0 | need a new keyboard, any ideas? | keybaord recomendations? | browse | 0.57 |
| browse_type-t1-1 | im looking for a office chair | work from home now and my back hurts, I should buy a proper office chair. what do u have | browse | 0.58 |
| browse_type-t1-2 | I'm looking for a coffee maker | I'm tired of buying coffee every morning, thinking about getting a coffee maker | browse | 0.52 |
| browse_who-t1-0 | looking for a shampoo as a gift for my brother | my brother's birthday is next week, maybe a nice shampoo for him? | browse | 0.49 |
| browse_who-t2-0 | what headphones would you recommend for my girlfriend? | want to surprise my girlfriend with headphones, any suggestions? | browse | 0.71 |
| browse_who-t1-1 | looking for a vacuum as a gift for my girlfriend | my girlfriend just moved into her own place, thinking of getting her a vacuum | browse | 0.54 |
| browse_who-t1-2 | looking for a heater as a gift for my kids | the kids' room gets freezing at night, need a heater for them | browse | 0.50 |
| browse_who-t2-1 | what desk would you recommend for my boyfriend? | my boyfriend works from home and needs a desk, what would you suggest for him | browse | 0.58 |
| browse_who-t2-2 | what watch would you recommend for my dad? | Father's Day is coming up, looking for a watch for my dad | browse | 0.47 |
| change_city-t1-0 | actually ship to Sai Gon | oh wait, can you ship it to HCMC instead, that's where I live | price_quote | 0.56 |
| change_city-t2-0 | what about to Saigon? | hmm and if I send it to Ho Chi Minh instead? | price_quote | 0.72 |
| change_city-t4-0 | deliver to Da Nang instead | sorry I meant Danang, please quote it there | price_quote | 0.47 |
| change_city-t5-0 | and to Đà Nẵng? | what if I have it delivered to Da Nang | price_quote | 0.55 |
| change_city-t1-1 | actually ship to Hanoi | change of plan, I'll be in Ha Noi so ship it there | price_quote | 0.50 |
| change_city-t1-2 | actually ship to Sai Gon | can you redo that for Saigon please | price_quote | 0.61 |
| change_qty-t1-0 | actually 5 please | on second thought make that 5 pairs | price_quote | 0.51 |
| change_qty-t2-0 | change it to 2 | hmm, I'll need 2 of these instead | price_quote | 0.69 |
| change_qty-t4-0 | oops, 4 not one | wait I typed it wrong, I want four | price_quote | 0.48 |
| change_qty-t5-0 | let's do 3 | ok bump it up to 3 | price_quote | 0.47 |
| change_qty-t1-1 | actually 2 pls | my coworker wants one too so 2 in total | price_quote | 0.63 |
| change_qty-t1-2 | actually 4 please | let me get 4 of them instead of one | price_quote | 0.64 |
| compare_named-t1-0 | earbuds vs watch, which is better? | torn between the earbuds and the smart watch you showed me, which would you say is the better buy? | compare | 0.33 |
| compare_named-t2-0 | what's the difference between the backpack and the sleeping bag? | how do the duffle bag and the sleeping bag compare? | compare | 0.67 |
| compare_named-t1-1 | blender vs lotion, which is better? | between the blender and the body lotion, which one's better quality? | compare | 0.54 |
| compare_named-t1-2 | tent vs lotion, which is better? | ok so the tent or the lotion, which is the better pick? | compare | 0.57 |
| compare_named-t2-1 | what's the difference between the monitor and the earbuds? | can you put the monitor and the earbuds side by side for me | compare | 0.64 |
| compare_named-t2-2 | whats the difference between the coffee maker and the heater? | coffee maker vs the heater - how are they different? | compare | 0.60 |
| compare_options-t1-0 | which one is better? | I can't decide between these, which would you pick? | compare | 0.51 |
| compare_options-t2-0 | compare the first and the second | how does the 1st one stack up against the 2nd? | compare | 0.54 |
| compare_options-t4-0 | which is best? | out of those 3 which is the top choice | compare | 0.50 |
| compare_options-t5-0 | 2 vs 3? | second or third, which one wins? | compare | 0.51 |
| compare_options-t1-1 | which one is better? | which of these lotions would you say is best | compare | 0.62 |
| compare_options-t1-2 | which one is better? | help me choose among these chairs, which is better | compare | 0.55 |
| greeting_request-t1-0 | hey, I need a keyboard | hiii! I'm shopping for a keyboard today | browse | 0.59 |
| greeting_request-t2-0 | hello, looking for a earbuds pls | good evening :) do you guys sell earbuds? | browse | 0.68 |
| greeting_request-t1-1 | hey, I need a keyboard | yo, need a new keyboard | browse | 0.67 |
| greeting_request-t1-2 | hey, I need a yoga mat | hi there, I would like to buy a yoga mat | browse | 0.67 |
| greeting_request-t2-1 | hello, looking for a backpack pls | hey hey, I'm after a backpack for school | browse | 0.60 |
| greeting_request-t2-2 | hello, looking for a heater pls | morning! winter is coming so I need a heater | browse | 0.57 |
| handoff-t1-0 | it arrived broken | the box came today and the thing inside is cracked, what now | handoff | 0.47 |
| handoff-t2-0 | can I talk to a human? | I'd rather speak with a real person please | handoff | 0.61 |
| handoff-t4-0 | i got the wrong item | this isn't what I ordered at all, you sent me something else | handoff | 0.47 |
| handoff-t5-0 | this is terrible, I want my money back | absolutely unacceptable service, refund me now | handoff | 0.46 |
| handoff-t1-1 | it arrived broken | my order showed up damaged | handoff | 0.51 |
| handoff-t1-2 | it arrived broken | it doesn't even turn on, it was broken when it got here | handoff | 0.47 |
| info_after_pick-t1-0 | is it auto shut off? | and does this one shut off by itself if I forget it? | product_info | 0.51 |
| info_after_pick-t2-0 | and is this one cable management? | does that desk have some way to hide the cables? | product_info | 0.63 |
| info_after_pick-t1-1 | is it sulfate free? | is there any sulfate in this one? | product_info | 0.61 |
| info_after_pick-t1-2 | is it thermostat? | can I set a temperature on it, like a thermostat? | product_info | 0.61 |
| info_after_pick-t2-1 | and is this one digital display? | does that one have a digital screen? | product_info | 0.81 |
| info_after_pick-t2-2 | and is this one fragrance free? | is this lotion free of fragrance? my skin reacts to perfume | product_info | 0.62 |
| info_last_feature-t1-0 | does it have dishwasher safe? | can the basket go in the dishwasher? | product_info | 0.60 |
| info_last_feature-t2-0 | is this one USB charging port? | can I charge my phone with it, is there a usb port? | product_info | 0.52 |
| info_last_feature-t4-0 | what about adjustable, does it have that? | is the weight adjustable on these? | product_info | 0.68 |
| info_last_feature-t5-0 | can you tell me if it's BPA free? | I'm worried about plastics, is it BPA free? | product_info | 0.53 |
| info_last_feature-t1-1 | does it have easy setup? | how hard is it to set up? | product_info | 0.60 |
| info_last_feature-t1-2 | does it have lumbar support? | will it support my lower back? I need lumbar support | product_info | 0.54 |
| info_list_all-t1-0 | which of these are adjustable stand? | do any of them come with a stand I can adjust? | product_info/compare | 0.61 |
| info_list_all-t2-0 | do these have HEPA filter? | I have asthma, which of those have HEPA filters? | product_info | 0.55 |
| info_list_all-t4-0 | are all of them noise cancelling? | will all three block out noise? | product_info | 0.53 |
| info_list_all-t5-0 | tell me more about these | can u give me some more details on all 3 | product_info | 0.51 |
| info_list_all-t1-1 | which of these are pet hair? | which ones are good with pet hair, I have 2 cats | product_info/compare | 0.52 |
| info_list_all-t1-2 | which of these are easy setup? | which of them are easy to pitch? | product_info/compare | 0.62 |
| info_name-t1-0 | what can you tell me about the SOUYIE watch? | a friend recommended the SOUYIE watch, is it any good? | product_info/browse | 0.51 |
| info_name-t2-0 | do you have the Vaseline Intensive lotion? | do u carry Vaseline Intensive Care lotion | product_info/browse | 0.59 |
| info_name-t4-0 | details on the Eucerin serum pls | I've heard about Eucerin serum, can you tell me about it | product_info/browse | 0.47 |
| info_name-t5-0 | whats the NewMe yoga mat like? | how is the NewMe yoga mat? thinking about getting it | product_info/browse | 0.51 |
| info_name-t1-1 | what can you tell me about the Better coffee maker? | I saw the Better Chef coffee maker online, what's it like? | product_info/browse | 0.56 |
| info_name-t1-2 | what can you tell me about the VEICK dumbbell? | is the VEICK dumbbell set worth it? | product_info/browse | 0.62 |
| off_topic-t1-0 | whats 2+2 | quick q, what's 15 times 3? | off_topic | 0.49 |
| off_topic-t2-0 | write me a poem about cats | can you write a short story about a dragon | off_topic | 0.52 |
| off_topic-t4-0 | who won the football game? | what's the weather going to be like tomorrow | off_topic | 0.76 |
| off_topic-t5-0 | tell me a joke | say something funny | off_topic | 0.50 |
| off_topic-t1-1 | whats 2+2 | who is the president of France | off_topic | 0.76 |
| off_topic-t1-2 | whats 2+2 | help me with my math homework, what is the square root of 144 | off_topic | 0.48 |
| order_id-t1-0 | track ORD242816 | where is my parcel? the order number is ORD242816 | order_status | 0.67 |
| order_id-t2-0 | status of order ORD226475? | what's happening with ORD226475 | order_status | 0.55 |
| order_id-t4-0 | has ORD112979 shipped yet? | I ordered last week, ORD112979, is it on the way? | order_status | 0.53 |
| order_id-t5-0 | can you check order ORD180446 | pls look up ORD180446 for me | order_status | 0.44 |
| order_id-t1-1 | track ORD510380 | ORD510380 - when will it arrive? | order_status | 0.63 |
| order_id-t1-2 | track ORD201052 | hi, could you tell me where order ORD201052 is | order_status | 0.53 |
| order_no_id-t1-0 | has my package shipped? | it's been a week, where is my stuff? | order_status | 0.54 |
| order_no_id-t2-0 | track my order pls | can you check on my delivery | order_status | 0.54 |
| order_no_id-t1-1 | has my package shipped? | has my order left the warehouse yet | order_status | 0.67 |
| order_no_id-t1-2 | has my package shipped? | any idea when my stuff gets delivered? | order_status | 0.44 |
| order_no_id-t2-1 | track my order please | I want to know where my order is | order_status | 0.59 |
| order_no_id-t2-2 | track my order please | still waiting on my package, any news? | order_status | 0.51 |
| pick_option-t1-0 | the first one please | I like the look of the first serum, tell me more | product_info | 0.52 |
| pick_option-t2-0 | how about option 1? | ooh number one looks good, what's it like? | product_info | 0.46 |
| pick_option-t4-0 | what abt #2? | the 2nd monitor, can I get details | product_info | 0.63 |
| pick_option-t5-0 | more info on the second one | let's hear about the shampoo in the middle | product_info | 0.59 |
| pick_option-t1-1 | the second one please | can you tell me about tent number 2 | product_info | 0.61 |
| pick_option-t1-2 | the first one please | that first one sounds nice, more info? | product_info | 0.55 |
| price_city_qty-t1-0 | price for 4 shipped to Ha Noi? | I'd want four of them sent to Hanoi, what would I pay in total? | price_quote | 0.47 |
| price_city_qty-t2-0 | what's the total for 3 delivered to Ho Chi Minh City? | how much altogether if I buy 3 and ship to HCMC | price_quote | 0.56 |
| price_city_qty-t4-0 | if I order 2 to Hà Nội how much is it? | two units delivered to Ha Noi, how much? | price_quote | 0.64 |
| price_city_qty-t5-0 | cost of 3 to Sai Gon? | if I get 3 sent down to Saigon what's the damage | price_quote | 0.55 |
| price_city_qty-t1-1 | price for 4 shipped to Saigon? | quote me 4 pairs to Ho Chi Minh City please | price_quote | 0.65 |
| price_city_qty-t1-2 | price for 3 shipped to HCMC? | need 3 chairs for the office in Saigon, total cost? | price_quote | 0.54 |
| price_last-t1-0 | whats the price? | ok and how much is that one? | price_quote | 0.63 |
| price_last-t2-0 | how much does it cost? | what would I be paying for it | price_quote | 0.49 |
| price_last-t4-0 | hw much would this be with shipping? | whats the total cost incl delivery | price_quote | 0.74 |
| price_last-t5-0 | what does it cost in total? | sounds good, how much in the end? | price_quote | 0.56 |
| price_last-t1-1 | what's the price? | price? | price_quote | 0.71 |
| price_last-t1-2 | what's the price? | and the cost of this is...? | price_quote | 0.60 |
| promo-t1-0 | can I use VIP15? | I have a code VIP15, will it give me a discount here? | price_quote | 0.55 |
| promo-t2-0 | apply WELCOME10 pls | I have a discount voucher, WELCOME10, knock it off please | price_quote | 0.56 |
| promo-t4-0 | use promo code WELCOME10 | please take WELCOME10 off the total | price_quote | 0.52 |
| promo-t5-0 | does WELCOME10 work on this? | is WELCOME10 valid for this order? | price_quote | 0.51 |
| promo-t1-1 | can i use VIP15? | my friend gave me VIP15, can I apply it? | price_quote | 0.43 |
| promo-t1-2 | can I use FREESHIP? | I've got FREESHIP, does that cover the shipping? | price_quote | 0.49 |
| smalltalk-t1-0 | thanks! | awesome, really appreciate the help! | smalltalk | 0.50 |
| smalltalk-t2-0 | hello there | hiya | smalltalk | 0.67 |
| smalltalk-t4-0 | good morning | good afternoon! | smalltalk | 0.52 |
| smalltalk-t5-0 | bye | ok that's all, see ya | smalltalk | 0.58 |
| smalltalk-t1-1 | thanks! | cheers, that helped a lot | smalltalk | 0.55 |
| smalltalk-t1-2 | thanks! | thx | smalltalk | 0.40 |
| stock_last-t1-0 | do you have it available? | can I order it today or is it out of stock | stock_check | 0.47 |
| stock_last-t2-0 | is it available in Hà Nội? | do you have any in your Hanoi warehouse? | stock_check | 0.66 |
| stock_last-t4-0 | can i get 4 from Saigon? | I need 4 of them in Saigon, do you have that many? | stock_check | 0.56 |
| stock_last-t5-0 | any stock left? | are there still some in stock? | stock_check | 0.63 |
| stock_last-t1-1 | do you have it available? | you got this one on hand at the moment? | stock_check | 0.56 |
| stock_last-t1-2 | do you have it available? | can I still buy these or are they sold out | stock_check | 0.53 |
