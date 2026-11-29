from __future__ import annotations

import re
import unicodedata
from dataclasses import asdict, dataclass, field
from typing import Any, Awaitable, Callable

from services.rag.agent.nlu import Understanding

PRICE, STOCK, ORDER, SEARCH = "calculate_price_quote", "check_multi_warehouse_stock", "get_order_status", "search_products"
PRICE_INTENT, STOCK_INTENT = "price_quote", "stock_check"
NEEDS_PRODUCT = {"product_info", "compare", PRICE_INTENT, STOCK_INTENT}
CONVERSATIONAL = {"smalltalk", "handoff", "off_topic"}
MAX_REMEMBERED = 3      # products "it" / "the first one" / "the other one" can point to
MAX_SEEN = 10           # products the customer can come back to BY NAME (not sent to the model)
LIST_SIZE = 3
CLARIFY_END = "Which one do you mean?"
SMALLTALK_REPLY = ("Happy to help! I can find products, compare them, check prices and stock, or track an order. "
                   "What would you like to do?")
HANDOFF_REPLY = ("I'm sorry about that. I'll pass this to our support team and someone will contact you shortly. "
                 "Is there anything else I can help with in the meantime?")
FOCUS_OFF_TOPIC = "an unrelated request: decline politely in one sentence and offer help with shopping"
FOCUS_UNCLEAR = "the request is unclear: answer only if PRODUCTS clearly fit, otherwise ask one short clarifying question"

# ------------------------------------------------------------------ cities
_HUB_NAMES: dict[str, list[str]] = {
    "HN_HUB": ["hn_hub", "hanoi", "ha noi", "hn", "hai phong", "haiphong", "bac ninh", "nam dinh", "north"],
    "DN_HUB": ["dn_hub", "da nang", "danang", "dn", "hue", "quang nam", "hoi an", "nha trang", "central"],
    "SG_HUB": ["sg_hub", "ho chi minh", "hochiminh", "hcmc", "hcm", "saigon", "sai gon", "sg",
               "can tho", "bien hoa", "vung tau", "binh duong", "south"],
}


def hub_for(city: str | None) -> str | None:
    """'Saigon' / 'HCMC' / 'Ho Chi Minh City' -> 'SG_HUB'; unknown -> None (the customer is asked)."""
    if not city:
        return None
    plain = unicodedata.normalize("NFKD", city.replace("đ", "d").replace("Đ", "D"))   # "Sài Gòn" -> "Sai Gon"
    plain = "".join(ch for ch in plain if not unicodedata.combining(ch))
    text = " " + re.sub(r"[^a-z_ ]", " ", plain.lower()) + " "
    for hub, names in _HUB_NAMES.items():
        if any(f" {n} " in text for n in names):
            return hub
    return None


# ------------------------------------------------------------------ text matching
_WORDS = re.compile(r"[a-z0-9]+")
_STOP = {"the", "and", "for", "with", "a", "an", "of", "to", "in", "on", "my", "your", "this", "that", "some"}

def _words(text: str) -> set[str]:
    """Name words for matching. Short words are kept ("E" in "Garmin Instinct E" vs "Instinct 3")."""
    out = set()
    for w in _WORDS.findall(text.lower()):
        if w in _STOP:
            continue
        out.add(w[:-2] if w.endswith(("ches", "shes", "xes")) else w[:-1] if len(w) > 3 and w.endswith("s") else w)
    return out


def named_matches(name: str, contexts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Found products whose title contains every word of the name the customer used."""
    words = _words(name)
    return [c for c in contexts if words and words <= _words(c.get("title") or "")]


def _fits(title: str, for_whom: str) -> bool:
    """Title says it is for women / men / kids ("Smart Watch for Men", not "... for Women")."""
    word = {"women": "women", "men": "men", "kids": "kid"}[for_whom]
    if word == "men" and re.search(r"\bwomen", title, re.I):
        return False
    return bool(re.search(rf"\b{word}", title, re.I))


def _brief(p: dict[str, Any]) -> dict[str, str]:
    return {"asin": p["asin"], "title": " ".join(str(p.get("title") or "").split())}


def clarify(matches: list[dict[str, Any]]) -> str:
    lines = "\n".join(f"{i}. {str(c.get('title'))[:90]}" for i, c in enumerate(matches, 1))
    return f"I found {len(matches)} products that match:\n{lines}\n{CLARIFY_END}"


def _short(title: Any, limit: int = 80) -> str:
    title = " ".join(str(title or "").split())
    return title if len(title) <= limit else title[:limit].rsplit(" ", 1)[0] + "..."


def browse_reply(plan: Plan, st: DialogueState, products: list[dict[str, Any]],
                 checks: list[list[bool]] | None = None) -> str:
    """The list shown while browsing, written by code: numbers always match st.options, prices come from the ERP,
    and "mentions" comes from the feature check, so a small LLM cannot skip, reorder or invent anything."""
    listed = set().union(*(_words(p.get("title") or "") for p in products)) if products else set()
    # "Koru yoga mat" (the product asked about before) -> "yoga mat" when listing OTHER mats
    topic = " ".join(w for w in (st.topic or "").split() if _words(w) <= listed) or "products"
    wanted = " ".join(x for x in [topic, f"for {st.for_whom}" if st.for_whom else "",
                                  f"under ${st.max_price:g}" if st.max_price else ""] if x)
    missing = re.search(r'No product exactly matches "([^"]+)"', plan.note or "")
    head = (f'I couldn\'t find an exact match for "{missing.group(1)}", but here are the closest products:' if missing
            else f"Here are {'more ' if plan.more else ''}options for {wanted}:")
    lines = []
    for i, p in enumerate(products, 1):
        price = f" - ${p['price']:.2f}" if isinstance(p.get("price"), (int, float)) else ""
        line = f"{i}. {_short(p.get('title'))}{price}"
        if st.features and checks:
            has = [f for f, ok in zip(st.features, checks[i - 1], strict=True) if ok]
            missing = [f for f, ok in zip(st.features, checks[i - 1], strict=True) if not ok]
            line += f" (mentions: {', '.join(has)})" if has else ""
            line += f" (does not mention: {', '.join(missing)})" if missing else ""
        lines.append(line)
    return f"{head}\n" + "\n".join(lines) + "\nWhich one would you like to know more about? You can reply with a number."


def _dedupe(products: list[dict[str, str]]) -> list[dict[str, str]]:
    return list({p["asin"]: p for p in products}.values())


# ------------------------------------------------------------------ state and plan
@dataclass
class DialogueState:
    discussed: list[dict[str, str]] = field(default_factory=list)   # oldest first, at most 3
    options: list[dict[str, str]] = field(default_factory=list)     # last list shown to the customer, in order
    shown: list[str] = field(default_factory=list)                  # ASINs already listed for this topic
    topic: str | None = None                                        # "fitpolo watches"
    for_whom: str | None = None                                     # women / men / kids
    features: list[str] = field(default_factory=list)               # required while browsing: "water-resistant"
    max_price: float | None = None
    city: str | None = None                                         # hub code
    quantity: int | None = None
    promo_code: str | None = None
    last_intents: list[str] = field(default_factory=list)
    seen: list[dict[str, str]] = field(default_factory=list)        # last 10 products, for names only

    @classmethod
    def from_dict(cls, d: dict[str, Any] | None) -> DialogueState:
        d = d or {}
        return cls(**{k: d[k] for k in cls.__dataclass_fields__ if k in d})

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def copy(self) -> DialogueState:
        return DialogueState.from_dict({k: (list(v) if isinstance(v, list) else v) for k, v in self.to_dict().items()})

    @property
    def current(self) -> dict[str, str] | None:
        return self.discussed[-1] if self.discussed else None

    def remember(self, product: dict[str, str]) -> None:
        self.discussed = [p for p in self.discussed if p["asin"] != product["asin"]] + [product]
        self.discussed = self.discussed[-MAX_REMEMBERED:]
        self.seen = ([p for p in self.seen if p["asin"] != product["asin"]] + [product])[-MAX_SEEN:]


@dataclass
class Plan:
    intents: list[str]
    product: dict[str, str] | None = None        # one product this turn is about
    products: list[dict[str, str]] = field(default_factory=list)  # several: compare / "it" after a list / "they"
    product_name: str | None = None              # newly named product, picked after the search (finalize)
    rank: str | None = None                      # "cheapest" / "most_expensive" among search results
    browse: bool = False
    new_topic: bool = False
    exclude: list[str] = field(default_factory=list)   # already shown / the product being discussed
    more: bool = False                                 # "show me more"
    asked_features: list[str] = field(default_factory=list)
    note: str | None = None
    search_query: str | None = None
    reply: str | None = None                     # answer written by code: no LLM call
    tool_calls: list[dict[str, Any]] = field(default_factory=list)  # run by code before the LLM writes
    allowed_tools: list[str] = field(default_factory=list)          # tools the LLM may still call itself
    focus: str = "(none)"                        # the "THIS TURN" line of the prompt

    @property
    def needs_wide_search(self) -> bool:
        return self.browse or self.product_name is not None or self.rank is not None

    def summary(self) -> dict[str, Any]:
        return {"intent": self.intents[0], "intents": self.intents,
                "product": self.product["asin"] if self.product else None,
                "products": [p["asin"] for p in self.products], "browse": self.browse,
                "tool_calls": self.tool_calls, "allowed_tools": self.allowed_tools,
                "reply_by_code": self.reply is not None}


PriceLookup = Callable[[list[str]], Awaitable[dict[str, float]]]


# ------------------------------------------------------------------ step 1: before the search
def _known_title(st: DialogueState, asin: str) -> str:
    return next((p["title"] for p in [*st.options, *st.discussed, *st.seen] if p["asin"] == asin), "")


def _pick(ref: str, st: DialogueState) -> list[dict[str, str]]:
    """A product reference -> products from the state ([] if it cannot be resolved)."""
    if ref == "last":
        return [st.current] if st.current else []
    if ref == "all_options":
        return list(st.options)
    if ref.startswith("option_"):
        n = int(ref.split("_")[1])
        if st.options:
            return [st.options[n - 1]] if n <= len(st.options) else []
        return [st.discussed[n - 1]] if n <= len(st.discussed) else []   # "the second one" without a list
    if ref == "first_discussed":
        return st.discussed[:1]
    if ref == "other":
        return [st.discussed[-2]] if len(st.discussed) >= 2 else []
    return []


_NOT_A_NAME = {"it", "they", "them", "this", "these", "those", "one", "ones", "product", "products", "item", "same"}


def _name_ref(name: str | None, st: DialogueState) -> str | None:
    """The customer named a product: which product of the conversation is it? "new" if none of them."""
    words = _words(name or "") - _NOT_A_NAME
    if not words:
        return None                                         # "it" / "this one": not a name
    for i, o in enumerate(st.options, 1):
        if words <= _words(o["title"]):
            hits = [o2 for o2 in st.options if words <= _words(o2["title"])]
            return f"option_{i}" if len(hits) == 1 else "all_options"
    if st.current and words <= _words(st.current["title"]):
        return "last"
    return "new"                                            # not on screen: search for it by name


def _normalize_ref(u: Understanding, st: DialogueState) -> str:
    """Repair common model slips with what the state says."""
    ref = u.product_ref
    if ref == "new" and not (u.product_name or "").strip():
        ref = "last"
    if u.product_name and (ref in ("last", "all_options", "none") or ref.startswith("option_")):
        # "Do you have Lubriderm lotion?" right after a list: the model said "last", but the NAME decides
        named = _name_ref(u.product_name, st)
        if named is not None:
            ref = named
    if ref == "none" and set(u.intents) & {PRICE_INTENT, STOCK_INTENT} and "compare" not in u.intents:
        ref = "last"                                        # "I have a code WELCOME10": about the current product
    if ref == "all_options" and not st.options:
        ref = "last"
    if ref == "last" and st.current is None and st.options:
        ref = "all_options"                                 # "it" right after a list: every listed product
    return ref


async def resolve(u: Understanding, prev: DialogueState, prices: PriceLookup) -> tuple[Plan, DialogueState]:
    st = prev.copy()
    intents = list(dict.fromkeys(u.intents)) or ["unclear"]
    plan = Plan(intents=intents)

    if "handoff" in intents:
        plan.reply = HANDOFF_REPLY
        return plan, st
    if set(intents) <= {"smalltalk"}:
        plan.reply = SMALLTALK_REPLY
        return plan, st
    if "off_topic" in intents:
        plan.focus = FOCUS_OFF_TOPIC                        # no search, no tools; product memory is kept
        return plan, st
    st.last_intents = [i for i in intents if i not in CONVERSATIONAL]

    if u.city:
        hub = hub_for(u.city)
        if hub is None:
            plan.reply = (f'Sorry, I could not match "{u.city}" to a delivery area. '
                          "Is it closest to Hanoi, Da Nang or Ho Chi Minh City?")
            return plan, st
        st.city = hub

    if "order_status" in intents:
        if u.order_id:
            plan.tool_calls.append({"name": ORDER, "args": {"order_id": u.order_id.upper()}})
            plan.focus = "an order status question: answer from the order tool result"
        else:
            plan.reply = "Could you give me your order ID? It looks like ORD123456."
        return plan, st

    # ---- which product(s)?
    ref = _normalize_ref(u, st)
    chosen: list[dict[str, str]] = []
    if "compare" in intents:
        if len(u.mentioned) >= 2:                           # "compare the backpack with the earbuds"
            known = {p["asin"]: p for p in [*st.seen, *st.options, *st.discussed]}
            chosen = [known[a] for a in u.mentioned if a in known]
        for r in ([ref] if ref not in ("new", "none") and not chosen else []) + list(u.compare_refs):
            chosen += _pick(r, st)
        chosen = _dedupe(chosen)
        if len(chosen) < 2:
            chosen = list(st.options) if len(st.options) >= 2 else st.discussed[-3:]
        if len(chosen) < 2:
            plan.reply = "Which products would you like to compare? You can name them or pick numbers from a list."
            return plan, st
    elif ref in ("cheapest", "most_expensive"):
        best = await _by_price(st, u.for_whom, prices, cheapest=(ref == "cheapest"))
        if best:
            chosen = [best]
        else:                                               # nothing shown fits ("for men" after women's watches)
            plan.rank = ref
            plan.product_name = " ".join(x for x in [u.product_name or st.topic or "",
                                                     f"for {u.for_whom}" if u.for_whom else ""] if x) or None
    elif (len(u.mentioned) == 1 and not set(intents) <= {"browse"}
          and (not u.product_name or _words(u.product_name) <= _words(_known_title(st, u.mentioned[0])))):
        # "back to the Shark vacuum": a product of the conversation, not a new search (3 Shark vacuums)
        # the message names a product of the conversation ("how much were the JBL Tune Buds 2?") but the model
        # left product_name empty and said "last": the name wins
        chosen = [p for p in [*st.options, *st.discussed, *st.seen] if p["asin"] == u.mentioned[0]][:1]
    elif not set(intents) <= {"browse"}:
        chosen = _pick(ref, st)                             # browsing lists products: it never picks one

    if len(chosen) == 1:
        plan.product = chosen[0]
    elif len(chosen) > 1:
        plan.products = chosen[:LIST_SIZE]

    if "browse" in intents and not chosen and plan.rank is None:
        plan.browse = True
        if u.product_name:                                  # "do you sell fitpolo watches?": a new topic
            plan.new_topic = True
            st.topic, st.for_whom, st.max_price, st.features, st.shown = u.product_name, None, None, [], []
        if u.wants_more:
            plan.exclude, plan.more = list(st.shown), True
        else:
            st.shown = []
        if st.current:                                      # "show me OTHER yoga mats": not the one discussed
            plan.exclude = list(dict.fromkeys([*plan.exclude, st.current["asin"]]))
    elif ref == "new" and u.product_name and not chosen and plan.rank is None:
        plan.product_name = u.product_name
        st.topic = u.product_name

    # ---- slots (empty in the message = keep the earlier value)
    single = plan.product
    if plan.product_name is not None or (single is not None and single != st.current):
        st.quantity, st.promo_code = None, None             # they belonged to the previous product's quote
    if u.for_whom:
        st.for_whom = u.for_whom
    if u.max_price:
        st.max_price = u.max_price
    if plan.browse:
        st.features = list(dict.fromkeys(st.features + u.features))
    else:
        plan.asked_features = list(u.features)
    if u.quantity:
        st.quantity = u.quantity
    if u.promo_code:
        st.promo_code = u.promo_code.upper()

    # ---- nothing to talk about
    if (set(intents) & NEEDS_PRODUCT and not plan.product and not plan.products and plan.product_name is None
            and not plan.browse):
        if st.options and ref.startswith("option_"):
            plan.reply = f"Please choose a number between 1 and {len(st.options)}."
        else:
            plan.reply = "Which product do you mean? You can tell me its name."
        return plan, st

    # ---- what to search
    if plan.product:
        plan.search_query = plan.product["title"]
    elif plan.products:
        plan.search_query = None                            # their entries come from the catalog by ASIN
    elif plan.product_name:
        plan.search_query = plan.product_name
    elif plan.browse:
        parts = [st.topic or "", f"for {st.for_whom}" if st.for_whom else "", *st.features]
        plan.search_query = " ".join(p for p in parts if p).strip() or None
    return plan, st


async def _by_price(st: DialogueState, for_whom: str | None, prices: PriceLookup,
                    cheapest: bool) -> dict[str, str] | None:
    candidates = _dedupe(st.options + st.discussed)
    if for_whom:
        candidates = [p for p in candidates if _fits(p["title"], for_whom)]
    if not candidates:
        return None
    price = await prices([p["asin"] for p in candidates])
    priced = [p for p in candidates if p["asin"] in price]
    if not priced:
        return None
    return (min if cheapest else max)(priced, key=lambda p: price[p["asin"]])


# ------------------------------------------------------------------ step 2: after the search
def finalize(plan: Plan, st: DialogueState, contexts: list[dict[str, Any]],
             catalog_get: Callable[[str], dict[str, Any] | None],
             feature_hits: dict[str, int] | None = None) -> tuple[Plan, DialogueState, list[dict[str, Any]]]:
    """feature_hits: ASIN -> how many of st.features the product mentions (features.count_hits, by meaning)."""
    if plan.reply is not None or plan.focus == FOCUS_OFF_TOPIC:
        return plan, st, [] if plan.focus == FOCUS_OFF_TOPIC else contexts
    if plan.intents == ["order_status"]:
        return plan, st, []

    if plan.rank and plan.product is None:                  # "the cheaper one for men": compare found products
        fitting = [c for c in contexts if c.get("price") is not None
                   and (st.for_whom is None or _fits(c.get("title") or "", st.for_whom))]
        if not fitting:
            plan.reply = "Sorry, I couldn't find a matching product to compare. Could you name it?"
            return plan, st, contexts
        plan.product = _brief((min if plan.rank == "cheapest" else max)(fitting, key=lambda c: c["price"]))
        plan.product_name = None

    if plan.product_name and plan.product is None:
        matches = named_matches(plan.product_name, contexts)
        if len(matches) >= 2:                               # "the Sweetcrispy office chair" -> 3 chairs
            st.options = [_brief(m) for m in matches[:LIST_SIZE]]
            st.shown = [o["asin"] for o in st.options]
            plan.reply = clarify(matches[:LIST_SIZE])
            return plan, st, contexts
        if len(matches) == 1:
            plan.product = _brief(matches[0])
        else:                                               # not in the catalog under that name
            name_words = _words(plan.product_name)
            closest = [c for c in contexts if name_words & _words(c.get("title") or "")]
            if not closest:
                plan.reply = f'Sorry, I couldn\'t find "{plan.product_name}". Could you describe it differently?'
                return plan, st, contexts
            plan.browse = True
            plan.note = f'No product exactly matches "{plan.product_name}"; say so, then offer these closest ones.'
            contexts = closest

    # not plan.more (not "not plan.exclude"): browsing also excludes the product being discussed, and that must not
    # stop "I also need earbuds. Tell me about the JBL Tune Buds 2" from showing that product (conversation eval)
    if plan.browse and plan.new_topic and plan.product is None and not plan.more:
        exact = named_matches(st.topic or "", contexts)
        if len(exact) == 1 and len(_words(st.topic or "")) >= 3:
            # "Tell me about the Big Agnes Copper Spur tent" labelled browse: a full product name with one match
            plan.browse, plan.intents, plan.product = False, ["product_info"], _brief(exact[0])
    if plan.products:
        return _about_several(plan, st, contexts, catalog_get)
    if plan.product:
        return _about_one(plan, st, contexts, catalog_get)
    if plan.browse:
        return _browse(plan, st, contexts, feature_hits or {})
    plan.allowed_tools, plan.focus = [SEARCH], FOCUS_UNCLEAR
    return plan, st, contexts


def _entry(p: dict[str, str], contexts: list[dict[str, Any]], catalog_get) -> dict[str, Any]:
    return catalog_get(p["asin"]) or next((c for c in contexts if c.get("asin") == p["asin"]), None) or dict(p)


def _tool_calls_for(plan: Plan, st: DialogueState, asin: str) -> list[dict[str, Any]]:
    calls = []
    if PRICE_INTENT in plan.intents:
        calls.append({"name": PRICE, "args": {"product_id": asin, "destination_hub": st.city,
                                              "quantity": st.quantity or 1, "promo_code": st.promo_code}})
    if STOCK_INTENT in plan.intents:
        calls.append({"name": STOCK, "args": {"product_id": asin, "quantity": st.quantity or 1,
                                              "preferred_hub": st.city}})
    return calls


def _asked(plan: Plan) -> str:
    if not plan.asked_features:
        return ""
    return (f" They ask about: {', '.join(plan.asked_features)}. Answer only from PRODUCTS; "
            "if a product's entry does not mention it, say it is not mentioned.")


def _about_one(plan, st, contexts, catalog_get):
    p = plan.product
    st.remember(p)
    if p["asin"] not in {o["asin"] for o in st.options}:
        st.options = []                                     # moved on: the old list no longer applies
    contexts = [_entry(p, contexts, catalog_get)] + [c for c in contexts if c.get("asin") != p["asin"]]
    plan.tool_calls += _tool_calls_for(plan, st, p["asin"])
    plan.allowed_tools = []                                 # everything needed was fetched by code
    plan.focus = f"the customer is asking about: {p['title'][:100]} (ASIN {p['asin']})." + _asked(plan)
    return plan, st, contexts


def _about_several(plan, st, contexts, catalog_get):
    products = plan.products
    contexts = [_entry(p, contexts, catalog_get) for p in products]
    for p in products:
        plan.tool_calls += _tool_calls_for(plan, st, p["asin"])
    plan.allowed_tools = []
    listed = " ".join(f"{i}. {p['title'][:70]}" for i, p in enumerate(products, 1))
    task = ("compare them side by side using only facts from PRODUCTS and tool results" if "compare" in plan.intents
            else "answer for EACH of them, in this order")
    plan.focus = f"the customer is asking about these products ({listed}): {task}." + _asked(plan)
    return plan, st, contexts


def _browse(plan, st, contexts, feature_hits):
    candidates = [c for c in contexts if c.get("asin") not in set(plan.exclude)]
    if st.max_price:
        candidates = [c for c in candidates if c.get("price") is None or c["price"] <= st.max_price]
    order = {c["asin"]: i for i, c in enumerate(candidates)}
    topic_words = _words(st.topic or "")
    # 1. the product type asked for is in the title ("watch", not a backpack that mentions men + waterproof)
    # 2. most requested features (said by the customer)  3. for the right person (often inferred: "my mom")
    # 4. search order
    candidates.sort(key=lambda c: (not (topic_words and topic_words <= _words(c.get("title") or "")),
                                   -feature_hits.get(c["asin"], 0),
                                   not (st.for_whom and _fits(c.get("title") or "", st.for_whom)),
                                   order[c["asin"]]))
    top = candidates[:LIST_SIZE]
    if not top:
        wanted = " ".join(x for x in [st.topic or "products", f"for {st.for_whom}" if st.for_whom else "",
                                      f"under ${st.max_price:g}" if st.max_price else ""] if x)
        more = "more " if plan.more else ""
        plan.reply = (f"Sorry, I couldn't find {more}{wanted}"
                      + (f" with {', '.join(st.features)}" if st.features else "")
                      + ". Would you like to change the budget or drop a requirement?")
        return plan, st, contexts
    if plan.new_topic and st.topic and not named_matches(st.topic, top):
        plan.note = f'No product exactly matches "{st.topic}"; say so, then offer these closest ones.'
    st.options = [_brief(c) for c in top]
    st.shown = list(dict.fromkeys(st.shown + [o["asin"] for o in st.options]))
    plan.allowed_tools = []                                 # the list is chosen by code, so numbers stay valid
    req = f" Requirements: {', '.join(st.features)}; say which products mention them." if st.features else ""
    plan.focus = ("the customer is browsing: list the PRODUCTS in the given order, numbered, one short line each, "
                  "then ask which one interests them." + req + (f" {plan.note}" if plan.note else ""))
    return plan, st, top