#!/usr/bin/env python3
"""Census of native versus keyed trades and the exact bars around each discrepancy."""

import csv
import json
from collections import Counter, defaultdict
from datetime import timedelta

from replay import (ADX_THRESHOLD, HERE, NATIVE, ORACLE_DIRS, ORACLES, RUNS, START_DATES, Stats,
                    Feed, agreement, baseline, load_bars, load_trades, score, session_date,
                    sign)


def fill_slot(trade):
    return trade.entry.strftime("%H:%M")


def outcome(trade):
    return {0: "flat", 1: "win", -1: "loss"}[sign(trade.pnl)]


def weekday(trade):
    return trade.entry.strftime("%a")


def session_summary(bars):
    spans = {}
    for bar in bars:
        session = session_date(bar.stamp)
        spans.setdefault(session, [bar.stamp, bar.stamp])[1] = bar.stamp
    dates = sorted(spans)
    dates_prev = dict(zip(dates[1:], dates))
    # Every weekday gets its usual native ending stamp. Shorter sessions are
    # observed from the dump itself, including historical template changes
    # handled separately per year.
    usual = defaultdict(Counter)
    for day, (_first, last) in spans.items():
        usual[day.year, day.weekday()][last.time()] += 1
    typical_end = {k: times.most_common(1)[0][0] for k, times in usual.items()}
    short = {d for d, (_first, last) in spans.items()
             if last.time() < typical_end[d.year, d.weekday()]}
    return spans, dates_prev, short


def pocket(trades, get_value):
    return dict(sorted(Counter(get_value(t) for t in trades).items()))


def last_outcomes(trades, reference):
    previous = {}
    ref_index = 0
    recent = None
    for trade in sorted(trades, key=lambda t: t.entry):
        while ref_index < len(reference) and reference[ref_index].exit < trade.entry:
            recent = reference[ref_index]
            ref_index += 1
        previous[trade.identity] = outcome(recent) if recent else "none"
    return previous


def describe(trades, oracle, native, sessions):
    spans, prior, shortened = sessions
    oracle_by_day = {session_date(t.entry): t for t in oracle}
    native_by_day = {session_date(t.entry): t for t in native}

    def prev_result(trade, by_day):
        previous_trade = by_day.get(prior.get(session_date(trade.entry)))
        return outcome(previous_trade) if previous_trade else "no trade"

    def gap(trade):
        day = session_date(trade.entry)
        if day not in prior:
            return "first session in dump"
        elapsed = (day - prior[day]).days
        return f"{elapsed} calendar day(s)"

    oracle_last = last_outcomes(trades, oracle)
    native_last = last_outcomes(trades, native)
    return {
        "count": len(trades),
        "side": pocket(trades, lambda t: "Long" if t.side > 0 else "Short"),
        "fill_slot": pocket(trades, fill_slot),
        "weekday_CT": pocket(trades, weekday),
        "year_CT": pocket(trades, lambda t: t.entry.year),
        "prior_session_date_gap": pocket(trades, gap),
        "shortened_session_trade_dates": [
            str(session_date(t.entry)) for t in trades if session_date(t.entry) in shortened
        ],
        "after_shortened_session_trade_dates": [
            str(session_date(t.entry)) for t in trades if prior.get(session_date(t.entry)) in shortened
        ],
        "start_bar": pocket(trades, lambda t: spans[session_date(t.entry)][0].strftime("%H:%M")),
        "previous_session_keyed_outcome": pocket(trades, lambda t: prev_result(t, oracle_by_day)),
        "previous_session_native_outcome": pocket(trades, lambda t: prev_result(t, native_by_day)),
        "last_completed_keyed_outcome": pocket(trades, lambda t: oracle_last[t.identity]),
        "last_completed_native_outcome": pocket(trades, lambda t: native_last[t.identity]),
    }


def trade_fields(trade):
    return [trade.idx, trade.instrument, "Long" if trade.side > 0 else "Short",
            *trade[3:]]


def write_run(feed, run_name, oracle, native, sessions):
    keyed = {t.identity: t for t in oracle}
    candidate = {t.identity: t for t in native}
    extras = [t for t in native if t.identity not in keyed]
    misses = [t for t in oracle if t.identity not in candidate]
    assert all(keyed[k].comparable == candidate[k].comparable
               for k in keyed.keys() & candidate.keys())

    qualified = {(feed.bars[s.submission + 1].stamp, s.side): s
                 for s in feed.signals if baseline(feed, s)}
    assert all(t.identity in qualified for t in oracle + native)

    def ledger_row(source, status, trade):
        e = feed.index[trade.entry]
        setup, signal, fill = feed.bars[e - 2:e + 1]
        row = feed.stats[e - 2]
        return [source, status, *trade_fields(trade), session_date(trade.entry),
                e - 2, setup.stamp, e - 1, signal.stamp, e, fill.open,
                *[round(getattr(row, name), 6)
                  for name in ("force", "force_slope", "macd", "macd_slope", "adx", "move")]]

    with (HERE / f"{run_name}_ledger.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("source", "status", *native[0]._fields, "CME_trade_date", "setup_bar",
                         "setup_close_CT", "submission_bar", "submission_close_CT", "fill_bar",
                         "fill_bar_open", "setup_force", "setup_force_slope", "setup_macd",
                         "setup_macd_slope", "setup_adx", "setup_close_change"))
        records = [("keyed", "shared" if t.identity in candidate else "missing", t)
                   for t in oracle]
        records += [("native_candidate", "extra", t) for t in extras]
        writer.writerows(ledger_row(*record)
                         for record in sorted(records, key=lambda record: record[2].entry))

    assert all(feed.bars[feed.index[t.entry]].open == t.entry_price
               and feed.bars[feed.index[t.exit]].open == t.exit_price for t in oracle + native)

    collision_pairs = []
    for missing in misses:
        prior = [t for t in extras if t.entry == missing.entry - timedelta(minutes=5)
                 and t.side == missing.side and t.exit > missing.entry]
        assert len(prior) == 1
        t = prior[0]
        collision_pairs.append({
            "keyed_row": missing.idx, "keyed_entry_CT": str(missing.entry),
            "candidate_row": t.idx, "candidate_entry_CT": str(t.entry),
            "side": "Long" if t.side > 0 else "Short", "shared_exit_CT": str(t.exit),
            "shared_exit_price": t.exit_price,
            "both_entry_setups_qualify": True,
        })
        assert (t.exit, t.exit_price, t.exit_name) == (
            missing.exit, missing.exit_price, missing.exit_name)

    # The first mismatch is between entry identities, before comparing payloads.
    first = min(extras + misses, key=lambda t: t.entry)
    following = next((t for t in oracle if t.entry > first.entry), None)
    first_index = feed.index[first.entry]
    exit_index = feed.index[first.exit]
    with (HERE / f"{run_name}_first_divergence_bars.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(("bar", "role", *feed.bars[0]._fields, *Stats._fields))
        roles = {first_index - 3: "setup reference", first_index - 2: "setup",
                 first_index - 1: "entry submitted", first_index: "entry filled",
                 exit_index: "exit filled"}
        roles[exit_index - 1] = (roles.get(exit_index - 1, "") + " / exit submitted").strip(" /")
        for i in range(first_index - 3, exit_index + 1):
            writer.writerow((i, roles.get(i, ""), *feed.bars[i], *feed.stats[i]))

    print(f"{run_name} {score(native, oracle)}")
    print(f"  First extra: native row {first.idx}, {first.entry}, {first.entry_name}, "
          f"{first.entry_price:.2f}; exit {first.exit}, {first.exit_price:.2f}")
    print(f"  Next keyed: {following.entry if following else None}")
    print("  Trade collisions:", collision_pairs)
    return {
        "native_vs_oracle": score(native, oracle),
        "matched_rows_before_first_divergence": sum(t.entry < first.entry for t in oracle),
        "max_candidate_deals_per_CME_session": max(pocket(native, lambda t: str(session_date(t.entry))).values()),
        "max_keyed_deals_per_CME_session": max(pocket(oracle, lambda t: str(session_date(t.entry))).values()),
        "all_qualifying_signals": len(qualified),
        "oracle": describe(oracle, oracle, native, sessions),
        "extras": describe(extras, oracle, native, sessions),
        "collisions": collision_pairs,
    }


def main():
    bars = load_bars()
    sessions = session_summary(bars)
    output = {}
    for run_name, ref_name, start in zip(RUNS, ORACLE_DIRS, START_DATES):
        oracle = load_trades(ORACLES / ref_name / "trades.csv")
        native = load_trades(NATIVE / run_name / "trades.csv")
        output[run_name] = write_run(Feed(bars, start), run_name, oracle, native, sessions)
    with (HERE / "clusters.json").open("w") as handle:
        json.dump(output, handle, indent=2)
        handle.write("\n")


if __name__ == "__main__":
    main()
