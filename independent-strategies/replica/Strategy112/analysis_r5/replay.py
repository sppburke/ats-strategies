"""Replay managed historical entries with the inherited tick and bracket conventions."""
from collections import Counter
from market import (
    CLOSE, ENTRY, POINT_VALUE, SLIPPAGE, TICK, Trade, limit_fill, replay_exit,
)


def market_fill(bar, side):
    bound = bar.high if side == 1 else -bar.low
    return side * min(bound, side * bar.open + SLIPPAGE)


def entry_fill(run, i, side):
    bars = run.history.bars
    offset = run.p("LongLimitOffsetTicks" if side == 1 else "ShortLimitOffsetTicks")
    if offset == 0:
        return market_fill(bars[i+1], side)
    return limit_fill(bars[i+1], side, bars[i].close - side * offset, improve=False, clamp_to_bar=True)


def available(run, i, side):
    if not run.p("EnableLongs" if side == 1 else "EnableShorts"):
        return False
    if run.p("EnableSessionFilter"):
        hour = run.history.bars[i].time.hour
        start, end = run.p("SessionStartHour"), run.p("SessionEndHour")
        if not (start <= hour < end if start < end else hour >= start or hour < end):
            return False
    return True


def opportunity_groups(run):
    """Windows between observed executions, ending at each observed fill."""
    at, ends = run.history.at, run.history.ends
    first = run.warmup()
    for trade in run.trades:
        i = at[trade.entry] - 1
        yield tuple(j for j in range(first, i) if j not in ends), i, trade.side
        first = at[trade.exit]
        if trade.pnl < 0:
            first += run.p("CooldownBarsAfterLoss")


def excursions(bars, i, j, side, entry, exit_price, name):
    # Same-bar session exits already have a known full-bar excursion. Normal
    # same-bar bracket exits report only the realized price change.
    last = j + (name == CLOSE)
    prices = bars[i:last]
    low = min(entry, exit_price, *(b.low for b in prices)) if prices else min(entry, exit_price)
    high = max(entry, exit_price, *(b.high for b in prices)) if prices else max(entry, exit_price)
    adverse, favorable = (entry-low, high-entry) if side == 1 else (high-entry, entry-low)
    return adverse * TICK * POINT_VALUE, favorable * TICK * POINT_VALUE


def trade_from_entry(run, i, side, entry, ordinal, *, stop_gap="open unadjusted"):
    bars, ends = run.history.bars, run.history.ends
    result = replay_exit(bars, ends, i, side, entry, stop_gap=stop_gap)
    if result is None:
        return None
    j, name, exit_price = result
    qty = run.p("Contracts")
    pnl = (exit_price - entry) * side * TICK * POINT_VALUE * qty
    mae, mfe = excursions(bars, i, j, side, entry, exit_price, name)
    return j, Trade(ordinal, side, qty, entry, exit_price, bars[i].time, bars[j].time,
                    ENTRY[side], name, pnl, mae * qty, mfe * qty)


def replay(run, signals):
    bars, ends = run.history.bars, run.history.ends
    trades, daily = [], Counter()
    ready = run.warmup()
    for i, side in signals:
        if i < ready or i in ends or i+1 >= len(bars):
            continue
        if not available(run, i, side) or daily[bars[i].time.date()] >= run.p("MaxDailyTrades"):
            continue
        entry = entry_fill(run, i, side)
        if entry is None:
            continue
        result = trade_from_entry(run, i+1, side, entry, len(trades))
        if result is None:
            break
        j, trade = result
        trades.append(trade)
        daily[bars[i+1].time.date()] += 1
        if trade.exit_name == CLOSE and run.analyzer["IsExitOnSessionCloseStrategy"]:
            break
        ready = j + (run.p("CooldownBarsAfterLoss") if trade.pnl < 0 else 0)
    return trades


def full_key(trade):
    return trade.execution_key, trade.mae, trade.mfe
