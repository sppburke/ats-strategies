"""Check price excursions and all export columns on matching execution rows."""
from collections import Counter
from datetime import datetime
import hashlib

from characterize import ORACLES, read_trades
from followup import SELECTED, TIES
from replay import (CLOSE_NAME, MIN_BARS, REVERSE_NAME, STOP_NAME, TARGET_NAME, TICK, POINT,
                    WARMUP, WINDOWS, build_bars, pfe, read_minutes, simulate, ticks)


def excursion(bars, first, last, trade, reading):
    prices = [trade.entry_price, trade.exit_price]
    for bar in bars[first:last]:
        prices.extend((bar.low, bar.high))
    bar = bars[last]
    if trade.exit_name == CLOSE_NAME and reading in ('M1', 'M3', 'M4') or (
            trade.exit_name != REVERSE_NAME and reading == 'M4'):
        prices.extend((bar.low, bar.high))
    elif trade.exit_name in (STOP_NAME, TARGET_NAME) and reading == 'M3':
        op = bar.open
        prices.append(op)
        if trade.exit_price != op:
            high_first = bar.high - op <= op - bar.low
            first_extreme = bar.high if high_first else bar.low
            if not min(op, first_extreme) <= trade.exit_price <= max(op, first_extreme):
                prices.append(first_extreme)
    moves = [(p - trade.entry_price) * trade.side for p in prices]
    return -min(moves) * TICK * POINT, max(moves) * TICK * POINT


def display(number):
    return str(int(number)) if int(number) == number else str(number)


def stamp(time):
    return time.isoformat(sep=' ', timespec='milliseconds')


def export(bars, positions, trades, first_index=0):
    for index, trade in enumerate(trades, first_index):
        side = 'Long' if trade.side == 1 else 'Short'
        signal = 'L' if trade.side == 1 else 'S'
        mae, mfe = excursion(bars, positions[trade.entry], positions[trade.exit], trade, 'M1')
        points = (trade.exit_price - trade.entry_price) * trade.side * TICK
        yield (f'{index},"NQ DEC26",{side},1,{display(trade.entry_price * TICK)},'
               f'{display(trade.exit_price * TICK)},{stamp(trade.entry)},{stamp(trade.exit)},'
               f'"{signal}","{trade.exit_name}",{display(trade.pnl)},0,{display(mae)},'
               f'{display(mfe)},{display(points)},"Backtest"\r\n')


def main():
    data = read_minutes()
    for name, period, first in WINDOWS:
        bars = build_bars(data, period, 'aligned', first)
        positions = {bar.stamp: i for i, bar in enumerate(bars)}
        warmup = MIN_BARS if name == 'key' else WARMUP
        start = bars[warmup + 1].stamp
        orders = simulate(bars, {'slope': pfe(bars)}, SELECTED, TIES)
        by_entry = {(t.entry, t.side): t for t in orders}
        counts = Counter()
        miss = []
        for row in read_trades(ORACLES[name]):
            entry, exit = (datetime.fromisoformat(row[i]) for i in (6, 7))
            if entry < start:
                continue
            side = 1 if row[2] == 'Long' else -1
            trade = by_entry.get((entry, side))
            counts['oracle'] += 1
            if trade is None:
                continue
            expected = (trade.entry_price, trade.exit_price, trade.exit, trade.exit_name, trade.pnl,
                        (trade.exit_price - trade.entry_price) * side * TICK,
                        'L' if side == 1 else 'S', '1', 0.0, 'NQ DEC26', 'Backtest')
            fields = (ticks(row[4]), ticks(row[5]), exit, row[9], float(row[10]), float(row[14]),
                      row[8], row[3], float(row[11]), row[1], row[15])
            if expected != fields:
                continue
            counts['without excursions or index'] += 1
            actual = (float(row[12]), float(row[13]))
            for reading in ('M1', 'M2', 'M3', 'M4'):
                measured = excursion(bars, positions[entry], positions[exit], trade, reading)
                counts[reading] += measured == actual
                if reading == 'M1' and measured != actual and len(miss) < 10:
                    miss.append((str(entry), trade.exit_name, actual, measured))
        print(name, dict(counts), 'M1 misses (first 10)', miss)
        recorded = (ORACLES[name] / 'trades.csv').read_bytes()
        if first is None:
            oracle_rows = read_trades(ORACLES[name])
            first_index = next(i for i, row in enumerate(oracle_rows) if datetime.fromisoformat(row[6]) >= start)
            recorded = b''.join(recorded.splitlines(keepends=True)[first_index:])
            orders = [trade for trade in orders if trade.entry >= start]
        else:
            first_index = 0
        simulated = ''.join(export(bars, positions, orders, first_index)).encode()
        print(name, 'independent simulator serialization, first index', first_index,
              hashlib.sha256(simulated).hexdigest(), 'oracle',
              hashlib.sha256(recorded).hexdigest(), 'byte equality', simulated == recorded)


if __name__ == '__main__':
    main()
