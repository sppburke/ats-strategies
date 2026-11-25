"""Characterize all three complete headerless trade exports and visible settings."""

from collections import Counter
from statistics import median

from inputs import DOLLARS_PER_TICK, ORACLES, SESSION_CLOSE, load_trades, session_date, visible_meta


def distribution(values):
    return dict(sorted(Counter(values).items()))


def describe(trades):
    sessions = Counter(session_date(t.entry) for t in trades)
    dates = Counter(t.entry.date() for t in trades)
    hold = [(t.exit - t.entry).total_seconds() for t in trades]
    gap = [(b.entry - a.exit).total_seconds() for a, b in zip(trades, trades[1:])]
    print(f"rows={len(trades)}, entry first={trades[0].entry}, last={trades[-1].entry}, "
          f"net before costs=${sum(t.pnl for t in trades):,.2f}")
    print("instrument", distribution(t.instrument for t in trades),
          "quantity", distribution(t.qty for t in trades),
          "entry names", distribution(t.signal for t in trades))
    print("exits", distribution(t.exit_name for t in trades))
    print("P&L consistent with signed NQ $5/tick and trade quantity",
          sum(t.pnl == (t.exit_price - t.entry_price) * t.side * t.qty * DOLLARS_PER_TICK for t in trades))
    for name in sorted(set(t.exit_name for t in trades)):
        ticks = Counter((t.exit_price - t.entry_price) * t.side for t in trades if t.exit_name == name)
        print(f"  {name}, signed ticks, mode counts {ticks.most_common(6)}, range {min(ticks)} to {max(ticks)}")
    print("entries by platform hour (0 to 23)", [sum(t.entry.hour == h for t in trades) for h in range(24)])
    print("entries by platform weekday", distribution(t.entry.strftime("%A") for t in trades))
    print("entries by CME session weekday", distribution(session_date(t.entry).strftime("%A") for t in trades))
    print("entries outside original 02:00–15:00 clock window",
          sum(not 2 <= t.entry.hour < 15 for t in trades))
    print("active calendar dates", len(dates), "trade-count distribution", distribution(dates.values()))
    print("active CME sessions", len(sessions), "trade-count distribution", distribution(sessions.values()))
    print("hold seconds min/median/max", (min(hold), median(hold), max(hold)),
          "same-stamp exits", hold.count(0))
    print("next entry gap seconds min/median/max", (min(gap), median(gap), max(gap)),
          "same-stamp next entries", gap.count(0), "overlaps", sum(g < 0 for g in gap))
    print("same-stamp next entries by previous exit and next side relative to it",
          distribution((a.exit_name, a.side == b.side) for a, b in zip(trades, trades[1:]) if a.exit == b.entry))
    print("session close exit clock stamps",
          distribution(str(t.exit.time()) for t in trades if t.exit_name == SESSION_CLOSE))


def main():
    for name, (directory, _, _, _) in ORACLES.items():
        print(f"\n=== {name} ===")
        for field, value in visible_meta(directory).items():
            print(f"{field} = {value!r}")
        trades = load_trades(directory)
        assert [t.number for t in trades] == list(range(len(trades)))
        assert all(a.entry <= b.entry for a, b in zip(trades, trades[1:]))
        describe(trades)


if __name__ == "__main__":
    main()
