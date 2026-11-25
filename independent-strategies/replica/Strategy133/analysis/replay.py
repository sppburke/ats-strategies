"""Free-running replay and independent byte comparison of entire trade exports."""
from collections import Counter
from dataclasses import replace
from hashlib import sha256
import json
from pathlib import Path

from common import (BARS_REQUIRED, BAND_PERIOD, DOC, KEY, DOLLARS_PER_TICK, LIMIT_OFFSET, MINUTE_BARS,
                    TICKS_PER_POINT,
                    STOP_OFFSET, TICK_BARS, WIDTH_LOOKBACK, load_bars, load_trades)
from entries import gate, make_signals
from exits import ExitReading, FLAT, MID, TARGET, TARGET_TICKS, bracket, compare_exits, market_signal, target_gap_price
from overlap import candidates_from_signals, test
from refine import TRIGGER
from state import ordered_mapping
from study import bands

HERE = Path(__file__).resolve().parent
EXIT_READING = replace(ExitReading(), market_priority="target gap first", target_gap="clipped level")
FIRST_SIGNAL_BAR = max(BARS_REQUIRED, BAND_PERIOD + WIDTH_LOOKBACK - 2)
STRATEGY_MODE = "Backtest"
INSTRUMENT_LABEL = "NQ DEC26"


def price_text(ticks):
    return f"{ticks / TICKS_PER_POINT:.2f}".rstrip("0").rstrip(".")


def replay(bars, series, policy):
    mid, upper, lower = series
    pending_entry = position = pending_exit = None
    restricted = 0
    rows = []
    for i, b in enumerate(bars):
        if i < FIRST_SIGNAL_BAR:
            continue
        prior_side, prior_target, prior_pending = 0, None, None
        entering = pending_entry is not None
        if entering:
            side, ep, et = pending_entry, b.o, b.time
            stop, target = ep-side*STOP_OFFSET, ep+side*TARGET_TICKS
            position = side, ep, et, stop, target
            lo = hi = ep
            pending_entry = None
        if position is not None:
            side, ep, et, stop, target = position
            if pending_exit:
                hit = ((target_gap_price(b, target, EXIT_READING), TARGET)
                       if side*(b.o-target) > 0 else (b.o, pending_exit))
                prior_side, prior_target, prior_pending = side, target, pending_exit
            else:
                hit = bracket(b, side, ep, stop, target, entering, EXIT_READING)
            if hit:
                xp, exit_name = hit
                favorable, adverse = ((max(hi,xp), min(lo,xp)) if side == 1
                                      else (min(lo,xp), max(hi,xp)))
                points = side*(xp-ep)
                mae = side*(ep-adverse)*DOLLARS_PER_TICK
                mfe = side*(favorable-ep)*DOLLARS_PER_TICK
                entry_name = "IceLong" if side == 1 else "IceShort"
                rows.append((side, ep, xp, et, b.time, entry_name, exit_name,
                             points*DOLLARS_PER_TICK, mae, mfe, points))
                position, pending_exit = None, None
            else:
                lo, hi = min(lo,b.l), max(hi,b.h)
                pending_exit = market_signal(b, side, mid[i], EXIT_READING)
                continue
        if not gate(b):
            restricted = 0
            continue
        if i + 1 == len(bars):
            break
        a, z = b.l <= lower[i]+LIMIT_OFFSET, b.h >= upper[i]-LIMIT_OFFSET
        signal = 1 if a else -1 if z else 0
        if a and z and policy != "long first, no restriction":
            signal = 0
        if prior_pending == MID and policy in {"always restrict overlap", "restrict on sole opposite signal"}:
            extreme = b.h if prior_side == 1 else b.l
            if prior_side*(extreme-prior_target) > 0:
                if policy == "always restrict overlap" or signal == -prior_side:
                    restricted = prior_side
        if signal and (not restricted or signal == restricted):
            pending_entry = signal
            restricted = 0
    return rows


def serialize(rows):
    lines = []
    for n, (side, ep, xp, et, xt, entry, exit_name, pnl, mae, mfe, points) in enumerate(rows):
        direction = "Long" if side == 1 else "Short"
        lines.append(f'{n},"{INSTRUMENT_LABEL}",{direction},1,{price_text(ep)},{price_text(xp)},'
                     f'{et},{xt},"{entry}","{exit_name}",{pnl},0,{mae},{mfe},{price_text(points)},'
                     f'"{STRATEGY_MODE}"\r\n')
    return "".join(lines).encode("ascii")


def metrics(rows, trades, folder):
    oracle_rows = [(t.side, t.ep, t.xp, t.et, t.xt, t.entry, t.exit,
                    t.pnl, t.mae, t.mfe, (t.xp-t.ep)*t.side) for t in trades]
    def entry(row):
        return row[0], row[1], row[3], row[5]
    shared = sum((Counter(map(entry, rows)) & Counter(map(entry, oracle_rows))).values())
    identical = sum((Counter(rows) & Counter(oracle_rows)).values())
    local_hash = sha256(serialize(rows)).hexdigest()
    expected_hash = sha256((folder / "trades.csv").read_bytes()).hexdigest()
    return {
        "sim_count": len(rows), "oracle_count": len(trades), "shared": shared, "identical": identical,
        "identical_pct": 100*identical/len(trades), "recall": shared/len(trades), "precision": shared/len(rows),
        "net_sim": sum(row[7] for row in rows), "net_oracle": sum(t.pnl for t in trades),
        "sha_sim": local_hash, "sha_oracle": expected_hash, "byte_identical": local_hash == expected_hash,
    }


def main():
    result = {}
    datasets = (
        ("tick", DOC, load_bars(TICK_BARS)),
        ("minute", KEY, load_bars(MINUTE_BARS, "2025-11-02 17:00", "2026-11-14")),
    )
    for name, folder, bars in datasets:
        trades = load_trades(folder)
        series = bands(bars)
        mapped = ordered_mapping(bars, trades)
        print(name, "bars", len(bars), "range", bars[0].time, bars[-1].time)
        conditional, misses = compare_exits(bars, series, trades, mapped, EXIT_READING, True)
        entry_scores, _ = test(bars, series, mapped, trades,
                               candidates_from_signals(make_signals(bars, series)), "target", "opposing sole signal")
        print(name, "conditional entry", dict(entry_scores), "conditional exit", dict(conditional), "misses", misses)
        policies = ["long first, no restriction", "skip dual, no restriction", "always restrict overlap",
                    "restrict on sole opposite signal"]
        for policy in policies:
            rows = replay(bars, series, policy)
            scores = metrics(rows, trades, folder)
            print(name, policy, scores)
        result[name] = dict(scores, conditional_entry_exact=f"{entry_scores['exact']}/{len(trades)}",
                            exit_model_exact=f"{conditional['exact']}/{len(trades)}")
    (HERE / "replay_metrics.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    main()
