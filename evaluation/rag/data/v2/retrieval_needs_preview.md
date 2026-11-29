# Need-based retrieval set — queries and answers (preview)

Generated from `retrieval_needs.jsonl` (128 English queries). Grade 2 = right type + every requirement stated in the listing; grade 1 = right type only; everything else 0. Full list per query: `python evaluation/rag/build_retrieval_needs.py --show <id>`.

### tent-1 · need · dev

**a tent for a family of four that stays dry in heavy rain**  
type: tent · requirements: 4+ person, waterproof · grade 2: 50 · grade 1: 23

- `B0GZZ56L7X` $14.49 — Tent 4 Person Tents for Camping with 2 Doors & Rainfly
- `B0H5K4G8V2` $16.49 — Camping Tent 10 Person
- `B08HGW1QC1` $16.95 — Camping Tent 2-4 Person Dome Tents
- `B0G1LGN3JD` $16.95 — Camping Tent
- … 46 more

### tent-2 · constraint · test

**lightweight 2 person backpacking tent under $40**  
type: tent · requirements: 1-2 person, backpacking · max price $40 · grade 2: 9 · grade 1: 27

- `B0DJX7RT3H` $13.99 — Naturehike Cloud-Up 2 Person Tent Lightweight Backpacking Tent with Footprint
- `B0D7QLQNS5` $24.95 — Coleman Sundome Camping Tent with Rainfly
- `B07WR1V29Y` $24.99 — Night Cat Backpacking Tent for One 1 to 2 Persons Lightweight Waterproof Camping Hiking Te
- `B08X6KFNJ4` $25.75 — Wakeman Outdoors 2 Person Camping Tent with Rain Fly & Carrying Bag Shelter
- … 5 more

### tent-3 · implicit · test

**something to give us shade at a backyard party, around 10x10 ft**  
type: tent · requirements: canopy, 10x10 · grade 2: 11 · grade 1: 78

- `B0H2CT58D3` $14.49 — 10x10 Pop Up Canopy Tent with 3 Sidewalls & Double Roof Vents
- `B0B9LCR8V1` $16.99 — East Oak Pop up Screen Tent with Mosquito Netting
- `B0GV18TYRG` $17.99 — JEAREY 10x10 Pop Up Canopy Tent
- `B07TXBB49X` $20.49 — Alvantor Pop Up Screen House Tent
- … 7 more

### tent-4 · implicit · dev

**something to sleep in at the campsite that sets up in under a minute**  
type: tent · requirements: instant setup · grade 2: 38 · grade 1: 35

- `B0B9LCR8V1` $16.99 — East Oak Pop up Screen Tent with Mosquito Netting
- `B0DP2JYG6B` $19.99 — CAMPROS CP 8 Person Camping Tent
- `B07TXBB49X` $20.49 — Alvantor Pop Up Screen House Tent
- `B0G3444XDW` $20.99 — Pop Up Camping Tent
- … 34 more

### tent-5 · need · test

**6 person camping tent that keeps the rain out**  
type: tent · requirements: 6+ person, waterproof · grade 2: 39 · grade 1: 34

- `B0H5K4G8V2` $16.49 — Camping Tent 10 Person
- `B0BDKK2DXY` $17.99 — UNP 6 Person Tents for Camping Waterproof Family Cabin Tent with Rainfly
- `B0DP2JYG6B` $19.99 — CAMPROS CP 8 Person Camping Tent
- `B07TXBB49X` $20.49 — Alvantor Pop Up Screen House Tent
- … 35 more

### tent-6 · need · test

**beach tent with UV protection for my toddler**  
type: tent · requirements: beach / UV · grade 2: 8 · grade 1: 81

- `B0B9LCR8V1` $16.99 — East Oak Pop up Screen Tent with Mosquito Netting
- `B07TXBB49X` $20.49 — Alvantor Pop Up Screen House Tent
- `B0G3444XDW` $20.99 — Pop Up Camping Tent
- `B0CSDH84S9` $35.95 — Elegear CumbreX™ Beach Tent Sun Shelter with Canopy
- … 4 more

### tent-7 · chat · dev

**tent for suv car camping tailgate**  
type: tent · requirements: SUV · grade 2: 3 · grade 1: 86

- `B06X9G7Q5V` $47.95 — CORE Tent for Family Camping
- `B0CJ8Y6RTP` $57.99 — UNP SUV Tents for Camping 6 Person Car Camping Tailgate Tent for Outdoor
- `B08XH7TK3M` $85.49 — JOYTUTUS Pickup Truck Tent 2.0

### tent-8 · chat · test

**cheap camping tent pls under 20 bucks**  
type: tent · requirements: — · max price $20 · grade 2: 10 · grade 1: 0

- `B077Y8DLSN` $13.99 — Amazon Basics Camping Tent
- `B0DJX7RT3H` $13.99 — Naturehike Cloud-Up 2 Person Tent Lightweight Backpacking Tent with Footprint
- `B0GZZ56L7X` $14.49 — Tent 4 Person Tents for Camping with 2 Doors & Rainfly
- `B0785MRPH6` $15.99 — Amazon Basics Camping Tent
- … 6 more

### watch-1 · need · test

**smartwatch with built-in GPS for running without my phone**  
type: watch · requirements: built-in GPS · grade 2: 19 · grade 1: 56

- `B0HG9P166C` $12.95 — Military Smart Watch for Men with GPS
- `B09NWDXS13` $17.49 — Apple Watch Series 7
- `B0DHBGM5B6` $22.99 — CARBINOX Blaze Rugged Smart Watch for Men
- `B0H2VY9XN3` $26.95 — Military Smart Watch Built-in GPS
- … 15 more

### watch-2 · constraint · dev

**smart watch that can answer phone calls, under $30**  
type: watch · requirements: calls · max price $30 · grade 2: 10 · grade 1: 4

- `B0HG9P166C` $12.95 — Military Smart Watch for Men with GPS
- `B0C815F81Q` $15.49 — Parsonver Smart Watch for Men Women
- `B0H1D46MPG` $18.49 — Samsung Galaxy Watch Ultra2
- `B09TR2NNJS` $19.99 — Smart Watch for Men Women Compatible with iPhone Samsung Android Phone 1.69 inch Full Touc
- … 6 more

### watch-3 · need · test

**fitness watch that tracks blood oxygen and sleep**  
type: watch · requirements: SpO2, sleep · grade 2: 41 · grade 1: 34

- `B09Q5SSYFH` $12.95 — Choiknbo Smart Watch Fitness Tracker for Men Women with Pedometer Step Counter Tracker for
- `B0C815F81Q` $15.49 — Parsonver Smart Watch for Men Women
- `B09TR2NNJS` $19.99 — Smart Watch for Men Women Compatible with iPhone Samsung Android Phone 1.69 inch Full Touc
- `B0D4QWVJQZ` $20.99 — Smart Watch for Women
- … 37 more

### watch-4 · implicit · test

**something rugged on my wrist for hiking that shows my heart rate**  
type: watch · requirements: rugged, heart rate · grade 2: 37 · grade 1: 38

- `B0HG9P166C` $12.95 — Military Smart Watch for Men with GPS
- `B0C815F81Q` $15.49 — Parsonver Smart Watch for Men Women
- `B0D4QWVJQZ` $20.99 — Smart Watch for Women
- `B0DHBGM5B6` $22.99 — CARBINOX Blaze Rugged Smart Watch for Men
- … 33 more

### watch-5 · need · dev

**smartwatch for women**  
type: watch · requirements: women · grade 2: 32 · grade 1: 43

- `B09Q5SSYFH` $12.95 — Choiknbo Smart Watch Fitness Tracker for Men Women with Pedometer Step Counter Tracker for
- `B0C815F81Q` $15.49 — Parsonver Smart Watch for Men Women
- `B09TR2NNJS` $19.99 — Smart Watch for Men Women Compatible with iPhone Samsung Android Phone 1.69 inch Full Touc
- `B0C4GPPD1H` $20.49 — 1.95" Smart Watch for Men Women with ALEXA
- … 28 more

### watch-6 · constraint · test

**smart watch with a battery that lasts a week, under $40**  
type: watch · requirements: long battery · max price $40 · grade 2: 17 · grade 1: 7

- `B09Q5SSYFH` $12.95 — Choiknbo Smart Watch Fitness Tracker for Men Women with Pedometer Step Counter Tracker for
- `B0HG9P166C` $12.95 — Military Smart Watch for Men with GPS
- `B0C815F81Q` $15.49 — Parsonver Smart Watch for Men Women
- `B09TR2NNJS` $19.99 — Smart Watch for Men Women Compatible with iPhone Samsung Android Phone 1.69 inch Full Touc
- … 13 more

### watch-7 · chat · test

**smart wach for men w flashlight**  
type: watch · requirements: men, flashlight · grade 2: 13 · grade 1: 62

- `B0HG9P166C` $12.95 — Military Smart Watch for Men with GPS
- `B0FX991WRS` $28.95 — Militrary Smart Watch for Men
- `B0GN13YX11` $32.95 — KPEP Smart Watch for Men
- `B0GYP8YVFS` $40.49 — Smart Watch for Men Women with Flashlight/2 Straps/Heart Rate/Sleep Monitor
- … 9 more

### yoga-1 · need · dev

**extra thick yoga mat that is easy on my bad knees**  
type: yoga mat · requirements: extra thick · grade 2: 57 · grade 1: 35

- `B079BK15PT` $13.95 — Pro Non Slip Yoga Mat Thick for Hot Yoga
- `B092XZBXTF` $13.99 — Retrospec Solana 1" Extra Thick Yoga Mat Non Slip Exercise Mat w/Strap
- `B0D4MFT49T` $15.49 — Gaiam Premium Yoga Mat
- `B0G4RLM8B7` $16.49 — KEEP Extra Thick NBR Yoga Mat for Women & Men
- … 53 more

### yoga-2 · need · test

**yoga mat that stays grippy when I sweat in hot yoga**  
type: yoga mat · requirements: sweat / hot yoga · grade 2: 39 · grade 1: 53

- `B079BK15PT` $13.95 — Pro Non Slip Yoga Mat Thick for Hot Yoga
- `B01K84NJJQ` $15.95 — ProsourceFit Classic Yoga Mat 1/8”
- `B0G4RLM8B7` $16.49 — KEEP Extra Thick NBR Yoga Mat for Women & Men
- `B0GFZ72SJR` $16.95 — KEEP Extra Thick NBR Yoga Mat for Women & Men
- … 35 more

### yoga-3 · need · test

**eco-friendly yoga mat without PVC**  
type: yoga mat · requirements: eco material · grade 2: 39 · grade 1: 53

- `B079BK15PT` $13.95 — Pro Non Slip Yoga Mat Thick for Hot Yoga
- `B0CW2W31RH` $13.99 — Readaeer Foldable Yoga Mat for Travel Folding Yoga Mat 6mm Thick with Carrying Bag
- `B0DM3LZWM3` $17.49 — Circuit Fitness by Marcy Non-Slip Multi-Purpose Exercise Yoga Mats with Carrying Strap Mul
- `B0H7QRYYPJ` $17.95 — KEEP 72" x 24" Yoga Mat
- … 35 more

### yoga-4 · implicit · dev

**a foldable exercise mat I can pack in my suitcase**  
type: yoga mat · requirements: foldable / travel · grade 2: 23 · grade 1: 69

- `B079BK15PT` $13.95 — Pro Non Slip Yoga Mat Thick for Hot Yoga
- `B0CW2W31RH` $13.99 — Readaeer Foldable Yoga Mat for Travel Folding Yoga Mat 6mm Thick with Carrying Bag
- `B01K84NJJQ` $15.95 — ProsourceFit Classic Yoga Mat 1/8”
- `B0H7QRYYPJ` $17.95 — KEEP 72" x 24" Yoga Mat
- … 19 more

### yoga-5 · constraint · test

**thick yoga mat under $25**  
type: yoga mat · requirements: thick · max price $25 · grade 2: 8 · grade 1: 14

- `B092XZBXTF` $13.99 — Retrospec Solana 1" Extra Thick Yoga Mat Non Slip Exercise Mat w/Strap
- `B0D4MFT49T` $15.49 — Gaiam Premium Yoga Mat
- `B0G4RLM8B7` $16.49 — KEEP Extra Thick NBR Yoga Mat for Women & Men
- `B0GFZ72SJR` $16.95 — KEEP Extra Thick NBR Yoga Mat for Women & Men
- … 4 more

### yoga-6 · need · test

**yoga mat with a carrying strap**  
type: yoga mat · requirements: strap / carrier · grade 2: 56 · grade 1: 36

- `B079BK15PT` $13.95 — Pro Non Slip Yoga Mat Thick for Hot Yoga
- `B092XZBXTF` $13.99 — Retrospec Solana 1" Extra Thick Yoga Mat Non Slip Exercise Mat w/Strap
- `B0CW2W31RH` $13.99 — Readaeer Foldable Yoga Mat for Travel Folding Yoga Mat 6mm Thick with Carrying Bag
- `B0G4RLM8B7` $16.49 — KEEP Extra Thick NBR Yoga Mat for Women & Men
- … 52 more

### yoga-7 · chat · dev

**yoga mat 6mm w alignment lines**  
type: yoga mat · requirements: 6mm, alignment · grade 2: 6 · grade 1: 86

- `B0H7QRYYPJ` $17.95 — KEEP 72" x 24" Yoga Mat
- `B08R5ZG89X` $43.99 — Heathyoga Yoga Mat Non Slip TPE Pilates Exercise Mats for Home Workout Gym Fitness Eco Fri
- `B0HGM5WRJF` $60.95 — Gruper Yoga Mat
- `B0CYLQ7M1Y` $67.95 — Heathyoga Yoga Mat Non Slip TPE Pilates Exercise Mats for Home Workout Gym Fitness Eco Fri
- … 2 more

### blend-1 · need · test

**blender strong enough to crush ice for frozen drinks**  
type: blender · requirements: ice crushing · grade 2: 65 · grade 1: 26

- `B0855B5Z6F` $14.95 — Ninja Professional Plus Blender
- `B089ZMPRLD` $15.95 — Vitamix 48 oz. Stainless Steel Blender Container with SELF-DETECT
- `B0GJFPKW5N` $16.99 — Martha Stewart 50oz Countertop Blender
- `B0DRXS72XP` $18.95 — Professional Commercial Blender with Quiet Shield Enclosure 2200W
- … 61 more

### blend-2 · need · test

**personal blender with a travel lid so I can drink on the go**  
type: blender · requirements: personal, to-go · grade 2: 30 · grade 1: 61

- `B0DNHR8T8G` $19.95 — 1200W Smoothie Blender
- `B0HCNRZGS2` $20.49 — Smoothie Blender Grinder Combo
- `B0DFDY78XQ` $21.99 — nutribullet SmartSense Blender Combo
- `B0H38Z5DF1` $23.95 — Turelar Smoothie Blender for Shakes and Smoothies with 2*16.9oz To-Go Cups
- … 26 more

### blend-3 · need · dev

**blender that can make hot soup**  
type: blender · requirements: hot soup · grade 2: 31 · grade 1: 60

- `B0BPDG1331` $15.49 — magic bullet Blender
- `B089ZMPRLD` $15.95 — Vitamix 48 oz. Stainless Steel Blender Container with SELF-DETECT
- `B0DWC6FBTL` $16.99 — Vitamix 5-Speed Immersion Blender
- `B0GJFPKW5N` $16.99 — Martha Stewart 50oz Countertop Blender
- … 27 more

### blend-4 · need · test

**quiet blender that won't wake everyone up in the morning**  
type: blender · requirements: quiet · grade 2: 11 · grade 1: 80

- `B0DRXS72XP` $18.95 — Professional Commercial Blender with Quiet Shield Enclosure 2200W
- `B0D46F93DS` $20.49 — Commercial Blender for Smoothies 2200W with Sound-dampening Cover
- `B0FLMSS7GD` $20.95 — Chefman Obliterator 48 oz Countertop Blender for Smoothies
- `B07GJ24VXV` $20.99 — Breville BBL620SIL Fresh and Furious Blender for Kitchens
- … 7 more

### blend-5 · implicit · test

**I want to make a single smoothie to take to work, under $40**  
type: blender · requirements: personal / to-go · max price $40 · grade 2: 28 · grade 1: 19

- `B0BPDG1331` $15.49 — magic bullet Blender
- `B0DWC6FBTL` $16.99 — Vitamix 5-Speed Immersion Blender
- `B0DNHR8T8G` $19.95 — 1200W Smoothie Blender
- `B00MVWGLJO` $20.49 — Cuisinart BFP-650P1 Velocity Ultra Trio 1-HP Blender/Food Processor with Travel Cups
- … 24 more

### blend-6 · need · dev

**blender I can take with me to the gym**  
type: blender · requirements: portable · grade 2: 25 · grade 1: 66

- `B0DNHR8T8G` $19.95 — 1200W Smoothie Blender
- `B0HCNRZGS2` $20.49 — Smoothie Blender Grinder Combo
- `B0H38Z5DF1` $23.95 — Turelar Smoothie Blender for Shakes and Smoothies with 2*16.9oz To-Go Cups
- `B0CYJ6JZ9T` $25.95 — bella Rocket Blender 6-Piece Set with Stacking Cups
- … 21 more

### blend-7 · chat · test

**blendr for protein shakes**  
type: blender · requirements: shakes · grade 2: 48 · grade 1: 43

- `B0GJFPKW5N` $16.99 — Martha Stewart 50oz Countertop Blender
- `B0DRXS72XP` $18.95 — Professional Commercial Blender with Quiet Shield Enclosure 2200W
- `B0DNHR8T8G` $19.95 — 1200W Smoothie Blender
- `B0D46F93DS` $20.49 — Commercial Blender for Smoothies 2200W with Sound-dampening Cover
- … 44 more

### fryer-1 · need · test

**large air fryer that can feed a family of 6**  
type: air fryer · requirements: 6.5+ qt · grade 2: 61 · grade 1: 57

- `B0CF2NH5YC` $16.49 — Mondial Air Fryer 8-in-1
- `B0CGMFGX87` $16.95 — Chefman 12-Quart 5-in-1 Air Fryer Oven with Digital Timer
- `B0DZX56NYT` $16.99 — CIARRA 12-in-1 Countertop Steam Oven with Air Fryer
- `B0H278D54S` $18.49 — Ninja Crispi DualZone Glass Countertop Air Fryer
- … 57 more

### fryer-2 · need · dev

**air fryer with two baskets to cook two things at once**  
type: air fryer · requirements: dual basket · grade 2: 12 · grade 1: 106

- `B0H278D54S` $18.49 — Ninja Crispi DualZone Glass Countertop Air Fryer
- `B0HBCWRTJC` $18.49 — Ninja DualZone Air Fryer
- `B0GC66KNNZ` $20.95 — Emphsism 12QT Large Dual Zone Air Fryer with Removable Divider
- `B0B7C327LK` $21.49 — Chefman 6 Quart Dual Basket Air Fryer
- … 8 more

### fryer-3 · constraint · test

**small air fryer for one person under $40**  
type: air fryer · requirements: small · max price $40 · grade 2: 20 · grade 1: 34

- `B0CGBPHDX5` $13.49 — Tasty Personal Air Fryer
- `B0815KPZVB` $14.99 — Dash Tasti-Crisp Small Air Fryer
- `B0DZX56NYT` $16.99 — CIARRA 12-in-1 Countertop Steam Oven with Air Fryer
- `B0H278D54S` $18.49 — Ninja Crispi DualZone Glass Countertop Air Fryer
- … 16 more

### fryer-4 · need · test

**air fryer with a window so I can watch the food cook**  
type: air fryer · requirements: window · grade 2: 30 · grade 1: 88

- `B0CGMFGX87` $16.95 — Chefman 12-Quart 5-in-1 Air Fryer Oven with Digital Timer
- `B0FRQL4CLB` $19.95 — 10.6 QT Oilless XL Large Air Fryer
- `B0GC66KNNZ` $20.95 — Emphsism 12QT Large Dual Zone Air Fryer with Removable Divider
- `B0DK4QDYFZ` $21.49 — EDENPEER 6 Quart Large Air Fryer
- … 26 more

### fryer-5 · implicit · dev

**something to make crispy fries with little or no oil**  
type: air fryer · requirements: little oil · grade 2: 72 · grade 1: 46

- `B0CGBPHDX5` $13.49 — Tasty Personal Air Fryer
- `B0CKP6Y6KB` $13.49 — Typhur Dome 2 Large AI Smart Air Fryer
- `B09BZVP4VW` $13.99 — Chefman TurboFry Touch Air Fryer
- `B0815KPZVB` $14.99 — Dash Tasti-Crisp Small Air Fryer
- … 68 more

### fryer-6 · need · test

**see-through air fryer so I can check on my food**  
type: air fryer · requirements: window · grade 2: 30 · grade 1: 88

- `B0CGMFGX87` $16.95 — Chefman 12-Quart 5-in-1 Air Fryer Oven with Digital Timer
- `B0FRQL4CLB` $19.95 — 10.6 QT Oilless XL Large Air Fryer
- `B0GC66KNNZ` $20.95 — Emphsism 12QT Large Dual Zone Air Fryer with Removable Divider
- `B0DK4QDYFZ` $21.49 — EDENPEER 6 Quart Large Air Fryer
- … 26 more

### fryer-7 · constraint · test

**big air fryer under $60**  
type: air fryer · requirements: large · max price $60 · grade 2: 60 · grade 1: 29

- `B09BZVP4VW` $13.99 — Chefman TurboFry Touch Air Fryer
- `B0CF2NH5YC` $16.49 — Mondial Air Fryer 8-in-1
- `B0CGMFGX87` $16.95 — Chefman 12-Quart 5-in-1 Air Fryer Oven with Digital Timer
- `B0DZX56NYT` $16.99 — CIARRA 12-in-1 Countertop Steam Oven with Air Fryer
- … 56 more

### fryer-8 · chat · dev

**airfryer toaster oven combo**  
type: air fryer · requirements: oven combo · grade 2: 51 · grade 1: 67

- `B0CGMFGX87` $16.95 — Chefman 12-Quart 5-in-1 Air Fryer Oven with Digital Timer
- `B0DZX56NYT` $16.99 — CIARRA 12-in-1 Countertop Steam Oven with Air Fryer
- `B0HBCWRTJC` $18.49 — Ninja DualZone Air Fryer
- `B0FRQL4CLB` $19.95 — 10.6 QT Oilless XL Large Air Fryer
- … 47 more

### coffee-1 · need · test

**single serve coffee maker that takes K-cups**  
type: coffee maker · requirements: K-cup / pod · grade 2: 35 · grade 1: 48

- `B0BP9T2B84` $10.95 — Cuisinart 12-Cup Coffee Maker
- `B0DWBJ6CM1` $13.49 — Keurig K-Express Single Serve K-Cup Pod Coffee Maker
- `B0973YH74Z` $14.99 — Keurig K-Supreme Plus SMART Coffee Maker
- `B08V8C8N42` $15.95 — Keurig K-Slim Single Serve K-Cup Pod Coffee Maker
- … 31 more

### coffee-2 · need · test

**12 cup coffee maker with a programmable timer**  
type: coffee maker · requirements: 12 cup, programmable · grade 2: 28 · grade 1: 55

- `B0BP9T2B84` $10.95 — Cuisinart 12-Cup Coffee Maker
- `B0HGNJDXLZ` $14.49 — Mr. Coffee® 12 Cup Coffee Maker
- `B0DR31TG5X` $21.95 — Pantrymade Dual Brew Coffee Maker
- `B01N6T5QNO` $21.99 — Cuisinart 12-Cup Coffee Maker
- … 24 more

### coffee-3 · need · dev

**coffee maker with a thermal carafe that keeps coffee hot for hours**  
type: coffee maker · requirements: thermal carafe · grade 2: 9 · grade 1: 74

- `B01N6T5QNO` $21.99 — Cuisinart 12-Cup Coffee Maker
- `B0CW4BPSJZ` $23.49 — Cuisinart Coffee Center 10-Cup Thermal Carafe Drip Coffee Maker and Single-Serve Brewer wi
- `B076PFMRGX` $25.49 — Bonavita 8 Cup Drip Coffee Maker Machine
- `B0FN9FHHSZ` $47.49 — Hamilton Beach Flexbrew Advanced 5-in-1 Drip & Single Serve Coffee Maker
- … 5 more

### coffee-4 · implicit · test

**machine that grinds the beans and brews fresh coffee**  
type: coffee maker · requirements: grinder · grade 2: 3 · grade 1: 80

- `B09HDFLF2X` $17.95 — Cuisinart Single-Serve Coffee Maker + Coffee Grinder with 8 oz.
- `B0GCLCWD7W` $34.95 — Gevi 10-Cup Grind-And-Brew Drip Coffee Maker with Built-In Burr Grinder
- `B0HHCXFN1P` $49.49 — Horavie Single Serve Coffee Maker with Built-in Grinder

### coffee-5 · implicit · test

**something to make espresso and lattes at home**  
type: coffee maker · requirements: espresso · grade 2: 5 · grade 1: 78

- `B0GYZ32QLK` $25.99 — Chefman Coffee Maker Espresso Machine Combo
- `B0B5W162ZP` $35.95 — Keurig K-Café SMART Single Serve Coffee Maker with WiFi Compatibility
- `B0CFFSNQNT` $47.49 — Nespresso Vertuo Next Coffee & Espresso Maker by Breville
- `B08HRM697D` $55.95 — De'Longhi All-in-One Espresso & Coffee Maker
- … 1 more

### coffee-6 · constraint · dev

**compact single-serve coffee maker for my office under $30**  
type: coffee maker · requirements: compact / single · max price $30 · grade 2: 14 · grade 1: 15

- `B0BP9T2B84` $10.95 — Cuisinart 12-Cup Coffee Maker
- `B0DWBJ6CM1` $13.49 — Keurig K-Express Single Serve K-Cup Pod Coffee Maker
- `B0973YH74Z` $14.99 — Keurig K-Supreme Plus SMART Coffee Maker
- `B08V8C8N42` $15.95 — Keurig K-Slim Single Serve K-Cup Pod Coffee Maker
- … 10 more

### coffee-7 · chat · test

**cofee maker that does iced coffee**  
type: coffee maker · requirements: iced · grade 2: 26 · grade 1: 57

- `B0BP9T2B84` $10.95 — Cuisinart 12-Cup Coffee Maker
- `B0HGNJDXLZ` $14.49 — Mr. Coffee® 12 Cup Coffee Maker
- `B0973YH74Z` $14.99 — Keurig K-Supreme Plus SMART Coffee Maker
- `B0CW4BPSJZ` $23.49 — Cuisinart Coffee Center 10-Cup Thermal Carafe Drip Coffee Maker and Single-Serve Brewer wi
- … 22 more

### vac-1 · need · test

**cordless vacuum that picks up pet hair**  
type: vacuum · requirements: cordless, pet hair · grade 2: 21 · grade 1: 69

- `B0DW237ZLB` $15.49 — Shark IP3253 PowerDetect Pet Plus Clean and Empty Cordless Stick Vacuum
- `B0FRLHPHM5` $20.95 — Corded Small Vacuum Cleaners for Home Stick Lightweight VA001
- `B09T4YZGQR` $22.95 — Shark AI Ultra Robot Vacuum
- `B075F4YTVF` $23.49 — Kenmore 81214 200 Series Pet Friendly Lightweight Bagged Canister Vacuum with HEPA
- … 17 more

### vac-2 · need · dev

**robot vacuum that cleans the floor by itself**  
type: vacuum · requirements: robot · grade 2: 5 · grade 1: 85

- `B0GDXV2KJ4` $16.49 — ROPVACNIC Robot Vacuum and Mop Combo 5200Pa Suction Robotic Cleaner
- `B09T4YZGQR` $22.95 — Shark AI Ultra Robot Vacuum
- `B0H41M32CZ` $31.49 — Bagotte Robot Vacuum and Mop Combo
- `B0DWX69JVG` $65.99 — roborock Q7 M5+ Robot Vacuum and Mop
- … 1 more

### vac-3 · need · test

**lightweight handheld vacuum for stairs and the car**  
type: vacuum · requirements: handheld, stairs / car · grade 2: 32 · grade 1: 58

- `B00JH98GR4` $11.49 — Shark Navigator Lift-Away Vacuum
- `B00X7R1FZ2` $18.99 — Shark NV752 Rotator Powered Lift-Away TruePet Upright Vacuum with HEPA Filter
- `B0DY22247J` $20.95 — Shark Rotator Lift-Away Vacuum
- `B0FRLHPHM5` $20.95 — Corded Small Vacuum Cleaners for Home Stick Lightweight VA001
- … 28 more

### vac-4 · implicit · test

**my dog sheds everywhere and I need to clean the carpet**  
type: vacuum · requirements: pet hair, carpet · grade 2: 52 · grade 1: 38

- `B00JH98GR4` $11.49 — Shark Navigator Lift-Away Vacuum
- `B0DW237ZLB` $15.49 — Shark IP3253 PowerDetect Pet Plus Clean and Empty Cordless Stick Vacuum
- `B0GDXV2KJ4` $16.49 — ROPVACNIC Robot Vacuum and Mop Combo 5200Pa Suction Robotic Cleaner
- `B00X7R1FZ2` $18.99 — Shark NV752 Rotator Powered Lift-Away TruePet Upright Vacuum with HEPA Filter
- … 48 more

### vac-5 · constraint · dev

**cordless vacuum under $50**  
type: vacuum · requirements: cordless · max price $50 · grade 2: 13 · grade 1: 37

- `B0DW237ZLB` $15.49 — Shark IP3253 PowerDetect Pet Plus Clean and Empty Cordless Stick Vacuum
- `B0FRLHPHM5` $20.95 — Corded Small Vacuum Cleaners for Home Stick Lightweight VA001
- `B09T4YZGQR` $22.95 — Shark AI Ultra Robot Vacuum
- `B075F4YTVF` $23.49 — Kenmore 81214 200 Series Pet Friendly Lightweight Bagged Canister Vacuum with HEPA
- … 9 more

### vac-6 · need · test

**vacuum with a HEPA filter, I have allergies**  
type: vacuum · requirements: HEPA · grade 2: 33 · grade 1: 57

- `B00JH98GR4` $11.49 — Shark Navigator Lift-Away Vacuum
- `B0DW237ZLB` $15.49 — Shark IP3253 PowerDetect Pet Plus Clean and Empty Cordless Stick Vacuum
- `B00X7R1FZ2` $18.99 — Shark NV752 Rotator Powered Lift-Away TruePet Upright Vacuum with HEPA Filter
- `B0DY22247J` $20.95 — Shark Rotator Lift-Away Vacuum
- … 29 more

### vac-7 · chat · test

**shark vacum upright**  
type: vacuum · requirements: Shark, upright · grade 2: 11 · grade 1: 79

- `B00JH98GR4` $11.49 — Shark Navigator Lift-Away Vacuum
- `B00X7R1FZ2` $18.99 — Shark NV752 Rotator Powered Lift-Away TruePet Upright Vacuum with HEPA Filter
- `B0091JG0LY` $27.95 — Shark Rotator Lift-Away Upright Vacuum with HEPA Filter
- `B0CRJXTKGK` $37.49 — Shark NV380 Navigator Lift-Away Deluxe Upright Vacuum with Large Dust Cup Capacity
- … 7 more

### ear-1 · need · dev

**earbuds with active noise cancelling for a loud subway**  
type: earbuds, headphones · requirements: ANC · grade 2: 27 · grade 1: 78

- `B0B1LVC5VZ` $14.49 — Soundcore by Anker Space A40 Adaptive Active Noise Cancelling Earbuds
- `B0HBVXBZPZ` $14.95 — Wireless Earbuds
- `B0GWLN2Y14` $21.99 — Soundcore Liberty 5 Pro Max by Anker Wireless Earbuds
- `B0FT54NWY8` $22.99 — Status Pro X Wireless Earbuds
- … 23 more

### ear-2 · need · test

**earbuds that won't fall out when I run**  
type: earbuds, headphones · requirements: ear hooks · grade 2: 24 · grade 1: 81

- `B0HGB5FNC7` $15.95 — Sports Wireless Earbuds with EarHooks Bluetooth Headphones with ENC Mic
- `B0HGMBD69L` $17.49 — Wireless Earbuds
- `B0H4TB31X6` $18.95 — Ear buds Wireless Bluetooth earbuds IP7 with HIFI Stereo for Sport/Workout
- `B0HBWW3958` $18.97 — Wireless Earbuds
- … 20 more

### ear-3 · constraint · test

**waterproof earbuds for the gym under $25**  
type: earbuds, headphones · requirements: waterproof, gym · max price $25 · grade 2: 22 · grade 1: 9

- `B0F1CPH6TN` $11.49 — TOZO O2 Open Ear Wireless Earbuds
- `B0H6N1DGY7` $13.99 — T8 Wireless Ear Buds Bluetooth Headphones with Mic
- `B0HGB5FNC7` $15.95 — Sports Wireless Earbuds with EarHooks Bluetooth Headphones with ENC Mic
- `B0H5HT2B77` $16.49 — Wireless Earbuds BT5.4 Earbuds 48H LED Display IP7 ComfortFit Sports Black
- … 18 more

### ear-4 · implicit · dev

**something to listen to music in bed while sleeping on my side**  
type: earbuds, headphones · requirements: sleep · grade 2: 7 · grade 1: 98

- `B09M75RG8L` $15.99 — LC-dolida Sleep Headphones
- `B0CSNQ5SWV` $25.95 — Sleep Headphones
- `B07T6FNLQV` $33.49 — LC-dolida Sleep Headphones
- `B08S2WXBP8` $36.95 — MUSICOZY Sleep Headphones Bluetooth 5.4 Sleep Eye Mask with HD Speakers
- … 3 more

### ear-5 · need · test

**earbuds that translate languages in real time**  
type: earbuds, headphones · requirements: translation · grade 2: 6 · grade 1: 99

- `B09CYL1C2X` $22.49 — Boean Bluetooth Headphones
- `B0F62QJSJR` $24.95 — ANFIER M6 AI Offline Translation Earbuds Real Time 144 Languages Two-Way Translator Audifo
- `B0HGKPYWST` $30.02 — OKEEFE Wireless Ear Buds Bluetooth Earbuds Translation Earbuds Real Time 70H Playtime Wire
- `B0FNWCYLZN` $38.95 — Soundcore P31i by Anker Translation Earbuds with Real-Time Adaptive ANC
- … 2 more

### ear-6 · need · test

**wireless earbuds with long battery life for all-day listening**  
type: earbuds, headphones · requirements: long playtime · grade 2: 40 · grade 1: 65

- `B0B1LVC5VZ` $14.49 — Soundcore by Anker Space A40 Adaptive Active Noise Cancelling Earbuds
- `B0HGB5FNC7` $15.95 — Sports Wireless Earbuds with EarHooks Bluetooth Headphones with ENC Mic
- `B0HGMBD69L` $17.49 — Wireless Earbuds
- `B0H4TB31X6` $18.95 — Ear buds Wireless Bluetooth earbuds IP7 with HIFI Stereo for Sport/Workout
- … 36 more

### ear-7 · chat · dev

**cheap airpods alternative under 20**  
type: earbuds, headphones · requirements: — · max price $20 · grade 2: 17 · grade 1: 0

- `B0F1CPH6TN` $11.49 — TOZO O2 Open Ear Wireless Earbuds
- `B0HBGKNJ75` $13.49 — Sennheiser Momentum True Wireless 5 Bluetooth Earbuds
- `B0H6N1DGY7` $13.99 — T8 Wireless Ear Buds Bluetooth Headphones with Mic
- `B0B1LVC5VZ` $14.49 — Soundcore by Anker Space A40 Adaptive Active Noise Cancelling Earbuds
- … 13 more

### ear-8 · need · test

**neckband bluetooth headphones**  
type: earbuds, headphones · requirements: neckband · grade 2: 5 · grade 1: 100

- `B0734S1YBS` $35.49 — Otium Bluetooth Earbuds Wireless Headphones Bluetooth Headphones
- `B09YLFHFDW` $52.49 — Sony WI-C100 Wireless in-Ear Bluetooth Headphones with Built-in Mic
- `B0GTLR8ZQL` $52.49 — Neckband Bluetooth Headphones with Qualcomm® aptX-HD
- `B0FH1MJGB1` $59.99 — Rythflo 32dB Active Noise Cancelling Neckband Bluetooth Headphones
- … 1 more

### bag-1 · need · test

**backpack that fits a 17 inch laptop**  
type: backpack · requirements: 17 inch · grade 2: 10 · grade 1: 30

- `B006HFJA12` $16.99 — SWISSGEAR 1900 ScanSmart Laptop Backpack
- `B0FLF945MD` $16.99 — JanSport 34L Cool Backpack
- `B0FNJVY4P9` $20.99 — Travel Backpack for Men
- `B0GW83YCSN` $22.49 — VANKEAN 17.3 Inch Laptop Backpack for Women Large Capacity
- … 6 more

### bag-2 · need · dev

**backpack for a 3 day hiking trip**  
type: backpack · requirements: multi-day · grade 2: 10 · grade 1: 30

- `B0D5YXZD6R` $13.49 — Military Tactical Backpack for Men Waterproof Daypack 3 Day Assault Pack Molle Bag with Wa
- `B09XJWCVTT` $22.99 — Military tactical backpack
- `B0BJ6W3HFH` $32.99 — MIER Large Duffle Bag Backpack for Travel Camping Gym Sports
- `B075VJZWNH` $34.54 — SAMURAI TACTICAL Wakizashi Tactical Backpack
- … 6 more

### bag-3 · need · test

**carry-on travel backpack that fits airline rules**  
type: backpack · requirements: carry-on · grade 2: 18 · grade 1: 22

- `B09ZDLL8C7` $12.49 — Travel Duffle Bag for men 40L Medium Sports Gym Bag with Wet Pocket & Shoes Compartment We
- `B0GYML7G8V` $12.99 — LOVEVOOK Laptop Backpack with Cute Pendant
- `B0DL8W99LM` $16.99 — LOVEVOOK Laptop Backpack for Women with Pouch Pocket for Large Capacity Cup
- `B0FNJVY4P9` $20.99 — Travel Backpack for Men
- … 14 more

### bag-4 · need · test

**school backpack for a teenage girl**  
type: backpack · requirements: school, girls · grade 2: 6 · grade 1: 34

- `B0DL8W99LM` $16.99 — LOVEVOOK Laptop Backpack for Women with Pouch Pocket for Large Capacity Cup
- `B0GW83YCSN` $22.49 — VANKEAN 17.3 Inch Laptop Backpack for Women Large Capacity
- `B09G1TPWBQ` $26.95 — Casual Laptop Backpack for Men and Women
- `B0H1BJ2N1S` $31.95 — School Backpack for Teen Girls Backpacks Corduroy School Bags
- … 2 more

### bag-5 · chat · dev

**gym bag backpack w shoe compartment**  
type: backpack · requirements: shoe compartment · grade 2: 4 · grade 1: 36

- `B09ZDLL8C7` $12.49 — Travel Duffle Bag for men 40L Medium Sports Gym Bag with Wet Pocket & Shoes Compartment We
- `B0CMTFG7VQ` $31.95 — Lyweem Travel Duffle Bag for Men 60L Medium Lightweight Sports Gym Bag Traveling Duffel Ba
- `B0BJ6W3HFH` $32.99 — MIER Large Duffle Bag Backpack for Travel Camping Gym Sports
- `B0D14MCSGH` $42.99 — MIER Large Duffle Bag Backpack for Travel Camping Gym Sports

### bag-6 · implicit · test

**something to carry my laptop to the office every day**  
type: backpack · requirements: laptop · grade 2: 32 · grade 1: 8

- `B0GYML7G8V` $12.99 — LOVEVOOK Laptop Backpack with Cute Pendant
- `B0D5YXZD6R` $13.49 — Military Tactical Backpack for Men Waterproof Daypack 3 Day Assault Pack Molle Bag with Wa
- `B006HFJA12` $16.99 — SWISSGEAR 1900 ScanSmart Laptop Backpack
- `B0DL8W99LM` $16.99 — LOVEVOOK Laptop Backpack for Women with Pouch Pocket for Large Capacity Cup
- … 28 more

### lotion-1 · need · test

**lotion for very dry, cracked skin**  
type: lotion · requirements: very dry · grade 2: 23 · grade 1: 50

- `B07BRDVQ4B` $14.95 — Amlactin Daily Nourish Body Lotion
- `B0034F9K36` $14.99 — Jergens Ultra Healing Body Lotion
- `B0CWVS53P2` $16.49 — Gold Bond Cocoa Butter Glow Daily Hydrating Lotion for Dry Skin
- `B0D6X6CKBX` $23.49 — CeraVe Intensive Moisturizing Lotion
- … 19 more

### lotion-2 · need · dev

**fragrance-free body lotion for sensitive skin**  
type: lotion · requirements: fragrance-free, sensitive · grade 2: 11 · grade 1: 62

- `B0GHZBPKGH` $16.49 — Cetaphil Nourishing Body Lotion
- `B0C7WTPT64` $16.95 — eos Shea Better Sensitive Skin Body Lotion- Fragrance Free
- `B0BLY1CWJ4` $20.99 — Aveeno Daily Moisturizing Body Lotion
- `B07DJPC8JB` $21.49 — Neutrogena Hydro Boost Body Lotion Gel Cream Fragrance-Free 16 fl. oz
- … 7 more

### lotion-3 · need · test

**body lotion with shea butter**  
type: lotion · requirements: shea / cocoa butter · grade 2: 26 · grade 1: 47

- `B08KT5HM98` $12.95 — eos Shea Better Body Lotion- Coconut Waters
- `B09YT7WTFS` $13.99 — Naturium Bio-Lipid Restoring Body Lotion
- `B0CWVS53P2` $16.49 — Gold Bond Cocoa Butter Glow Daily Hydrating Lotion for Dry Skin
- `B0C7WTPT64` $16.95 — eos Shea Better Sensitive Skin Body Lotion- Fragrance Free
- … 22 more

### lotion-4 · need · test

**lotion with urea or ceramides to repair my skin barrier**  
type: lotion · requirements: urea / ceramides · grade 2: 9 · grade 1: 64

- `B003JT8PKQ` $21.49 — Lubriderm Daily Moisture Body Lotion + Pro-Ceramide
- `B0D6X6CKBX` $23.49 — CeraVe Intensive Moisturizing Lotion
- `B003BMJGKE` $26.99 — Eucerin Advanced Repair Lotion
- `B08G9K79FC` $26.99 — Lubriderm Advanced Therapy Hand & Body Lotion
- … 5 more

### lotion-5 · need · dev

**body moisturizer for dry skin**  
type: lotion · requirements: dry skin · grade 2: 52 · grade 1: 21

- `B08KT5HM98` $12.95 — eos Shea Better Body Lotion- Coconut Waters
- `B07BRDVQ4B` $14.95 — Amlactin Daily Nourish Body Lotion
- `B0034F9K36` $14.99 — Jergens Ultra Healing Body Lotion
- `B0CWVS53P2` $16.49 — Gold Bond Cocoa Butter Glow Daily Hydrating Lotion for Dry Skin
- … 48 more

### sham-1 · need · test

**shampoo that gets rid of dandruff**  
type: shampoo · requirements: dandruff · grade 2: 5 · grade 1: 56

- `B0GFY2BHCN` $23.95 — Head & Shoulders Tea Tree Oil 2-in-1 Anti-Dandruff Shampoo and Conditioner
- `B0BQJ3TCPQ` $28.49 — Rosemary and Biotin Shampoo for Thinning Hair
- `B0CG79QK1V` $32.49 — Head & Shoulders Anti-Dandruff Shampoo
- `B01NAAZEHL` $38.95 — Head and Shoulders Classic Clean 2-in-1 Anti-Dandruff Shampoo + Conditioner 8.45 Fl Oz
- … 1 more

### sham-2 · need · test

**sulfate-free shampoo for color treated hair**  
type: shampoo · requirements: sulfate-free, color safe · grade 2: 10 · grade 1: 51

- `B09252NQJ9` $12.99 — Kristin Ess Hair One Signature Shampoo with Avocado Oil + Castor Oil for Women
- `B00G187BFW` $19.95 — COLOR WOW Color Security Shampoo
- `B0BHZPGH4P` $27.95 — Shea Moisture Jamaican Black Castor Oil Shampoo Strengthen & Restore 24oz
- `B0BQJ3TCPQ` $28.49 — Rosemary and Biotin Shampoo for Thinning Hair
- … 6 more

### sham-3 · need · dev

**shampoo for thinning hair**  
type: shampoo · requirements: thinning · grade 2: 5 · grade 1: 56

- `B0BQJ3TCPQ` $28.49 — Rosemary and Biotin Shampoo for Thinning Hair
- `B00ADRH2OM` $35.99 — OGX Thick & Full + Biotin & Collagen Volumizing Shampoo
- `B071NVVNK3` $49.95 — OGX Thick & Full + Biotin & Collagen Volumizing Shampoo
- `B0BS56VQGF` $58.49 — Pantene Sulfate Free Shampoo with Rice Water
- … 1 more

### sham-4 · implicit · test

**my scalp is itchy and flaky, what should I wash my hair with**  
type: shampoo · requirements: dandruff · grade 2: 5 · grade 1: 56

- `B0GFY2BHCN` $23.95 — Head & Shoulders Tea Tree Oil 2-in-1 Anti-Dandruff Shampoo and Conditioner
- `B0BQJ3TCPQ` $28.49 — Rosemary and Biotin Shampoo for Thinning Hair
- `B0CG79QK1V` $32.49 — Head & Shoulders Anti-Dandruff Shampoo
- `B01NAAZEHL` $38.95 — Head and Shoulders Classic Clean 2-in-1 Anti-Dandruff Shampoo + Conditioner 8.45 Fl Oz
- … 1 more

### sham-5 · chat · test

**shampoo curly hair no sulfate**  
type: shampoo · requirements: curly, sulfate-free · grade 2: 3 · grade 1: 58

- `B09252NQJ9` $12.99 — Kristin Ess Hair One Signature Shampoo with Avocado Oil + Castor Oil for Women
- `B08PF9H18N` $13.99 — Shea Moisture Coconut & Hibiscus Shampoo for Curly Hair Hydrating 24oz
- `B0BHZPGH4P` $27.95 — Shea Moisture Jamaican Black Castor Oil Shampoo Strengthen & Restore 24oz

### serum-1 · need · dev

**vitamin C serum that fades dark spots**  
type: serum · requirements: vitamin C, dark spots · grade 2: 24 · grade 1: 66

- `B0FR381VD2` $10.99 — Tranexamic Acid Serum
- `B07PNCCLD2` $15.49 — CeraVe Skin Brightening Vitamin C Serum for Face with Hyaluronic Acid
- `B01EKUBU5Y` $15.95 — TruSkin Brightening Vitamin C Serum for Face with Hyaluronic Acid
- `B0D8W1YVBX` $15.99 — EQQUALBERRY Vitamin Illuminating Serum
- … 20 more

### serum-2 · need · test

**hyaluronic acid serum for dehydrated skin**  
type: serum · requirements: hyaluronic · grade 2: 49 · grade 1: 41

- `B08RD9ZZT7` $13.49 — Good Molecules Hyaluronic Acid Serum for Face
- `B0B2KM4MKQ` $14.49 — Naturium Niacinamide Face Serum 12% Plus Zinc 2% Jumbo
- `B07PNCCLD2` $15.49 — CeraVe Skin Brightening Vitamin C Serum for Face with Hyaluronic Acid
- `B01EKUBU5Y` $15.95 — TruSkin Brightening Vitamin C Serum for Face with Hyaluronic Acid
- … 45 more

### serum-3 · need · test

**retinol serum for wrinkles**  
type: serum · requirements: retinol, wrinkles · grade 2: 21 · grade 1: 69

- `B08H5ZNR78` $16.49 — NassifMD Hydro-Screen Serum Hyaluronic Acid Ceramides Retinol Firming
- `B0D8W2W8C2` $23.95 — EQQUALBERRY Bakuchiol Plumping Serum
- `B0DBRVHR38` $26.49 — RoC Derm Correxion Retinol Firming Serum Stick with Antioxidants to Visibly Tighten and Fi
- `B0GVSXFYWP` $28.95 — Retinol Serum for Face
- … 17 more

### serum-4 · need · dev

**serum for acne-prone skin**  
type: serum · requirements: acne · grade 2: 30 · grade 1: 60

- `B0FR381VD2` $10.99 — Tranexamic Acid Serum
- `B0B2KM4MKQ` $14.49 — Naturium Niacinamide Face Serum 12% Plus Zinc 2% Jumbo
- `B07PNCCLD2` $15.49 — CeraVe Skin Brightening Vitamin C Serum for Face with Hyaluronic Acid
- `B0H994L3ST` $16.49 — 20% Vitamin C Serum For Face‑Anti Aging & Wrinkle Serum With Vitamin C
- … 26 more

### serum-5 · need · test

**anti-aging serum**  
type: serum · requirements: anti-aging · grade 2: 63 · grade 1: 27

- `B0FR381VD2` $10.99 — Tranexamic Acid Serum
- `B08RD9ZZT7` $13.49 — Good Molecules Hyaluronic Acid Serum for Face
- `B0B2KM4MKQ` $14.49 — Naturium Niacinamide Face Serum 12% Plus Zinc 2% Jumbo
- `B01EKUBU5Y` $15.95 — TruSkin Brightening Vitamin C Serum for Face with Hyaluronic Acid
- … 59 more

### serum-6 · need · test

**eye serum for dark circles and puffiness**  
type: serum · requirements: eye, dark circles / puffiness · grade 2: 3 · grade 1: 87

- `B0DBRVHR38` $26.49 — RoC Derm Correxion Retinol Firming Serum Stick with Antioxidants to Visibly Tighten and Fi
- `B00387F42G` $33.49 — RoC Retinol Correxion Deep Wrinkle Retinol Face Serum
- `B088C7S4VL` $50.49 — RoC Vitamin C Serum for Face Multi Correxion Revive + Glow

### chair-1 · need · dev

**office chair with adjustable lumbar support for back pain**  
type: office chair · requirements: adjustable lumbar · grade 2: 55 · grade 1: 45

- `B0D9NM42KY` $14.99 — Office Chair
- `B0GVMSQRJF` $15.99 — Ergonomic Office Chair 330 lb with Wheels
- `B0H2B94R5F` $16.49 — Ergonomic Home Office Chair
- `B0CZBG2X2N` $17.95 — HON Convergence Ergonomic Office Chair
- … 51 more

### chair-2 · need · test

**big and tall office chair for 400 lbs**  
type: office chair · requirements: big & tall · grade 2: 22 · grade 1: 78

- `B0H8S7KB5K` $23.99 — Big & Tall Ergonomic Office Chair Heavy Duty Desk Chair
- `B0F1LH4SYX` $28.99 — Ergonomic Office Chair
- `B0HHYXCHS2` $28.99 — Ergonomic Office Chair
- `B0H7JJMFF8` $31.49 — Marsail Big and Tall Ergonomic Office Chair with 6D Armrests
- … 18 more

### chair-3 · need · test

**office chair with a footrest so I can lean back and nap**  
type: office chair · requirements: footrest · grade 2: 11 · grade 1: 89

- `B0DWXC4H6C` $27.95 — Mesh Ergonomic Office Chair with Footrest
- `B0H86CJGSF` $32.49 — Big and Tall Office Chair with Footrest
- `B0GZNN5JWH` $32.99 — Criss Cross Legged Office Chair
- `B0H1FPJ2GG` $33.49 — Ergonomic Office Chair with Footrest
- … 7 more

### chair-4 · constraint · dev

**breathable mesh office chair under $50**  
type: office chair · requirements: mesh · max price $50 · grade 2: 45 · grade 1: 13

- `B0D9NM42KY` $14.99 — Office Chair
- `B0H2B94R5F` $16.49 — Ergonomic Home Office Chair
- `B01D7P5BFS` $16.95 — Amazon Basics Low Back Office Chair
- `B0CZBG2X2N` $17.95 — HON Convergence Ergonomic Office Chair
- … 41 more

### chair-5 · implicit · test

**I sit at my computer 10 hours a day and my lower back hurts**  
type: office chair · requirements: adjustable lumbar · grade 2: 55 · grade 1: 45

- `B0D9NM42KY` $14.99 — Office Chair
- `B0GVMSQRJF` $15.99 — Ergonomic Office Chair 330 lb with Wheels
- `B0H2B94R5F` $16.49 — Ergonomic Home Office Chair
- `B0CZBG2X2N` $17.95 — HON Convergence Ergonomic Office Chair
- … 51 more

### chair-6 · need · test

**office chair with a headrest**  
type: office chair · requirements: headrest · grade 2: 52 · grade 1: 48

- `B0GVMSQRJF` $15.99 — Ergonomic Office Chair 330 lb with Wheels
- `B0GQLW9M3K` $18.95 — Office Chair Ergonomic Desk Chair with Adjustable Headrest Lumbar Support
- `B0DCJDC1PJ` $21.95 — Ergonomic Office Chair
- `B0DGPSLNCH` $21.95 — HON Altern Ergonomic Office Chair
- … 48 more

### chair-7 · chat · dev

**office chair w flip up arms**  
type: office chair · requirements: flip-up arms · grade 2: 42 · grade 1: 58

- `B0D9NM42KY` $14.99 — Office Chair
- `B0H2B94R5F` $16.49 — Ergonomic Home Office Chair
- `B0HDCM6RGY` $17.99 — Ergonomic Home Office Chair
- `B0GQLW9M3K` $18.95 — Office Chair Ergonomic Desk Chair with Adjustable Headrest Lumbar Support
- … 38 more

### dumb-1 · need · test

**adjustable dumbbells to replace a whole rack**  
type: dumbbell · requirements: adjustable · grade 2: 47 · grade 1: 36

- `B0FX4J3MMF` $13.49 — Adjustable Dumbbell Set Storage Case Included All Gender Home Gym Weights
- `B08M3LQ4ZC` $15.95 — Adjustable-Dumbbells-Sets
- `B0DDKGFGSS` $16.49 — Amazon Basics Adjustable Dumbbell
- `B0D7GG57YV` $19.95 — Adjustable Dumbbell Set
- … 43 more

### dumb-2 · need · test

**light 3 lb dumbbells for women**  
type: dumbbell · requirements: light · grade 2: 30 · grade 1: 53

- `B074DZ5YL9` $13.49 — Amazon Basics Rubber Hex Dumbbell Hand Weight
- `B0DJBG2F7C` $14.49 — Yes4All Hex Dumbbells
- `B0D7GG57YV` $19.95 — Adjustable Dumbbell Set
- `B074DZGRMG` $20.49 — Amazon Basics Rubber Hex Dumbbell Hand Weight
- … 26 more

### dumb-3 · need · dev

**neoprene coated dumbbells that won't scratch the floor**  
type: dumbbell · requirements: neoprene · grade 2: 14 · grade 1: 69

- `B0FZ9CRJTR` $18.95 — Balelinko Home Gym Equipment Workouts Strength Training Weight Loss Pilates Yoga Dumbbell 
- `B01LR5SAIA` $21.95 — Amazon Basics Neoprene Dumbbell Hand Weights for Exercise and Muscle Toning
- `B0D343X9V2` $23.99 — CAP Barbell Neoprene Dumbbell Weights Pairs & Sets
- `B01LR5SEKE` $25.99 — Amazon Basics Neoprene Dumbbell Hand Weights for Exercise and Muscle Toning
- … 10 more

### dumb-4 · need · test

**dumbbells where I can change the weight**  
type: dumbbell · requirements: adjustable · grade 2: 47 · grade 1: 36

- `B0FX4J3MMF` $13.49 — Adjustable Dumbbell Set Storage Case Included All Gender Home Gym Weights
- `B08M3LQ4ZC` $15.95 — Adjustable-Dumbbells-Sets
- `B0DDKGFGSS` $16.49 — Amazon Basics Adjustable Dumbbell
- `B0D7GG57YV` $19.95 — Adjustable Dumbbell Set
- … 43 more

### dumb-5 · implicit · test

**weights for home workouts that don't take much space**  
type: dumbbell · requirements: space saving · grade 2: 51 · grade 1: 32

- `B0FX4J3MMF` $13.49 — Adjustable Dumbbell Set Storage Case Included All Gender Home Gym Weights
- `B08M3LQ4ZC` $15.95 — Adjustable-Dumbbells-Sets
- `B0DDKGFGSS` $16.49 — Amazon Basics Adjustable Dumbbell
- `B0D7GG57YV` $19.95 — Adjustable Dumbbell Set
- … 47 more

### heat-1 · need · dev

**small heater for under my desk at the office**  
type: heater · requirements: small / desk · grade 2: 21 · grade 1: 83

- `B07K1HHS7V` $16.95 — BLACK+DECKER Personal Ceramic Heater
- `B0F196VYVP` $21.95 — Small Portable Space Heater for Indoor Use
- `B0BG4ML55H` $26.95 — 1500W Small PTC Ceramic Space Heater for Indoor Use
- `B0BKGN8VFF` $30.49 — Gaiatop Small Space Heater for Indoor Use
- … 17 more

### heat-2 · need · test

**bedroom heater with a thermostat and tip-over shut off**  
type: heater · requirements: thermostat, tip-over · grade 2: 53 · grade 1: 51

- `B0FY2J2SSG` $10.99 — 17 inches Space Heater for Indoor Use
- `B0FP4HPW64` $13.49 — Space Heaters for Indoor Use
- `B0F8VH3TKQ` $14.95 — Space Heaters for Indoor Use with Thermostat
- `B0DBQV5DG2` $15.99 — DREO Space Heaters for Indoor Use
- … 49 more

### heat-3 · need · test

**heater that can warm a large living room**  
type: heater · requirements: large room · grade 2: 25 · grade 1: 79

- `B08TGXDRNZ` $10.95 — PELONIS Radiator Heater for Large Space
- `B0FY2J2SSG` $10.99 — 17 inches Space Heater for Indoor Use
- `B0DBQV5DG2` $15.99 — DREO Space Heaters for Indoor Use
- `B0FJF9YR4F` $17.99 — Ballu Convection Heater for Large Room With Digital Remote&Wifi App
- … 21 more

### heat-4 · need · dev

**quiet heater I can sleep with**  
type: heater · requirements: quiet · grade 2: 59 · grade 1: 45

- `B08TGXDRNZ` $10.95 — PELONIS Radiator Heater for Large Space
- `B0FY2J2SSG` $10.99 — 17 inches Space Heater for Indoor Use
- `B0FP4HPW64` $13.49 — Space Heaters for Indoor Use
- `B0DBQV5DG2` $15.99 — DREO Space Heaters for Indoor Use
- … 55 more

### heat-5 · implicit · test

**my feet are freezing under my desk at work**  
type: heater · requirements: small / desk · grade 2: 21 · grade 1: 83

- `B07K1HHS7V` $16.95 — BLACK+DECKER Personal Ceramic Heater
- `B0F196VYVP` $21.95 — Small Portable Space Heater for Indoor Use
- `B0BG4ML55H` $26.95 — 1500W Small PTC Ceramic Space Heater for Indoor Use
- `B0BKGN8VFF` $30.49 — Gaiatop Small Space Heater for Indoor Use
- … 17 more

### heat-6 · need · test

**bedroom space heater with a remote control**  
type: heater · requirements: remote · grade 2: 52 · grade 1: 52

- `B0FY2J2SSG` $10.99 — 17 inches Space Heater for Indoor Use
- `B0FP4HPW64` $13.49 — Space Heaters for Indoor Use
- `B077JM5PB9` $13.95 — DR. INFRARED HEATER Portable Infrared Indoor and Outdoor Space Heater for Patio
- `B0F8VH3TKQ` $14.95 — Space Heaters for Indoor Use with Thermostat
- … 48 more

### heat-7 · constraint · dev

**energy saving heater under $30**  
type: heater · requirements: energy saving · max price $30 · grade 2: 17 · grade 1: 12

- `B08TGXDRNZ` $10.95 — PELONIS Radiator Heater for Large Space
- `B0FP4HPW64` $13.49 — Space Heaters for Indoor Use
- `B0DBQV5DG2` $15.99 — DREO Space Heaters for Indoor Use
- `B0FJF9YR4F` $17.99 — Ballu Convection Heater for Large Room With Digital Remote&Wifi App
- … 13 more

### heat-8 · chat · test

**space heater oscilating w remote**  
type: heater · requirements: oscillating, remote · grade 2: 25 · grade 1: 79

- `B0FY2J2SSG` $10.99 — 17 inches Space Heater for Indoor Use
- `B0FP4HPW64` $13.49 — Space Heaters for Indoor Use
- `B0F192PKMF` $15.95 — Space Heater
- `B0C8TX47J6` $19.99 — DREO Quiet Space Heater
- … 21 more

### sbag-1 · need · test

**sleeping bag for winter camping around 0 degrees**  
type: sleeping bag · requirements: cold rated · grade 2: 52 · grade 1: 25

- `B09LMNHNZQ` $11.49 — Teton LEEF Lightweight Mummy Sleeping Bag for Camping
- `B07BHJ2YYG` $15.49 — 3-4 Season Sleeping Bag for Adults & Teens
- `B0856T1KCJ` $17.95 — SWTMERRY Sleeping Bag 3 Seasons
- `B0BXSVB461` $18.49 — 6 Pack Bulk Sleeping Bags for Homeless Donation
- … 48 more

### sbag-2 · need · dev

**lightweight sleeping bag for backpacking**  
type: sleeping bag · requirements: lightweight · grade 2: 55 · grade 1: 22

- `B09LMNHNZQ` $11.49 — Teton LEEF Lightweight Mummy Sleeping Bag for Camping
- `B0D645QP7Q` $15.49 — Coleman Autumn Glen Sleeping Bag
- `B0856T1KCJ` $17.95 — SWTMERRY Sleeping Bag 3 Seasons
- `B0BXSVB461` $18.49 — 6 Pack Bulk Sleeping Bags for Homeless Donation
- … 51 more

### sbag-3 · need · test

**sleeping bag for kids**  
type: sleeping bag · requirements: kids · grade 2: 17 · grade 1: 60

- `B0856T1KCJ` $17.95 — SWTMERRY Sleeping Bag 3 Seasons
- `B004FFJNAY` $20.99 — Woolino 4 Season Ultimate Baby Sleeping Bag
- `B074W4CPVV` $22.49 — FARLAND Sleeping Bag for Adults
- `B09KBN8GPC` $23.95 — MEREZA 0 Degree Winter Sleeping Bag for Adults Kids with Pillow
- … 13 more

### sbag-4 · need · test

**double sleeping bag for two people**  
type: sleeping bag · requirements: double · grade 2: 12 · grade 1: 65

- `B0DJQRD3Q7` $24.49 — Elevon Double Sleeping Bag for Adults with 2 Pillows
- `B0CRGTSVJL` $25.49 — Cotton Flannel Double Sleeping Bag
- `B0DJQRSD8Z` $35.49 — Elevon Double Sleeping Bag for Adults with 2 Pillows
- `B0CTQJSG18` $39.95 — Naturehike Double Sleeping Bag for Adults with Pillows for Couples & Family
- … 8 more

### sbag-5 · need · dev

**sleeping bag for cold weather camping**  
type: sleeping bag · requirements: cold rated · grade 2: 52 · grade 1: 25

- `B09LMNHNZQ` $11.49 — Teton LEEF Lightweight Mummy Sleeping Bag for Camping
- `B07BHJ2YYG` $15.49 — 3-4 Season Sleeping Bag for Adults & Teens
- `B0856T1KCJ` $17.95 — SWTMERRY Sleeping Bag 3 Seasons
- `B0BXSVB461` $18.49 — 6 Pack Bulk Sleeping Bags for Homeless Donation
- … 48 more

### sbag-6 · chat · test

**sleepin bag w pillow**  
type: sleeping bag · requirements: pillow · grade 2: 16 · grade 1: 61

- `B09KBN8GPC` $23.95 — MEREZA 0 Degree Winter Sleeping Bag for Adults Kids with Pillow
- `B0DJQRD3Q7` $24.49 — Elevon Double Sleeping Bag for Adults with 2 Pillows
- `B0G62PLVS7` $27.49 — MEREZA Flannel Sleeping Bag for Adults Mens with Pillow
- `B0GVSP989L` $29.49 — Camping Sleeping Bags for Adults Kids Teens
- … 12 more

### kb-1 · need · test

**quiet keyboard for the office that isn't clicky**  
type: keyboard · requirements: quiet · grade 2: 33 · grade 1: 90

- `B0FC6CMFXH` $13.95 — YUNZII X98 Clear Wireless Mechanical Keyboard with Knob
- `B0CQM9BCP8` $15.95 — AJAZZ AK820 Mechanical Gaming Keyboard 75% Wired TKL Hot Swappable-Black
- `B00NLZUM36` $22.99 — Redragon S101-3 PRO Gaming Keyboard and Mouse
- `B0GK9YF2KF` $23.49 — Newmen GM682 Wired Mechanical Keyboard
- … 29 more

### kb-2 · need · dev

**wireless mechanical keyboard with a number pad**  
type: keyboard · requirements: wireless, mechanical, numpad · grade 2: 30 · grade 1: 93

- `B0DKN46FXP` $12.99 — AULA F99 Pro Wireless Mechanical Keyboard with Number Pad
- `B0FC6CMFXH` $13.95 — YUNZII X98 Clear Wireless Mechanical Keyboard with Knob
- `B0BQ732228` $15.49 — RK ROYAL KLUDGE RK96 RGB Wireless Mechanical Gaming Keyboard w/Wrist Rest
- `B0FT17HS9V` $15.95 — Hexgears Wireless Mechanical Keyboard with Wrist Rest
- … 26 more

### kb-3 · need · test

**compact 60% or 65% keyboard for gaming**  
type: keyboard · requirements: compact · grade 2: 9 · grade 1: 114

- `B0DGLVKKL1` $21.99 — EVO Compact 61 Mechanical Gaming Keyboard
- `B0GK9YF2KF` $23.49 — Newmen GM682 Wired Mechanical Keyboard
- `B0CNP1BG1W` $23.99 — RK ROYAL KLUDGE R65 Wired Gaming Keyboard with Volume Knob
- `B098LG3N6R` $25.95 — MageGee Portable 60% Mechanical Gaming Keyboard
- … 5 more

### kb-4 · need · test

**ergonomic keyboard to stop wrist pain**  
type: keyboard · requirements: ergonomic · grade 2: 21 · grade 1: 102

- `B0BQ732228` $15.49 — RK ROYAL KLUDGE RK96 RGB Wireless Mechanical Gaming Keyboard w/Wrist Rest
- `B0FT17HS9V` $15.95 — Hexgears Wireless Mechanical Keyboard with Wrist Rest
- `B09DKQWTNC` $17.49 — AULA F2088 Typewriter Style Mechanical Gaming Keyboard Wired
- `B09X6FKCBD` $22.49 — Razer Ornata V3 Gaming Keyboard
- … 17 more

### kb-5 · implicit · dev

**something to type on that works with my mac and ipad**  
type: keyboard · requirements: mac / ipad · grade 2: 70 · grade 1: 53

- `B0DCVPGB9N` $14.49 — Keychron K2 HE Wireless Magnetic Hall Effect Custom Keyboard 75% Layout
- `B0CQM9BCP8` $15.95 — AJAZZ AK820 Mechanical Gaming Keyboard 75% Wired TKL Hot Swappable-Black
- `B09DKQWTNC` $17.49 — AULA F2088 Typewriter Style Mechanical Gaming Keyboard Wired
- `B0CMWK8YGY` $20.95 — EPOMAKER Ajazz AK820 Pro Wireless Mechanical Keyboard with TFT Display&Knob
- … 66 more

### kb-6 · need · test

**wireless mechanical keyboard with RGB lighting**  
type: keyboard · requirements: mechanical, wireless, RGB · grade 2: 49 · grade 1: 74

- `B0DKN46FXP` $12.99 — AULA F99 Pro Wireless Mechanical Keyboard with Number Pad
- `B0FC6CMFXH` $13.95 — YUNZII X98 Clear Wireless Mechanical Keyboard with Knob
- `B0BQ732228` $15.49 — RK ROYAL KLUDGE RK96 RGB Wireless Mechanical Gaming Keyboard w/Wrist Rest
- `B0FT17HS9V` $15.95 — Hexgears Wireless Mechanical Keyboard with Wrist Rest
- … 45 more

### kb-7 · chat · test

**hot swappable keyb 75%**  
type: keyboard · requirements: hot-swap, 75% · grade 2: 22 · grade 1: 101

- `B0DCVPGB9N` $14.49 — Keychron K2 HE Wireless Magnetic Hall Effect Custom Keyboard 75% Layout
- `B0CQM9BCP8` $15.95 — AJAZZ AK820 Mechanical Gaming Keyboard 75% Wired TKL Hot Swappable-Black
- `B0D2TQL24M` $19.99 — AULA F87 Pro Wireless Mechanical Keyboard
- `B0DG82QD1X` $24.99 — Womier RD75Pro 75% Wireless Gaming Keyboard
- … 18 more

### desk-1 · need · dev

**electric standing desk with memory height presets**  
type: desk · requirements: electric, memory · grade 2: 27 · grade 1: 11

- `B07SJ8XL24` $14.49 — VIVO White 63 x 32 in Standing Desk
- `B0DT3N8T86` $15.95 — Huuger 63 x 28 Large Electric Standing Desk
- `B0D6JMGVVH` $35.99 — VIVO Black 4-Leg Dual Motor Standing Desk Frame
- `B0849V8TJL` $39.95 — TechOrbits Electric Standing Desk Frame 60 x 24 Inch Tabletop
- … 23 more

### desk-2 · need · test

**L shaped standing desk that fits in a corner**  
type: desk · requirements: L-shaped · grade 2: 3 · grade 1: 35

- `B0FL7VP7GD` $56.99 — Klicelor L Shaped Standing Desk 55 x 31.5 Inch
- `B0FJMWGJ55` $139.99 — L Shaped Electric Standing Desk
- `B0GXBT998C` $149.99 — Klicelor L Shaped Standing Desk

### desk-3 · need · test

**small standing desk for a tiny apartment**  
type: desk · requirements: small · grade 2: 15 · grade 1: 23

- `B0GYJ4X7PY` $41.49 — Small Mobile Standing Desk
- `B0G1YGLYQT` $44.99 — HUANUO 28-46" Small Standing Desk Adjustable Heigh
- `B0H1P22BQQ` $45.94 — VEVOR Standing Desk
- `B0F9Y4KSPL` $47.99 — Enayplon Small Standing Desk with Wheels
- … 11 more

### desk-4 · need · dev

**converter that turns my current desk into a standing desk**  
type: desk · requirements: converter · grade 2: 3 · grade 1: 35

- `B0864RSM5S` $36.95 — PowerPro 36 Inch Electric Standing Desk Converter
- `B0784HWPN6` $68.49 — VIVO Black 36 in Standing Desk Converter
- `B0HHL3SC9T` $135.11 — Perfect POSTURE Height Adjustable Standing Desk Converter-32 Monitor Riser

### desk-5 · implicit · test

**I want to work standing up, my budget is $100**  
type: desk · requirements: standing · max price $100 · grade 2: 21 · grade 1: 0

- `B07SJ8XL24` $14.49 — VIVO White 63 x 32 in Standing Desk
- `B0DT3N8T86` $15.95 — Huuger 63 x 28 Large Electric Standing Desk
- `B0D6JMGVVH` $35.99 — VIVO Black 4-Leg Dual Motor Standing Desk Frame
- `B0864RSM5S` $36.95 — PowerPro 36 Inch Electric Standing Desk Converter
- … 17 more

### desk-6 · need · test

**electric standing desk with USB charging ports**  
type: desk · requirements: electric, USB / outlets · grade 2: 5 · grade 1: 33

- `B0864RSM5S` $36.95 — PowerPro 36 Inch Electric Standing Desk Converter
- `B0BTPKQ914` $48.95 — Hadulcet Mobile Standing Desk Adjustable Height
- `B0G48RMMJY` $154.99 — HUANUO Glass Standing Desk with Drawers
- `B0GS969CPD` $179.99 — Huuger 63 X 24 Inch Electric Standing Desk with Power Outlets and USB-C Port
- … 1 more

### desk-7 · chat · dev

**standing desk w wheels**  
type: desk · requirements: wheels · grade 2: 9 · grade 1: 29

- `B0GYJ4X7PY` $41.49 — Small Mobile Standing Desk
- `B0G1YGLYQT` $44.99 — HUANUO 28-46" Small Standing Desk Adjustable Heigh
- `B0H1P22BQQ` $45.94 — VEVOR Standing Desk
- `B0F9Y4KSPL` $47.99 — Enayplon Small Standing Desk with Wheels
- … 5 more

### mon-1 · need · test

**4K monitor with accurate colors for photo editing**  
type: monitor · requirements: 4K, color · grade 2: 4 · grade 1: 37

- `B0BXZY18SB` $19.99 — INNOCN 49" Curved Monitor Ultrawide Gaming 5K2K 120Hz 32
- `B0F1GD9YFN` $22.99 — Dell 32 Monitor S3225QS
- `B0H9L2GCCT` $179.99 — 27 Inch 4K UHD Monitor
- `B0H3NZ5994` $229.99 — FYHXele 27 Inch White 4K Gaming Monitor

### mon-2 · need · test

**gaming monitor with 144Hz or higher refresh rate**  
type: monitor · requirements: 144Hz+ · grade 2: 15 · grade 1: 26

- `B08THS5LM6` $24.99 — Z-Edge 32 inch Curved Computer Monitor
- `B0BZR9TMBJ` $31.95 — ASUS TUF Gaming VG27AQ3A 27 Inch 1440p 180Hz G-SYNC Gaming Monitor
- `B0GD1LMWH3` $31.99 — Dell 27 Plus QHD Monitor
- `B0G49SZ24N` $32.95 — Dell 24 Plus Monitor
- … 11 more

### mon-3 · need · dev

**curved ultrawide monitor**  
type: monitor · requirements: curved, ultrawide · grade 2: 5 · grade 1: 36

- `B0BXZY18SB` $19.99 — INNOCN 49" Curved Monitor Ultrawide Gaming 5K2K 120Hz 32
- `B0DP14TVLY` $22.95 — LG 34SR63QA-W 34 inch Smart Curved Monitor with Streaming TV
- `B0D1TX35MQ` $41.49 — Dell UltraSharp U4025QW 40" Class 5K2K WUHD Curved Screen LED Monitor
- `B0BTK1C533` $197.97 — Sceptre 34-inch Curved ultrawide WQHD Monitor
- … 1 more

### mon-4 · need · test

**portable monitor for my laptop when I travel**  
type: monitor · requirements: portable · grade 2: 3 · grade 1: 38

- `B0D44QFCPQ` $39.49 — Anyuse 15.6" FHD IPS USB-C HDMI Portable Monitor
- `B0BG6T7JPN` $49.95 — 18.5" Portable Monitor
- `B0B9NNWXVP` $73.49 — MNN 15.6" FHD 60Hz Portable Monitor USB-C HDMI IPS HDR Gaming Laptop

### mon-5 · constraint · test

**27 inch office monitor under $100**  
type: monitor · requirements: 27 inch · max price $100 · grade 2: 11 · grade 1: 18

- `B0FNNH6Y4G` $28.99 — BenQ MA270UP 27” 4K 3840x2160 Monitor for MacBook® Pro/Air
- `B0BZR9TMBJ` $31.95 — ASUS TUF Gaming VG27AQ3A 27 Inch 1440p 180Hz G-SYNC Gaming Monitor
- `B0GD1LMWH3` $31.99 — Dell 27 Plus QHD Monitor
- `B0FRJM6FLR` $32.95 — Westinghouse 27 Inch FHD 1080P IPS 120Hz Computer & Gaming Monitor with HDR
- … 7 more

### mon-6 · chat · dev

**monitor 24 inch w built in speakers**  
type: monitor · requirements: 24 inch, speakers · grade 2: 3 · grade 1: 38

- `B0G49SZ24N` $32.95 — Dell 24 Plus Monitor
- `B07KXSR99Y` $56.49 — Sceptre Curved 24-inch Gaming Monitor 1080p R1500 98% sRGB HDMI x2 VGA Build-in Speakers
- `B0DZ54SVWG` $76.49 — Amazon Basics 23.8-inch 1080P Computer Monitor

### mon-7 · implicit · test

**a second screen I can plug into my macbook with one usb-c cable**  
type: monitor · requirements: USB-C · grade 2: 8 · grade 1: 33

- `B0BXZY18SB` $19.99 — INNOCN 49" Curved Monitor Ultrawide Gaming 5K2K 120Hz 32
- `B0DP14TVLY` $22.95 — LG 34SR63QA-W 34 inch Smart Curved Monitor with Streaming TV
- `B0F1H325FN` $26.95 — Dell 34 Monitor S3425DW
- `B0FNNH6Y4G` $28.99 — BenQ MA270UP 27” 4K 3840x2160 Monitor for MacBook® Pro/Air
- … 4 more
