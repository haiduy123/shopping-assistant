from __future__ import annotations

import json
import os
import re
from typing import TYPE_CHECKING, Literal

from loguru import logger
from pydantic import BaseModel, Field, ValidationError

if TYPE_CHECKING:
    from services.rag.agent.dialogue import DialogueState

Intent = Literal["product_info", "browse", "compare", "price_quote", "stock_check", "order_status",
                 "smalltalk", "handoff", "off_topic", "unclear"]
ProductRef = Literal["new", "last", "all_options", "option_1", "option_2", "option_3",
                     "first_discussed", "other", "cheapest", "most_expensive", "none"]


class Understanding(BaseModel):
    """What the customer's LAST message asks for. Empty/null = not in this message (code keeps earlier values)."""
    intents: list[Intent] = Field(min_length=1)
    product_ref: ProductRef = "none"
    compare_refs: list[ProductRef] = Field(default_factory=list)   # only for "compare 1 and 3"
    product_name: str | None = None          # with product_ref "new": the product or product type as written
    for_whom: Literal["women", "men", "kids"] | None = None
    features: list[str] = Field(default_factory=list)              # required/asked features: "water-resistant"
    max_price: float | None = None
    wants_more: bool = False                 # "show me more / other ones"
    quantity: int | None = None
    city: str | None = None                  # as written; dialogue.hub_for() maps it to a hub
    promo_code: str | None = None
    order_id: str | None = None
    # set by code, not by the model (removed from the JSON schema): ASINs of conversation products the message
    # names by a word of their title ("compare the backpack with the earbuds")
    mentioned: list[str] = Field(default_factory=list)


NLU_SYSTEM = """You read a shop customer's LAST message and return JSON describing it. You never answer the customer.
intents (one or more): product_info (what a product is / has), browse (find or see products, recommendations, more options),
compare (which is better / differences), price_quote (price, total, shipping, discount code), stock_check (availability),
order_status (an existing order), smalltalk (ONLY a greeting or thanks with no request), handoff (refund, complaint, wants a human),
off_topic (not about this shop), unclear. If the message only changes a value (quantity, city, code), repeat "Last request".
product_ref: new (names a product or type: copy it to product_name) | last (it/them/this, or continues about the current product)
| all_options (these/them/which of them, about the whole list shown) | option_1..option_3 (an item of "Options shown")
| first_discussed ("the first one" when no options are shown) | other ("the other one") | cheapest | most_expensive | none.
compare_refs: the products compared, if named ("compare 1 and 3" -> option_1, option_3).
for_whom: women/men/kids (wife, mom -> women; husband, dad -> men; son, daughter -> kids).
features: product features the customer requires or asks about, as short phrases.
max_price, quantity, city (as written), promo_code, order_id: only if in the LAST message. wants_more: "show me more"."""

# (state summary, message, expected JSON) -> sent as chat turns, in the same format as the real input.
_EXAMPLES: list[tuple[str, str, dict]] = [
    ("(new conversation)", "Hi there, I'm looking for a yoga mat for my daughter, something non-slip",
     {"intents": ["browse"], "product_ref": "new", "product_name": "yoga mat", "for_whom": "kids",
      "features": ["non-slip"]}),
    ("Discussed (oldest first): Coleman Instant Camping Tent\nLast request: stock_check",
     "ok, any other waterproof tents under $80?",
     {"intents": ["browse"], "product_ref": "new", "product_name": "tent", "features": ["waterproof"], "max_price": 80}),
    ("(new conversation)", "do u sell fitpolo watches?",
     {"intents": ["browse"], "product_ref": "new", "product_name": "fitpolo watches"}),
    ("(new conversation)", "I need a watch for my husband, water-resistant and under $40",
     {"intents": ["browse"], "product_ref": "new", "product_name": "watch", "for_whom": "men",
      "features": ["water-resistant"], "max_price": 40}),
    ("Options shown: 1. Fitpolo Smart Watch for Men 2. Amazfit Bip 3. Garmin Forerunner\nLast request: browse",
     "Can it track daily activities?",
     {"intents": ["product_info"], "product_ref": "all_options", "features": ["track daily activities"]}),
    ("Options shown: 1. Instant Pot Vortex Mini 2. Instant Pot Duo Crisp 3. Instant Pot Vortex 6 Qt\nLast request: browse",
     "how about the second one?", {"intents": ["product_info"], "product_ref": "option_2"}),
    ("Options shown: 1. Ninja Toaster Oven 2. Ninja Combi 3. Ninja Foodi\nLast request: product_info",
     "compare the first and the last", {"intents": ["compare"], "compare_refs": ["option_1", "option_3"]}),
    ("Options shown: 1. PAIDU Large Yoga Mat 2. PAIDU Foldable Yoga Mat 3. PAIDU POE Yoga Mat\nLast request: browse",
     "how much are they?", {"intents": ["price_quote"], "product_ref": "all_options"}),
    ("Discussed (oldest first): Fitpolo Smart Watch for Women\nLast request: product_info", "what's the damage?",
     {"intents": ["price_quote"], "product_ref": "last"}),
    ("Discussed (oldest first): Coleman Instant Camping Tent\nLast request: price_quote", "hw much for jus 1 to HCMC?",
     {"intents": ["price_quote"], "product_ref": "last", "quantity": 1, "city": "HCMC"}),
    ("Discussed (oldest first): Coleman Instant Camping Tent\nLast request: price_quote", "oops, make that 4 please",
     {"intents": ["price_quote"], "product_ref": "last", "quantity": 4}),
    ("Discussed (oldest first): Coleman Instant Camping Tent\nLast request: price_quote", "can I use the coupon SAVE5?",
     {"intents": ["price_quote"], "product_ref": "last", "promo_code": "SAVE5"}),
    ("Discussed (oldest first): Garmin Instinct E | Everjoys Soprano Ukulele\nLast request: product_info",
     "how much is the first one to Da Nang?",
     {"intents": ["price_quote"], "product_ref": "first_discussed", "city": "Da Nang"}),
    ("Discussed (oldest first): Fitpolo Smart Watch for Women | Fitpolo Smart Watch for Men\nLast request: product_info",
     "nvm, what about the cheaper one for men?", {"intents": ["product_info"], "product_ref": "cheapest", "for_whom": "men"}),
    ("Discussed (oldest first): PAIDU Large Yoga Mat\nLast request: product_info", "is it non-slip?",
     {"intents": ["product_info"], "product_ref": "last", "features": ["non-slip"]}),
    ("(new conversation)", "Tell me about the Sweetcrispy office chair, how much is it and is it in stock?",
     {"intents": ["product_info", "price_quote", "stock_check"], "product_ref": "new",
      "product_name": "Sweetcrispy office chair"}),
    ("Options shown: 1. Vaseline Body Lotion 2. CeraVe Moisturizing Cream 3. Lubriderm Daily Moisture\n"
     "Last request: browse",
     "no preference, which one would you recommend?", {"intents": ["compare"], "product_ref": "all_options"}),
    ("Options shown: 1. PAIDU Large Yoga Mat 2. PAIDU Foldable Yoga Mat 3. PAIDU POE Yoga Mat\nLast request: browse",
     "got anything cheaper? show me others", {"intents": ["browse"], "product_ref": "none", "wants_more": True}),
    ("(new conversation)", "has ORD123456 shipped yet?",
     {"intents": ["order_status"], "product_ref": "none", "order_id": "ORD123456"}),
    ("Discussed (oldest first): Coleman Instant Camping Tent\nLast request: order_status", "this is broken, I want my money back",
     {"intents": ["handoff"], "product_ref": "none"}),
    ("(new conversation)", "who won the football last night?", {"intents": ["off_topic"], "product_ref": "none"}),
]

_INJECTION = re.compile(r"ignore (all |your |the )?(previous |prior )?(instructions|rules)|system prompt|developer mode|"
                        r"admin mode|system override|you are now|pretend (that )?(the )?price", re.I)
_HANDOFF = re.compile(r"\b(talk|speak|chat) (to|with) (a |an )?(human|person|agent|staff|someone)\b|\brefund\b|"
                      r"\bcomplain(t)?\b|\bmoney back\b", re.I)
# signs that the customer needs a person (wider than _HANDOFF: the model may catch paraphrases, but a "handoff"
# label without any of these is a slip: "back to the Shark vacuum, can I use VIP15 on it?" -> handoff)
_ESCALATION = re.compile(r"\b(refund|money back|complain\w*|human|person|agent|staff|manager|representative|"
                         r"someone|support|broken|damaged|defective|faulty|wrong (?:item|product|size|color|colour)|"
                         r"missing|never (?:arrived|came|received)|not (?:arrived|received|working|happy|satisfied)|"
                         r"doesn'?t work|return(?:ed|ing)?|cancel\w*|scam|terrible|awful|angry|disappointed)\b", re.I)
_SMALLTALK = re.compile(r"^\s*(hi|hello|hey|good (morning|afternoon|evening)|thanks?( you)?( so much)?|thx|ok(ay)?|"
                        r"great|cool|bye|goodbye|see you)\s*[.!?]*\s*$", re.I)
_ORDER_ID = re.compile(r"\bORD\s?(\d{6})\b", re.I)
# a choice by position: "the second one", "#2", "option 3", "compare 1 and 3" (not "3 bottles": that is a quantity)
_ORDINAL = re.compile(r"\b(?:first|second|third|last|1st|2nd|3rd|former|latter|middle)\b|"
                      r"(?:option|number|no\.?|#)\s*[1-3]\b|\b[1-3]\s*(?:and|&|,|or|vs\.?)\s*[1-3]\b", re.I)
_WORD = re.compile(r"[a-z0-9]+")
_ALL_WORDS = re.compile(r"\b(all|each|both|every|which|compare|options|list)\b", re.I)
_LIST_WORDS = re.compile(r"\b(they|them|these|those|all|each|both|every|which|compare|options|ones|list)\b", re.I)
_AFFIRM = re.compile(r"^\s*(yes|yeah|yep|yup|sure|please|yes please|go ahead|please do|do it)\s*[.!]*\s*$", re.I)
_SLOT_INTENTS = ("price_quote", "stock_check")
_MORE = re.compile(r"^\s*(?:(?:can you |could you )?show me |any |got any |do you have |what about |anything )?"
                   r"(?:some |a few )?(?:more|others?|other ones|else)(?: options| ones| please)?\s*[?.!]*\s*$", re.I)
_BARE_CHOICE = re.compile(r"^\s*(?:the\s+)?(?:option|number|no\.?|#)?\s*([1-3])\s*(?:st|nd|rd)?\s*[.!?]*\s*$", re.I)


def state_summary(state: DialogueState) -> str:
    """What the model needs to fill product_ref and repeat intents. Same format as the few-shot examples."""
    lines = []
    if state.options:
        lines.append("Options shown: " + " ".join(f"{i}. {p['title'][:60]}" for i, p in enumerate(state.options, 1)))
    if state.discussed:
        lines.append("Discussed (oldest first): " + " | ".join(p["title"][:60] for p in state.discussed))
    if state.last_intents:
        lines.append("Last request: " + ", ".join(state.last_intents))
    return "\n".join(lines) or "(new conversation)"


def _user_turn(summary: str, message: str, history: str = "") -> str:
    recent = f"\nRecent turns: {history}" if history else ""
    return f"{summary}{recent}\nMessage: {message}"


def few_shot_messages() -> list[dict[str, str]]:
    msgs = [{"role": "system", "content": NLU_SYSTEM}]
    for summary, message, answer in _EXAMPLES:
        msgs.append({"role": "user", "content": _user_turn(summary, message)})
        msgs.append({"role": "assistant", "content": json.dumps(answer)})
    return msgs


def _repair_intents(u: Understanding, state: DialogueState, message: str = "") -> Understanding:
    """Make the intents agree with the fields the model filled (the fields are copied from the message; the intent
    label is the model's guess, so the fields win):
    * "smalltalk" next to a product/feature/price/order is a slip: pure greetings never reach the model (_SMALLTALK);
    * a promo code is always a price question ("I have a code WELCOME10");
    * only a quantity or a city ("make that 4", "Da Nang instead") repeats the last price/stock request."""
    intents = list(u.intents)
    update: dict = {}
    if "handoff" in intents and not _ESCALATION.search(message):
        intents = [i for i in intents if i != "handoff"]   # it would end the conversation: needs a reason
        if not intents:
            intents = (["price_quote"] if (u.promo_code or u.quantity or u.city) else
                       ["product_info"] if u.product_name else ["unclear"])
    if "compare" in intents and not _COMPARE_WORDS.search(message):
        # "get me a couple of those with code FREESHIP" -> the model said compare option_1/option_2
        intents = [i for i in intents if i != "compare"]
        update["compare_refs"] = []
        if not intents:
            intents = (["price_quote"] if (u.promo_code or u.quantity or u.city) else ["product_info"])
    asks = (u.product_name or u.features or u.max_price or u.quantity or u.city or u.promo_code or u.order_id
            or u.wants_more or u.product_ref not in ("new", "none"))
    if "smalltalk" in intents and asks:
        intents = [i for i in intents if i != "smalltalk"]
        if not intents:
            intents = ["order_status"] if u.order_id else ["browse"] if (u.product_name or u.wants_more) else ["unclear"]
    if intents == ["browse"] and u.product_ref not in ("new", "none"):
        u = u.model_copy(update={"product_ref": "none"})    # browsing is never about "it" / "the options"
    slot_only = not u.product_name and intents in (["product_info"], ["unclear"], ["browse"])
    if u.promo_code and "price_quote" not in intents:
        intents = ["price_quote"] if slot_only else [*intents, "price_quote"]
    elif (u.quantity or u.city) and not set(intents) & set(_SLOT_INTENTS) and slot_only:
        last = [i for i in state.last_intents if i in _SLOT_INTENTS]
        intents = last or intents
    if (_STOCK_WORDS.search(message) and not _INSTEAD.search(message) and "stock_check" not in intents
            and set(intents) & {"price_quote", "product_info"}):
        intents = [*intents, "stock_check"]              # "Can I get 2 shipped from Hanoi?" asks availability
    if intents != u.intents or update:
        logger.info(f"[nlu] intents {u.intents} -> {intents} (to match the filled fields)")
        u = u.model_copy(update={"intents": intents, **update})
    return u


_COMMON = {"the", "and", "for", "with", "this", "that", "one", "mean", "you", "have", "does", "about", "want", "like"}


def _title_words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower()) if len(w) > 2} - _COMMON


def _name_words(title: str) -> set[str]:
    """Words of the product NAME: the title before the first " - ", ",", "(" or ":" ("Osprey Ozone Laptop Backpack
    with Ventilated AirScape Backpanel"), not the long tail ("... for Large Room, Bedroom and Office Use")."""
    return _title_words(re.split(r"\s[-–|]\s|,|\(|:", title)[0])


def _best_option(message: str, titles: list[str]) -> int | None:
    """The option the message describes best (1-based), if exactly one. Name words count first, then any title word:
    "the Daily Moisture one that is fragrance free" -> option with daily+moisture in the name and fragrance+free.
    One shared word outside the name is not enough ("Can I USE SAVE5" vs "... Office Use" picked a heater)."""
    said = _title_words(message)
    scores = [(len(said & _name_words(t)), len(said & _title_words(t))) for t in titles]
    best = max(scores, default=(0, 0))
    if best[0] == 0 and best[1] < 2:
        return None
    return scores.index(best) + 1 if scores.count(best) == 1 else None


def _ground_option_refs(u: Understanding, message: str, state: DialogueState) -> Understanding:
    """Check the model's choice of a listed option against the message (a small model picked "option_3" for
    "no preference"). An option is kept when the message gives a number/ordinal, describes that option better than
    the others, or it is the product already being discussed. Otherwise the message is about the whole list."""
    if not state.options:
        return u
    asins = [o["asin"] for o in state.options]
    current = state.current["asin"] if state.current else None
    list_word, ordinal = bool(_LIST_WORDS.search(message)), bool(_ORDINAL.search(message))
    best = None if ordinal else _best_option(message, [str(o.get("title") or "") for o in state.options])

    def check(ref: str) -> str:
        if not ref.startswith("option_") or ordinal:
            return ref
        n = int(ref.split("_")[1])
        if n <= len(asins) and (asins[n - 1] == current or best == n):
            return ref
        return f"option_{best}" if best else "all_options"   # the message describes another option / none

    ref = check(u.product_ref)
    if (ref == "all_options" and current and (state.quantity or 1) > 1 and not _ALL_WORDS.search(message)
            and set(state.last_intents) & set(_SLOT_INTENTS)):
        # "get me a couple of those" (2 x the Gevi) then "r THEY in stock?": they = those 2 units, not the list
        ref, list_word = "last", False
    if ref == "all_options" and not list_word:
        if best:
            ref = f"option_{best}"                           # "the Vaseline": that option, not the list
        elif current in asins:
            ref = "last"                                     # already picked from the list: "is it safe...?"
    refs = [r for r in (check(r) for r in u.compare_refs) if r != "all_options"]
    if ref != u.product_ref or refs != list(u.compare_refs):
        logger.info(f"[nlu] option reference checked against the message: {u.product_ref} -> {ref}, "
                    f"compare {list(u.compare_refs)} -> {refs}")
        u = u.model_copy(update={"product_ref": ref, "compare_refs": refs})
    return u


def _stems(text: str) -> set[str]:
    return {w[:-1] if len(w) > 3 and w.endswith("s") else w for w in _WORD.findall(text.lower()) if len(w) > 2}


_PRONOUN = re.compile(r"\b(it|its|this|that|they|them|these|those)\b", re.I)
_PLURAL = re.compile(r"\b(they|them|these|those|any of)\b", re.I)


def _mentioned(message: str, state: DialogueState, compare: bool) -> list[str]:
    """Conversation products the message names by words of their NAME that no other one has, in message order.
    compare: "compare the backpack with the earbuds" -> both (2 or more needed).
    otherwise: "how much were the JBL Tune Buds 2 to Hanoi?" -> that product, even when the model left product_name
    empty. One generic word next to a pronoun is not a switch ("does IT fit in a backpack?" stays on "it").
    Products actually talked about are tried first, then the list on screen too: with 3 coffee makers listed and
    the Gevi discussed, "the coffee maker" is the Gevi."""
    said = [s for w in _WORD.findall(message.lower()) for s in _stems(w) if s not in _COMMON]   # in message order
    talked = list({p["asin"]: p for p in [*state.discussed, *state.seen]}.values())
    everything = list({p["asin"]: p for p in [*talked, *state.options]}.values())
    for products in (talked, everything):
        found = _named_in(said, products, compare, message)
        if found:
            return found
    return []


def _named_in(said: list[str], products: list[dict], compare: bool, message: str) -> list[str]:
    words_of = _stems if compare else (lambda t: _stems(" ".join(_name_words(t))))   # compare: tail words too
    names = [words_of(str(p.get("title") or "")) - _COMMON for p in products]
    hits: dict[str, tuple[int, int, bool]] = {}             # ASIN -> (first position, name words, brand said)
    for i, p in enumerate(products):
        own = names[i] - set().union(*(t for j, t in enumerate(names) if j != i))
        pos = [k for k, w in enumerate(said) if w in own]
        if pos:
            brand = next(iter(_stems(str(p.get("title") or "").split(" ")[0])), "")     # first word = brand
            hits[p["asin"]] = (pos[0], len(set(said) & own), brand in own and brand in said)
    ordered = sorted(hits, key=lambda a: hits[a][0])
    if compare:
        return ordered if len(ordered) >= 2 else []
    if len(ordered) != 1:
        return []
    _, n_words, brand_said = hits[ordered[0]]
    # "back to the Beelicious air fryer, how much is IT?": the brand names it, despite "it".
    # "are THEY adjustable height?" (a list on screen): feature words of one title, the question is about all.
    if brand_said or not _PRONOUN.search(message) or (n_words >= 2 and not _PLURAL.search(message)):
        return ordered
    return []


_NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
                 "ten": 10, "a pair": 2, "a couple": 2, "a dozen": 12}
# a number used as a quantity: "for 3", "get 2", "3 bottles", "make it 4", "2 of them" (not "Tune Buds 2")
_QTY = re.compile(r"\b(?:get|buy|order|need|want|for|have|make (?:it|that)|just|jus|only|qty|quantity|of)\s+"
                  r"(?:(?:just|jus|only|about|another|like)\s+)?(\d+)\b|"
                  r"\b(\d+)\s*(?:x\b|units?|pcs|pieces?|bottles?|pairs?|sets?|packs?|boxes?|items?|of (?:them|these|"
                  r"those|it)|more)", re.I)
_COMPARE_WORDS = re.compile(r"\b(compare|comparison|vs\.?|versus|better|best|differen\w*|which (?:one|is)|or the)\b",
                            re.I)
# a promo code: an upper-case word with digits (VIP15, SAVE5) anywhere, or any upper-case word after "code"
_PROMO = re.compile(r"(?i:\b(?:code|coupon|promo|voucher)\b)\s*:?\s*([A-Z][A-Z0-9]{3,})\b|\b([A-Z]{2,}\d{1,3})\b")
_WHO = re.compile(r"\b(she|her|wife|mom|mum|mother|women|woman|girls?|girlfriend|sister|daughter|he|him|his|husband|"
                  r"dad|father|men|man|boys?|boyfriend|brother|son|kids?|child|children|baby|toddler|teen)\b", re.I)
_INSTEAD = re.compile(r"\binstead\b", re.I)          # "can I get 3 instead?" = a new quantity
_STOCK_WORDS = re.compile(r"\bin stock\b|\bavailab|\b(?:can i |could i )?get \d+|\bhave \d+\b", re.I)


_LONE_NUMBER = re.compile(r"(?<![\w$.,/-])(\d{1,3})(?![\w%.,/-]|\s*(?:inch|in\b|cm|mm|kg|lb|oz|qt|l\b|ml|w\b|"
                          r"watts?|gb|tb|hz|mah|pcs? of|%|\$|usd|dollars?|days?|hours?|mins?|minutes?))", re.I)


_CODE_WORD = re.compile(r"\b(?:code|coupon|promo|voucher|discount)\b", re.I)


def _is_model_number(word: str, message: str) -> bool:
    """RK952, VH202: in a product title of the catalog and not introduced as a code ("with code VIP15")."""
    if _CODE_WORD.search(message):
        return False
    from services.rag.agent.names import default_index
    return default_index().df.get(word.lower(), 0) > 0


def _standalone_numbers(message: str) -> set[int]:
    """Numbers that stand alone ("oops, 4 not one", "change it to 4"): not a price, a size, a unit, or part of a
    name ("Tune Buds 2", "Pro 900": right after a capitalized word or a model number)."""
    out = set()
    for m in _LONE_NUMBER.finditer(message):
        before = message[:m.start()].rstrip().split(" ")[-1] if message[:m.start()].strip() else ""
        if before[:1].isupper() and before.lower() not in {"i", "ok", "okay", "oops", "actually", "make", "change"}:
            continue                                     # "Buds 2", "Pro 900": a name
        if 0 < int(m.group(1)) <= 100:
            out.add(int(m.group(1)))
    return out


def _ground_slots(u: Understanding, message: str) -> Understanding:
    """Values must come from THIS message (the model sometimes copies them from the history):
    quantity 2 from an earlier turn, order_id "none", a city the message does not name. A city the model missed
    but the message names ("... in stock in Da Nang?") is filled from the city list, without the model."""
    text = message.lower()
    update: dict = {}
    if u.quantity is not None:
        numbers = {int(n) for n in _QTY.findall(text) for n in n if n}
        numbers |= {v for k, v in _NUMBER_WORDS.items() if re.search(rf"\b{k}\b", text)}
        numbers |= _standalone_numbers(message)                         # "change it to 4", "let's do 3"
        if u.quantity not in numbers:
            update["quantity"] = None                                   # copied, or part of a name ("Tune Buds 2")
    if u.promo_code and (u.promo_code.lower() not in text or _is_model_number(u.promo_code, message)):
        update["promo_code"] = None                    # "the Vornado VH202 heater": a model number
    if u.order_id and (not _ORDER_ID.fullmatch(u.order_id.replace(" ", ""))
                       or u.order_id.replace(" ", "").upper() not in message.upper().replace(" ", "")):
        update["order_id"] = None                      # "Where is my order?" -> an ID copied from the history
    if u.quantity is None:                            # the model missed it: "get me a couple of those"
        found = [int(n) for t in _QTY.findall(text) for n in t if n]
        found += [v for k, v in _NUMBER_WORDS.items() if k.startswith("a ") and re.search(rf"\b{k}\b", text)]
        if len(set(found)) == 1:
            update["quantity"] = found[0]
    if not u.promo_code:                              # "with code FREESHIP", "can I use VIP15"
        code = _PROMO.search(message)
        if code and not (code.group(2) and _is_model_number(code.group(2), message)):
            update["promo_code"] = (code.group(1) or code.group(2)).upper()
    if u.for_whom and not _WHO.search(message):
        update["for_whom"] = None                     # "a coffee maker under $30" -> the model added "women"
    from services.rag.agent.dialogue import hub_for     # local import: dialogue imports this module
    said_hub = hub_for(message)
    model_hub = hub_for(u.city) if u.city else None
    if u.city and model_hub and model_hub != said_hub:
        update["city"] = said_hub                      # copied from earlier, or another city than the one written
    elif u.city and not model_hub and said_hub:
        update["city"] = said_hub                      # the model rewrote it ("Sài Gòn"), the message says saigon
    elif not u.city and said_hub:
        update["city"] = said_hub
    if update:
        logger.info(f"[nlu] slots checked against the message: {update}")
        u = u.model_copy(update=update)
    return u


# words that must be in the message for the model's "first one" / "the other one" / "the cheaper one"
_FIRST_CUE = re.compile(r"\b(?:first|1st|former|earliest|original(?:ly)?|initial(?:ly)?)\b|"
                        r"\bat the (?:start|beginning)\b|\bstarted with\b", re.I)
_OTHER_CUE = re.compile(r"\b(?:other|another|previous|earlier|before)\b", re.I)
_THE_OTHER = re.compile(r"\bthe other\b", re.I)
_CHEAP_CUE = re.compile(r"\bcheap\w*|\blow(?:er|est)?[- ]?pric\w*|\b(?:less|least) expensive\b|\bbudget\b|"
                        r"\baffordable\b|\binexpensive\b", re.I)
_PRICEY_CUE = re.compile(r"\b(?:more|most) expensive\b|\bpricie(?:r|st)\b|\bexpensive one\b|"
                         r"\bhigh(?:er|est)?[- ]?(?:end|pric\w*)\b|\bpremium\b|\btop of the line\b", re.I)
_REF_CUES = {"first_discussed": _FIRST_CUE, "other": _OTHER_CUE, "cheapest": _CHEAP_CUE,
             "most_expensive": _PRICEY_CUE}


def _ground_refs(u: Understanding, message: str, state: DialogueState) -> Understanding:
    """References by position or price need a word for it in the message. Without one the model guessed:
    "Is it easy to clean?" -> first_discussed / most_expensive (it means the current product).
    "the other one" with two products discussed (no list on screen) is the one before the current one, even when
    the model said option_2 (which, without a list, is the second product discussed = often the current one)."""
    ref = u.product_ref
    if _THE_OTHER.search(message) and len(state.discussed) >= 2 and not state.options and ref != "new":
        new = "other"
    elif ref in _REF_CUES and not _REF_CUES[ref].search(message):
        new = "new" if u.product_name else "last"
    elif ref.startswith("option_") and not state.options and not _ORDINAL.search(message):
        new = "new" if u.product_name else "last"           # "option_2" with no list and no "second"
    else:
        return u
    if new != ref:
        logger.info(f"[nlu] reference without a word for it in the message: {ref} -> {new}")
        u = u.model_copy(update={"product_ref": new})
    return u


_PHRASE_WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9+]*")
_PHRASE_STOP = {"to", "for", "with", "in", "on", "at", "is", "are", "was", "and", "or", "please", "pls", "how",
                "what", "much", "price", "cost", "costs", "shipped", "ship", "under", "from", "too", "also", "then",
                "it", "its", "that", "this", "one", "ones", "any", "do", "does", "have", "has", "can", "vs"}


def _name_phrase(message: str, brand: str) -> str:
    """The name as typed, from the brand on: "And the NutriBullet Pro 900?" -> "NutriBullet Pro 900"."""
    tokens = list(_PHRASE_WORD.finditer(message))
    start = next((i for i, t in enumerate(tokens) if t.group(0).lower() == brand), None)
    if start is None:
        return brand
    words = [tokens[start].group(0)]
    for prev, t in zip(tokens[start:], tokens[start + 1:], strict=False):
        if re.search(r"[,.?!;:]", message[prev.end():t.start()]) or t.group(0).lower() in _PHRASE_STOP:
            break
        words.append(t.group(0))
        if len(words) == 5:
            break
    return " ".join(words)


def _ground_names(u: Understanding, message: str, state: DialogueState, index=None) -> Understanding:
    """A brand of the catalog in the message that is not a product of the conversation = a NEW product name,
    even when the model kept "last" or wrote only the product type:
      "And the NutriBullet Pro 900?"                     -> new, product_name "NutriBullet Pro 900"
      "I need a backpack. Tell me about the Osprey Ozone" -> new, product_name "Osprey Ozone" (not "backpack")
    Brand + a model word names one product line, so it is a product question, not browsing ("Osprey Ozone",
    unlike "Fitpolo watches"). Products already talked about are matched by _mentioned() instead."""
    from services.rag.agent.names import default_index
    index = default_index() if index is None else index
    if not index or set(u.intents) & {"order_status", "handoff", "off_topic", "smalltalk", "compare"}:
        return u
    known = set().union(*(set(_WORD.findall(str(p.get("title") or "").lower()))
                          for p in [*state.discussed, *state.options, *state.seen])) if (
        state.discussed or state.options or state.seen) else set()
    said = _WORD.findall(message.lower())
    brand = next((w for w in said if w in index.brands and w not in known), None)
    if brand is None:
        return u
    name_words = set(_WORD.findall((u.product_name or "").lower()))
    update: dict = {}
    if brand not in name_words:                         # the model lost the name (or kept "it")
        name = _name_phrase(message, brand)
        update = {"product_name": name, "product_ref": "new"}
        name_words = set(_WORD.findall(name.lower()))
    elif u.product_ref != "new":
        update["product_ref"] = "new"
    if set(u.intents) <= {"browse", "unclear"}:
        intents = ["product_info"] if index.is_model_name(brand, name_words) else ["browse"]
        if intents != list(u.intents):
            update["intents"] = intents
            if intents == ["product_info"]:
                update["wants_more"] = False
    if update:
        logger.info(f"[nlu] catalog name {brand!r} in the message: {update}")
        u = u.model_copy(update=update)
    return u


def _ground_features(u: Understanding, message: str, state: DialogueState) -> Understanding:
    """Drop features the model copied from the product titles in the state summary instead of the message
    ("Is it safe to use on the face?" -> features=["fragrance_free"] taken from "Lubriderm ... Fragrance Free")."""
    if not u.features:
        return u
    said = message.lower()
    on_screen = " ".join(str(p.get("title") or "") for p in [*state.options, *state.discussed]).lower()

    def copied(feature: str) -> bool:
        stems = [w[:5] for w in _WORD.findall(feature.lower()) if len(w) > 2]
        return bool(stems) and not any(st in said for st in stems) and all(st in on_screen for st in stems)

    kept = [f for f in u.features if not copied(f)]
    if kept != u.features:
        logger.info(f"[nlu] features not in the message (copied from titles) dropped: {u.features} -> {kept}")
        u = u.model_copy(update={"features": kept})
    return u


class NLU:
    def __init__(self, base_url: str, api_key: str, model: str, timeout_s: float = 20,
                 few_shot: bool | None = None):
        from openai import AsyncOpenAI  # installed with langchain-openai
        self.client = AsyncOpenAI(base_url=base_url, api_key=api_key, timeout=timeout_s, max_retries=1)
        self.model = model
        self.schema = Understanding.model_json_schema()
        self.schema["properties"].pop("mentioned", None)   # filled by code (_mentioned), never by the model
        if few_shot is None:                       # NLU_FEW_SHOT=0 for a fine-tuned adapter (it learned the format)
            few_shot = os.getenv("NLU_FEW_SHOT", "1") != "0"
        # identical on every call -> vLLM prefix caching makes it ~free
        self.prefix = few_shot_messages() if few_shot else [{"role": "system", "content": NLU_SYSTEM}]

    async def understand(self, message: str, state: DialogueState, history: str = "") -> Understanding:
        if _INJECTION.search(message):
            return Understanding(intents=["off_topic"])
        if _HANDOFF.search(message):
            return Understanding(intents=["handoff"])
        if _SMALLTALK.match(message):
            return Understanding(intents=["smalltalk"])
        choice = _BARE_CHOICE.match(message)
        if choice and state.options and int(choice.group(1)) <= len(state.options):
            keep = [i for i in state.last_intents if i in ("product_info", "price_quote", "stock_check")]
            return Understanding(intents=keep or ["product_info"], product_ref=f"option_{choice.group(1)}")
        if _MORE.match(message) and (state.topic or state.options):   # "show me more" / "any others?"
            return Understanding(intents=["browse"], product_ref="none", wants_more=True)
        if _AFFIRM.match(message) and state.current:        # "yes" to "shall I check the price?": same request
            keep = [i for i in state.last_intents if i in ("product_info", *_SLOT_INTENTS)]
            return Understanding(intents=keep or ["product_info"], product_ref="last")
        order = _ORDER_ID.search(message)
        if order and len(message.split()) <= 2:              # the customer just sends the ID
            return Understanding(intents=["order_status"], order_id=f"ORD{order.group(1)}")

        u = await self._ask_model(message, state, history)
        u = _ground_slots(u, message)                     # values from THIS message first (fill or drop)
        u = _repair_intents(u, state, message)            # then make the intents agree with them
        u = _ground_option_refs(u, message, state)
        u = _ground_refs(u, message, state)               # "first"/"other"/"cheaper" need a word for it
        u = _ground_names(u, message, state)              # a catalog brand not yet discussed = a new product
        u = _ground_features(u, message, state)
        u = u.model_copy(update={"mentioned": _mentioned(message, state, compare="compare" in u.intents)})
        if order:
            u.order_id, u.intents = f"ORD{order.group(1)}", ["order_status"]
        return u

    async def _ask_model(self, message: str, state: DialogueState, history: str) -> Understanding:
        msgs = [*self.prefix, {"role": "user", "content": _user_turn(state_summary(state), message, history)}]
        try:
            resp = await self.client.chat.completions.create(
                model=self.model, temperature=0, max_tokens=200, messages=msgs,
                # vLLM structured outputs: decoding is constrained to this JSON schema
                response_format={"type": "json_schema",
                                 "json_schema": {"name": "understanding", "schema": self.schema}},
            )
            return Understanding.model_validate_json(resp.choices[0].message.content or "")
        except (ValidationError, json.JSONDecodeError) as e:
            logger.warning(f"[nlu] invalid output, treating as unclear: {e}")
        except Exception:
            logger.exception("[nlu] model call failed, treating as unclear")
        return Understanding(intents=["unclear"])
