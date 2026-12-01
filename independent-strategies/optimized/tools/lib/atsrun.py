"""ATS optimized classes on the box: parity runs, stage-1 optimizer specs cut to what the box's memory holds, and the
stage-1 grids of all bar periods merged into one grid per instrument (the bar period becomes the setting BarMinutes)."""
import copy
import json
import os
import re
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(__file__))
import mkqueue  # noqa: E402
import parity   # noqa: E402
import sel      # noqa: E402
import multi    # noqa: E402  (classes with their own order sizes: a trade of q contracts counts as q trades)
multi.install()
import entrykind  # noqa: E402
entrykind.install()

A = sel.S + "/opt/atsopt"
sys.path.insert(0, A)
import ats_opt  # noqa: E402

OUT = sel.S + "/opt/ats"
# What one optimizer run may hold (measured on the box, 27.8 GB RAM): NinjaTrader's memory followed sets x bars (about
# 20-40 bytes each: 1,152 sets on 5-minute bars 15 GB, 180 sets on 1-minute bars 18 GB, both finished), so a run is
# kept under MAX_BI bar-iterations; MAX_TI (sets x trades) is a second guard.
MAX_BI = 4.0e8
MAX_TI = 1.2e7
BARS_1MIN = 2.78e6  # one-minute bars of 2019-2026 in the store


def tag(e):
    return re.sub(r"[^A-Za-z0-9]", "", e["id"].replace("Enhanced", "Enh").replace("February", "Feb"))


def entry(ident):
    for e in ats_opt.ATS_OPT:
        if e["id"] == ident or tag(e) == ident:
            return e
    import orig_opt   # the author's own open-source classes (opt/atsopt/orig_opt.py)
    for e in orig_opt.ORIG_OPT:
        if e["id"] == ident or tag(e) == ident:
            return e
    raise KeyError(ident)


def base_extra(e):
    """Strategy Analyzer settings an entry fixes for every run (the author's classes may have some), as spec fields."""
    return {"base_settings": dict(e["base_settings"])} if e.get("base_settings") else None


def src(e):
    return f"{A}/{e['source']}"


PARITY_PREFIXES = ("par2", "par2b", "par2c", "par2d")


def parity_ids(e, instrument="NQ"):
    """The newest usable parity run of the replica and of the Optimized class (a failed run is repeated under the next
    prefix: the runner never repeats an id that has a result folder)."""
    out = []
    for cls in (e["replica_cls"], e["cls"]):
        ids = [f"{p}_{cls}_{instrument}" for p in PARITY_PREFIXES]
        ok = [i for i in ids if parity.meta(i) is not None and parity.valid(i) is None]
        out.append(ok[-1] if ok else ids[0])
    return tuple(out)


def parity_retry(e, instrument="NQ"):
    """Specs that repeat this entry's parity runs that have a result folder but cannot be used."""
    specs = []
    for cls, source in ((e["replica_cls"], e["replica_source"]), (e["cls"], src(e))):
        ids = [f"{p}_{cls}_{instrument}" for p in PARITY_PREFIXES]
        if any(parity.meta(i) is not None and parity.valid(i) is None for i in ids):
            continue
        tried = [i for i in ids if parity.meta(i) is not None]
        if not tried:
            continue
        nxt = next((i for i in ids if parity.meta(i) is None), None)
        if nxt:
            specs.append((nxt, cls, source))
    return specs


def size(grid):
    n = 1
    for v in grid.values():
        n *= len(v) if isinstance(v, (list, tuple)) else 1
    return n


def chunks(grid, max_sets):
    """Sub-grids of at most max_sets sets: the longest value list is cut in two contiguous halves until all fit."""
    out, done = [dict(grid)], []
    while out:
        g = out.pop(0)
        lists = [k for k, v in g.items() if isinstance(v, (list, tuple)) and len(v) > 1]
        if size(g) <= max_sets or not lists:
            done.append(g)
            continue
        k = max(lists, key=lambda name: len(g[name]))
        v = list(g[k])
        h = (len(v) + 1) // 2
        for part in (v[:h], v[h:]):
            gg = dict(g)
            gg[k] = part if len(part) > 1 else part[0]
            out.append(gg)
    return done


def stage1_specs(e, instrument, trades_ref, safety=1.5, bars=None, max_ti=MAX_TI, max_bi=MAX_BI):
    """Optimizer specs of the stage-1 grid on every bar period. trades_ref: trades of the reference set-up over the
    whole period on the reference bar (from the parity run); the trades of an iteration are taken as that, scaled by
    the bar period, times `safety`."""
    specs, total = [], 0
    for bar in (bars or e["bar_values"]):
        grid = ats_opt.stage1_grid(e, instrument)
        tpi = max(50.0, trades_ref * e["bar_value"] / bar * safety)
        for j, piece in enumerate(chunks(grid, max(1, int(min(max_ti / tpi, max_bi * bar / BARS_1MIN))))):
            sp, n = mkqueue.specs(f"ats1_{tag(e)}_{instrument}_{bar}m_c{j + 1:02d}", e["cls"], src(e), instrument, bar, piece,
                                  extra=base_extra(e))
            specs += sp
            total += n
    return specs, total


def save_specs(e, instrument, specs):
    os.makedirs(OUT, exist_ok=True)
    json.dump(specs, open(f"{OUT}/{tag(e)}_{instrument}_s1.json", "w"))


def spec_ids(e, instrument, stage="s1"):
    q = json.load(open(f"{OUT}/{tag(e)}_{instrument}_{stage}.json"))
    by_bar = {}
    for s in q:
        by_bar.setdefault(int(s["bar_value"]), []).append(s["run_id"])
    return by_bar


def merge(grids, values, name="BarMinutes"):
    """One grid from the grids of several bar periods (same instrument, same days): `name` is added as a setting. A
    setting that is fixed inside every grid but at different values across them becomes a varying setting."""
    g0 = grids[0]
    for g in grids[1:]:
        if (g.root, g.strategy) != (g0.root, g0.strategy):
            raise ValueError(f"{g.strategy} {g.root} does not belong with {g0.strategy} {g0.root}")
        if len(g.cal) != len(g0.cal) or (g.cal != g0.cal).any():
            raise ValueError("the grids' calendars differ")
    cols = set().union(*[set(g.params.columns) for g in grids])
    for k in set().union(*[set(g.fixed) for g in grids]):
        if len({str(g.fixed[k]) for g in grids if k in g.fixed}) > 1:
            cols.add(k)
    cols = sorted(cols)
    frames = []
    for g, v in zip(grids, values):
        p = g.params.copy()
        for c in cols:
            if c not in p:
                p[c] = g.fixed[c]
        p[name] = v
        frames.append(p[cols + [name]])
    params = pd.concat(frames, ignore_index=True)
    if params[name].nunique() == 1:
        params = params.drop(columns=name)
    fixed = {k: v for k, v in g0.fixed.items() if k not in cols}
    return sel.Grid(g0.root, g0.strategy, "Minute:*", params, fixed, np.concatenate([g.ticks for g in grids]),
                    np.concatenate([g.fills for g in grids]), np.concatenate([g.trades for g in grids]), g0.cal,
                    pd.concat([g.summary for g in grids], ignore_index=True), np.concatenate([g.hours for g in grids]),
                    [r for g in grids for r in g.runs], np.concatenate([g.ftot for g in grids]))


def order_pairs(names, default):
    """[(fast, slow)]: settings whose names differ in Fast/Slow only and whose defaults stand in that order."""
    import re
    out = []
    for a in names:
        if re.search("fast", a, re.I):
            for b in names:
                if b != a and re.search("slow", b, re.I) and re.sub("fast", "", a, flags=re.I).lower() == re.sub("slow", "", b, flags=re.I).lower():
                    try:
                        if float(default(a)) < float(default(b)):
                            out.append((a, b))
                    except (TypeError, ValueError):
                        pass
    return out


def valid_mask(e, g):
    """Which sets of a grid keep the form of the rule (2026-11-30): in a fast/slow pair (names that differ in Fast/Slow only, the class's defaults
    in that order) the fast value stays below the slow one; a clock setting (name ending in Time, HHMMSS) is a time of day."""
    plist = {p["name"]: p for p in mkqueue.parse_all(src(e))}
    mask = np.ones(g.n, dtype=bool)
    def col(k):
        if k in g.params.columns:
            return pd.to_numeric(g.params[k], errors="coerce").to_numpy(float)
        v = g.fixed.get(k, plist[k]["default"])
        try:
            return np.full(g.n, float(v))
        except (TypeError, ValueError):
            return np.full(g.n, np.nan)
    for a, b in order_pairs(list(plist), lambda k: plist[k]["default"]):
        x, y = col(a), col(b)
        ok = np.isnan(x) | np.isnan(y) | (x < y)
        mask &= ok
    for k in g.params.columns:
        if re.search(r"time\d*$", k, re.I) and k in plist and plist[k]["type"] == "int":
            x = col(k)
            if np.nanmax(x) >= 10000 and np.all((x % 100 == 0) | np.isnan(x)):
                mask &= np.isnan(x) | (((x // 100) % 100 < 60) & (x // 10000 < 24))
    return mask


def load_stage1(e, instrument, stage="s1", quiet=True):
    by_bar = spec_ids(e, instrument, stage)
    bars_, grids = [], []
    for bar, ids in sorted(by_bar.items()):
        have = [i for i in ids if os.path.exists(f"{sel.RUNS}/{i}/iterations.csv")]
        if len(have) != len(ids):
            print(f"{tag(e)} {instrument} {bar}m: {len(have)} of {len(ids)} runs here; bar period left out")
            continue
        grids.append(sel.load(ids, root=instrument, quiet=quiet))          # a class with an added series of another market (Strategy26: NQ) logs that one
        bars_.append(bar)
    g = merge(grids, bars_)
    mask = valid_mask(e, g)
    if not mask.all():
        n = g.n
        g = g.subset(mask)
        g.dropped = int(n - g.n)
        if not quiet:
            print(f"{tag(e)} {instrument} {stage}: {g.dropped} of {n} sets left out (fast not below slow, or a clock value that is no time)")
    return g


def check_parity(e, instrument="NQ", quiet=False):
    a, b = parity_ids(e, instrument)
    return parity.compare(a, b, quiet=quiet)
