"""Independent checks of the remaining formula choices."""
import json
from collections import Counter
from decimal import Decimal, ROUND_HALF_UP
from itertools import product
from math import sqrt, tanh
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape
from refinements import letter


def fmt(value, places):
    return format(Decimal(format(value, ".15g")).quantize(
        Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP), f".{places}f")


def main():
    names = ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_step150", "at_v1_stept3",
             "at_v1_setup10", "at_v1_prof50", "at_v1_decay09", "at_v2_keyed", "at_v2_oct")
    runs = [r for r in captures() if r.name in names]
    data = tape(runs)
    results = {}
    for run in runs:
        bars, ladders = data[run.name]
        counts = Counter()
        issues = Counter()
        print(run.name)
        cfg = run.settings
        for row in load_oracle(run):
            i = int(row["barIdx"]) - 1
            b, p = bars[i], bars[i-1]

            def check(column, reading, value):
                counts[column + " | " + reading] += row[column] == str(value)

            token = letter(b, p, cfg)
            if token != row["barString"]:
                kind = "token " + repr((token, row["barString"]))
                issues[kind] += 1
                if issues[kind] <= 25:
                    print(kind, i, "body,prevclose,d", round((b.close-b.open)/TICK),
                          round((b.close-p.close)/TICK), b.delta)

            n = cfg.profile_bars
            if i >= n + 1 and run.name in ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_prof50"):
                window = bars[i-n:i]
                xs = [(x.high+x.low+x.close)/3 for x in window]
                nv = sum(x.volume for x in window)
                vw = sum(x.volume * q for x, q in zip(window, xs))/nv
                mu = sum(xs)/n
                sq = sum((q-mu)**2 for q in xs)/n
                pop = sum(q*q for q in xs)/n - mu*mu
                for method, var in (("central moments", sq), ("raw moments", pop)):
                    check("vwapDist", method, fmt((b.close-vw)/sqrt(var) if var > 0 else 0, 3))

                active = int(row["valuePos"])
                std = sqrt(sq)
                limits = {
                    "typical extrema": (min(xs), max(xs)),
                    "close extrema": (min(x.close for x in window), max(x.close for x in window)),
                    "midpoint extrema": (min((x.high+x.low)/2 for x in window), max((x.high+x.low)/2 for x in window)),
                    "range extrema": (min(x.low for x in window), max(x.high for x in window)),
                    "poc extrema": (min(x.poc for x in window), max(x.poc for x in window)),
                }
                for k in (0.5, 1, 1.5, 2):
                    for center, name in ((mu, "mean"), (vw, "vwap")):
                        limits[f"{name} +/- {k} std"] = center-k*std, center+k*std
                prices = {"close": (b.close, b.close), "poc": (b.poc, b.poc),
                          "typical": ((b.high+b.low+b.close)/3,)*2, "midrange": ((b.high+b.low)/2,)*2,
                          "low/high inside": (b.low, b.high), "low/high outside": (b.high, b.low),
                          "entire body": (max(b.close,b.open), min(b.close,b.open))}
                for (name, (lo, hi)), (price, (small, large)), match_dist in product(limits.items(), prices.items(), (False, True)):
                    val = 1 if large > hi else -1 if small < lo else 0
                    if match_dist and val != sign(b.close-vw):
                        val = 0
                    check("valuePos", f"{price} vs {name}, {'signed' if match_dist else 'unconstrained'}", val)
                if i < 61 and run.name == "at_v1_keyed":
                    print("value", i, active, row["vwapDist"], "close to binned thresholds",
                          [(x, round(b.close - y[1], 2), round(b.low-y[1], 2)) for x,y in limits.items()])

            if run.name not in ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_setup10", "at_v2_keyed", "at_v2_oct"):
                continue
            past = bars[i-cfg.setup_lookback:i]
            upper = max(x.high for x in past)
            lower = min(x.low for x in past)
            top = b.high > upper
            bottom = b.low < lower
            enum = {
                "bar delta": b.delta,
                "bar delta vs previous": b.delta-p.delta,
                "bar delta share vs previous": b.delta_share-p.delta_share,
                "delta excursion imbalance": b.maxdelta+b.mindelta,
                "deltaSh one-sided": b.deltash,
                "deltaSl one-sided": b.deltasl,
            }
            for name, d in enum.items():
                for pressure, retrace in product(("none", "delta sign", "weak vs prior extreme", "within half peak", "smaller magnitude than last"),
                                              ("none", "beyond back into old range", "half range", "in prior range or same close direction")):
                    def candidate(side, old):
                        absorb = int(row["absorb"])
                        if absorb:
                            return absorb == side
                        if sign(d) != side:
                            return False
                        if pressure == "delta sign" and sign(b.delta) != side:
                            return False
                        if pressure == "weak vs prior extreme" and not (side*d > side*old.delta):
                            return False
                        if pressure == "within half peak" and not abs(b.delta) < abs(b.mindelta if side < 0 else b.maxdelta)/2:
                            return False
                        if pressure == "smaller magnitude than last" and not abs(b.delta) < abs(p.delta):
                            return False
                        target = upper if side < 0 else lower
                        if retrace == "beyond back into old range" and not side*(b.close-target)>0:
                            return False
                        if retrace == "half range" and not side*(b.location-0.5)>0:
                            return False
                        if retrace == "in prior range or same close direction" and not (side*(b.close-target)>0 or side*(b.close-p.close)>0):
                            return False
                        return True
                    old_high = max(past, key=lambda x: x.high)
                    old_low = min(past, key=lambda x: x.low)
                    prediction = "TOP" if top and candidate(-1,old_high) else "BTM" if bottom and candidate(1,old_low) else ""
                    check("setup", f"strict sweep, absorb then {name}, {pressure}, {retrace}", prediction)

            if top or bottom:
                side = -1 if top else 1
                actual = row["setup"]
                if top and bottom:
                    issues["both sweeps"] += 1
                if int(row["absorb"]) != 0 or (sign(b.delta) == side and not actual) or (actual and sign(b.delta) != side):
                    kind = (side, bool(actual), sign(b.delta) == side, int(row["absorb"]))
                    issues[str(kind)] += 1
                    if issues[str(kind)] <= 11:
                        print("setup", i, kind, "closeLoc", round(b.location,3), "dp", round(b.delta_share,4),
                              "ds h/l", b.deltash,b.deltasl, "delta", b.delta, p.delta,
                              "close relative to extreme", b.close - (upper if side < 0 else lower),
                              "bar close dir", sign(b.close-p.close), "earlier", [x.delta for x in past])
        results[run.name] = dict(sorted(counts.items()))
        print(issues)

    Path("analysis/last_readings.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
