"""Test release scores that combine the relative ATR and volume as limited factors."""
from itertools import product
import json

from audit import RUNS
from features import COMP, COMP_THRESHOLD, ema, lag
from readings import direction_bank, rolling_peak
from refine import SELECTED_D, read_direction, read_magnitude
from score import BASE_D, DEFAULT_WARMUP, HERE, Track, mask_for


def release_scores(bars, f):
    range_mean_before = lag(ema([b.high-b.low for b in bars],COMP),1)
    exp_range = [((b.high-b.low)/v if v else 1) for b,v in zip(bars,range_mean_before)]
    for range_name, ratio in (("SMA range", f["comp"]), ("previous EMA range",exp_range)):
        compression = [min(1, COMP_THRESHOLD/c) if c else 1 for c in ratio]
        coil = lag(list(rolling_peak(compression, COMP)), 1)
        for name, atr, vol in (
            ("same-bar ratio baselines", f["atr"], f["volume"]),
            ("previous ratio baselines", f["atr_prior"], f["volume_prior"]),
        ):
            excess = [max(0,v-1) for v in vol]
            prefix = f"prior CompressionLookback peak ({range_name}, {name})"
            yield prefix + " × ATR ratio × min(ATR ratio, volume excess)", [
                c*a*min(a,v) for c,a,v in zip(coil,atr,excess)]
            yield prefix + " × min(ATR ratio, volume excess)", [
                c*min(a,v) for c,a,v in zip(coil,atr,excess)]
            yield prefix + " × min(1, ATR ratio) × volume excess", [
                c*min(1,a)*v for c,a,v in zip(coil,atr,excess)]
            yield prefix + " × ATR ratio × volume excess", [
                c*a*v for c,a,v in zip(coil,atr,excess)]
            yield prefix + " × ATR ratio × unit-clipped volume excess", [
                c*a*min(1,v) for c,a,v in zip(coil,atr,excess)]
            yield prefix + " × unit-clipped ATR-ratio × volume-excess product", [
                c*min(1,a*v) for c,a,v in zip(coil,atr,excess)]


def candidate_dirs():
    return [BASE_D, (SELECTED_D,"EMA"), (SELECTED_D,"SMA"),
            ("raw ROC percent, OBV vote, vote (descending rank weights)", "EMA")]


def main():
    tracks = []
    for args in RUNS:
        track = Track(*args)
        for name, raw in release_scores(track.bars, track.f):
            for smooth, mode in product(("SMA", "EMA", "Wilder", "WMA"),
                                        ("volume above mean","rising smooth magnitude")):
                track.masks_m[name,smooth,mode] = mask_for(read_magnitude(raw,smooth,mode))
        for name, raw in direction_bank(track.bars,track.f):
            for dn,smooth in candidate_dirs():
                if dn == name:
                    track.masks_d[name,smooth] = mask_for(read_direction(raw,smooth))
        track.f = None
        tracks.append(track)

    result = []
    for m,d in product(tracks[0].masks_m,candidate_dirs()):
        row = {"magnitude":m, "direction":d, "warmup":DEFAULT_WARMUP, "state_transition":False}
        for t in tracks:
            row[t.label] = t.score(t.entry_mask(m,d,DEFAULT_WARMUP))
        result.append(row)
    with (HERE / "release_scores.json").open("w") as f:
        json.dump(result,f,separators=(",",":"))
        f.write("\n")
    print(len(result), "fixed readings scored")
    for score in (lambda r:r["Sec90"]["f1"]+r["Min2"]["f1"],
                  lambda r:(r["Sec90"]["first_exact"] and r["Min2"]["first_exact"],
                            r["Sec90"]["f1"]+r["Min2"]["f1"])):
        for r in sorted(result,key=score,reverse=True)[:12]:
            print(r)
        print()


if __name__ == "__main__":
    main()
