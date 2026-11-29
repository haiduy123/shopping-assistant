from __future__ import annotations

import json
import re
from collections import Counter
from collections.abc import Iterable
from functools import lru_cache

_WORD = re.compile(r"[a-z0-9]+")

# first words of some titles that are ordinary English, not brands ("Good ...", "Some ...", "Smart ...")
COMMON = set("""
a an the my your our their this that these those it its they them he she we you me us i
and or but not no yes ok okay please pls thanks thank hello hey hi bye
good great best better nice cool new old some any all one two three each every both other another same
more most much many very super extra little big small large mini tiny huge tall long short wide
smart easy simple perfect premium classic original ultra pro max plus light soft hot cold warm cool fresh
clean happy lucky love sweet fit active sport sports outdoor indoor travel camping gaming office kitchen
coffee water air power electric portable wireless digital magic golden gold silver black white red blue
green pink grey gray brown health beauty care life style design art top prime value basic essential
essentials daily family home house garden car auto tech star sun moon ocean mountain forest baby kids kid
pet dog cat men women man woman girl girls boy boys first second third last only just also real true pure
natural organic made need want like get got make use work keep help show tell give find look see know
think check compare price cost cheap expensive budget free sale deal order stock ship shipping delivery
how what which where when who why does do can could will would should have has had are was were been
with without for from about into over under after before back again still even then than
""".split())


def _words(text: str) -> list[str]:
    return _WORD.findall(text.lower())


class NameIndex:
    """df: word -> number of titles with it. brands: words that start most of the titles they appear in."""

    def __init__(self, titles: Iterable[str]):
        titles = [t for t in titles if t]                  # a generator would be used up by the first pass
        self.titles = [frozenset(_words(t)) for t in titles]
        self.df: Counter[str] = Counter(w for ws in self.titles for w in ws)
        first = Counter(_words(t)[0] for t in titles if t and _words(t))
        self.brands = {w for w, n in first.items()
                       if len(w) >= 3 and not w.isdigit() and w not in COMMON and n >= 0.5 * self.df[w]}

    def __bool__(self) -> bool:
        return bool(self.titles)

    def count(self, words: Iterable[str]) -> int:
        """Titles that contain every one of these words."""
        need = set(words)
        return sum(1 for ws in self.titles if need <= ws) if need else 0

    def is_model_name(self, brand: str, words: Iterable[str]) -> bool:
        """brand + a word that only a few of its titles have ("Osprey Ozone", "Big Agnes Copper Spur"):
        names one product line, not a type ("Fitpolo watches", "Ninja blenders")."""
        return any(w != brand and w not in COMMON and 1 <= self.count({brand, w}) <= 3 and self.df[w] <= 12
                   for w in words)                     # the word must be in that brand's titles (not a typo)


@lru_cache(maxsize=1)
def default_index() -> NameIndex:
    try:
        from services.core.config import settings
        data = json.loads((settings.ERP_DIR / "inventory.json").read_text(encoding="utf-8"))
        return NameIndex(str(v.get("title") or "") for v in data.values())
    except Exception:                                  # no ERP file (unit tests, other machine): checks are skipped
        return NameIndex([])