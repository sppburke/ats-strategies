"""Check replay fill readings, serialized NQ rows, and controls without bar dumps."""
import csv
import hashlib

from audit import POINTS, RUNS, SESSION, trades
from score import SELECTED, score_diff, trade_controls
from replay import load_bars, simulate, slopes


def nt_stamp(when):
    return when.isoformat(sep=" ", timespec="milliseconds")


def excursion(series, offset, trade, point_value):
    start, end = offset[trade.entry], offset[trade.exit]
    span_end = end + (trade.reason == SESSION)
    low = min(trade.price_in, trade.price_out)
    high = max(trade.price_in, trade.price_out)
    for bar in series[start:span_end]:
        low = min(low, bar.low)
        high = max(high, bar.high)
    if trade.side == 1:
        return (trade.price_in - low) * point_value, (high - trade.price_in) * point_value
    return (high - trade.price_in) * point_value, (trade.price_in - low) * point_value


def nq_export(series, history):
    offset = {b.time: i for i, b in enumerate(series)}
    for index, trade in enumerate(history):
        mae, mfe = excursion(series, offset, trade, POINTS["NQ"])
        side, signal = ("Long", "L") if trade.side == 1 else ("Short", "S")
        points = (trade.price_out - trade.price_in) * trade.side + 0.0
        pnl = trade.pnl + 0.0
        yield (
            f'{index},"NQ DEC26",{side},1,{trade.price_in:.15g},{trade.price_out:.15g},'
            f'{nt_stamp(trade.entry)},{nt_stamp(trade.exit)},"{signal}","{trade.reason}",'
            f'{pnl:.15g},0,{mae:.15g},{mfe:.15g},{points:.15g},"Backtest"\r\n'
        )


def numeric_payloads(run, series, scored, oracle):
    offset = {b.time: i for i, b in enumerate(series)}
    predicted = {trade.currency: trade for trade in scored}
    matched, mismatches = 0, []
    path = run.oracle / "trades.csv"
    with path.open(newline="") as handle:
        for row, original in zip(csv.reader(handle), oracle):
            t = predicted.get(original.currency)
            if t is None:
                continue
            matched += 1
            mae, mfe = excursion(series, offset, t, POINTS[run.market])
            points = t.side * (t.price_out - t.price_in)
            signal = "L" if t.side == 1 else "S"
            checks = (round(mae, 2) == round(float(row[12]), 2),
                      round(mfe, 2) == round(float(row[13]), 2),
                      points == float(row[14]), signal == row[8],
                      row[3] == "1", float(row[11]) == 0.0, row[15] == "Backtest")
            if not all(checks):
                mismatches.append((t.entry, checks))
    return matched, mismatches


def main():
    nq = {}
    cache = {}
    for run in RUNS:
        candidate, oracle = trades(run.native), trades(run.oracle / "trades.csv")
        series = load_bars(run, nq)
        if not series:
            controls = trade_controls(candidate, run.market)
            print(run.label, controls)
            assert run.native.read_bytes() == (run.oracle / "trades.csv").read_bytes()
            assert controls["entries_after_gross_halt"] == 0
            assert controls["gross_halt_allows_when_raw_blocks"] == 0
            assert controls["potential_collision_release"] == 0
            continue

        print(run.label)
        stamps = {b.time for b in series}
        oracle_terminal = [t for t in oracle if t.entry.date() == series[-1].time.date()]
        no_terminal_bar = any(t.entry not in stamps or t.exit not in stamps for t in oracle_terminal)
        candidate_terminal = [t for t in candidate if t.entry.date() == series[-1].time.date()]
        if no_terminal_bar:
            assert candidate_terminal == oracle_terminal
            print(" identical native/oracle trades on truncated final date", len(oracle_terminal))

        cache_id = (run.market, run.minutes, series[0].time)
        if cache_id not in cache:
            direction = slopes(series)
            cache[cache_id] = {mode: simulate(run, series, direction, *SELECTED, mode)
                               for mode in ("F0", "F1", "F2", "F3")}
        for mode, simulated in cache[cache_id].items():
            if no_terminal_bar:
                cutoff = series[-1].time.date()
                scored = [t for t in simulated if t.entry.date() < cutoff]
                comparison = [t for t in oracle if t.entry.date() < cutoff]
            else:
                scored, comparison = simulated, oracle
            result = score_diff(scored, comparison)
            print(" ", mode, result)
            if mode == "F3" and run.market == "NQ":
                blob = "".join(nq_export(series, simulated)).encode("utf-8")
                observed = (run.oracle / "trades.csv").read_bytes()
                print("  exact bytes", blob == observed, "SHA-256", hashlib.sha256(blob).hexdigest())
                assert blob == observed
            if mode == "F3":
                if run.market != "NQ":
                    matched, bad = numeric_payloads(run, series, scored, oracle)
                    print("  auxiliary payloads equivalent", matched - len(bad), "/", matched,
                          "first differing", bad[:3])
                    assert not bad
                if run.market != "NG":
                    assert result["extra"] == result["missing"] == 0


if __name__ == "__main__":
    main()
