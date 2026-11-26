"""Check source defaults against the allowed readback, and verify the six handoff runs."""
from dataclasses import replace
from datetime import date
from hashlib import sha256
import json
import re

from common import BASES, CLOSE_LOC, END, HERE, MAX_BARS, ORACLES, STARTS, STOP, WINDOWS, in_window, read_runs
from entry_study import SELECTED_ENTRY, entry_signals, replay, trade_key
from exit_study import excursion, exit_for

ROOT = HERE.parent.parent.parent  # in the repository the class files are in independent-strategies/
PANEL = (
    "EnableTimeFilter", "StartTime", "EndTime", "FlattenAtWindowEnd", "Quantity",
    "Direction", "StopTicks", "TargetTicks", "MaxBarsInTrade", "CloseLocMax",
)
ANALYZER = (
    "BarsRequiredToTrade", "MaximumBarsLookBack", "OrderFillResolution", "IsFillLimitOnTouch",
    "Slippage", "IncludeCommission", "EntriesPerDirection", "EntryHandling",
    "SetOrderQuantity", "TimeInForce", "IsExitOnSessionCloseStrategy",
)
SETUP = (
    "instrument", "bar_type", "vol_base_type", "vol_base_value", "vol_delta_type",
    "bar_value", "trading_hours", "from", "to",
)


def read_visible_settings(path):
    # Decode values only for the explicit allowlist.
    member = re.compile(r'^\s*"([^"\\]+)"\s*:\s*')
    decoder = json.JSONDecoder()
    settings = {}
    with path.open() as stream:
        for line in stream:
            match = member.match(line)
            if match is None:
                continue
            field = match[1]
            if any(denied in field.lower() for denied in ("licen", "key", "fp")):
                continue
            public = field.rsplit("_", 1)[-1]
            if field in SETUP:
                public = field
            elif "PropertyGridEditorPDEX_" not in field or public not in PANEL + ANALYZER:
                continue
            settings[public] = decoder.raw_decode(line[match.end():])[0]
    assert set(settings) == set(SETUP + PANEL + ANALYZER)
    return settings


def assignments(source):
    return dict(re.findall(r"^\s*(\w+) = ([^;\n]+);$", source, re.MULTILINE))


def verify_sources():
    common = (ROOT / "Strategy121IndepBase.cs").read_text()
    props = re.findall(r"\[NinjaScriptProperty\](?:\s*\[[^\n]+\])*\s*public \w+ (\w+) \{ get; set; \}", common)
    assert tuple(props) == PANEL
    assert "public abstract class Strategy121IndepBase : Strategy" in common
    assert "volume.BarDelta > 0 && volume.DeltaSl > 0" in common
    assert "IsExitOnSessionCloseStrategy && Bars.IsLastBarOfSession" in common
    for label in ('"ExhFade"', '"WinExit"', '"TimeStop"'):
        assert label in common
    shared = assignments(common)
    assert shared["Calculate"] == "Calculate.OnBarClose"
    assert shared["IncludeTradeHistoryInBacktest"] == "true"
    for build, base in BASES.items():
        classname = f"Strategy121{build}Indep"
        source = (ROOT / (classname + ".cs")).read_text()
        assert f"public class {classname} : Strategy121IndepBase" in source
        assert "base.OnStateChange();" in source
        defaults = dict(shared, **assignments(source))
        assert defaults["Name"] == f'"{classname}"'
        bar_type, value = re.fullmatch(r"([A-Za-z]+)(\d+)", base).groups()
        for span, start in STARTS.items():
            name = f"vol_K121{build}_{span}"
            meta = read_visible_settings(ORACLES / name / "meta.json")
            for prop in PANEL + ANALYZER:
                expected = str(meta[prop]).lower() if isinstance(meta[prop], bool) else str(meta[prop])
                assert defaults[prop].split(".")[-1] == expected or defaults[prop] == expected, (name, prop)
            assert (int(defaults["StartTime"]), int(defaults["EndTime"])) == WINDOWS[build]
            assert (meta["bar_type"], meta["vol_base_type"], meta["vol_base_value"]) == (
                "Order Flow Volumetric", bar_type, int(value)
            )
            assert (meta["instrument"], meta["vol_delta_type"], meta["bar_value"], meta["trading_hours"]) == (
                "NQ 12-26", "BidAsk", 1, "<Use instrument settings>"
            )
            assert meta["from"] == date.fromisoformat(start).strftime("%m/%d/%Y")
            assert meta["to"] == date.fromisoformat(END).strftime("%m/%d/%Y")
    print("Source defaults match the visible settings in all six runs.")


def verify_cases():
    runs = {run.name: run for run in read_runs()}
    a = runs["vol_K121A_2526"]
    b = runs["vol_K121B_2526"]
    short_b = runs["vol_K121B_2608"]
    c = runs["vol_K121C_2526"]

    def check_fill(run, index, label):
        t = run.trades[index]
        assert t.number == index
        assert t.entry_price == run.bars[t.entry].open
        assert t.exit_name == label
        assert exit_for(run, t.entry, t.entry_price) == (t.exit, label, t.exit_price)
        assert excursion(run, t.entry, t.exit, t.entry_price, t.exit_price) == t.excursion
        return t

    first = check_fill(a, 0, "Stop loss")
    assert first.exit == first.entry
    both_touched = check_fill(a, 123, "Profit target")
    assert a.bars[both_touched.exit].low < both_touched.entry_price - STOP
    a_end = check_fill(a, 9, "WinExit")
    assert a_end.entry == a_end.exit - 1 and not in_window(a.bars[a_end.entry].time, a.window)
    exact_loc = check_fill(b, 171, "Stop loss")
    signal = b.bars[exact_loc.entry - 1]
    assert signal.time.endswith("22:00:00.000") and signal.close_loc == CLOSE_LOC
    assert signal.i in entry_signals(b, SELECTED_ENTRY)
    assert in_window("2026-08-17 00:00:00.000", b.window)
    assert not in_window("2026-08-17 01:45:00.000", b.window)
    for run, index, boundary in ((b, 8, "01:45:00.000"), (c, 35, "12:15:00.000")):
        end = check_fill(run, index, "WinExit")
        assert run.bars[end.exit - 1].time.endswith(boundary)
    timeout = check_fill(short_b, 3, "TimeStop")
    assert timeout.exit - timeout.entry == MAX_BARS
    session = check_fill(c, 7, "Exit on session close")
    assert session.exit in c.sessions and c.bars[session.exit].close == session.exit_price

    unguarded = replace(SELECTED_ENTRY, skip_session_last=False)
    c_signals = entry_signals(c, SELECTED_ENTRY)
    phantom_signal = next(bar for bar in c.bars if bar.time == "2026-07-03 12:00:00.000")
    assert phantom_signal.i in c.sessions and phantom_signal.i not in c_signals
    assert phantom_signal.i in entry_signals(c, unguarded)
    phantom_entry = phantom_signal.i + 1
    assert c.bars[phantom_entry].time == "2026-07-05 17:05:00.000"
    assert all(t.entry != phantom_entry for t in c.trades)
    assert any(row[0] == phantom_entry for row in replay(c, entry_signals(c, unguarded), unguarded))
    assert set(replay(c, c_signals, SELECTED_ENTRY)) == {trade_key(t) for t in c.trades}
    print("Passed the bar-level stop, target, window, equality, midnight, TimeStop and session-close cases.")


def verify_exports():
    outputs = json.loads((HERE / "replay_scores.json").read_text())
    expected = {}
    for name, result in outputs.items():
        local = (HERE / f"{name}_trades.csv").read_bytes()
        keyed = (ORACLES / name / "trades.csv").read_bytes()
        count = result["keyed_trades"]
        assert local == keyed and result["bytes_equal"]
        assert sha256(local).hexdigest() == result["replay_sha256"] == result["keyed_sha256"]
        assert result["conditional_extra_signals"] == result["conditional_missing_signals"] == 0
        assert all(result[metric] == count for metric in (
            "replayed_trades", "conditional_entries_exact", "conditional_exits_exact",
            "free_executions_exact", "full_rows_exact",
        ))
        pnl = result["pnl_usd"]
        signed_pnl = f"+${pnl:,}" if pnl >= 0 else f"-${-pnl:,}"
        expected[name] = f"Expected byte-identical, {count} trades, {signed_pnl} net"
    assert set(expected) == {f"vol_K121{build}_{span}" for build in BASES for span in STARTS}
    print("All six CSVs verified byte for byte.")
    return expected


def main():
    verify_sources()
    verify_cases()
    expected = verify_exports()
    scores = [
        json.loads((HERE / f"{kind}_scores.json").read_text()) for kind in ("exit", "entry")
    ]
    assert all(set(entry["runs"]) == set(expected) for group in scores for entry in group.values())
    result = {
        "base": "Strategy121",
        "classes": [f"Strategy121{build}Indep" for build in BASES],
        "verdict": "exact-candidate",
        "expected_per_run": expected,
        "unresolved": [
            "Native NinjaTrader 8.1.7.2 compilation and Analyzer export comparison are pending.",
            "These runs do not distinguish WinExit versus TimeStop priority on the same close or target gap improvement.",
        ],
        "readings_scored": sum(map(len, scores)),
    }
    (HERE / "RESULT.json").write_text(json.dumps(result, indent=2) + "\n")
    print(f"Verified {result['readings_scored']} recorded readings across all six runs.")


if __name__ == "__main__":
    main()
