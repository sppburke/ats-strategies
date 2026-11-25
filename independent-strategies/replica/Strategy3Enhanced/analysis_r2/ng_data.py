"""Test session coverage as a diagnostic for the NG anomaly, without changing the class."""
from datetime import date, timedelta

from audit import RUNS, trades
from replay import ANCHOR_HOUR, load_bars, simulate, slopes, conditional
from score import score_diff

DAY = date(2026, 1, 23)


def trading_day(bar):
    return bar.time.date() + timedelta(days=bar.time.hour >= ANCHOR_HOUR)


def main():
    run = next(run for run in RUNS if run.market == "NG")
    series = load_bars(run, {})
    actual = trades(run.oracle / "trades.csv")
    covered = [t for t in actual if t.entry.date() < series[-1].time.date()]
    native = trades(run.native)
    oracle_entries = {t.decision for t in actual}
    first = next(t.entry for t in native if t.entry.date() == DAY and t.decision not in oracle_entries)

    for name, sample in (
        ("D0", series),
        ("D1", [b for b in series if trading_day(b) != DAY]),
        ("D2", [b for b in series if b.time.date() != DAY]),
        ("D3", [b for b in series if b.time.date() != DAY or b.time < first]),
    ):
        direction = slopes(sample)
        predicted = simulate(run, sample, direction, "R8", "C10")
        before_last = [t for t in predicted if t.entry.date() < sample[-1].time.date()]
        x, m = conditional(run, sample, direction, actual, "R8", "C10")
        print(name, "conditional extra/missed", len(x), len(m))
        print(name, "complete dates", score_diff(before_last, covered))
        print(name, "conditional extras", x, "conditional misses", m)
        for b, side in zip(sample, direction):
            if b.time.date() == date(2026, 1, 26) and b.time.hour == 4:
                print("January 26 04:44 PFE", side, b)


if __name__ == "__main__":
    main()
