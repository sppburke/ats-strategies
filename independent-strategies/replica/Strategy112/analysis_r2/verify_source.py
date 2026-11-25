"""Replay a direct transcription of the C# statements in price units."""
from collections import deque
from math import sqrt

from audit import RUNS, BASELINE, load_market
from compare import choose_reading, compute_signal
from features import build, sign
from market import TICK, load_trades, session_ends
from replay import overlap, simulate
from verify import panel_check


def source_formula(bars, p, bars_required):
    ranges = deque(maxlen=p["CompressionLookback"])
    atr_values = deque(maxlen=p["ATRAvgLookback"])
    volumes = deque(maxlen=p["VolumeLookback"])
    obv_values = deque(maxlen=p["OBVSmaPeriod"])
    bodies = deque(maxlen=p["BarStructureLookback"])
    regime = deque(maxlen=p["RegimePeriod"])
    mag_buffer = deque(maxlen=p["StateSmoothBars"])
    alpha = 2/(p["StateSmoothBars"]+1)
    first_eligible = max(p[k] for k in ("CompressionLookback","ATRLookback","ATRAvgLookback",
                                       "VolumeLookback","ROCPeriod","OBVSmaPeriod",
                                       "BarStructureLookback","StateSmoothBars")) + bars_required
    atr = obv = signed_direction = energy = mag_sum = weighted_sum = 0
    signals = []
    for i,b in enumerate(bars):
        previous_close = bars[max(0,i-1)].close*TICK
        o,h,l,c = (price*TICK for price in (b.open,b.high,b.low,b.close))
        ranges.append(h-l)
        range_mean = sum(ranges)/len(ranges)
        compression = float((ranges[-1]/range_mean if range_mean else 1) < p["CompressionThreshold"])

        tr = max(h-l,abs(h-previous_close),abs(l-previous_close))
        length = min(i+1,p["ATRLookback"])
        atr = ((length-1)*atr+tr)/length
        prior_atr = sum(atr_values)/len(atr_values) if atr_values else atr
        prior_volume = sum(volumes)/len(volumes) if volumes else b.volume
        atr_excess = max(0,atr/prior_atr-1) if prior_atr else 0
        volume_excess = max(0,b.volume/prior_volume-1) if prior_volume else 0
        raw = sqrt((compression**2+atr_excess**2+volume_excess**2)/3)
        # Standard NT WMA recurrence for bars that do not remove the last bar.
        period = min(i+1,p["StateSmoothBars"])
        if len(mag_buffer)==p["StateSmoothBars"]:
            weighted_sum -= mag_sum
            mag_sum -= mag_buffer[0]
        mag_sum += raw
        weighted_sum += period*raw
        mag_buffer.append(raw)
        previous_energy = energy
        energy = weighted_sum/(period*(period+1)/2)
        atr_values.append(atr)
        volumes.append(b.volume)

        old_close = bars[max(0,i-p["ROCPeriod"])].close*TICK
        roc = max(-1,min(1,100*(c-old_close)/old_close)) if old_close>0 else 0
        obv += sign(c-previous_close)*b.volume
        obv_values.append(obv)
        bodies.append(sign(c-o))
        direction = (roc+sign(obv-sum(obv_values)/len(obv_values))+sum(bodies)/len(bodies))/3
        signed_direction = direction if not i else alpha*direction+(1-alpha)*signed_direction

        regime.append(c)
        side = sign(signed_direction)
        if (i < first_eligible or b.volume <= sum(volumes)/len(volumes) or
                energy <= p["MagnitudeThreshold"] or abs(signed_direction) <= p["DirectionThreshold"] or
                energy <= previous_energy):
            signals.append(0)
        elif (p["EnableRegimeFilter"] and i >= p["RegimePeriod"] and
              sign(c-sum(regime)/len(regime)) != (side if p["RegimeTrendFollow"] else -side)):
            signals.append(0)
        else:
            signals.append(side)
    return signals


def main():
    panel, primary, secondary = panel_check()
    winner, *_ = choose_reading()
    for (name, oracle_path, _), settings in zip(RUNS,(primary,secondary)):
        bars = load_market(name)
        expected = compute_signal(bars,build(bars),winner)[3]
        direct = source_formula(bars,panel,int(settings["BarsRequiredToTrade"]))
        differences = [i for i,(a,b) in enumerate(zip(expected,direct)) if a!=b]
        assert len(expected) == len(direct)
        ends = session_ends(bars)
        model = simulate(bars,ends,direct,BASELINE)
        assert model == simulate(bars,ends,expected,BASELINE)
        latch_bar = next(i for i,b in enumerate(bars) if b.time == model[-1].exit)
        assert all(i > latch_bar for i in differences), (name,differences[:30])
        ref = load_trades(oracle_path)
        _, exact, _ = overlap(model,ref)
        assert (len(model),exact) == (winner[name]["trades"],winner[name]["execution_matches"])
        print(f"{name}: source transcription agrees on {len(bars)-len(differences):,}/{len(bars):,} bar decisions, "
              f"{exact}/{len(ref)} modeled executions")
        for i in differences:
            print(f"  Post-latch bar {i} ({bars[i].time}): rolling WMA arithmetic breaks an equal-magnitude tie. "
                  "The historical latch suppresses the decision.")
    print("Native NT8 compilation and replays are pending.")


if __name__ == "__main__":
    main()
