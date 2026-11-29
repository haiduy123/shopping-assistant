"""
Build the NEED-based retrieval set with graded labels: evaluation/rag/data/<version>/retrieval_needs.jsonl

    python evaluation/rag/build_retrieval_needs.py              # writes the file
    python evaluation/rag/build_retrieval_needs.py --stats      # per query: how many products are grade 2 / 1
    python evaluation/rag/build_retrieval_needs.py --show tent-1  # list the labelled products of one query

Why: retrieval.jsonl asks "PowerXL air fryer" or "yoga mat". Real customers describe a NEED
("a tent for 4 that stays dry in heavy rain", "my feet are freezing under my desk"). English only.
This set has 128 such queries written by hand from the catalog, in 4 groups:
  need        a use case in English, the type word is said
  constraint  a need + a price cap (the API turns "under $40" into a Qdrant price filter: so does the eval)
  implicit    the type word is NOT said ("something to make smoothies every morning")
  chat        chat style: typos, "w/", no articles

Labels (graded relevance, complete for every product of the query's type, so no pooling bias):
  2  right type AND every requirement is stated in the product's own title / feature bullets (the text indexed)
  1  right type, misses at least one requirement (a fair suggestion, not what was asked)
  0  everything else: other types, accessories (a watch band for "watch"), excluded sub-types (a canopy for a
     camping tent), and products above the price cap
Each requirement is a regex over the lower-cased "title || feature | feature" text; "T:" = title only.
The regexes and the queries are mine (one author): a label says "the listing claims it", not "it is true".
Reviewed by hand with --show on a sample; see README. Never edit labels after looking at model results.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from evaluation.rag.common import DATA, in_name, name_part, products, settings, sha256_file, write_jsonl  # noqa: E402

# accessories / other products whose NAME contains the type words: never relevant for that type
POOL_EXCLUDE = {
    "desk": r"\bchairs?\b|heater",
    "monitor": r"watch|tracker|riser|converter",
    "watch": r"\bband for\b|watch band|replacement band",
    "keyboard": r"tablet",
    "heater": r"dryer",
    "dumbbell": r"\brack\b|handles?\b",
}
CAMPING = r"canopy|gazebo|party tent|beach|sun shelter"        # not a tent you sleep in

PERSON4 = r"\b(4|four)[ -]?(person|people|man)|\b4/\d|\b4-6\b|\b(2|3)/4\b|\b4 to 6"
PERSON2 = r"\b(1|2|two)( to 2| and 3|/3)?[ -]?(person|people|man)|\b2/3\b|\bone 1 to 2"
PERSON6 = r"\b(6|six)[ -]?(person|people|man)|\b\d/6\b|\b6/\d|\b4-6\b"
BIG_QT = r"\b(6\.[5-9]|[7-9]|1[0-9]|2[0-6])(\.\d+)? ?-?(qt|quart)"
SMALL_QT = r"\b([1-3]|[1-3]\.\d+|4) ?-?(qt|quart)|\bcompact\b|\bsmall\b|\bmini\b"
ADJ_LUMBAR = r"adjustable lumbar|dynamic lumbar|lumbar pillow|adaptive lumbar|[23]d lumbar"
LONG_PLAY = r"\b([5-9]\d|[1-4]\d\d) ?(h|hrs?|hours)\b"


@dataclass
class Need:
    id: str
    group: str
    query: str
    types: tuple[str, ...]
    req: dict[str, str | tuple[str, ...]] = field(default_factory=dict)  # label -> regex(es), any matches; "T:" = title
    max_price: float | None = None
    exclude: str | None = None                            # regex on the product NAME: grade 0


def N(id_: str, group: str, query: str, types: str | tuple[str, ...], req: dict[str, Any] | None = None,
      max_price: float | None = None, exclude: str | None = None) -> Need:
    return Need(id_, group, query, (types,) if isinstance(types, str) else types, req or {}, max_price, exclude)


NEEDS: list[Need] = [
    # ---------------------------------------------------------------- tent
    N("tent-1", "need", "a tent for a family of four that stays dry in heavy rain", "tent",
      {"4+ person": "T:" + PERSON4 + r"|\b(6|8|10)[ -]?person", "waterproof": r"waterproof|rain ?fly"}, exclude=CAMPING),
    N("tent-2", "constraint", "lightweight 2 person backpacking tent under $40", "tent",
      {"1-2 person": "T:" + PERSON2, "backpacking": r"backpacking|lightweight|hiking"}, 40, CAMPING),
    N("tent-3", "implicit", "something to give us shade at a backyard party, around 10x10 ft", "tent",
      {"canopy": r"canopy|gazebo|party", "10x10": r"10 ?' ?x ?10|10x10|10 x 10"}),
    N("tent-4", "implicit", "something to sleep in at the campsite that sets up in under a minute", "tent",
      {"instant setup": r"instant|pop[ -]?up|set ?up in \d+ ?s|\b(50|60) seconds|one[- ]push|easy set ?up"},
      exclude=CAMPING),
    N("tent-5", "need", "6 person camping tent that keeps the rain out", "tent",
      {"6+ person": "T:" + PERSON6 + r"|\b(8|10)[ -]?person", "waterproof": r"waterproof|rain ?fly"}, exclude=CAMPING),
    N("tent-6", "need", "beach tent with UV protection for my toddler", "tent",
      {"beach / UV": r"T:beach|sun shelter|sun shade|upf"}),
    N("tent-7", "chat", "tent for suv car camping tailgate", "tent", {"SUV": r"T:\bsuv\b|tailgate|car camping|truck"}),
    N("tent-8", "chat", "cheap camping tent pls under 20 bucks", "tent", {}, 20, CAMPING),
    # ---------------------------------------------------------------- watch
    N("watch-1", "need", "smartwatch with built-in GPS for running without my phone", "watch",
      {"built-in GPS": (r"built[- ]in gps|dual[- ]band gps|independent gps|standalone gps", r"T:\bgps\b")}),
    N("watch-2", "constraint", "smart watch that can answer phone calls, under $30", "watch",
      {"calls": r"answer|make calls?|bluetooth call|calling"}, 30),
    N("watch-3", "need", "fitness watch that tracks blood oxygen and sleep", "watch",
      {"SpO2": r"blood oxygen|spo2", "sleep": r"sleep"}),
    N("watch-4", "implicit", "something rugged on my wrist for hiking that shows my heart rate", "watch",
      {"rugged": r"rugged|military|tactical|outdoor", "heart rate": r"heart rate"}),
    N("watch-5", "need", "smartwatch for women", "watch", {"women": r"T:\bwomen|\bladies|\bfemale"}),
    N("watch-6", "constraint", "smart watch with a battery that lasts a week, under $40", "watch",
      {"long battery": r"\b([7-9]|[1-9]\d)[ -]?(\+ )?days?\b|long battery|1000 ?mah|ultra[- ]long"}, 40),
    N("watch-7", "chat", "smart wach for men w flashlight", "watch",
      {"men": r"T:\bmen\b|\bmens?\b", "flashlight": r"flashlight|torch|led light"}),
    # ---------------------------------------------------------------- yoga mat
    N("yoga-1", "need", "extra thick yoga mat that is easy on my bad knees", "yoga mat",
      {"extra thick": r"extra thick|1/2|2/3|\b(10|12|15|20) ?mm|knee"}),
    N("yoga-2", "need", "yoga mat that stays grippy when I sweat in hot yoga", "yoga mat",
      {"sweat / hot yoga": r"hot yoga|sweat|moisture"}),
    N("yoga-3", "need", "eco-friendly yoga mat without PVC", "yoga mat",
      {"eco material": r"\btpe\b|natural rubber|\bcork\b|\bjute\b|pvc[- ]free|eco[- ]friendly"}),
    N("yoga-4", "implicit", "a foldable exercise mat I can pack in my suitcase", "yoga mat",
      {"foldable / travel": r"foldable|folding|travel"}),
    N("yoga-5", "constraint", "thick yoga mat under $25", "yoga mat",
      {"thick": r"extra thick|\b(8|10|12|15) ?mm|1/2|2/3|1/3"},
      25),
    N("yoga-6", "need", "yoga mat with a carrying strap", "yoga mat",
      {"strap / carrier": r"strap|carry(ing)? (bag|sling)|carrier"}),
    N("yoga-7", "chat", "yoga mat 6mm w alignment lines", "yoga mat",
      {"6mm": r"\b6 ?mm|1/4", "alignment": r"alignment|lines|marker"}),
    # ---------------------------------------------------------------- blender
    N("blend-1", "need", "blender strong enough to crush ice for frozen drinks", "blender",
      {"ice crushing": r"crush(es|ing)? ice|ice[- ]crush|frozen"}),
    N("blend-2", "need", "personal blender with a travel lid so I can drink on the go", "blender",
      {"personal": r"portable|personal|single[- ]serve", "to-go": r"to[- ]go|travel|on[- ]the[- ]go"}),
    N("blend-3", "need", "blender that can make hot soup", "blender", {"hot soup": r"\bsoups?\b|heating element|\bcook"}),
    N("blend-4", "need", "quiet blender that won't wake everyone up in the morning", "blender",
      {"quiet": r"quiet|low noise|noise reduction|silent"}),
    N("blend-5", "implicit", "I want to make a single smoothie to take to work, under $40", "blender",
      {"personal / to-go": r"personal|single[- ]serve|to[- ]go|travel|portable|on[- ]the[- ]go|cups?"}, 40),
    N("blend-6", "need", "blender I can take with me to the gym", "blender",
      {"portable": r"portable|\bpersonal\b|\busb\b|rechargeable|cordless"}),
    N("blend-7", "chat", "blendr for protein shakes", "blender", {"shakes": r"protein|shakes?"}),
    # ---------------------------------------------------------------- air fryer
    N("fryer-1", "need", "large air fryer that can feed a family of 6", "air fryer",
      {"6.5+ qt": BIG_QT + r"|\bxl\b"}),
    N("fryer-2", "need", "air fryer with two baskets to cook two things at once", "air fryer",
      {"dual basket": r"dual[- ]basket|dual zone|two baskets|2 baskets|2-basket|two independent"}),
    N("fryer-3", "constraint", "small air fryer for one person under $40", "air fryer", {"small": SMALL_QT}, 40),
    N("fryer-4", "need", "air fryer with a window so I can watch the food cook", "air fryer",
      {"window": r"window|see[- ]through|visible"}),
    N("fryer-5", "implicit", "something to make crispy fries with little or no oil", "air fryer",
      {"little oil": r"\boil\b|less fat|fat"}),
    N("fryer-6", "need", "see-through air fryer so I can check on my food", "air fryer", {"window": r"window|see[- ]through|visible"}),
    N("fryer-7", "constraint", "big air fryer under $60", "air fryer",
      {"large": BIG_QT + r"|\bxl\b|large capacity|family"}, 60),
    N("fryer-8", "chat", "airfryer toaster oven combo", "air fryer", {"oven combo": r"toaster|\boven\b"}),
    # ---------------------------------------------------------------- coffee maker
    N("coffee-1", "need", "single serve coffee maker that takes K-cups", "coffee maker",
      {"K-cup / pod": r"k[- ]?cups?|\bpods?\b"}),
    N("coffee-2", "need", "12 cup coffee maker with a programmable timer", "coffee maker",
      {"12 cup": r"\b1[2-4][- ]cups?", "programmable": r"programmable|timer|auto[- ]?(brew|start)|delay"}),
    N("coffee-3", "need", "coffee maker with a thermal carafe that keeps coffee hot for hours", "coffee maker",
      {"thermal carafe": r"thermal|insulated|stainless steel carafe"}),
    N("coffee-4", "implicit", "machine that grinds the beans and brews fresh coffee", "coffee maker",
      {"grinder": r"grinder|grinds? (the |whole )?beans|\bburr\b|bean[- ]to[- ]cup|grind (and|&) brew"}),
    N("coffee-5", "implicit", "something to make espresso and lattes at home", "coffee maker",
      {"espresso": (r"T:espresso|latte|cappuccino", r"espresso (maker|machine)|frother|steam wand")}),
    N("coffee-6", "constraint", "compact single-serve coffee maker for my office under $30", "coffee maker",
      {"compact / single": r"single[- ]serve|k[- ]?cups?|\bpods?\b|\bmini\b"}, 30),
    N("coffee-7", "chat", "cofee maker that does iced coffee", "coffee maker", {"iced": r"\biced?\b|cold brew"}),
    # ---------------------------------------------------------------- vacuum
    N("vac-1", "need", "cordless vacuum that picks up pet hair", "vacuum",
      {"cordless": r"cordless|battery|rechargeable", "pet hair": r"pet hair|\bpets?\b|dog|cat hair"}),
    N("vac-2", "need", "robot vacuum that cleans the floor by itself", "vacuum", {"robot": r"robot|robotic|self[- ]navigat"}),
    N("vac-3", "need", "lightweight handheld vacuum for stairs and the car", "vacuum",
      {"handheld": r"handheld|hand[- ]held|lift[- ]away|2[- ]in[- ]1", "stairs / car": r"stairs?|\bcar\b"}),
    N("vac-4", "implicit", "my dog sheds everywhere and I need to clean the carpet", "vacuum",
      {"pet hair": r"pet hair|\bpets?\b|dog", "carpet": r"carpet|rug"}),
    N("vac-5", "constraint", "cordless vacuum under $50", "vacuum", {"cordless": r"cordless|battery|rechargeable"}, 50),
    N("vac-6", "need", "vacuum with a HEPA filter, I have allergies", "vacuum", {"HEPA": r"hepa|allerg"}),
    N("vac-7", "chat", "shark vacum upright", "vacuum", {"Shark": r"T:\bshark", "upright": r"upright"}),
    # ---------------------------------------------------------------- earbuds / headphones
    N("ear-1", "need", "earbuds with active noise cancelling for a loud subway", ("earbuds", "headphones"),
      {"ANC": r"active noise|\banc\b|hybrid noise|adaptive noise"}),
    N("ear-2", "need", "earbuds that won't fall out when I run", ("earbuds", "headphones"),
      {"ear hooks": r"ear ?hooks?"}),
    N("ear-3", "constraint", "waterproof earbuds for the gym under $25", ("earbuds", "headphones"),
      {"waterproof": r"ipx[4-8]|ip[56]\d|waterproof|sweatproof", "gym": r"gym|workout|sport|running|exercise"}, 25),
    N("ear-4", "implicit", "something to listen to music in bed while sleeping on my side", ("earbuds", "headphones"),
      {"sleep": r"sleep|side sleeper"}),
    N("ear-5", "need", "earbuds that translate languages in real time", ("earbuds", "headphones"),
      {"translation": r"translat"}),
    N("ear-6", "need", "wireless earbuds with long battery life for all-day listening", ("earbuds", "headphones"),
      {"long playtime": LONG_PLAY}),
    N("ear-7", "chat", "cheap airpods alternative under 20", ("earbuds", "headphones"), {}, 20),
    N("ear-8", "need", "neckband bluetooth headphones", ("earbuds", "headphones"), {"neckband": r"neckband|neck band"}),
    # ---------------------------------------------------------------- backpack
    N("bag-1", "need", "backpack that fits a 17 inch laptop", "backpack",
      {"17 inch": r"\b17(\.3)? ?(inch|in\b|\"|”|-inch)"}),
    N("bag-2", "need", "backpack for a 3 day hiking trip", "backpack",
      {"multi-day": r"T:3[- ]days?|hiking|trekking|rucksack|tactical|assault|\b(45|50|55) ?l\b"}),
    N("bag-3", "need", "carry-on travel backpack that fits airline rules", "backpack",
      {"carry-on": r"carry[- ]on|airline|flight[- ]approved|personal item"}),
    N("bag-4", "need", "school backpack for a teenage girl", "backpack", {"school": r"school|college|student", "girls": r"T:\bgirls?\b|\bteen|for women(?! ?(&|and|/) ?men)"}),
    N("bag-5", "chat", "gym bag backpack w shoe compartment", "backpack", {"shoe compartment": r"shoe"}),
    N("bag-6", "implicit", "something to carry my laptop to the office every day", "backpack", {"laptop": r"laptop"}),
    # ---------------------------------------------------------------- lotion / shampoo / serum
    N("lotion-1", "need", "lotion for very dry, cracked skin", "lotion",
      {"very dry": r"cracked|very dry|extra dry|extremely dry|eczema|\brough\b"}),
    N("lotion-2", "need", "fragrance-free body lotion for sensitive skin", "lotion",
      {"fragrance-free": r"fragrance[- ]free|unscented|no fragrance", "sensitive": r"sensitive"}),
    N("lotion-3", "need", "body lotion with shea butter", "lotion", {"shea / cocoa butter": r"shea|cocoa butter"}),
    N("lotion-4", "need", "lotion with urea or ceramides to repair my skin barrier", "lotion",
      {"urea / ceramides": r"urea|ceramide"}),
    N("lotion-5", "need", "body moisturizer for dry skin", "lotion", {"dry skin": r"dry skin"}),
    N("sham-1", "need", "shampoo that gets rid of dandruff", "shampoo", {"dandruff": r"dandruff|flak"}),
    N("sham-2", "need", "sulfate-free shampoo for color treated hair", "shampoo",
      {"sulfate-free": r"sulfate[- ]free|no sulfates?|sulfates?\W+free", "color safe": r"colou?r"}),
    N("sham-3", "need", "shampoo for thinning hair", "shampoo", {"thinning": r"T:thinning|hair loss|hair growth|thicker|thickening|biotin"}),
    N("sham-4", "implicit", "my scalp is itchy and flaky, what should I wash my hair with", "shampoo", {"dandruff": r"dandruff|flak"}),
    N("sham-5", "chat", "shampoo curly hair no sulfate", "shampoo",
      {"curly": r"curl", "sulfate-free": r"sulfate[- ]free|no sulfates?|sulfates?\W+free"}),
    N("serum-1", "need", "vitamin C serum that fades dark spots", "serum",
      {"vitamin C": r"vitamin c", "dark spots": r"dark spot|brighten|hyperpigment|discolou?ration"}),
    N("serum-2", "need", "hyaluronic acid serum for dehydrated skin", "serum", {"hyaluronic": r"hyaluronic"}),
    N("serum-3", "need", "retinol serum for wrinkles", "serum",
      {"retinol": r"retinol|retinoid|bakuchiol", "wrinkles": r"wrinkle|fine lines|anti[- ]?aging"}),
    N("serum-4", "need", "serum for acne-prone skin", "serum", {"acne": r"acne|blemish|breakout|salicylic|\bpores?\b"}),
    N("serum-5", "need", "anti-aging serum", "serum", {"anti-aging": r"anti[- ]?aging|wrinkle|fine lines"}),
    N("serum-6", "need", "eye serum for dark circles and puffiness", "serum",
      {"eye": r"\beyes?\b", "dark circles / puffiness": r"dark circle|puff|bags"}),
    # ---------------------------------------------------------------- office chair
    N("chair-1", "need", "office chair with adjustable lumbar support for back pain", "office chair", {"adjustable lumbar": ADJ_LUMBAR}),
    N("chair-2", "need", "big and tall office chair for 400 lbs", "office chair",
      {"big & tall": r"big (and|&) tall|\b(350|400|450|500) ?lbs?|heavy duty"}),
    N("chair-3", "need", "office chair with a footrest so I can lean back and nap", "office chair",
      {"footrest": r"footrest|foot rest|leg rest"}),
    N("chair-4", "constraint", "breathable mesh office chair under $50", "office chair", {"mesh": r"mesh"}, 50),
    N("chair-5", "implicit", "I sit at my computer 10 hours a day and my lower back hurts", "office chair",
      {"adjustable lumbar": ADJ_LUMBAR}),
    N("chair-6", "need", "office chair with a headrest", "office chair", {"headrest": r"headrest|head rest"}),
    N("chair-7", "chat", "office chair w flip up arms", "office chair", {"flip-up arms": r"flip[- ]?up|foldable arm"}),
    # ---------------------------------------------------------------- dumbbell
    N("dumb-1", "need", "adjustable dumbbells to replace a whole rack", "dumbbell", {"adjustable": r"adjustable"}),
    N("dumb-2", "need", "light 3 lb dumbbells for women", "dumbbell", {"light": r"T:(?<![\d.])(1|2|3|4|5) ?-?(lb|lbs|pound)|hand weights?"}),
    N("dumb-3", "need", "neoprene coated dumbbells that won't scratch the floor", "dumbbell", {"neoprene": r"neoprene"}),
    N("dumb-4", "need", "dumbbells where I can change the weight", "dumbbell", {"adjustable": r"adjustable"}),
    N("dumb-5", "implicit", "weights for home workouts that don't take much space", "dumbbell",
      {"space saving": r"adjustable|space[- ]saving|compact"}),
    # ---------------------------------------------------------------- heater
    N("heat-1", "need", "small heater for under my desk at the office", "heater",
      {"small / desk": r"T:\bsmall\b|\bmini\b|\bdesk|personal"}),
    N("heat-2", "need", "bedroom heater with a thermostat and tip-over shut off", "heater",
      {"thermostat": r"thermostat", "tip-over": r"tip[- ]over|tipping|auto(matic)? shut"}),
    N("heat-3", "need", "heater that can warm a large living room", "heater",
      {"large room": r"large rooms?|whole room|large space|big room|\b(1000|1500) ?sq"}),
    N("heat-4", "need", "quiet heater I can sleep with", "heater", {"quiet": r"quiet|silent"}),
    N("heat-5", "implicit", "my feet are freezing under my desk at work", "heater",
      {"small / desk": r"T:\bsmall\b|\bmini\b|\bdesk|personal"}),
    N("heat-6", "need", "bedroom space heater with a remote control", "heater", {"remote": r"remote"}),
    N("heat-7", "constraint", "energy saving heater under $30", "heater",
      {"energy saving": r"energy[- ]?(saving|efficient)|eco mode|\beco\b|save energy"}, 30),
    N("heat-8", "chat", "space heater oscilating w remote", "heater", {"oscillating": r"oscillat", "remote": r"remote"}),
    # ---------------------------------------------------------------- sleeping bag
    N("sbag-1", "need", "sleeping bag for winter camping around 0 degrees", "sleeping bag",
      {"cold rated": r"\b0 ?(°|degree)|zero degree|winter|cold weather|\b-\d+ ?(°|degree)|4 season"}),
    N("sbag-2", "need", "lightweight sleeping bag for backpacking", "sleeping bag",
      {"lightweight": r"lightweight|backpacking|ultralight|compact"}),
    N("sbag-3", "need", "sleeping bag for kids", "sleeping bag", {"kids": r"T:\bkids?\b|child|youth|toddler|baby"}),
    N("sbag-4", "need", "double sleeping bag for two people", "sleeping bag",
      {"double": r"T:double|2 person|two person|queen|couples?"}),
    N("sbag-5", "need", "sleeping bag for cold weather camping", "sleeping bag",
      {"cold rated": r"\b0 ?(°|degree)|zero degree|winter|cold weather|\b-\d+ ?(°|degree)|4 season"}),
    N("sbag-6", "chat", "sleepin bag w pillow", "sleeping bag", {"pillow": r"pillow"}),
    # ---------------------------------------------------------------- keyboard
    N("kb-1", "need", "quiet keyboard for the office that isn't clicky", "keyboard",
      {"quiet": r"quiet|silent|low noise"}),
    N("kb-2", "need", "wireless mechanical keyboard with a number pad", "keyboard",
      {"wireless": r"wireless|bluetooth|2\.4", "mechanical": r"T:mechanical",
       "numpad": r"number pad|numpad|num pad|numeric|full[- ]size|100%|\b(96|98|99|104|108)\b"}),
    N("kb-3", "need", "compact 60% or 65% keyboard for gaming", "keyboard",
      {"compact": r"T:\b6[058]%|\b6[058] percent|compact|\b6[18] keys?|\b(61|68)\b"}),
    N("kb-4", "need", "ergonomic keyboard to stop wrist pain", "keyboard",
      {"ergonomic": (r"T:ergonomic|split|wrist rest|palm ?rest", r"wrist rest|palm rest|split")}),
    N("kb-5", "implicit", "something to type on that works with my mac and ipad", "keyboard",
      {"mac / ipad": r"\bmacos\b|\bmac\b|ipad|\bios\b"}),
    N("kb-6", "need", "wireless mechanical keyboard with RGB lighting", "keyboard",
      {"mechanical": r"T:mechanical", "wireless": r"wireless|bluetooth|2\.4", "RGB": r"\brgb\b|backlit"}),
    N("kb-7", "chat", "hot swappable keyb 75%", "keyboard", {"hot-swap": r"hot[- ]?swap", "75%": r"\b75%|\b75 percent|\b8[0-4] keys"}),
    # ---------------------------------------------------------------- desk
    N("desk-1", "need", "electric standing desk with memory height presets", "desk",
      {"electric": r"electric|motor", "memory": r"memory|preset"}),
    N("desk-2", "need", "L shaped standing desk that fits in a corner", "desk", {"L-shaped": r"T:\bl[- ]shaped|corner"}),
    N("desk-3", "need", "small standing desk for a tiny apartment", "desk",
      {"small": r"T:\bsmall\b|compact|\bmini\b|\b(25|32|35)(\"|”| ?inch| ?x)"}),
    N("desk-4", "need", "converter that turns my current desk into a standing desk", "desk",
      {"converter": r"T:converter|riser"}),
    N("desk-5", "implicit", "I want to work standing up, my budget is $100", "desk", {"standing": r"standing|height adjustable"},
      100),
    N("desk-6", "need", "electric standing desk with USB charging ports", "desk",
      {"electric": r"electric|motor", "USB / outlets": r"\busb|outlet|power strip"}),
    N("desk-7", "chat", "standing desk w wheels", "desk", {"wheels": r"wheels?|casters?|mobile"}),
    # ---------------------------------------------------------------- monitor
    N("mon-1", "need", "4K monitor with accurate colors for photo editing", "monitor",
      {"4K": r"\b4k\b|\buhd\b|3840|5k", "color": r"srgb|dci|colou?r accura|delta|hdr"}),
    N("mon-2", "need", "gaming monitor with 144Hz or higher refresh rate", "monitor",
      {"144Hz+": r"\b(14[4-9]|1[5-9]\d|2\d\d|3\d\d) ?hz"}),
    N("mon-3", "need", "curved ultrawide monitor", "monitor", {"curved": r"curved", "ultrawide": r"ultra ?wide|21:9|\b3[4-9]\b|\b49\b"}),
    N("mon-4", "need", "portable monitor for my laptop when I travel", "monitor", {"portable": r"portable"}),
    N("mon-5", "constraint", "27 inch office monitor under $100", "monitor",
      {"27 inch": r"\b27 ?(\"|”|inch|in\b|-inch)|\b27in"}, 100),
    N("mon-6", "chat", "monitor 24 inch w built in speakers", "monitor",
      {"24 inch": r"\b2[34](\.8)? ?(\"|”|inch|in\b|-inch)|\b2[34](\.8)?in", "speakers": r"speaker"}),
    N("mon-7", "implicit", "a second screen I can plug into my macbook with one usb-c cable", "monitor",
      {"USB-C": r"usb[- ]?c|type[- ]c|thunderbolt"}),
]


# ------------------------------------------------------------------ labelling
@lru_cache(maxsize=None)
def product_text(asin: str) -> str:
    """The text the index holds for a product: title + feature bullets (lower case)."""
    from services.rag.agent.features import as_feature_list
    d = json.loads((settings.PRODUCTS_DIR / f"{asin}.json").read_text(encoding="utf-8"))
    return (str(d.get("title", "")) + " || " + " | ".join(as_feature_list(d.get("product_features")))).lower()


def in_pool(type_name: str, title: str) -> bool:
    if not in_name(type_name, title):
        return False
    ex = POOL_EXCLUDE.get(type_name)
    return not (ex and re.search(ex, name_part(title).lower()))


def met(rx: str | tuple[str, ...], asin: str, title: str) -> bool:
    if isinstance(rx, tuple):
        return any(met(r, asin, title) for r in rx)
    if rx.startswith("T:"):
        return re.search(rx[2:], title.lower()) is not None
    return re.search(rx, product_text(asin)) is not None


def grade(need: Need, asin: str, p: dict[str, Any]) -> tuple[int, list[str]]:
    """(grade, requirement labels the product misses)."""
    title = p["title"]
    if not any(in_pool(t, title) for t in need.types):
        return 0, ["type"]
    if need.exclude and re.search(need.exclude, name_part(title).lower()):
        return 0, ["excluded sub-type"]
    if need.max_price is not None and (p.get("price") is None or float(p["price"]) > need.max_price):
        return 0, ["price"]
    missing = [label for label, rx in need.req.items() if not met(rx, asin, title)]
    return (1 if missing else 2), missing


def label(need: Need, cat: dict[str, dict[str, Any]]) -> dict[str, int]:
    out = {}
    for a, p in cat.items():
        g, _ = grade(need, a, p)
        if g:
            out[a] = g
    return out


def build() -> list[dict[str, Any]]:
    cat = products()
    ids = [n.id for n in NEEDS]
    assert len(ids) == len(set(ids)), "duplicate query id"
    rows = []
    for i, n in enumerate(NEEDS):
        qrels = label(n, cat)
        rows.append({
            "id": n.id, "split": "dev" if i % 3 == 0 else "test", "kind": "need", "group": n.group,
            "query": n.query, "types": list(n.types), "requirements": list(n.req),
            "filters": {"max_price": n.max_price} if n.max_price is not None else {},
            "qrels": dict(sorted(qrels.items())),
            "n_rel2": sum(1 for g in qrels.values() if g == 2), "n_rel1": sum(1 for g in qrels.values() if g == 1),
        })
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, default=DATA / "retrieval_needs.jsonl")
    ap.add_argument("--stats", action="store_true", help="print grade counts per query, write nothing")
    ap.add_argument("--show", help="query id: list its products with grade and missed requirements, write nothing")
    ap.add_argument("--force", action="store_true", help="overwrite an existing file (a frozen dataset!)")
    args = ap.parse_args()

    if args.show:
        cat = products()
        n = next(x for x in NEEDS if x.id == args.show)
        print(f"{n.id}: {n.query}  types={n.types} req={list(n.req)} max_price={n.max_price}")
        rows = []
        for a, p in cat.items():
            if any(in_name(t, p["title"]) for t in n.types):
                g, miss = grade(n, a, p)
                rows.append((-g, p["price"], a, name_part(p["title"])[:80], miss))
        for g, price, a, name, miss in sorted(rows):
            print(f"  {-g}  ${price:<7} {a}  {name:80}  {'missing: ' + ', '.join(miss) if miss else ''}")
        return

    rows = build()
    if args.stats:
        weak = 0
        for r in rows:
            pool = r["n_rel2"] + r["n_rel1"]
            flag = "  <-- few grade-2" if r["n_rel2"] < 3 else "  <-- not selective" if pool and r["n_rel2"] / pool > .8 and r["requirements"] else ""
            weak += bool(flag)
            print(f"{r['id']:10} {r['group']:10}  rel2={r['n_rel2']:3} rel1={r['n_rel1']:3}{flag}")
        by = {}
        for r in rows:
            by.setdefault(r["group"], 0)
            by[r["group"]] += 1
        print(f"\n{len(rows)} queries {by}  flagged={weak}")
        return

    if args.out.exists() and not args.force:
        sys.exit(f"{args.out} exists (frozen dataset). Use --force only if you mean to change the benchmark.")
    n = write_jsonl(args.out, rows)
    print(f"wrote {n} queries -> {args.out}")
    manifest = args.out.parent / "MANIFEST.json"
    if manifest.exists():          # added to an already frozen version: listed apart, the v2 fingerprint is unchanged
        m = json.loads(manifest.read_text(encoding="utf-8"))
        m.setdefault("extra_files", {})[args.out.name] = {
            "sha256": sha256_file(args.out), "rows": n, "builder": "build_retrieval_needs.py",
            "labels": "graded 0/1/2, rule-based on title + features, hand-reviewed sample"}
        manifest.write_text(json.dumps(m, indent=2), encoding="utf-8")
        print(f"listed in {manifest} (extra_files, sha256 {m['extra_files'][args.out.name]['sha256'][:12]})")


if __name__ == "__main__":
    main()
