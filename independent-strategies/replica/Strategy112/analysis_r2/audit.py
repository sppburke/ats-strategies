"""Load both permitted markets and recover decisions from the trade exports."""
import csv
from datetime import datetime, timedelta
from itertools import chain
from pathlib import Path

from excursions import excursions
from features import (
    added_directions, added_magnitudes, avg, build, directions, ema,
    final_directions, final_magnitudes, later_directions, later_magnitudes, magnitudes,
)
from market import (
    BAR_DUMP, PRIMARY, SECONDARY, TICK, Bar, entry_origins,
    load_bars, load_trades, replay_exit, session_ends, ticks,
)
from replay import Reading, conditional, make_signals, overlap, simulate
from verify import panel_check

MINUTES = BAR_DUMP.parent.parent / "NQ_1min.csv"
NATIVE = Path(
    "/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/"
    "scratchpad/results"
)
RUNS = (
    ("Sec90", PRIMARY, NATIVE / "rep_Strategy112Indep_Sec90_v3_0"),
    ("Min2", SECONDARY, NATIVE / "rep_Strategy112Indep_Min2_v3_1"),
)
BASELINE = Reading(17, 16, "volume above SMA", "ema", "sma", warmup=120, latch=True)


def minute_bars():
    """Aggregate end-labelled minute intervals onto the 17:00 session grid."""
    bars = []
    with MINUTES.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if not "2025-11-01" <= row["time"] < "2026-11-14":
                continue
            stamp = datetime.fromisoformat(row["time"])
            end = stamp + timedelta(minutes=stamp.minute % 2)
            o, h, l, c = (ticks(row[field]) for field in ("open", "high", "low", "close"))
            v = int(row["volume"])
            if bars and end == bars[-1].time:
                before = bars[-1]
                bars[-1] = Bar(end, before.open, max(h, before.high), min(l, before.low), c, before.volume + v)
            else:
                bars.append(Bar(end, o, h, l, c, v))
    return bars


def load_market(label):
    return load_bars() if label == "Sec90" else minute_bars()


def baseline(bars, features=None):
    f = build(bars) if features is None else features
    mags = list(chain(magnitudes(f), added_magnitudes(f), later_magnitudes(f), final_magnitudes(f)))
    dirs = list(chain(directions(f), added_directions(f), later_directions(f), final_directions(f)))
    ms, ds = mags[BASELINE.magnitude][1], dirs[BASELINE.direction][1]
    mm, dd = ema(ms, 5), avg(ds, 5)
    signals = make_signals(BASELINE, f, [v for _, v in mags], [v for _, v in dirs],
                           {("m", BASELINE.magnitude, "ema"): mm,
                            ("m", BASELINE.magnitude, "sma"): avg(ms, 5),
                            ("d", BASELINE.direction, "sma"): dd})
    return mm, dd, signals


def evidence(bars, trades, ends):
    idx = {bar.time: i for i, bar in enumerate(bars)}
    coords = [(idx.get(t.entry), idx.get(t.exit)) for t in trades]
    placements, clamped, exits, full_excursions = [], [], [], []
    for trade, (entry, exit_) in zip(trades, coords):
        placements.append(entry is not None and bool(entry_origins(
            bars, entry, trade, improve=False, lifetime=1)))
        clamped.append(entry is not None and bool(entry_origins(
            bars, entry, trade, improve=False, lifetime=1, clamp_to_bar=True)))
        result = None if entry is None else replay_exit(bars, ends, entry, trade.side, trade.entry_price)
        exits.append(result == (exit_, trade.exit_name, trade.exit_price))
        full_excursions.append(entry is not None and exit_ is not None and
                              excursions(bars, entry, exit_, trade, "full", "omit") == (trade.mae, trade.mfe))
    return coords, placements, clamped, exits, full_excursions


def main():
    panel_check()
    for label, oracle_path, native_path in RUNS:
        bars = load_market(label)
        ends = session_ends(bars)
        oracle, native = load_trades(oracle_path), load_trades(native_path)
        f = build(bars)
        mm, dd, signals = baseline(bars, f)
        sim = simulate(bars, ends, signals, BASELINE)
        print(f"\n{label}, {len(bars)} bars, {bars[0].time} to {bars[-1].time}")
        for tag, trades in (("Oracle", oracle), ("Native", native)):
            coords, locations, clamped, exits, exc = evidence(bars, trades, ends)
            print(f"{tag} time-aligned {sum(e is not None and x is not None for e, x in coords)}/{len(trades)}, "
                  f"limit {sum(locations)}/{len(trades)}, clamped limit {sum(clamped)}/{len(trades)}, "
                  f"exit {sum(exits)}/{len(trades)}, excursion {sum(exc)}/{len(trades)}")
            for name, matching in (("limit", locations), ("clamped limit", clamped), ("exit", exits), ("excursion", exc)):
                print(f"{tag} {name} misses", [t.n for t, ok in zip(trades, matching) if not ok])
            entry = coords[0][0]
            print(f"{tag} first trade", trades[0])
            for i in range(entry - 2, entry + 1):
                b = bars[i]
                print(f"{i:4d} {b.time} OHLC {tuple(p*TICK for p in (b.open,b.high,b.low,b.close))} "
                      f"vol {b.volume} vr {f['volume'][i]:.6f} rr {f['comp'][i]:.6f} "
                      f"atr {f['atr'][i]:.6f} roc {f['roc'][i]:+.6f} obv {f['obv'][i]:+.1f} "
                      f"M {mm[i]:.6f} D {dd[i]:+.6f} signal {signals[i]:+d}")
        print(f"Native candidate versus oracle {len(native)} trades, {overlap(native, oracle)}")
        print(f"Python baseline versus native candidate {len(sim)} trades, {overlap(sim, native)}, "
              f"first {sim[0].entry}, last {sim[-1].exit}")
        print(f"Python baseline versus oracle {len(sim)} trades, {overlap(sim, oracle)}")
        coords, _, _, _, _ = evidence(bars, oracle, ends)
        ledger = conditional(bars, ends, signals, BASELINE, oracle, coords)
        print(f"Conditional: {sum(r[-2] for r in ledger)}/{len(oracle)}, first {ledger[0]}")


if __name__ == "__main__":
    main()
