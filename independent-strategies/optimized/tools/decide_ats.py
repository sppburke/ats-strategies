"""Decide the delivered settings of the ATS strategies whose finalist runs are complete, and record them.

Rule (the one applied to the NinjaBot strategies; this script held it before the first ATS run with one-minute fills,
and the copy decide_ats.py.before_review1 is that version): the candidate with the highest final score F on the
one-minute-fill runs of NQ and ES is delivered if it beats the reference set-up; otherwise the class keeps the
reference set-up. Added 2026-11-29 03:52 to 04:04 Central, after the first two strategies were compared
(lib/atskeep.py; the copy decide_ats.py.before_keep is the version before it): a candidate that carries trades
overnight where the reference set-up never does cannot be the default; the best such candidate is recorded as the
alternative when it scores above the default. The verdict and the notes are generated from the scores and the stage study; notes written by hand
(an entry's "hand_notes") are kept and put first.

python3 decide_ats.py [ident ...]        writes choices_ats.json (entries of other strategies and "_facts" are kept)"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, S + "/opt/lib")
sys.path.insert(0, HERE)
import atsfinal   # noqa: E402
import atskeep    # noqa: E402
import atsrun     # noqa: E402
import build_ats  # noqa: E402
import mkreport   # noqa: E402

ORDER = tuple(atsrun.tag(e) for e in atsrun.ats_opt.ATS_OPT)   # forward-test rank, best first
PATH = HERE + "/choices_ats.json"


def f2(x):
    return f"{x:.2f}".replace("-", "−")


def _limits(path, name):
    """(min, max) of a setting's [Range(a, b)] in the class source; None where it has none or an open end."""
    import re
    try:
        src = open(path, encoding="utf-8-sig", errors="replace").read()
    except OSError:
        return None, None
    m = re.search(r"((?:\[[^\]]*\]\s*)+)public\s+[\w.<>]+\s+" + re.escape(name) + r"\s*\{", src)
    r = re.search(r"Range\(\s*([-\d.]+)\s*,\s*([-\d.]+|int\.MaxValue|double\.MaxValue)\s*\)", m.group(1)) if m else None
    return (float(r.group(1)), None if "MaxValue" in r.group(2) else float(r.group(2))) if r else (None, None)


def edges(e, name, stage="s1"):
    """[(setting, 'smallest'|'largest', value)] of the candidate's settings that sit on the edge of a grid axis with
    at least three values (NQ values). For a candidate of a second grid the axis is what both grids tested together. A value at the limit the class itself sets
    ([Range]) is left out: there is nothing beyond it (review of 2026-11-29)."""
    vals_of = {}
    for st in (("s1", stage) if stage in ("s2", "s2c") else ("s1h" if atsrun.tag(e) != "134" else "s1c", stage) if stage == "s2h" else (stage,)):
        p = f"{S}/opt/reports/ATS_{atsrun.tag(e)}_{st}.json"
        if not os.path.exists(p):
            continue
        for k, m in (json.load(open(p)).get("marginal") or {}).items():
            try:
                vals_of.setdefault(k, set()).update(float(v) for v in m)
            except (TypeError, ValueError):
                continue
    if not vals_of:
        return []
    cand = atsfinal.load(e)[name]["NQ"]
    out = []
    for k, vs in vals_of.items():
        try:
            vals = sorted(vs)
            v = float(cand[k])
        except (KeyError, TypeError, ValueError):
            continue
        if len(vals) < 3:
            continue
        lo, hi = _limits(atsrun.src(e), k) if k != "BarMinutes" else (None, None)
        if abs(v - vals[0]) < 1e-9 and not (lo is not None and v <= lo + 1e-9):
            out.append((k, "smallest", v))
        elif abs(v - vals[-1]) < 1e-9 and not (hi is not None and v >= hi - 1e-9):
            out.append((k, "largest", v))
    return out


def short_class(e):
    """Is it one of the classes whose studies were made again on 2026-12-01 05:13 on the sessions from the first trade on (opt/orig/work/cover_classes.txt)?"""
    try:
        return str(e["id"])[2:] in set(open(S + "/opt/orig/work/cover_classes.txt").read().split())
    except OSError:
        return False


STUDY_OF = {"s1": "s1", "s1a": "s1", "s1d": "s1", "s1b": "s1", "s1k": "s1k", atskeep.STAGE: atskeep.STAGE, "s2": "s2", "s2a": "s2", "s2c": "s2c", "s2h": "s2h", "s1c": "s1c"}
GRID_OF = {"s2": "the second grid", "s2h": "the second grid inside the holding family", "s2c": "the cash-close sets of the second grid", "s1c": "the cash-hours sets of the grid", atskeep.STAGE: "the holding family of the grid",
           "s1k": "the sets of the grid that keep the holding switch"}
# where the candidates of a second grid come from, by strategy
S2_WHAT = {"115": ("It is the choice of a second grid, laid around the first stage's choice at finer steps of the trading window and past the largest `PfePeriod` "
                   "the first grid tested (the note written before its runs is quoted above)."),
           "159": ("It is the choice of a second grid: the first grid again with `TrendThreshold` at 1, at which the class never proposes its Bullish or Bearish regime, "
                   "the way of stopping described above (the note written with that grid is quoted above, with corrections)."),
           "210A": "It is the choice of a second grid: the first grid again, unchanged, on bars of 5, 10, 15, 30 and 60 minutes, laid out after no set of the first grid, on the author's one-minute bars, paid after costs (the note written before its runs is quoted above, with corrections).",
           "210B": ("It is the choice of a second grid: the first grid again, unchanged, on bars of 5, 10, 15, 30 and 60 minutes. It was laid out before 210B's own first grid "
                    "ran, after no set of 210A's first grid, which tests the same rule on the author's one-minute bars, paid after costs (the note written then is quoted above, with corrections).")}
S2C_WHAT = {"115": ("It is the choice of the second grid's sets that close the day's last position at the close of the cash market, about 15:00 Central "
                    "(the note written before its runs is quoted above)."),
            "159": ("It is the choice of the second grid's sets that trade the cash hours, a window of 08:30 to 15:00 Central, with the window-end exit on and on a bar "
                    "period that has a bar closing at 15:00 (5, 8, 15, 30, 60 or 120 minutes; not 240): a position still open at the bar that closes at 15:00 is "
                    "sent a market exit there, which fills on the next one-minute bar (the note written with that grid is quoted above, with corrections)."),
            "210A": ("It is the choice of the second grid's sets whose entry window is the reference set-up's, 09:35 to 15:55 Central: the window is tested on the time the "
                     "signal bar closes, and the order fills on the next bar (the note written before its runs is quoted above, with corrections)."),
            "210B": ("It is the choice of the second grid's sets whose entry window is the reference set-up's, 09:35 to 15:55 Central: the window is tested on the time the "
                     "signal bar closes, and the order fills on the next bar (the note written before its runs is quoted above, with corrections).")}
CAP_HOW_BY = {("159", "s2c"): ("is the choice of the second grid's sets that trade the cash hours, 08:30 to 15:00 Central, and send a market exit for a position still "
                                 "open at the bar that closes at 15:00"),
              ("210A", "s2c"): "is the choice of the second grid's sets whose entry window is the reference set-up's, 09:35 to 15:55 Central (tested on the time the signal bar closes)",
              ("210B", "s2c"): "is the choice of the second grid's sets whose entry window is the reference set-up's, 09:35 to 15:55 Central (tested on the time the signal bar closes)"}
# what a second grid's family is called, by strategy (default: cash-close)
FAMILY_OF = {"210A": "reference-session", "210B": "reference-session"}


def grid_of(e, stage, default=None):
    if stage == "s2c":
        return f"the {FAMILY_OF.get(atsrun.tag(e), 'cash-close')} sets of the second grid"
    return GRID_OF.get(stage, default)


def later_of(e, a):
    if a == "s2c":
        return f"The choice of the second grid's {FAMILY_OF.get(atsrun.tag(e), 'cash-close')} sets"
    return LATER.get(a, "A later choice")
# what makes a candidate able to carry more size, by its origin
CAP_HOW = {"s2c": "closes the day's last position at the close of the cash market, about 15:00 Central, and not at the end of the futures session",
           "s1c": "is the choice of the grid's sets that trade only in the cash-session hours"}


def study_of(e, n):
    """The stage study a candidate is the choice of (s1 when that study's report is not here)."""
    st = STUDY_OF.get(n, "s1")
    return st if os.path.exists(f"{S}/opt/reports/ATS_{atsrun.tag(e)}_{st}.json") else "s1"


def same_as(e):
    """{later candidate: earlier candidate with the same settings} (a later stage's choice that needed no run of its own)."""
    p = f"{atsfinal.OUT}/ATS_{atsrun.tag(e)}_same.json"
    return json.load(open(p)) if os.path.exists(p) else {}


def axis(e, stage):
    """{setting: sorted values} of a stage study's grid (numeric settings only)."""
    p = f"{S}/opt/reports/ATS_{atsrun.tag(e)}_{stage}.json"
    out = {}
    for k, m in ((json.load(open(p)).get("marginal") or {}) if os.path.exists(p) else {}).items():
        try:
            out[k] = sorted(float(v) for v in m)
        except (TypeError, ValueError):
            continue
    return out


def two_grid_edges(e, name, first, second):
    """Sentences on the candidate's settings that sit on an edge of one of two grids. -> (on the edge of both, sentences)."""
    a = {k: (w, v) for k, w, v in edges(e, name, first)}
    b = {k: (w, v) for k, w, v in edges(e, name, second)}
    ax1, ax2 = axis(e, first), axis(e, second)

    def lab(k):
        return "the bar period" if k == "BarMinutes" else f"`{k}`"

    def span(ax, k):
        v = ax.get(k) or []
        if len(v) < 2:
            return "one value"
        return _join(f"{x:g}" for x in v) if len(v) <= 6 else f"{len(v)} values from {v[0]:g} to {v[-1]:g}"

    both = [(k, w, v) for k, (w, v) in a.items() if k in b and b[k][0] == w]
    out = []
    for k, (w, v) in a.items():
        if (k, w, v) not in both:
            out.append(f"In the first grid {lab(k)} {v:g} was the {w} value tested. The second grid tested {span(ax2, k)} and its choice has {v:g} again.")
    for k, (w, v) in b.items():
        if (k, w, v) not in both:
            out.append(f"In the second grid {lab(k)} {v:g} is the {w} value. The first grid tested {span(ax1, k)} and its choice has {v:g}.")
    return both, out


# Classes without a holding switch whose every earlier candidate carried trades overnight: candidates inside the rule by a count of the long trades (hold_family.py, 2026-12-01).
HOLD_SIM = ("oStrategy10", "oBlockbaby2", "1Enh")
LATER = {"s2": "The second grid's choice", "s2h": "The choice of the second grid inside the holding family", "s2c": "The choice of the second grid's cash-close sets", "s1c": "The choice of the grid's cash-hours sets"}


def strict_size(rid):
    """(contracts, net $/day) of a run at its strict size in the main cost scenario: the smaller of the
    participation-limit size and the most profitable size searched, zero when either is zero (the cached size summary
    the README's tables use)."""
    import capsum
    import dcache
    pair = (("sel", 1.0), ("sel", 0.5))
    d = dcache.get("capsum", rid, pair, lambda: capsum.summary(rid, scenarios=pair))["sel"]

    def whole(x):
        return int(x) if x == x else 0
    lim, pro = whole(d["N participation"]), whole(d["N_profit"])
    n = min(lim, pro)
    if n < 1:
        return 0, 0.0
    return n, float(d["usd/day at N participation"] if n == lim else d["usd/day at N_profit"])


def strict_of(e, n):
    """{"NQ": [contracts, $/day], "ES": [...], "C": $/day on NQ and ES together} of a candidate (instruments without a usable run are left out)."""
    out = {i: list(strict_size(atsfinal.run_id(e, n, i))) for i in ("NQ", "ES") if mkreport.usable(atsfinal.run_id(e, n, i))}
    out["C"] = float(sum(v[1] for v in out.values()))
    return out


def one_contract_md(e, name):
    """'-$21,768 on NQ and $17,406 on ES': a candidate's net after costs with one contract over its whole one-minute-fill run."""
    return " and ".join(f"{mkreport._money(mkreport.evaluate(atsfinal.run_id(e, name, i))['sel']['total'])} on {i}" for i in ("NQ", "ES"))


def per_instrument(e, name):
    """[(instrument, net after costs with one contract over the whole one-minute-fill run, {year: net})] for the instruments
    whose run of this candidate is here and has priced trades."""
    out = []
    for i in ("NQ", "MNQ", "ES", "MES"):
        rid = atsfinal.run_id(e, name, i)
        if not mkreport.usable(rid) or mkreport.none_priced(rid):
            continue
        ev = mkreport.evaluate(rid)["sel"]
        if ev["trades"]:
            out.append((i, float(ev["total"]), {int(y): float(v[0]) for y, v in ev["by_year"].items()}))
    return out


def losing_parts(e, name):
    """('-$29,962 on ES and -$4,199 on MES', '$107,058 on NQ and $10,143 on MNQ') for a candidate that nets a loss on some
    instrument; ('', '') when it loses on none."""
    rows = per_instrument(e, name)
    lose = [(i, t) for i, t, _ in rows if t < 0]
    win = [(i, t) for i, t, _ in rows if t >= 0]
    if not lose:
        return "", ""
    return _join(f"{mkreport._money(t)} on {i}" for i, t in lose), (_join(f"{mkreport._money(t)} on {i}" for i, t in win) if win else "")


def losing_md(e, name):
    """' **It does not pay on every instrument.** With one contract ...' for a delivered version whose score is above zero."""
    lose, win = losing_parts(e, name)
    if not lose:
        return ""
    return (" **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets " + lose
            + (f", against {win}" if win else "") + ".")


def halves_md(e, name):
    """' **On NQ the gain comes from the later years:** 2019 to 2022 net -$49,059 together and 2023 to 2026 net $156,117.' for
    every instrument on which the candidate gains over the whole run while one half of its calendar years nets a loss of at
    least a tenth of that gain."""
    out = []
    for i, total, by in per_instrument(e, name):
        ys = sorted(by)
        if total <= 0 or len(ys) < 4:
            continue
        a, b = ys[:len(ys) // 2], ys[len(ys) // 2:]
        na, nb = sum(by[y] for y in a), sum(by[y] for y in b)
        span = lambda v: f"{v[0]} to {v[-1]}" if len(v) > 1 else f"{v[0]}"
        if na < 0 and -na >= 0.1 * total:
            out.append(f" **On {i} this candidate earned its result in the later years:** {span(a)} net {mkreport._money(na)} together and {span(b)} net {mkreport._money(nb)}.")
        elif nb < 0 and -nb >= 0.1 * total:
            out.append(f" **On {i} this candidate earned its result in the earlier years:** {span(a)} net {mkreport._money(na)} together and {span(b)} net {mkreport._money(nb)}.")
    return "".join(out)


def strict_md(d):
    """'$923 a day on NQ with 4 contracts and $593 a day on ES with 16'"""
    return _join(f"{mkreport._money(d[i][1])} a day on {i} with {d[i][0]} contract{'s' if d[i][0] != 1 else ''}" if d[i][0] else f"nothing on {i} (strict size zero)"
                 for i in ("NQ", "ES") if i in d)


WF = (("wf_own", "the instrument's own earlier years"), ("wf_all", "both instruments' earlier years"))


def ref_same_days(e, root, first_year):
    """Range-normalized Sharpe ratio of the reference set-up's run of the final comparison on the sessions from `first_year` on (the walk-forward's
    days), for this market itself. The author's classes only: their reference on ES is often not a set of the (scaled) grid (first automatic review, 2026-11-30)."""
    import numpy as np
    rid = atsfinal.run_id(e, "reference", root)
    if mkreport.no_trades(rid):
        return 0.0                                                   # it ran and made no trade (review b14: 77c)
    if not mkreport.usable(rid):
        return None
    ev = mkreport.evaluate(rid)
    cal = ev["_cal"]
    x = np.asarray(ev["_daily"], float) / mkreport.sel.avg_range(ev["root"], cal)
    v = x[cal.year >= first_year]
    return 0.0 if len(v) < 2 or np.ptp(v) == 0 else float(mkreport.capacity._sharpe(v))


def walk_forward(e, stage="s1"):
    """[(root, key, walk-forward, final choice on the same days, reference set-up on the same days or None)] of the
    stage study (range-normalized Sharpe ratios of the grid runs)."""
    p = f"{S}/opt/reports/ATS_{atsrun.tag(e)}_{stage}.json"
    if not os.path.exists(p):
        return []
    per = json.load(open(p)).get("per") or {}
    out = []
    for r in ("NQ", "ES"):
        for key, _ in WF:
            w = (per.get(r) or {}).get(key) or {}
            if "error" in w or "sharpe_norm" not in w:
                continue
            ref = w.get("baseline_same_days")
            if str(e["id"]).startswith("o-"):
                try:
                    ref = ref_same_days(e, r, min(int(y) for y in w["choices"]))
                except Exception:
                    ref = None
            out.append((r, key, w["sharpe_norm"], w.get("best_same_days"), ref))
    return out


def walk_years(e, stage="s1"):
    """{(root, key): first year of the walk-forward's sessions}."""
    p = f"{S}/opt/reports/ATS_{atsrun.tag(e)}_{stage}.json"
    if not os.path.exists(p):
        return {}
    per = json.load(open(p)).get("per") or {}
    out = {}
    for r in per:
        for key, _ in WF:
            try:
                out[(r, key)] = (min(int(y) for y in per[r][key]["choices"]), int(per[r][key]["days"]))
            except (KeyError, TypeError, ValueError):
                pass
    return out


def versus(rows):
    """(below, the same, above, compared): the walk-forward figure against the reference set-up's on the same days,
    on the two-decimal figures that are printed."""
    c = [(round(a, 2), round(r, 2)) for _, _, a, _, r in rows if r is not None]
    return sum(a < r for a, r in c), sum(a == r for a, r in c), sum(a > r for a, r in c), len(c)


def wf_note(e, stage="s1", grid="the grid"):
    rows = walk_forward(e, stage)
    if not rows:
        return None
    what = dict(WF)
    parts = []
    yrs = walk_years(e, stage)
    for r, key, a, b, c in rows:
        s = f"{r}, chosen from {what[key]}" + (f" ({yrs[(r, key)][0]} to 2026, {yrs[(r, key)][1]:,} sessions)" if (r, key) in yrs else "") + f": {mkreport._num(a)}" + (" (the settings chosen that way made no trade in those years)" if a == 0 else "")
        s += f" (the study's final choice on the same days {mkreport._num(b)}" if b is not None else " ("
        s += (f", the reference set-up {mkreport._num(c)})" if c is not None else ")")
        parts.append(s)
    below, same, above, have = versus(rows)
    have_ref = any(c is not None for _, _, _, _, c in rows)
    orig = str(e["id"]).startswith("o-")
    what_ref = (f" against the reference set-up on the same days (its run of the final comparison on that market: {'Standard' if e.get('fill') == 'Standard' else 'one-minute'} fills, modeled costs of every fill)" if orig else
                " against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs)")
    t = (f"Walk-forward inside {grid}{what_ref if have_ref else ''} "
         "(range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): " + "; ".join(parts) + "."
         + ("" if have_ref else " The reference set-up is not a set of this grid, so it has no figure here."))
    if have:
        how = ([f"below the reference set-up in {below}"] if below else []) + ([f"the same as it to two decimals in {same}"] if same else []) \
            + ([f"above {'it' if below or same else 'the reference set-up'} in {above}"] if above else [])
        s = f"Of these {have} comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored {_join(how)}."
        t += f" **{s}**" if below else f" {s}"
    if have_ref and not orig:
        t += scaled_note(e)
    return t


def scaled_note(e):
    """' On ES the set that stands for the reference has ...' when the first grid scales settings for ES and the reference run on ES does not use the scaled values (author's classes; the third review of 2026-11-29)."""
    g = e.get("stage1") or {}
    if not atsrun.tag(e).startswith("o") or not g.get("NQ") or not g.get("ES"):
        return ""
    ref = atsfinal.load(e).get("reference") or {}
    out = []
    for k, vs in g["NQ"].items():
        es = g["ES"].get(k)
        try:
            if es is None or list(vs) == list(es):
                continue
            j = min(range(len(vs)), key=lambda i: abs(float(vs[i]) - float(ref["NQ"][k])))
            if abs(float(vs[j]) - float(ref["NQ"][k])) < 1e-6 and abs(float(es[j]) - float(ref["ES"][k])) > 1e-6:
                out.append(f"`{k}` {float(es[j]):g} (the reference run on ES uses {float(ref['ES'][k]):g})")
        except (TypeError, ValueError, KeyError, IndexError):
            continue
    if not out:
        return ""
    return (" On ES the set of the grid that stands for the reference has the values the grid scales for ES: " + "; ".join(out) + ", so the ES figures named reference in this paragraph are not those of the reference run on ES.")


def wf_verdict(e, stage):
    """One sentence for the verdict: what the selection rule's settings scored when they were chosen a year at a time
    from both instruments' earlier years, beside the study's final choice on the same days. None without both figures."""
    d = {r: (a, b) for r, key, a, b, _ in walk_forward(e, stage) if key == "wf_all"}
    if set(d) != {"NQ", "ES"} or any(b is None for _, b in d.values()):
        return None
    fam = grid_of(e, stage)
    return (f"In the walk-forward check of {'its study' if not fam else 'its study (' + fam + ')'}, the selection rule chose settings a year at a time from the trades of both "
            f"instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored {mkreport._num(d['NQ'][0])} on NQ and {mkreport._num(d['ES'][0])} on ES in the years that followed. "
            f"The study's final choice, made with the whole history in view, scored {mkreport._num(d['NQ'][1])} and {mkreport._num(d['ES'][1])} on the same days "
            "(range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).")


def pct(x):
    return "none" if x == 0 else f"{x:.0%}" if x >= 0.005 else "under 1%"


def carried_md(c):
    """'43% of its NQ trades and 41% of its ES trades are held more than ten hours (reference set-up: none and none)'"""
    return (_join(f"{pct(a)} of its {r} trades" for r, a, _ in c) + f" {'are' if len(c) > 1 or c[0][1] else 'is'} held more than ten hours (reference set-up: "
            + _join(pct(b) for _, _, b in c) + ")")


def hold_facts(e, n):
    """(trades held longer than ten hours on NQ and ES together, those of them that end on a later calendar day than
    they begin, the longest hold in hours)."""
    f = atskeep.long_facts(e, n)
    return sum(v[0] for v in f.values()), sum(v[1] for v in f.values()), max([v[2] for v in f.values()] or [0.0])


def hold_kind(e, n):
    """'overnight' when some of a candidate's long trades run into the next calendar day, 'long' when none does."""
    return "overnight" if hold_facts(e, n)[1] else "long"


def night_tail(e, n):
    lg, night, longest = hold_facts(e, n)
    if not lg:
        return ""
    if night == lg:
        return ", every one of them into the next calendar day"
    if night:
        return f", {night:,} of those {lg:,} trades into the next calendar day"
    return f", none of them into the next calendar day (the longest lasts {longest:.0f} hours)"


def bars_md(e, chosen):
    """' **It runs on 60-minute bars, where the reference set-up runs on one-minute bars.** ...' for a delivered version whose bar
    period is at least four times the reference set-up's, or at most a quarter of it."""
    cand = atsfinal.load(e).get(chosen) or {}
    ref = float(e["bar_value"])
    bars = sorted({float((cand.get(i) or {}).get("BarMinutes", ref)) for i in ("NQ", "ES")})
    if len(bars) != 1 or not (bars[0] >= 4 * ref or bars[0] <= ref / 4.0):
        return ""
    def name(v):
        return "one-minute" if v == 1 else f"{v:g}-minute"
    r = bars[0] / ref
    span = f"{r:.3g} times as much clock time" if r > 1 else f"{1 / r:.3g} times less clock time"
    return (f" **It runs on {name(bars[0])} bars, where the reference set-up runs on {name(ref)} bars.** A count in bars that was left unchanged (a look-back, an indicator period) "
            f"then covers {span}; one that was changed as well covers its new number of the new bars. The delivered version is the same rule on another clock and does not take the reference set-up's trades; "
            "\"What changed against the reference set-up\" below lists the bar period with the other settings.")


def s2_tests_md(e, chosen, sc):
    """The three signs of weak evidence that the notes of 210A's and 210B's second grids fixed before those grids ran, read on
    the delivered candidate: a score above zero on NQ only, or only before 2024, or a choice at the 60-minute edge."""
    if atsrun.tag(e) not in ("210A", "210B") or not chosen.startswith("s2"):
        return ""
    b = sc[chosen]
    cand = atsfinal.load(e).get(chosen) or {}
    bars = {float((cand.get(i) or {}).get("BarMinutes", e["bar_value"])) for i in ("NQ", "ES")}
    nq, es = sum(b["NQ"]) / 2.0, sum(b["ES"]) / 2.0
    whole, recent = (b["NQ"][0] + b["ES"][0]) / 2.0, (b["NQ"][1] + b["ES"][1]) / 2.0
    fails = []
    if nq > 0 and es <= 0:
        fails.append(f"it scores above zero on NQ only (on ES {f2(b['ES'][0])} over the whole history and {f2(b['ES'][1])} for 2024-26, against "
                     f"{f2(b['NQ'][0])} and {f2(b['NQ'][1])} on NQ)")
    elif es > 0 and nq <= 0:
        fails.append(f"it scores above zero on ES only (on NQ {f2(b['NQ'][0])} over the whole history and {f2(b['NQ'][1])} for 2024-26)")
    if whole > 0 and recent <= 0:
        fails.append(f"it scores above zero over the whole history only (for 2024-26, {f2(b['NQ'][1])} on NQ and {f2(b['ES'][1])} on ES)")
    if bars == {60.0}:
        fails.append("its bar period, 60 minutes, is the longest the grid tested, so the search did not find where longer bars stop helping")
    lead = ("The note written before this grid ran named three signs of weak evidence: a score above zero on NQ only, a score above zero only before 2024, and a choice "
            "at the 60-minute edge of the grid.")
    if not fails:
        return f" {lead} None of them applies to the delivered candidate."
    n = {1: "One of them applies", 2: "Two of them apply", 3: "All three apply"}[len(fails)]
    near = ""
    if nq > 0 and es > 0 and min(b["ES"]) <= 0:
        near = (f" The first does not apply by its letter, and only narrowly: on ES the score's two figures are {f2(b['ES'][0])} over the whole history and "
                f"{f2(b['ES'][1])} for 2024-26.")
    return f" **By the tests fixed before its grid ran, the evidence for this choice is weak.** {lead} {n}: " + "; ".join(fails) + "." + near


def origin(e, n, cands):
    """Where a candidate comes from, and whether it carries trades overnight."""
    sw = _join(f"`{s}`" for s in atskeep.switches(e)) if atskeep.switches(e) else ""
    if atsrun.tag(e) in HOLD_SIM and n in (atskeep.STAGE, "s2h"):
        t = (("It is the choice of a second study of the same grid, kept to" if n == atskeep.STAGE else "It is the choice of a second grid around candidate `s1h` (2026-12-01), kept to") + " the sets of which at most 5% of the trades are held longer than ten hours on NQ and on ES. "
             "The class has no switch that closes a position at the end of a window; the long trades were counted set by set by a local simulator that reproduces every line of NinjaTrader's logs of the first grid.")
    elif n == atskeep.STAGE:
        t = (f"It is the choice of a second study of the same grid, kept to the sets that leave {sw} at the reference set-up's value and have a trading window of at most "
             f"{atskeep.MAX_WINDOW_HOURS:g} hours.")
    elif n == "s1k":
        t = (f"It is the choice of the sets that leave {sw} at the reference set-up's value, whatever the length of the window (the first form of the holding rule, "
             "which this candidate showed to be too weak).")
    elif n == "s1":
        t = "It is the study's choice over the whole grid."
        twins = [a for a, b in same_as(e).items() if b == n]
        for a in twins:
            t += (f" {later_of(e, a)} is this same set, so candidate `{a}` is this candidate and has no run of its own"
                  + (" (the note written before the second grid's runs is quoted above)." if a.startswith("s2") else "."))
    elif n == "s2":
        t = S2_WHAT.get(atsrun.tag(e), "It is the choice of a second grid (the note written before its runs is quoted above).")
    elif n == "s2a":
        t = (("It was the second grid's choice before its study was made again on 2026-12-01 on the sessions from the first trade of any setting on; its runs had been made, so it " if short_class(e) else
              "It was the second grid's choice before that grid was extended to further bar periods (the note quoted above, with its extension); its runs had been made, so it ")
             + "stays in the comparison.")
    elif n == "s2h":
        t = ("It is the choice of a second grid inside the holding family (2026-12-01): the second grid's rule around the first grid's best set that keeps the holding rule, with `FlattenAtWindowEnd` on as in the reference set-up, chosen among the sets with a trading window of at most ten hours. "
             "The second grid before it had been laid out around the study's own choice, which carries trades overnight and cannot be the default.")
    elif n == "s2c":
        t = S2C_WHAT.get(atsrun.tag(e), S2C_WHAT["115"])
    elif n == "s1c":
        t = ("It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 "
             "Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES (\"Capacity alternatives\").")
    elif n in ("s1a", "s1d"):
        t = (("It was the first study's choice" if n == "s1a" else "It was the first study's second candidate") + " before that study was made again on 2026-12-01 " + ("(it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class "
             "cannot trade)" if short_class(e) else "(orders that go out together priced as one order; the second candidate measured from the chosen set itself)") + "; its runs had been made, so it stays in the comparison.")
    elif n == "s1b":
        t = ("It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` "
             "in at least two settings.")
    else:
        t = ""
    c = atskeep.carries(e, n)
    if c:
        mv = atskeep.moved(e, cands[n])
        lead = (" It carries trades overnight where the reference set-up does not: " if hold_kind(e, n) == "overnight" else
                " It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: ")
        t += (lead + carried_md(c) + night_tail(e, n)
              + (", with " + _join(f"`{s}` {mkreport._v(b)} (reference set-up: {mkreport._v(a)})" for s, a, b in mv) if mv else "")
              + ". So it cannot be the default (\"The holding rule\").")
    return t.strip()


IDLE_DAYS = 365
import probes_ats  # noqa: E402


def last_entries(e, name):
    """{instrument: (date of the last entry, end of the run)} for NQ and ES, where the last entry is more than IDLE_DAYS
    before the end of the run; a list without a trade gives (None, end)."""
    import datetime as dt
    import parity
    import sel
    out = {}
    for inst in ("NQ", "ES"):
        rid = atsfinal.run_id(e, name, inst)
        end = dt.datetime.strptime(parity.meta(rid)["to"], "%m/%d/%Y").date()
        t = sel.read_trades(rid)
        last = t["t_in"].max().date() if len(t) else None
        if last is None or (end - last).days > IDLE_DAYS:
            out[inst] = (last, end)
    return out


def _splits(pj):
    """'the 241 half/half splits (of 252) in which the rule could choose' of a study."""
    try:
        n = int((json.load(open(pj)).get("pbo") or {}).get("splits") or 0)
    except (OSError, ValueError):
        n = 0
    return "the half/half splits" if not n else f"the {n} half/half splits" + (" (of 252) in which the rule could choose" if n < 252 else "")


def idle_parts(e, chosen):
    """(["the delivered version enters its last trade on NQ on ...", ...], last day of the runs) for the delivered version and
    the reference set-up, where one of them stops trading more than IDLE_DAYS before the end of the history; ([], None) otherwise."""
    parts, end_day = [], None
    for label, name in (("the delivered version", chosen), ("the reference set-up", "reference")):
        if name == "reference" and label != "the reference set-up":
            continue
        d = last_entries(e, name)
        if d:
            end_day = next(iter(d.values()))[1]
            none = [i for i, (last, end) in d.items() if last is None]
            some = [f"on {i} on {last.isoformat()}" for i, (last, end) in d.items() if last is not None]
            parts.append(label + " " + " and ".join(([f"enters its last trade {' and '.join(some)}"] if some else [])
                                                    + ([f"has no trade on {' or '.join(none)}"] if none else [])))
    return parts, end_day


def held_last(e, name):
    """{instrument: (entry date, exit date, share of the gross ticks of the run)} for NQ and ES, where the position entered last is held for more than 20 days (review b14: Strategy91)."""
    import sel
    out = {}
    for inst in ("NQ", "ES"):
        t = sel.read_trades(atsfinal.run_id(e, name, inst))
        if not len(t):
            continue
        x = t.loc[t["t_in"].idxmax()]
        if (x["t_out"] - x["t_in"]).days > 20:
            tot = float((t["ticks"] * t["qty"]).sum()) if "qty" in t else float(t["ticks"].sum())
            one = float(x["ticks"] * x["qty"]) if "qty" in t else float(x["ticks"])
            out[inst] = (x["t_in"].date(), x["t_out"].date(), one / tot if tot else float("nan"))
    return out


def delivered_to_end(e, chosen):
    """'on NQ on 2026-10-15 and on ES on 2026-10-06' when the delivered version is not the reference set-up and does not
    stop trading long before the end of the history; '' otherwise."""
    import sel
    if chosen == "reference" or last_entries(e, chosen):
        return ""
    out = []
    for inst in ("NQ", "ES"):
        t = sel.read_trades(atsfinal.run_id(e, chosen, inst))
        if not len(t):
            return ""
        out.append(f"on {inst} on {t['t_in'].max().date().isoformat()}")
    return " and ".join(out)


def idle_md(e, chosen):
    """A sentence for the verdict when the delivered version or the reference set-up stops trading long before the end
    of the history; "" otherwise."""
    parts, end = idle_parts(e, chosen)
    if not parts:
        return ""
    on = delivered_to_end(e, chosen)
    lead = ("**The reference set-up stops trading in the back-test; the delivered version does not:**" if on else "**This strategy stops trading in the back-test:**")
    if on:
        parts = parts + [f"the delivered version enters its last trade {on}"]
    held = {}
    for label, name in (("the delivered version", chosen), ("the reference set-up", "reference")):
        if last_entries(e, name):
            h = held_last(e, name)
            if h and not (name == "reference" and chosen == "reference" and label == "the reference set-up" and "the delivered version" in held):
                held[label] = h
    if held:
        what = "; ".join(f"{label} holds its last position " + " and ".join(f"on {i} from {a.isoformat()} to {b.isoformat()} ({100 * sh:.0f}% of the gross result of all its trades there)" for i, (a, b, sh) in h.items()) for label, h in held.items())
        tail = (f" **That last position is not closed in between:** {what}. Its sessions are marked to market in the final comparison's daily results and are not idle days; the result rests to that extent on one position, "
                "a long one held for years in a continuous series without the cost of rolling it. The walk-forward figures book the whole result of a trade on the day it is closed, so they say nothing about such a position.")
    else:
        tail = ""
    return (f" {lead} {'; '.join(parts)} (the runs end on {end.isoformat()}). " + ("In the final comparison, the sessions after the last position is closed stay in " if held else "In the final comparison the days after the last trade stay in ") +
            "the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives "
            "zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists)." + tail
            + (" \"Why it stops trading in the back-test\" below gives my reading of the cause in the code and the runs that test it." if probes_ats.ROWS.get(atsrun.tag(e)) else ""))


def _no_choice(e):
    """Why a class of the author's has no candidate (state/<class>.json, "no_choice"; orig/ref_only.py)."""
    p = f"{S}/opt/orig/state/{str(e['id'])[2:]}.json"
    return json.load(open(p)).get("no_choice") if str(e["id"]).startswith("o-") and os.path.exists(p) else None


def decide(ident):
    """(entry for choices_ats.json or None, what is still missing)."""
    e = atsrun.entry(ident)
    try:
        cands = atsfinal.load(e)
    except Exception:
        return None, "no finalists queued yet"
    names = [n for n in cands if n != "reference"]
    sc = build_ats.scores(e)
    missing = [n for n in ["reference"] + names if n not in sc]
    if missing:
        return None, f"runs not here for {missing}"
    ref = sc["reference"]
    carry = {n: atskeep.carries(e, n) for n in names}
    kept = [n for n in names if not carry[n]]
    barred = [n for n in names if n not in kept]
    t = atsrun.tag(e)
    if not kept:
        best, b = "reference", ref
    else:
        best = max(kept, key=lambda n: sc[n]["F"])
        b = sc[best]
    stage = study_of(e, best) if best != "reference" else "s1"   # the study whose choice the best allowed candidate is
    detail = (f"on NQ {f2(b['NQ'][0])} over the whole history and {f2(b['NQ'][1])} for 2024-26 (reference set-up: {f2(ref['NQ'][0])} and {f2(ref['NQ'][1])}), "
              f"on ES {f2(b['ES'][0])} and {f2(b['ES'][1])} ({f2(ref['ES'][0])} and {f2(ref['ES'][1])})")
    micros = [i for i in ("MNQ", "MES") if i in b and i in ref]
    detail += "".join(f", on {i} {f2(b[i][0])} and {f2(b[i][1])} ({f2(ref[i][0])} and {f2(ref[i][1])})" for i in micros)
    left = atsfinal.left_out(e)
    over = (f" (mean over {_join([i for i in ('NQ', 'MNQ', 'ES', 'MES') if i in b])}; over NQ and ES alone {f2(b['F_mini'])} and {f2(ref['F_mini'])})" if "F_mini" in b and "F_mini" in ref else "")
    if left:
        over = (f" (mean over {_join([i for i in ('NQ', 'MNQ', 'ES', 'MES') if i in b and i.lstrip('M') not in left])}; {' and '.join(left)} and {' and '.join('M' + i for i in left)} have no part in the choice: "
                f"no set of the first grid makes three trades a year on {' or '.join(left)})")
    if not names:
        chosen = "reference"
        verdict = ("**Delivered: the reference set-up. There is no candidate.** " + (_no_choice(e) or "No set of the first grid trades often enough to be chosen from.")
                   + f" The reference set-up scores {f2(ref['F'])}.")
    elif not kept:
        chosen = "reference"
        verdict = ("**Delivered: the reference set-up.** Every candidate taken to the final comparison holds trades longer than ten hours, which the reference set-up "
                   f"does not (\"The holding rule\"; the reference set-up scores {f2(ref['F'])}).")
    elif b["F"] > ref["F"]:
        chosen = best
        verdict = (f"**Delivered: optimized settings (candidate `{best}`).** On the final comparison it scores {f2(b['F'])} against {f2(ref['F'])} "
                   f"for the reference set-up{over}: {detail}.")
        verdict += bars_md(e, chosen)
    else:
        chosen = "reference"
        verdict = (f"**Delivered: the reference set-up. No candidate taken to the final comparison beat it.** The best one (`{best}`) scores {f2(b['F'])} against {f2(ref['F'])} "
                   f"for the reference set-up{over}: {detail}.")
    if chosen != "reference" and b["F"] <= 0:
        verdict += (f" **Its final score is not above zero.** The score is the average of {'four' if not micros else {1: 'six', 2: 'eight'}[len(micros)]} risk-adjusted figures ({_join([i for i in ('NQ', 'MNQ', 'ES', 'MES') if i in b])}, the whole history and 2024-26), not a sum "
                    f"of dollars: with one contract the delivered settings net {one_contract_md(e, chosen)} after costs over the run, and at the strict sizes of the "
                    f"capacity tables they earn {strict_md(strict_of(e, chosen))}. It is the candidate that does least badly on the score; beating the reference set-up is "
                    "then not the same as paying.")
    if chosen != "reference" and b["F"] > 0:
        verdict += losing_md(e, chosen) + halves_md(e, chosen)
    verdict += idle_md(e, chosen)
    pj = f"{S}/opt/reports/ATS_{t}_{stage}.json"
    pbo = (json.load(open(pj)).get("pbo") or {}).get("pbo") if os.path.exists(pj) else None
    weak = bool(chosen != "reference" and pbo is not None and pbo >= 0.5)
    if chosen != "reference":
        w = wf_verdict(e, stage)
        if w:
            verdict += " " + w
    if weak:
        verdict += (f" **The evidence for this choice is weak:** its study's probability of backtest overfitting is {f2(pbo)}. In {pbo:.0%} of {_splits(pj)} of the "
                    "history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).")
    floor = int((json.load(open(pj)).get("min_trades_per_year") or 20)) if os.path.exists(pj) else 20
    short = None
    if str(e["id"]).startswith("o-") and chosen != "reference":
        import build_orig
        short = build_orig.short_history(e, chosen)
    if short:
        weak = True
        verdict += (f" **All of its trades fall on {short.isoformat()} or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from "
                    "the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.")
    if floor < 20 and short:
        verdict += (f" No set of the grid makes 20 trades in those months on both markets; the choice was made among the sets with at least {floor} a year.")
    elif floor < 20:
        weak = weak or chosen != "reference"
        verdict += (f" **The class trades rarely.** No set of the grid makes 20 trades a year on both markets, the study's usual floor (lowered to 10, 5 or 3 a year for classes that trade rarely); here the choice "
                    f"was made among the sets with at least {floor} a year, some {floor * 8} trades in the eight years of history. That is little evidence for any setting.")
    verdict += s2_tests_md(e, chosen, sc)
    sv = probes_ats.start_verdict(t, chosen) if chosen != "reference" else ""
    if sv:
        verdict += " " + sv
    alt = max(barred, key=lambda n: sc[n]["F"]) if barred else None
    if alt is not None and not sc[alt]["F"] > max(sc[chosen]["F"], ref["F"]):
        alt = None
    if alt is not None:
        why_not = ("because it carries trades overnight and the reference set-up does not" if hold_kind(e, alt) == "overnight" else
                   "because it holds trades longer than ten hours and the reference set-up does not, which is the test of the holding rule")
        verdict += (f" **A candidate that scores higher is not the default, {why_not}:** `{alt}` scores "
                    f"{f2(sc[alt]['F'])}, and {carried_md(carry[alt])}{night_tail(e, alt)}. Its settings and results are under \"Alternative\" below.")
    alt_kind = hold_kind(e, alt) if alt is not None else None
    # the capacity alternative: the allowed candidate, other than the delivered one, that beats the reference set-up and
    # earns the most at its strict size in the cost model, when that is more than the delivered version earns at its own
    pool = [n for n in kept if n != chosen and sc[n]["F"] > ref["F"]]
    strict = {n: strict_of(e, n) for n in dict.fromkeys(pool + [chosen])}
    more = [n for n in pool if strict[n]["C"] > strict[chosen]["C"] + 1e-9]
    cap = max(more, key=lambda n: (strict[n]["C"], sc[n]["F"])) if more else None
    if cap is not None:
        how_text = CAP_HOW_BY.get((atsrun.tag(e), cap), CAP_HOW.get(cap))
        how = f"`{cap}` {how_text}. It" if how_text else f"`{cap}`"
        verdict += (f" **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** {how} scores {f2(sc[cap]['F'])} on the final "
                    f"comparison (delivered: {f2(sc[chosen]['F'])}). At its strict size, the smaller of its participation-limit size and its most profitable size searched, "
                    f"it nets {strict_md(strict[cap])}; the delivered settings net {strict_md(strict[chosen])}. Its settings and results are under \"Capacity alternative\" below.")
    cap_stage = study_of(e, cap) if cap else None
    alt_stage = study_of(e, alt) if alt else None
    notes = []
    second = "s2" if best != "reference" and same_as(e).get("s2") == best and os.path.exists(f"{S}/opt/reports/ATS_{t}_s2.json") else None
    if second:
        ed, more = two_grid_edges(e, best, stage, second)
    else:
        ed, more = (edges(e, best, stage) if best != "reference" else []), []
    if ed:
        notes.append(f"Of candidate `{best}`'s settings, these are on the edge of the {'values both grids tested together' if stage in ('s2', 's2c') else 'grid'} (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search "
                     "did not find where a further step stops helping: "
                     + "; ".join(f"`{k}` {v:g} (the {w} value tested)" for k, w, v in ed) + ".")
    if more:
        notes.append(f"Where candidate `{best}`'s settings sit in the two grids: " + " ".join(more)
                     + (" No setting of it is on the same edge of both grids." if not ed else ""))
    for n in names:
        notes.append(f"Candidate `{n}`{' (delivered)' if n == chosen else ' (the alternative)' if n == alt else ' (the capacity alternative)' if n == cap else ''} "
                     f"scored {f2(sc[n]['F'])}. " + origin(e, n, cands))
    w = wf_note(e, stage, "the first grid" if second else grid_of(e, stage, "the grid"))
    if w:
        notes.append(w)
    if second:
        w = wf_note(e, second, "the second grid")
        if w:
            notes.append(w)
    alt_notes = []
    if alt is not None:
        ed = edges(e, alt, alt_stage)
        if ed:
            alt_notes.append(f"Of the alternative's settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search "
                     "did not find where a further step stops helping: "
                             + "; ".join(f"`{k}` {v:g} (the {w_} value tested)" for k, w_, v in ed) + ".")
        w = wf_note(e, alt_stage, grid_of(e, alt_stage, "the grid"))
        if w:
            alt_notes.append(w)
        w = probes_ats.start_note(t, alt)
        if w:
            alt_notes.append(w)
    cap_notes = []
    if cap is not None:
        ed = edges(e, cap, cap_stage)
        if ed:
            cap_notes.append(f"Of the capacity alternative's settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search "
                     "did not find where a further step stops helping: "
                             + "; ".join(f"`{k}` {v:g} (the {w_} value tested)" for k, w_, v in ed) + ".")
        w = wf_note(e, cap_stage, grid_of(e, cap_stage, "the grid"))
        if w:
            cap_notes.append(w)
    micro = [i for i in ("MNQ", "MES") if not mkreport.usable(atsfinal.run_id(e, chosen, i)) and not mkreport.no_trades(atsfinal.run_id(e, chosen, i))]
    empty = [i for i in ("NQ", "ES", "MNQ", "MES") if mkreport.no_trades(atsfinal.run_id(e, chosen, i))]
    if empty:
        notes.append("The delivered settings make no trade in the whole run on " + " and ".join(empty) + ".")
    if micro:
        notes.append("Not run with the delivered settings: " + " and ".join(micro) + ".")
    return apply_override(e, {"chosen": chosen, "stage": stage, "second_stage": second, "verdict": verdict, "notes": notes, "alternative": alt, "alt_stage": alt_stage, "alt_kind": alt_kind, "alt_notes": alt_notes,
            "cap_alt": cap, "cap_alt_stage": cap_stage, "cap_alt_notes": cap_notes, "strict": strict,
            "holding_switches": atskeep.switches(e), "weak": weak, "pbo": pbo, "carries": {n: [[r, float(a), float(b)] for r, a, b in c] for n, c in carry.items() if c},
            "scores": {k: {"F": float(v["F"]), "NQ": [float(x) for x in v["NQ"]], "ES": [float(x) for x in v["ES"]]} for k, v in sc.items()}}), None


def _join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def make_facts(ch, old):
    """The generated opening paragraph and the coverage sentence; "status" is written by hand and kept."""
    done = [k for k in ORDER if k in ch]
    name = {k: str(atsrun.entry(k)["id"]) for k in ORDER}
    opt = [k for k in done if ch[k]["chosen"] != "reference"]
    ref = [k for k in done if ch[k]["chosen"] == "reference"]
    if not done:
        return dict(old)
    head = f"**Of the {len(done)} strateg{'ies' if len(done) != 1 else 'y'} in this folder, {len(opt)} get{'s' if len(opt) == 1 else ''} optimized default settings"
    head += (f" ({_join(name[k] for k in opt)})" if opt else "")
    head += (f" and {len(ref)} keep{'s' if len(ref) == 1 else ''} the reference set-up ({_join(name[k] for k in ref)}), because no candidate taken to the final comparison beat it" if ref else "") + ".**"
    low = [k for k in opt if ch[k]["scores"][ch[k]["chosen"]]["F"] <= 0]
    if low:
        head += (f" **For {_join(name[k] for k in low)} the delivered version's final score is not above zero: it does least badly among the candidates on that score, and "
                 "beating the reference set-up is then not the same as paying.** The score is an average of risk-adjusted figures, not a sum of dollars: with one contract, "
                 "after costs and over the whole run, "
                 + _join(f"{name[k]}'s delivered settings net {one_contract_md(atsrun.entry(k), ch[k]['chosen'])}" for k in low) + ".")
    lose = [(k, losing_parts(atsrun.entry(k), ch[k]["chosen"])) for k in opt if k not in low]
    lose = [(k, p) for k, p in lose if p[0]]
    if lose:
        head += (" **A score above zero is not a gain on every instrument:** with one contract, after costs and over the whole run, "
                 + _join(f"{name[k]}'s delivered settings net {p[0]}" + (f" (against {p[1]})" if p[1] else "") for k, p in lose) + ".")
    head += (" A candidate is delivered only when it beats the reference set-up on the final comparison (the score of the one-minute-fill back-tests on NQ and ES, "
             "half from the whole history and half from 2024-2026). {COUNT} things to hold against the result:")
    pbo = []
    for k in opt:
        p = f"{S}/opt/reports/ATS_{k}_{ch[k].get('stage') or 's1'}.json"
        if os.path.exists(p):
            v = (json.load(open(p)).get("pbo") or {}).get("pbo")
            if v is not None:
                pbo.append((v, name[k]))
    b1 = ("- **The settings were chosen on the same 2019-2026 history the tables show.** Each section gives walk-forward and overfitting figures from inside its grid; they test "
          "the selection rule after the fact and are not out-of-sample results.")
    rows = [(k, r) for k in opt for r in walk_forward(atsrun.entry(k), ch[k].get("stage") or "s1")]
    cmp_best = [(k, r) for k, r in rows if r[3] is not None]
    cmp_ref = [(k, r) for k, r in rows if r[4] is not None]
    if cmp_best:
        lo = sum(1 for _, r in cmp_best if round(r[2], 2) < round(r[3], 2))
        b1 += (" In the next-year checks inside each grid (settings chosen a year at a time from the trades of earlier years, with cost inputs that come from each "
               f"combination's whole run), the selection scored below its study's own choice on the same days in {lo} of {len(cmp_best)} comparisons "
               "(each strategy with optimized defaults on NQ and on ES, from the instrument's own earlier years and from both instruments')")
        if cmp_ref:
            under = sorted({name[k] for k, r in cmp_ref if round(r[2], 2) < round(r[4], 2)}, key=lambda n: [name[k] for k in ORDER].index(n))
            n_under = sum(1 for _, r in cmp_ref if round(r[2], 2) < round(r[4], 2))
            by = [(n, sum(1 for k, r in cmp_ref if name[k] == n and round(r[2], 2) < round(r[4], 2)), sum(1 for k, r in cmp_ref if name[k] == n)) for n in under]
            b1 += (f", and below the grid's set that has the reference set-up's values of the settings the grid varies (what a grid holds fixed can differ from the "
                   f"reference run's{', as the daily loss limit does for 210A' if '210A' in opt else ''}) on the same days in {n_under} of the {len(cmp_ref)} "
                   "comparisons that have such a set"
                   + (" (" + _join(f"{n}: {a} of its {b}" for n, a, b in by) + ")" if by else ""))
        b1 += "."
    if pbo:
        b1 += " The probability of backtest overfitting is " + _join(f"{f2(v)} for {n}" for v, n in sorted(pbo, reverse=True)) + "."
        wk = [n for v, n in sorted(pbo, reverse=True) if v >= 0.5]
        if wk:
            b1 += (f" At 0.50 or more ({_join(wk)}) the settings the rule chose on one half of the history ranked in the lower half of the grid on the other half in most "
                   "splits, and the section's verdict calls the evidence weak.")
    def idle_both(k):
        import sel
        e = atsrun.entry(k)
        return all(not (sel.read_trades(atsfinal.run_id(e, n, "NQ"))["t_in"].dt.year >= 2024).any() for n in (ch[k]["chosen"], "reference"))
    weak = [(k, ch[k]["scores"][ch[k]["chosen"]]["NQ"][1], ch[k]["scores"]["reference"]["NQ"][1]) for k in opt]
    weak = [(k, a, b) for k, a, b in weak if a <= b + 0.05]
    second = [k for k in done if os.path.exists(f"{S}/opt/ats/{k}_s2_design.md")]
    early = [k for k in second if k == "210B"]      # its longer-bar grid was laid out before its own first grid ran
    second = [k for k in second if k not in early]
    in_cmp = [k for k in second + early if any(n.startswith("s2") for n in ch[k]["scores"])]
    not_in = [k for k in second + early if k not in in_cmp]
    ex = ""
    if second:
        ex = (f"the exception among the strategies decided so far is {name[second[0]]}, which has a second grid, laid out after its first results had been seen" if len(second) == 1 else
              f"the exceptions among the strategies decided so far are {_join(name[k] for k in second)}, each with a second grid laid out after its first results had been seen")
    if early:
        ex += ("; " if ex else "") + "210B has a second grid laid out before its own first grid ran, with 210A's first results in view"
    planned = [k for k in ORDER if k not in done and os.path.exists(f"{S}/opt/ats/{k}_s2_design.md")]
    if ex and planned:
        ex += "; a second grid is also laid out for " + _join(name[k] for k in planned) + ", not decided yet"
    if ex and not_in:
        ex += ("; the second grid's candidates are in the final comparison of this build for " + _join(name[k] for k in in_cmp) + " and not yet for " + _join(name[k] for k in not_in)
               if in_cmp else "; none of these second grids' candidates is in the final comparison of this build yet")
    b2 = ("- **One grid per strategy is one look.** The choices were not refined in further stages as the NinjaBot choices were"
          + (f" ({ex})" if ex else "")
          + "; where a section says a setting sits on the edge of its grid, the search did not find where a further step stops helping.")
    if weak:
        b2 += (" On NQ since 2024 the delivered settings' score (the range-normalized Sharpe ratio of 2024-2026) is about the same as the reference set-up's or lower for "
               + _join(f"{name[k]} ({f2(a)} against {f2(b)}" + (": neither enters a trade on NQ in that window)" if idle_both(k) else ")") for k, a, b in weak) + ".")
    b3 = ("- **The form of each entry rule is the replica's; its numbers are not.** Bar periods, trading windows, indicator periods and exits were free to change, and a changed bar "
          "period, indicator period or window changes which signals become entries, so a delivered version does not take the replica's trades. The table \"How trades end\" shows, "
          "for each strategy, how the delivered settings change the way trades end and how long they last.")
    alts = [k for k in done if ch[k].get("alternative")]
    caps = [k for k in done if ch[k].get("cap_alt")]
    bullets = [b1, b2, b3]
    if alts:
        def kind_md(k):
            return ("" if ch[k].get("alt_kind") != "long" else
                    "; none of its long trades runs into the next calendar day, so the rule bars it by its test, the length of a hold, and not by an overnight carry")
        bullets.append("- **Where the best-scoring settings hold trades longer than ten hours and the reference set-up does not, they are not the default.** A candidate with more than 5% "
                       "of its trades held longer than ten hours, against fewer than 1% for the reference set-up, is shown as a labeled alternative with its settings and "
                       "results, and the default is chosen among the other candidates (\"The holding rule\"). This applies to "
                       + _join(f"{name[k]} (alternative `{ch[k]['alternative']}`: score {f2(ch[k]['scores'][ch[k]['alternative']]['F'])} against "
                               f"{f2(ch[k]['scores'][ch[k]['chosen']]['F'])} for the default{kind_md(k)})" for k in alts) + ".")
    if caps:
        def usd(k, n):
            return mkreport._money(((ch[k].get("strict") or {}).get(n) or {}).get("C", 0.0))
        bullets.append("- **Where another candidate earns more at the size the cost model accepts, it is shown as a labeled capacity alternative.** The size meant is the strict "
                       "size: the smaller of a version's participation-limit size and its most profitable size searched (\"Capacity alternatives\"). This applies to "
                       + _join(f"{name[k]} (`{ch[k]['cap_alt']}`: net {usd(k, ch[k]['cap_alt'])} a day at its strict sizes on NQ and ES together, against "
                               f"{usd(k, ch[k]['chosen'])} for the default; score {f2(ch[k]['scores'][ch[k]['cap_alt']]['F'])} against {f2(ch[k]['scores'][ch[k]['chosen']]['F'])})"
                               for k in caps)
                       + ". The summary table and the capacity tables use the delivered settings; the last capacity tables repeat the book with the capacity alternatives in place.")
    idle = [(k, idle_parts(atsrun.entry(k), ch[k]["chosen"])) for k in done]
    idle = [(k, parts, end) for k, (parts, end) in idle if parts]
    if idle:
        def to_end(k):
            on = delivered_to_end(atsrun.entry(k), ch[k]["chosen"])
            return f"; the delivered version does not stop: it enters its last trade {on}" if on else ""
        bullets.append("- **A class can stop trading in the back-test.** " + " ".join(
            f"For {name[k]}, {'; '.join(parts)}{to_end(k)} (the runs end on {end.isoformat()})." for k, parts, end in idle)
            + " The final comparison keeps the whole calendar: the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-2026 "
              "window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; the trade lists show "
              "that these hold no trade), so such a version's score says little about the last years. Its section says "
              "what is known about the cause.")
    head = head.replace("{COUNT}", {3: "Three", 4: "Four", 5: "Five", 6: "Six"}[len(bullets)])
    todo = [k for k in ORDER if k not in ch]
    cov = "Done, in this order: " + ", ".join(name[k] for k in done) + "."
    if todo:
        cov += " Not done when this document was built: " + ", ".join(name[k] for k in todo) + "."
    out = dict(old)
    out["headline"] = "\n".join([head, ""] + bullets)
    out["coverage"] = cov
    return out

OVERRIDES = S + "/opt/orig/overrides_orig.json"


def apply_override(e, ch):
    """A decision made by hand after the rule's choice, with the owner's approval (opt/orig/overrides_orig.json:
    {tag: {"chosen", "verdict", "notes", "date", "why"}}; 2026-12-02: Strategy105TheCat). Applied to every decision this
    module writes, so a refresh of the decisions keeps it; each one is also recorded in DECISIONS.md."""
    ov = (json.load(open(OVERRIDES, encoding="utf-8")) if os.path.exists(OVERRIDES) else {}).get(atsrun.tag(e))
    if not ov:
        return ch
    ch = dict(ch)
    if ov["chosen"] not in ch.get("scores", {}):
        raise ValueError(f"override for {atsrun.tag(e)}: no score for {ov['chosen']}")
    ch.update(chosen=ov["chosen"], verdict=ov["verdict"], notes=list(ov.get("notes", [])) + list(ch.get("notes", [])), override={"date": ov.get("date"), "why": ov.get("why"), "header_why": ov.get("header_why")})
    return ch


if __name__ == "__main__":
    ch = json.load(open(PATH)) if os.path.exists(PATH) else {}
    facts = ch.pop("_facts", {"headline": "PENDING", "status": "PENDING", "coverage": "PENDING"})
    for ident in (sys.argv[1:] or ORDER):
        d, why = decide(ident)
        if d is None:
            print(f"{ident}: pending ({why})")
            continue
        hand = (ch.get(ident) or {}).get("hand_notes", [])
        d["hand_notes"] = hand
        d["notes"] = hand + d["notes"]
        ch[ident] = d
        print(f"{ident}: {d['chosen']}  " + "  ".join(f"{k} {v['F']:.2f}" for k, v in sorted(d["scores"].items(), key=lambda kv: -kv[1]['F'])))
    out = {k: ch[k] for k in ORDER if k in ch}
    out.update({k: v for k, v in ch.items() if k not in out})
    out["_facts"] = make_facts(out, facts)
    json.dump(out, open(PATH, "w"), indent=1, ensure_ascii=False)
