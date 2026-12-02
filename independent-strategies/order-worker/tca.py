#!/usr/bin/env python3
"""Transaction cost analysis for AtsOrderWorker allocation logs (Python standard library)."""
import argparse
import csv
import math
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from operator import itemgetter
from pathlib import Path

# Base scenario of capacity_params.json. Tick value is USD/contract.
# root: tick, tick value, Y_local, fee/side, family, mini equivalents
TERMS = {
    'ES': (.25, 12.50, 1.2, 2.50, 'ES', 1.0),
    'MES': (.25, 1.25, 1.4, .75, 'ES', .1),
    'NQ': (.25, 5.00, 1.3, 2.50, 'NQ', 1.0),
    'MNQ': (.25, .50, 1.5, .75, 'NQ', .1),
}
REQUIRED = set('time event route target_account instrument parent order quantity price '
               'signal_price decision_bid decision_ask fill_bid fill_ask forecast deadline kind style fast sigma'.split())
order_key = itemgetter('target_account', 'instrument', 'order')


def number(row, key):
    raw = row.get(key, '')
    if not raw or raw.lower() == 'nan':
        return None
    value = float(raw)
    if not math.isfinite(value):
        raise ValueError('nonfinite ' + key)
    return value


def timestamp(raw):
    return datetime.fromisoformat(raw.replace('Z', '+00:00'))


def quoted(row, prefix):
    bid, ask = number(row, prefix + '_bid'), number(row, prefix + '_ask')
    if bid is not None and ask is not None and 0 < bid < ask:
        return (ask + bid) / 2, ask - bid
    return None, None


@dataclass
class Row:
    data: dict
    event: str
    at: datetime
    n: int
    side: int
    parent: tuple
    root: str
    expiry: str
    deadline: object
    limit: object = None

    @classmethod
    def read(cls, data):
        event = data['event'].strip().lower()
        if event not in ('parent', 'unfilled', 'fill', 'cross'):
            return None
        quantity = int(data['quantity'])
        if quantity == 0 or not data['route']:
            raise ValueError('allocation has zero quantity or an empty route')
        root, *expiry = data['instrument'].split(maxsplit=1)
        if root not in TERMS:
            raise ValueError('unsupported instrument root ' + root)
        return cls(data, event, timestamp(data['time']), abs(quantity), 1 if quantity > 0 else -1,
                   tuple(data[k] for k in ('target_account', 'instrument', 'route', 'parent')),
                   root, expiry[0] if expiry else '', timestamp(data['deadline']) if data['deadline'] else None)

    @property
    def minute(self):
        return self.at.replace(second=0, microsecond=0)

    @property
    def passive(self):
        style = self.data.get('style', '').lower()
        return self.event != 'cross' and style in ('mirror', 'near', 'nearside', 'nearlimit', 'mirrortarget')

    @property
    def family_key(self):
        session = self.data.get('session_end') or ''
        day = timestamp(session).date() if session else None
        return TERMS[self.root][4], self.expiry, self.side, day


def read_logs(paths):
    rows, seen, resting_prices = [], set(), {}
    for path in paths:
        path = path.resolve()
        if path in seen:
            raise ValueError('duplicate log path ' + str(path))
        seen.add(path)
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            missing = REQUIRED.difference(reader.fieldnames or ())
            if missing:
                raise ValueError(f'{path}: missing columns {", ".join(sorted(missing))}')
            for data in reader:
                try:
                    if None in data or None in data.values():
                        raise ValueError('wrong column count')
                    if data['event'].lower() == 'order' and data.get('style', '').lower() in ('mirror', 'near'):
                        limit = number(data, 'price')
                        if limit is not None and limit > 0:
                            resting_prices[order_key(data)] = limit
                    row = Row.read(data)
                    if row:
                        rows.append(row)
                except (TypeError, ValueError) as error:
                    raise ValueError(f'{path}, line {reader.line_num}: {error}') from error
    for r in rows:
        if r.passive:
            r.limit = resting_prices.get(order_key(r.data))
    return sorted(rows, key=lambda r: r.at)


def daily_coefficients(path):
    """Optional causal daily family features, already aggregated across prior sessions."""
    result = {}
    if path:
        with path.open(encoding='utf-8-sig', newline='') as stream:
            for r in csv.DictReader(stream):
                key = (r['family'], r['expiry'], timestamp(r['session']).date())
                sd, mini, micro = (number(r, k) for k in ('sigma_d', 'mini_volume', 'micro_volume'))
                if key in result or sd is None or sd < 0 or mini is None or mini <= 0 or (micro or 0) < 0:
                    raise ValueError('invalid or duplicate daily family features')
                result[key] = 1.15 * sd / math.sqrt(mini + .05 * (micro or 0))
    return result


def impact_batches(rows, daily):
    local, batches = Counter(), defaultdict(list)
    last_fill = {}
    for r in rows:
        if r.event != 'fill' or r.passive or r.data.get('reason', '').startswith('Inventory poll'):
            continue
        local[(r.data['instrument'], r.minute, r.side)] += r.n
        family = r.family_key
        if (family[0], family[1], family[3]) in daily:
            batches[(r.minute, family)].append(r)
            last_fill[family, r.parent] = max(r.minute, last_fill.get((family, r.parent), r.minute))
    floors, episodes = {}, {}
    for (minute, family), batch in sorted(batches.items()):
        end, prior = episodes.get(family, (minute, 0.))
        if minute - end > timedelta(minutes=5):
            prior = 0.
        size = sum(r.n * TERMS[r.root][5] for r in batch)
        root, expiry, _, day = family
        coeff = daily[root, expiry, day]
        floors[(minute, family)] = coeff * ((prior + size)**1.5 - prior**1.5) / size
        episodes[family] = max(end, max(last_fill[family, r.parent] for r in batch)), prior + size
    return local, floors


@dataclass
class Metric:
    n: int = 0
    ticks: float = 0.
    dollars: float = 0.

    def add(self, value, n, tick_value):
        if value is not None:
            self.n += n
            self.ticks += value * n
            self.dollars += value * n * tick_value

    def show(self):
        return f'{self.ticks/self.n:.3f}/{self.dollars/self.n:.2f}({self.n})' if self.n else 'NA'


def metric_field():
    return field(default_factory=Metric)


@dataclass
class Stats:
    intended: int = 0
    timed: int = 0
    ontime: int = 0
    uncertain: int = 0
    cancelled: int = 0
    contracts: int = 0
    internal: int = 0
    sig: Metric = metric_field()
    mid: Metric = metric_field()
    modeled: Metric = metric_field()
    paid: Metric = metric_field()
    modeled_mid: Metric = metric_field()
    paid_mid: Metric = metric_field()


def costs(r, local, floors):
    d = r.data
    tick, value, impact_y, fee, _, _ = TERMS[r.root]
    signal, price = number(d, 'signal_price'), number(d, 'price')
    if price is None or price <= 0:
        raise ValueError(f'missing execution price on {r.parent}')
    decision, _ = quoted(d, 'decision')
    mid, width = quoted(d, 'fill')
    internal = r.event == 'cross'
    fee_ticks = 0. if internal else fee/value
    reference, charge = None, None
    if internal:
        reference, charge = price, 0.
    elif r.passive:
        reference, charge = r.limit, fee_ticks
    elif mid is not None:
        vol, sigma = number(d, 'forecast'), number(d, 'sigma')
        flag = d['fast'].lower()
        if vol is not None and vol > 0 and sigma is not None and sigma >= 1 and flag in ('true', 'false', '0', '1'):
            fast = flag in ('true', '1')
            q = local[(r.data['instrument'], r.minute, r.side)]
            local_cost = impact_y * (1.25 if fast else 1.) * sigma * math.sqrt(q/vol)
            impact = max(local_cost, floors.get((r.minute, r.family_key), 0.))
            stop = d['kind'].lower() in ('stop', 'protection') or d.get('style', '').lower() == 'protection'
            latency = sigma * (.50 if fast else .15) if stop else 0.
            reference, charge = mid, width/(2*tick) + impact + latency + fee_ticks

    def comparison(benchmark):
        if benchmark is None or benchmark <= 0:
            return None, None, None
        actual = r.side * (price - benchmark) / tick
        if reference is None:
            return actual, None, None
        return actual, r.side * (reference - benchmark) / tick + charge, actual + fee_ticks

    sig, modeled, paid = comparison(signal)
    mid, modeled_mid, paid_mid = comparison(decision)
    return sig, mid, modeled, paid, modeled_mid, paid_mid


def summarize(rows, daily):
    parents = {}
    for r in rows:
        if r.event == 'parent':
            if r.parent in parents:
                raise ValueError(f'duplicate parent identity {r.parent} (overlapping files or replay runs)')
            parents[r.parent] = r
    local, floors = impact_batches(rows, daily)
    groups, unknown = defaultdict(Stats), 0
    accounted = Counter()
    groups['all'] = Stats()
    for r in rows:
        parent = parents.get(r.parent)
        if parent and r.event != 'parent':
            accounted[r.parent] += r.n
            if r.side != parent.side or accounted[r.parent] > parent.n:
                raise ValueError(f'inconsistent allocation for {r.parent} (check overlapping or corrected logs)')
        origin = parent or r
        labels = ['all', 'route ' + r.data['route'], 'kind ' + (origin.data['kind'] or '?'),
                  'decision minute ' + origin.at.strftime('%H:%M')]
        fill = r.event in ('fill', 'cross')
        values = costs(r, local, floors) if fill else None
        if fill and not parent:
            unknown += r.n
        for label in labels:
            g = groups[label]
            if r.event == 'parent':
                g.intended += r.n
                if r.deadline:
                    g.timed += r.n
            elif r.event == 'unfilled' and parent:
                g.cancelled += r.n
            elif fill:
                g.contracts += r.n
                if r.event == 'cross':
                    g.internal += r.n
                if parent and parent.deadline and r.at < parent.deadline:
                    g.ontime += r.n
                elif parent and parent.deadline and r.data.get('reason', '').startswith(('Inventory poll', 'Cumulative order report')):
                    g.uncertain += r.n
                for metric, amount in zip((g.sig, g.mid, g.modeled, g.paid, g.modeled_mid, g.paid_mid), values):
                    metric.add(amount, r.n, TERMS[r.root][1])
    return groups, unknown


def pct(part, whole):
    return f'{100 * part / whole:.1f}%' if whole else 'NA'


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('log', nargs='+', type=Path)
    p.add_argument('--daily-features', type=Path, help='prior-session family features CSV (see README)')
    args = p.parse_args(argv)
    try:
        groups, unknown = summarize(read_logs(args.log), daily_coefficients(args.daily_features))
    except (OSError, ValueError, KeyError, csv.Error, TypeError) as error:
        p.exit(2, f'tca: {error}\n')
    print("group\tintended\tfilled\tcross\twithin_T\tcancelled\tuncertain_time_lots\tsignal\tdecision_mid\tactual_sig+fee\tbase_sig+fee\tactual_mid+fee\tbase_mid+fee")
    for label, s in sorted(groups.items()):
        print(label, s.intended, s.contracts, s.internal, pct(s.ontime, s.timed),
              pct(s.cancelled, s.intended), s.uncertain, s.sig.show(), s.mid.show(), s.paid.show(),
              s.modeled.show(), s.paid_mid.show(), s.modeled_mid.show(), sep='\t')
    print('Costs are adverse ticks / USD per contract (covered lots). Crosses count both allocations. '
          'Actual/base pairs use the same lots and fees. Market costs use report-time quotes and impact.')
    if groups['all'].uncertain:
        print('Within-T is a lower bound when a cumulative update or poll first reports a fill at or after the deadline.')
    if unknown:
        print(f'{unknown} filled lots lack a parent. Include earlier logs for completion shares.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
