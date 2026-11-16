import pytest

from ats.strategy_ids import (
    base_id,
    bare_id_pattern,
    find_strategy_ids,
    find_strategy_refs,
    normalize_id,
    sort_ids,
    strategy_ids_from_title,
)

TITLES = [
    ("Automated Trading Strategy #1", ["1"]),
    ("Automated Trading Strategy #2 ", ["2"]),
    ("Automated Trading Strategy: 39", ["39"]),
    ("Automated Trading Strategy: 41 & 41a", ["41", "41a"]),
    ("Automated Trading Strategy: #2 (Updated) ", ["2"]),
    ("Automated Trading Strategy # 159: Thick Skin ", ["159"]),
    ("Automated Trading Strategy #00: The Reverse Viking", ["00"]),
    ("Automated Trading Strategy #0", ["0"]),
    ("Automated Trading Strategy: X", ["x"]),
    ("Backtest Score & Strategy 47", ["47"]),
    ("Strategies 77c and 83c", ["77c", "83c"]),
    ("Strategy 83c Is Up $18K In The Q1 Forward Test ", ["83c"]),
    ("Strategy 101v2: Using AI To Develop Prop Firm Strategies (Part 4b)", ["101v2"]),
    ("Automated Trading Strategy 112 (108v2): Compression Boosts Profit Factor", ["112"]),
    ("Automated Trading Strategies 4 Enhanced, 5 Enhanced and 4455: Conviction vs. Consensus", ["4", "5", "4455"]),
    ("Automated Trading Strategies: Strategy #4Enhanced, 5Enhanced and 4455", ["4", "5", "4455"]),
    ("Automated Trading Strategies: Strategy #40_rev", ["40_rev"]),
    ("Automated Trading Strategies: Strategy #94v2", ["94v2"]),
    ("Automated Trading Strategies: Strategy #102 (a, b, c)", ["102", "102a", "102b", "102c"]),
    ("Automated Trading Strategies: 210 A & 210B", ["210a", "210b"]),
    ("Automated Trading Strategies: 251, 252, 253", ["251", "252", "253"]),
    ("Automated Trading Strategies: 120a, 120b and 120c", ["120a", "120b", "120c"]),
    ("Automated Trading Strategy 105 (The Cat): What Wall Street Trading Drills Taught Me", ["105"]),
    ("It's Alive! Automated Trading Strategy #104 (HMM-Dual Layer)", ["104"]),
    ("Betting On The Paradox: Automated Trading Strategy 106 ", ["106"]),
    # no strategy id at all
    ("ATS Challenge #1: Can You Create An SVM Machine Learning Indicator/Strategy for NT8?", []),
    ("ATS Live Test Update: #2", []),
    ("Q1 2026 Forward Test, Live Test #2 & APM Battle Update", []),
    ("Automated Trading Strategies: Q1 2023 Portfolio Update", []),
    ("Automated Trading Strategies: March 2022 Portfolio Update", []),
    ("The Mudder Report 3.0: 1/8/23 - 1/13/23 (Week 2)", []),
    ("Batch 3 AI Strategies", []),
    ("ATS Selection Models: Out of 209 Strategies, Which Should You Run? ", []),
]


@pytest.mark.parametrize("title,expected", TITLES)
def test_titles(title, expected):
    assert strategy_ids_from_title(title) == sort_ids(expected)


def test_file_names_keep_comma_lists():
    assert find_strategy_ids("Strategies 251,252,253.zip") == ["251", "252", "253"]


def test_other_numbering_families_are_separate():
    refs = find_strategy_refs("AI Strategy #6 (Autostrategy 67) and AutoStrategy 33, unlike Strategy 6")
    assert [(r.family, r.id) for r in refs] == [("ai", "6"), ("auto", "67"), ("auto", "33"), ("ats", "6")]
    assert find_strategy_ids("AI Strategy #6 (Autostrategy 67)") == []
    assert [r.key for r in refs] == ["ai-6", "auto-67", "auto-33", "6"]


@pytest.mark.parametrize("text,expected", [
    ("We ran the strategy 5 times and it held up.", []),
    ("I tested the Strategy 5 times.", []),
    ("Strategy 5 made money on NQ.", ["5"]),
    ("the results for strategy #5 are in", ["5"]),
    ("Run strategies 1,000 times", []),
    ("Strategies 20 days old are excluded", []),
    ("Strategy 77c and Strategy 83c both use range bars", ["77c", "83c"]),
    ("Strategy 2024 is not a thing but Strategies 41, 42 and 43 are", ["2024", "41", "42", "43"]),
    ("See Strategy X for details", []),
])
def test_prose_mode(text, expected):
    assert find_strategy_ids(text, strict_case=True) == expected


def test_normalize_and_base():
    assert normalize_id("#083C") == "83c"
    assert normalize_id("00") == "00"
    assert normalize_id("0") == "0"
    assert normalize_id("210 A") == "210a"
    assert base_id("101v2") == "101"
    assert base_id("40_rev") == "40"
    assert base_id("x") == "x"
    assert sort_ids(["83c", "9", "00", "0", "101v2", "101", "x", "41a", "41"]) == [
        "0", "00", "9", "41", "41a", "83c", "101", "101v2", "x"]


def test_bare_ids():
    pattern = bare_id_pattern(["77c", "83c", "5", "101v2", "40_rev", "4455", "1a"])
    assert pattern is not None
    hits = [m.group(0).lower() for m in pattern.finditer("77c beat 83C; 101v2 and 40_rev lag. $77c x177c 5 4455 1a")]
    assert hits == ["77c", "83c", "101v2", "40_rev"]
    assert bare_id_pattern(["5", "12"]) is None


def test_ai_generate_batches_are_not_main_strategies():
    assert find_strategy_ids("AI AG Strategy 8 (AutoStrategy 76)", strict_case=True) == []
    assert find_strategy_ids("AI Generate Strategy #2 (Autostrategy 33)", strict_case=True) == []
    refs = find_strategy_refs("AI Generated Strategy 4, then Strategy 70")
    assert [(r.family, r.id) for r in refs] == [("ai", "4"), ("ats", "70")]
    # the series is also written without "AI": a download link "for AG Strategies 8-16 (G-Drive)"
    assert find_strategy_ids("Link for AG Strategies 8-16 (G-Drive)", strict_case=True) == []
    assert find_strategy_ids("AG Strategy 8 beat Strategy 9", strict_case=True) == ["9"]
    assert find_strategy_ids("the flag Strategy 8", strict_case=True) == ["8"]     # only the upper-case word "AG"


@pytest.mark.parametrize("text,expected", [
    ("Automated Trading Strategies #16-22 (Optimized)", ["16", "17", "18", "19", "20", "21", "22"]),
    ("Strategies 1–3 and 7", ["1", "2", "3", "7"]),
    ("Strategy 3 - 13", ["3"]),                 # a table row: strategy and a count
    ("Strategy 16-22", ["16"]),                 # singular: not a range
    ("Strategies 22-16", ["22"]),               # not ascending
    ("Strategies 5-500", ["5"]),                # too wide to be a range of strategies
    ("Strategies 77c-83c", ["77c"]),            # variants do not form ranges
    ("Strategies 2-4x", ["2"]),
])
def test_ranges_need_the_plural_and_a_tight_dash(text, expected):
    assert find_strategy_ids(text) == expected
