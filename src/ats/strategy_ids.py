"""Recognise ATS strategy identifiers in text.

The publication numbers its strategies ("Automated Trading Strategy #63") and writes variants in
several ways, all of which occur in real titles:

    Strategy #1 · Strategy 47 · Strategy: 39 · Strategy # 159 · Strategy #00 · Strategy #X
    Strategy: 41 & 41a · Strategies 77c and 83c · Strategies 251, 252, 253
    Strategy #40_rev · Strategy 101v2 · Strategy #102 (a, b, c) · 210 A & 210B
    Strategies 4 Enhanced, 5 Enhanced and 4455 · Strategies #16-22 (a range: 16 … 22)

Two other numbering families exist and must not be confused with the main one:
"AI Strategy #6" / "AI Generate Strategy #2" / "AI AG Strategy 8" (NinjaTrader AI Generate
batches) and "AutoStrategy 33".

Pure functions, no project imports: the renderer, catalog and RAG chunker all use them.
"""

from __future__ import annotations

import re
from typing import NamedTuple

ATS, AI, AUTO = "ats", "ai", "auto"


class StrategyRef(NamedTuple):
    family: str   # ats | ai | auto
    id: str       # normalised: "83c", "101v2", "40_rev", "00", "x"

    @property
    def key(self) -> str:
        return self.id if self.family == ATS else f"{self.family}-{self.id}"


_ANCHOR = re.compile(
    r"(?<![A-Za-z])(?P<prefix>AI\s+(?:Generated?\s+|Gen\s+|AG\s+)?|(?-i:AG)\s+|Auto\s*)?"
    r"(?P<word>strateg(?:y|ies))\s*:?\s*(?:#\s*|no\.?\s*|number\s*)?(?=[0-9xX])",
    re.I,
)
_ITEM = re.compile(
    r"#?\s?(?P<num>\d{1,4})(?!\d)"
    r"(?P<suf>v\d+|_rev|[a-e](?![a-z0-9])|(?-i:\s[A-E])(?=\s*(?:&|,|and\b|\)|$)))?"
    r"(?:\s?enhanced\b)?",
    re.I,
)
_SEP = re.compile(r"\s*(?:,\s*and\s+|,|&|\band\b|/|\+)\s*", re.I)
# "Strategies #16-22": only after the plural word and only with a tight dash, because tables in
# the posts also say "Strategy 3 - 13" (a strategy and a count).
_RANGE_END = re.compile(r"[-–—]#?(?P<end>\d{1,4})(?![\dA-Za-z])")
MAX_RANGE = 30
_LETTER_LIST = re.compile(r"\s*\(\s*([a-e](?:\s*,\s*[a-e])+)\s*\)", re.I)
_X = re.compile(r"x(?![A-Za-z0-9])", re.I)
_NUMBER_AFTER = re.compile(r"\s*(?:%|percent|times|days?|weeks?|months?|years?|trades?|contracts?|points?|ticks?|"
                           r"minutes?|hours?|bars?|k\b|x\b)", re.I)


def normalize_id(raw: str) -> str:
    """'#083C' -> '83c', ' 210 A' -> '210a', '00' stays '00' (it is a different strategy from '0')."""
    raw = re.sub(r"\s+", "", raw.strip().lower().lstrip("#"))
    m = re.match(r"^(\d+)(.*)$", raw)
    if not m:
        return raw
    digits, rest = m.groups()
    number = digits if set(digits) == {"0"} else digits.lstrip("0")
    return f"{number}{rest}"


def base_id(strategy_id: str) -> str:
    """The number a variant belongs to: '83c' -> '83', '101v2' -> '101', '40_rev' -> '40'."""
    m = re.match(r"^(\d+)", strategy_id)
    return m.group(1) if m else strategy_id


def sort_key(strategy_id: str):
    m = re.match(r"^(\d+)(.*)$", strategy_id)
    if not m:
        return (10**9, 0, strategy_id)
    return (int(m.group(1)), len(m.group(1)) if set(m.group(1)) == {"0"} else 0, m.group(2))


def sort_ids(ids) -> list[str]:
    return sorted(set(ids), key=sort_key)


def find_strategy_refs(text: str, *, strict_case: bool = False, allow_x: bool = False) -> list[StrategyRef]:
    """Every strategy reference in ``text`` in first-seen order, de-duplicated.

    ``strict_case`` is for running prose: it requires the capitalised word ("Strategy 5") or an
    explicit ``#``, so "ran the strategy 5 times" is not read as a reference to Strategy 5.
    """
    found: list[StrategyRef] = []

    def add(family: str, raw: str) -> None:
        ref = StrategyRef(family, normalize_id(raw))
        if ref.id and ref not in found:
            found.append(ref)

    text = text or ""
    for anchor in _ANCHOR.finditer(text):
        prefix = (anchor.group("prefix") or "").strip().lower()
        # "AG" is the publication's name for its AI-generated series ("AI AG Strategy 8", "AG Strategies 8-16").
        family = AI if prefix.startswith("ai") or prefix == "ag" else AUTO if prefix == "auto" else ATS
        plural = anchor.group("word").lower().endswith("ies")
        pos = anchor.end()
        if strict_case and family == ATS:
            explicit = "#" in anchor.group(0)
            if not explicit and not anchor.group("word")[0].isupper():
                continue
        if _X.match(text, pos):
            if allow_x and family == ATS:
                add(family, "x")
            continue
        first = True
        while True:
            item = _ITEM.match(text, pos)
            if not item:
                break
            if strict_case and re.match(r"[.,]\d", text[item.end():item.end() + 2]):
                break  # "strategies 1,000 ...", "Strategy 1.5"
            if first and strict_case and not item.group("suf") and "#" not in anchor.group(0) \
                    and _NUMBER_AFTER.match(text, item.end()):
                break  # "Strategy 5 times", "Strategies 20 days"
            add(family, item.group("num") + (item.group("suf") or ""))
            pos = item.end()
            first = False
            span = _RANGE_END.match(text, pos) if plural and not item.group("suf") else None
            if span and int(item.group("num")) < int(span.group("end")) <= int(item.group("num")) + MAX_RANGE:
                for number in range(int(item.group("num")) + 1, int(span.group("end")) + 1):
                    add(family, str(number))
                pos = span.end()
            letters = _LETTER_LIST.match(text, pos)
            if letters:
                for letter in re.findall(r"[a-e]", letters.group(1), re.I):
                    add(family, item.group("num") + letter)
                pos = letters.end()
            sep = _SEP.match(text, pos)
            if not sep or not _ITEM.match(text, sep.end()):
                break
            pos = sep.end()
    return found


def find_strategy_ids(text: str, *, strict_case: bool = False, allow_x: bool = False) -> list[str]:
    """Main-family strategy ids only (the AI / AutoStrategy numbering is excluded)."""
    return [r.id for r in find_strategy_refs(text, strict_case=strict_case, allow_x=allow_x) if r.family == ATS]


def strategy_ids_from_title(title: str) -> list[str]:
    return sort_ids(find_strategy_ids(title or "", allow_x=True))


def bare_id_pattern(known_ids) -> re.Pattern | None:
    """Regex for distinctive ids that also appear without the word 'Strategy' ("77c", "101v2", "40_rev")."""
    distinctive = [i for i in known_ids if re.match(r"^\d{2,4}(?:[a-e]|v\d+|_rev)$", i)]
    if not distinctive:
        return None
    alternatives = "|".join(re.escape(i) for i in sorted(distinctive, key=len, reverse=True))
    return re.compile(rf"(?<![A-Za-z0-9_.$#/-])(?:{alternatives})(?![A-Za-z0-9_])", re.I)
