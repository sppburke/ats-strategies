"""Score both native bar series with fixed execution, conditional and free-running."""
import csv
from functools import lru_cache
from pathlib import Path

from coordinates import D_LEVEL, M_LEVEL, REGIME, WARMUP, baseline, build, rising, sign
from excursions import excursions
from market import (
    Bar, CLOSE, COOLDOWN, ENTRY, OFFSET, POINT_VALUE, TICK, Trade,
    limit_fill, load_trades, replay_exit, session_ends, ticks,
)
from datetime import datetime
from panel import RUNS, RUN_NAMES

ROOT = Path("/mnt/data/ats-strategies-backtests/2026-11-24-replication")
BAR_DIR = ROOT / "_data" / "bardump"
NATIVE = ROOT / "_provenance" / "results"
RUN_INFO = (
    ("Sec90", RUN_NAMES[0], "NQ_Second90_20260812.csv", "rep_Strategy112Indep_Sec90_r2d_0"),
    ("Min2", RUN_NAMES[1], "NQ_Minute2_20251102.csv", "rep_Strategy112Indep_Min2_r2d_1"),
)


def load_bars(name):
    bars = []
    with (BAR_DIR / name).open(newline="") as stream:
        for i, row in enumerate(csv.DictReader(stream)):
            assert int(row["bar"]) == i
            stamp = datetime.fromisoformat(row["time"])
            assert not bars or stamp > bars[-1].time
            prices = [ticks(row[k]) for k in ("open", "high", "low", "close")]
            bars.append(Bar(stamp, *prices, int(row["volume"])))
    return bars


def mask(values):
    packed = bytearray((len(values)+3)//4)
    for i, value in enumerate(values):
        packed[i//4] |= value << (2*(i%4))
    return int.from_bytes(packed, "little")


def first_bit(bits):
    return (bits & -bits).bit_length()-1


def through(end):
    return (1 << (2*end+2))-1


def trade_key(trade):
    return trade.execution_key, trade.mae, trade.mfe


class Track:
    def __init__(self, label, oracle, bar_file, native):
        self.label = label
        self.oracle_run, self.native_run = RUNS / oracle, NATIVE / native
        self.bars = bars = load_bars(bar_file)
        self.ends = session_ends(bars)
        self.index = {bar.time: i for i, bar in enumerate(bars)}
        self.trades = load_trades(self.oracle_run)
        self.native = load_trades(self.native_run)
        self.ref = {trade_key(t) for t in self.trades}
        self.native_ref = {trade_key(t) for t in self.native}
        self.windows = []
        self.column = f = build(bars)
        self.base = baseline(f)
        for t in self.trades:
            entry, exit_ = self.index[t.entry], self.index[t.exit]
            bit = 2*(entry-1)+(t.side == 1)
            exec_trade = self.trade(bit)
            assert exec_trade and trade_key(t) == trade_key(exec_trade), (label, t.n)
            if self.windows:
                p = self.trades[t.n-1]
                start = self.index[p.exit] + (COOLDOWN if p.pnl < 0 else 0)
            else:
                start = 0
            assert start <= entry-1
            self.windows.append((through(entry-1) ^ through(start-1), bit, start))
        self.mechanical = mask([
            0 if i in self.ends else
            sum(flag for side,flag in ((-1,1),(1,2)) if self.fill(i,side) is not None)
            for i in range(len(bars)-1)])
        self.vol_mask = mask([3 if v > 1 else 0 for v in f["volume ratio"]])
        self.regime_mask = self.regime("regime SMA", REGIME, False)
        self.ready = through(len(bars)-2) ^ through(WARMUP-1)
        self.base_energy = self.energy(self.base[1], rising(self.base[1]))
        self.base_direction = self.direction(self.base[3])

    def fill(self, i, side):
        quote = self.bars[i].close-side*OFFSET[side]
        return limit_fill(self.bars[i+1], side, quote, improve=False, clamp_to_bar=True)

    def regime(self, series, ready, trend):
        return mask([
            3 if i < ready else 2 if sign(x) == (1 if not trend else -1)
            else 1 if x != 0 else 0 for i,x in enumerate(self.column[series])])

    def direction(self, values):
        return mask([2 if x > D_LEVEL else 1 if x < -D_LEVEL else 0 for x in values])

    def energy(self, values, momentum):
        return mask([3 if x > M_LEVEL and m else 0 for x,m in zip(values,momentum)])

    @lru_cache(maxsize=None)
    def trade(self, bit):
        i, side = bit//2, 1 if bit%2 else -1
        e, p = i+1, self.fill(i,side)
        if p is None:
            return None
        result = replay_exit(self.bars,self.ends,e,side,p)
        if result is None:
            return None
        x, name, price = result
        pnl = (price-p)*TICK*POINT_VALUE*side
        t = Trade(0,side,1,p,price,self.bars[e].time,self.bars[x].time,ENTRY[side],name,pnl)
        # Native R2's 90-second session-close trade includes the closing bar's high.
        last_bar = "full" if name == CLOSE else "omit"
        mae, mfe = excursions(self.bars,e,x,t,"full",last_bar)
        return Trade(0,side,1,p,price,t.entry,t.exit,t.entry_name,name,pnl,mae,mfe)

    def eligible(self, energy=None, direction=None, volume=None, regime=None, ready=None):
        return (self.mechanical
                & (self.ready if ready is None else ready)
                & (self.vol_mask if volume is None else volume)
                & (self.regime_mask if regime is None else regime)
                & (self.base_energy if energy is None else energy)
                & (self.base_direction if direction is None else direction))

    def conditional(self, eligible):
        return [first_bit(trades) if (trades := eligible & window) else None
                for window,_,_ in self.windows]

    def replay(self, eligible):
        out = []
        while eligible:
            bit = first_bit(eligible)
            t = self.trade(bit)
            if t is None:
                break
            out.append(t)
            if t.exit_name == CLOSE:
                break
            next_i = self.index[t.exit] + (COOLDOWN if t.pnl < 0 else 0)
            eligible >>= 2*next_i
            eligible <<= 2*next_i
        return out

    def summary(self, eligible):
        predicted = self.conditional(eligible)
        exact = [p == bit for p,(_,bit,_) in zip(predicted,self.windows)]
        out = self.replay(eligible)
        overlap = sum(trade_key(t) in self.ref for t in out)
        first = next((i for i, (a,b) in enumerate(zip(out,self.trades)) if trade_key(a) != trade_key(b)),
                     min(len(out),len(self.trades)))
        return (sum(exact), sum(bool(eligible & (1<<bit)) for _,bit,_ in self.windows),
                sum(p is not None and p != b for p,(_,b,_) in zip(predicted,self.windows)),
                len(out), overlap, round(2*overlap/(len(out)+len(self.trades)), 6), first,
                str(out[-1].exit) if out else "")
