#!/usr/bin/env python3
"""Score fixed readings from STATUS.md using NT-style bars and indicator recurrences."""
from collections import Counter
import csv
from dataclasses import dataclass
from datetime import datetime, time, timedelta
from pathlib import Path

from profile_oracles import BAR_MINUTES, ORACLES, REVERSAL_EXIT, SESSION_EXIT, read_trades, session_day

MINUTE_DATA = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/NQ_1min.csv")
PERIOD = timedelta(minutes=BAR_MINUTES)
SESSION_END = time(16)
BARS_REQUIRED = 20
PRIMARY_WARMUP = 300
SECONDARY_FROM = datetime(2025, 11, 1).date()
POINT_VALUE = 20
MACD_FAST, MACD_SLOW, MACD_SMOOTH = 12, 26, 9
ADX_PERIOD = 14
SOURCE_INTERVAL = 10
PROSE_INTERVAL = 14
ENTRY_NAMES = {1: "LongEntry", -1: "ShortEntry"}
SIDE = {"Long": 1, "Short": -1}
TICK = 0.25
VARIANTS = [
    (gate, lag, equality)
    for gate in ("ADX cross + MACD level", "dual cross", "MACD cross + ADX level")
    for lag in (SOURCE_INTERVAL, PROSE_INTERVAL)
    for equality in ("strict", "inclusive")
]
REFERENCE = VARIANTS[0]


@dataclass(frozen=True)
class Bar:
    stamp: datetime
    opening: float
    high: float
    low: float
    close: float
    session_last: bool


@dataclass(frozen=True)
class Fill:
    entry_index: int
    exit_index: int
    side: int
    entry_price: float
    exit_price: float
    exit_name: str


def data_sessions():
    with MINUTE_DATA.open(newline="") as source:
        rows = csv.reader(source)
        assert next(rows) == ["time", "open", "high", "low", "close", "volume"]
        active_day, chunk = None, []
        for row in rows:
            stamp = datetime.fromisoformat(row[0])
            day = session_day(stamp)
            if day != active_day:
                if chunk:
                    yield active_day, chunk
                active_day, chunk = day, []
            if chunk:
                assert stamp > chunk[-1][0], stamp
            chunk.append((stamp, *map(float, row[1:5])))
        if chunk:
            yield active_day, chunk


def build_bars():
    bars = []
    early = Counter()
    for day, minutes in data_sessions():
        start = datetime.combine(day - timedelta(days=1), time(17))
        regular_end = datetime.combine(day, SESSION_END)
        observed_end = minutes[-1][0]
        # The input ends one minute short on its final date. The scheduled last bar
        # still has the session's 16:00 label. Earlier closures use the file's end.
        end = regular_end if regular_end - observed_end <= timedelta(minutes=1) else observed_end
        if observed_end > regular_end:
            raise ValueError(f"Minute outside the 17:00-16:00 template: {observed_end}")
        if end != regular_end:
            early[str(end.time())] += 1
        stamp, opening, high, low, close = None, 0.0, 0.0, 0.0, 0.0
        for t, o, h, l, c in minutes:
            # A source minute labelled 17:36 is included in the bar ending 17:36.
            slot = (t - start - timedelta(minutes=1)) // PERIOD + 1
            label = min(start + slot * PERIOD, end)
            if label != stamp:
                if stamp is not None:
                    bars.append(Bar(stamp, opening, high, low, close, False))
                stamp, opening, high, low = label, o, h, l
            else:
                high, low = max(high, h), min(low, l)
            close = c
        assert stamp == end, (stamp, end)
        bars.append(Bar(stamp, opening, high, low, close, True))
    return bars, early


def indicators(bars):
    """Translate the open NinjaTrader @MACD.cs and @ADX.cs recurrences."""
    fast_k, slow_k, smooth_k = (2 / (1 + p) for p in (MACD_FAST, MACD_SLOW, MACD_SMOOTH))
    fast = slow = bars[0].close
    avg = 0
    macd = [0.0]
    adx = [50.0]
    tr_sum = bars[0].high - bars[0].low
    up_sum = down_sum = 0.0
    for i, (prev, bar) in enumerate(zip(bars, bars[1:]), start=1):
        fast = fast_k * bar.close + (1 - fast_k) * fast
        slow = slow_k * bar.close + (1 - slow_k) * slow
        line = fast - slow
        avg = smooth_k * line + (1 - smooth_k) * avg
        macd.append(line - avg)

        tr = max(abs(bar.low - prev.close), bar.high - bar.low, abs(bar.high - prev.close))
        up, down = bar.high - prev.high, prev.low - bar.low
        plus = max(up, 0) if up > down else 0
        minus = max(down, 0) if down > up else 0
        if i >= ADX_PERIOD:
            tr_sum -= tr_sum / ADX_PERIOD
            up_sum -= up_sum / ADX_PERIOD
            down_sum -= down_sum / ADX_PERIOD
        tr_sum += tr
        up_sum += plus
        down_sum += minus
        di_plus = 100 * (up_sum / tr_sum) if tr_sum else 0
        di_minus = 100 * (down_sum / tr_sum) if tr_sum else 0
        total = di_plus + di_minus
        adx.append(((ADX_PERIOD - 1) * adx[-1] + 100 * abs(di_plus - di_minus) / total)
                   / ADX_PERIOD if total else 50)
    return macd, adx


def cross(previous, current, inclusive):
    if current > 0 and (previous < 0 or inclusive and previous == 0):
        return 1
    if current < 0 and (previous > 0 or inclusive and previous == 0):
        return -1
    return 0


def signals(macd, adx, variant):
    gate, lag, equality = variant
    d = [current - (current + adx[max(0, i - lag)]) / 2 for i, current in enumerate(adx)]
    result = [0]
    for i in range(1, len(d)):
        direction = cross(d[i - 1], d[i], equality == "inclusive")
        momentum = cross(macd[i - 1], macd[i], equality == "inclusive")
        if gate == "ADX cross + MACD level":
            result.append(direction if direction * macd[i] >= 0 else 0)
        elif gate == "dual cross":
            result.append(direction if direction == momentum else 0)
        else:
            result.append(momentum if momentum * d[i] >= 0 else 0)
    return result


def available_pairs(trades, idx, first):
    return [(a, b) for a, b in zip(trades, trades[1:])
            if idx.get(a.entry, -1) >= first and a.exit in idx and b.entry in idx]


def next_entry_after_exit(previous, bars, idx, signal, block_final_signal):
    # For a managed reversal, the bar before the exit stamp has the signal
    # that can enter the next trade at the exact exit stamp.
    x = idx[previous.exit]
    if previous.exit_name == REVERSAL_EXIT:
        if signal[x - 1] == -SIDE[previous.side]:
            return x, signal[x - 1]
        start = x
    else:
        start = x + int(block_final_signal)
    for i in range(start, len(bars) - 1):
        if signal[i] and (not bars[i].session_last or not block_final_signal):
            return i + 1, signal[i]
    return None, 0


def exit_from_entry(entry_index, side, bars, signal, final_priority):
    for i in range(entry_index, len(bars)):
        bar = bars[i]
        if bar.session_last:
            return i, bar.close, SESSION_EXIT
        if signal[i] == -side:
            next_bar = bars[i + 1]
            if not next_bar.session_last or final_priority == "orders first":
                return i + 1, next_bar.opening, REVERSAL_EXIT
    return None, None, ""


def simulate(bars, signal, boundary, final_priority, block_final_signal=True):
    entries, active, pending = [], None, 0
    for i, bar in enumerate(bars):
        if pending and (not bar.session_last or final_priority == "orders first"):
            if active is not None:
                f, side = active
                entries.append(Fill(f, i, side, bars[f].opening, bar.opening, REVERSAL_EXIT))
            active = i, pending
        pending = 0
        if bar.session_last and active is not None:
            f, side = active
            entries.append(Fill(f, i, side, bars[f].opening, bar.close, SESSION_EXIT))
            active = None
        if i >= boundary and (not bar.session_last or not block_final_signal):
            if signal[i] and (active is None or signal[i] != active[1]):
                pending = signal[i]
    return entries


def replay_mae_mfe(fill, bars):
    # Reversal executes at exit bar's open, so subsequent movement on that bar
    # belongs to the new trade. Session exits include their bar through its close.
    last = fill.exit_index + (fill.exit_name == SESSION_EXIT)
    interval = bars[fill.entry_index:last]
    high = max(fill.entry_price, fill.exit_price, *(b.high for b in interval))
    low = min(fill.entry_price, fill.exit_price, *(b.low for b in interval))
    if fill.side == 1:
        return (fill.entry_price - low) * POINT_VALUE, (high - fill.entry_price) * POINT_VALUE
    return (high - fill.entry_price) * POINT_VALUE, (fill.entry_price - low) * POINT_VALUE


def compare(trades, bars, first, fills, detailed=False):
    oracle = {(t.entry, SIDE[t.side]): t for t in trades}
    sim = {(bars[t.entry_index].stamp, t.side): t for t in fills if t.entry_index >= first}
    common = oracle.keys() & sim.keys()
    unmatched_orders, unmatched_excursions = [], []
    exact = 0
    for key in sorted(common):
        a, b = oracle[key], sim[key]
        if (a.entry_price, a.exit, a.exit_price, a.entry_name, a.exit_name, a.quantity) == (
            b.entry_price, bars[b.exit_index].stamp, b.exit_price, ENTRY_NAMES[b.side], b.exit_name, 1
        ):
            exact += 1
            mae, mfe = replay_mae_mfe(b, bars)
            if (mae, mfe) != (a.mae, a.mfe):
                unmatched_excursions.append((a.number, a.entry, a.mae, a.mfe, mae, mfe))
        else:
            unmatched_orders.append((a, b))
    print(f"  free run: {len(sim)} sim / {len(oracle)} oracle; {len(common)} shared; "
          f"recall {len(common) / len(oracle):.4%}, precision {len(common) / len(sim):.4%}; "
          f"exact executions {exact}/{len(oracle)} ({exact / len(oracle):.4%}), "
          f"{exact}/{len(common)} shared; MAE/MFE also agree for {exact - len(unmatched_excursions)}")
    print(f"  net P&L: sim {sum((t.exit_price - t.entry_price) * t.side * POINT_VALUE for t in sim.values()):.2f}; "
          f"oracle {sum(t.pnl for t in oracle.values()):.2f}")
    if detailed:
        for key in sorted(oracle.keys() - sim.keys()):
            print("  oracle-only", key, oracle[key].number)
        for key in sorted(sim.keys() - oracle.keys()):
            print("  sim-only", key)
        for a, b in unmatched_orders:
            print(f"  execution mismatch #{a.number} {a.entry} {a.side}: "
                  f"entry {a.entry_price}/{b.entry_price}, "
                  f"exit {a.exit}/{bars[b.exit_index].stamp} "
                  f"{a.exit_name}/{b.exit_name} {a.exit_price}/{b.exit_price}")
        for difference in unmatched_excursions[:12]:
            print("  MAE/MFE mismatch (oracle then sim)", difference)


def alignment(trades, bars, idx):
    local = [t for t in trades if bars[0].stamp <= t.entry <= bars[-1].stamp]
    print(f"  {len(local)} trades in input span; "
          f"entry stamps on bars {sum(t.entry in idx for t in local)}; "
          f"exit stamps on bars {sum(t.exit in idx for t in local)}")
    for field, price, kind, attr in (
        ("entry", "entry_price", "", "opening"),
        ("exit", "exit_price", REVERSAL_EXIT, "opening"),
        ("exit", "exit_price", SESSION_EXIT, "close"),
    ):
        delta = Counter(
            round((getattr(t, price) - getattr(bars[idx[getattr(t, field)]], attr)) / TICK)
            for t in local if (not kind or t.exit_name == kind) and getattr(t, field) in idx
        )
        print(f"  {field} {kind} vs bar {attr}; oracle minus local ticks: {dict(sorted(delta.items()))}")
    print("  off-grid local stamps:", [(t.number, str(t.entry), str(t.exit)) for t in local
                                        if t.entry not in idx or t.exit not in idx][:20])
    same = [t for t in local if t.entry == t.exit]
    print(f"  same-bar trades {len(same)}; exit types {dict(Counter(t.exit_name for t in same))}; "
          f"first samples {[(str(t.entry), t.entry_price, t.exit_price) for t in same[:4]]}")
    print("  off-grid full-run entry samples:",
          [(t.number, str(t.entry), str(t.exit), t.exit_name) for t in trades
           if ((t.entry.hour * 60 + t.entry.minute - 17 * 60) % (24 * 60)) % BAR_MINUTES][:8])


def score(name, trades, bars, idx, first, boundary):
    pairs = available_pairs(trades, idx, first)
    local = [t for t in trades if t.entry >= bars[first].stamp]
    usable = [t for t in local if t.entry in idx and t.exit in idx]
    macd, adx = indicators(bars)
    print(f"\n{name} SCORING: {bars[first].stamp} to {bars[-1].stamp}; "
          f"{len(pairs)} pairs, {len(usable)} usable exits out of {len(local)} trades")
    for variant in VARIANTS:
        signal = signals(macd, adx, variant)
        variants = [(True, "orders first")]
        if variant == REFERENCE:
            variants.extend([(True, "session first"), (False, "orders first")])
        for block, final_priority in variants:
            print(f"{variant}; final fill {final_priority}; block last bar signals {block}")
            entries = sum(next_entry_after_exit(a, bars, idx, signal, block) == (idx[b.entry], SIDE[b.side])
                          for a, b in pairs)
            on_signal = sum(signal[idx[t.entry] - 1] == SIDE[t.side] for t in usable)
            predicted_exits = [
                (t, exit_from_entry(idx[t.entry], SIDE[t.side], bars, signal, final_priority))
                for t in usable
            ]
            exit_stamp_name = sum((i, label) == (idx[t.exit], t.exit_name)
                                  for t, (i, _, label) in predicted_exits)
            exit_exact = sum((i, p, label) == (idx[t.exit], t.exit_price, t.exit_name)
                             for t, (i, p, label) in predicted_exits)
            print(f"  conditional next entry {entries}/{len(pairs)}; entry signal at known stamp "
                  f"{on_signal}/{len(usable)}; conditional exit stamp/name {exit_stamp_name}/{len(usable)}, "
                  f"with price {exit_exact}/{len(usable)}")
            fills = simulate(bars, signal, boundary, final_priority, block)
            compare(local, bars, first, fills, detailed=variant == REFERENCE and block
                    and final_priority == "orders first")


def main():
    bars, early = build_bars()
    print(f"{len(bars)} bars, {bars[0].stamp} to {bars[-1].stamp}; "
          f"observed early close labels: {dict(sorted(early.items()))}")
    idx = {bar.stamp: i for i, bar in enumerate(bars)}
    assert len(idx) == len(bars)
    runs = {name: read_trades(path) for name, path in ORACLES.items()}
    for name, trades in runs.items():
        print(f"\n{name} ALIGNMENT")
        alignment(trades, bars, idx)
    score("primary", runs["primary"], bars, idx, PRIMARY_WARMUP, BARS_REQUIRED)

    # Restart the indicators and bar counter at the start of the shorter Analyzer run.
    start = next(i for i, bar in enumerate(bars) if session_day(bar.stamp) >= SECONDARY_FROM)
    short_bars = bars[start:]
    short_idx = {bar.stamp: i for i, bar in enumerate(short_bars)}
    score("secondary, separate Analyzer start", runs["secondary"], short_bars, short_idx, 0, BARS_REQUIRED)
    score("secondary, continuous indicators for start comparison", runs["secondary"], bars, idx,
          start, BARS_REQUIRED)


if __name__ == "__main__":
    main()
