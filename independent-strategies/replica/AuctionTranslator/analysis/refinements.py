"""Fixed refinements to the historical letter, profile, and setup readings."""
import json
from collections import Counter
from itertools import product
from math import sqrt, tanh
from pathlib import Path

from reference import TICK, captures, load_oracle, sign, tape


def letter(bar, prior, cfg, start_delta=0.5, conflict_delta=0.6,
           peak_delta=2, conflict_price="any", direction="delta first"):
    body = (bar.close - bar.open) / TICK
    size = abs(bar.delta)
    move = abs(body)
    opposite = sign(body) == -sign(bar.delta) and bar.delta and body
    conflict = {
        "any": bool(opposite), "full": bool(opposite and move >= cfg.step_ticks),
        "half": bool(opposite and move >= cfg.step_ticks / 2),
    }[conflict_price]
    if size >= cfg.step_delta * conflict_delta and conflict:
        return "^"
    if move < cfg.step_ticks and size < cfg.step_delta * start_delta:
        return ""
    if direction == "delta first":
        side = sign(bar.delta) if size >= cfg.step_delta * start_delta else sign(body)
    else:
        side = sign(body) if move >= cfg.step_ticks else sign(bar.delta)
    strong = move >= 2 * cfg.step_ticks or size >= peak_delta * cfg.step_delta
    if side > 0:
        return "B" if strong else "b"
    return "S" if strong else "s"


def summaries(bars, i, size):
    prices = {"typical": [(b.high + b.low + b.close) / 3 for b in bars],
              "close": [b.close for b in bars], "midrange": [(b.high + b.low) / 2 for b in bars],
              "weighted close": [(b.high + b.low + 2 * b.close) / 4 for b in bars]}
    weights = [b.volume for b in bars]
    total = sum(weights)
    for name, points in prices.items():
        mean = sum(points) / size
        vwap = sum(p * w for p, w in zip(points, weights)) / total
        for anchor, center in (("mean", mean), ("vwap", vwap)):
            for weighted, dof in product((False, True), (0, 1)):
                base = [w * size / total for w in weights] if weighted else [1] * size
                std = sqrt(sum(w * (p - center) ** 2 for p, w in zip(points, base)) / (size - dof))
                yield name, anchor, weighted, dof, center, std


def main():
    runs = [run for run in captures() if run.name in
            ("at_v1_keyed", "at_v1_oct", "at_v1_t1000", "at_v1_prof50", "at_v1_setup10",
             "at_v1_stept3", "at_v1_step150", "at_v1_decay09", "at_v1_scale1", "at_v2_keyed", "at_v2_oct")]
    data = tape(runs)
    results = {}
    for run in runs:
        bars, _ = data[run.name]
        cfg = run.settings
        rows = load_oracle(run)
        by_index = {int(row["barIdx"])-1: row for row in rows}
        counts = Counter()

        for seed in (0, 1, 2, 3, cfg.window - 1, cfg.window, cfg.window + 1):
            arg = 0.0
            for j in range(len(bars)-1):
                if j in by_index:
                    value = f"{100 * tanh(arg / cfg.arg_scale):.2f}"
                    counts[f"score | zero origin, first vote at closed index {seed}"] += value == by_index[j]["score"]
                token = letter(bars[j], bars[max(0, j-1)], cfg) if j >= seed else ""
                arg = cfg.arg_decay * arg + (1 if token in ("B", "b") else -1 if token in ("S", "s") else 0)

        for row in rows:
            i = int(row["barIdx"]) - 1
            b, p = bars[i], bars[i - 1]

            def check(column, reading, value):
                counts[column + " | " + reading] += row[column] == str(value)

            check("diverge", "delta sign on conflicting close change",
                  sign(b.delta) if sign(b.delta) == -sign(b.close-p.close) else 0)
            check("diverge", "delta sign on conflicting candle",
                  sign(b.delta) if sign(b.delta) == -sign(b.close-b.open) else 0)
            check("diverge", "delta sign on opposing close midpoint",
                  sign(b.delta) if sign(b.delta) == -sign(b.location-0.5) else 0)

            for start, conflict, peak, price, direction in product(
                    (0.5, 0.6, 1), (0.5, 0.6, 1), (1, 2), ("any", "half", "full"),
                    ("delta first", "price first")):
                check("barString",
                      f"delta vote {start} steps, balance {conflict} steps with {price} opposite body, strong delta {peak} steps, {direction}",
                      letter(b, p, cfg, start, conflict, peak, price, direction))

            # Profile uses the completed bar's close against a preceding rolling
            # reference. Try equally weighted versus volume-weighted dispersion
            # and population versus sample normalization, independently of VWAP.
            if run.name in ("at_v1_keyed", "at_v1_t1000", "at_v1_oct", "at_v1_prof50"):
                size = cfg.profile_bars
                buffer = {}
                for offset in (0, 1):
                    end = i + 1 - offset
                    for name, anchor, weighted, dof, center, std in summaries(bars[end-size:end], i, size) if end >= size else ():
                        buffer.setdefault((offset, name), {})[anchor, weighted, dof] = (center, std)
                for offset, name, anchor, weighted, dof in product((0, 1), ("typical", "close", "midrange", "weighted close"), ("mean", "vwap"), (False, True), (0, 1)):
                    stats = buffer.get((offset, name))
                    if stats and i >= size + 1:
                        center = stats["vwap", weighted, dof][0]
                        dev = stats[anchor, weighted, dof][1]
                        value = (b.close - center) / dev if dev else 0
                    else:
                        value = 0
                    check("vwapDist", f"{name}, end offset {offset}, VWAP center, {'weighted' if weighted else 'equal'} dispersion about {anchor} with {dof} DOF correction",
                          f"{value:.3f}")

                # These are the already-captured reference values, solely for
                # distinguishing the signed value flag from distance itself.
                z = float(row["vwapDist"])
                for width in (1, cfg.arg_scale, 2):
                    for gate in ("none", "close midpoint", "delta sign", "range outside", "close breaks previous"):
                        inside = z >= width or z <= -width
                        if gate == "close midpoint":
                            inside &= sign(z) == sign(b.location - 0.5)
                        elif gate == "delta sign":
                            inside &= sign(z) == sign(b.delta)
                        elif gate == "range outside":
                            inside &= (b.low > p.low if z > 0 else b.high < p.high)
                        elif gate == "close breaks previous":
                            inside &= (b.close > p.high if z > 0 else b.close < p.low)
                        check("valuePos", f"observed VWAP distance {width} and {gate}", sign(z) if inside else 0)

            # A sweep may be on the observation bar or the bar that it
            # reverses. Compare strict and tied extrema and exhaustions.
            for length, when, gate, strict in product(("prior n", "incl n"), (0, 1),
                    ("close", "body", "delta", "close or delta", "body or delta", "midpoint",
                     "weak or divergent", "weak or absorb", "close or absorb", "delta displacement",
                     "close and weaker delta", "close and opposite delta"), (False, True)):
                if run.name not in ("at_v1_keyed", "at_v1_oct", "at_v1_setup10", "at_v1_t1000", "at_v2_keyed", "at_v2_oct"):
                    continue
                j = i - when
                test = bars[j]
                n = cfg.setup_lookback - (length == "incl n")
                past = bars[j-n:j]
                top = test.high > max(x.high for x in past) if strict else test.high >= max(x.high for x in past)
                btm = test.low < min(x.low for x in past) if strict else test.low <= min(x.low for x in past)
                body_side = sign(b.close - b.open)
                close_side = sign(b.close - p.close)
                delta_side = sign(b.delta)
                absorb = int(row["absorb"])
                diverge = int(row["diverge"])
                for side in (-1, 1):
                    ok = {
                        "close": close_side == side, "body": body_side == side, "delta": delta_side == side,
                        "close or delta": side in (close_side, delta_side), "body or delta": side in (body_side, delta_side),
                        "midpoint": sign(b.location - 0.5) == side,
                        "weak or divergent": sign(b.location - 0.5) == side or -diverge == side,
                        "weak or absorb": sign(b.location - 0.5) == side or absorb == side,
                        "close or absorb": close_side == side or absorb == side,
                        "delta displacement": sign(b.delta - p.delta) == side,
                        "close and weaker delta": close_side == side and sign(b.delta - p.delta) == side,
                        "close and opposite delta": close_side == side and delta_side == side,
                    }[gate]
                    if side == -1:
                        top &= ok
                    else:
                        btm &= ok
                check("setup", f"{length}, extreme at lag {when}, {gate}, {'strict' if strict else 'inclusive'}",
                      "TOP" if top else "BTM" if btm else "")

        results[run.name] = dict(sorted(counts.items()))
    Path("analysis/refinements.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
