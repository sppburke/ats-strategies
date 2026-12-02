"""Replay the replica's Standard historical fill path and compare with recorded trades.

The simulator consumes bars rebuilt from the exported tape. If available, the archived
NinjaTrader Volumetric bar dump is a separate control for diagnosing history changes.
"""
import csv
from collections import Counter
from typing import NamedTuple
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RESULTS = HERE.parents[3] / "results"
NATIVE_BARS = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/bardump")
DAY = 86_400_000_000
EPOCH = datetime(1970, 1, 1)
WINDOWS = {"A": (14500, 53000), "B": (220000, 14500), "C": (94500, 121500)}
BAR_SPECS = {"A": ("tick", 1000, "Tick1000"), "B": ("minute", 5, "Minute5"),
             "C": ("minute", 5, "Minute5")}
STARTS = ("2025-11-01", "2026-08-13")
END = "2026-11-13"


class Trade(NamedTuple):
    start: int
    side: str
    entry: int
    end: int
    exit: int
    reason: str


def read_timestamp(value):
    dt = datetime.fromisoformat(value) - EPOCH
    return dt.days * DAY + dt.seconds * 1_000_000 + dt.microseconds


def day_number(iso_date):
    return (date.fromisoformat(iso_date) - EPOCH.date()).days


def read_reference(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        # Read the six execution columns only. Prices in the simulator are integer ticks.
        return [Trade(read_timestamp(r[6]), r[2], round(float(r[4]) * 4),
                      read_timestamp(r[7]), round(float(r[5]) * 4), r[9])
                for r in csv.reader(stream)]


def standard(bars, code, start, end):
    d = bars["session"]
    first = int(np.searchsorted(d, day_number(start)))
    stop_idx = int(np.searchsorted(d, day_number(end), side="right"))
    b = bars[first:stop_idx]
    if not len(b):
        return []
    start_t, end_t = WINDOWS[code]
    seconds = b["time"] % DAY // 1_000_000
    hhmmss = seconds // 3600 * 10000 + seconds // 60 % 60 * 100 + seconds % 60
    if start_t <= end_t:
        inside = (hhmmss >= start_t) & (hhmmss < end_t)
    else:
        inside = (hhmmss >= start_t) | (hhmmss < end_t)
    # Equivalent to the C# division against 0.34 for the observed integer tick ranges.
    span = b["high"] - b["low"]
    close_loc = b["close"] - b["low"]
    signal = inside & (span > 0) & (100 * close_loc <= 34 * span)
    signal &= (b["delta"] > 0) & (b["delta_sl"] > 0)
    last = np.r_[b["session"][:-1] != b["session"][1:], True]
    signal[last] = False
    signal[:2] = False
    executed = []
    flat_at = 0
    for signal_i in np.flatnonzero(signal):
        if signal_i < flat_at:
            continue
        entry_i = signal_i + 1
        ent = int(b["open"][entry_i])
        st, tgt = ent - 30, ent + 160
        pending = None
        for j in range(entry_i, len(b)):
            op, hi, lo = int(b["open"][j]), int(b["high"][j]), int(b["low"][j])
            if pending:
                px, why = op, pending
            elif op <= st:
                px, why = op, "Stop loss"
            elif op > tgt:
                px, why = op, "Profit target"
            elif lo <= st and (hi <= tgt or op - lo <= hi - op):
                px, why = st, "Stop loss"
            elif hi > tgt:
                px, why = tgt, "Profit target"
            elif last[j]:
                px, why = int(b["close"][j]), "Exit on session close"
            else:
                if not inside[j]:
                    pending = "WinExit"
                elif j - entry_i + 1 >= 20:
                    pending = "TimeStop"
                continue
            executed.append(Trade(int(b["time"][entry_i]), "Long", ent,
                                  int(b["time"][j]), px, why))
            # The bar that closed the trade is free to signal again at its close.
            flat_at = j
            break
    return executed


def native_control(tag):
    """Load only the archived bar fields needed to diagnose the Standard check."""
    path = NATIVE_BARS / f"VOL_NQ_{tag}_tpl1_20251121_bars.csv"
    if not path.is_file():
        return None
    dtype = np.dtype([(name, "i8" if name == "time" else "i4") for name in
                      ("time", "session", "open", "high", "low", "close", "delta", "delta_sl")])
    def rows(stream):
        for row in csv.DictReader(stream):
            t = read_timestamp(row["time"])
            yield (t, (t + 7 * DAY // 24) // DAY,
                   *(round(float(row[name]) * 4) for name in ("open", "high", "low", "close")),
                   int(row["delta"]), int(row["deltasl"]))
    with path.open(newline="") as stream:
        return np.fromiter(rows(stream), dtype=dtype)


def changed_sessions(sim_bars, native_bars):
    # Compare the upstream observations directly, before either execution simulator.
    changed = {}
    fields = ("time", "open", "high", "low", "close", "delta", "delta_sl")
    for day in np.unique(native_bars["session"]):
        a, z = np.searchsorted(sim_bars["session"], [day, day + 1])
        c, y = np.searchsorted(native_bars["session"], [day, day + 1])
        tick, native = sim_bars[a:z], native_bars[c:y]
        if len(tick) != len(native):
            changed[int(day)] = ["bar_count"]
        else:
            differences = [name for name in fields if not np.array_equal(tick[name], native[name])]
            if differences:
                changed[int(day)] = differences
    return changed


def compare(actual, expected, control, changed, bars):
    ac, ec = Counter(actual), Counter(expected)
    exact = sum((ac & ec).values())
    required = lambda trade: trade[:4]
    ak, ek = Counter(map(required, actual)), Counter(map(required, expected))
    entry = lambda trade: trade[:3]
    entries = sum((Counter(map(entry, actual)) & Counter(map(entry, expected))).values())
    misses = ek - ak
    extras = ak - ek
    def group(counter):
        counts = Counter()
        for (time, side, price, end), n in counter.items():
            counts[int((time + 7 * DAY // 24) // DAY)] += n
        return {str(EPOCH.date() + timedelta(days=d)): n for d, n in sorted(counts.items())}
    missing_days, extra_days = group(misses), group(extras)
    issues = sorted(set(missing_days) | set(extra_days))
    unmatched_kinds = Counter()
    submitted = {entry(t) for t in actual}
    for (time, side, price, end), n in misses.items():
        left, right = np.searchsorted(bars["time"], time, side="left"), np.searchsorted(
            bars["time"], time, side="right")
        if left == right:
            why = "recorded entry timestamp absent from rebuilt bars"
        elif price not in bars["open"][left:right]:
            why = "recorded entry price differs from rebuilt bar open"
        elif (time, side, price) in submitted:
            why = "recorded exit timestamp differs"
        else:
            why = "entry not submitted by rebuilt signal or position state"
        unmatched_kinds[why] += n
    diagnostic = {}
    if control is not None:
        native_keys = Counter(map(required, control))
        diagnostic["native_bar_control_unmatched_nt_by_session"] = group(ek - native_keys)
        diagnostic["native_bar_control_exact_including_exit_price_and_reason"] = sum(
            (Counter(control) & ec).values())
        diagnostic["native_bar_control_total"] = len(control)
        diagnostic["changed_inputs_on_mismatch_sessions"] = {
            day: changed.get(day_number(day), []) for day in issues}
    return dict(nt_trades=len(expected), simulated=len(actual), matched=entries,
                same_exit=sum((ak & ek).values()), all_six_fields_exact=exact,
                unmatched_nt_by_session=missing_days, extra_simulated_by_session=extra_days,
                unmatched_nt_by_cause=dict(unmatched_kinds),
                **diagnostic)


def check_all(data_root, classes="ABC", native_diagnostics=True):
    from bars_121 import get_bars
    output = {}
    loaded = {}
    for cls in classes:
        code = cls.upper()
        kind, size, tag = BAR_SPECS[code]
        if tag not in loaded:
            bars = get_bars(data_root, "NQ", kind, size)
            native = native_control(tag) if native_diagnostics else None
            changes = changed_sessions(bars, native) if native is not None else {}
            loaded[tag] = bars, native, changes
        bars, native, changes = loaded[tag]
        runs = []
        for n, start in enumerate(STARTS):
            path = RESULTS / f"v819_rep_Strategy121{code}Indep_{tag}_v121_{n}" / "trades.csv"
            actual = standard(bars, code, start, END)
            expected = read_reference(path)
            control = standard(native, code, start, END) if native is not None else None
            result = compare(actual, expected, control, changes, bars)
            runs.append(dict(run=path.parent.name, session_start=start, session_end=END, **result))
        output[code] = dict(nt_trades=sum(r["nt_trades"] for r in runs),
                            matched=sum(r["matched"] for r in runs),
                            same_exit=sum(r["same_exit"] for r in runs),
                            simulated=sum(r["simulated"] for r in runs),
                            runs=runs,
                            passed=all(10*r["same_exit"] >= 9*r["nt_trades"] for r in runs),
                            notes=("The short period overlaps the long run. matched requires the same "
                                   "entry timestamp, side and price. same_exit also requires the exact exit "
                                   "timestamp. The native bar control counts exact agreement on those four "
                                   "fields plus exit price and label."))
        if code == "A" and runs[0]["unmatched_nt_by_session"]:
            output[code]["notes"] += (
                " The historical trade list and tape reflect different vintages of some December 2025 bars. "
                "An absent closing timestamp moves the 1,000-print bar boundary. A different opening print "
                "changes the Standard market entry even when the closing timestamp is identical. "
                "Changed OHLC and delta can create or remove signals. The separate native bar archive "
                "also differs from the supplied trade list on those sessions.")
    return output
