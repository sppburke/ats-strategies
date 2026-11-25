"""Measure strict trade rows, excursions, hashes and the rapid-reversal cases."""

import csv
import hashlib
import io
from collections import Counter

from entries import REVERSAL, RULES, entry_score, load_case, nt8_indicators, signals
from inputs import DOLLARS_PER_TICK, ORACLES, SESSION_CLOSE, TICK_SIZE
from replay import EXIT_RULES, exit_score, replay_score, simulate


FIELDS = (
    "index", "instrument", "side", "quantity", "entry price", "exit price", "entry stamp",
    "exit stamp", "entry name", "exit name", "P&L", "commission", "MAE", "MFE", "points", "mode",
)
INSTRUMENT = "NQ DEC26"
MODE = "Backtest"
MODEL = "X8"


def excursions(bars, row, model):
    side = row.position.side
    entry = row.position.entry
    entry_price = row.position.price
    move = side * (row.fill.price - entry_price)
    mae = max(-move, 0)
    mfe = max(move, 0)
    include_terminal = (model == "M2" or (model == "M3" and row.fill.name == SESSION_CLOSE)
                        or (model == "M4" and row.exit > entry))
    for bar in bars[entry:row.exit + include_terminal]:
        adverse = bar.low if side == 1 else bar.high
        favorable = bar.high if side == 1 else bar.low
        mae = max(mae, side * (entry_price - adverse))
        mfe = max(mfe, side * (favorable - entry_price))
    return mae * DOLLARS_PER_TICK, mfe * DOLLARS_PER_TICK


def stamp(value):
    return value.isoformat(sep=" ", timespec="milliseconds")


def number(value):
    return format(value, ".15g")


def export(bars, rows, model):
    output = io.StringIO(newline="")
    for i, row in enumerate(rows):
        pos = row.position
        side = "Long" if pos.side == 1 else "Short"
        mae, mfe = excursions(bars, row, model)
        points = (row.fill.price - pos.price) * pos.side * TICK_SIZE
        output.write(",".join([
            str(i), f'"{INSTRUMENT}"', side, "1", number(pos.price * TICK_SIZE),
            number(row.fill.price * TICK_SIZE), stamp(bars[pos.entry].time), stamp(bars[row.exit].time),
            f'"{side}"', f'"{row.fill.name}"', number(row.pnl), "0", number(mae), number(mfe),
            number(points), f'"{MODE}"',
        ]) + "\r\n")
    return output.getvalue().encode()


def compare_export(bars, sim, name):
    directory, _, _, _ = ORACLES[name]
    original = (directory / "trades.csv").read_bytes()
    expected = list(csv.reader(io.StringIO(original.decode())))
    print("oracle SHA-256", hashlib.sha256(original).hexdigest())
    for model in ("M1", "M2", "M3", "M4"):
        predicted = export(bars, sim, model)
        actual = list(csv.reader(io.StringIO(predicted.decode())))
        predicted_by_entry = {(row[6], row[2]): row for row in actual}
        paired = [(predicted_by_entry[(row[6], row[2])], row) for row in expected
                  if (row[6], row[2]) in predicted_by_entry]
        exact = sum(a[1:] == b[1:] for a, b in paired)
        differences = Counter(field for a, b in zip(actual, expected)
                              for field, x, y in zip(FIELDS, a, b) if x != y) if len(actual) == len(expected) else None
        paired_differences = Counter(field for a, b in paired
                                     for field, x, y in zip(FIELDS[1:], a[1:], b[1:]) if x != y)
        exact_at_same_index = sum(a == b for a, b in zip(actual, expected))
        print(f"{model}: matched by entry {exact}/{len(expected)} excluding row number; "
              f"mismatched fields {dict(paired_differences)}; exact at same index "
              f"{exact_at_same_index}/{len(expected)}; bytes identical {predicted == original}")
        if model == "M3":
            print("  simulated SHA-256", hashlib.sha256(predicted).hexdigest())
            expected_keys = {(row[6], row[2]) for row in expected}
            extra = [row for row in actual if (row[6], row[2]) not in expected_keys]
            print("  simulated-only rows", extra)
            if differences:
                print("  mismatches at same row index", dict(differences))


def reversal_cases(bars, index, trades, sig, diff, adx):
    counts = Counter()
    for t, next_trade in zip(trades, trades[1:]):
        if t.exit_name != REVERSAL or t.exit != next_trade.entry:
            continue
        counts["reversals"] += 1
        entry = index[next_trade.entry]
        if next_trade.entry == next_trade.exit:
            counts[next_trade.exit_name] += 1
            if sig[entry]:
                counts[next_trade.exit_name + " + next signal"] += 1
                observed = any(candidate.entry == bars[entry + 1].time and candidate.side == sig[entry]
                               for candidate in trades)
                print("  reversal, immediate exit, and new signal", next_trade.number, next_trade.entry,
                      next_trade.exit_name, sig[entry], "next-bar stamp", bars[entry + 1].time,
                      "present in keyed export", observed,
                      "MACD-minus-Avg [now, prior]", [round(d * TICK_SIZE, 6) for d in diff[entry - 1:entry + 1][::-1]],
                      "ADX [now, 1 ago, 2 ago]", [round(a, 6) for a in adx[entry - 2:entry + 1][::-1]])
        elif sig[entry] == -next_trade.side:
            counts["still open + opposite signal"] += 1
    print("reversal cases", dict(counts))


def main():
    for name in ("minute15", "minute5"):
        print(f"\n=== {name} ===")
        bars, index, trades = load_case(name)
        diff, adx = nt8_indicators(bars)
        sig = signals(bars, diff, adx, RULES["E1"])
        rule = EXIT_RULES[MODEL]
        conditional, misses = entry_score(bars, index, trades, sig, True, rule.reversal_gate)
        print("conditional entry", dict(conditional), "misses", misses)
        exits, _ = exit_score(bars, index, trades, sig, rule, warmup=0)
        print(f"exit model over whole window {exits['exact']}/{exits['n']}")
        sim = simulate(bars, sig, rule)
        model, _ = replay_score(bars, trades, sim)
        print(f"E1+{MODEL}", model)
        reversal_cases(bars, index, trades, sig, diff, adx)
        compare_export(bars, sim, name)


if __name__ == "__main__":
    main()
