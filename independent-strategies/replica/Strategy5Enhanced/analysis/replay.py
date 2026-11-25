"""Rebuild minute bars, score fixed Strategy 5 readings, and replay independently."""
import csv
import hashlib
import json
import math
from collections import Counter
from dataclasses import dataclass, replace
from datetime import datetime, time, timedelta
from itertools import groupby
from pathlib import Path

from profile import ORACLES, session, settings, trades

HERE = Path(__file__).resolve().parent
MINUTE_FILE = HERE.parents[1] / "_data" / "NQ_1min.csv"
DOLLARS_PER_TICK = 5
WARMUP = 300
SESSION_OPEN = time(17)
SESSION_CLOSE = time(16)
STOP = "Stop loss"
TARGET = "Profit target"
MACD = "MACD Exit"
REVERSE = "Close position"
CLOSE = "Exit on session close"


@dataclass(frozen=True)
class Bar:
    stamp: datetime
    open: int
    high: int
    low: int
    close: int
    last: bool


@dataclass(frozen=True)
class Rule:
    cross: str = "lookback"
    inclusive: bool = True
    reversal: str = "first"
    one_use: bool = False
    delay: bool = False
    macd_delay: bool = False
    macd_exit: str = "cross1"
    base: str = "fill"
    touch: bool = False
    activate: bool = True
    order: str = "nearest"
    clamp: bool = True
    open_priority: str = "market"
    close_slip: bool = True
    clamp_close: bool = False


RULES = {
    "original + risk": Rule(),
    "current cross only": Rule(cross="current"),
    "two-bar endpoint": Rule(cross="endpoint"),
    "lookback + current sign": Rule(cross="directional"),
    "strict DS thresholds": Rule(inclusive=False),
    "flat only": Rule(reversal="never"),
    "MACD exit before reversal": Rule(reversal="exit-first"),
    "one use per directional crossover": Rule(one_use=True),
    "skip bracket and MACD exit bars": Rule(delay=True),
    "skip MACD exit bars": Rule(macd_delay=True),
    "opposing cross lookback two": Rule(macd_exit="cross2"),
    "opposing MACD ordering": Rule(macd_exit="ordering"),
    "no MACD exits": Rule(macd_exit="off"),
    "absolute signal-close brackets": Rule(base="signal"),
    "target touch": Rule(touch=True),
    "brackets active next bar": Rule(activate=False),
    "stop first": Rule(order="stop"),
    "target first": Rule(order="target"),
    "no slippage clamping": Rule(clamp=False),
    "gap bracket before market": Rule(open_priority="bracket"),
    "session close without slippage": Rule(close_slip=False),
    "close slippage clamped": Rule(clamp_close=True),
    "nearer extreme, high first on tie": Rule(order="tie-high"),
    "nearer extreme, low first on tie": Rule(order="tie-low"),
    "nearer extreme, toward close on tie": Rule(order="tie-close"),
    "nominal label for data interruption": Rule(),
    "high-first ties + close clamp + nominal interruption": Rule(order="tie-high", clamp_close=True),
}
START_READINGS = ("run dates", "full local prehistory")


def read_minutes():
    with MINUTE_FILE.open(newline="") as stream:
        reader = csv.reader(stream)
        assert next(reader)[:5] == ["time", "open", "high", "low", "close"]
        for row in reader:
            yield datetime.fromisoformat(row[0]), *(round(float(v) * 4) for v in row[1:5])


def build_bars(periods):
    result = {(period, clock): [] for period in periods
              for clock in ("ETH", "wall", "first print", "ETH irregular nominal")}
    for day, minutes in groupby(read_minutes(), key=lambda row: session(row[0])):
        rows = list(minutes)
        eth_open = datetime.combine(day - timedelta(days=1), SESSION_OPEN)
        end = datetime.combine(day, SESSION_CLOSE)
        # In the dump a normal session may lack the 16:00 print. For an observed
        # early close use the last printed minute, as in the 120a replay.
        if rows[-1][0].hour < 15:
            end = rows[-1][0]
        clocks = {
            "ETH": eth_open,
            "wall": datetime.combine(eth_open.date(), time()),
            "first print": rows[0][0] - timedelta(minutes=1),
            "ETH irregular nominal": eth_open,
        }
        for (period, clock), bars in result.items():
            origin = clocks[clock]
            aggregates = []
            for stamp, o, h, l, c in rows:
                minutes_since_origin = (stamp - origin) // timedelta(minutes=1)
                slot = (minutes_since_origin + period - 1) // period
                if not aggregates or slot != aggregates[-1][0]:
                    aggregates.append([slot, o, h, l, c])
                else:
                    row = aggregates[-1]
                    row[2], row[3], row[4] = max(h, row[2]), min(l, row[3]), c
            for j, (slot, o, h, l, c) in enumerate(aggregates):
                nominal = origin + timedelta(minutes=slot * period)
                label = nominal if clock == "ETH irregular nominal" and end.minute % 15 else min(end, nominal)
                bars.append(Bar(label, o, h, l, c, j == len(aggregates) - 1))
    return result


def ema(values, period):
    a = 2.0 / (1 + period)
    out = [values[0]]
    for v in values[1:]:
        out.append(a * v + (1 - a) * out[-1])
    return out


def nt_sma(values, period):
    out = []
    total = 0.0
    for i, v in enumerate(values):
        total = total + v - (values[i - period] if i >= period else 0.0)
        out.append(total / min(i + 1, period))
    return out


def nt_rsi(values, period):
    gains = [0.0] + [max(b - a, 0.0) for a, b in zip(values, values[1:])]
    losses = [0.0] + [max(a - b, 0.0) for a, b in zip(values, values[1:])]
    out = [0.0] * len(values)
    a = b = 0.0
    for i in range(max(1, period - 1), len(values)):
        if i == period - 1:
            a = sum(gains[:period]) / period
            b = sum(losses[:period]) / period
        else:
            a = (a * (period - 1) + gains[i]) / period
            b = (b * (period - 1) + losses[i]) / period
        out[i] = 100 if b == 0 else 100 - 100 / (1 + a / b)
    return out


def stochastic(values, period):
    out = []
    for i, v in enumerate(values):
        window = values[max(0, i - period + 1):i + 1]
        lo, hi = min(window), max(window)
        if math.isclose(hi, lo, rel_tol=1e-15, abs_tol=1e-15):
            out.append(out[-1] if out else 50.0)
        else:
            out.append(min(100.0, max(0.0, 100 * (v - lo) / (hi - lo))))
    return out


def fingerprint(rows):
    """Order-sensitive checksum of the execution columns available to both engines."""
    payload = json.dumps(list(rows), separators=(",", ":"), default=str).encode()
    return hashlib.sha256(payload).hexdigest()


def indicators(bars, panel):
    close = [b.close / 4 for b in bars]
    line = [f - s for f, s in zip(ema(close, int(panel["MACDFast"])), ema(close, int(panel["MACDSlow"])))]
    hist = [m - a for m, a in zip(line, ema(line, int(panel["MACDSmooth"])))]
    spread = [f - s for f, s in zip(ema(close, int(panel["RSSPeriod"])), ema(close, int(panel["RSSSmooth"])))]
    rss = nt_sma(nt_rsi(spread, int(panel["RSSSignal"])), 5)  # fixed SMA in the open @RSS.cs
    p2 = ema(stochastic(rss, int(panel["DSPeriod"])), 3)
    ds = ema(stochastic(p2, int(panel["DSPeriod"])), 3)
    return hist, ds


class Replay:
    def __init__(self, bars, panel, oracle, entry_start):
        self.bars = bars
        self.panel = panel
        self.oracle = oracle
        self.index = {b.stamp: i for i, b in enumerate(bars)}
        self.entry_start = entry_start
        self.slip = int(panel["Slippage"])
        self.stop = int(panel["StopLossTicks"])
        self.target = int(panel["TakeProfitTicks"])
        self.lookback = int(panel["CrossoverBars"])
        self.hist, self.ds = indicators(bars, panel)
        self.cross = [0] + [
            1 if a < 0 < b else -1 if a > 0 > b else 0
            for a, b in zip(self.hist, self.hist[1:])
        ]

    def read_signals(self, rule):
        out = [0] * len(self.bars)
        use_id = [None] * len(self.bars)
        upper, lower = float(self.panel["DSUpperThreshold"]), float(self.panel["DSLowerThreshold"])
        for i in range(max(self.lookback, self.entry_start), len(out)):
            ds = self.ds[i]
            side = 1 if ds > upper or (rule.inclusive and ds == upper) else (
                -1 if ds < lower or (rule.inclusive and ds == lower) else 0)
            if side == 0:
                continue
            hist = self.hist[i]
            crossings = [j for j in range(i, i - self.lookback, -1) if self.cross[j] == side]
            if rule.cross == "current":
                ok = self.cross[i] == side
            elif rule.cross == "endpoint":
                ok = hist * side > 0 and self.hist[i - self.lookback] * side <= 0
            elif rule.cross == "directional":
                ok = crossings and hist * side > 0
            else:
                ok = bool(crossings)
            if ok:
                out[i] = side
                use_id[i] = crossings[0] if crossings else i
        return out, use_id

    def opposing(self, i, side, rule):
        if rule.macd_exit == "cross1":
            return self.cross[i] == -side
        if rule.macd_exit == "cross2":
            return -side in self.cross[max(0, i - self.lookback + 1):i + 1]
        if rule.macd_exit == "ordering":
            return self.hist[i] * side < 0
        return False

    def reversible(self, i, side, signals, rule):
        return (signals[i] == -side and rule.reversal != "never"
                and (rule.reversal == "first" or not self.opposing(i, side, rule)))

    def eligible_entries(self, rule, signals, ids, first):
        counts = Counter()
        examples = []
        for a, b in zip(self.oracle, self.oracle[1:]):
            prev_entry, x, e = (self.index.get(stamp) for stamp in (a[6], a[7], b[6]))
            if x is None or e is None or prev_entry is None or prev_entry < first:
                continue
            counts["total"] += 1
            search = x
            if a[9] == REVERSE and x and self.reversible(x - 1, a[2], signals, rule):
                search = x - 1
            if rule.delay or (rule.macd_delay and a[9] == MACD):
                search = max(search, x + 1 if a[9] in (STOP, TARGET, MACD) else x)
            used = ids[prev_entry - 1]
            predicted = None
            for i in range(search, len(self.bars) - 1):
                if self.bars[i].last or not signals[i] or (rule.one_use and used == ids[i]):
                    continue
                predicted = i + 1, signals[i]
                break
            if predicted == (e, b[2]):
                counts["exact"] += 1
            elif len(examples) < 10:
                examples.append((b[0], b[6], b[2], None if predicted is None else (
                    self.bars[predicted[0]].stamp, predicted[1]), a[9]))
        return counts, examples

    def market(self, bar, side, rule):
        price = bar.open + side * self.slip
        if rule.clamp:
            return min(price, bar.high) if side == 1 else max(price, bar.low)
        return price

    def levels(self, side, fill, ep, rule):
        base = ep if rule.base == "fill" else self.bars[fill - 1].close
        return base - side * self.stop, base + side * self.target

    def session_exit(self, bar, side, rule):
        price = bar.close - side * self.slip * rule.close_slip
        return min(bar.high, max(bar.low, price)) if rule.clamp_close else price

    def hit_bracket(self, bar, side, stop, target, on_entry, rule, gaps_only=False):
        o, h, l = bar.open * side, bar.high * side, bar.low * side
        hi, lo = max(h, l), min(h, l)
        sl, tl = stop * side, target * side

        def stop_price(price):
            slipped = price - self.slip
            return side * (max(lo, slipped) if rule.clamp else slipped)

        if not on_entry:
            if o <= sl:
                return stop_price(o), STOP
            if o > tl or (rule.touch and o == tl):
                return side * o, TARGET
        if gaps_only:
            return None
        stopped = lo <= sl
        targeted = hi > tl or (rule.touch and hi == tl)
        if stopped and targeted:
            toward_target = {"tie-high": side == 1, "tie-low": side == -1,
                             "tie-close": bar.close * side > o}.get(rule.order, False)
            target_first = rule.order == "target" or (
                rule.order != "stop" and (hi - o < o - lo or (hi - o == o - lo and toward_target)))
            return (target, TARGET) if target_first else (stop_price(sl), STOP)
        if stopped:
            return stop_price(sl), STOP
        return (target, TARGET) if targeted else None

    def search_exit(self, fill, side, ep, rule, signals):
        stop, target = self.levels(side, fill, ep, rule)
        pending = None
        for i in range(fill, len(self.bars)):
            bar = self.bars[i]
            if pending:
                if rule.open_priority == "bracket":
                    br = self.hit_bracket(bar, side, stop, target, False, rule, gaps_only=True)
                    if br:
                        return i, *br
                return i, self.market(bar, -side, rule), pending
            if i > fill or rule.activate:
                br = self.hit_bracket(bar, side, stop, target, i == fill, rule)
                if br:
                    return i, *br
            if bar.last:
                return i, self.session_exit(bar, side, rule), CLOSE
            if self.reversible(i, side, signals, rule):
                pending = REVERSE
            elif self.opposing(i, side, rule):
                pending = MACD
        return None

    def score_exits(self, rule, signals, first):
        totals = Counter()
        exact = Counter()
        misses = []
        for t in self.oracle:
            fill, x = self.index.get(t[6]), self.index.get(t[7])
            if fill is None or x is None or fill < first:
                continue
            side, ep, xp, name = t[2], t[4], t[5], t[9]
            totals[name] += 1
            actual = (x, xp, name)
            found = self.search_exit(fill, side, ep, rule, signals)
            if found == actual:
                exact[name] += 1
            else:
                misses.append((t[0], t[6], side, t[7], ep, xp, name, None if found is None else (
                    self.bars[found[0]].stamp, found[1], found[2])))
        return totals, exact, misses

    def simulate(self, rule, signals, ids):
        results = []
        position = None
        pending = 0
        last_use = None
        exit_code = None
        for i, bar in enumerate(self.bars):
            gone = None
            if exit_code:
                _, side, _, stop, target = position
                br = (self.hit_bracket(bar, side, stop, target, False, rule, gaps_only=True)
                      if rule.open_priority == "bracket" else None)
                gone = br if br else (self.market(bar, -side, rule), exit_code)
                results.append((*position[:3], i, *gone))
                position = None
                exit_code = None
            if pending:
                ep = self.market(bar, pending, rule)
                position = i, pending, ep, *self.levels(pending, i, ep, rule)
                pending = 0
            if position:
                fill, side, ep, stop, target = position
                if fill < i or rule.activate:
                    br = self.hit_bracket(bar, side, stop, target, i == fill, rule)
                    if br:
                        results.append((*position[:3], i, *br))
                        position = None
                        gone = br
            if bar.last:
                if position:
                    results.append((*position[:3], i, self.session_exit(bar, position[1], rule), CLOSE))
                    position = None
                continue
            sig = signals[i]
            allowed = sig and (not rule.one_use or ids[i] != last_use)
            if position:
                side = position[1]
                if allowed and self.reversible(i, side, signals, rule):
                    pending, last_use, exit_code = sig, ids[i], REVERSE
                elif self.opposing(i, side, rule):
                    exit_code = MACD
            elif allowed:
                if gone and (rule.delay or (rule.macd_delay and gone[1] == MACD)):
                    continue
                pending, last_use = sig, ids[i]
        return results

    def free_score(self, results, first):
        oo = {(self.index[t[6]], t[2]): t for t in self.oracle if t[6] in self.index and self.index[t[6]] >= first}
        ss = {(s[0], s[1]): s for s in results if s[0] >= first}
        shared = set(oo) & set(ss)
        same = [k for k in shared if (
            ss[k][2], self.bars[ss[k][3]].stamp, ss[k][4], ss[k][5]
        ) == (oo[k][4], oo[k][7], oo[k][5], oo[k][9])]
        oracle_rows = [
            (t[6], t[7], t[2], t[3], t[4], t[5], t[8], t[9], t[10], t[11])
            for t in oo.values()
        ]
        model_rows = [
            (self.bars[f].stamp, self.bars[x].stamp, side, 1, ep, xp,
             "Long" if side > 0 else "Short", label, float(side * (xp - ep) * DOLLARS_PER_TICK), 0.0)
            for f, side, ep, x, xp, label in ss.values()
        ]
        return {
            "shared": len(shared), "identical": len(same), "oracle": len(oo), "sim": len(ss),
            "recall": len(shared) / len(oo), "precision": len(shared) / len(ss) if ss else 0,
            "identical_pct": 100 * len(same) / len(oo),
            "net_sim": sum(s[1] * (s[4] - s[2]) * DOLLARS_PER_TICK for s in ss.values()),
            "net_oracle": sum(t[10] for t in oo.values()),
            "oracle_execution_sha256": fingerprint(oracle_rows),
            "sim_execution_sha256": fingerprint(model_rows),
        }, sorted(oo[k][0] for k in set(oo) - set(ss)), sorted((self.bars[k[0]].stamp, k[1]) for k in set(ss) - set(oo))


def alignment(bars, oracle, slip):
    ix = {b.stamp: b for b in bars}
    found = [t for t in oracle if t[6] in ix]
    deltas = Counter()
    for t in found:
        b = ix[t[6]]
        raw = b.open + t[2] * slip
        clamped = min(raw, b.high) if t[2] == 1 else max(raw, b.low)
        deltas[t[4] - clamped] += 1
    return len(found), len([t for t in oracle if t[7] in ix]), deltas


def output_run(data, label):
    oracle = trades(ORACLES[label])
    panel = settings(ORACLES[label])
    p = int(panel["bar_value"])
    start = datetime.strptime(panel["from"], "%m/%d/%Y").date()
    end = datetime.strptime(panel["to"], "%m/%d/%Y").date()
    limit = int(panel["BarsRequiredToTrade"])
    clocks = {}
    for clock in ("ETH", "wall", "first print", "ETH irregular nominal"):
        align = alignment(data[p, clock], oracle, int(panel["Slippage"]))
        clocks[clock] = {"entry_stamps": align[0], "exit_stamps": align[1],
                         "entry_prices": align[2][0], "oracle": len(oracle)}
        print(f"alignment {clock}: entry stamps {align[0]}/{len(oracle)}, exit stamps {align[1]}/{len(oracle)}, entry price errors in ticks {align[2].most_common(10)}")
    all_bars = [b for b in data[p, "ETH"] if session(b.stamp) <= end]
    run_bars = [b for b in all_bars if session(b.stamp) >= start]
    nominal_bars = [b for b in data[p, "ETH irregular nominal"] if start <= session(b.stamp) <= end]
    print(f"run bar coverage {len(run_bars)}: {run_bars[0].stamp} .. {run_bars[-1].stamp}; first eligible signal {run_bars[limit].stamp}")
    report = {"clock controls": clocks}
    for seed in START_READINGS:
        bars = run_bars if seed == "run dates" else all_bars
        prefix = len(bars) - len(run_bars)
        baseline = Replay(bars, panel, oracle, prefix + limit)
        nominal = Replay(nominal_bars, panel, oracle, limit) if seed == "run dates" else None
        first = WARMUP + prefix
        print(f"seed: {seed}. Stable-score start {bars[first].stamp}")
        variants = RULES if seed == "run dates" else {"original + risk": Rule()}
        for name, rule in variants.items():
            replay = nominal if "nominal" in name else baseline
            signals, ids = replay.read_signals(rule)
            ec, entry_misses = replay.eligible_entries(rule, signals, ids, first)
            xt, xe, exit_misses = replay.score_exits(rule, signals, first)
            s, orphans, extras = replay.free_score(replay.simulate(rule, signals, ids), first)
            entry = f"{ec['exact']}/{ec['total']}"
            exits = f"{sum(xe.values())}/{sum(xt.values())}"
            key = name if seed == "run dates" else seed
            report[key] = {"conditional_entry_exact": entry, "exit_model_exact": exits,
                           "exit_totals": dict(xt), "exit_exact_by_name": dict(xe), **s}
            print(f"  {name}: conditional={entry}, exit={exits}, "
                  f"shared {s['shared']}/{s['oracle']} oracle and {s['sim']} sim, "
                  f"identical {s['identical']}, P&L {s['net_sim']} vs {s['net_oracle']}")
            if name in ("original + risk", "high-first ties + close clamp + nominal interruption"):
                print(f"    conditional misses: {entry_misses}")
                print(f"    exits by name: {xe} / {xt}; examples of price/timing/reason deviations: {exit_misses[:12]}")
                print(f"    first oracle-only trade indices: {orphans[:15]}; first simulated-only entries: {extras[:12]}")
                if seed == "run dates":
                    full_entry, _ = replay.eligible_entries(rule, signals, ids, 0)
                    ft, fx, _ = replay.score_exits(rule, signals, 0)
                    full, _, _ = replay.free_score(replay.simulate(rule, signals, ids), 0)
                    full_key = "full window baseline" if name == "original + risk" else "full window combined"
                    report[full_key] = {
                        "conditional_entry_exact": f"{full_entry['exact']}/{full_entry['total']}",
                        "exit_model_exact": f"{sum(fx.values())}/{sum(ft.values())}", **full,
                    }
                    print("    full window:", report[full_key])
    return report


if __name__ == "__main__":
    from sys import argv

    labels = argv[1:] or ["minute15", "minute44"]
    bars = build_bars([int(settings(ORACLES[key])["bar_value"]) for key in labels])
    reports = {}
    for key in labels:
        print(f"\n{key}")
        reports[key] = output_run(bars, key)
    (HERE / "scores.json").write_text(json.dumps(reports, indent=2) + "\n")
