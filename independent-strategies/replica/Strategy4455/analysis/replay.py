"""Fixed-reading replay of the June 4455 strategy using only bars and oracle trades.

All trading numbers are the supplied panel or Analyzer defaults. The local OHLC
path model approximates NT Standard fills. Native NinjaScript delegates fills to NT.
"""
import csv
import json
from collections import Counter, deque
from datetime import datetime, timedelta
from itertools import product
from pathlib import Path
from typing import NamedTuple

from census import NQ, ORACLES, read_trades, session_day

HERE = Path(__file__).resolve().parent
WINDOWS = {'doc5': (5, datetime(2019, 1, 1)), 'cmp15': (15, datetime(2023, 1, 1)),
           'key5': (5, datetime(2025, 11, 1))}
MACD_FAST, MACD_SLOW, MACD_SMOOTH, CROSSOVER = 12, 26, 9, 2
ADX_PERIOD, ADX_THRESH, ADX_RISE = 14, 25, 2
RSS_FAST, RSS_SLOW, RSS_LENGTH, RSS_SMA = 10, 40, 5, 5
DS_PERIOD, DS_LOW, DS_HIGH, DS_EMA = 10, 10, 90, 3
TICK, POINT_VALUE, STOP, TARGET, SLIP = 0.25, 20, 40, 80, 2
REQUIRED, WARMUP = 50, 300
STOP_NAME, TARGET_NAME = 'Stop loss', 'Profit target'
CLOSE, MACD_EXIT, REVERSE = 'Exit on session close', 'MACD Exit', 'Close position'
BASE_ENTRY = ('cross2', 'rise2', 'and')
ENTRY_RULES = tuple(product(('cross2', 'cross1', 'endpoint2'), ('rise2', 'rise1'), ('and',))) + (
    ('cross2', 'rise2', 'any'), ('cross2', 'rise2', 'adx'), ('cross2', 'rise2', 'ds'))
POSITION_RULES = ('reverse-first', 'exit-first', 'flat-only')
EXIT_CROSSES = ('cross1', 'cross2')
BRACKET_BASES = ('fill', 'signal-close')
COLLISIONS = ('nearest-extreme', 'stop-first', 'target-first')


class Bar(NamedTuple):
    time: datetime
    open: int
    high: int
    low: int
    close: int
    last: bool


class Position(NamedTuple):
    bar: int
    side: int
    price: int
    stop: int
    target: int


class Fill(NamedTuple):
    entry: int
    exit: int
    side: int
    entry_price: int
    exit_price: int
    name: str


def build_bars(path):
    """Build 5/15-minute ETH bars. Both periods align to 17:00 Central."""
    series = {5: [], 15: []}
    working = {5: [], 15: []}
    session = None
    last_time = None

    def flush(period, timestamp, last):
        bucket = working[period]
        if not bucket:
            if last and series[period]:
                series[period][-1] = series[period][-1]._replace(last=True)
            return
        end, o, h, l, c = bucket
        series[period].append(Bar(min(end, timestamp) if last else end, o, h, l, c, last))
        working[period] = []

    def close_session(timestamp):
        # The supplied dump ends one minute before the final regular close.
        if timestamp.hour == 15 and timestamp.minute == 59:
            timestamp += timedelta(minutes=1)
        for period in series:
            flush(period, timestamp, True)

    with path.open(newline='') as f:
        rows = csv.reader(f)
        next(rows)  # This file has a header. The trade exports do not.
        for stamp, o, h, l, c, _ in rows:
            t = datetime.fromisoformat(stamp)
            if (t.hour == 16 and t.minute > 0) or (t.hour == 17 and t.minute == 0):
                continue
            day = session_day(t)
            if day != session:
                if last_time is not None:
                    close_session(last_time)
                session = day
            last_time = t
            o, h, l, c = (round(float(x) / TICK) for x in (o, h, l, c))
            for period, bucket in working.items():
                end = t + timedelta(minutes=(-t.minute) % period)
                if bucket and end != bucket[0]:
                    flush(period, t, False)
                    bucket = working[period]
                if not bucket:
                    bucket.extend((end, o, h, l, c))
                else:
                    bucket[2] = max(bucket[2], h)
                    bucket[3] = min(bucket[3], l)
                    bucket[4] = c
        close_session(last_time)
    return series


def ema(series, period):
    a = 2 / (1 + period)
    result = [series[0]]
    for v in series[1:]:
        result.append(a * v + (1 - a) * result[-1])
    return result


def rsi(series, period):
    gains, losses = [0], [0]
    for old, new in zip(series, series[1:]):
        gains.append(max(new - old, 0))
        losses.append(max(old - new, 0))
    up, down = sum(gains[:period]) / period, sum(losses[:period]) / period
    out = [0.0] * (period - 1)
    for i in range(period - 1, len(series)):
        if i >= period:
            up = (up * (period - 1) + gains[i]) / period
            down = (down * (period - 1) + losses[i]) / period
        out.append(100.0 if down == 0 else 100 - 100 / (1 + up / down))
    return out


def sma(series, period):
    total, window, out = 0, deque(), []
    for v in series:
        total += v
        window.append(v)
        if len(window) > period:
            total -= window.popleft()
        out.append(total / len(window))
    return out


def normalize(series, period):
    result = [50.0]
    for i in range(1, len(series)):
        window = series[max(0, i + 1 - period):i + 1]
        low = min(window)
        span = max(window) - low
        result.append(result[-1] if abs(span) < 1e-12 else min(100, max(0, 100 * (series[i] - low) / span)))
    return result


def nt_indicators(bars):
    close = [b.close * TICK for b in bars]
    macd = [x - y for x, y in zip(ema(close, MACD_FAST), ema(close, MACD_SLOW))]
    diff = [x - y for x, y in zip(macd, ema(macd, MACD_SMOOTH))]
    spread = [x - y for x, y in zip(ema(close, RSS_FAST), ema(close, RSS_SLOW))]
    rss = sma(rsi(spread, RSS_LENGTH), RSS_SMA)
    ds = ema(normalize(ema(normalize(rss, DS_PERIOD), DS_EMA), DS_PERIOD), DS_EMA)
    adx = [50.0]
    tr, plus, minus = bars[0].high - bars[0].low, 0, 0
    for i, (a, b) in enumerate(zip(bars, bars[1:]), 1):
        if i >= ADX_PERIOD:
            tr -= tr / ADX_PERIOD
            plus -= plus / ADX_PERIOD
            minus -= minus / ADX_PERIOD
        tr += max(abs(b.low - a.close), b.high - b.low, abs(b.high - a.close))
        up, down = b.high - a.high, a.low - b.low
        plus += max(up, 0) if up > down else 0
        minus += max(down, 0) if down > up else 0
        dip, dim = (100 * plus / tr, 100 * minus / tr) if tr else (0, 0)
        adx.append(50 if not dip + dim else ((ADX_PERIOD - 1) * adx[-1] + 100 * abs(dip - dim) / (dip + dim)) / ADX_PERIOD)
    return diff, adx, ds


def crossover_sets(diff):
    flags = {mode: [frozenset()] * len(diff) for mode in ('cross1', 'cross2', 'endpoint2')}
    for i in range(2, len(diff)):
        now, prev, old = diff[i], diff[i - 1], diff[i - CROSSOVER]
        for mode, a, b in (('cross1', now, prev), ('endpoint2', now, old)):
            flags[mode][i] = frozenset(d for d in (1, -1) if d * a > 0 and d * b <= 0)
        flags['cross2'][i] = flags['cross1'][i] | flags['cross1'][i - 1]
    return flags


def signals(flags, adx, ds, rule):
    cross, rise, mode = rule
    lag = ADX_RISE if rise == 'rise2' else 1
    out = [frozenset()] * lag
    for i in range(lag, len(ds)):
        trend = adx[i] > ADX_THRESH and adx[i] > adx[i - lag]
        directions = set()
        for d in flags[cross][i]:
            momentum = ds[i] >= DS_HIGH if d == 1 else ds[i] <= DS_LOW
            if {'and': trend and momentum, 'any': trend or momentum, 'adx': trend, 'ds': momentum}[mode]:
                directions.add(d)
        out.append(frozenset(directions))
    return out


def market(bar, side, slip=SLIP, clamp=True, use_close=False):
    raw = (bar.close if use_close else bar.open) + side * slip
    return within_bar(bar, raw, side) if clamp else raw


def within_bar(bar, price, direction):
    return min(price, bar.high) if direction == 1 else max(price, bar.low)


def position(side, i, price, bars, base):
    anchor = price if base == 'fill' else bars[i - 1].close
    return Position(i, side, price, anchor - side * STOP, anchor + side * TARGET)


def bracket(bar, p, collision, clamp=True, touch=False):
    side = p.side
    bad, good = (bar.low, bar.high) if side == 1 else (bar.high, bar.low)
    if side * (bar.open - p.stop) <= 0:
        price = bar.open - side * SLIP
        return (within_bar(bar, price, -side) if clamp else price), STOP_NAME
    if side * (bar.open - p.target) > 0:
        return bar.open, TARGET_NAME
    stopped = side * (bad - p.stop) <= 0
    target_diff = side * (good - p.target)
    reached = target_diff >= 0 if touch else target_diff > 0
    target_first = collision == 'target-first' or (
        collision == 'nearest-extreme' and abs(bar.open - good) < abs(bar.open - bad))
    if reached and (not stopped or target_first):
        return p.target, TARGET_NAME
    if stopped:
        price = p.stop - side * SLIP
        return (within_bar(bar, price, -side) if clamp else price), STOP_NAME
    return None


def action(side, signal, exit_flags, mode):
    if side == 0:
        return (1 if 1 in signal else -1, 'entry') if signal else (0, '')
    rev = -side in signal and mode != 'flat-only'
    macd = -side in exit_flags
    if rev and (mode == 'reverse-first' or not macd):
        return -side, REVERSE
    if macd:
        return 0, MACD_EXIT
    return side, ''


def run(bars, signal, exit_flags, start, *, mode='reverse-first', base='fill', collision='nearest-extreme',
        clamp=True, touch=False, close_clamp=True, session_first=False):
    p, pending, result = None, None, []
    for i in range(start, len(bars)):
        bar = bars[i]
        if pending:
            d, name = pending
            if p:
                result.append(Fill(p.bar, i, p.side, p.price, market(bar, -p.side, clamp=clamp), name))
            p = position(d, i, market(bar, d, clamp=clamp), bars, base) if d else None
            pending = None
        if p:
            hit = bracket(bar, p, collision, clamp, touch)
            if bar.last and (session_first or not hit):
                hit = (market(bar, -p.side, clamp=close_clamp, use_close=True), CLOSE)
            if hit:
                price, name = hit
                result.append(Fill(p.bar, i, p.side, p.price, price, name))
                p = None
        if not bar.last:
            d, name = action(p.side if p else 0, signal[i], exit_flags[i], mode)
            if name:
                pending = (d, name)
    return result


def entry_condition(bars, indexed, signal, exit_flags, mode):
    results, miss = Counter(), []
    for (pe, px, previous), (e, x, oracle) in zip(indexed, indexed[1:]):
        side = oracle[2]
        # A reversing entry is submitted while the prior position is still open.
        first = px - 1 if previous[9] == REVERSE else px
        pred = None
        for i in range(first, e):
            if bars[i].last:
                continue
            if i < px:
                d, name = action(previous[2], signal[i], exit_flags[i], mode)
                if name != REVERSE:
                    continue
            else:
                d, _ = action(0, signal[i], exit_flags[i], mode)
            if d:
                pred = (i + 1, d)
                break
        kind = 'exact' if pred == (e, side) else 'early' if pred and pred[0] < e else 'wrong-side' if pred else 'missed'
        results[kind] += 1
        if kind != 'exact':
            miss.append((oracle[0], bars[e].time, side, kind, bars[pred[0]].time if pred else '', pred[1] if pred else ''))
    return results, miss


def predicted_exit(bars, p, signal, exit_flags, mode, collision, clamp, touch, close_clamp, session_first):
    pending = ''
    for i in range(p.bar, len(bars)):
        bar = bars[i]
        if pending:
            return i, market(bar, -p.side, clamp=clamp), pending
        hit = bracket(bar, p, collision, clamp, touch)
        if bar.last and (session_first or not hit):
            hit = (market(bar, -p.side, clamp=close_clamp, use_close=True), CLOSE)
        if hit:
            return i, *hit
        _, pending = action(p.side, signal[i], exit_flags[i], mode)
    return None


def exits_condition(bars, indexed, signal, exit_flags, *, mode='reverse-first', base='fill',
                    collision='nearest-extreme', clamp=True, touch=False, close_clamp=True, session_first=False):
    counts, types, misses = Counter(), {}, []
    for e, x, t in indexed:
        ep, xp = round(t[4] / TICK), round(t[5] / TICK)
        typ = t[9]
        p = position(t[2], e, ep, bars, base)
        predicted = predicted_exit(bars, p, signal, exit_flags, mode, collision, clamp, touch, close_clamp, session_first)
        correct = predicted == (x, xp, typ)
        counts['exact'] += correct
        counts['time'] += predicted is not None and predicted[0] == x
        counts['price'] += predicted is not None and predicted[1] == xp
        counts['name'] += predicted is not None and predicted[2] == typ
        sub = types.setdefault(typ, Counter())
        sub['exact'] += correct
        sub['total'] += 1
        if not correct:
            actual_exit = (bars[x].time, xp * TICK, typ)
            pred_exit = (bars[predicted[0]].time, predicted[1] * TICK, predicted[2]) if predicted else ('', '', '')
            misses.append((t[0], t[6], t[2], t[4], *actual_exit, *pred_exit))
    return counts, types, misses


def compare(bars, trades, results, cutoff):
    local = [t for t in trades if t[6] >= cutoff]
    results = [r for r in results if bars[r.entry].time >= cutoff]
    by_entry = {(t[6], t[2]): t for t in local}
    shares, entry_fills, identical, net = 0, 0, 0, 0
    differences = []
    for f in results:
        e, x, d, ep, xp, label = f
        entry = bars[e].time
        net += (xp - ep) * d * TICK * POINT_VALUE
        if (entry, d) in by_entry:
            t = by_entry.pop((entry, d))
            shares += 1
            entry_fills += t[4] == ep * TICK
            if (t[4], t[5], t[7], t[9]) == (ep * TICK, xp * TICK, bars[x].time, label):
                identical += 1
                continue
            differences.append(('different fill/exit', t[0], entry, d, t[4], t[7], t[5], t[9], ep * TICK, bars[x].time, xp * TICK, label))
        else:
            differences.append(('sim only', '', entry, d, '', '', '', '', ep * TICK, bars[x].time, xp * TICK, label))
    differences.extend(('oracle only', t[0], t[6], t[2], t[4], t[7], t[5], t[9], '', '', '', '') for t in by_entry.values())
    return dict(oracle=len(local), sim=len(results), shared=shares, entry_fills=entry_fills, identical=identical,
                net_sim=net, net_oracle=sum(t[10] for t in local)), differences


def write_csv(path, fields, rows):
    with path.open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(fields)
        w.writerows(rows)


def main():
    all_bars = build_bars(NQ)
    cross_flags = {}
    for period, bars in all_bars.items():
        diff, adx, ds = nt_indicators(bars)
        cross_flags[period] = crossover_sets(diff), adx, ds
    results, readings = {}, []
    for name, path in ORACLES.items():
        period, run_start = WINDOWS[name]
        bars = all_bars[period]
        flags, adx, ds = cross_flags[period]
        trades = read_trades(path)
        idx = {b.time: i for i, b in enumerate(bars)}
        start = max(WARMUP if name == 'doc5' else 0, next(i for i,b in enumerate(bars) if b.time >= run_start) + REQUIRED)
        cutoff = bars[start + 1].time
        indexed = [(idx[t[6]], idx[t[7]], t) for t in trades if t[6] >= cutoff and t[6] in idx and t[7] in idx]
        mapped = [t for t in trades if t[6] >= cutoff]
        print(f'\n{name} | {len(bars)} bars {bars[0].time} through {bars[-1].time} | evaluation start {cutoff}')
        print('mapped entries and exits', len(indexed), '/', len(mapped), 'missing stamps',
              [t[0] for t in mapped if t[6] not in idx or t[7] not in idx])
        for clamp in (True, False):
            matches = sum(t[4] == TICK * market(bars[e], t[2], clamp=clamp) for e,x,t in indexed)
            print('oracle entry fill at next open, clamp', clamp, matches, '/', len(indexed))
            label = 'next-open/slippage-' + ('bounded' if clamp else 'unbounded')
            readings.append((name, 'entry fill', label, f'{matches}/{len(indexed)} exact entry fills'))
        pairs = len(indexed) - 1
        book = {rule: signals(flags, adx, ds, rule) for rule in ENTRY_RULES}
        for rule, signal in book.items():
            score, _ = entry_condition(bars, indexed, signal, flags['cross1'], 'reverse-first')
            signal_hits = sum(t[2] in signal[e - 1] for e, x, t in indexed)
            print('entry', rule, f"{score['exact']}/{pairs}", dict(score), 'signal coverage', f'{signal_hits}/{len(indexed)}')
            readings.append((name, 'entry', '/'.join(rule), f"{score['exact']}/{pairs} conditional, {signal_hits}/{len(indexed)} signal coverage"))
        requirements = Counter()
        for e, _, t in indexed:
            i, side = e - 1, t[2]
            requirements['cross1'] += side in flags['cross1'][i]
            requirements['cross2'] += side in flags['cross2'][i]
            requirements['adx>25'] += adx[i] > ADX_THRESH
            requirements['rise1'] += adx[i] > adx[i - 1]
            requirements['rise2'] += adx[i] > adx[i - ADX_RISE]
            requirements['DS'] += ds[i] >= DS_HIGH if side == 1 else ds[i] <= DS_LOW
        print('individual oracle signal requirements', dict(requirements))
        signal = book[BASE_ENTRY]
        for mode, cross in product(POSITION_RULES, EXIT_CROSSES):
            ent, _ = entry_condition(bars, indexed, signal, flags[cross], mode)
            ex, types, _ = exits_condition(bars, indexed, signal, flags[cross], mode=mode)
            score = f"{ent['exact']}/{pairs} conditional entries; {ex['exact']}/{len(indexed)} conditional exits"
            print('position', mode, cross, score, {k: v['exact'] for k,v in types.items()})
            readings.append((name, 'position', mode + '/' + cross, score))
        default = dict(base='fill', collision='nearest-extreme', clamp=True, touch=False, close_clamp=True, session_first=False)
        exit_models = [(f'{base}/{collision}', dict(default, base=base, collision=collision)) for base, collision in product(BRACKET_BASES, COLLISIONS)]
        for field in ('clamp', 'touch', 'close_clamp', 'session_first'):
            exit_models.append((field + '=' + str(not default[field]), dict(default, **{field: not default[field]})))
        for label, model in exit_models:
            ex, types, _ = exits_condition(bars, indexed, signal, flags['cross1'], **model)
            print('fill', label, f"{ex['exact']}/{len(indexed)}", dict(ex), {k: v['exact'] for k,v in types.items()})
            readings.append((name, 'fill', label, f"{ex['exact']}/{len(indexed)} conditional exits"))
        entry, entry_misses = entry_condition(bars, indexed, signal, flags['cross1'], 'reverse-first')
        ex, types, exit_misses = exits_condition(bars, indexed, signal, flags['cross1'], **default)
        simulation = run(bars, signal, flags['cross1'], start, **default)
        summary, diffs = compare(bars, trades, simulation, cutoff)
        summary['conditional_entry_exact'] = f"{entry['exact']}/{pairs}"
        summary['exit_model_exact'] = f"{ex['exact']}/{len(indexed)}"
        summary['window'] = f'{cutoff} through {bars[-1].time} CT'
        print('free-running', json.dumps(summary))
        results[name] = summary
        write_csv(HERE / (name + '_entry_misses.csv'), ('id','entry','side','kind','pred_time','pred_side'), entry_misses)
        write_csv(HERE / (name + '_exit_misses.csv'), ('id','entry','side','entry_price','exit','price','exit_name','pred_exit','pred_price','pred_name'), exit_misses)
        write_csv(HERE / (name + '_replay_diffs.csv'), ('kind','id','entry','side','oracle_entry_price','oracle_exit','oracle_exit_price','oracle_exit_name','sim_entry_price','sim_exit','sim_exit_price','sim_exit_name'), diffs)
    (HERE / 'scores.json').write_text(json.dumps({'results':results, 'readings': readings}, indent=2) + '\n')


if __name__ == '__main__':
    main()
