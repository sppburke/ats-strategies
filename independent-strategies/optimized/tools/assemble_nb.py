"""Assemble the NinjaBot deliverable folder 'Optimized Strategies'.

python3 assemble_nb.py <output dir> [--no-evidence]

Writes: the six Optimized classes and their base (build_nb.write_classes), the pass-bot research classes, README.md
(parts/*.md in name order, with the generated pieces put where a part has a line '<<name>>'), evidence/ and tools/.
Generated pieces: summary, sections (per bot), capacity (per final and the book). The text parts are written by hand."""
import glob
import json
import math
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, S + "/opt/lib")
sys.path.insert(0, HERE)
import book      # noqa: E402
import build_nb  # noqa: E402
import capacity  # noqa: E402
import capsum    # noqa: E402
import dcache    # noqa: E402
import mkreport  # noqa: E402
import nbfinal   # noqa: E402

BOTS = build_nb.BOTS
INSTR = build_nb.INSTR
SECRET = re.compile(r"licen|key|fp", re.I)
_CS = {}
_SIZED = {}


PAIR = (("sel", 1.0), ("sel", 0.5))   # the main cost scenario and the same with half the size-dependent impact
TOP = 150                             # the largest size capsum.summary tries


def _summary(run_id, scenarios=PAIR):
    return dcache.get("capsum", run_id, tuple(scenarios), lambda: capsum.summary(run_id, scenarios=scenarios))


def cap1(run_id):
    """The size-curve summary of a run in the main cost scenario (cached: several tables use it)."""
    if run_id not in _CS:
        _CS[run_id] = _summary(run_id)["sel"]
    return _CS[run_id]


def _musd(x):
    """Dollars in millions, for capital figures."""
    return f"${x / 1e6:.2f} million" if abs(x) < 9.995e6 else f"${x / 1e6:.1f} million"


def final_runs(ch):
    """{(bot, instrument): run id of the delivered settings} (only runs that are usable)."""
    out = {}
    for b in BOTS:
        for i in INSTR:
            rid = nbfinal.run_id(b, ch[b]["chosen"], i)
            if mkreport.usable(rid):
                out[(b, i)] = rid
    return out


def summary_md(ch):
    L = ["| Bot | Delivered settings | Instr. | Reference run (vendor's values): Sharpe, net $/day | Delivered: Sharpe, net $/day | Delivered since 2024: Sharpe, $/day | Max drawdown | Contracts with the most net profit among the sizes searched (model) | Contracts within the participation limit (model) |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for b in BOTS:
        name = ch[b]["chosen"]
        for i in INSTR:
            v, c = nbfinal.run_id(b, "vendor", i), nbfinal.run_id(b, name, i)
            ev = mkreport.evaluate(v)["sel"] if mkreport.usable(v) else None
            ec = mkreport.evaluate(c)["sel"] if mkreport.usable(c) else None
            cell = lambda e: "not run" if e is None else f"{mkreport._num(e['sharpe'])}, {mkreport._money(e['usd/day'])}"   # noqa: E731
            rec = "not run" if ec is None else f"{mkreport._num(ec['recent_sharpe'])}, {mkreport._money(ec['recent_usd/day'])}"
            dd = "" if ec is None else mkreport._money(ec["maxdd"])
            n = lim = ""
            if ec is not None:
                d = cap1(c)
                n = f"{d['N_profit']} ({mkreport._money(d['usd/day at N_profit'])}/day)"
                lim = str(_n(d["N participation"]))
            what = "the vendor's (no tested change beat them)" if name == "vendor" else f"optimized (`{name}`)"
            L.append(f"| {b} | {what} | {i} | {cell(ev)} | {cell(ec)} | {rec} | {dd} | {n} | {lim} |")
    return "\n".join(L)


def book_md(fr, order, instruments=("NQ", "ES", "MNQ", "MES"), what="bots"):
    """The delivered versions side by side, one contract each, per instrument. fr: {(label, instrument): run id}."""
    L = []
    for inst in instruments:
        ids = [fr[(b, inst)] for b in order if (b, inst) in fr]
        names = [b for b in order if (b, inst) in fr]
        if len(ids) < 2:
            continue
        bk = book.book(ids, names=names)
        t, r = bk["total_stats"], bk["recent_total"]
        dead = [b for b in names if mkreport.none_priced(fr[(b, inst)])]     # nothing priced: the series is zero throughout
        L += [f"**{inst}, one contract of each of {len(ids)} {what}**" + (f" ({len(ids) - len(dead)} of them with priced trades)" if dead else "") + f" ({len(bk['common'])} common session days): net {mkreport._money(t['usd/day'])}/day, daily sd {mkreport._money(t['sd/day'])}, "
              f"Sharpe {mkreport._num(t['sharpe'])}, max drawdown {mkreport._money(t['maxdd'])}, worst day {mkreport._money(t['worst_day'])}; since 2024: {mkreport._money(r['usd/day'])}/day, Sharpe {mkreport._num(r['sharpe'])}. "
              f"Capital this carries at 0.5% daily volatility: {mkreport._money(t['sd/day'] / 0.005)}.", "",
              "Correlation of the daily net profits (one contract each" + ("; " + ", ".join(dead) + f" has no figure because the cost model could price none of its trades on {inst}, so it adds nothing to this book" if dead else "") + "):",
              "", "| | " + " | ".join(names) + " |", "|---|" + "---:|" * len(names)]
        for a in names:
            L.append(f"| {a} | " + " | ".join("n/a" if (a in dead or c in dead) else mkreport._num(bk["corr"].loc[a, c]) for c in names) + " |")
        L += ["", "By year (net $/day, Sharpe): " + "; ".join(f"{y}: {mkreport._money(v['usd/day'])}, {mkreport._num(v['sharpe'], 1)}" for y, v in bk["by_year"].items()) + ".", ""]
    return "\n".join(L)


def _n(x):
    """A size from a summary field (not a number -> 0)."""
    try:
        return int(x) if x == x else 0
    except (TypeError, ValueError):
        return 0


# ways to size a delivered version from its size curve (main cost scenario); never above the most profitable size searched
SIZING = (("strict", "Smaller of the participation-limit size and the most profitable size searched", lambda d: min(_n(d["N_profit"]), _n(d["N participation"]))),
          ("limit", "Same profit cap, with a one-contract floor on the participation-limit size", lambda d: min(_n(d["N_profit"]), max(1, _n(d["N participation"])))),
          ("keep67", "Sizes keeping two thirds of the one-contract Sharpe ratio", lambda d: min(_n(d["N_profit"]), _n(d["N67"]))),
          ("profit", "Sizes with the most net profit among those searched", lambda d: _n(d["N_profit"])))


def sized_book_md(fr, order, instruments=("NQ", "ES", "MNQ", "MES"), target=50e6, vol=0.005, store=True, start=None, days=None):
    """The delivered versions as one book under the sizing rules of SIZING (model, scenario sel): contracts per entry by
    instrument, and the book of all instruments together on the days all of them have history (from `start` on when
    it is given). The sizes always come from the whole-history size curves."""
    import pandas as pd
    L = ["| Sizing rule | " + " | ".join(f"{i}: contracts per entry" for i in instruments) + " | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at "
         f"{vol:.1%} daily volatility | Share of $50 million |", "|---|" + "---|" * len(instruments) + "---:|---:|---:|---:|---:|---:|---:|---:|"]
    span = None
    keep = _SIZED if store is True else (store if isinstance(store, dict) else None)   # where the rows' figures are kept
    store = keep is not None
    possible = sum(1 for b in order for i in instruments if fr.get((b, i)))
    for key, label, size_of in SIZING:
        totals, cells, floored, placed = {}, [], [], []
        for inst in instruments:
            ids, names, sizes = [], [], {}
            for b in order:
                rid = fr.get((b, inst))
                n = size_of(cap1(rid)) if rid else 0
                if n >= 1:
                    ids.append(rid)
                    names.append(b)
                    sizes[rid] = n
                    placed.append(f"{b} on {inst}")
                    if _n(cap1(rid)["N participation"]) < 1:
                        floored.append(f"{b} on {inst}")   # sized above its participation-limit size (which is zero)
            cells.append(", ".join(f"{n} {sizes[i]}" for n, i in zip(names, ids)) or "none")
            if ids:
                totals[inst] = book.book(ids, sizes=sizes, names=names)["total"]
        f = pd.DataFrame(totals).dropna() if totals else None
        if f is not None and start is not None:
            f = f[f.index >= pd.Timestamp(start)]
        if f is not None and days is not None and key in days:
            f = f[f.index.isin(days[key])]   # exactly the session days of the table this one is compared with
        if f is None or not len(f):
            L.append(f"| {label} | " + " | ".join(cells) + " | $0 | $0 | n/a | $0 | $0 | n/a | $0 | 0.0% |")
            if store:
                keep[key] = {"usd/day": 0.0, "sd/day": 0.0, "sharpe": float("nan"), "aum": 0.0, "share": 0.0, "instruments": [],
                             "positions": 0, "of": possible, "names": [], "floored": []}
            continue
        tot = f.sum(axis=1)
        t = book.stats(tot)
        rec = tot[tot.index.year >= tot.index.year.max() - 2]
        r = book.stats(rec)
        aum = t["sd/day"] / vol
        span = (len(f), str(f.index[0].date())) if span is None or str(f.index[0].date()) > span[1] else span
        if store:
            keep[key] = {"usd/day": t["usd/day"], "sd/day": t["sd/day"], "sharpe": t["sharpe"], "aum": aum, "share": aum / target, "instruments": list(totals),
                         "positions": len(placed), "of": possible, "names": placed, "floored": floored,
                         "from": str(f.index[0].date()), "days": len(f), "maxdd": t["maxdd"], "index": f.index}
        L.append(f"| {label} | " + " | ".join(cells) + f" | {mkreport._money(t['usd/day'])} | {mkreport._money(t['sd/day'])} | {mkreport._num(t['sharpe'])} | {mkreport._money(t['maxdd'])} | "
                 f"{mkreport._money(t['worst_day'])} | {mkreport._money(r['usd/day'])}, {mkreport._num(r['sharpe'])} | **{_musd(aum)}** | **{aum / target:.1%}** |")
    note = ""
    if span:
        both = any(m in instruments and u in instruments for m, u in (("NQ", "MNQ"), ("ES", "MES")))
        why = ("the first day all of them have history" if start is None and days is None else
               "the session days of the table with the micro contracts, so that the two can be compared")
        note = (f"\n\nEach row is all the instruments named in it together, on the {span[0]:,} session days from {span[1]} ({why}). The sizes are those of the size table above, "
                "found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone"
                + (". A mini and its micro draw on the same liquidity, so separate pricing can overstate executable size when orders compete for volume." if both else "."))
    return "\n".join(L) + note


def target_reach_md(stores, target=50e6):
    """One sentence for the sized-book tables: whether any row reaches the target capital (stores: the dicts
    sized_book_md filled, one per table, in the order of the tables)."""
    rows = [(d["aum"], ti, k) for ti, st in enumerate(stores) for k, d in st.items() if isinstance(d, dict) and "aum" in d]
    if not rows:
        return ""
    top = max(rows)
    which = ("first", "second", "third", "fourth")
    over = [r for r in rows if r[0] >= target]
    if not over:
        return f"No row of the tables above reaches it; the largest is {top[0] / target:.0%} of it."
    return (f"{len(over)} of the {len(rows)} rows of the tables above {'reach' if len(over) > 1 else 'reaches'} it, the largest with {top[0] / target:.0%} of it (in the {which[min(top[1], 3)]} table). "
            "Every one of them is a row that ignores the participation limit or floors it." if all(k in ("keep67", "profit", "limit") for _, _, k in over) else
            f"{len(over)} of the {len(rows)} rows of the tables above {'reach' if len(over) > 1 else 'reaches'} it, the largest with {top[0] / target:.0%} of it (in the {which[min(top[1], 3)]} table).")


def half_impact_md(runs):
    """One sentence: how the most profitable size moves when the size-dependent impact is halved (runs: run ids)."""
    import statistics
    pairs = []
    for rid in runs:
        s = _summary(rid)
        a, b = s["sel"]["N_profit"], s["sel x0.5"]["N_profit"]
        if a >= 1 and b >= 1:
            pairs.append((a, b))
    if not pairs:
        return "No delivered run has a profitable size in both scenarios."
    r = sorted(b / a for a, b in pairs)
    top = sum(1 for _, b in pairs if b >= TOP)
    cap = (f" In {top} of them the half-impact size reaches the search ceiling of {TOP}. For those runs the ratio is a lower bound with the reported main-scenario size held fixed." if top else "")
    return (f"For the {len(pairs)} delivered runs with a profitable size in both scenarios, the ratio of the most profitable size searched at half impact "
            f"to the one in the main scenario has a median of {statistics.median(r):.1f} and ranges from {r[0]:.1f} to {r[-1]:.1f}.{cap}")


def over_target_md(fr, target=50e6, what="position"):
    """Which delivered runs carry the target capital at their most profitable searched size, under the main costs and
    with half the size-dependent impact (the "Capital carried at that N" column of the size table)."""
    def rows(name):
        out = []
        for (label, inst), rid in fr.items():
            d = _summary(rid)[name]
            if _n(d["N_profit"]) >= 1 and d["aum at N_profit"] >= target:
                out.append((label, inst, _n(d["N_profit"]), d["aum at N_profit"], _n(_summary(rid)["sel"]["N participation"])))
        return out

    def listing(v):
        return "; ".join(f"{label} on {inst}, {_musd(a)} at {n} contracts per entry, where its participation-limit size is {lim}" for label, inst, n, a, lim in v)
    main, half = rows("sel"), rows("sel x0.5")
    goal = f"${target / 1e6:,.0f} million"
    s = (f"Under the main costs no single {what} of the size table carries {goal}." if not main else
         f"Under the main costs {len(main)} single {what}{'s' if len(main) > 1 else ''} of the size table {'carry' if len(main) > 1 else 'carries'} {goal} or more in the model ({listing(main)}).")
    extra = [r for r in half if (r[0], r[1]) not in {(m[0], m[1]) for m in main}]
    if extra:
        s += (f" With the impact halved, {len(extra)} {'do' if len(extra) > 1 else 'does'} ({listing(extra)}). That is a statement about the volatility of a back-test "
              "at an order size the model's own limit does not support, not a capacity.")
    else:
        s += " With the impact halved none does either."
    return s


def edge_md(fr, order, instruments=("NQ", "ES", "MNQ", "MES"), what="Bot", sizes=(1, 5, 10, 20, 50)):
    """Per delivered run: what an average trade earns before costs and what the model charges at each size (ticks per
    contract and round trip, main scenario)."""
    L = [f"| {what} | Instr. | Trades | Gross profit per trade (ticks) | " + " | ".join(f"Cost per trade at {n} contract{'s' if n > 1 else ''} (ticks)" for n in sizes) + " |",
         "|---|---|---:|---:|" + "---:|" * len(sizes)]
    for b in order:
        for i in instruments:
            rid = fr.get((b, i))
            if not rid:
                continue
            k = mkreport.none_priced(rid)
            if k:       # nothing priced: there is no average trade to show
                L.append(f"| {b} | {i} | 0 of {k} priced | n/a | " + " | ".join("n/a" for _ in sizes) + " |")
                continue
            d = cap1(rid)
            cv = {int(r["N"]): r for r in d["curve"]}
            L.append(f"| {b} | {i} | {int(d['trades']):,} | {mkreport._num(d['gross/trade'], 1)} | " + " | ".join(mkreport._num(cv[n]["cost/trade"], 1) for n in sizes) + " |")
    return "\n".join(L)


def nprofit_range_md(fr, minis=("NQ", "ES"), micros=("MNQ", "MES")):
    """One sentence: the range of the most profitable sizes of the delivered runs, minis and micros apart."""
    def rng(group):
        runs = [r for (_, i), r in fr.items() if i in group]
        unp = sum(1 for r in runs if mkreport.none_priced(r))       # a run without a priced trade has no size search to report
        v = sorted(int(cap1(r)["N_profit"]) for r in runs if not mkreport.none_priced(r))
        more = (f"; {unp} other run{'s' if unp > 1 else ''} {'have' if unp > 1 else 'has'} no priced trade and {'are' if unp > 1 else 'is'} not counted here") if unp else ""
        pos = [x for x in v if x >= 1]
        if not v:
            return ("no run has a priced trade" if unp else None)
        if not pos:
            return f"none of the {len(v)} runs has a profitable size" + more
        zero = len(v) - len(pos)
        tail = f"; {zero} of the {len(v)} runs {'has' if zero == 1 else 'have'} no profitable size" if zero else ""
        return (f"{pos[0]} contracts" if pos[0] == pos[-1] else f"{pos[0]} to {pos[-1]} contracts") + f" per entry (median {pos[len(pos) // 2]}){tail}{more}"
    a, b = rng(minis), rng(micros)
    parts = ([f"on the minis ({', '.join(minis)}) {a}"] if a else []) + ([f"on the micros ({', '.join(micros)}) {b}"] if b else [])
    return "In the main scenario net profit per day is largest at these sizes: " + "; ".join(parts) + f". Each search compares holding no position with the consecutive sizes it reaches, up to a ceiling of {TOP} contracts. It does not show that every larger size earns less."


def size_selection_md(ch, sizes=(10, 25)):
    """The selection repeated for orders of 10 and 25 contracts (capsel2.py), with the delivered candidate (or, where
    the vendor's settings are delivered, the alternative shown beside them) as the baseline."""
    L = ["| Bot | Candidate (chosen at one contract) | Sets in its grid | "
         + " | ".join(f"Its rank when chosen for {n} contracts | What the {n}-contract choice changes | Resamples in which the {n}-contract choice has the higher range-normalized Sharpe ratio, NQ / ES" for n in sizes) + " |",
         "|---|---|---:|" + "---:|---|---:|" * len(sizes)]
    missing = []
    for b in BOTS:
        name = ch[b]["chosen"] if ch[b]["chosen"] != "vendor" else ch[b].get("alternative")
        path = f"{S}/opt/reports/size_selection/{b}_{name}.json"
        if not name or not os.path.exists(path):
            missing.append(b)
            continue
        o = json.load(open(path))
        cells = []
        for n in sizes:
            r = o["sizes"].get(str(n))
            if r is None or r.get("rank_candidate") is None:
                cells += ["n/a", "", ""]
                continue
            base = o["candidate_settings"]
            diff = {k: (base[k], r["best_settings"][k]) for k in base if mkreport._v(base[k]) != mkreport._v(r["best_settings"][k])}
            ch_txt = "nothing (the same set)" if not diff else "; ".join(f"`{k}` {mkreport._v(a)} → {mkreport._v(c)}" for k, (a, c) in diff.items())
            pb = " / ".join("n/a" if not r["per"][x].get("boot") else f"{float(r['per'][x]['boot']['p_better']):.0%}" for x in ("NQ", "ES"))
            cells += [str(r["rank_candidate"]), ch_txt, "" if not diff else pb]
        L.append(f"| {b} | `{name}` | {o['n_sets']:,} | " + " | ".join(cells) + " |")
    note = ""
    if missing:
        note = "\n\nNot in the table: " + ", ".join(missing) + " (TS4 was searched one entry slot at a time, so there is no single grid to repeat the selection on)."
    return "\n".join(L) + note


def headline_md(ch, what="bots", vendor_run=None, labels=None, minis=("NQ", "ES"), fr=None, base="the reference runs (the vendor's values at one contract)"):
    """The opening lines, from the same numbers as the tables: how many optimized defaults, one contract of each on the
    minis (delivered against the starting settings), and the capital the most profitable sizes carry (call after
    sized_book_md)."""
    labels = labels or BOTS
    vendor_run = vendor_run or (lambda b, i: nbfinal.run_id(b, "vendor", i))
    fr = fr if fr is not None else final_runs(ch)
    L = []
    for inst in minis:
        got = [(b, vendor_run(b, inst), (fr or {}).get((b, inst))) for b in labels]
        got = [(b, v, c) for b, v, c in got if c and mkreport.usable(v)]
        if len(got) < 2:
            continue
        d = book.book([c for _, _, c in got], names=[b for b, _, _ in got])
        v = book.book([x for _, x, _ in got], names=[b for b, _, _ in got])
        td, tv, rd, rv = d["total_stats"], v["total_stats"], d["recent_total"], v["recent_total"]
        L.append(f"- **One contract of each of the {len(got)} {what} on {inst}, delivered settings:** net {mkreport._money(td['usd/day'])} a day, Sharpe ratio {mkreport._num(td['sharpe'])}, "
                 f"largest drawdown {mkreport._money(td['maxdd'])}; since 2024 {mkreport._money(rd['usd/day'])} a day at {mkreport._num(rd['sharpe'])}. "
                 f"The same with {base}: {mkreport._money(tv['usd/day'])} a day, Sharpe ratio {mkreport._num(tv['sharpe'])}, largest drawdown {mkreport._money(tv['maxdd'])}; "
                 f"since 2024 {mkreport._money(rv['usd/day'])} a day at {mkreport._num(rv['sharpe'])}.")
    if _SIZED:
        st, lim, k67, pro = (_SIZED.get(k) for k in ("strict", "limit", "keep67", "profit"))
        where = " and ".join(lim["instruments"]) if lim.get("instruments") else "the minis"

        def fig(d):
            return f"{_musd(d['aum'])} ({d['share']:.1%} of the $50 million aim, net {mkreport._money(d['usd/day'])} a day)"
        fl = lim.get("floored") or []
        t = (f"- **Size.** On {where} together, the model converts the standard deviation of daily net profit to capital at 0.5% daily volatility. "
             "The first allocation takes the smaller of each version's most profitable size searched and its participation-limit size. "
             "The latter is the last consecutive size from one at which the model can close every position and flags no more than a tenth of entries "
             "and no more than a tenth of exits needing market execution for exceeding the volume limit. A version gets no position when either size is zero. ")
        if st and st.get("positions"):
            t += f"This gives **{fig(st)}** with {st['positions']} of the {st['of']} positions trading ({', '.join(st['names'])}). "
        else:
            t += "This allocation holds cash because the smaller size is zero for every position. "
        if fl:
            t += f"Raising a zero participation-limit size to one contract before applying the same profit cap gives {fig(lim)} and adds one contract each for {', '.join(fl)}. "
        t += (f"The book gives {fig(k67)} at the two-thirds Sharpe sizes capped at the most profitable sizes searched, and {fig(pro)} at the most profitable sizes searched. "
              "The last two put orders above the participation limit, where the impact formula has no support. ")
        over = [n for n, d in (("the participation-limit sizes", st), ("the participation-limit sizes with the one-contract floor", lim), ("the two-thirds sizes", k67),
                               ("the most profitable sizes", pro)) if d and d.get("aum", 0) >= 50e6]
        within = [n for n in over if n.startswith("the participation-limit sizes")]
        if not over:
            t += "**None of these reaches the $250,000 a day of standard deviation that $50 million means at that volatility.** "
        elif within:
            t += f"**The figure passes $50 million (a daily standard deviation of $250,000) at {' and at '.join(over)}.** "
        else:   # only the rows that ignore the participation limit pass: say so, with the figure held to the limit beside it
            held = _musd(st["aum"]) if st and st.get("positions") else "nothing"
            t += (f"**The figure passes $50 million (a daily standard deviation of $250,000) only at {' and at '.join(over)}, which put orders above the participation limit; "
                  f"held to that limit it is {held}.** ")
        t += ("They are neither a ceiling on what could be carried nor sizes shown to be executable: \"Carrying capacity\" says what they rest on and what would add to them.")
        L.append(t)
    return "\n".join(L)


_VOL = {}


def _minute_volume(root):
    if root not in _VOL:
        import bars
        _VOL[root] = bars.load(root).set_index("time")["volume"]
    return _VOL[root]


def liquidity_md(fr, order, instruments=("NQ", "ES"), what="Bot"):
    """Where the entries of each delivered run fall: share stamped in the cash session's clock window (after 08:30 and
    by 15:00 Central, no holiday adjustment) and the volume of the one-minute bar that carries the entry's time stamp,
    against the sizes of the size table. All trades of the Analyzer's list are counted."""
    import numpy as np
    import pandas as pd
    import sel
    L = [f"| {what} | Instr. | Entries (Analyzer) | Stamped 08:31 to 15:00 Central | Volume of the entry's minute: 10th percentile | Lower quartile | Median | Most profitable size searched (model) | ...as a share of the lower-quartile minute | Size within the participation limit |",
         "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    seen = {}
    for b in order:
        for i in instruments:
            rid = fr.get((b, i))
            if not rid:
                continue
            ts = pd.to_datetime(sel.read_trades(rid)["t_in"]).dt.floor("min")
            v = _minute_volume(i).reindex(ts).to_numpy(float)
            hm = (ts.dt.hour * 100 + ts.dt.minute).to_numpy()
            cash = float(((hm > 830) & (hm <= 1500)).mean())
            q10, q25, q50 = np.nanpercentile(v, [10, 25, 50])
            d = cap1(rid)
            n = _n(d["N_profit"])
            share = f"{n / q25:.0%}" if n and q25 > 0 else "n/a"
            L.append(f"| {b} | {i} | {len(v):,} | {cash:.0%} | {q10:,.0f} | {q25:,.0f} | {q50:,.0f} | {n} | {share} | {_n(d['N participation'])} |")
            seen[(b, i)] = (cash, _n(d["N participation"]))
    thin = [b for b in order if any(seen.get((b, i), (1.0, 0))[0] <= 0.5 for i in instruments)]
    rest = [b for b in order if b not in thin and any((b, i) in seen for i in instruments)]

    def span(names):
        v = [seen[(b, i)][1] for b in names for i in instruments if (b, i) in seen]
        return f"{min(v)}" if min(v) == max(v) else f"{min(v)} to {max(v)}"
    plural = {"Bot": "bots", "Strategy": "strategies"}.get(what, what.lower() + "s")
    sentence = ""
    if thin and rest:
        sentence = (f"\n\nIn this table the {plural} with at most half of their entries in that clock window on an instrument ({', '.join(thin)}) have limit sizes of {span(thin)}; "
                    f"the others ({', '.join(rest)}) have {span(rest)}. The window is the cash session's regular clock, without adjustment for holidays and early closes. "
                    "The entry counts are the Analyzer's, before the trades the cost model cannot price are taken out.")
    return "\n".join(L) + sentence


def binding_md(fr, groups=(("NQ", "MNQ"), ("ES", "MES"))):
    """Which of the two sizes is the smaller for each delivered run: the participation-limit size or the most
    profitable one (main cost scenario)."""
    out = []
    for g in groups:
        part = edge = none = zero = unp = 0
        for (_, i), rid in fr.items():
            if i not in g:
                continue
            if mkreport.none_priced(rid):       # nothing priced: neither size exists for this run
                unp += 1
                continue
            d = cap1(rid)
            n, lim = _n(d["N_profit"]), _n(d["N participation"])
            if n < 1:
                none += 1
            elif lim < n:
                part += 1
                zero += lim == 0
            else:
                edge += 1
        total = part + edge + none
        if not total:
            continue
        s = f"of the {total} delivered runs on {' and '.join(g)}, the participation-limit size is the smaller in {part}"
        if zero:
            s += f" (in {zero} of them it is zero)"
        s += f", the most profitable size is the smaller or the same in {edge if edge else 'none'}"
        if none:
            s += f", and {none} {'has' if none == 1 else 'have'} no profitable size at all"
        if unp:
            s += f" ({unp} more delivered run{'s' if unp > 1 else ''} there {'have' if unp > 1 else 'has'} no priced trade and {'are' if unp > 1 else 'is'} not counted)"
        out.append(s)
    text = "; ".join(out)
    return text[:1].upper() + text[1:] + "."


LATE_DAYS = 60   # an unpriced trade later than this many days after the instrument's first day is counted as "late"


def _unpriced(rid):
    """The trades of a run that the cost model leaves out, with the reason for each, checked on the stored bars.

    Reasons (capacity.Trades.__init__, capacity.fill_features, capacity._book_forecast): "own_profile" = the
    instrument has a bar at the entry's minute but no volume forecast for it (fewer than the minimum number of earlier
    sessions with a bar at that minute); "own_bar" = the instrument's own history has no bar at that minute;
    "pair_day" / "pair_bar" / "pair_profile" = the other contract of the mini/micro pair (a micro's order is priced
    against both) has no session that day / no bar at that minute / a bar but no forecast; "zero" = a forecast of zero
    volume; "daily" = no daily volatility or volume figure (the impact term); "sigma" = no volatility forecast."""
    def calc():
        import numpy as np
        import pandas as pd
        import sel
        tr = capacity.Trades(rid, "sel")
        raw = sel.read_trades(rid)
        stamp = lambda x: pd.to_datetime(x).dt.strftime("%Y-%m-%d %H:%M:%S")   # noqa: E731
        miss = raw[~stamp(raw["t_in"]).isin(set(stamp(tr.t["t_in"])))]
        first = tr.cal[0]
        out = {"n": int(len(raw) - len(tr.t)), "listed": int(len(miss)), "raw": int(len(raw)), "kept": int(len(tr.t)),
               "last": None, "first_day": str(first.date()), "late": 0, "reasons": {}, "late_reasons": {}, "late_list": [], "list": []}
        if not len(miss):
            return out
        di, k, _ = capacity.locate(tr.root, miss["t_in"], miss["entry"], tr.period, ["market"] * len(miss), approx=[])
        di, k = np.asarray(di, int), np.asarray(k, int)
        f = capacity.fill_features(tr.root, di, k, "sel")
        m = capacity.matrices(tr.root)
        d = np.clip(di, 0, len(m["days"]) - 1)
        minute = np.clip(k, 0, m["O"].shape[1] - 1)
        own_bar = ~np.isfinite(m["O"][d, minute])
        fam = sel.FAMILY[tr.root]
        other = capacity.MICRO[fam] if tr.root == fam else fam
        om = capacity.matrices(other)
        odi = pd.DatetimeIndex(om["days"]).get_indexer(pd.DatetimeIndex(m["days"][d]))
        oday = odi < 0
        obar = ~oday & ~np.isfinite(om["O"][np.maximum(odi, 0), np.clip(k, 0, om["O"].shape[1] - 1)])
        own = ~np.isfinite(f["Vhat"])
        pair = ~own & ~np.isfinite(f["family_Vhat"])
        zero = ~own & ~pair & (f["Vhat"] <= 0)
        reason = np.where(own, np.where(own_bar, "own_bar", "own_profile"),
                          np.where(pair, np.where(oday, "pair_day", np.where(obar, "pair_bar", "pair_profile")),
                                   np.where(zero, "zero", np.where(~np.isfinite(f["J1"]), "daily", "sigma"))))
        when = pd.to_datetime(miss["t_in"])
        late = (when > first + pd.Timedelta(days=LATE_DAYS)).to_numpy()
        out["last"] = stamp(miss["t_in"]).max()[:10]
        out["late"] = int(late.sum())
        out["reasons"] = {r: int((reason == r).sum()) for r in sorted(set(reason))}
        out["late_reasons"] = {r: int(((reason == r) & late).sum()) for r in sorted(set(reason[late]))}
        out["late_list"] = [(str(w)[:16], r) for w, r in zip(when[late], reason[late])]
        out["list"] = [(str(w)[:19], str(r), bool(x)) for w, r, x in zip(when, reason, late)]
        return out
    return dcache.get("unpriced", rid, ("v4", LATE_DAYS), calc)


MIN_HISTORY = capacity.P["features"]["minimum_comparable_sessions"]
WHY = {"own_profile": f"at a minute for which the model does not yet have {MIN_HISTORY} earlier sessions with a bar",
       "own_bar": "at a minute for which the instrument's own stored history has no bar",
       "pair_bar": "micro-contract trades at a minute for which the stored one-minute history of the mini contract has no bar",
       "pair_day": "micro-contract trades on a day that the stored history of the mini contract does not have",
       "pair_profile": f"micro-contract trades at a minute for which the mini contract does not yet have {MIN_HISTORY} earlier sessions with a bar",
       "zero": "at a minute whose forecast volume is zero",
       "daily": "on a day for which the model does not yet have both its daily volatility figure and its daily volume figure",
       "sigma": "at a minute without a volatility forecast"}
LEDGER = "evidence/capacity/unpriced_trades.csv"


def unpriced_ledger(runs):
    """CSV text: every trade the cost model leaves out in these runs (run, entry time, reason, within the first
    LATE_DAYS days of the instrument's stored history)."""
    L = ["run,entry_time,reason,explanation,in_first_%d_days" % LATE_DAYS]
    for rid in sorted(set(runs)):
        for w, r, late in _unpriced(rid)["list"]:
            L.append(f"{rid},{w},{r},\"{WHY[r]}\",{'no' if late else 'yes'}")
    return "\n".join(L) + "\n"


def unsupported_md(runs, example=None):
    """Sentences for the cost paragraph: the trades the model cannot price (runs: run ids; example: (label, run id))."""
    rows = [(rid, _unpriced(rid)) for rid in runs]
    rows = [(rid, u) for rid, u in rows if u["raw"]]
    ns = [u["n"] for _, u in rows]
    total = sum(ns)
    share = max(u["n"] / u["raw"] for _, u in rows)
    late, early, last = {}, {}, {}
    for rid, u in rows:
        inst = rid.rsplit("_", 1)[1]
        for r, n in u["reasons"].items():
            early[r] = early.get(r, 0) + n - u["late_reasons"].get(r, 0)
        for r, n in u["late_reasons"].items():
            late[r] = late.get(r, 0) + n
        for w, r in u["late_list"]:
            last[inst] = max(last.get(inst, ""), w[:10])
    early = {r: n for r, n in early.items() if n}
    late_n, early_n = sum(late.values()), sum(early.values())

    def listing(d):
        return "; ".join(f"{n:,} {WHY[r]}" for r, n in sorted(d.items(), key=lambda x: -x[1]))
    when = f"Of the {total:,} trades left out in the {len(rows)} reference and delivered runs, {early_n:,} are in the first {LATE_DAYS} days of the instrument's stored history ({listing(early)})."
    if late_n:
        when += (f" The other {late_n} are later: {listing(late)} (the latest by instrument: " + ", ".join(f"{i} {d}" for i, d in sorted(last.items())) + ").")
    ex = ""
    if example:
        u = _unpriced(example[1])
        ex = f" For {example[0]} it is {u['n']} of the Analyzer's {u['raw']:,} trades."
    return (f"The model forecasts a minute's volume from at least {MIN_HISTORY} earlier sessions that have a bar for that minute. Daily volume needs at least {MIN_HISTORY} prior volume observations. "
            f"Daily volatility needs at least {MIN_HISTORY} prior changes in the closing price, which requires {MIN_HISTORY + 1} closes. The model prices a micro contract's order against the volume of the micro and its mini together. A trade whose entry minute lacks one of these cannot be priced "
            f"and is left out of every priced figure (profit, cost, Sharpe ratio, drawdown, size): between {min(ns)} and {max(ns)} trades per run among the {len(rows)} reference and delivered runs that have such trades ({share:.1%} of a run's trades at most). "
            f"{when}{ex} The trade count of a priced table is therefore a little below the Analyzer's; the two tables that describe the Analyzer's trades as they are (how trades end, "
            f"where entries fall) count all of them. For the reference and delivered runs, `{LEDGER}` lists every omitted trade with the first reason that applies in the ledger's order of checks.")


EXIT_COLS = (("Target1", "At the target"), ("Stop1", "At the stop"), ("Close", "Strategy's own market exit"),
             ("Exit on session close", "Platform's session-close exit"))


def exits_md(rows, what="Bot", cols=EXIT_COLS, most=5):
    """rows: [(label, instrument, settings label, run id)]. Share of the Analyzer's trades of a run (all of them, also
    the few the cost model cannot price) by the order that closed them in the back-test, and the median time in a
    trade. cols None: the columns are the most frequent exit names of these runs, as the Analyzer reports them."""
    import collections
    import pandas as pd
    import sel
    rows = [r for r in rows if r[3] and mkreport.usable(r[3])]
    lists = {rid: sel.read_trades(rid) for *_, rid in rows}
    counts = {rid: t["exit_name"].value_counts().to_dict() for rid, t in lists.items()}
    if cols is None:
        cnt = collections.Counter()
        for ex in counts.values():
            tot = sum(ex.values()) or 1
            for k, v in ex.items():
                cnt[k] += v / tot
        cols = tuple((k, f"\"{k}\"") for k, _ in cnt.most_common(most))
    EXIT_COLS = cols   # noqa: N806
    data, other_any = [], False
    for label, inst, kind, rid in rows:
        ex, t = counts[rid], lists[rid]
        tot = sum(ex.values())
        if not tot:
            continue
        known = [ex.get(k, 0) for k, _ in EXIT_COLS]
        other = tot - sum(known)
        hold = (pd.to_datetime(t["t_out"]) - pd.to_datetime(t["t_in"])).dt.total_seconds() / 60
        data.append((label, inst, kind, tot, known, other, float(hold.median())))
        other_any |= other > 0
    cols = [h for _, h in EXIT_COLS] + (["Other"] if other_any else [])
    L = [f"| {what} | Instr. | Settings | Trades (Analyzer) | " + " | ".join(cols) + " | Median minutes in a trade |", "|---|---|---|---:|" + "---:|" * (len(cols) + 1)]
    for label, inst, kind, tot, known, other, med in data:
        cells = [f"{k / tot:.0%}" for k in known] + ([f"{other / tot:.0%}"] if other_any else [])
        name = f"**{kind}**" if kind == "delivered" else kind
        L.append(f"| {label} | {inst} | {name} | {tot:,} | " + " | ".join(cells) + f" | {med:,.0f} |")
    return "\n".join(L)


def result_tokens(runs, prefix="r"):
    """{'<prefix>_<label>_<instr>_<tag>_<field>': text} from the one-contract evaluations the results tables print
    (runs: {(label, instrument, tag): run id}); fields: trades, gross, cost, net (ticks a trade), usd, sd, sharpe, rec,
    maxdd, worstday (the largest one-day loss, as a positive amount)."""
    out = {}
    for (label, inst, tag), rid in runs.items():
        if not rid or not mkreport.usable(rid):
            continue
        e = mkreport.evaluate(rid)
        s, k = e["sel"], f"{prefix}_{label}_{inst}_{tag}_"
        out[k + "trades"] = f"{s['trades']:,}"
        for f, src in (("gross", "gross/trade"), ("cost", "cost/trade"), ("net", "net/trade")):
            out[k + f] = mkreport._num(s[src], 1)
        out[k + "usd"], out[k + "sd"], out[k + "maxdd"] = mkreport._money(s["usd/day"]), mkreport._money(s["sd/day"]), mkreport._money(s["maxdd"])
        out[k + "sharpe"], out[k + "rec"] = mkreport._num(s["sharpe"]), mkreport._num(s["recent_sharpe"])
        out[k + "worstday"] = mkreport._money(-float(min(e["_daily"])))
    return out


def exit_tokens(rows, prefix="x", cols=EXIT_COLS):
    """{'<prefix>_<label>_<instr>_<v|d>_<exit name | Session | med | n>': text} with the formulas of exits_md
    (rows as there; 'reference' -> v, 'delivered' -> d)."""
    import pandas as pd
    import sel
    out = {}
    for label, inst, kind, rid in rows:
        if not rid or not mkreport.usable(rid):
            continue
        t = sel.read_trades(rid)
        ex, tot = t["exit_name"].value_counts().to_dict(), len(t)
        if not tot:
            continue
        k = f"{prefix}_{label}_{inst}_{'d' if kind == 'delivered' else 'v'}_"
        for name, _ in cols:
            out[k + ("Session" if name == "Exit on session close" else name.replace(" ", ""))] = f"{ex.get(name, 0) / tot:.0%}"
        hold = (pd.to_datetime(t["t_out"]) - pd.to_datetime(t["t_in"])).dt.total_seconds() / 60
        out[k + "med"], out[k + "n"] = f"{float(hold.median()):,.0f}", f"{tot:,}"
    return out


def capacity_md(ch):
    rows = []
    for b in BOTS:
        rows += [(b, i, nbfinal.run_id(b, ch[b]["chosen"], i)) for i in INSTR]
    return mkreport.capacity_md(rows, what="Bot")


def sanitized_meta(path):
    m = json.load(open(path))
    return {k: v for k, v in m.items() if not SECRET.search(k)}


def copy_run(rid, to):
    """A run's trade list and its settings (without licence fields) into <to>/<run id>/."""
    d = f"{to}/{rid}"
    os.makedirs(d, exist_ok=True)
    shutil.copy(f"{S}/results/{rid}/trades.csv", d)
    json.dump(sanitized_meta(f"{S}/results/{rid}/meta.json"), open(f"{d}/meta.json", "w"), indent=1)


def copy_passbots(to):
    """The pass-bot study, the simulator that wrote it with its stored results (so that the study's
    `python3 passbot_sim.py --get ...` lines work in that folder), and the independent verification with its scripts.
    Links that pointed into the working folder are rewritten to the copies."""
    os.makedirs(f"{to}/verification", exist_ok=True)
    src, ver = f"{S}/opt/passbot", f"{S}/opt/verify_passbot"
    for name in ("passbot_sim.py", "optimized_tables.json"):
        shutil.copy(f"{src}/{name}", to)
    for q in sorted(glob.glob(f"{ver}/*.py") + glob.glob(f"{ver}/*.json") + glob.glob(f"{ver}/*.csv")):
        shutil.copy(q, f"{to}/verification/")
    for source, name in ((f"{src}/PASSBOT_OPTIMIZATION.md", "PASSBOT_OPTIMIZATION.md"), (f"{ver}/_final.md", "VERIFICATION.md")):
        text = open(source).read().replace(f"{ver}/", "verification/").replace(f"{src}/", "")
        if S in text:
            raise ValueError(f"{name}: a link into the working folder is left")
        open(f"{to}/{name}", "w").write(text)


def copy_passbots2(to):
    """The second pass-bot study (2026-12-01): the rule, the scripts, the results (without the packed per-set arrays, which the scripts make again) and how to reproduce them."""
    src = f"{S}/opt/passbots"
    os.makedirs(f"{to}/results", exist_ok=True)
    os.makedirs(f"{to}/tick_checks", exist_ok=True)
    for name in ("RULE.md", "REPRODUCE.md", "rule.sha256", "rule.final.sha256", "run", "decisions.json", "cost_parity.json", "parity_check.json"):
        shutil.copy(f"{src}/{name}", to)
    for q in sorted(glob.glob(f"{src}/*.py")):
        shutil.copy(q, to)
    for q in sorted(glob.glob(f"{src}/results/*")):
        if not q.endswith(".npz"):
            shutil.copy(q, f"{to}/results/")
    for q in sorted(glob.glob(f"{src}/tick_checks/*")):
        shutil.copy(q, f"{to}/tick_checks/")
    for root, _dirs, names in os.walk(to):
        for n in names:
            q = f"{root}/{n}"
            raw = open(q, "rb").read()
            if S.encode() in raw:
                open(q, "wb").write(raw.replace(S.encode(), b"<working folder>"))


def copy_evidence(out, ch):
    """Returns (runs of the reference and delivered settings, runs of the other candidates) copied."""
    ev = f"{out}/evidence"
    for sub_ in ("studies", "capacity", "passbots", "runs"):
        os.makedirs(f"{ev}/{sub_}", exist_ok=True)
    for b in list(BOTS):
        for p in glob.glob(f"{S}/opt/reports/{b}_*.txt") + glob.glob(f"{S}/opt/reports/{b}_*.json"):
            if "_before_" not in os.path.basename(p):   # a superseded copy kept in the working folder
                shutil.copy(p, f"{ev}/studies/")
        p = f"{S}/opt/final/{b}_candidates.json"
        if os.path.exists(p):
            shutil.copy(p, f"{ev}/studies/")
    for p in glob.glob(f"{S}/opt/capacity/*.md") + [f"{S}/opt/capacity/capacity_params.json"]:
        if not os.path.basename(p).startswith("_"):
            shutil.copy(p, f"{ev}/capacity/")
    if os.path.exists(f"{S}/opt/worked/REPORT.md"):
        shutil.copy(f"{S}/opt/worked/REPORT.md", f"{ev}/capacity/WORKED_ORDERS_REPORT.md")
    os.makedirs(f"{ev}/studies/size_selection", exist_ok=True)
    for p in glob.glob(f"{S}/opt/reports/size_selection/*.json"):
        shutil.copy(p, f"{ev}/studies/size_selection/")
    os.makedirs(f"{ev}/verification", exist_ok=True)
    for name, to in (("identity_nb.json", "identity_runs.json"), ("box_hashes.txt", "sha256_installed_on_test_machine.txt"),
                     ("local_hashes.txt", "sha256_this_folder.txt")):
        if os.path.exists(f"{HERE}/{name}"):
            shutil.copy(f"{HERE}/{name}", f"{ev}/verification/{to}")
    for p in glob.glob(f"{HERE}/verification_extra/*.txt") + glob.glob(f"{HERE}/verification_extra/*.json"):
        shutil.copy(p, f"{ev}/verification/")
    for b in BOTS:   # the research class with scaling off against the replica (same settings): the two trade lists
        for rid in (f"par1_{b}_opt", f"par1_{b}_rep"):
            if mkreport.usable(rid):
                copy_run(rid, f"{ev}/verification")
    for b in BOTS:
        rid = f"chk1_{b}_NQ"
        if mkreport.usable(rid):
            copy_run(rid, f"{ev}/verification")
    copy_passbots(f"{ev}/passbots")
    copy_passbots2(f"{ev}/passbots2")
    n = extra = 0
    priced = []
    for b in BOTS:
        main = {"vendor", ch[b]["chosen"]}
        for name in ["vendor"] + [c for c in nbfinal.load(b) if c != "vendor"]:
            for i in INSTR:
                rid = nbfinal.run_id(b, name, i)
                if not mkreport.usable(rid):
                    continue
                copy_run(rid, f"{ev}/runs")
                if name in main:
                    n += 1
                    priced.append(rid)
                else:
                    extra += 1
    open(f"{out}/{LEDGER}", "w").write(unpriced_ledger(priced))
    return n, extra


def copy_tools(out):
    t = f"{out}/tools"
    os.makedirs(f"{t}/lib", exist_ok=True)
    for p in glob.glob(f"{S}/opt/lib/*.py"):
        shutil.copy(p, f"{t}/lib/")
    for p in ("build_nb.py", "assemble_nb.py", "decide_nb.py", "identity.py", "ts4_evidence.py", "choices_nb.json", "catalogue_nb.py", "catalogue_common.py"):
        shutil.copy(f"{HERE}/{p}", t)
    if os.path.exists(f"{S}/opt/catalogue/nb_desc_checked.json"):   # the checked descriptions catalogue_nb.py prints
        shutil.copy(f"{S}/opt/catalogue/nb_desc_checked.json", f"{t}/catalogue_descriptions_nb.json")
    os.makedirs(f"{t}/box", exist_ok=True)
    for p in glob.glob(f"{S}/opt/win/*.py"):
        text = re.sub(r"\(runs in \w+'s desktop session\)", "(runs in the test account's desktop session)", open(p).read())   # no account name in the copy
        open(f"{t}/box/{os.path.basename(p)}", "w").write(text)
    os.makedirs(f"{t}/parts", exist_ok=True)
    for p in glob.glob(f"{HERE}/parts/*.md"):
        shutil.copy(p, f"{t}/parts/")


def walk_forward_comparison(ch):
    """Compare the saved walk-forward and hindsight Sharpes on the same dates, before rounding."""
    below = equal = 0
    above = []
    for bot in BOTS:
        stage = ch[bot].get("stage")
        path = f"{S}/opt/reports/{bot}_{stage}.json"
        if not stage or not os.path.isfile(path):
            continue
        with open(path) as f:
            study = json.load(f)
        for inst, data in study["per"].items():
            for mode, selection in (("wf_own", f"{inst} alone"), ("wf_all", "NQ and ES together")):
                result = data[mode]
                score = result.get("sharpe_norm")
                hindsight = result.get("best_same_days")
                if not all(v is not None and math.isfinite(v) for v in (score, hindsight)):
                    continue
                if score < hindsight:
                    below += 1
                elif score == hindsight:
                    equal += 1
                else:
                    above.append(f"{bot} on {inst} using {selection}")
    total = below + equal + len(above)
    cases = f" ({', '.join(above)})" if above else ""
    return ("I compared the range-normalized Sharpe from each walk-forward test with the Sharpe of the full-history grid choice on the same test days. "
            f"The full-precision counts across {total} comparisons were {below} below, {len(above)} above{cases} and {equal} equal.")


def score_tokens(scores, chosen=None, prefix="sc"):
    """{'<prefix>_<label>_<candidate | d | v>_<F | NQ_full | NQ_rec | ES_full | ES_rec>': text} from final-comparison
    scores ({label: {candidate: {"F": x, "NQ": (whole, recent), "ES": (...)}}}), in the tables' own number format, so
    that prose and tables cannot disagree. 'v' is the reference ("vendor"), 'd' the delivered candidate
    (chosen[label]); <prefix>_<label>_margin is delivered minus reference."""
    out = {}
    for label, sc in scores.items():
        names = {n: n for n in sc}
        if "vendor" in sc:
            names["v"] = "vendor"
        if chosen and chosen.get(label) in sc:
            names["d"] = chosen[label]
        for tag, n in names.items():
            d = sc[n]
            out[f"{prefix}_{label}_{tag}_F"] = mkreport._num(d["F"])
            for r in ("NQ", "ES"):
                if r in d:
                    out[f"{prefix}_{label}_{tag}_{r}_full"] = mkreport._num(d[r][0])
                    out[f"{prefix}_{label}_{tag}_{r}_rec"] = mkreport._num(d[r][1])
        if "d" in names and "v" in names:
            out[f"{prefix}_{label}_margin"] = mkreport._num(sc[names["d"]]["F"] - sc["vendor"]["F"])
    return out


def build_readme(out, pieces, parts_dir, sections_file):
    """README.md from the parts in name order; a part's '<<name>>' is replaced by pieces[name] (a piece may itself
    hold placeholders of other pieces, so the replacement is repeated until nothing changes)."""
    pieces = dict(pieces, sections=open(sections_file).read())
    body = []
    for p in sorted(glob.glob(f"{parts_dir}/*.md")):
        t = open(p).read().rstrip("\n")
        for _ in range(5):
            before = t
            for k, v in pieces.items():
                t = t.replace(f"<<{k}>>", v)
            if t == before:
                break
        body.append(t)
    text = "\n\n".join(body) + "\n"
    left = re.findall(r"<<\w+>>", text)
    if left:
        raise ValueError(f"placeholders without content: {sorted(set(left))}")
    open(f"{out}/README.md", "w").write(text)
    os.remove(sections_file)
    return len(text)


def readme(out, ch):
    fr = final_runs(ch)
    vend = {(b, i): nbfinal.run_id(b, "vendor", i) for b in BOTS for i in INSTR}
    vend = {k: v for k, v in vend.items() if mkreport.usable(v)}
    ex_rows = [(b, i, kind, r) for b in BOTS for i in ("NQ", "ES") for kind, r in (("reference", vend.get((b, i))), ("delivered", fr.get((b, i))))]
    example = ("the delivered Trend on NQ", fr[("Trend", "NQ")]) if ("Trend", "NQ") in fr else None
    all4 = {}
    pieces = {"summary": summary_md(ch), "capacity_table": capacity_md(ch),
              "book": book_md(fr, BOTS), "sized_book": sized_book_md(fr, BOTS, instruments=("NQ", "ES")),
              "sized_book_all": sized_book_md(fr, BOTS, store=all4), "headline_numbers": "",
              "half_impact": half_impact_md(list(fr.values())), "edge_table": edge_md(fr, BOTS),
              "nprofit_range": nprofit_range_md(fr), "size_selection": size_selection_md(ch),
              "liquidity": liquidity_md(fr, BOTS), "binding": binding_md(fr),
              "unsupported": unsupported_md(list(fr.values()) + list(vend.values()), example=example),
              "exits": exits_md(ex_rows), "walk_forward_comparison": walk_forward_comparison(ch)}
    same = {}
    pieces["sized_book_same_days"] = sized_book_md(fr, BOTS, instruments=("NQ", "ES"), store=same, days={k: v["index"] for k, v in all4.items() if "index" in v})
    pieces["target_reach"] = target_reach_md([_SIZED, all4, same])
    pieces["headline_numbers"] = headline_md(ch)
    pieces["over_target"] = over_target_md(fr)
    pieces.update(score_tokens({b: mkreport.scores_text(b)[1] for b in BOTS}, {b: ch[b]["chosen"] for b in BOTS}))
    pieces.update(exit_tokens(ex_rows))
    pieces.update(result_tokens({(b, i, tag): r for b in BOTS for i in INSTR for tag, r in (("v", vend.get((b, i))), ("d", fr.get((b, i))))}))
    pieces.update(ch.get("_facts", {}))
    return build_readme(out, pieces, f"{HERE}/parts", f"{out}/_sections_ninjabotai.md")


if __name__ == "__main__":
    out = sys.argv[1]
    ch = build_nb.choices()
    pending = [k for k, v in ch.get("_facts", {}).items() if "PENDING" in v]
    if pending and "--draft" not in sys.argv:
        raise SystemExit(f"facts still pending: {pending} (pass --draft to build anyway)")
    rep = build_nb.write_classes(out)
    body = "\n\n".join(build_nb.section(b, ch[b]) for b in BOTS)
    open(f"{out}/_sections_ninjabotai.md", "w").write(body + "\n")
    os.makedirs(f"{out}/NinjaPassBot", exist_ok=True)
    shutil.copy(f"{S}/opt/passbot/ResearchOptimizedNinjaPassBots.cs", f"{out}/NinjaPassBot/")
    for q in sorted(glob.glob(f"{S}/opt/passbots/final_cs/*.cs")):          # the optimized classes of the seven pass bots (2026-12-01)
        shutil.copy(q, f"{out}/NinjaPassBot/")
    n = readme(out, ch)
    print("README:", n, "chars; classes:", len(rep))
    if "--no-evidence" not in sys.argv:
        print("runs copied (reference and delivered, other candidates):", copy_evidence(out, ch))
        copy_tools(out)
