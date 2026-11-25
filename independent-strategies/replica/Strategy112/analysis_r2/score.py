"""Score fixed coordinate readings against both full runs, with the historical latch.

Candidate coordinates are defined in readings.py. First screen each coordinate
against the base's other coordinate and against the other coordinate omitted.
Then pair the best fixed readings from each screen. Every evaluation is saved.
"""
import csv
import json
from itertools import product
from pathlib import Path

from audit import RUNS, baseline, load_market
from features import BARS_REQUIRED, DIR_THRESHOLD, MAG_THRESHOLD, OBV, REGIME, build
from market import (CLOSE, COOLDOWN, ENTRY, OFFSET, POINT_VALUE, TICK,
                    limit_fill, load_trades, replay_exit, session_ends)
from readings import SMOOTHERS, direction_bank, magnitude_bank, momentum_pass

HERE = Path(__file__).resolve().parent
BASE_M = ("recent maximum compression × relative ATR × volume excess", "EMA", "volume above mean")
BASE_D = ("ATR-scaled ROC + OBV sign + recent close displacement", "SMA")
NO_M = ("magnitude omitted", "raw", "volume above mean")
NO_D = ("both quadrants enabled", "raw")
WARMUPS = (BARS_REQUIRED, OBV, OBV + BARS_REQUIRED)
DEFAULT_WARMUP = WARMUPS[-1]
MODES = ("volume above mean", "rising raw magnitude", "rising smooth magnitude",
         "raw magnitude above smoothed magnitude", "volume ratio rising", "magnitude upward crossing")


def mask_for(values):
    """Use bits 2*i (short) and 2*i+1 (long) in bar order."""
    result = bytearray((len(values) + 3) // 4)
    for i, value in enumerate(values):
        result[i//4] |= value << (2*(i % 4))
    return int.from_bytes(result, "little")


def first_bit(mask):
    return (mask & -mask).bit_length() - 1


def interval(first, last):
    return ((1 << (2*last+2)) - 1) ^ ((1 << (2*first)) - 1) if first <= last else 0


class Track:
    def __init__(self, label, oracle_path, native_path):
        self.label = label
        self.bars = bars = load_market(label)
        self.ends = session_ends(bars)
        self.ref = load_trades(oracle_path)
        self.native = load_trades(native_path)
        self.actual = {t.execution_key for t in self.ref}
        self.actual_fills = {t.fill_key for t in self.ref}
        self.idx = {b.time: i for i,b in enumerate(bars)}
        self.f = build(bars)
        self.full = interval(0, len(bars)-1)
        self.windows = []
        start = 0
        for t in self.ref:
            e, x = self.idx[t.entry], self.idx[t.exit]
            expected = 2*(e-1) + (t.side == 1)
            quote = bars[e-1].close - t.side*OFFSET[t.side]
            executable = limit_fill(bars[e], t.side, quote, improve=False, clamp_to_bar=True) == t.entry_price
            self.windows.append((interval(start, e-1), expected if executable else None))
            start = x + (COOLDOWN if t.pnl < 0 else 0)

        limits = [0] * len(bars)
        volume, regime = self.f["volume"], self.f["sma"]
        for i,b in enumerate(bars[:-1]):
            if i in self.ends or volume[i] <= 1:
                continue
            for side, bit in ((-1,1), (1,2)):
                if i >= REGIME and regime[i] != side:
                    continue
                if limit_fill(bars[i+1], side, b.close - side*OFFSET[side], improve=False) is not None:
                    limits[i] |= bit
        self.mechanical = mask_for(limits)
        self.masks_m = {NO_M: self.full}
        self.masks_d = {NO_D: self.full}
        self.exit_cache = {}

    def build_masks(self):
        bars, f = self.bars, self.f
        volume = f["volume"]
        for name, raw in magnitude_bank(bars, f):
            for smooth, transform in SMOOTHERS.items():
                adjusted = transform(raw)
                above = [i for i in range(1, len(raw)) if adjusted[i] > MAG_THRESHOLD]
                for mode in MODES:
                    values = [0] * len(raw)
                    if mode == "volume above mean":
                        for i in above:
                            values[i] = 3
                    elif mode == "magnitude upward crossing":
                        for i in above:
                            if adjusted[i-1] <= MAG_THRESHOLD:
                                values[i] = 3
                    else:
                        for i in above:
                            if momentum_pass(mode, i, raw, adjusted, volume):
                                values[i] = 3
                    self.masks_m[name, smooth, mode] = mask_for(values)
        for name, raw in direction_bank(bars, f):
            for smooth, transform in SMOOTHERS.items():
                adjusted = transform(raw)
                values = [2 if d > DIR_THRESHOLD else 1 if d < -DIR_THRESHOLD else 0 for d in adjusted]
                self.masks_d[name, smooth] = mask_for(values)

        if BASE_D not in self.masks_d:
            raise AssertionError(f"Base direction missing from {list(self.masks_d)[:70]}")
        mm, dd, base_signals = baseline(bars, f)
        new = self.entry_mask(BASE_M, BASE_D, DEFAULT_WARMUP)
        old = self.mechanical & mask_for([2 if s==1 else 1 if s==-1 else 0 for s in base_signals])
        assert new == old, self.label

    def entry_mask(self, m, d, warm, transition=False):
        mask = self.masks_m[m] & self.masks_d[d]
        ready = self.full ^ interval(0, warm-1)
        if transition:
            mask &= ready
            mask &= ~(mask << 2)
        return mask & self.mechanical & ready

    def conditional(self, mask):
        correct = 0
        for window, expected in self.windows:
            avail = mask & window
            correct += bool(avail) and first_bit(avail) == expected
        return correct

    def first_exact(self, mask):
        window, expected = self.windows[0]
        avail = mask & window
        return bool(avail) and first_bit(avail) == expected

    def execution(self, entry, side):
        cache_key = (entry, side)
        if cache_key not in self.exit_cache:
            quote = self.bars[entry-1].close - side*OFFSET[side]
            price = limit_fill(self.bars[entry], side, quote, improve=False, clamp_to_bar=True)
            x = replay_exit(self.bars, self.ends, entry, side, price)
            self.exit_cache[cache_key] = (price, x)
        return self.exit_cache[cache_key]

    def run(self, mask):
        out = []
        while mask:
            pos = first_bit(mask)
            entry = pos//2 + 1
            side = 1 if pos % 2 else -1
            price, result = self.execution(entry, side)
            if result is None:
                break
            exit_, exit_name, exit_price = result
            out.append((entry, side, price, exit_, exit_name, exit_price))
            if exit_name == CLOSE:
                break
            until = 2 * (exit_ + (COOLDOWN if side*(exit_price-price)<0 else 0))
            mask = (mask >> until) << until
        return out

    def score(self, mask):
        executions = self.run(mask)
        match = fill_match = 0
        for e, s, p, x, name, px in executions:
            key = self.bars[e].time, s, p
            fill_match += key in self.actual_fills
            match += (key, 1, ENTRY[s], self.bars[x].time, name, px,
                      (px-p)*TICK*POINT_VALUE*s) in self.actual
        first = executions[0] if executions else None
        last = executions[-1] if executions else None
        return {
            "conditional": self.conditional(mask),
            "oracle": len(self.ref),
            "trades": len(executions),
            "fill_matches": fill_match,
            "execution_matches": match,
            "f1": 2*match/(len(executions)+len(self.ref)),
            "first_exact": bool(first) and (self.bars[first[0]].time, first[1], first[2]) == self.ref[0].fill_key,
            "first": str(self.bars[first[0]].time) if first else None,
            "last": str(self.bars[last[3]].time) if last else None,
        }


def main():
    tracks = []
    for args in RUNS:
        track = Track(*args)
        track.build_masks()
        tracks.append(track)
        print(f"{track.label}: {len(track.masks_m)} magnitude and {len(track.masks_d)} direction readings", flush=True)
        track.f = None

    scores = {}

    def evaluate(m, d, warm=DEFAULT_WARMUP, transition=False):
        key = m,d,warm,transition
        if key not in scores:
            scores[key] = {
                "magnitude": m, "direction": d, "warmup": warm, "state_transition": transition,
                **{t.label: t.score(t.entry_mask(m,d,warm,transition)) for t in tracks},
            }
        return scores[key]

    def by_f1(row):
        return sum(row[t.label]["f1"] for t in tracks)

    def by_conditional(row):
        return sum(row[t.label]["conditional"]/len(t.ref) for t in tracks)

    def best(pool, key, attr, count=16):
        ranked = sorted(pool, key=key, reverse=True)
        return list(dict.fromkeys(row[attr] for row in ranked))[:count]

    def eligible(row):
        return not (any("omitted" in s for s in row["magnitude"]+row["direction"])
                    or any("ablation" in s for s in row["direction"]))

    base = evaluate(BASE_M, BASE_D)
    print("Baseline", base, flush=True)
    first_mag = [evaluate(m, BASE_D) for m in tracks[0].masks_m]
    first_dir = [evaluate(BASE_M, d) for d in tracks[0].masks_d]
    mag_nod = [evaluate(m, NO_D) for m in tracks[0].masks_m]
    dir_nom = [evaluate(NO_M, d) for d in tracks[0].masks_d]

    mags = {BASE_M}
    dirs = {BASE_D}
    for screen in (first_mag, mag_nod):
        for key in (by_f1, by_conditional):
            mags.update(best(screen, key, "magnitude"))
    for screen in (first_dir, dir_nom):
        for key in (by_f1, by_conditional):
            dirs.update(best(screen, key, "direction"))
    for m,d in product(sorted(mags), sorted(dirs)):
        evaluate(m,d)

    # Alternative readiness and the crossing of the joint coordinate state are
    # fixed, independent readings. Apply to the baseline and top combined rules.
    pair_scores = [row for row in scores.values() if eligible(row)
                   and row["magnitude"] != NO_M and row["direction"] != NO_D]
    timed = [base]
    for key in (by_f1, by_conditional):
        timed.extend(sorted(pair_scores, key=key, reverse=True)[:24])
    for row in timed:
        for warm, transition in product(WARMUPS, (False, True)):
            evaluate(row["magnitude"], row["direction"], warm, transition)

    results = list(scores.values())
    with (HERE / "scores.json").open("w") as stream:
        json.dump(results, stream, separators=(",", ":"))
        stream.write("\n")
    labels = [t.label for t in tracks]
    fields = ["magnitude", "direction", "warmup", "state_transition"] + [
        f"{label}_{name}" for label in labels for name in base[label]
    ]
    with (HERE / "scores.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fields)
        writer.writeheader()
        for row in results:
            writer.writerow({**{f: row[f] for f in fields[:4]},
                             **{f"{label}_{name}": v for label in labels for name, v in row[label].items()}})

    print(f"Scored {len(results)} fixed readings, pairing {len(mags)} magnitudes and {len(dirs)} directions.")
    scope = [
        r for r in results if eligible(r) and r["magnitude"] != NO_M and r["direction"] != NO_D
        and not r["magnitude"][0].endswith("only")
    ]
    for order in (by_f1, by_conditional, lambda r: (r["Sec90"]["first_exact"] and r["Min2"]["first_exact"],by_f1(r))):
        for row in sorted(scope, key=order, reverse=True)[:12]:
            print(row)
        print()


if __name__ == "__main__":
    main()
