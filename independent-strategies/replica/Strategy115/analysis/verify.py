#!/usr/bin/env python3
"""Verify the winning rule against consecutive oracle trades and auxiliary trade fields."""
import argparse
from collections import Counter
from datetime import datetime
from hashlib import sha256

from census import LIST, read_trades
from model import (BARS_REQUIRED, CLOSE, POINT_VALUE, REVERSE, SESSION_CLOSE, SYMBOLS, WARMUP,
                   compare, load_bars, next_entry, oracle, oracle_path, readings, simulate, stamp)

FIT_NQ = next(p for p in LIST if p.name.endswith("__NQ"))
FIT_ES = next(p for p in LIST if p.name.endswith("__ES"))
KEY_START = datetime(2025, 11, 1)
EXCURSIONS = ("held-bars", "held-bars-and-exit-open", "include-reversal-fill-bar")


def excursions(bars, by_time, trade, mode, point_value):
    first, last = by_time[trade.entry], by_time[trade.exit]
    if trade.exit_name == REVERSE and mode != "include-reversal-fill-bar":
        held = bars[first:last]
    else:
        held = bars[first:last + 1]
    prices = [trade.entry_price]
    for bar in held:
        prices.extend((bar.high, bar.low))
    if mode == "held-bars-and-exit-open" and trade.exit_name == REVERSE:
        prices.append(trade.exit_price)
    signed = [(p - trade.entry_price) * trade.side * point_value for p in prices]
    return round(-min(signed), 8), round(max(signed), 8)


def cap_ranges(rows):
    by_day = Counter()
    running = 0.0
    running_min = running_max = 0.0
    intraday_min = intraday_max = 0.0
    for r in rows:
        pnl = float(r[10])
        day = stamp(r[7]).date()
        running += pnl
        by_day[day] += pnl
        running_min = min(running_min, running)
        running_max = max(running_max, running)
        intraday_min = min(intraday_min, by_day[day])
        intraday_max = max(intraday_max, by_day[day])
    return (running_min, running_max), (intraday_min, intraday_max)


def symbol_run(symbol, bars):
    by_time = {b.time: i for i, b in enumerate(bars)}
    first = bars[WARMUP].time
    actual = [t for t in oracle(symbol) if first <= t.entry <= bars[-1].time]
    direction = readings(bars)["pfe-rise"]
    sim = [t for t in simulate(bars, direction, symbol) if first <= t.entry <= bars[-1].time]
    pairs = list(zip(actual, actual[1:]))
    predicted = [next_entry(bars, direction, by_time, a) for a, _ in pairs]
    print(f"{symbol}: consecutive next entry {sum(p == b.entry_id() for p, (_, b) in zip(predicted, pairs))}/{len(pairs)}")
    print(f"  Bar stamps at the start of the primary window: {[str(b.time) for b in bars[WARMUP:WARMUP + 4]]}")
    observed_days = {t.entry.date() for t in actual}
    bars_per_day = Counter(b.session.date() for b in bars)
    for b in bars[WARMUP:]:
        if b.last and b.time.time() == SESSION_CLOSE and b.time.date() not in observed_days:
            session = [h for h in bars if h.session == b.session]
            print(f"  Absent on {b.time.date()}: {bars_per_day[b.session.date()]} session bars;"
                  f" last stamps {[h.time.strftime('%H:%M') for h in session[-5:]]}")
    run_path = LIST[0] if symbol == "NQ" else next(p for p in LIST if p.name.endswith("__" + symbol))
    rows = { (stamp(r[6]), 1 if r[2] == "Long" else -1): r
             for r in read_trades(run_path / "trades.csv") }
    print(f"  Comparison (sim rows, signed matches, identical executions, net): {compare(sim, actual)}")
    exact = Counter()
    denominators = Counter(t.exit_name for t in actual)
    same_rows = Counter()
    mismatches = []
    for t, o in zip(sim, actual, strict=True):
        assert t.entry_id() == o.entry_id()
        row = rows[t.entry_id()]
        oracle_excursions = (round(float(row[12]), 8), round(float(row[13]), 8))
        for mode in EXCURSIONS:
            mae, mfe = excursions(bars, by_time, t, mode, POINT_VALUE[symbol])
            exact[mode, o.exit_name, "MAE"] += mae == oracle_excursions[0]
            exact[mode, o.exit_name, "MFE"] += mfe == oracle_excursions[1]
            exact[mode, o.exit_name, "both"] += (mae, mfe) == oracle_excursions
            if mode == "held-bars-and-exit-open" and (mae, mfe) != oracle_excursions:
                mismatches.append((t.entry.isoformat(), o.exit_name, (mae, mfe), oracle_excursions))
            same_rows[mode] += (t.execution() == o.execution()
                                and t.pnl == round(float(row[10]), 8)
                                and (mae, mfe) == oracle_excursions
                                and round((t.exit_price - t.entry_price) * t.side, 8) == round(float(row[14]), 8)
                                and float(row[11]) == 0)
    for mode in EXCURSIONS:
        for name in (REVERSE, CLOSE):
            print(f"  {mode}: {name} MAE/MFE/both = "
                  f"{[exact[mode, name, field] for field in ('MAE', 'MFE', 'both')]}/{denominators[name]}")
        print(f"  {mode}: all comparable numeric and execution fields {same_rows[mode]}/{len(actual)}")
    print("  Excursion discrepancies (entry, exit name, model, oracle):", mismatches)


def verify_key_window(bars):
    key_bars = [b for b in bars if b.time >= KEY_START]
    direction = readings(key_bars)["pfe-rise"]
    sim = simulate(key_bars, direction, "NQ")
    actual = oracle_path(LIST[1])
    keys = {trade.entry_id() for trade in actual}
    print("NQ shorter audit:", compare(sim, actual), "oracle rows", len(actual),
          "oracle net", sum(t.pnl for t in actual))
    print("  Document dates absent in short-window oracle:",
          sorted({t.entry.date().isoformat() for t in oracle("NQ")
                  if t.entry >= KEY_START and t.entry_id() not in keys}))
    print("  First bars and required bar:", key_bars[0].time, key_bars[BARS_REQUIRED].time)


def hash_run(path):
    return sha256((path / "trades.csv").read_bytes()).hexdigest()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("symbols", nargs="*", default=SYMBOLS, choices=SYMBOLS)
    for symbol in parser.parse_args().symbols:
        data = load_bars(symbol)
        symbol_run(symbol, data)
        if symbol == "NQ":
            verify_key_window(data)
    for a, b in ((LIST[0], FIT_NQ), (LIST[2], FIT_ES)):
        print(a.name, b.name, "byte-identical", hash_run(a) == hash_run(b), hash_run(a), hash_run(b))
    for p in LIST:
        print(p.name, "realized P&L ranges full-history, intraday:", cap_ranges(read_trades(p / "trades.csv")))
