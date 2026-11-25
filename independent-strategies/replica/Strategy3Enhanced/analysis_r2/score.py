"""Score fixed readings with independent replay and oracle-conditioned decisions."""
from collections import Counter, defaultdict
import argparse
import json
from pathlib import Path

from audit import RUNS, STOP, REVERSAL, TICKS, difference, trades
from replay import (DAILY_LIMIT, TARGET_TICKS, conditional, load_bars, simulate, slopes, tick)

OUT = Path(__file__).resolve().parent
RISK_READINGS = [(f"R{i}", "C10") for i in range(9)]
COLLISION_READINGS = [("R6", f"C{i}") for i in range(12) if i != 10]
BASELINE = ("R0", "C0")
SELECTED = ("R8", "C10")


def score_diff(predicted, actual):
    extra, missing = difference(predicted, actual)
    return {"simulated": len(predicted), "oracle": len(actual),
            "extra": extra.total(), "missing": missing.total()}


def trade_controls(rows, market):
    starts = defaultdict(list)
    closes = defaultdict(list)
    for t in rows:
        starts[t.entry].append(t)
        closes[t.exit].append(t)
    stats = Counter({
        "same_bar_reversal_stops": 0,
        "potential_collision_release": 0,
        "entries_after_currency_gate": 0,
        "entries_after_gross_halt": 0,
        "gross_halt_disagrees_with_raw_at_close": 0,
        "gross_halt_allows_when_raw_blocks": 0,
    })
    tick_size = TICKS[market]
    day, pnl, wins, losses = None, 0.0, 0.0, 0.0
    for when in sorted(starts.keys() | closes.keys()):
        if day != when.date():
            day, pnl = when.date(), 0.0
            baseline, halt = wins + losses, False
        if round(pnl, 2) <= -DAILY_LIMIT:
            stats["entries_after_currency_gate"] += len(starts[when])
        if halt:
            stats["entries_after_gross_halt"] += len(starts[when])
        closed = closes[when]
        for item in closed:
            pnl += item.pnl
            wins += max(item.pnl, 0)
            losses += min(item.pnl, 0)
        halt |= wins + losses - baseline <= -DAILY_LIMIT
        if not halt and pnl <= -DAILY_LIMIT:
            stats["gross_halt_allows_when_raw_blocks"] += 1
        if halt != (pnl <= -DAILY_LIMIT):
            stats["gross_halt_disagrees_with_raw_at_close"] += 1
        old = next((t for t in closed if t.reason == REVERSAL), None)
        child = next((t for t in closed if t.reason == STOP and t.entry == when), None)
        if old and child and old.side != child.side:
            stats["same_bar_reversal_stops"] += 1
            advance = old.side * (tick(child.price_out, tick_size) - tick(old.price_in, tick_size))
            if advance > TARGET_TICKS:
                stats["potential_collision_release"] += 1
    return dict(stats)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rules", nargs="+", help="Limit the score to named risk/collision pairs")
    parser.add_argument("--fills", default="F3", choices=("F0", "F1", "F2", "F3"))
    parser.add_argument("--output", default="scores.json")
    parser.add_argument("--markets", nargs="+")
    parser.add_argument("--conditional-only", action="store_true")
    opts = parser.parse_args()
    rules = [tuple(rule.split("/")) for rule in opts.rules] if opts.rules else (
        [BASELINE] + RISK_READINGS + COLLISION_READINGS)
    nq = {}
    report = {}
    for run in RUNS:
        if opts.markets and run.market not in opts.markets:
            continue
        native = trades(run.native)
        oracle = trades(run.oracle / "trades.csv")
        run_report = {
            "run_dir": run.name,
            "market": run.market,
            "baseline_native": score_diff(native, oracle),
            "baseline_byte_identical": run.native.read_bytes() == (run.oracle / "trades.csv").read_bytes(),
            "native_controls": trade_controls(native, run.market),
        }
        report[run.label] = run_report
        series = load_bars(run, nq)
        if not series:
            print(run.label, "trade controls", run_report["native_controls"], flush=True)
            continue
        stamps = {b.time for b in series}
        direction = slopes(series)
        run_report["trade_stamps_missing_from_bars"] = {
            "candidate": sum(t.entry not in stamps or t.exit not in stamps for t in native),
            "oracle": sum(t.entry not in stamps or t.exit not in stamps for t in oracle),
        }
        run_report["readings"] = {}
        print(run.label, "stamps absent", run_report["trade_stamps_missing_from_bars"], flush=True)
        for risk, collision in rules:
            score = run_report["readings"][f"{risk}/{collision}"] = {}
            scores = []
            for label, rows in (("oracle", oracle), ("native", native)):
                extra, missed = conditional(run, series, direction, rows, risk, collision)
                score[f"conditional_{label}"] = {"extra": len(extra), "missed": len(missed)}
                scores.append(f"{label} {len(extra)}/{len(missed)}")
            if opts.conditional_only:
                print(f" {risk}/{collision} {' '.join(scores)}", flush=True)
                continue
            predicted = simulate(run, series, direction, risk, collision, opts.fills)
            score["replay"] = score_diff(predicted, oracle)
            if (risk, collision) in (BASELINE, SELECTED):
                covered_native = [t for t in native if t.entry.date() < series[-1].time.date()]
                covered_oracle = [t for t in oracle if t.entry.date() < series[-1].time.date()]
                covered_replay = [t for t in predicted if t.entry.date() < series[-1].time.date()]
                score["replay_through_last_complete_date"] = score_diff(covered_replay, covered_oracle)
                score["replay_vs_native_through_last_complete_date"] = score_diff(covered_replay, covered_native)
                score["replay_vs_native"] = score_diff(predicted, native)
            print(f" {risk}/{collision} {' '.join(scores)} replay "
                  f"{score['replay']['extra']}/{score['replay']['missing']}", flush=True)
    (OUT / opts.output).write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
