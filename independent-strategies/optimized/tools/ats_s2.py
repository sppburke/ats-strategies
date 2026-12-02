"""Second stage for an ATS strategy (design: opt/ats/<tag>_s2_design.md, written before any run of it). 115, 159, 210A and 210B have one.

python3 ats_s2.py [<id>] queue      write the optimizer specs (opt/ats/<tag>_<inst>_s2.json) and put them at the front of the queue
python3 ats_s2.py [<id>] study      the stage's two studies (s2: the whole grid; s2c: its cash-close family) -> reports, pickles
python3 ats_s2.py [<id>] finalists  queue the candidates s2 and s2c as one-minute-fill runs on the four instruments
Without <id> the strategy is 115 (the first one that had a second stage).

The first grid's sets count as earlier trials in both studies; the family study also counts the stage's other sets."""
import fcntl
import json
import os
import pickle
import sys

S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, S + "/opt/lib")
import atsfinal  # noqa: E402
import atsrun    # noqa: E402
import mkqueue   # noqa: E402
import q         # noqa: E402
import sel       # noqa: E402
import study     # noqa: E402

import ats_opt   # noqa: E402  (atsrun puts opt/atsopt on the path)

IDENT = "115"
GRID_115 = {"EnableTimeFilter": True, "StartTime": [73000, 83000, 93000], "EndTime": [140000, 150000, 160000], "FlattenAtWindowEnd": True,
            "Quantity": 1, "Direction": "Both", "Maxpnl": 50000000, "Minpnl": -50000000, "PfePeriod": [14, 20, 26, 32, 40], "PfeSmooth": [6, 10, 14]}


def cash_close_115(row):
    """Is the day's last position closed at the close of the cash market (about 15:00 Central)? See the design note."""
    bar, end = int(row["BarMinutes"]), int(row["EndTime"])
    return (bar == 60 and end == 150000) or (bar == 120 and end in (140000, 150000))


def cash_close_159(row):
    """The sets that trade the cash hours and close at the window's end, 15:00 Central: the window 08:30 to 15:00 with
    FlattenAtWindowEnd on, on a bar period that has a bar closing at 15:00 (22 hours after the session's start)."""
    return (int(row["StartTime"]) == 83000 and int(row["EndTime"]) == 150000 and str(row["FlattenAtWindowEnd"]).lower() in ("true", "1", "1.0")
            and (22 * 60) % int(row["BarMinutes"]) == 0)


def _grid_159(inst):
    """The first grid again with the regime switch's threshold at 1 (opt/ats/159_s2_design.md)."""
    return dict(ats_opt.stage1_grid(atsrun.entry("159"), inst), TrendThreshold=1.0)


def reference_session_210(row):
    """The sets that enter only in the reference set-up's session, 09:35 to 15:55 Central (210A and 210B)."""
    return int(row["StartTime"]) == 93500 and int(row["EndTime"]) == 155500


def _first_grid(ident):
    """The strategy's first grid again, unchanged (the second grid only runs it on other bar periods)."""
    return lambda inst: ats_opt.stage1_grid(atsrun.entry(ident), inst)


# bars: the bar periods; grid: instrument -> the optimizer's inputs; prior: the first grid's sets per instrument;
# family: the sets from which s2c is chosen; baseline: is the reference set-up a set of this grid?
CONF = {
    "115": {"bars": (60, 90, 120), "grid": lambda inst: GRID_115, "prior": 5940, "family": cash_close_115, "baseline": True,
            "family_text": "the sets whose last position of the day is closed at the cash close"},
    "159": {"bars": (5, 8, 15, 30, 60, 120, 240), "grid": _grid_159, "prior": 1296, "family": cash_close_159, "baseline": False,
            "family_text": "the sets that trade the cash hours and close at the window's end"},
    # 210A: the first grid on longer bars (opt/ats/210A_s2_design.md); earlier trials = its 324 sets and 14 off-box replays
    "210A": {"bars": (5, 10, 15, 30, 60), "grid": _first_grid("210A"), "prior": 338, "family": reference_session_210, "baseline": False,
             "family_text": "the sets that enter only in the reference set-up's session, 09:35 to 15:55 Central"},
    # 210B: 210A's rule with a wider bracket; the longer bars were laid out before any optimizer run of it (opt/ats/210B_s2_design.md)
    "210B": {"bars": (5, 10, 15, 30, 60), "grid": _first_grid("210B"), "prior": 338, "family": reference_session_210, "baseline": False,
             "family_text": "the sets that enter only in the reference set-up's session, 09:35 to 15:55 Central"},
}


def _grid_o57(inst):
    """Strategy 57 (the author's class), second grid (opt/ats/oStrategy57_s2_design.md): bar periods 21 to 40, faster MACD
    periods, the stop around the first choice's 400 ticks. Distances on ES are one fifth of NQ's."""
    stop = [200, 400, 600, 10000] if inst == "NQ" else [40, 80, 120, 10000]
    return {"Stoploss": stop, "Takeprofit": 10000, "MacdFastPeriod": [3, 5, 7, 9], "MacdSlowPeriod": [10, 14, 18, 22],
            "MacdSmooth": [3, 5, 7], "MacdCrossLookback": 1}


def _grid_o3(inst):
    """Strategy 3 (the author's class), second grid (opt/ats/oStrategy3_s2_design.md): longer PFE period, smoothing, bars."""
    return {"PfePeriod": [14, 20, 26, 32], "PfeSmooth": [10, 14, 18, 22]}


CONF["oStrategy3"] = {"bars": (50, 60, 70, 80, 88, 96, 110, 120, 140, 160), "grid": _grid_o3, "prior": 153,
                      "family": lambda row: True, "baseline": False, "family_text": "every set (the class has no session window)"}


CONF["oStrategy57"] = {"bars": (21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 38, 40), "grid": _grid_o57, "prior": 2430,
                       "family": lambda row: True, "baseline": False, "family_text": "every set (the class has no cash-hours family)"}


def _auto_configs():
    """Second grids planned by auto_s2.py (opt/ats/auto_s2.json): bar periods, grid, first-grid sets counted as earlier trials."""
    p = f"{S}/opt/ats/auto_s2.json"
    if not os.path.exists(p):
        return
    for tag, c in json.load(open(p)).items():
        if tag not in CONF:
            CONF[tag] = {"bars": tuple(c["bars"]), "grid": (lambda g: (lambda inst: g[inst]))(c["grid"]), "prior": c["prior"],
                         "family": lambda row: True, "baseline": False, "family_text": "every set (automatic second grid)"}


_auto_configs()


def conf():
    tag = atsrun.tag(atsrun.entry(IDENT))
    if tag not in CONF:
        _auto_configs()                 # planned by another process since this one started
    return CONF[tag]


def specs():
    e = atsrun.entry(IDENT)
    out = {}
    for inst in ("NQ", "ES"):
        sp = []
        for bar in conf()["bars"]:
            for j, piece in enumerate(atsrun.chunks(conf()["grid"](inst), 2000)):
                s, _ = mkqueue.specs(f"ats2_{atsrun.tag(e)}_{inst}_{bar}m_c{j + 1:02d}", e["cls"], atsrun.src(e), inst, bar, piece, extra=atsrun.base_extra(e))      # extra: until 2026-11-30 missing here (Strategy 40's session exit)
                sp += s
        out[inst] = sp
    return out


def queue():
    e = atsrun.entry(IDENT)
    sp = specs()
    os.makedirs(atsrun.OUT, exist_ok=True)
    for inst, s in sp.items():
        json.dump(s, open(f"{atsrun.OUT}/{atsrun.tag(e)}_{inst}_s2.json", "w"))
    with open(S + "/opt/.boxlock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        print("queued (new, queue length):", q.add([x for s in sp.values() for x in s], front=True))
    print("run ids:", " ".join(x["run_id"] for s in sp.values() for x in s))


def _save(o, name):
    t = atsrun.tag(atsrun.entry(IDENT))
    os.makedirs(f"{atsfinal.OUT}/cache", exist_ok=True)
    pickle.dump(o, open(f"{atsfinal.OUT}/cache/ats_{t}_{name}.pkl", "wb"))
    with open(f"{sel.S}/opt/reports/ATS_{t}_{name}.txt", "w") as fh:
        fh.write(study.text(o) + "\n")
    with open(f"{sel.S}/opt/reports/ATS_{t}_{name}.json", "w") as fh:
        json.dump({k: v for k, v in o.items() if not k.startswith("_")}, fh, indent=1, default=str)


def _same(a, b):
    """Do two values of one setting agree (numbers within rounding, anything else as text)?"""
    try:
        return abs(float(a) - float(b)) <= 1e-9 * max(1.0, abs(float(a)), abs(float(b)))
    except (TypeError, ValueError):
        return str(a) == str(b)


def studies():
    """-> (study of the whole grid, index of its choice, study of the family or None, index of the family's choice in the whole grid or None)."""
    import numpy as np
    e = atsrun.entry(IDENT)
    g = study.align({r: atsrun.load_stage1(e, r, "s2") for r in ("NQ", "ES")})
    g0 = g["NQ"]
    BARS, STAGE1_SETS, cash_close = conf()["bars"], conf()["prior"], conf()["family"]
    note = f"opt/ats/{atsrun.tag(e)}_s2_design.md"
    if sorted(int(b) for b in set(g0.params["BarMinutes"])) != sorted(BARS):
        raise SystemExit(f"the grid here covers bars {sorted(set(g0.params['BarMinutes']))}, wanted {BARS}")
    ref = atsfinal.reference(e)
    base = {c: ref[c] for c in g0.params.columns if c in ref} if conf()["baseline"] else None
    try:
        if base is not None and g0.find(**base) is None:
            base = None
    except Exception:
        base = None
    rep = f"{S}/opt/reports/ATS_{atsrun.tag(e)}_s1.json"          # the first study's minimum of trades a year (20 unless no set of the first grid had them; 2026-12-01: 72Equities)
    floor = {"min_trades_per_year": (json.load(open(rep)).get("min_trades_per_year") or 20) if os.path.exists(rep) else 20, **atsfinal.joint_of(atsrun.tag(e))}
    one = json.load(open(rep)).get("roots") if os.path.exists(rep) else None      # the first study of a class that does not trade on the other mini at all was made on one market (67min12, 14 to 17: NQ; 2026-12-01)
    both = dict(g)
    if one and set(one) < set(g):
        g = {r: g[r] for r in one}; g0 = g[one[0]]
    o = study.study(g, slip="sel", baseline=base, label=f"ATS_{atsrun.tag(e)}_s2", verbose=False, prior_trials=STAGE1_SETS, **floor)
    if "_grids" in o:
        o["_grids"] = both                     # the settings of the other market go with the choice (the same set of its grid)
    o["design_note"] = note
    _save(o, "s2")
    rows = [dict(g0.fixed, **sel.describe(g0, i)) for i in range(g0.n)]
    mask = np.array([cash_close(r) for r in rows])
    best = int(o["best"])
    if mask[best]:
        return o, best, None, None
    sub = {r: g[r].subset(mask) for r in g}
    o2 = study.study(sub, slip="sel", baseline=None, label=f"ATS_{atsrun.tag(e)}_s2c", verbose=False, prior_trials=STAGE1_SETS + int(g0.n - mask.sum()), **floor)
    o2["restricted_to"] = conf()["family_text"]
    o2["parent_sets"] = int(g0.n)
    o2["design_note"] = note
    _save(o2, "s2c")
    want = dict(o2["best_settings"])
    # The subset keeps the grid's order and files the settings the family holds fixed apart from those that vary in it,
    # so the family's choice is located by its place in the family and then checked against the settings its study reports.
    i = int(np.flatnonzero(mask)[int(o2["best"])])
    full = dict(g0.fixed, **sel.describe(g0, i))
    differ = {k: (v, full.get(k)) for k, v in want.items() if k not in full or not _same(full[k], v)}
    if differ or not mask[i] or not cash_close(rows[i]):
        raise SystemExit(f"the family's choice {want} does not match set {i} of the whole grid: {differ}")
    return o, best, o2, i


def same_path():
    return f"{atsfinal.OUT}/ATS_{atsrun.tag(atsrun.entry(IDENT))}_same.json"


def finalists():
    """Queue the stage's candidates as one-minute-fill runs. A candidate whose settings are those of a candidate that
    already has runs is not run again: ATS_115_same.json records which one it is ({"s2": "s1"})."""
    o, best, o2, ic = studies()
    e = atsrun.entry(IDENT)
    have = {n: c for n, c in atsfinal.load(e).items() if n not in ("reference", "s2", "s2c")}
    picks = {"s2": best}
    if ic is not None:
        picks["s2c"] = ic
    cands, same = {}, {}
    for name, i in picks.items():
        c = atsfinal.settings_of(o, int(i))
        twin = [n for n, h in have.items() if h == c]
        if twin:
            same[name] = twin[0]
        else:
            cands[name] = c
    json.dump(same, open(same_path(), "w"), indent=1)
    if not cands:
        print("every candidate of the stage has runs already:", same)
        return
    atsfinal.save(e, cands)
    sp = [s for name, c in cands.items() for s in atsfinal.specs(e, name, c)]
    with open(S + "/opt/.boxlock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        res = q.add(sp, upload=False)
        # ahead of the other strategies' work: move the new runs to the front, minis first
        master = q.read()
        tg = atsrun.tag(e)
        mine = [s for s in master if s["run_id"].startswith((f"afin1_{tg}_s2_", f"afin1_{tg}_s2c_", f"bk_afin1_{tg}_s2_", f"bk_afin1_{tg}_s2c_")) or s["run_id"] in (f"bk_afin1_{tg}_s2", f"bk_afin1_{tg}_s2c")]
        mine.sort(key=lambda s: (s["run_id"].endswith(("_MNQ", "_MES")), s["run_id"]))
        rest = [s for s in master if s not in mine]
        json.dump(mine + rest, open(q.MASTER, "w"))
        q.push()
    print("picks:", picks, "| the same as an earlier candidate:", same, "| queued:", res, "|", " ".join(s["run_id"] for s in mine))


if __name__ == "__main__":
    if sys.argv[1] not in ("queue", "study", "finalists"):
        IDENT = sys.argv.pop(1)
    what = sys.argv[1]
    import multi
    if atsrun.tag(atsrun.entry(IDENT)) in multi.TAGS:          # logs of classes with several contracts: day records of one contract a trade (2026-12-01)
        multi.normalize(atsrun.tag(atsrun.entry(IDENT)))
    if what == "queue":
        queue()
    elif what == "study":
        o, best, o2, ic = studies()
        print(study.text(o)[:3000])
        print("choice index", best, atsfinal.settings_of(o, best)["NQ"])
        if o2 is not None:
            print("--- family"); print(study.text(o2)[:2500]); print("family choice index in the whole grid", ic, atsfinal.settings_of(o, ic)["NQ"])
        else:
            print("the stage's choice is inside the cash-close family; no separate candidate")
    elif what == "finalists":
        finalists()
