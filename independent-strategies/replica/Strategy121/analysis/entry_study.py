"""Score the same fixed entry readings across both histories of all builds."""
from collections import Counter
from dataclasses import dataclass, replace
import json

from common import BARS_REQUIRED, CLOSE_LOC, HERE, in_window, read_runs
from exit_study import exit_for


@dataclass(frozen=True)
class EntryReading:
    flow: str = "delta positive"
    strict_location: bool = False
    start_inclusive: bool = True
    end_inclusive: bool = False
    immediate_reentry: bool = True
    skip_session_last: bool = False


DEFAULT_ENTRY = EntryReading()
ENTRY_READINGS = {
    "E01": ("Close location <= CloseLocMax and BarDelta > 0", {}),
    "E02": ("Close location < CloseLocMax and BarDelta > 0", {"strict_location": True}),
    "E03": ("Close location <= CloseLocMax alone", {"flow": "none"}),
    "E04": ("Close location <= CloseLocMax and BarDelta < 0", {"flow": "delta negative"}),
    "E05": ("Close location <= CloseLocMax and BarDelta >= 0", {"flow": "delta nonnegative"}),
    "E06": ("Close location <= CloseLocMax and DeltaSl > 0", {"flow": "low recovery"}),
    "E07": ("E01 plus DeltaSl > 0", {"flow": "delta positive and low recovery"}),
    "E08": ("E01 plus down candle", {"flow": "delta positive and down candle"}),
    "E09": ("E01 plus delta positive after a nonpositive preceding bar", {"flow": "delta crosses positive"}),
    "E10": ("E01 plus POC above close", {"flow": "delta positive and POC above close"}),
    "E11": ("E01 plus lower low than preceding bar", {"flow": "delta positive and lower low"}),
    "E12": ("E01 with exclusive start", {"start_inclusive": False}),
    "E13": ("E01 with inclusive end", {"end_inclusive": True}),
    "E14": ("E01 with exit bar ineligible for re-entry", {"immediate_reentry": False}),
    "E15": ("E07 with strict close location", {"flow": "delta positive and low recovery", "strict_location": True}),
    "E16": ("E07 with exclusive start", {"flow": "delta positive and low recovery", "start_inclusive": False}),
    "E17": ("E07 with inclusive end", {"flow": "delta positive and low recovery", "end_inclusive": True}),
    "E18": ("E07 with exit bar ineligible for re-entry", {"flow": "delta positive and low recovery", "immediate_reentry": False}),
    "E19": ("E07 allowing zero BarDelta", {"flow": "delta nonnegative and low recovery"}),
    "E20": ("E07 allowing zero DeltaSl", {"flow": "delta positive and low nonnegative"}),
    "E21": ("E07 requiring DeltaSl > BarDelta as evidence of earlier net selling", {"flow": "delta positive and recovery exceeds delta"}),
    "E22": ("E07 with a guard against submitting on the last bar of a session", {"flow": "delta positive and low recovery", "skip_session_last": True}),
}
SELECTED_ENTRY = replace(DEFAULT_ENTRY, **ENTRY_READINGS["E22"][1])
# The initial pass applied the session-end guard to all readings. Keep those
# scores as well as the subsequent unguarded comparisons. E07 with that guard
# is already E22.
for prior_id in (f"E{number:02}" for number in range(1, 15) if number != 7):
    reading, changes = ENTRY_READINGS[prior_id]
    ENTRY_READINGS[prior_id + "G"] = (reading + ", with the session-end guard", dict(changes, skip_session_last=True))

FLOWS = {
    "none": lambda b, p: True,
    "delta negative": lambda b, p: b.delta < 0,
    "delta nonnegative": lambda b, p: b.delta >= 0,
    "delta positive": lambda b, p: b.delta > 0,
    "low recovery": lambda b, p: b.deltasl > 0,
    "delta positive and low recovery": lambda b, p: b.delta > 0 and b.deltasl > 0,
    "delta nonnegative and low recovery": lambda b, p: b.delta >= 0 and b.deltasl > 0,
    "delta positive and low nonnegative": lambda b, p: b.delta > 0 and b.deltasl >= 0,
    "delta positive and recovery exceeds delta": lambda b, p: b.delta > 0 and b.deltasl > b.delta,
    "delta positive and down candle": lambda b, p: b.delta > 0 and b.close < b.open,
    "delta crosses positive": lambda b, p: b.delta > 0 and p.delta <= 0,
    "delta positive and POC above close": lambda b, p: b.delta > 0 and b.poc > b.close,
    "delta positive and lower low": lambda b, p: b.delta > 0 and b.low < p.low,
}


def entry_signals(run, settings=DEFAULT_ENTRY):
    signals = set()
    flow = FLOWS[settings.flow]
    for i in range(run.start + BARS_REQUIRED, run.end):
        bar = run.bars[i]
        if settings.skip_session_last and i in run.sessions:
            continue
        if not in_window(
            bar.time, run.window, end_inclusive=settings.end_inclusive, start_inclusive=settings.start_inclusive
        ):
            continue
        loc = bar.close_loc
        if loc is None or loc > CLOSE_LOC or (settings.strict_location and loc == CLOSE_LOC):
            continue
        if flow(bar, run.bars[i - 1]):
            signals.add(i)
    return signals


def conditional(run, signals, settings=DEFAULT_ENTRY):
    flat = run.start + BARS_REQUIRED
    eligible = []
    next_matches = 0
    expected = {t.entry - 1 for t in run.trades}
    for t in run.trades:
        available = [i for i in range(flat, t.entry) if i in signals]
        eligible.extend(available)
        next_matches += bool(available and available[0] == t.entry - 1)
        flat = t.exit + (not settings.immediate_reentry)
    eligible.extend(i for i in range(flat, run.end) if i in signals)
    eligible = set(eligible)
    return {
        "next_exact": next_matches,
        "keyed": len(expected),
        "hit": len(eligible & expected),
        "extra": len(eligible - expected),
        "missing": len(expected - eligible),
    }, eligible - expected, expected - eligible


def replay(run, signals, settings=DEFAULT_ENTRY):
    bars = run.bars
    trades = []
    flat = run.start + BARS_REQUIRED
    for i in sorted(signals):
        if i < flat:
            continue
        entry = i + 1
        hit = exit_for(run, entry, bars[entry].open)
        if hit is None:
            break
        exit_, label, price = hit
        trades.append((entry, exit_, bars[entry].open, price, label))
        flat = exit_ + (not settings.immediate_reentry)
    return trades


def trade_key(t):
    return t.entry, t.exit, t.entry_price, t.exit_price, t.exit_name


def main():
    scores = {key: {"reading": reading, "runs": {}} for key, (reading, _) in ENTRY_READINGS.items()}
    for run in read_runs():
        keyed = {trade_key(t) for t in run.trades}
        keyed_entries = {t.entry for t in run.trades}
        for key, (_, changes) in ENTRY_READINGS.items():
            settings = replace(DEFAULT_ENTRY, **changes)
            signals = entry_signals(run, settings)
            score, extra, missing = conditional(run, signals, settings)
            trades = replay(run, signals, settings)
            score["free_rows"] = len(trades)
            score["free_entries_exact"] = len(keyed_entries & {row[0] for row in trades})
            score["free_executions_exact"] = len(keyed & set(trades))
            scores[key]["runs"][run.name] = score
            if key in ("E01", "E07", "E22"):
                print(run.name, key, score)
                print("  first extra",
                      [(i, run.bars[i].time, run.bars[i].delta) for i in sorted(extra)[:10]])
                print("  first missing",
                      [(i, run.bars[i].time, run.bars[i].delta) for i in sorted(missing)[:10]])
    (HERE / "entry_scores.json").write_text(json.dumps(scores, indent=2) + "\n")


if __name__ == "__main__":
    main()
