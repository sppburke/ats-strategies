"""Check a Range Scaled run: every stop-loss and target exit must be at the setting times the average range, computed
here from the exported minute bars the way OpenOptimizedBase does (last 20 complete sessions before the entry's
session; complete = at least 70% of the bars of the longest of the last 80 sessions)."""
import csv
import math
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, __file__.rsplit("/", 1)[0])
import bars

S = bars.S


def factor_by_day(root, start, bar_minutes, lookback=20):
    d = bars.daily(root)
    d = d[d.index >= pd.Timestamp(start)]
    # bars of the strategy's period per session (the class counts its own bars)
    nb = np.ceil(d["bars"].to_numpy() / bar_minutes)
    rng = d["range_ticks"].to_numpy()
    out = {}
    for i, day in enumerate(d.index):
        lo = max(0, i - 4 * lookback)
        cnt, rr = nb[lo:i], rng[lo:i]
        if len(cnt) == 0:
            out[day] = 0.0
            continue
        longest = cnt.max()
        keep = [r for c, r in zip(cnt[::-1], rr[::-1]) if c >= 0.7 * longest][:lookback]
        out[day] = float(np.mean(keep)) / 1000.0 if len(keep) >= min(5, lookback) else 0.0
    return out


def scaled(ticks, f):
    return max(1, int(math.floor(ticks * f + 0.5)))


def check(rid, root, start, bar_minutes, stop, target):
    f = factor_by_day(root, start, bar_minutes)
    rows = [r for r in csv.reader(open(f"{S}/results/{rid}/trades.csv", encoding="utf-8-sig")) if r]
    ok = bad = other = 0
    worst = []
    for r in rows:
        side, entry, exitp, t_in, name = r[2], float(r[4]), float(r[5]), pd.Timestamp(r[6]), r[9]
        day = (t_in + pd.Timedelta(hours=7)).normalize()
        fac = f.get(day)
        ticks = round((exitp - entry) / 0.25) * (1 if side == "Long" else -1)
        if name == "Stop1":
            want = -scaled(stop, fac)
        elif name == "Target1":
            want = scaled(target, fac)
        else:
            other += 1
            continue
        if ticks == want:
            ok += 1
        else:
            bad += 1
            worst.append((str(t_in), name, ticks, want, round(fac * 1000, 1)))
    first = pd.Timestamp(rows[0][6]) if rows else None
    print(f"{rid}: {len(rows)} trades (first entry {first}); stop/target exits at the expected distance {ok}, not {bad}; other exits {other}")
    for w in worst[:8]:
        print("    ", w)
    fs = [v * 1000 for v in f.values() if v > 0]
    print(f"     average range used: first {fs[0]:.0f}, last {fs[-1]:.0f} ticks; min {min(fs):.0f}, max {max(fs):.0f}")


if __name__ == "__main__":
    check("par1_Trend_scaled", "NQ", "2023-01-03", 15, 150, 180)
    check("par1_Trend_scaled_ES", "ES", "2023-01-03", 15, 150, 180)
