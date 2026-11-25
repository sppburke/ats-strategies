"""Replay fixed readings on the supplied NinjaTrader bars with a clean history per run.

The indicator calculations, adaptive rule and fill model build on the first-round
Strategy159/analysis/replay.py. Trade exports are opened for scoring only.
"""
import csv
import hashlib
import json
from bisect import bisect_left
from collections import defaultdict, deque
from dataclasses import dataclass, replace
from datetime import datetime, time, timedelta
from math import ceil, floor, sqrt
from pathlib import Path
from typing import NamedTuple

DATA = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication/_data/bardump/NQ_Minute5_20190101.csv")
HERE = Path(__file__).resolve().parent
START, END = time(2), time(5)
TICK, POINT_VALUE = 0.25, 20
FAST, SLOW, ATR_PERIOD, RSI_PERIOD, BB_PERIOD = 20, 50, 14, 14, 73
BREAKOUT, BB_MULT = 9, 20.0
VOLATILITY = 18.0
OVERSOLD, OVERBOUGHT = 20, 80
PREDICTIVE = 13.0
STOP_TREND, STOP_RANGE = 5.0, 5.0
BASE_SIZE, MAX_SIZE, MIXED_SIZE, PERF_LOOKBACK = 1, 3, 0.5, 36
RANGE_SIZE, DEAD_ZONE = 0.5, 0.3
TREND_THRESHOLD, CONFIRM, BULL_RSI, BEAR_RSI = 0.60, 3, 65, 35
MARKET_NAMES = {1: "Sell", -1: "Buy to cover"}
BULL, BEAR, RANGE, MIXED = "Bullish", "Bearish", "Range", "Mixed"


@dataclass(frozen=True)
class Reading:
    name: str
    range_band_width: float = 0.0
    range_atr_multiplier: float = STOP_RANGE
    anchor_at_fill: bool = False
    refresh_protection: bool = True


# The round-one C# corresponds to BO. Each alternative changes a documented
# convention and uses the same settings for both Analyzer windows.
BASELINE = Reading("Round-one C#")
SELECTED = replace(BASELINE, name="Range band-edge stop with panel 5 ATR", range_band_width=BB_MULT)
READINGS = (
    BASELINE,
    replace(BASELINE, name="Protection fixed at entry", refresh_protection=False),
    replace(BASELINE, name="Fill-anchored ATR stop", anchor_at_fill=True),
    replace(SELECTED, name="Strategy 90 range band-edge stop with 3 ATR", range_atr_multiplier=3.0),
    SELECTED,
    replace(SELECTED, name="Range band edge in tenths with panel 5 ATR", range_band_width=BB_MULT / 10),
)


class IndicatorValues(NamedTuple):
    close: float
    fast: float
    slow: float
    atr: float
    rsi: float
    macd: float
    macd_average: float
    band_middle: float
    standard_deviation: float
    high: float
    low: float


def indicators(bars):
    """NT EMA, ATR, default RSI (RSI.Avg is unused), MACD/Avg and population StdDev."""
    fast = slow = atr = rising = falling = mac_fast = mac_slow = mac_avg = 0.0
    total = squares = 0.0
    series = []
    for i, (_, o, h, low, close) in enumerate(bars):
        prev_close = bars[i - 1][4] if i else close
        fast = 2 / (1 + FAST) * close + (1 - 2 / (1 + FAST)) * fast if i else close
        slow = 2 / (1 + SLOW) * close + (1 - 2 / (1 + SLOW)) * slow if i else close
        tr = max(h - low, abs(h - prev_close), abs(low - prev_close))
        n = min(i + 1, ATR_PERIOD)
        atr = ((n - 1) * atr + tr) / n
        gain, loss = max(0.0, close - prev_close), max(0.0, prev_close - close)
        n = min(i + 1, RSI_PERIOD)
        rising = ((n - 1) * rising + gain) / n
        falling = ((n - 1) * falling + loss) / n
        rsi = 100 - 100 / (1 + rising / falling) if falling else 100
        mac_fast = 2 / 13 * close + (1 - 2 / 13) * mac_fast if i else close
        mac_slow = 2 / 27 * close + (1 - 2 / 27) * mac_slow if i else close
        macd = mac_fast - mac_slow
        mac_avg = 2 / 10 * macd + (1 - 2 / 10) * mac_avg
        total += close
        squares += close * close
        if i >= BB_PERIOD:
            leaving = bars[i - BB_PERIOD][4]
            total -= leaving
            squares -= leaving * leaving
        n = min(i + 1, BB_PERIOD)
        mid = total / n
        stdev = sqrt(max(0, squares / n - mid * mid))
        lookback = bars[max(0, i - BREAKOUT + 1):i + 1]
        hi = max(bar[2] for bar in lookback)
        lo = min(bar[3] for bar in lookback)
        series.append(IndicatorValues(close, fast, slow, atr, rsi, macd, mac_avg, mid, stdev, hi, lo))
    return series


def profit_factor(ledger):
    if not ledger:
        return 1.0
    gains = sum(x for x in ledger if x > 0)
    losses = -sum(x for x in ledger if x < 0)
    return gains / losses if losses else (10.0 if gains else 1.0)


class Rule:
    def __init__(self):
        self.regime = BULL
        self.confirmed = MIXED
        self.confirmation = 0
        self.weight = 0.5
        self.ledger = defaultdict(lambda: deque(maxlen=PERF_LOOKBACK))
        self.latest = None

    def record(self, pnl):
        if self.latest is not None:
            signal, regime = self.latest
            trend = signal.startswith("Trend")
            in_trend = regime in (BULL, BEAR) if trend else regime != RANGE
            self.ledger[trend, in_trend].append(pnl)

    def context_factor(self, trend):
        if self.regime == MIXED:
            return (profit_factor(self.ledger[trend, True]) +
                    profit_factor(self.ledger[trend, False])) / 2
        return profit_factor(self.ledger[trend, self.regime != RANGE])

    def update_regime(self, rsi):
        tpf = self.context_factor(True) or 0.1
        rpf = self.context_factor(False) or 0.1
        self.weight = tpf / (tpf + rpf)
        if self.weight > TREND_THRESHOLD and rsi > BULL_RSI:
            tentative = BULL
        elif self.weight > TREND_THRESHOLD and rsi < BEAR_RSI:
            tentative = BEAR
        else:
            tentative = RANGE if OVERSOLD < rsi < OVERBOUGHT else MIXED
        if tentative != self.confirmed and self.confirmation >= CONFIRM:
            self.confirmed, self.confirmation = tentative, 1
        else:
            self.confirmation = min(CONFIRM, self.confirmation + 1)
        self.regime = self.confirmed

    def process(self, stamp, f):
        if not START <= stamp.time() < END:
            return 0, 0, (), stamp.time() >= END
        self.update_regime(f.rsi)

        width = BB_MULT * f.standard_deviation
        outside_zone = abs(f.close - f.band_middle) > DEAD_ZONE * width
        mac_bull = f.macd > 0 and f.macd > f.macd_average
        mac_bear = f.macd < 0 and f.macd < f.macd_average
        oversold, overbought = f.rsi < OVERSOLD, f.rsi > OVERBOUGHT
        trend = range_side = 0
        if self.regime == BULL and f.rsi < 90 and f.close > f.high and mac_bull:
            trend = 1
        elif self.regime == BEAR and f.rsi > 10 and f.close < f.low and mac_bear:
            trend = -1
        elif self.regime == RANGE and outside_zone:
            if oversold and f.close <= f.band_middle - width:
                range_side = 1
            elif overbought and f.close >= f.band_middle + width:
                range_side = -1
        elif self.regime == MIXED and PREDICTIVE > 10:
            if f.fast > f.slow and f.close > f.fast and mac_bull:
                trend = 1
            elif f.fast < f.slow and f.close < f.fast and mac_bear:
                trend = -1
            if oversold or (f.close < f.band_middle and f.rsi < OVERSOLD + 10):
                range_side = 1
            elif overbought or (f.close > f.band_middle and f.rsi > OVERBOUGHT - 10):
                range_side = -1

        if not trend and not range_side:
            return 0, 0, (), False
        scale = (0.5 if f.atr > VOLATILITY else 1.0) * (0.5 if f.rsi > 90 or f.rsi < 10 else 1.0)
        regime_scale = MIXED_SIZE if self.regime == MIXED else RANGE_SIZE if self.regime == RANGE else 1.0
        size = min(MAX_SIZE, max(1, int(ceil(BASE_SIZE * regime_scale) * scale)))
        trend_size = round(size * self.weight) if trend and range_side else size if trend else 0
        approved = []
        if trend and trend_size:
            approved.append(("TrendLong" if trend == 1 else "TrendShort", trend, trend_size))
        if range_side and size > trend_size:
            approved.append(("RangeLong" if range_side == 1 else "RangeShort", range_side, size - trend_size))
        self.latest = approved[-1][0], self.regime
        return trend, range_side, approved, False


def round_tick(price):
    return floor(price / TICK + 0.5) * TICK


def levels(cfg, signal, side, f, entry):
    anchor = entry if cfg.anchor_at_fill else f.close
    if signal.startswith("Trend"):
        return round_tick(anchor - side * STOP_TREND * f.atr), None
    if cfg.range_band_width:
        anchor = f.band_middle - side * cfg.range_band_width * f.standard_deviation
    stop = anchor - side * cfg.range_atr_multiplier * f.atr
    return round_tick(stop), round_tick(f.band_middle)


def protective_fill(side, stop, target, bar):
    _, op, hi, lo, _ = bar
    if side == 1:
        if lo <= stop:
            return min(op, stop), "Stop loss"
        if target is not None and hi > target:  # IsFillLimitOnTouch = false
            return max(op, target), "Profit target"
    else:
        if hi >= stop:
            return max(op, stop), "Stop loss"
        if target is not None and lo < target:
            return min(op, target), "Profit target"
    return None


def session_ends(bars, j):
    return j + 1 == len(bars) or (
        bars[j][0].hour < 17 <= bars[j + 1][0].hour
        and bars[j + 1][0] - bars[j][0] > timedelta(minutes=5)
    )


def simulate(cfg, bars, feats, trace=None):
    rule = Rule()
    pos = pending = None
    exit_market = False
    rows = []

    def close(j, price, label):
        pnl = pos["side"] * (price - pos["ep"]) * pos["qty"] * POINT_VALUE
        rows.append(dict(pos, x=bars[j][0], xp=price, xs=label, pnl=pnl))
        rule.record(pnl)

    for j in range(max(SLOW, BB_PERIOD, BREAKOUT), len(bars)):
        stamp, op, _, _, close_price = bars[j]
        monitor = trace is not None and stamp in trace
        if monitor:
            stop_at_open = pos["stop"] if pos else None
            before = rule.regime
            first_closed = len(rows)

        if pos and exit_market:
            close(j, op, MARKET_NAMES[pos["side"]])
            pos = None
        if pending:
            signal, side, size = pending
            if pos:
                close(j, op, MARKET_NAMES[pos["side"]])
            stop, target = levels(cfg, signal, side, feats[j - 1], op)
            pos = dict(e=stamp, ep=op, side=side, es=signal, qty=size, stop=stop, target=target)
            pending = None
        if pos:
            fill = protective_fill(pos["side"], pos["stop"], pos["target"], bars[j])
            if fill:
                close(j, *fill)
                pos = None

        trend, range_side, approved, flatten = rule.process(stamp, feats[j])
        current_side = pos["side"] if pos else 0
        exit_market = bool(current_side and (flatten or -current_side in (trend, range_side)))
        fresh = next((order for order in approved if order[1] != current_side), None)
        if cfg.refresh_protection and pos and any(order[0] == pos["es"] for order in approved):
            pos["stop"], pos["target"] = levels(cfg, pos["es"], pos["side"], feats[j], pos["ep"])
        if session_ends(bars, j):
            if pos:
                close(j, close_price, "Exit on session close")
                pos = None
            exit_market = False
        else:
            pending = fresh
        if monitor:
            trace[stamp] = {
                "run_bar": j, "open": op, "high": bars[j][2], "low": bars[j][3],
                "indicators": feats[j]._asdict(), "regime_before": before, "regime": rule.regime,
                "trend_weight": rule.weight, "confirmation": rule.confirmation,
                "trend_in_range_pf": profit_factor(rule.ledger[True, False]),
                "range_in_trend_pf": profit_factor(rule.ledger[False, True]),
                "trend_alert": trend, "range_alert": range_side, "approved": approved,
                "pending": pending, "active": pos.copy() if pos else None, "stop_at_open": stop_at_open,
                "market_exit_pending": exit_market, "closed": rows[first_closed:],
            }

    return rows


ROOT = Path("/mnt/data/ats-strategies-backtests/2026-11-17/runs")
NATIVE = Path("/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290"
              "/scratchpad/results")
RUNS = (
    ("rep_Strategy159Indep_Min5_v3_0", "doc_Strategy159_LIC", datetime(2019, 1, 1)),
    ("rep_Strategy159Indep_Min5_v3_1", "key_Strategy159_LIC_key", datetime(2025, 11, 1)),
)
COMPARE_FIELDS = ("es", "qty", "ep", "x", "xp", "xs")


def load_bars():
    bars = []
    with DATA.open(newline="") as source:
        reader = csv.DictReader(source)
        for row in reader:
            assert int(row["bar"]) == len(bars)
            bars.append((datetime.fromisoformat(row["time"]), *(
                float(row[k]) for k in ("open", "high", "low", "close")
            )))
    return bars


def load_trades(path):
    with path.open(newline="") as source:
        rows = list(csv.reader(source))
    return [
        dict(n=int(r[0]), e=datetime.fromisoformat(r[6]), x=datetime.fromisoformat(r[7]),
             side=1 if r[2] == "Long" else -1, qty=int(r[3]), ep=float(r[4]), xp=float(r[5]),
             es=r[8], xs=r[9], pnl=float(r[10]))
        for r in rows
    ]


def nt_number(value):
    return format(0 if value == 0 else value, ".15g")


def export(rows, bars, indexes):
    lines = []
    for i, row in enumerate(rows):
        entry, exit_ = row["ep"], row["xp"]
        entry_bar, exit_bar = indexes[row["e"]], indexes[row["x"]]
        interval = bars[entry_bar:exit_bar]
        high = max([entry, exit_] + [b[2] for b in interval])
        low = min([entry, exit_] + [b[3] for b in interval])
        qty = row["qty"]
        long = row["side"] == 1
        mae, mfe = (entry - low, high - entry) if long else (high - entry, entry - low)
        mae, mfe = (value * qty * POINT_VALUE for value in (mae, mfe))
        points = row["side"] * (exit_ - entry)
        side = "Long" if long else "Short"
        lines.append(
            f'{i},"NQ DEC26",{side},{qty},{entry:.15g},{exit_:.15g},'
            f'{row["e"]}.000,{row["x"]}.000,"{row["es"]}","{row["xs"]}",'
            f'{nt_number(row["pnl"])},0,{mae:.15g},{mfe:.15g},{nt_number(points)},"Backtest"\r\n'
        )
    return "".join(lines).encode("ascii")


def comparison(rows, reference, generated, actual):
    ref = {(t["e"], t["side"]): t for t in reference}
    cand = {(t["e"], t["side"]): t for t in rows}
    shared = ref.keys() & cand.keys()
    exact = sum(all(ref[k][f] == cand[k][f] for f in COMPARE_FIELDS) for k in shared)
    prefix = 0
    for a, b in zip(generated.splitlines(), actual.splitlines()):
        if a != b:
            break
        prefix += 1
    stamp_sig = set((t["e"], t["es"]) for t in rows)
    return {
        "trades": len(rows), "reference": len(reference), "shared_entry_side": len(shared),
        "shared_entry_signal": sum((t["e"], t["es"]) in stamp_sig for t in reference),
        "exact_trade": exact, "byte_prefix_rows": prefix, "byte_identical": generated == actual,
        "recall": len(shared) / len(reference),
        "precision": len(shared) / len(rows) if rows else 0.0,
        "net": sum(t["pnl"] for t in rows), "sim_sha256": hashlib.sha256(generated).hexdigest(),
    }


def mismatch(rows, reference):
    for n in range(max(len(rows), len(reference))):
        sim = rows[n] if n < len(rows) else None
        ref = reference[n] if n < len(reference) else None
        if not sim or not ref or any(sim[k] != ref[k] for k in ("e", "side", *COMPARE_FIELDS)):
            return {"index": n, "candidate": sim, "oracle": ref}
    return None



def diagnostic_stamps(bars):
    windows = (
        (datetime(2019, 4, 12, 3, 5), datetime(2019, 4, 12, 5, 5)),
        (datetime(2019, 8, 12, 3, 45), datetime(2019, 8, 12, 4, 30)),
    )
    stamps = {}
    for start, end in windows:
        i = bisect_left(bars, (start,))
        while i < len(bars) and bars[i][0] <= end:
            stamps[bars[i][0]] = None
            i += 1
    return stamps


def main():
    bars_full = load_bars()
    scores = {}
    traces = {}
    for native, oracle, start in RUNS:
        offset = bisect_left(bars_full, (start,))
        bars = bars_full[offset:]
        feats = indicators(bars)
        indexes = {bar[0]: i for i, bar in enumerate(bars)}
        oracle_file = ROOT / oracle / "trades.csv"
        native_file = NATIVE / native / "trades.csv"
        reference, candidate = load_trades(oracle_file), load_trades(native_file)
        actual, native_export = oracle_file.read_bytes(), native_file.read_bytes()
        scores[native] = {
            "source_bars": len(bars), "first_bar": bars[0][0], "last_bar": bars[-1][0],
            "oracle_sha256": hashlib.sha256(actual).hexdigest(),
            "original_vs_oracle": comparison(candidate, reference, native_export, actual),
            "original_first_mismatch": mismatch(candidate, reference),
            "readings": {},
        }
        print(native, len(bars), bars[0][0], bars[-1][0], flush=True)
        for cfg in READINGS:
            trace = diagnostic_stamps(bars) if cfg in (BASELINE, SELECTED) and offset == 0 else None
            sim = simulate(cfg, bars, feats, trace)
            if trace is not None:
                traces[cfg.name] = {str(stamp): state for stamp, state in trace.items()}
            generated = export(sim, bars, indexes)
            score = comparison(sim, reference, generated, actual)
            entry = scores[native]["readings"][cfg.name] = {
                **score, "first_mismatch": mismatch(sim, reference),
            }
            print(f'  {cfg.name}: {score["trades"]}/{score["reference"]} trades, '
                  f'{score["shared_entry_side"]} same time/side, {score["exact_trade"]} exact fills, '
                  f'{score["byte_prefix_rows"]} byte-identical prefix, '
                  f'bytes identical={score["byte_identical"]}, net ${score["net"]:,.2f}', flush=True)
            if cfg == BASELINE:
                entry["vs_native_candidate"] = comparison(sim, candidate, generated, native_export)
                assert generated == native_export, native
                print("    Baseline matches supplied native candidate byte-for-byte.", flush=True)
            if cfg == SELECTED:
                (HERE / f"{native}_replay.csv").write_bytes(generated)
                print("    Selected SHA-256:", score["sim_sha256"], flush=True)
    (HERE / "scores.json").write_text(json.dumps(scores, default=str, indent=2) + "\n")
    (HERE / "bar_trace.json").write_text(json.dumps(traces, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
