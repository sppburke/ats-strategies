"""Independent replay of cash-only DEMO fills and their raw CashValue events."""
from datetime import timedelta
from decimal import Decimal

from kits import local, need, number, one, ticks

RT, ENTRY = Decimal("1.88"), Decimal("0.94")
START, SETTLED = Decimal("50565.08"), Decimal("50542.70")
COMPONENTS = tuple(map(Decimal, ("0.35", "0.19", "0.01", "0.39")))
BURST_TICKS = 50_000  # 5 ms, measured from the first changed amount, in 100 ns units


def posting(api, line):
    seq, amount, utc = api.parse(api.POSTING, line)
    api.utc_time(utc)
    # datetime truncates the seventh fractional digit. Keep it for ordering and the bound.
    stamp = local(utc)
    need(stamp <= api.stamp(line) + api.TOL)
    value = number(amount)
    need(value == value.quantize(Decimal(".01")))
    return int(seq), value, (stamp, int(utc[-2]))


def elapsed(a, b):
    return (b[0] - a[0]) // timedelta(microseconds=1) * 10 + b[1] - a[1]


def bursts(api, lines, fills, start, side, pre, last, seq, *, orders=None, historical=False):
    """Group fills credited before each burst. Split fees must finish before gross settlement."""
    entries = {x.id: x for x in fills if x.entry}
    qty = sum(x.qty for x in entries.values())
    basis = sum(number(x.price) * x.qty for x in entries.values())
    need(qty > 0 and all(number(x.commission) == number(x.fee) == 0 for x in fills))
    need(pre <= last < seq)
    seen, changes = set(), []
    balance, net, fees_only = start, start, start
    posted, filled, closed = pre, 0, 0
    first = prior = credit = None
    exit_seq = None
    for line in lines:
        text = line[24:]
        if text.startswith("execution "):
            eid, _, _, _, units, price, link, _, commission = api.parse(api.EXEC, line)
            x = one(x for x in fills if x.id == eid)
            need(number(price) == number(x.price) and int(units) == x.qty and number(commission) == 0)
            if eid in seen:
                need(not historical)
                continue
            seen.add(eid)
            # Multiple executions may be credited together. Once a debit starts it
            # must settle before another fill can explain a new movement.
            need(first is None or balance == net)
            first = None
            credit = ticks(x.ticks)
            need(abs(api.stamp(line) - credit) <= api.TOL)
            if not link:
                need(x.entry and not closed)
                filled += x.qty
                fees_only -= ENTRY * x.qty
                net = fees_only
            else:
                need(x.exit and filled == qty)
                if not closed:
                    need(balance == start - ENTRY * qty and prior and prior[0] < credit)
                exit_seq = posted
                closed += x.qty
                need(closed <= filled)
                fees_only -= (RT - ENTRY) * x.qty
                # Compute the exact aggregate gross at the last fill. Unequal entry
                # prices use the linked bracket basis, or the average for FPX.
                if closed == qty:
                    proceeds = sum(number(y.price) * y.qty for y in fills if y.exit)
                    net = start + side * 2 * (proceeds - basis) - RT * qty
                else:
                    cost = basis / qty if x.name.startswith("FPX") else number(entries[orders[x.order].oco].price)
                    net += (side * 2 * (number(price) - cost) - (RT - ENTRY)) * x.qty
        elif text.startswith("USD CashValue"):
            index, value, stamp = posting(api, line)
            if index <= pre:
                need(not seen and value == start)
                continue
            need(index == posted + 1 and index <= seq and (prior is None or stamp >= prior))
            posted, prior = index, stamp
            if value == balance:
                need(not historical)
                continue
            need(credit is not None and credit <= stamp[0] <= credit + timedelta(seconds=60))
            if closed and value == net and net != fees_only:
                # A single net posting, or the exact gross after a complete exit debit.
                need(first is None or balance == fees_only)
            else:
                need(fees_only <= value < balance)
                if first is None:
                    first = stamp
                need(elapsed(first, stamp) <= BURST_TICKS)
            changes.append(balance - value)
            balance = value
            if balance == net:
                fees_only = balance
                first = None
    need(seen == {x.id for x in fills} and closed == qty and exit_seq == last and posted == seq)
    need(balance == net)
    if historical:
        need(changes == [*COMPONENTS, *COMPONENTS, Decimal("20.50")])
    return net
