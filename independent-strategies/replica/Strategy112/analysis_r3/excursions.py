"""Trade excursion calculation using the recorded entry and exit prices."""
from market import POINT_VALUE, TICK, position_path

DOLLARS_PER_TICK = POINT_VALUE * TICK


def excursions(bars, e, x, trade, first, last):
    side, ep, xp = trade.side, trade.entry_price, trade.exit_price
    if e == x:
        values = (ep, xp)
    else:
        values = [ep, xp]
        for b in bars[e+1:x]:
            values.extend((b.low,b.high))
        if first == "full":
            values.extend((bars[e].low,bars[e].high))
        if first == "from fill":
            values.extend(position_path(bars[e],side,ep,xp,"near"))
        if last == "full":
            values.extend((bars[x].low,bars[x].high))
        if last == "open":
            values.append(bars[x].open)
    moves = [side*(p-ep) for p in values]
    return -min(moves)*DOLLARS_PER_TICK, max(moves)*DOLLARS_PER_TICK


