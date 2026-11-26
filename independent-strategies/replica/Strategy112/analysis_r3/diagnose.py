"""Recover observable constraints and compare the Round 2 signal to both native exports."""
from coordinates import COMP_LEVEL, M_LEVEL, REGIME, SMOOTH, ema, lag, peak, rising, sign, sma
from excursions import excursions
from experiment import RUN_INFO, Track, mask, trade_key
from market import OFFSET, TICK


def exclusive_direction(values):
    return mask([2 if x > 0 else 1 if x < 0 else 0 for x in values])


def flag(values):
    return mask([3 if value else 0 for value in values])


def tests(t):
    f, (raw_m, m, raw_d, d) = t.column, t.base
    vol = f["volume ratio"]
    a = f["ATR ratio"]
    cr = f["range ratio"]
    flows = f["OBV gap"]
    yield "Any executable side", t.mechanical & t.ready
    yield "Volume and ready SMA regime only", t.eligible(energy=-1,direction=-1)
    yield "Volume SMA (inclusive)", flag(v > 1 for v in vol)
    yield "Volume SMA (prior)", flag(v > 1 for v in f["prior volume ratio"])
    yield "Volume EMA", flag(v > 1 for v in f["volume EMA ratio"])
    yield "Volume WMA", flag(v > 1 for v in f["volume WMA ratio"])
    yield "Volume rising", flag(rising(f["volume"]))
    yield "Volume ratio rising", flag(rising(vol))
    yield "Volume ratio above SMA of ratio", flag(x > y for x,y in zip(vol,sma(vol,SMOOTH)))
    yield "Volume above 1 + panel magnitude cutoff", flag(v > 1+M_LEVEL for v in vol)
    yield "ATR above average", flag(v > 1 for v in a)
    yield "ATR rising", flag(rising(f["atr"]))
    yield "ATR ratio rising", flag(rising(a))
    yield "Current range compression", flag(v < COMP_LEVEL for v in cr)
    yield "Recent compression in StateSmoothBars", flag(v for v in peak([x < COMP_LEVEL for x in cr], SMOOTH))
    yield "Range ratio rising", flag(rising(cr))
    yield "Raw ROC sign", exclusive_direction(f["ROC"])
    yield "Raw OBV gap sign", exclusive_direction(flows)
    yield "EMA OBV votes sign", exclusive_direction(ema([sign(x) for x in flows], SMOOTH))
    yield "OBV rising for longs, falling for shorts", exclusive_direction([x-y for x,y in zip(f["OBV"],lag(f["OBV"]))])
    yield "Raw body vote sign", exclusive_direction(f["body vote"])
    yield "Round 2 magnitude level without slope", t.energy(m, [True]*len(m))
    yield "Round 2 WMA rising", flag(rising(m))
    yield "Round 2 raw magnitude rising", flag(rising(raw_m))
    yield "Round 2 EMA direction threshold", t.base_direction
    yield "SMA contrarian, ready-only", t.regime_mask
    yield "SMA contrarian, partial", t.regime("regime SMA",0,False)
    yield "EMA contrarian, ready-only", t.regime("regime EMA",REGIME,False)
    yield "Close vs lookback, contrarian", t.regime("regime price lag",REGIME,False)


def audit(t):
    out = t.replay(t.eligible())
    exact_native = sum(trade_key(a) == trade_key(b) for a,b in zip(out,t.native))
    print(f"{t.label}: {len(t.bars)} bars from {t.bars[0].time} to {t.bars[-1].time}")
    print(f"All {len(t.trades)} keyed prices, exits and excursion pairs verified. "
          f"Native Round 2 replay {exact_native}/{len(t.native)} by position, "
          f"{sum(trade_key(a) in t.native_ref for a in out)}/{len(out)} by execution.")
    for name, rows in (("keyed", t.trades), ("native", t.native)):
        terminal = rows[-1]
        e, x = t.index[terminal.entry], t.index[terminal.exit]
        no_close = excursions(t.bars,e,x,terminal,"full","omit")
        with_close = excursions(t.bars,e,x,terminal,"full","full")
        print(f"{name} session-close MAE/MFE: omit last bar {no_close}, include last bar {with_close}, "
              f"export {(terminal.mae, terminal.mfe)}")
    print("name\tkeyed submissions accepted\tpre-target executable sides accepted\t"
          "standalone exact successors\tfree-running trades\tfree-running shared")
    prior = 0
    for window, bit, _ in t.windows:
        prior |= window & ((1 << (bit//2*2))-1)
    prior &= t.mechanical & t.ready
    print(f"Executable pre-target sides {prior.bit_count()}")
    for name, passed in tests(t):
        accept = sum(bool(passed & (1<<bit)) for _,bit,_ in t.windows)
        cond,_,_,count,shared,*_ = t.summary(passed & t.mechanical & t.ready)
        print(name, accept, (prior & passed).bit_count(), cond,count,shared,sep="\t")

    since = t.eligible()
    conditional = t.conditional(since)
    failed = next(i for i, (p,(_,b,_)) in enumerate(zip(conditional,t.windows)) if p != b)
    fill = out[failed]
    alternate = 2*(t.index[fill.entry]-1)+(fill.side == 1)
    for kind, bit in (("keyed", t.windows[failed][1]), ("first excess", alternate)):
        i, side = bit//2, 1 if bit%2 else -1
        print(f"{kind} around trade index {failed}, side {side:+d}")
        f = t.column
        print("bar, stamp, OHLC, volume, range ratio, ATR ratio, prior ATR ratio, current volume ratio, "
              "prior volume ratio, ROC percent, OBV gap, body vote, raw magnitude, WMA magnitude, EMA direction")
        for j in range(i-SMOOTH, i+2):
            b = t.bars[j]
            row = [f[k][j] for k in ("range ratio","ATR ratio","prior ATR ratio","volume ratio",
                                      "prior volume ratio","ROC","OBV gap","body vote")]
            row += [t.base[k][j] for k in (0,1,3)]
            print(j, b.time, *(v*TICK for v in (b.open,b.high,b.low,b.close)),b.volume,
                  *(f"{x:.8f}" for x in row))
        print(f"Submitted limit {(t.bars[i].close-side*OFFSET[side])*TICK:.2f}; "
              f"executed bar {i+1}; valid from bar {t.windows[failed][2]}")
    print()


if __name__ == "__main__":
    for spec in RUN_INFO:
        audit(Track(*spec))
