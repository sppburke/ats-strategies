#!/usr/bin/env python3
"""Print OHLC and signal evidence for each native divergence and target collision."""
from bisect import bisect_left

from replay import (AUDITS, NATIVE, ORACLES, READINGS, RUNS, Bars, bracket, csv_rows,
                    differences, modeled, panel, replay, rounded_distance, stamp_number, timestamp)


def bar_index(bars, stamp):
    i = bisect_left(bars.time, stamp)
    assert bars.time[i] == stamp
    return i


def show_bar(bars, i):
    print(f"  bar {i:>7} {timestamp(bars.time[i])} "
          f"O={bars.open[i]:.2f} H={bars.high[i]:.2f} "
          f"L={bars.low[i]:.2f} C={bars.close[i]:.2f} "
          f"ATR={bars.atr[i]:.6f} net={bars.drift[i]:.2f} activity={bars.activity[i]:.6f}"
          + (" session last" if i in bars.last else ""))


def levels(bars, p, key, row, stop_floor):
    stamp, side = key
    i = bar_index(bars, stamp)
    sign = 1 if side == "Long" else -1
    atr = bars.atr[i - 1]
    entry = row[0]
    stop = entry - sign * rounded_distance(atr, float(p["StopAtrMult"]), stop_floor)
    target = entry + sign * rounded_distance(atr, float(p["TargetAtrMult"]), "tick")
    return stop, target


def show_native_differences(bars, p, native, oracle):
    for diff in differences(native, oracle, excursion=True):
        stamp = stamp_number(diff["entry"])
        key = stamp, diff["side"]
        i = bar_index(bars, stamp)
        print(f"entry {timestamp(stamp)} {diff['side']}")
        print("  native ", diff["actual"])
        print("  oracle ", diff["reference"])
        old_stop, target = levels(bars, p, key, diff["actual"] or diff["reference"], "tick")
        new_stop, _ = levels(bars, p, key, diff["actual"] or diff["reference"], "point")
        print(f"  signal ATR={bars.atr[i - 1]:.6f} old stop={old_stop} "
              f"point-floor stop={new_stop} target={target}")
        observed = {row[2] for row in (diff["actual"], diff["reference"]) if row}
        for j in range(i - 1, bar_index(bars, max(observed)) + 1):
            show_bar(bars, j)
    thanksgiving = 20191128
    print("Thanksgiving final bar:", timestamp(bars.time[bars.by_date[thanksgiving][-1]]))


def show_collisions(bars, p, oracle):
    selected = next(r for r in READINGS if "retry blocked at marketable next open" in r.name)
    _, events = replay(bars, p, selected)
    for time, description, slots in events:
        stamp = stamp_number(time)
        i = bar_index(bars, stamp)
        print(f"{time} {description}, slots used {slots}")
        if description == "target competes with flow exit":
            key, trade = next((key, row) for key, row in oracle.items() if row[2] == stamp)
            stop, target = levels(bars, p, key, trade, "point")
            side = 1 if key[1] == "Long" else -1
            prior_trades = [row for (e, _), row in oracle.items()
                            if e // 10000 == stamp // 10000 and row[2] <= stamp]
            print(f"  prior trade {timestamp(key[0])} {key[1]} at {trade[0]}, "
                  f"exits at {trade[1]}, stop={stop} target={target}")
            print(f"  ordinary bracket first hit {bracket(bars, i, side, stop, target)}, "
                  f"fills today={len(prior_trades)}, realized={sum(t[5] for t in prior_trades):g}")
            for j in range(i - 1, i + 2):
                show_bar(bars, j)
        else:
            show_bar(bars, i)
            show_bar(bars, i + 1)


def main():
    first_panel = panel(ORACLES[0])
    bars = Bars(int(first_panel["Window"]), int(first_panel["StartTime"]) // 100)
    print("Trade fields: entry price, exit price, exit stamp, entry name, exit name, "
          "P&L, MAE, MFE, points. Timestamps are Central.")
    for run, oracle in zip(RUNS[:2], ORACLES[:2]):
        candidate = modeled(csv_rows(NATIVE / run / "trades.csv"))
        expected = modeled(csv_rows(AUDITS / oracle / "trades.csv"))
        p = panel(oracle)
        print("\n", run, sep="")
        show_native_differences(bars, p, candidate, expected)
        print("Target competition:")
        show_collisions(bars, p, expected)


if __name__ == "__main__":
    main()
