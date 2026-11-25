#!/usr/bin/env python3
"""Grade fixed entry readings against both audit exports."""

import csv
from collections import Counter
from datetime import datetime, timedelta

from replay import (ADX_THRESHOLD, HERE, NATIVE, ORACLE_DIRS, ORACLES, RUNS, START_DATES,
                    FORCE_PERIOD, MACD_SLOW, BARS_REQUIRED, Entry, Feed, agreement, baseline, load_bars, load_trades, position, score,
                    inside, session_date, window_date)
from volume_readings import readings as volume_readings


def previous_trade_outcome(selected):
    return lambda stamp, trades, signal: not trades or selected(trades[-1].pnl)


def previous_session_outcome(feeds, selected):
    dates = sorted({session_date(bar.stamp) for bar in feeds.bars})
    prior = dict(zip(dates[1:], dates))

    def allows(stamp, trades, signal):
        return (not trades or session_date(trades[-1].entry) != prior.get(session_date(stamp))
                or selected(trades[-1].pnl))

    return allows


def one_per(date_of):
    return lambda stamp, trades, signal: not trades or date_of(trades[-1].entry) != date_of(stamp)


def threshold_above(feed, signal):
    return feed.stats[signal.submission].adx >= ADX_THRESHOLD


def delta_delta(feed, signal, lag, measure, nonstrict):
    i = signal.submission - lag
    value = getattr(feed.stats[i], measure)
    return (signal.side * value <= 0) if nonstrict else (signal.side * value < 0)


def volume_change(feed, signal, lag, grows):
    i = signal.submission - lag
    change = feed.bars[i].volume - feed.bars[i - 1].volume
    return change > 0 if grows else change < 0


def comparisons(feed, signal, lag):
    i, side = signal.submission - lag, signal.side
    current, prior = feed.stats[i], feed.stats[i - 1]
    bar, previous = feed.bars[i], feed.bars[i - 1]
    high_break = bar.high > previous.high if side == 1 else bar.low < previous.low
    close_break = bar.close > previous.high if side == 1 else bar.close < previous.low
    opposite_break = bar.low < previous.low if side == 1 else bar.high > previous.high
    return {
        "ADX rising": current.adx > prior.adx,
        "ADX rising vs two bars earlier": current.adx > feed.stats[i - 2].adx,
        "ADX crosses above panel floor": current.adx >= ADX_THRESHOLD > prior.adx,
        "DI agrees": side * current.di_diff > 0,
        "DI strengthens": side * (current.di_diff - prior.di_diff) > 0,
        "MACD line above/below signal": side * current.hist > 0,
        "MACD histogram strengthens": side * current.hist_slope > 0,
        "MACD line slope agrees": side * current.macd_slope > 0,
        "MACD line slope opposes": side * current.macd_slope < 0,
        "Force slope agrees": side * current.force_slope > 0,
        "Force slope opposes": side * current.force_slope < 0,
        "Force slope accelerates": side * (current.force_slope - prior.force_slope) > 0,
        "MACD slope accelerates": side * (current.macd_slope - prior.macd_slope) > 0,
        "Force level agrees": side * current.force > 0,
        "Force level opposes": side * current.force < 0,
        "new Force agreement": side * current.force_slope > 0 >= side * prior.force_slope,
        "new MACD agreement": side * current.macd_slope > 0 >= side * prior.macd_slope,
        "price movement agrees": side * current.move > 0,
        "candle body agrees": side * current.body > 0,
        "range close location agrees": side * current.location > 0,
        "opens through previous close": side * (bar.open - previous.close) > 0,
        "opens against previous close": side * (bar.open - previous.close) < 0,
        "range extends with side": high_break,
        "range extends against side": opposite_break,
        "closes beyond previous range": close_break,
    }


def readings(feeds):
    yield "Round 1 baseline / unavailable delta bypass", baseline, None
    yield "Unavailable delta zero / strict opposite", lambda f, s: False, None
    yield "Unavailable delta zero / inclusive opposite", baseline, None
    yield "Opening slot only", lambda f, s: baseline(f, s) and s.slot == 1, None
    yield "Carry slot only", lambda f, s: baseline(f, s) and s.slot == 2, None
    yield "Both setup and submission above the ADX floor", lambda f, s: (
        baseline(f, s) and threshold_above(f, s)), None
    for lag in (0, 1, 2):
        for measure in ("body", "move", "location"):
            for nonstrict in (False, True):
                suffix = "neutral passes" if nonstrict else "strict"
                yield f"Opposite {measure}-signed volume [{lag}] / {suffix}", (
                    lambda f, s, k=lag, m=measure, n=nonstrict:
                    baseline(f, s) and delta_delta(f, s, k, m, n)), None
        for grows in (False, True):
            yield f"Volume {'increases' if grows else 'decreases'} [{lag}]", (
                lambda f, s, k=lag, g=grows: baseline(f, s) and volume_change(f, s, k, g)), None

        fixed = {s: comparisons(feeds, s, lag) for s in feeds.signals if baseline(feeds, s)}
        for name in next(iter(fixed.values())):
            yield f"{name} [{lag}]", lambda f, s, c=fixed, n=name: s in c and c[s][n], None

    for persists in (False, True):
        yield f"Setup {'persists' if persists else 'turns on'}", (
            lambda f, s, p=persists: baseline(f, s) and (
                agreement(f.stats[s.submission - 2], s.side) == p)), None

    yield "Setup and previous bar above panel ADX floor", lambda f, s: (
        baseline(f, s) and f.stats[s.submission - 2].adx >= ADX_THRESHOLD), None
    for measure, period in (("force", FORCE_PERIOD), ("macd", MACD_SLOW)):
        yield f"Recent {measure} zero crossing in panel period", (
            lambda f, s, m=measure, p=period: baseline(f, s) and any(
                s.side * getattr(f.stats[i], m) <= 0 for i in range(s.submission - 1 - p,
                                                                   s.submission - 1))), None

    for label, get_date in (("CME trade date", session_date), ("calendar date", lambda t: t.date()),
                            ("overnight window", window_date),
                            ("16:00 clock", lambda t: (t - timedelta(hours=16)).date())):
        yield f"One entry per {label}", baseline, one_per(get_date)

    for same in (True, False):
        yield f"Require {'same' if same else 'opposite'} direction as last trade", baseline, (
            lambda stamp, trades, signal, test=same: not trades or
            (trades[-1].side == signal.side) == test)

    yield "One session gap between entries", baseline, previous_session_outcome(feeds, lambda p: False)
    for label, selected in (("win", lambda p: p > 0), ("loss", lambda p: p < 0)):
        yield f"Require last trade {label}", baseline, previous_trade_outcome(selected)
        yield f"Block session immediately after {label}", baseline, previous_session_outcome(
            feeds, lambda p, test=selected: not test(p))
        yield f"Permit only {label} if there is a trade in the prior session", baseline, (
            previous_session_outcome(feeds, selected))

    for name, accepted in volume_readings(feeds):
        yield name, lambda f, s, choices=accepted: s in choices, None


def run(bars, run_dir, ref_dir, start):
    feed = Feed(bars, start)
    oracle = load_trades(ORACLES / ref_dir / "trades.csv")
    native = load_trades(NATIVE / run_dir / "trades.csv")
    baseline_trades = feed.simulate(baseline)
    native_score = score(baseline_trades, native)
    assert baseline_trades == native, native_score
    output = []
    oracle_keys = {t.identity for t in oracle}
    minute_start = datetime(2022, 12, 11, 17, 5)
    covered = [trade for trade in oracle if trade.entry >= minute_start]
    native_ids = {t.identity for t in native} & oracle_keys

    def result(name, simulated, qualified):
        exact = {t.identity for t in simulated}
        return dict(run=run_dir, reading=name, qualified=qualified,
                    exact_minute_coverage=score(simulated, covered)["exact"],
                    native_shared_entries_lost=len(native_ids - exact),
                    **score(simulated, oracle))

    for name, pick, state in readings(feed):
        simulated = feed.simulate(pick, state)
        chosen = {(bars[s.submission + 1].stamp, s.side) for s in feed.signals if pick(feed, s)}
        output.append(result(name, simulated, len(chosen & oracle_keys)))

    full_window = [Entry(i, side, 0)
                   for i in range(feed.start + BARS_REQUIRED, len(bars) - 1)
                   if i not in feed.last and inside(bars[i].stamp)
                   for side in (1, -1) if agreement(feed.stats[i - 1], side)]
    for name, state in (("without cap", None), ("CME trade date cap", one_per(session_date)),
                        ("calendar-day cap", one_per(lambda t: t.date())),
                        ("overnight-window cap", one_per(window_date))):
        simulated = feed.simulate(baseline, state, full_window)
        output.append(result(f"Whole window / {name}", simulated, len(oracle)))

    exits = {}
    for reading in ("force", "either-slope", "setup-loss"):
        forced = [position(feed, feed.index[t.entry], t.side, reading)[0] for t in oracle]
        exits[reading] = score(forced, oracle)
        output.append(result(f"Forced-entry exit / {reading}", forced, len(oracle)))
    print(f"{run_dir} baseline vs native {native_score}; forced exit {exits['force']}")
    full_retention = [r for r in output if r["exact"] == len(oracle)
                      and not r["reading"].startswith("Forced-entry")]
    for r in sorted(output, key=lambda r: (-r["exact"], r["extras"]))[:12]:
        print(f"  {r['reading']}: {r['exact']}/{r['reference']} from {r['predicted']}")
    print("  Readings preserving every oracle row:", [r["reading"] for r in full_retention])
    print("  Native exit names:", Counter(t.exit_name for t in native))
    return output


def main():
    bars = load_bars()
    output = []
    for run_dir, ref_dir, start in zip(RUNS, ORACLE_DIRS, START_DATES):
        output.extend(run(bars, run_dir, ref_dir, start))
    with (HERE / "reading_scores.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=output[0])
        writer.writeheader()
        writer.writerows(output)


if __name__ == "__main__":
    main()
