"""Read approved Analyzer controls without decoding excluded property values."""
from pathlib import Path
import json
import re

RUNS = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
RUN_NAMES = ("doc_Strategy_112_LIC_108v2", "key_Strategy_112_LIC_108v2_key")
SETTING = re.compile(rb'^\s+"([^"]+)":\s*')
SECTION = re.compile(rb'^\s+"settings_actual":\s*\{')
PREFIXES = {
    "BarsPeriodPropertyGridEditorPDEX_PDEX_": "Bars",
    "NinjaScriptBasePropertyGridEditorPDEX_": "Analyzer",
    "StrategyBasePropertyGridEditorPDEX_": "Analyzer",
    "Strategy112_LICPropertyGridEditorPDEX_": "Strategy",
}


def read_panel(run):
    result = {}
    with (RUNS / run / "meta.json").open("rb") as stream:
        started = False
        for line in stream:
            if not started:
                started = bool(SECTION.match(line))
                continue
            if line.lstrip().startswith(b"}"):
                break
            match = SETTING.match(line)
            if match is None:
                continue
            name = match[1].decode("ascii")
            if any(token in name.lower() for token in ("licen", "key", "fp")):
                continue
            prefix = next((p for p in PREFIXES if name.startswith(p)), None)
            group = PREFIXES[prefix] if prefix else "Control"
            short = name[len(prefix):] if prefix else name
            result[group, short] = json.loads(line[match.end():].strip().rstrip(b","))
    assert result
    return result


def source_check(panel):
    source = (Path(__file__).resolve().parent.parent / "Strategy112Indep.cs").read_text()
    for (group, name), expected in panel.items():
        if group != "Strategy":
            continue
        match = re.search(rf"public (int|double|bool) {name} {{ get; set; }}", source)
        assert match, name
        literal = re.search(rf"^\s*{name}\s*=\s*([\d.]+|true|false);", source, re.M)[1]
        if match[1] == "bool":
            actual = literal == "true"
        else:
            actual, expected = float(literal), float(expected)
        assert actual == expected, name
    for name in ("MaximumBarsLookBack", "BarsRequiredToTrade", "OrderFillResolution",
                 "IsFillLimitOnTouch", "Slippage", "EntriesPerDirection", "EntryHandling",
                 "IsExitOnSessionCloseStrategy", "TimeInForce"):
        literal = re.search(rf"^\s*{name}\s*=\s*(\w+(?:\.\w+)?);", source, re.M)[1]
        value = panel["Analyzer", name]
        expected = str(value).lower() if isinstance(value, bool) else str(value)
        assert literal.split(".")[-1] == expected, name
    assert "Calculate = Calculate.OnBarClose;" in source


if __name__ == "__main__":
    first, second = map(read_panel, RUN_NAMES)
    assert first.keys() == second.keys()
    source_check(first)
    source_check(second)
    print("Group\tControl\tSecond 90\tMinute 2")
    for (group, name), value in first.items():
        print(group, name, value, second[group, name], sep="\t")
