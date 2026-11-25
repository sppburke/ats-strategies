"""Conditional next fill and free-running order replay for fixed readings."""
from collections import Counter
from dataclasses import asdict, dataclass, replace
from itertools import chain
from datetime import timedelta
import csv
import json

from features import (
    BARS_REQUIRED, DIR_THRESHOLD, MAG_THRESHOLD, OBV, REGIME, SMOOTH,
    added_directions, added_magnitudes, avg, build, directions, ema, final_directions, final_magnitudes, later_directions, later_magnitudes, magnitudes,
)
from market import (
    CLOSE, COOLDOWN, DURATION, ENTRY, HERE, LIFETIME, MAX_HOLD, OFFSET,
    POINT_VALUE, PRIMARY, SLIPPAGE, TICK, Trade, limit_fill, load_bars,
    load_trades, protective_fill, session_ends,
)

OUT_JSON = HERE / "entry_scores.json"
OUT_CSV = HERE / "best_simulated_trades.csv"
CONDITIONAL_CSV = HERE / "best_conditional.csv"
SCORES_CSV = HERE / "entry_scores.csv"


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
    p = limit_fill(bars[j],side,level,improve=False)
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


def fixed_readings(mag_count, dir_count):
    default = Reading(9,1,"volume above SMA")
    yield "reference", default
    for m in range(mag_count):
        yield "magnitude", replace(default,magnitude=m)
    for d in range(dir_count):
        yield "direction", replace(default,direction=d)
    for mom in ("raw rise","SMA rise","above SMA","ATR ratio rise","off"):
        yield "momentum", replace(default,momentum=mom)
    for window in ("sma","ema"):
        yield "magnitude smoothing", replace(default,magnitude_smooth=window)
    for window in ("raw","ema"):
        yield "direction smoothing", replace(default,direction_smooth=window)
    for reg in ("ema","lookback","trend_sma","off"):
        yield "regime",replace(default,regime=reg)
    for key,value in (("regime_partial",True),("roc_agreement",True),("warmup",OBV+BARS_REQUIRED),
                      ("warmup",OBV-1),("duration",True),("persistent",True),("latch",True),("cooldown",0)):
        yield "state",replace(default,**{key:value})
    # Combine readings of the individual layers with broad source-bar coverage. Rule
    # families, thresholds and lookbacks are already fixed above. No trained weights.
    for m in (2,9,10,11,13,14,15):
        for d in (1,2,7,8,9,10,11,12):
            for mom in ("volume above SMA","above SMA"):
                yield "combined",replace(default,magnitude=m,direction=d,momentum=mom,
                                         warmup=OBV+BARS_REQUIRED)


def main():
    bars = load_bars()
    trades = load_trades(PRIMARY)
    idx = {b.time:i for i,b in enumerate(bars)}
    coords = [(idx[t.entry],idx[t.exit]) for t in trades]
    ends = session_ends(bars)
    f = build(bars)
    mag_names, mag_series = zip(*chain(magnitudes(f),added_magnitudes(f),later_magnitudes(f),final_magnitudes(f)))
    dir_names, dir_series = zip(*chain(directions(f),added_directions(f),later_directions(f),final_directions(f)))
    smooth_cache = {}
    for k,series in (("m",mag_series),("d",dir_series)):
        for i,v in enumerate(series):
            for name, sm in (("raw",v),("sma",avg(v,SMOOTH)),("ema",ema(v,SMOOTH)),("wilder",wilder(v,SMOOTH))):
                smooth_cache[k,i,name] = sm
    seen = set()
    records = []

    def evaluate(group, read):
        if read in seen:
            return
        seen.add(read)
        sig = make_signals(read,f,mag_series,dir_series,smooth_cache)
        cond = conditional(bars,ends,sig,read,trades,coords)
        full = simulate(bars,ends,sig,read)
        prefix = [t for t in full if t.exit<=trades[-1].exit]
        shared, ident, pnl = overlap(full,trades)
        pre_shared, pre_ident, _ = overlap(prefix,trades)
        row = dict(group=group, reading=read.describe(mag_names,dir_names),
                   source_coverage=sum(sig[j-1]==t.side for t,(j,_) in zip(trades,coords)),
                   conditional_exact=sum(x[4] for x in cond[1:]), first_exact=cond[0][4],
                   conditional_fill_exact=sum(x[5] for x in cond[1:]),
                   trades=len(full), shared=shared, identical=ident, net=pnl,
                   prefix_trades=len(prefix), prefix_shared=pre_shared, prefix_identical=pre_ident)
        records.append((row, read))

    for group, read in fixed_readings(16,13):
        evaluate(group,read)
    # Selection criteria are conditional entry fidelity, then fully identical executions,
    # then shared executions, then precision. Use the selected reading for sensitivity tests.
    def rank(item):
        a,_ = item
        return (a["conditional_exact"],a["identical"],a["shared"],-a["trades"])

    initial_best = max(records,key=rank)[1]
    for k,vs in (
        ("latch",(True,)), ("persistent",(True,)), ("warmup",(OBV,OBV-1)),
        ("direction_smooth",("raw","ema")), ("magnitude_smooth",("sma","ema")),
        ("momentum",("raw rise","SMA rise","ATR ratio rise","off")),
        ("duration",(True,)), ("regime",("ema","lookback","trend_sma","off")),
        ("regime_partial",(True,)), ("roc_agreement",(True,)), ("cooldown",(0,))
    ):
        for v in vs:
            evaluate("selected layer sensitivity",replace(initial_best,**{k:v}))
    for m in range(16,22):
        for smooth in ("raw","ema"):
            evaluate("additional magnitude",replace(initial_best,magnitude=m,magnitude_smooth=smooth))
    for d in range(13,16):
        for smooth in ("sma","ema"):
            evaluate("additional direction",replace(initial_best,direction=d,direction_smooth=smooth))
    for mom in ("volume ratio rise","raw volume rise","raw ATR rise","magnitude threshold crossing","state transition"):
        for smooth in ("raw","ema"):
            evaluate("additional momentum",replace(initial_best,momentum=mom,magnitude_smooth=smooth))
    for k in ("magnitude_smooth","direction_smooth"):
        evaluate("Wilder smoothing",replace(initial_best,**{k:"wilder"}))
    before_latch = max((item for item in records if not item[1].latch),key=rank)[1]
    evaluate("selected with close latch",replace(before_latch,latch=True))
    for m in range(22,len(mag_series)):
        for smooth in ("raw","sma","ema"):
            evaluate("coil timing",replace(before_latch,magnitude=m,magnitude_smooth=smooth))
    for d in range(16,len(dir_series)):
        evaluate("close displacement structure",replace(before_latch,direction=d))
    # Hold the source-derived bracket and session handling rules fixed in the sensitivity pass.
    for row,read in tuple(records):
        if not read.latch and row["source_coverage"]:
            evaluate("close latch sensitivity",replace(read,latch=True))
    conditional_best = max(records,key=rank)
    best, chosen = max(records,key=lambda item: (2*item[0]["identical"]/(len(trades)+item[0]["trades"]),rank(item)))
    sig = make_signals(chosen,f,mag_series,dir_series,smooth_cache)
    results = simulate(bars,ends,sig,chosen)
    cond = conditional(bars,ends,sig,chosen,trades,coords)
    print("Candidates",len(records))
    print("Chosen settings",asdict(chosen))
    print("Chosen score",best)
    print("Full results",len(results),sum(x.pnl for x in results),
          dict(Counter(x.exit_name for x in results)),
          "first/last", (results[0].entry,results[-1].exit) if results else None)
    print("First session-close",next((t.exit for t in results if t.exit_name==CLOSE),None))
    print("Best conditional reading",conditional_best[0])
    print("Chosen signal rearmed after session close",next(a for a,r in records if r==replace(chosen,latch=False)))
    print("Last candidate exit",results[-1] if results else None)
    print("Last candidate execution exact",bool(results and results[-1].execution_key==trades[-1].execution_key))
    for r,_ in sorted(records,key=rank,reverse=True)[:15]:
        print("Leading",r)
    with OUT_JSON.open("w") as fobj:
        json.dump({"best":best,"chosen":asdict(chosen),"conditional_best":conditional_best[0],"rows":[a for a,r in records]},fobj,indent=2)
        fobj.write("\n")
    with SCORES_CSV.open("w",newline="") as fobj:
        writer = csv.DictWriter(fobj,fieldnames=list(best))
        writer.writeheader()
        writer.writerows(a for a,r in records)
    with OUT_CSV.open("w",newline="") as fobj:
        cols = ("n","side","quantity","entry_price","exit_price","entry","exit","entry_name","exit_name","pnl")
        writer = csv.DictWriter(fobj,fieldnames=cols,extrasaction="ignore")
        writer.writeheader()
        for t in results:
            writer.writerow(dict(asdict(t),entry_price=t.entry_price*TICK,exit_price=t.exit_price*TICK))
    with CONDITIONAL_CSV.open("w",newline="") as fobj:
        writer = csv.writer(fobj)
        writer.writerow(("oracle_row","start_bar","oracle_signal_bar","predicted_fill_bar","predicted_signal_bar",
                        "predicted_side","predicted_price","exact","fill_exact"))
        for n,start,s,out,exact,fill_exact in cond:
            j,k,side,price = out if out else (None,None,None,None)
            writer.writerow((n,start,s,j,k,side,price*TICK if price is not None else None,exact,fill_exact))


if __name__ == "__main__":
    main()
