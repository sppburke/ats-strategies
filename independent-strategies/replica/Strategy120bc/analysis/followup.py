"""Sensitivity to daily bar construction, startup and fill mechanics."""
from dataclasses import replace
from datetime import time
from pathlib import Path

from inputs import (
    ENTRY_TIME, FIVE, aggregate_sessions, load_hours, read_probes, source_bars,
    stitched_minutes, window,
)
from model import Market, stochastic, warmups
from score import measure, write_scores
from collections import Counter

SETTLEMENT_PROXY = time(15)
BEST_PROXY = 'eth-settlement-5min-hl2'
OUT = Path(__file__).resolve().parent


def prices(bars, kind):
    day_bars, _ = aggregate_sessions(bars)
    if kind == 'eth':
        return day_bars
    if kind == 'calendar':
        series = {}
        for bar in bars:
            d = bar.end.date()
            if d not in series:
                series[d] = replace(bar)
            else:
                q = series[d]
                q.high, q.low = max(q.high, bar.high), min(q.low, bar.low)
                q.close, q.end = bar.close, bar.end
        return list(series.values())
    by_close = {bar.end: bar.close for bar in bars}
    if kind == 'eth-settlement-proxy':
        return [replace(bar, close=by_close.get(
            bar.end.replace(hour=15, minute=0, second=0), bar.close)) for bar in day_bars]
    assert kind == 'eth-clipped'
    return aggregate_sessions([bar for bar in bars if bar.end.time() <= SETTLEMENT_PROXY
                               or bar.end.hour >= 17])[0]


def flags(market, kind, full_bars=None, close_visible=False):
    return flags_from_prices(market, prices(full_bars or market.bars, kind),
                             calendar=kind == 'calendar', close_visible=close_visible)


def flags_from_prices(market, series, *, calendar=False, close_visible=False):
    k = stochastic(series)['K']
    index = {bar.end.date() if calendar else bar.session: i for i, bar in enumerate(series)}
    decisions = []
    for j, bar in enumerate(market.bars):
        day = bar.end.date() if calendar else bar.session
        i = index[day] - 1
        if close_visible and market.is_last[j]:
            i += 1
        decisions.append(i > 0 and k[i] <= k[i-1])
    return decisions


def score_followup(bars, probes, source):
    score = {}
    specs = [
        ('eth', 'eth', False, False, {}),
        ('eth-settlement-proxy', 'eth-settlement-proxy', False, False, {}),
        ('eth-clipped', 'eth-clipped', False, False, {}),
        ('calendar-prior', 'calendar', False, False, {}),
        ('eth-close-visible', 'eth', True, False, {}),
        ('eth-full-history', 'eth', False, True, {}),
        ('eth-retry-skip', 'eth', False, False, {'consume_skip': False}),
        ('eth-fill-base', 'eth', False, False, {'base': 'fill'}),
        ('eth-limit-touch', 'eth', False, False, {'touch': True}),
        ('eth-late-exception', 'eth', False, False, {'same_bar_stop': False}),
        ('eth-time-cross', 'eth', False, False, {'phase': 'at-open'}),
        ('eth-ready-at-close', 'eth', True, False, {'warmup': 'daily-12-include-session-close'}),
    ]
    for p in probes:
        m = Market(window(bars, p))
        for name, kind, close_visible, use_full, options in specs:
            config = {'consume_skip': True, **options}
            warmup = config.pop('warmup', 'daily-12-last-date-used')
            run = m.run(p.variant, flags(m, kind, bars if use_full else None, close_visible),
                        warmups(m)[warmup], **config)
            measure(score.setdefault(f'{source}.{name}', Counter()), p, m, run)
    return score


def load_daily_inputs():
    rth = {}
    settlement = {}
    for raw in source_bars(FIVE):
        if raw.end.time() == SETTLEMENT_PROXY:
            settlement[raw.session] = raw
        if not ENTRY_TIME < raw.end.time() <= SETTLEMENT_PROXY:
            continue
        day = raw.session
        if day not in rth:
            rth[day] = replace(raw)
        else:
            b = rth[day]
            b.high, b.low = max(b.high, raw.high), min(b.low, raw.low)
            b.close, b.end = raw.close, raw.end

    return rth, settlement


def settlement_prices(session_bars, settlement, kind='hl2'):
    for bar in session_bars:
        q = settlement.get(bar.session)
        if q is None:
            yield bar
            continue
        close = (q.high + q.low) / 2 if kind == 'hl2' else (q.high + q.low + q.close) / 3
        yield replace(bar, close=close)


def score_intraday_daily_readings(bars, probes):
    rth, settlement = load_daily_inputs()
    one_minute_settlement = {
        bar.session: bar for bar in stitched_minutes() if bar.end.time() == SETTLEMENT_PROXY
    }
    score = {}
    for p in probes:
        m = Market(window(bars, p))
        ready = warmups(m)['daily-12-last-date-used']
        kinds = {
            'one.cash-session-ohlc': [rth.get(bar.session, bar) for bar in m.daily],
            f'one.{BEST_PROXY}': list(settlement_prices(m.daily, settlement)),
            'one.eth-settlement-5min-hlc3': list(settlement_prices(m.daily, settlement, 'hlc3')),
            'one.eth-settlement-1min-hl2': list(settlement_prices(m.daily, one_minute_settlement)),
            'one.eth-settlement-1min-hlc3': list(
                settlement_prices(m.daily, one_minute_settlement, 'hlc3')),
        }
        for name, daily in kinds.items():
            run = m.run(p.variant, flags_from_prices(m, daily), ready, consume_skip=True)
            measure(score.setdefault(name, Counter()), p, m, run)
    return score


if __name__ == '__main__':
    probes = read_probes()
    results = {}
    for source in ('one', 'five'):
        bars = load_hours(source)
        results.update(score_followup(bars, probes, source))
        if source == 'one':
            results.update(score_intraday_daily_readings(bars, probes))
    for name, score in write_scores(results, OUT / 'followup_scores.csv'):
        print(name, *(f'{v} {score[v+"_joint_windows"]}/{score[v+"_windows"]} '
                      f'(stops {score[v+"_stop_windows"]}, rows {score[v+"_rows_found"]})' for v in 'bc'))
