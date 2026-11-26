"""Replay captured Auction Translator runs from NinjaTrader volumetric dumps."""
import os
import argparse
import csv
import json
from collections import defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal, ROUND_HALF_UP
from math import sqrt, tanh
from pathlib import Path

ROOT = Path(os.environ.get("ATS_REPLICATION", "/mnt/data/ats-strategies-backtests/2026-11-24-replication")) / "_data"
ORACLES = ROOT / "indicators819"
DUMPS = ROOT / "bardump"
HEADER = ("time,barIdx,score,outcomeDir,outcomeTicks,rangeTicks,barDelta,cumDelta,"
          "buyVol,sellVol,deltaPct,closeLoc,poc,stackBuy,stackSell,absorb,diverge,"
          "vwapDist,valuePos,deltaSh,deltaSl,barString,archetype,setup,high,low,close").split(",")
TICK = 0.25  # NQ instrument specification and dump price grid.


@dataclass(frozen=True)
class Settings:
    version: int = 1
    window: int = 10
    imbalance_ratio: int = 3
    stack_min: int = 3
    setup_lookback: int = 5
    profile_bars: int = 20
    step_delta: int = 300
    step_ticks: int = 6
    arg_decay: float = 0.6
    arg_scale: float = 1.5
    signal_threshold_pct: int = 80
    lead_bars: int = 3
    swing_bars: int = 5


@dataclass(frozen=True)
class Run:
    name: str
    first: str
    last: str
    period: str
    settings: Settings


def captures():
    settings = Settings()
    changes = {
        "decay09": {"arg_decay": 0.9}, "imb2": {"imbalance_ratio": 2},
        "prof50": {"profile_bars": 50}, "scale1": {"arg_scale": 1.0},
        "setup10": {"setup_lookback": 10}, "stack2": {"stack_min": 2},
        "step150": {"step_delta": 150}, "stept3": {"step_ticks": 3},
        "w20": {"window": 20},
        "lead1": {"lead_bars": 1}, "sig60": {"signal_threshold_pct": 60},
        "swing3": {"swing_bars": 3},
    }
    default = Run("at_v1_keyed", "2026-11-01 17:05:00.000",
                  "2026-11-13 15:55:00.000", "Minute5", settings)
    october = Run("at_v1_oct", "2026-09-30 17:05:00.000",
                  "2026-10-14 15:55:00.000", "Minute5", settings)
    tick = Run("at_v1_t1000", "2026-11-01 17:01:06.748",
               "2026-11-13 15:59:50.580", "Tick1000", settings)
    result = [default, october, tick]
    for name in changes:
        result.append(replace(default, name="at_v1_" + name,
                              settings=replace(settings, **changes[name])))
    for run in (default, october):
        result.append(replace(run, name=run.name.replace("_v1_", "_v2_"),
                              settings=replace(settings, version=2)))
    return sorted(result, key=lambda run: run.name)


@dataclass(frozen=True)
class Bar:
    id: int
    time: str
    open: float
    high: float
    low: float
    close: float
    volume: int
    buy: int
    sell: int
    delta: int
    maxdelta: int
    mindelta: int
    cumdelta: int
    deltash: int
    deltasl: int
    poc: float

    @property
    def location(self):
        span = self.high - self.low
        return (self.close - self.low) / span if span else 0.5

    @property
    def delta_share(self):
        return self.delta / self.volume if self.volume else 0.0


def tape(runs):
    spans = defaultdict(set)
    for run in runs:
        spans[run.period].add((run.first, run.last))
    result = {}
    for period, intervals in spans.items():
        stem = DUMPS / ("VOL_NQ_" + period + "_tpl1_20251121")
        bars = []
        with stem.with_name(stem.name + "_bars.csv").open() as source:
            next(source)
            for line in source:
                fields = line.rstrip().split(",")
                if any(first <= fields[1] <= last for first, last in intervals):
                    bars.append(Bar(int(fields[0]), fields[1], *map(float, fields[2:6]),
                                    *map(int, fields[6:15]), float(fields[16])))
        by_time = {bar.time: i for i, bar in enumerate(bars)}
        ladders = {bar.id: [] for bar in bars}
        with stem.with_name(stem.name + "_levels.csv").open() as source:
            next(source)
            for line in source:
                index, rest = line.split(",", 1)
                ladder = ladders.get(int(index))
                if ladder is not None:
                    price, bid, ask = rest.split(",")
                    ladder.append((round(float(price) / TICK), int(bid), int(ask)))
        for run in runs:
            if run.period == period:
                result[run.name] = (bars[by_time[run.first]:by_time[run.last] + 1], ladders)
    return result


def sign(x):
    return (x > 0) - (x < 0)


def load_oracle(run):
    with (ORACLES / (run.name + ".csv")).open(newline="") as source:
        return list(csv.DictReader(source))


def fixed(value, places):
    """NT8 on .NET Framework uses half-up fixed-point and unsigned zero."""
    rounded = Decimal(format(value, ".15g")).quantize(Decimal(1).scaleb(-places),
                                                      rounding=ROUND_HALF_UP)
    return format(rounded if rounded else abs(rounded), f".{places}f")


def token(bar, cfg):
    body = (bar.close - bar.open) / TICK
    move, flow = abs(body), abs(bar.delta)
    if move < cfg.step_ticks and flow < cfg.step_delta:
        return ""
    if flow >= 0.6 * cfg.step_delta and body and sign(body) == -sign(bar.delta):
        return "^"
    side = sign(bar.delta) if flow >= cfg.step_delta / 2 else sign(body)
    strong = move >= 2 * cfg.step_ticks or flow >= 2 * cfg.step_delta
    if side > 0:
        return "B" if strong else "b"
    return ("S" if strong else "s") if side < 0 else ""


def stacks(levels, ratio, minimum):
    buy = sell = buy_run = sell_run = 0
    if not levels:
        return buy, sell
    last_bid = levels[0][1]
    for _, bid, ask in levels[1:]:
        both = last_bid > 0 and ask > 0
        buy_run = buy_run + 1 if both and ask >= ratio * last_bid else 0
        sell_run = sell_run + 1 if both and last_bid >= ratio * ask else 0
        buy += buy_run >= minimum
        sell += sell_run >= minimum
        last_bid = bid
    return buy, sell


def absorption(bar, cfg):
    pressure = 0.10 if cfg.version == 2 else 0.30
    if bar.delta_share >= pressure and bar.location <= 0.40:
        return -1
    if bar.delta_share <= -pressure and bar.location >= 0.60:
        return 1
    return 0


def profile(bars, ladders, i, size):
    if size <= 0 or i < size + 1:
        return 0.0, 0

    window = bars[i-size:i]
    typical = [(p.high + p.low + p.close) / 3 for p in window]
    mean = sum(typical) / size
    deviation = sqrt(sum((price-mean)**2 for price in typical) / size)
    total = sum(p.volume for p in window)
    close = bars[i].close
    distance = (close - sum(p.volume*price for p, price in zip(window, typical)) / total) / deviation if total and deviation else 0.0
    by_tick = {}
    for bar in reversed(window):
        for tick, bid, ask in ladders[bar.id]:
            if bid + ask > 0:
                by_tick[tick] = by_tick.get(tick, 0) + bid + ask
    if not by_tick:
        return distance, 0
    # Stable sorting retains first-seen order (newest bar, low-to-high price).
    target = (7 * sum(by_tick.values()) + 9) // 10
    count = 0
    selected = []
    for tick, volume in sorted(by_tick.items(), key=lambda level: -level[1]):
        selected.append(tick)
        count += volume
        if count >= target:
            break
    return distance, 1 if close > max(selected) * TICK else -1 if close < min(selected) * TICK else 0


def read_setup(bars, i, cfg, absorb, last):
    depth = cfg.setup_lookback
    recent = bars[max(1, i-depth):i]
    if not recent:
        return ""
    bar = bars[i]
    if ((bar.delta <= 0 or absorb < 0) and bar.high > max(p.high for p in recent)
            and ("TOP" not in last or i - last["TOP"] > depth)):
        last["TOP"] = i
        return "TOP"
    if ((bar.delta >= 0 or absorb > 0) and bar.low < min(p.low for p in recent)
            and ("BTM" not in last or i - last["BTM"] > depth)):
        last["BTM"] = i
        return "BTM"
    return ""


def replay(run, bars, ladders, profiles=None):
    cfg = run.settings
    argument = 0.0
    last_setup = {}
    for i in range(2, len(bars)-1):
        bar = bars[i]
        score = 100 * tanh(argument / cfg.arg_scale)
        letter = token(bar, cfg)
        vote = 1 if letter in ("B", "b") else -1 if letter in ("S", "s") else 0
        argument = cfg.arg_decay * argument + vote
        absorb = absorption(bar, cfg)
        setup = read_setup(bars, i, cfg, absorb, last_setup)
        if i < cfg.window + 2:
            continue
        outcome = (bar.close - bars[i-1].close) / TICK
        delta_side = sign(bar.delta)
        diverge = delta_side if sign(outcome) == -delta_side else 0
        buy, sell = stacks(ladders[bar.id], cfg.imbalance_ratio, cfg.stack_min)
        if profiles is None:
            distance, value = profile(bars, ladders, i, cfg.profile_bars)
        else:
            if i not in profiles:
                profiles[i] = profile(bars, ladders, i, cfg.profile_bars)
            distance, value = profiles[i]
        archetype = "DRIVE UP" if vote > 0 else "DRIVE DOWN" if vote < 0 else "BALANCE" if letter == "^" else "—"
        yield (bar.time[:19], str(i+1), fixed(score, 2), str(sign(outcome)), fixed(outcome, 2),
               fixed((bar.high-bar.low)/TICK, 2), str(bar.delta), str(bar.cumdelta),
               str(bar.buy), str(bar.sell), fixed(bar.delta_share, 4), fixed(bar.location, 3),
               fixed(bar.poc, 2), str(buy), str(sell), str(absorb), str(diverge), fixed(distance, 3), str(value),
               str(bar.deltash), str(bar.deltasl), letter, archetype, setup,
               fixed(bar.high, 2), fixed(bar.low, 2), fixed(bar.close, 2))


def render(rows):
    return ("\r\n".join(",".join(row) for row in (HEADER, *rows)) + "\r\n").encode("utf-8")


def compare(run, rows):
    source = (ORACLES / (run.name + ".csv")).read_bytes()
    actual = list(csv.reader(source.decode("utf-8").splitlines()))
    if actual.pop(0) != HEADER:
        raise ValueError(f"{run.name} has a different schema")
    expected_by_idx = {row[1]: row for row in actual}
    predicted_by_idx = {row[1]: row for row in rows}
    if len(expected_by_idx) != len(actual) or len(predicted_by_idx) != len(rows):
        raise ValueError(f"{run.name} has duplicate bar indices")
    columns = dict.fromkeys(HEADER, 0)
    aligned = exact_rows = 0
    details = []
    for idx in sorted(expected_by_idx.keys() | predicted_by_idx.keys(), key=int):
        expected, predicted = expected_by_idx.get(idx), predicted_by_idx.get(idx)
        if expected is None or predicted is None:
            details.append((run.name, idx, (expected or predicted)[0], "(row)",
                            "present" if expected else "missing", "present" if predicted else "missing"))
            continue
        aligned += 1
        exact_rows += expected == list(predicted)
        for field, exp, got in zip(HEADER, expected, predicted):
            columns[field] += exp == got
            if exp != got:
                details.append((run.name, idx, expected[0], field, exp, got))
    return {"rows": len(actual), "generated_rows": len(rows), "aligned_rows": aligned,
            "exact_rows": exact_rows, "byte_identical": source == render(rows),
            "columns": columns}, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="append", choices=[run.name for run in captures()],
                        help="select one or more captures (default: all)")
    parser.add_argument("--emit-dir", type=Path, help="write generated CSVs here")
    parser.add_argument("--report", type=Path, help="write the comparison JSON here")
    parser.add_argument("--mismatches", type=Path, help="write each differing cell and bar index here")
    parser.add_argument("--no-compare", action="store_true", help="generate CSVs using only the bar dumps")
    args = parser.parse_args()
    if args.no_compare and not args.emit_dir:
        parser.error("--no-compare requires --emit-dir")
    runs = [run for run in captures() if not args.run or run.name in args.run]
    data = tape(runs)
    reports, details = {}, []
    profiles = defaultdict(dict)
    if args.emit_dir:
        args.emit_dir.mkdir(parents=True, exist_ok=True)
    for run in runs:
        cache = profiles[run.period, run.first, run.last, run.settings.profile_bars]
        rows = list(replay(run, *data[run.name], profiles=cache))
        if args.emit_dir:
            (args.emit_dir / (run.name + ".csv")).write_bytes(render(rows))
        if not args.no_compare:
            reports[run.name], items = compare(run, rows)
            details.extend(items)
    if args.no_compare:
        return
    report = json.dumps(reports, indent=2) + "\n"
    if args.report:
        args.report.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    if args.mismatches:
        with args.mismatches.open("w", newline="", encoding="utf-8") as output:
            writer = csv.writer(output)
            writer.writerow(("run", "barIdx", "time", "column", "keyed", "independent"))
            writer.writerows(details)


if __name__ == "__main__":
    main()
