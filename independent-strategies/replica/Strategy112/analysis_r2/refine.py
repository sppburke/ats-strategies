"""Follow-up fixed readings of the coil window and the release baselines."""
from itertools import product
import json

from audit import RUNS, BASELINE
from features import COMP, COMP_THRESHOLD, DIR_THRESHOLD, MAG_THRESHOLD, SMOOTH, avg, lag
from readings import SMOOTHERS, direction_bank, magnitude_bank, rolling_peak
from score import BASE_D, BASE_M, DEFAULT_WARMUP, HERE, Track, mask_for

SELECTED_M = "prior CompressionLookback peak threshold reciprocal × relative ATR × bounded positive volume excess"
SELECTED_D = "ROC % + OBV sign + body vote"


def wma(xs):
    weights = list(range(1, SMOOTH + 1))
    return [sum(a*b for a,b in zip(xs[max(0,i-SMOOTH+1):i+1], weights)) /
            sum(weights[:i+1]) for i in range(len(xs))]


EXTRA_SMOOTHERS = {**SMOOTHERS, "WMA": wma}


def refine_magnitude(bars, f):
    # Include the leading readings and use the same public definition with a
    # reference period ending one bar earlier on each input independently.
    current = [b.high-b.low for b in bars]
    prev_mean = lag(avg(current, COMP), 1)
    ratio_before = [x/y if y else 1 for x,y in zip(current, prev_mean)]
    for r_name, ranges in (("inclusive", f["comp"]), ("previous",ratio_before)):
        co = [min(1, COMP_THRESHOLD/x) if x else 1 for x in ranges]
        for coil_policy, times in (("prior peak", lag(list(rolling_peak(co,COMP)),1)),
                                   ("inclusive peak", list(rolling_peak(co,COMP)))):
            for atr_ref, volume_ref in product(("inclusive", "previous"), repeat=2):
                atr = f["atr"] if atr_ref == "inclusive" else f["atr_prior"]
                volume = f["volume"] if volume_ref == "inclusive" else f["volume_prior"]
                name = (f"bounded volume excess with {coil_policy} of CompressionLookback "
                        f"({r_name} range average, {atr_ref} ATR average, {volume_ref} volume average)")
                yield name, [x*y*max(0,min(1,z-1)) for x,y,z in zip(times,atr,volume)]
    names = {SELECTED_M, BASE_M[0], "hard compression, prior-window ATR and volume excess (RMS)"}
    for name, raw in magnitude_bank(bars, f):
        if name in names:
            yield name, raw


def refine_direction(bars, f):
    relevant = (
        "ROC % + OBV sign +",
        "ROC % + smoothed OBV difference sign +",
        "raw ROC percent, OBV vote,",
        "ATR-scaled ROC + OBV sign + recent close displacement",
    )
    return ((name, raw) for name,raw in direction_bank(bars,f) if name.startswith(relevant))


def read_magnitude(raw, smooth, mode):
    state = EXTRA_SMOOTHERS[smooth](raw)
    if mode == "volume above mean":
        return [3 if x > MAG_THRESHOLD else 0 for x in state]
    if mode == "rising smooth magnitude":
        return [3 if x > MAG_THRESHOLD and x > p else 0 for p,x in zip([state[0],*state[:-1]],state)]
    if mode == "rising raw magnitude":
        return [3 if x > MAG_THRESHOLD and r > p else 0 for p,r,x in zip([raw[0],*raw[:-1]],raw,state)]
    raise ValueError(mode)


def read_direction(raw, smooth):
    return [2 if d > DIR_THRESHOLD else 1 if d < -DIR_THRESHOLD else 0
            for d in EXTRA_SMOOTHERS[smooth](raw)]


def add_against_post_gate(track, champion_m, champion_d):
    """Apply smoothing to the discrete +1/0/-1 state after both coordinate tests."""
    names_m = dict(champion_m)
    names_d = dict(champion_d)
    size = len(track.bars)
    track.quantized = {}
    for m, d, smooth in product(names_m, names_d, ("SMA", "EMA", "WMA", "Wilder")):
        raw_vote = [((y == 2) - (y == 1)) if x else 0 for x, y in zip(names_m[m], names_d[d])]
        assert len(raw_vote) == size
        state = read_direction(raw_vote, smooth)
        track.quantized[m,d,smooth] = mask_for(state) & track.mechanical & ~((1 << (2*DEFAULT_WARMUP))-1)


def build_masks(track):
    m_candidates, d_candidates = [], []
    for name, raw in refine_magnitude(track.bars,track.f):
        for smooth, mode in product(EXTRA_SMOOTHERS, ("volume above mean", "rising smooth magnitude", "rising raw magnitude")):
            raw_gate = read_magnitude(raw,smooth,mode)
            track.masks_m[name,smooth,mode] = mask_for(raw_gate)
            if (name, smooth, mode) in (
                (SELECTED_M,"raw","volume above mean"),
                (SELECTED_M,"Wilder","rising smooth magnitude"),
                (BASE_M[0],"raw","volume above mean"),
                ("hard compression, prior-window ATR and volume excess (RMS)","raw","volume above mean"),
            ):
                m_candidates.append(((name,smooth,mode),raw_gate))

    for name, raw in refine_direction(track.bars,track.f):
        for smooth in EXTRA_SMOOTHERS:
            raw_gate = read_direction(raw,smooth)
            track.masks_d[name,smooth] = mask_for(raw_gate)
            if (name, smooth) in (
                (SELECTED_D,"raw"), (SELECTED_D,"EMA"), (BASE_D[0],"raw"), (BASE_D[0],"SMA"),
            ):
                d_candidates.append(((name,smooth),raw_gate))
    add_against_post_gate(track, m_candidates, d_candidates)
    assert DEFAULT_WARMUP == BASELINE.warmup
    sim_base_mask = track.entry_mask(BASE_M, BASE_D, DEFAULT_WARMUP)
    native_keys = [t.execution_key for t in track.native]
    assert track.score(sim_base_mask)["execution_matches"] == sum(k in track.actual for k in native_keys)


def main():
    tracks = [Track(*args) for args in RUNS]
    for t in tracks:
        build_masks(t)
        t.f = None
        print(f"{t.label}: {len(t.masks_m)} magnitude and {len(t.masks_d)} direction readings", flush=True)

    def evaluate(m, d, smooth="coordinates"):
        result = {"magnitude":m, "direction":d, "warmup":DEFAULT_WARMUP, "state_smoothing":smooth,
                  "state_transition":False}
        for t in tracks:
            mask = (t.entry_mask(m,d,DEFAULT_WARMUP) if smooth == "coordinates"
                    else t.quantized[m,d,smooth])
            result[t.label] = t.score(mask)
        return result

    # Run every reference-period reading with the two preceding direction
    # finalists, and prioritise full score for additional pairs if both first
    # entries are reproduced. Early misses are still reported.
    dirs = (BASE_D, (SELECTED_D, "EMA"))
    store = {(m,d): evaluate(m,d) for m,d in product(tracks[0].masks_m,dirs)}
    for m,d in product(tracks[0].masks_m,tracks[0].masks_d):
        if (m,d) in store:
            continue
        if not all(t.first_exact(t.entry_mask(m,d,DEFAULT_WARMUP)) for t in tracks):
            continue
        store[m,d] = evaluate(m,d)
    result = list(store.values()) + [evaluate(m,d,smooth) for m,d,smooth in tracks[0].quantized]
    with (HERE/"refine_scores.json").open("w") as f:
        json.dump(result,f,separators=(",",":"))
        f.write("\n")
    print(f"{len(result)} fixed readings scored.")
    for r in sorted(result, key=lambda r: (r["Sec90"]["first_exact"] and r["Min2"]["first_exact"],
                                            r["Sec90"]["f1"]+r["Min2"]["f1"]), reverse=True)[:20]:
        print(r)


if __name__ == "__main__":
    main()
