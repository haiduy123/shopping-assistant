from __future__ import annotations

import re
from typing import Iterable

_MONEY = re.compile(
    r"\$\s?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"                     # $1,299.99  $12.5
    r"|(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)\s?(?:USD|usd|đô(?: la)?|dollars?)\b"  # 12.50 USD
)
_NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def _to_float(s: str) -> float:
    return float(s.replace(",", ""))


def money_amounts(text: str) -> list[float]:
    return [_to_float(a or b) for a, b in _MONEY.findall(text or "")]


def ungrounded_amounts(answer: str, sources: Iterable[str]) -> list[float]:
    known: set[float] = set()
    for src in sources:
        for n in _NUMBER.findall(src or ""):
            known.add(round(float(n), 2))
    return [a for a in money_amounts(answer) if round(a, 2) not in known]