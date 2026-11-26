"""Bar-close signal and standard historical fills for Strategy 131."""

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from datetime import datetime, time

from inputs import clock
from market import ENTRY, POINT_VALUE, REV, STEP, TICK, WINDOW, Trade, indicators, session_date


TERMS = ("force", "force_slope", "macd", "macd_slope", "move")


@dataclass(frozen=True)
class EntryRule:
    terms: tuple = TERMS
    offset: int = 1
    adx_offset: int = 1
    scope: str = "whole"
    window: str = "half-open"


@dataclass(frozen=True)
class ExitRule:
    reversal: str = "force"
    stop: str = "fill"
    trail: str = "extreme"
    excursion: str = "path"
    priority: str = "window"
    trail_order: str = "reversal-first"
    trigger: str = "extreme"
    anchor: str = "best"
    lag_trail: bool = False


class Feed:
    def __init__(self, bars, deltas, runs):
        self.bars = bars
        self.deltas = deltas
        self.stamps = [b.stamp for b in bars]
        self.index = {s: i for i, s in enumerate(self.stamps)}
        self.days = [session_date(s) for s in self.stamps]
        self.clocks = [clock(s) for s in self.stamps]
        self.last = {i for i, (a, b) in enumerate(zip(self.days, self.days[1:])) if a != b}
        self.last.add(len(bars) - 1)
        self.first = {0, *(i + 1 for i in self.last if i + 1 < len(bars))}
        self.stats_cache = {}
        self.entry_cache = {}
        self.exit_cache = {}
        self.run_bars = {}
        for run in runs:
            lo = bisect_left(self.stamps, datetime.combine(run.start, time.min))
            hi = bisect_right(self.stamps, datetime.combine(run.end, time.max))
            self.run_bars[run.name] = (lo, hi)

    def stats(self, run, body=False):
        c = run.config
        start = self.run_bars[run.name][0]
        k = (start, c.ForcePeriod, c.MacdFast, c.MacdSlow, c.MacdSignal, c.AdxPeriod, body)
        if k not in self.stats_cache:
            self.stats_cache[k] = indicators(self.bars, c, start=start, force_body=body)
        return self.stats_cache[k]

    def inside(self, i, config, mode):
        stamp = self.clocks[i]
        inside = config.inside(stamp)
        if config.EnableTimeFilter and config.StartTime != config.EndTime:
            if mode == "inclusive-end" and stamp == config.EndTime:
                return True
            if mode == "strict-start" and stamp == config.StartTime:
                return False
        return inside

    def slot(self, i, config, mode="half-open"):
        if self.stamps[i] - self.stamps[i - 1] != STEP:
            return 0
        if not self.inside(i - 1, config, mode):
            return 1
        return int(self.stamps[i - 1] - self.stamps[i - 2] == STEP
                   and not self.inside(i - 2, config, mode)) * 2

    def setups(self, run, rule, body=False):
        c = run.config
        lo, hi = self.run_bars[run.name]
        k = (lo, hi, c, rule, body)
        if k not in self.entry_cache:
            stats = self.stats(run, body)
            valid = []
            for i in range(lo + c.BarsRequiredToTrade, hi - 1):
                if i in self.last or not self.inside(i, c, rule.window):
                    continue
                if rule.scope == "opening" and not self.slot(i, c, rule.window):
                    continue
                if rule.scope == "delta-near" and all(self.inside(j, c, rule.window) for j in (i-1, i-2)):
                    continue
                if stats[i - rule.adx_offset].adx < c.AdxThreshold:
                    continue
                row = stats[i - rule.offset]
                values = tuple(getattr(row, term) for term in rule.terms)
                if c.Direction != "Short" and min(values) > 0:
                    valid.append((i, 1))
                elif c.Direction != "Long" and max(values) < 0:
                    valid.append((i, -1))
            self.entry_cache[k] = valid
        return self.entry_cache[k]

    def trade_at(self, run, e, side, entry_rule, exit_rule, body=False):
        c = run.config
        lo, hi = self.run_bars[run.name]
        window = (c.StartTime, c.EndTime, entry_rule.window) if c.EnableTimeFilter and c.FlattenAtWindowEnd else None
        k = (lo, hi, window, c.ForcePeriod, c.MacdFast, c.MacdSlow, c.MacdSignal, c.AdxPeriod,
             c.AdxThreshold if exit_rule.reversal == "setup-loss" else None,
             c.InitialStopTicks, c.TrailTriggerTicks, c.TrailDistanceTicks,
             c.IsExitOnSessionCloseStrategy, c.Quantity, e, side, exit_rule, body)
        if k in self.exit_cache:
            return self.exit_cache[k]
        bars, stats = self.bars, self.stats(run, body)
        entry = bars[e]
        fill = entry.open
        stop = (fill if exit_rule.stop == "fill" else bars[e - 1].close) - side * c.InitialStopTicks * TICK
        best = best_close = fill
        mae = mfe = 0.0
        queued = None
        exit_price = None
        for j in range(e, hi):
            bar = bars[j]
            move = side * (bar.open - fill)
            if queued:
                mae, mfe = max(mae, -move), max(mfe, move)
                exit_price = bar.open
                break
            favorable, adverse = (bar.high, bar.low) if side > 0 else (bar.low, bar.high)
            adverse_hit = side * (adverse - stop) <= 0
            if adverse_hit:
                gap = side * (bar.open - stop) <= 0
                exit_price = bar.open if gap else stop
                mae = max(mae, side * (fill - exit_price))
                if exit_rule.excursion != "prior-bars":
                    mfe = max(mfe, move)
                high_first = bar.open - bar.low > bar.high - bar.open
                if (exit_rule.excursion == "full" or
                    (exit_rule.excursion != "prior-bars" and not gap and (high_first == (side > 0) or exit_rule.excursion == "favorable-first"))):
                    mfe = max(mfe, side * (favorable - fill))
                if exit_rule.excursion == "full":
                    mae = max(mae, side * (fill - adverse))
                queued = "Stop loss"
                break
            mae = max(mae, side * (fill - adverse))
            mfe = max(mfe, side * (favorable - fill))
            if c.IsExitOnSessionCloseStrategy and j in self.last:
                queued, exit_price = "Exit on session close", bar.close
                break
            row = stats[j - 1]
            rule = exit_rule.reversal
            reversal = (
                (rule == "force" and row.force_slope * side < 0)
                or (rule == "current-force" and stats[j].force_slope * side < 0)
                or (rule == "macd" and row.macd_slope * side < 0)
                or (rule == "either" and min(row.force_slope * side, row.macd_slope * side) < 0)
                or (rule == "setup-loss" and (row.adx < c.AdxThreshold
                    or any(side * getattr(row, term) <= 0 for term in TERMS)))
            )
            window_exit = (window and not self.inside(j, c, entry_rule.window)
                           and self.inside(j - 1, c, entry_rule.window))
            if window_exit or reversal:
                queued = WINDOW if window_exit and (exit_rule.priority == "window" or not reversal) else REV[side]
                if exit_rule.trail_order == "reversal-first":
                    continue
            trail_bar = bars[j - 1] if exit_rule.lag_trail else bar
            extreme = trail_bar.high if side > 0 else trail_bar.low
            trailing_price = trail_bar.close if exit_rule.trail == "close" else extreme
            if side * (trailing_price - best) > 0:
                best = trailing_price
            if side * (trail_bar.close - best_close) > 0:
                best_close = trail_bar.close
            trigger_price = {"extreme": best, "close": trail_bar.close,
                             "best-close": best_close}[exit_rule.trigger]
            if side * (trigger_price - fill) >= c.TrailTriggerTicks * TICK:
                anchor = best if exit_rule.anchor == "best" else trailing_price
                proposed = anchor - side * c.TrailDistanceTicks * TICK
                if side * (proposed - stop) > 0:
                    stop = proposed
        if exit_price is None:
            return None, hi
        points = side * (exit_price - fill)
        factor = POINT_VALUE * c.Quantity
        trade = Trade(-1, "NQ DEC26", side, c.Quantity, fill, exit_price, entry.stamp, bar.stamp,
                      ENTRY[side], queued, points * factor, 0.0, mae * factor, mfe * factor,
                      points, "Backtest")
        result = trade, j
        self.exit_cache[k] = result
        return result

    def simulate(self, run, entry_rule=EntryRule(), exit_rule=ExitRule(), delta=None, body=False,
                 forced=False):
        if forced:
            setups = ((self.index[t.entry] - 1, t.side) for t in run.trades if t.entry in self.index)
        else:
            setups = self.setups(run, entry_rule, body)
        result = []
        next_flat = 0
        for i, side in setups:
            if not forced and (i < next_flat or (delta and not delta(i, side))):
                continue
            trade, next_flat = self.trade_at(run, i + 1, side, entry_rule, exit_rule, body)
            if trade:
                result.append(trade._replace(idx=len(result)))
        return result


def score(predicted, oracle):
    model = {t.identity: t for t in predicted}
    keyed = {t.identity: t for t in oracle}
    assert len(model) == len(predicted) and len(keyed) == len(oracle)
    shared = model.keys() & keyed.keys()
    return dict(predicted=len(predicted), reference=len(oracle), entries=len(shared),
                exit_fills=sum(model[k][1:11] == keyed[k][1:11] for k in shared),
                exact=sum(model[k].comparable == keyed[k].comparable for k in shared),
                extras=len(model.keys() - keyed.keys()), misses=len(keyed.keys() - model.keys()))
