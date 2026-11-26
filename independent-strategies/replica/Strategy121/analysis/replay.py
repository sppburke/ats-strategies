"""Generate the six full CSVs from the selected entry and exit rules."""
import csv
from hashlib import sha256
import json

from common import DOLLARS_PER_TICK, ENTRY_NAME, HERE, ORACLES, TICKS_PER_POINT, read_runs
from entry_study import SELECTED_ENTRY, conditional, entry_signals, replay, trade_key
from exit_study import excursion, exit_for


def quote(value):
    return '"' + value.replace('"', '""') + '"'


def number(value):
    return format(value, ".15g")


def export(run, executions):
    rows = []
    pnl = 0
    for index, (entry, exit_, entry_price, exit_price, label) in enumerate(executions):
        mae, mfe = excursion(run, entry, exit_, entry_price, exit_price)
        points = (exit_price - entry_price) / TICKS_PER_POINT
        profit = (exit_price - entry_price) * DOLLARS_PER_TICK
        pnl += profit

        rows.append(",".join((
            str(index), quote("NQ DEC26"), "Long", "1",
            number(entry_price / TICKS_PER_POINT), number(exit_price / TICKS_PER_POINT),
            run.bars[entry].time, run.bars[exit_].time, quote(ENTRY_NAME), quote(label),
            str(profit), "0", str(mae), str(mfe), number(points), quote("Backtest"),
        )))
    return ("".join(row + "\r\n" for row in rows)).encode("utf-8"), pnl


def main():
    scores = {}
    for run in read_runs():
        signals = entry_signals(run, SELECTED_ENTRY)
        executions = replay(run, signals, SELECTED_ENTRY)
        local, pnl = export(run, executions)
        (HERE / f"{run.name}_trades.csv").write_bytes(local)

        keyed = (ORACLES / run.name / "trades.csv").read_bytes()
        local_rows = list(csv.reader(local.decode().splitlines()))
        conditional_score, extras, missing = conditional(run, signals, SELECTED_ENTRY)
        score = {
            "keyed_trades": len(run.trades),
            "replayed_trades": len(executions),
            "conditional_entries_exact": conditional_score["next_exact"],
            "conditional_extra_signals": len(extras),
            "conditional_missing_signals": len(missing),
            "conditional_exits_exact": sum(
                (t.exit, t.exit_name, t.exit_price) == exit_for(run, t.entry, t.entry_price) for t in run.trades
            ),
            "free_executions_exact": len(set(executions) & {trade_key(t) for t in run.trades}),
            "full_rows_exact": sum(tuple(row) == t.row for row, t in zip(local_rows, run.trades)),
            "pnl_usd": pnl,
            "bytes_equal": local == keyed,
            "replay_sha256": sha256(local).hexdigest(),
            "keyed_sha256": sha256(keyed).hexdigest(),
        }
        scores[run.name] = score
        print(f"{run.name}: {len(executions)} predicted, {score['full_rows_exact']} exact rows, "
              f"PnL ${pnl:,}, byte-identical={score['bytes_equal']}, SHA-256 {score['replay_sha256']}")
        if local != keyed:
            print("  First differing row (local, keyed, signal, fill, exit):")
            for row, t in zip(local_rows, run.trades):
                if tuple(row) != t.row:
                    print(" ", row, t.row)
                    print(" ", run.bars[t.entry - 1], run.bars[t.entry], run.bars[t.exit])
                    break
    (HERE / "replay_scores.json").write_text(json.dumps(scores, indent=2) + "\n")


if __name__ == "__main__":
    main()
