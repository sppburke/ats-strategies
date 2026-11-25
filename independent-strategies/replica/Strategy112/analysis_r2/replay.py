"""Conditional next fill and free-running order replay for fixed readings."""
from dataclasses import dataclass
from datetime import timedelta

from features import DIR_THRESHOLD, MAG_THRESHOLD, OBV, REGIME
from market import (
    CLOSE, COOLDOWN, DURATION, ENTRY, LIFETIME, MAX_HOLD, OFFSET,
    POINT_VALUE, SLIPPAGE, TICK, Trade, limit_fill, protective_fill,
)


@dataclass(frozen=True)
class Reading:
    magnitude: int
    direction: int
    momentum: str
    magnitude_smooth: str = "raw"
    direction_smooth: str = "sma"
    regime: str = "sma"
    regime_partial: bool = False
    roc_agreement: bool = False
    warmup: int = OBV
    duration: bool = False
    persistent: bool = False
    latch: bool = False
    cooldown: int = COOLDOWN

    def describe(self, mag_names, dir_names):
        return (f"M={mag_names[self.magnitude]} ({self.magnitude_smooth}); "
                f"D={dir_names[self.direction]} ({self.direction_smooth}); momentum={self.momentum}; "
                f"regime={self.regime} ({'partial' if self.regime_partial else 'ready'}); "
                f"ROC_agreement={self.roc_agreement}; warmup={self.warmup}; "
                f"limit={'panel cancellation' if self.persistent else 'next bar'}; "
                f"duration={self.duration}; latch={self.latch}; cooldown={self.cooldown}")


def wilder(values, n):
    out = [values[0]]
    for i,x in enumerate(values[1:],1):
        p = min(i+1,n)
        out.append(((p-1)*out[-1]+x)/p)
    return out


def make_signals(reading, f, mag_series, dir_series, smooth_cache):
    m = mag_series[reading.magnitude]
    d = dir_series[reading.direction]
    mm = smooth_cache["m", reading.magnitude, reading.magnitude_smooth]
    dd = smooth_cache["d", reading.direction, reading.direction_smooth]
    ma = smooth_cache["m", reading.magnitude, "sma"]
    regime_values = f[reading.regime.removeprefix("trend_")] if reading.regime != "off" else None
    sig = [0] * len(m)
    for i in range(reading.warmup,len(m)):
        if mm[i] <= MAG_THRESHOLD or abs(dd[i]) <= DIR_THRESHOLD:
            continue
        side = 1 if dd[i] > 0 else -1
        if regime_values is not None and (reading.regime_partial or i >= REGIME):
            trend = reading.regime.startswith("trend_")
            if regime_values[i] != (-side if trend else side):
                continue
        if reading.roc_agreement and side*f["roc"][i] <= 0:
            continue
        momentum = reading.momentum
        if momentum == "raw rise" and m[i] <= m[i-1]:
            continue
        if momentum == "SMA rise" and ma[i] <= ma[i-1]:
            continue
        if momentum == "above SMA" and m[i] <= ma[i]:
            continue
        if momentum == "ATR ratio rise" and f["atr"][i] <= f["atr"][i-1]:
            continue
        if momentum == "volume above SMA" and f["volume"][i] <= 1:
            continue
        if momentum == "volume ratio rise" and not (f["volume"][i]>1 and f["volume"][i]>f["volume"][i-1]):
            continue
        if momentum == "raw volume rise" and not (f["volume"][i]>1 and f["volume_raw"][i]>f["volume_raw"][i-1]):
            continue
        if momentum == "raw ATR rise" and f["atr_value"][i] <= f["atr_value"][i-1]:
            continue
        if momentum == "magnitude threshold crossing" and mm[i-1]>MAG_THRESHOLD:
            continue
        sig[i] = side
    if reading.momentum == "state transition":
        return [s if i == 0 or sig[i-1] != s else 0 for i,s in enumerate(sig)]
    return sig


def check_entry(bars, pending, j):
    if pending is None:
        return None
    i, side = pending
    level = bars[i].close - side*OFFSET[side]
    p = limit_fill(bars[j],side,level,improve=False,clamp_to_bar=True)
    return (i, side, p) if p is not None else None


def search_next(bars, ends, signals, reading, start, last):
    pending = None
    for j in range(start, min(last+1,len(bars))):
        fill = check_entry(bars, pending, j)
        if fill is not None:
            return j, *fill
        if pending is not None:
            sub, pside = pending
            life = LIFETIME[pside] if reading.persistent else 1
            if j-sub >= life or j in ends:
                pending = None
        if pending is None and signals[j] and j not in ends:
            pending = j, signals[j]
    return None


def conditional(bars, ends, signals, reading, trades, coords):
    pairs = list(zip([None,*trades],trades,coords))
    ledger = []
    for prev,t,(e,x) in pairs:
        start = 0 if prev is None else coords[prev.n][1] + (reading.cooldown if prev.pnl < 0 else 0)
        out = search_next(bars, ends, signals, reading, start, e)
        # With one-bar placement, submission time is known. With a live limit, demand
        # equality to the execution ledger's recovered immediate predecessor as well.
        exact = out == (e,e-1,t.side,t.entry_price)
        fill_exact = out is not None and (out[0], out[2], out[3]) == (e,t.side,t.entry_price)
        ledger.append((t.n,start,e-1,out,exact,fill_exact))
    return ledger


def simulate(bars, ends, signals, reading, stop=None):
    """Score the modeled executions, leaving NT's excursion accounting to the native run."""
    pending = pos = None
    due = False
    cooldown_until = 0
    results = []
    total = len(bars) if stop is None else stop+1
    for j in range(total):
        b = bars[j]
        close_bar = j in ends
        hit = None
        fill = check_entry(bars,pending,j)
        if fill is not None:
            _, side, price = fill
            pos = j, side, price
            pending = None
        if pending is not None:
            sub, pside = pending
            life = LIFETIME[pside] if reading.persistent else 1
            if j-sub >= life or close_bar:
                pending = None
        if pos is not None:
            e, side, price = pos
            if due:
                extreme = b.low if side == 1 else b.high
                hit = DURATION, side*max(side*b.open-SLIPPAGE, side*extreme)
            else:
                hit = protective_fill(b,side,price,price,e==j)
            if hit is None and close_bar:
                hit = CLOSE, b.close-side*SLIPPAGE
            if hit is None and reading.duration and b.time-bars[e].time >= timedelta(minutes=MAX_HOLD):
                due = True
            if hit is not None:
                name, exit_price = hit
                pnl = (exit_price-price)*side*TICK*POINT_VALUE
                results.append(Trade(len(results),side,1,price,exit_price,bars[e].time,b.time,ENTRY[side],name,pnl))
                pos = None
                due = False
                if pnl < 0:
                    cooldown_until = j+reading.cooldown
                if name == CLOSE and reading.latch:
                    break
        if pos is None and pending is None and j >= cooldown_until and signals[j] and not close_bar:
            pending = j,signals[j]
    return results


def overlap(sim, reference):
    sim_entry = {t.fill_key for t in sim}
    ref_entry = {t.fill_key for t in reference}
    sim_exec = {t.execution_key for t in sim}
    ref_exec = {t.execution_key for t in reference}
    return len(sim_entry & ref_entry), len(sim_exec & ref_exec), sum(t.pnl for t in sim)


