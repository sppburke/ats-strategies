"""Score fixed location bands, footprint checks, and exact byte formatting."""
import json
from collections import Counter
from itertools import product
from math import sqrt
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape
from last_readings import fmt


def main():
    names = ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_setup10",
             "at_v1_prof50", "at_v2_keyed", "at_v2_oct")
    runs = [r for r in captures() if r.name in names]
    data = tape(runs)
    results = {}
    for run in runs:
        cfg = run.settings
        bars, ladders = data[run.name]
        counts = Counter()
        print(run.name)
        for row in load_oracle(run):
            i = int(row["barIdx"])-1
            b, p = bars[i], bars[i-1]

            def check(column, name, prediction):
                counts[column+" | "+name] += str(prediction) == row[column]

            for key, value, places in (("closeLoc", b.location, 3), ("deltaPct", b.delta_share, 4)):
                check(key, "away from zero", fmt(value,places))
                check(key, "nearest even", f"{value:.{places}f}")
            if run.name in ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_prof50"):
                n = cfg.profile_bars
                if i >= n + 1:
                    window = bars[i-n:i]
                    x = [(old.high+old.low+old.close)/3 for old in window]
                    center = sum(old.volume*px for old,px in zip(window,x))/sum(old.volume for old in window)
                    mean = sum(x)/n
                    sd = sqrt(sum((px-mean)**2 for px in x)/n)
                    d = (b.close-center)/sd
                else:
                    d = 0.0
                displayed = fmt(d, 3)
                check("vwapDist", "signed rounded zero", displayed)
                check("vwapDist", "unsigned rounded zero", displayed if displayed != "-0.000" else "0.000")
                if displayed != row["vwapDist"]:
                    print("vwap", i+1, repr(d), displayed, row["vwapDist"])
                if i >= cfg.profile_bars+1:
                    size = cfg.profile_bars
                    for offset, mode in product((0,1),("range", "poc", "typical", "close", "midpoints", "volume-weighted bands")):
                        window = bars[i+offset-size:i+offset]
                        if mode == "range":
                            low, high = min(e.low for e in window), max(e.high for e in window)
                        else:
                            reference = {
                                "poc": lambda e:e.poc, "typical": lambda e:(e.high+e.low+e.close)/3,
                                "close":lambda e:e.close, "midpoints":lambda e:(e.high+e.low)/2,
                                "volume-weighted bands": lambda e:(e.high+e.low+e.close)/3,
                            }[mode]
                            low, high = min(map(reference,window)), max(map(reference,window))
                        for trim in (0, 0.1, 0.2, 0.3):
                            low_edge, high_edge = low + trim*(high-low), high - trim*(high-low)
                            for pad in (0, TICK, 2*TICK, 3*TICK):
                                for actual, measure in (("close",b.close), ("typical",(b.high+b.low+b.close)/3)):
                                    val = 1 if measure > high_edge+pad else -1 if measure < low_edge-pad else 0
                                    check("valuePos", f"{actual}, {mode}, offset {offset}, trim {trim}, pad {pad}", val)
                    # The outer band may be based on the bar's footprint
                    # volume rather than its close or one summary statistic.
                    win = bars[i-size:i]
                    hi,lo = max(e.poc for e in win),min(e.poc for e in win)
                    for gate in ("none", "delta", "bar movement", "price close location", "close vs open", "POC follows"):
                        up = b.close > hi
                        down = b.close < lo
                        up &= {"none":True, "delta": b.delta>0,"bar movement":b.close>p.close,
                               "price close location":b.location>0.5,"close vs open":b.close>b.open,
                               "POC follows": b.poc > p.poc}[gate]
                        down &= {"none":True, "delta": b.delta<0,"bar movement":b.close<p.close,
                                 "price close location":b.location<0.5,"close vs open":b.close<b.open,
                                 "POC follows": b.poc < p.poc}[gate]
                        check("valuePos",f"close outside prior POC extrema and {gate}",1 if up else -1 if down else 0)

            n = cfg.setup_lookback
            window = bars[i-n:i]
            hi,lo = max(x.high for x in window),min(x.low for x in window)
            for base, loc, delta_gate, absorb_mode, scope in product(
                    ("delta sign", "strictly inside prev delta", "preexisting pressure"),
                    (0, 0.1, 0.2, 0.3, 0.4), ("none", "flow reversal", "cumulative reversal"),
                    ("none", "override", "or"), ("none", "close returns", "outside both")):
                setup = ""
                for side, sweep, level in ((-1, b.high > hi, hi), (1,b.low < lo,lo)):
                    if not sweep:
                        continue
                    toward = b.location if side > 0 else 1-b.location
                    rule = {"delta sign": b.delta*side > 0,
                            "strictly inside prev delta": (b.delta-p.delta)*side > 0,
                            "preexisting pressure": side*sum(x.delta for x in window)<0}[base]
                    rule &= toward >= loc
                    if delta_gate == "flow reversal":
                        rule &= side*p.delta < 0
                    elif delta_gate == "cumulative reversal":
                        rule &= side*sum(x.delta for x in window)<0
                    if scope == "close returns":
                        rule &= side*(b.close-level)>0
                    elif scope == "outside both":
                        rule &= b.high > hi and b.low < lo
                    absorption = int(row["absorb"])
                    if absorb_mode == "override" and absorption:
                        rule = side == absorption
                    elif absorb_mode == "or":
                        rule |= side == absorption
                    if rule:
                        setup = "TOP" if side < 0 else "BTM"
                        break
                check("setup",f"{base}, gate at {loc} close, {delta_gate}, absorb {absorb_mode}, {scope}",setup)
        results[run.name] = dict(sorted(counts.items()))
    Path("analysis/boundary_readings.json").write_text(json.dumps(results,indent=2)+"\n")


if __name__ == "__main__":
    main()
