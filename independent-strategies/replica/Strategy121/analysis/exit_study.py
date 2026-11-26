"""Pin historical exits before comparing entry readings."""
import json
from collections import Counter
from dataclasses import dataclass, replace

from common import DOLLARS_PER_TICK, HERE, MAX_BARS, STOP, TARGET, in_window, read_runs


@dataclass(frozen=True)
class ExitReading:
    base: str = "fill"
    brackets_from_fill_bar: bool = True
    target_touch: bool = False
    time_stop_fill_offset: int = MAX_BARS
    window_exit: str = "first outside"
    window_inclusive: bool = False
    first_extreme: str = "near"
    market_priority: bool = True
    limit_improvement: bool = True
    stop_gap_open: bool = True
    window_priority: bool = True
    window_label: str = "WinExit"


DEFAULT_EXIT = ExitReading()
EXIT_READINGS = {
    "X01": ("Fill-relative bracket eligible on fill bar, strict target, near extreme first, "
            "market first at open, time stop fills at entry + MaxBarsInTrade, flatten submitted on first outside bar", {}),
    "X02": ("As X01, bracket from signal close", {"base": "signal close"}),
    "X03": ("As X01, bracket active one bar after entry", {"brackets_from_fill_bar": False}),
    "X04": ("As X01, fill target on touch", {"target_touch": True}),
    "X05": ("As X01, time stop fills at entry + MaxBarsInTrade + 1", {"time_stop_fill_offset": MAX_BARS + 1}),
    "X06": ("As X01, time stop fills at entry + MaxBarsInTrade - 1", {"time_stop_fill_offset": MAX_BARS - 1}),
    "X07": ("As X01, window exit submitted at first outside bar, inclusive end", {"window_inclusive": True}),
    "X08": ("As X01, window exit fills on first outside bar", {"window_exit": "fill outside"}),
    "X09": ("As X01, stop first within bar", {"first_extreme": "low"}),
    "X10": ("As X01, target first within bar", {"first_extreme": "high"}),
    "X11": ("As X01, far extreme first within bar", {"first_extreme": "far"}),
    "X12": ("As X01, up candle visits low first and down candle visits high first", {"first_extreme": "candle"}),
    "X13": ("As X01, bracket before pending market exits", {"market_priority": False}),
    "X14": ("As X01, no target gap improvement", {"limit_improvement": False}),
    "X15": ("As X01, stop gap fills at stop", {"stop_gap_open": False}),
    "X16": ("As X01, time stop takes priority over window flatten on the same close", {"window_priority": False}),
    "X00": ("Preliminary X01 run with provisional WindowEnd label", {"window_label": "WindowEnd"}),
}
# Keep the first pass when the WinExit spelling had not yet been applied.
for prior_id in (f"X{number:02}" for number in range(2, 16)):
    reading, changes = EXIT_READINGS[prior_id]
    EXIT_READINGS[prior_id + "P"] = (reading + ", with the provisional WindowEnd label",
                                      dict(changes, window_label="WindowEnd"))

EXCURSION_READINGS = {
    "M01": "Before exit bar plus execution endpoints",
    "M02": "Before exit bar plus execution endpoints and exit-bar open",
    "M03": "Include entire exit bar plus execution endpoints",
}


def bracket(bar, stop, target, settings):
    if bar.open <= stop:
        return "Stop loss", bar.open if settings.stop_gap_open else stop
    if bar.open > target or (settings.target_touch and bar.open == target):
        return "Profit target", bar.open if settings.limit_improvement else target
    stopped = bar.low <= stop
    targeted = bar.high > target or (settings.target_touch and bar.high == target)
    if stopped and targeted:
        if settings.first_extreme == "near":
            stop_first = bar.open - bar.low <= bar.high - bar.open
        elif settings.first_extreme == "far":
            stop_first = bar.open - bar.low >= bar.high - bar.open
        elif settings.first_extreme == "candle":
            stop_first = bar.close >= bar.open
        else:
            stop_first = settings.first_extreme == "low"
        return ("Stop loss", stop) if stop_first else ("Profit target", target)
    if stopped:
        return "Stop loss", stop
    if targeted:
        return "Profit target", target
    return None


def exit_for(run, entry, entry_price, settings=DEFAULT_EXIT):
    bars = run.bars
    base = entry_price if settings.base == "fill" else bars[entry - 1].close
    pending = None
    for i in range(entry, run.end + 1):
        bar = bars[i]
        outside = not in_window(bar.time, run.window, settings.window_inclusive)
        if settings.window_exit == "fill outside" and outside:
            pending = settings.window_label
        if pending and settings.market_priority:
            return i, pending, bar.open
        if i > entry or settings.brackets_from_fill_bar:
            hit = bracket(bar, base - STOP, base + TARGET, settings)
            if hit:
                return i, *hit
        if pending:
            return i, pending, bar.open
        if i in run.sessions:
            return i, "Exit on session close", bar.close
        timed_out = i - entry + 1 >= settings.time_stop_fill_offset
        if outside and (settings.window_priority or not timed_out):
            pending = settings.window_label
        elif timed_out:
            pending = "TimeStop"
    return None


def excursion(run, entry, exit_, entry_price, exit_price, reading="M01"):
    lows = [entry_price, exit_price]
    highs = lows.copy()
    for bar in run.bars[entry:exit_]:
        lows.append(bar.low)
        highs.append(bar.high)
    exit_bar = run.bars[exit_]
    if reading == "M02":
        lows.append(exit_bar.open)
        highs.append(exit_bar.open)
    if reading == "M03":
        lows.append(exit_bar.low)
        highs.append(exit_bar.high)
    return (entry_price - min(lows)) * DOLLARS_PER_TICK, (max(highs) - entry_price) * DOLLARS_PER_TICK


def main():
    scores = {key: {"reading": reading, "runs": {}} for key, (reading, _) in EXIT_READINGS.items()}
    scores.update({key: {"reading": reading, "runs": {}} for key, reading in EXCURSION_READINGS.items()})
    for run in read_runs():
        print(run.name, "start", run.bars[run.start].time, "signals", Counter(t.row[8] for t in run.trades))
        names = Counter(t.exit_name for t in run.trades)
        print("  exits", names, "entry-open offsets", Counter(t.entry_price - run.bars[t.entry].open for t in run.trades))
        print("  TimeStop offsets", Counter(t.exit - t.entry for t in run.trades if t.exit_name == "TimeStop"))
        for name in names.keys() - {"Stop loss", "Profit target", "TimeStop"}:
            print(" ", name, [(t.number, t.row[7], run.bars[t.exit - 1].time, t.exit_price - run.bars[t.exit].open)
                            for t in run.trades if t.exit_name == name])
        for key, (_, changes) in EXIT_READINGS.items():
            settings = replace(DEFAULT_EXIT, **changes)
            misses = []
            for t in run.trades:
                actual = t.exit, t.exit_name, t.exit_price
                predicted = exit_for(run, t.entry, t.entry_price, settings)
                if actual != predicted:
                    misses.append((t.number, actual, predicted))
            scores[key]["runs"][run.name] = {"exact": len(run.trades) - len(misses), "total": len(run.trades)}
            if key == "X01":
                print("  X01 mismatches (row, expected [bar, label, ticks], predicted)", misses)
        for key in EXCURSION_READINGS:
            misses = [t.number for t in run.trades if
                      t.excursion != excursion(run, t.entry, t.exit, t.entry_price, t.exit_price, key)]
            scores[key]["runs"][run.name] = {"exact": len(run.trades) - len(misses), "total": len(run.trades)}
            if key == "M02":
                print("  M02 excursion mismatches", misses)
    (HERE / "exit_scores.json").write_text(json.dumps(scores, indent=2) + "\n")


if __name__ == "__main__":
    main()
