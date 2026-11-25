#!/usr/bin/env python3
"""Serialize the chosen model's trades and check byte parity on both available windows."""
from hashlib import sha256
from pathlib import Path

from profile_oracles import ORACLES, read_trades, session_day
from replay import (BARS_REQUIRED, ENTRY_NAMES, POINT_VALUE, PRIMARY_WARMUP, REFERENCE,
                    SECONDARY_FROM, build_bars, indicators, replay_mae_mfe, signals, simulate)

HERE = Path(__file__).resolve().parent
INSTRUMENT = "NQ DEC26"
SIDE_NAME = {1: "Long", -1: "Short"}
QUANTITY = 1
COMMISSION = 0
MODE = "Backtest"


def number(value):
    return format(value, ".15g") if value else "0"


def stamp(value):
    return value.isoformat(sep=" ", timespec="milliseconds")


def reconstruct(bars, from_index):
    fills = simulate(bars, signals(*indicators(bars), REFERENCE), BARS_REQUIRED, "orders first")
    lines = []
    for fill in fills:
        if fill.entry_index < from_index:
            continue
        points = (fill.exit_price - fill.entry_price) * fill.side
        mae, mfe = replay_mae_mfe(fill, bars)
        lines.append(",".join([
            str(len(lines)), f'"{INSTRUMENT}"', SIDE_NAME[fill.side], str(QUANTITY),
            number(fill.entry_price), number(fill.exit_price), stamp(bars[fill.entry_index].stamp),
            stamp(bars[fill.exit_index].stamp), f'"{ENTRY_NAMES[fill.side]}"', f'"{fill.exit_name}"',
            number(points * POINT_VALUE), str(COMMISSION), number(mae), number(mfe), number(points),
            f'"{MODE}"',
        ]))
    return ("\r\n".join(lines) + "\r\n").encode("ascii")


def compare(name, actual, expected):
    output = HERE / f"{name}_local_trades.csv"
    output.write_bytes(actual)
    print(f"{name}: {len(actual.splitlines())} simulated / {len(expected.splitlines())} oracle records")
    print(f"  simulator SHA-256 {sha256(actual).hexdigest()}")
    print(f"  oracle SHA-256    {sha256(expected).hexdigest()}")
    if actual != expected:
        for i, (a, b) in enumerate(zip(actual.splitlines(), expected.splitlines())):
            if a != b:
                print(f"  first differing row {i}\n  simulation {a!r}\n  oracle     {b!r}")
                break
        raise AssertionError(f"{name} exports differ")
    print("  byte-for-byte identical")


def main():
    bars, _ = build_bars()
    primary = ORACLES["primary"]
    full_trades = read_trades(primary)
    first = next(t for t in full_trades if t.entry >= bars[PRIMARY_WARMUP].stamp)
    primary_lines = primary.read_bytes().splitlines(keepends=True)
    assert [t.number for t in full_trades] == list(range(len(primary_lines)))
    primary_slice = [
        str(i).encode("ascii") + b"," + line.split(b",", 1)[1]
        for i, line in enumerate(primary_lines[first.number:])
    ]
    print(f"Primary oracle rows #{first.number} to #{full_trades[-1].number}, slice numbered from zero")
    compare("primary", reconstruct(bars, PRIMARY_WARMUP), b"".join(primary_slice))

    start = next(i for i, bar in enumerate(bars) if session_day(bar.stamp) >= SECONDARY_FROM)
    print("Secondary oracle complete, original row numbering")
    compare("secondary", reconstruct(bars[start:], 0), ORACLES["secondary"].read_bytes())


if __name__ == "__main__":
    main()
