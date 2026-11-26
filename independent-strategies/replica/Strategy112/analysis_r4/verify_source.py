"""Check a separate transcription of the NinjaScript and compare the Round 3 control."""
from collections import deque
from math import sqrt

from compare import decide, prepare, model, ROUND3
from data import load, ROOT
from market import load_trades
from release import SELECTED, check_source
from replay import full_key


class Mean:
    def __init__(self, count):
        self.period = count
        self.rolling = deque()
        self.total = 0.0

    def update(self, value):
        if len(self.rolling) == self.period:
            self.total -= self.rolling.popleft()
        self.rolling.append(value)
        self.total += value
        return self.total / len(self.rolling)


def branch(value):
    return (value > 0) - (value < 0)


def source_signals(run):
    p = run.p
    range_sma = Mean(p("CompressionLookback"))
    atr = Mean(p("ATRLookback"))
    atr_sma = Mean(p("ATRAvgLookback"))
    volume_sma = Mean(p("VolumeLookback"))
    obv_sma = Mean(p("OBVSmaPeriod"))
    body_sma = Mean(p("BarStructureLookback"))
    regime_sma = Mean(p("RegimePeriod"))
    n = p("ROCPeriod")
    alpha = 2 / (1 + p("StateSmoothBars"))
    closes = []
    obv = 0
    energy = direction = 0.0
    signals = []
    trace = []
    for i, b in enumerate(run.history.bars):
        previous_close = closes[-1] if closes else b.open
        delta = b.high - b.low
        current_atr = atr.update(max(delta,abs(b.high-previous_close),abs(b.low-previous_close)))
        closes.append(b.close)
        range_mean = range_sma.update(delta)
        atr_mean = atr_sma.update(current_atr)
        volume_mean = volume_sma.update(b.volume)
        compression = max(0.,1. - (delta/range_mean if range_mean>0 else 1.)/p("CompressionThreshold"))
        expansion = sqrt(max(0.,current_atr/atr_mean-1.)) if atr_mean>0 else 0.
        volume_surge = min(1.,max(0.,b.volume/volume_mean-1.)) if volume_mean>0 else 0.
        raw_energy = 0.1*compression + 0.2*expansion + 0.7*volume_surge

        reference = closes[max(0,i-n)]
        roc = 100.*(b.close-reference)/reference if reference>0 else 0.
        roc = max(-1.,min(1.,roc))
        obv += branch(b.close-previous_close)*b.volume if i else 0
        flow = branch(obv-obv_sma.update(obv))
        structure = body_sma.update(branch(b.close-b.open))
        raw_direction = 0.5*roc + 0.3*flow + 0.2*structure
        last_energy = energy
        if i:
            energy = alpha*raw_energy + (1-alpha)*energy
            direction = alpha*raw_direction + (1-alpha)*direction
        else:
            energy = raw_energy
            direction = raw_direction
        reference = regime_sma.update(b.close)
        if i < run.warmup():
            continue
        side = branch(direction)
        trace.append((i, energy, energy-last_energy, direction))
        if energy <= p("MagnitudeThreshold") or energy <= last_energy or abs(direction) <= p("DirectionThreshold"):
            continue
        if p("EnableRegimeFilter") and i >= p("RegimePeriod"):
            gap = b.close-reference
            if gap == 0 or (gap > 0) != ((side == 1) == p("RegimeTrendFollow")):
                continue
        signals.append((i,side))
    return signals,dict((i,(m,dm,d)) for i,m,dm,d in trace)


def main():
    runs = load()
    check_source(runs)
    prepared = prepare(runs)
    modeled = {}
    tested = set()
    for run in runs.values():
        if not run.trades:
            continue
        profile = run.frame,*(run.p(name) for name in ("CompressionThreshold","MagnitudeThreshold",
                           "DirectionThreshold","StateSmoothBars","EnableRegimeFilter"))
        if profile in tested:
            continue
        tested.add(profile)
        actual, trace = source_signals(run)
        proposed = [t for t in decide(run,*prepared[run.frame],SELECTED) if t[0]>=run.warmup()]
        assert proposed == actual, (run.name, set(proposed)^set(actual))
        modeled[profile] = trace
        print(run.name, len(run.history.bars), "bars, pre-execution signals",len(actual))
    print("Source transcription agrees at every eligible bar in",len(tested),"distinct profiles")

    _, old = model(runs,prepared,ROUND3)
    for frame, directory in (("S90","rep_Strategy112Indep_Sec90_r3v_0"),
                             ("M2","rep_Strategy112Indep_Min2_r3v_1")):
        native = load_trades(ROOT/"_provenance/results"/directory)
        sim = old[frame,"base"]
        assert list(map(full_key,native)) == list(map(full_key,sim))
        print(frame,"Round 3 control matches its saved native execution and excursion rows",len(native))

    for frame in ("S90","M2"):
        r = runs[frame,"raw"]
        profile = r.frame,*(r.p(name) for name in ("CompressionThreshold","MagnitudeThreshold",
                            "DirectionThreshold","StateSmoothBars","EnableRegimeFilter"))
        trace = modeled[profile]
        i = r.history.at[r.trades[0].entry]-1
        print(frame, "first keyed raw signal", i, r.history.bars[i].time,
              "selected energy, change, direction", *(f"{v:.9f}" for v in trace[i]))


if __name__ == "__main__":
    main()
