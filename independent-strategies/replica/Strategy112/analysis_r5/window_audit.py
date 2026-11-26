"""Score individual window assignments using the corresponding paired raw probes."""
from collections import Counter
import csv
from pathlib import Path

from backtest import passed
from data import load
from readings import Features
from release import select
from screen import ROUND4
from study import PROFILE, setup, signature

OUT = Path(__file__).resolve().parent
PERTURBATIONS = ("CompressionLookback","ATRLookback","ATRAvgLookback","VolumeLookback",
                 "StateSmoothBars","CompressionThreshold")
COMPANIONS = {
    "CompressionLookback":("VolumeLookback","ATRAvgLookback"),
    "ATRLookback":("ATRAvgLookback","VolumeLookback"),
    "ATRAvgLookback":("ATRLookback","CompressionLookback"),
    "VolumeLookback":("CompressionLookback","ATRLookback"),
    "StateSmoothBars":("BarStructureLookback",),
    "CompressionThreshold":(),
}


def window_readings(prop, default, observed):
    idx = PROFILE.index(prop)
    yield "panel property", default, observed
    yield "fixed at default", default, default
    for other in COMPANIONS[prop]:
        j = PROFILE.index(other)
        def swap(key):
            out = list(key)
            out[idx], out[j] = key[j], key[idx]
            return tuple(out)
        yield "swap with " + other, swap(default), swap(observed)


def audit_windows(runs, features, labels, candidate, writers):
    score, data = writers
    for frame, x in features.items():
        ref = runs[frame,"raw"]
        reference = signature(ref)
        ref_labels = labels[ref.name]
        frame_runs = [r for r in runs.values() if r.frame == frame and r.name in labels]
        for run in frame_runs:
            changed = signature(run)
            for key in PERTURBATIONS:
                j = PROFILE.index(key)
                if changed[j] == reference[j]:
                    continue
                label = labels[run.name]
                common = sorted(ref_labels.keys() & label.keys())
                switches = {i for i in common if ref_labels[i] != label[i]}
                data.writerow((frame,run.name,key,changed[j],len(common),len(switches),
                               sum(label[i] for i in switches),sum(not label[i] for i in switches),
                               min(switches) if switches else ""))
                level = ref.p("MagnitudeThreshold")
                for title,before,after in window_readings(key,reference,changed):
                    ref_raw, ref_smooth = x.prepare(before,candidate)
                    raw, smooth = x.prepare(after,candidate)
                    left = {i:passed(candidate,ref_raw,ref_smooth,i,before[7],level,ref.warmup())
                            for i in common}
                    right = {i:passed(candidate,raw,smooth,i,after[7],level,run.warmup())
                             for i in common}
                    flips = {i for i in common if left[i] != right[i]}
                    score.writerow((frame,run.name,key,title,len(common),len(switches),
                                    sum(left[i]==ref_labels[i] and right[i]==label[i] for i in switches),
                                    len(switches-flips),len(flips-switches),
                                    sum(right[i]!=label[i] for i in common)))


def audit_thresholds(profiles):
    for frame, by_key in profiles.items():
        counts = Counter()
        for p in by_key.values():
            counts["positive labels"] += sum(map(len,p.positives.values()))
            counts["negative labels"] += sum(map(len,p.negatives.values()))
            levels = sorted(p.positives.keys() | p.negatives.keys())
            for low in levels:
                for high in levels:
                    if low >= high:
                        continue
                    yt = p.positives[high]
                    nt = p.negatives[high]
                    yl = p.positives[low]
                    nl = p.negatives[low]
                    counts["ordered threshold pairs"] += len((yt | nt) & (yl | nl))
                    counts["upper-only positives"] += len(yt & nl)
                    counts["lower-only positives"] += len(yl & nt)
        print(frame,dict(counts))


def main():
    runs = load()
    inputs, profiles, labels = setup(runs)
    audit_thresholds(profiles)
    frames = {k:Features(v) for k,v in inputs.items()}
    chosen = select(runs)["reading"]
    for name, candidate in (("window_scores.csv", ROUND4),("selected_window_scores.csv", chosen)):
        with (OUT/"windows.tsv").open("w",newline="") as a, (OUT/name).open("w",newline="") as b:
            score, data = csv.writer(b), csv.writer(a,delimiter="\t")
            data.writerow(("frame","run","property","applied value","joint labels","keyed switches",
                           "keyed new passes","keyed lost passes","first switch bar"))
            score.writerow(("frame","run","property","reading","joint labels","keyed switches",
                            "keyed switches reproduced","missed switches","extra switches",
                            "decision label disagreements on variant"))
            audit_windows(runs,frames,labels,candidate,(score,data))


if __name__ == "__main__":
    main()
