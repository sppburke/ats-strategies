"""Summarize both oracles and characterize each row of the primary."""
from collections import Counter, defaultdict
from statistics import median
import csv

from common import (PRIMARY, SECONDARY, TICK, POINT_VALUE, OUTPUT, allowed_meta,
                    load_oracle, load_tick_bars, index_of, profit_ticks, session_date)


def describe(run):
    trades = load_oracle(run)
    allowed = allowed_meta(run)
    print(f"\n{run.name}\nAllowlisted inputs: {allowed}")
    print(f"{len(trades)} trades, net {sum(t.pnl for t in trades):g}, "
          f"{sum(t.pnl > 0 for t in trades)} winners, {sum(t.pnl < 0 for t in trades)} losers")
    for name, field in (
            ("Side", lambda t: "Long" if t.side == 1 else "Short"),
            ("Entry signal", lambda t: t.entry_name), ("Exit label", lambda t: t.exit_name),
            ("Entry Central hour", lambda t: t.et.hour), ("Exit Central hour", lambda t: t.xt.hour),
            ("Entry weekday", lambda t: t.et.strftime("%a")), ("Exit weekday", lambda t: t.xt.strftime("%a")),
            ("Quantity", lambda t: t.qty), ("Instrument", lambda t: t.instrument),
            ("Commission", lambda t: t.commission)):
        print(f"{name}: {dict(Counter(field(t) for t in trades))}")
    for clock in (lambda t: t.date(), session_date):
        per_day = Counter(clock(t.et) for t in trades)
        print(f"Trades per active {'calendar date' if clock is not session_date else 'CME session'}: "
              f"{dict(sorted(Counter(per_day.values()).items()))}")
    print("Entry stamp range:", min(t.et.time() for t in trades), max(t.et.time() for t in trades))
    print("Exit stamp range:", min(t.xt.time() for t in trades), max(t.xt.time() for t in trades))
    duration = [(t.xt - t.et).total_seconds() for t in trades]
    print(f"Holding seconds min/median/max: {min(duration)} / {median(duration)} / {max(duration)}")
    print(f"Same-stamp exits: {sum(t.et == t.xt for t in trades)}")
    print(f"P&L/point mismatches at ${POINT_VALUE}: "
          f"{sum(t.pnl != t.points * POINT_VALUE or t.points != t.side * (t.xp - t.ep) for t in trades)}")
    print("All exits in ticks distribution:", dict(sorted(Counter(
        profit_ticks(t.side, t.ep, t.xp) for t in trades).items())))
    by_day = defaultdict(list)
    for t in trades:
        by_day[t.et.date()].append(t)
    print("Multi-entry dates (trade ids, ticks, prior-exit to next-entry minutes):")
    for day, seq in by_day.items():
        if len(seq) > 1:
            print(day, [t.n for t in seq], [profit_ticks(t.side, t.ep, t.xp) for t in seq],
                  [round((b.et - a.xt).total_seconds() / 60, 3) for a, b in zip(seq, seq[1:])])
    print(f"Cross-date holds: {sum(t.et.date() != t.xt.date() for t in trades)}, "
          f"ends after 13:30: {sum(t.xt.time().isoformat() > '13:30:00' for t in trades)}")
    return trades


def main():
    trades = describe(PRIMARY)
    describe(SECONDARY)
    bars = load_tick_bars()
    idx = index_of(bars)
    print(f"\nNative tick bars: {len(bars)} ({bars[0].time} to {bars[-1].time})")
    print(f"Distinct bar stamps: {len(idx)}; ordered: "
          f"{all(a.time <= b.time for a, b in zip(bars, bars[1:]))}")
    print(f"Entry stamps mapped: {sum(t.et in idx for t in trades)}; "
          f"exit stamps mapped: {sum(t.xt in idx for t in trades)}")
    print(f"Entry fills at mapped bar open: {sum(t.ep == bars[idx[t.et]].open for t in trades)}")
    print(f"Held bars min/median/max: "
          f"{min(idx[t.xt] - idx[t.et] for t in trades)}/"
          f"{median(idx[t.xt] - idx[t.et] for t in trades)}/"
          f"{max(idx[t.xt] - idx[t.et] for t in trades)}")
    print("All primary trades are described in census_primary.csv.")
    prior_date, prior_ticks = None, 0
    with (OUTPUT / "census_primary.csv").open("w", newline="") as target:
        out = csv.writer(target)
        out.writerow(("id", "side", "qty", "signal_bar", "signal_time", "entry_bar", "entry_time",
                      "entry_name", "entry_price", "bar_open", "exit_bar", "exit_time", "exit_name",
                      "exit_price", "bars_held", "seconds_held", "pnl", "profit_ticks", "mae_usd",
                      "mfe_usd", "prior_closed_ticks_today", "signal_close", "exit_open",
                      "exit_high", "exit_low", "exit_close"))
        for trade in trades:
            entry, exit_bar = idx[trade.et], idx[trade.xt]
            signal = entry - 1
            if trade.et.date() != prior_date:
                prior_date, prior_ticks = trade.et.date(), 0
            ticks = profit_ticks(trade.side, trade.ep, trade.xp)
            out.writerow((trade.n, "Long" if trade.side == 1 else "Short", trade.qty,
                          signal, bars[signal].time, entry, trade.et, trade.entry_name,
                          trade.ep, bars[entry].open, exit_bar, trade.xt, trade.exit_name,
                          trade.xp, exit_bar - entry, (trade.xt - trade.et).total_seconds(),
                          trade.pnl, ticks, trade.mae, trade.mfe, prior_ticks, bars[signal].close,
                          *bars[exit_bar][1:]))
            prior_ticks += ticks


if __name__ == "__main__":
    main()
