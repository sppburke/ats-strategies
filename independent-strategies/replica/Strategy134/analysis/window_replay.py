"""Test replay start conventions and compare generated rows without oracle inputs."""

import hashlib
import json
from datetime import date, datetime

from common import (AUDIT, BARS_REQUIRED, DAY, ENTRY_NAME, FIT_PREFIX, HERE, PRIMARY, SESSION_EXIT,
                    SHORT_RUN, WARMUP, WINDOW_END, WINDOW_START, load_bars, oracle, session_start)
from model import INSTRUMENTS, TO, excursions, money_equal, simulate
from readings import bar_signals, nt_swing

FROM = date(2023, 1, 1)
SHORT_FROM = date(2025, 11, 1)
OUT = HERE / 'window_replay.json'
NATIVE_SPECS = [('NQ', AUDIT / (FIT_PREFIX + '__NQ'), FROM), ('NQ', SHORT_RUN, SHORT_FROM),
                ('ES', AUDIT / (FIT_PREFIX + '__ES'), FROM), ('YM', AUDIT / (FIT_PREFIX + '__YM'), FROM)]


def encode_csv(rows, instrument):
    def number_text(value):
        return format(value, '.15g') if value else '0'

    lines = []
    for number, (side, ep, xp, et, xt, en, xn, pnl, mae, mfe, points) in enumerate(rows):
        side_name = 'Long' if side == 1 else 'Short'
        entry = et.isoformat(sep=' ', timespec='milliseconds')
        exit = xt.isoformat(sep=' ', timespec='milliseconds')
        price_columns = ','.join(map(number_text, (ep, xp)))
        performance_columns = ','.join(map(number_text, (pnl, 0, mae, mfe, points)))
        lines.append(f'{number},"{instrument} DEC26",{side_name},1,{price_columns},{entry},{exit},'
                     f'"{en}","{xn}",{performance_columns},"Backtest"\r\n')
    return ''.join(lines).encode('ascii')


def run(bars, name, oracle_run, instrument, start):
    tick, value = INSTRUMENTS[instrument]
    swing = nt_swing(bars)
    signals = bar_signals(bars, swing)
    scored = lambda t: start <= t and t.date() <= TO
    sample = [t for t in oracle(oracle_run) if scored(t.entry)]
    expected = {(t.entry, t.side): t for t in sample}
    rows, extras = [], []
    hits = full = 0
    for e, side, x, xp, xn in simulate(bars, swing, signals, 'E10', 'X02'):
        ep, et, xt = bars[e].o, bars[e].stamp, bars[x].stamp
        if not scored(et):
            continue
        points = (xp - ep) * side
        pnl = points * value
        mae, mfe = excursions(bars, e, x, side, ep, xp, value, xn == SESSION_EXIT)
        en = ENTRY_NAME[side]
        rows.append((side, ep, xp, et, xt, en, xn, pnl, mae, mfe, points))
        t = expected.get((et, side))
        if t is None:
            extras.append((et.isoformat(sep=' '), side, e - 1, pnl))
            continue
        hits += 1
        full += (abs(ep - t.entry_price) < tick / 2 and abs(xp - t.exit_price) < tick / 2
                 and xt == t.exit and en == t.entry_name and xn == t.exit_name
                 and all(money_equal(a, b) for a, b in ((pnl, t.pnl), (mae, t.mae), (mfe, t.mfe), (points, t.points)))
                 and t.quantity == 1 and t.commission == 0 and t.mode == 'Backtest')
    result = dict(label=name, oracle_run=oracle_run.name, instrument=instrument, start=start.isoformat(sep=' '),
                  bars_start=bars[0].stamp.isoformat(sep=' '), trades=len(rows), oracle=len(sample), shared=hits,
                  full=full, net_sim=round(sum(r[7] for r in rows), 2), net_oracle=round(sum(t.pnl for t in sample), 2),
                  extras=extras)
    if instrument in ('NQ', 'ES', 'YM') and oracle_run != PRIMARY:
        generated = encode_csv(rows, instrument)
        reference = (oracle_run / 'trades.csv').read_bytes()
        result['sim_sha256'] = hashlib.sha256(generated).hexdigest()
        result['oracle_sha256'] = hashlib.sha256(reference).hexdigest()
        result['csv_bytes_equal'] = generated == reference
    print(json.dumps(result))
    return result


def main():
    results = []
    for instrument in INSTRUMENTS:
        bars = load_bars(instrument)
        boundary_bars = [b.stamp for b in bars if b.stamp.time() in (WINDOW_START, WINDOW_END)]
        print(f'{instrument}: bars precisely at the panel boundaries = {len(boundary_bars)}')
        if instrument in ('NQ', 'RTY'):
            run_dir = PRIMARY if instrument == 'NQ' else AUDIT / (FIT_PREFIX + '__RTY')
            results.append(run(bars, 'all covered after local warmup', run_dir, instrument, bars[WARMUP + 1].stamp))
        for root, run_dir, from_date in NATIVE_SPECS:
            if root != instrument:
                continue
            start = datetime.combine(from_date, datetime.min.time())
            native = [b for b in bars if b.stamp >= start]
            session_native = [b for b in bars if (session_start(b.stamp) + DAY).date() >= from_date]
            print(f'{run_dir.name}: first bar from calendar and CME-session dates '
                  f'{native[0].stamp} / {session_native[0].stamp}; '
                  f'first bar reaching BarsRequiredToTrade {native[BARS_REQUIRED].stamp}; '
                  f'identical bar arrays {native == session_native}')
            results.append(run(bars, 'carry full local prehistory', run_dir, instrument, start))
            results.append(run(native, 'start bars at recorded From date', run_dir, instrument, start))
            if native != session_native:
                results.append(run(session_native, 'start bars by session date', run_dir, instrument, start))
    OUT.write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
