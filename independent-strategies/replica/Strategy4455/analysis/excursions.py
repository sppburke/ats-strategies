"""Check NT's reporting fields on the independent OHLC replay and isolate extra trades."""
import json
from collections import Counter
from datetime import datetime
from hashlib import sha256

from replay import (NQ, ORACLES, WINDOWS, HERE, TICK, POINT_VALUE, BASE_ENTRY, REQUIRED,
                    WARMUP, CLOSE, build_bars, nt_indicators, crossover_sets, signals, run)
from census import read_trades

# Check all four fixed readings of which bars are eligible OHLC observations.
EXCURSIONS = ('through-before-exit', 'include-session-close', 'include-every-exit', 'exclude-entry-bar')


def excursions(bars, fill, mode):
    first = fill.entry + (mode == 'exclude-entry-bar')
    after_last = fill.exit + (mode == 'include-every-exit' or
                              (mode == 'include-session-close' and fill.name == CLOSE))
    low = min(fill.entry_price, fill.exit_price, *(b.low for b in bars[first:after_last]))
    high = max(fill.entry_price, fill.exit_price, *(b.high for b in bars[first:after_last]))
    return ((fill.entry_price - low, high - fill.entry_price) if fill.side == 1
            else (high - fill.entry_price, fill.entry_price - low))


def export(bars, fills, cutoff):
    """Serialize simulated trade rows in the audit's column and quoting convention."""
    def number(value):
        return str(value).removesuffix('.0')

    def stamp(index):
        return bars[index].time.isoformat(sep=' ', timespec='milliseconds')

    rows = []
    for f in fills:
        if bars[f.entry].time < cutoff:
            continue
        points = (f.exit_price - f.entry_price) * f.side * TICK
        mae, mfe = (v * TICK * POINT_VALUE for v in excursions(bars, f, 'include-session-close'))
        side = 'Long' if f.side == 1 else 'Short'
        rows.append(','.join((str(len(rows)), '"NQ DEC26"', side, '1', number(f.entry_price * TICK),
                              number(f.exit_price * TICK), stamp(f.entry), stamp(f.exit), f'"{side}"',
                              f'"{f.name}"', number(points * POINT_VALUE), '0', number(mae), number(mfe),
                              number(points), '"Backtest"')))
    return ('\r\n'.join(rows) + '\r\n').encode('ascii')


def main():
    bars_by_period = build_bars(NQ)
    diagnostics = {}
    for name, path in ORACLES.items():
        period, start_date = WINDOWS[name]
        bars = bars_by_period[period]
        start = max(WARMUP if name == 'doc5' else 0, next(i for i,b in enumerate(bars) if b.time >= start_date) + REQUIRED)
        cutoff = bars[start + 1].time
        diff, adx, ds = nt_indicators(bars)
        flags = crossover_sets(diff)
        signal = signals(flags, adx, ds, BASE_ENTRY)
        fills = run(bars, signal, flags['cross1'], start)
        local = { (t[6], t[2]): t for t in read_trades(path) if t[6] >= cutoff }
        shared = [(f, local[(bars[f.entry].time, f.side)]) for f in fills if (bars[f.entry].time, f.side) in local]
        stats = {}
        print(name, 'shared', len(shared))
        for mode in EXCURSIONS:
            c = Counter()
            for fill, t in shared:
                mae, mfe = (v * TICK * POINT_VALUE for v in excursions(bars, fill, mode))
                c['mae'] += mae == t[12]
                c['mfe'] += mfe == t[13]
                c['both'] += (mae, mfe) == (t[12], t[13])
                c['all_trade_fields'] += (t[1:15] == (
                    'NQ DEC26', fill.side, 1, fill.entry_price * TICK, fill.exit_price * TICK,
                    bars[fill.entry].time, bars[fill.exit].time, 'Long' if fill.side == 1 else 'Short',
                    fill.name, (fill.exit_price - fill.entry_price) * fill.side * TICK * POINT_VALUE,
                    0, mae, mfe, (fill.exit_price - fill.entry_price) * fill.side * TICK) and t[15] == 'Backtest')
            print(mode, dict(c))
            stats[mode] = dict(c)
        diagnostics[name] = stats
        if name == 'cmp15':
            data = export(bars, fills, cutoff)
            oracle = (path / 'trades.csv').read_bytes()
            (HERE / 'cmp15_simulated_trades.csv').write_bytes(data)
            print('15-minute CSV', 'simulation', sha256(data).hexdigest(), 'oracle', sha256(oracle).hexdigest(),
                  'byte exact', data == oracle)
            diagnostics[name]['export'] = {'sha256': sha256(data).hexdigest(), 'byte_exact': data == oracle}
        if name != 'doc5':
            continue
        print('extra trades and precursors')
        for f in fills:
            if (bars[f.entry].time, f.side) in local:
                continue
            for i in range(f.entry - 2, f.entry + 1):
                b = bars[i]
                print(b.time, 'OHLC', *(p * TICK for p in b[1:5]), 'diff', format(diff[i], '.8f'),
                      'ADX', format(adx[i], '.6f'), 'ADX[2]', format(adx[i-2], '.6f'),
                      'DS', format(ds[i], '.6f'), 'cross1', sorted(flags['cross1'][i]),
                      'cross2', sorted(flags['cross2'][i]), 'signal', sorted(signal[i]))
        print()
        print('anomaly-session data continuity')
        a = datetime(2026, 10, 18, 17, 5)
        b = datetime(2026, 10, 19, 16, 0)
        session = [bar for bar in bars if a <= bar.time <= b]
        print('bars', len(session), 'gaps of 5 minutes or greater',
              Counter(int((y.time - x.time).total_seconds() // 60) for x,y in zip(session, session[1:])))
        overlap = read_trades(ORACLES['key5'])
        by_time = {t[6]: t for t in local.values()}
        print('key5 rows equal to doc5 apart from index', sum(by_time.get(t[6], (None,))[1:] == t[1:] for t in overlap), '/', len(overlap))
        key_start = WINDOWS['key5'][1]
        key_first_bar = next(i for i, bar in enumerate(bars) if bar.time >= key_start)
        key_first_fill = bars[key_first_bar + REQUIRED + 1].time
        print('doc5 fills in key5 startup warm-up',
              [(t[0], t[6].isoformat(sep=' ')) for t in by_time.values() if key_start <= t[6] < key_first_fill],
              'first eligible key5 fill', key_first_fill)
        local_rows = list(local.values())
        print('known 5-minute re-entries one bar after MACD exits',
              sum(x[9] == 'MACD Exit' and (y[6] - x[7]).total_seconds() == period * 60
                  for x, y in zip(local_rows, local_rows[1:])))
        print()
    (HERE / 'excursions.json').write_text(json.dumps(diagnostics, indent=2) + '\n')


if __name__ == '__main__':
    main()
