"""The worked-order replays of the delivered ATS versions as tables and as one book.

A ledger file (opt/worked/ats/ledger_<run>_T<T>.json, written by opt/worked/ats_ledger.py) holds, for one run and one
schedule length, the replay's result at every size of a ladder and the daily net ledger of every priced size.

    python3 atsworked.py --needed      the run ids whose ledgers the current choices need (one per line)
    python3 atsworked.py               the tables, as text

Size rules (the same for every position):
- a size counts while it is priced and no more than LATE_MAX of its executed exits finish late; the usable sizes are
  the unbroken run of the ladder from one contract up to the first size that fails;
- "profit": the usable size with the most net profit a day (no position when no usable size has a positive result);
- "keep90" / "keep23": the last size of the run, not above the "profit" size, whose Sharpe ratio is at least 90% /
  two thirds of the position's one-contract Sharpe ratio in the same replay (no position when that is not positive).
A book adds the positions' daily ledgers at their sizes, day by day (a day a position does not have counts as zero).
"""
import gzip
import json
import math
import os
import shutil
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, S + "/opt/lib")
import atsfinal  # noqa: E402
import atsrun  # noqa: E402
import mkreport  # noqa: E402

LED = f"{S}/opt/worked/ats"
VOL = 0.005
AIM = 50e6
LATE_MAX = 0.10
INSTR = ("NQ", "ES")
HORIZONS = (1, 3)
SHOW = (1, 5, 10, 20)
STANDARDS = (("keep90", "keeps 90% of the one-contract Sharpe ratio"), ("keep23", "keeps two thirds of it"),
             ("profit", "has the most net profit a day"))
ROLES = (("chosen", "Delivered"), ("alternative", "Overnight alternative"), ("cap_alt", "Capacity alternative"))


def _ids(ch):
    return [i for i in ch if not i.startswith("_")]


def positions(ch, roles=("chosen", "alternative", "cap_alt")):
    """[(strategy id, role, label, candidate, instrument, run id)] for the decided strategies."""
    out = []
    for i in _ids(ch):
        e = atsrun.entry(i)
        for role, label in ROLES:
            name = ch[i].get(role)
            if role in roles and name:
                for inst in INSTR:
                    out.append((e["id"], role, label if name == "reference" and role == "chosen" else f"{label} (`{name}`)"
                                if name != "reference" else "Reference set-up", name, inst, atsfinal.run_id(e, name, inst)))
    return out


def nb_positions():
    """The six delivered NinjaBot versions on NQ and ES, in the form of positions()."""
    import assemble_nb
    import build_nb
    fr = assemble_nb.final_runs(build_nb.choices())
    out = []
    for bot in assemble_nb.BOTS:
        for inst in INSTR:
            rid = fr.get((bot, inst))
            if rid:
                name = rid[len(f"fin1_{bot}_"):-len(f"_{inst}")]
                out.append((bot, "chosen", f"Delivered (`{name}`)", name, inst, rid))
    return out


def needed(ch):
    return sorted({p[5] for p in positions(ch) + nb_positions()})


def ledger(run_id, T):
    p = f"{LED}/ledger_{run_id}_T{T}.json"
    if not os.path.exists(p):
        return None
    o = json.load(open(p))
    if o["scenario"] != "sel" or o["T"] != T or o["run_id"] != run_id:
        raise ValueError(f"{p}: not the ledger of {run_id} at T={T} in the main scenario")
    return o


def sizes(led):
    """The sizes of one position and why the usable run ends."""
    run, stop = [], "end of the ladder"
    for n in led["sizes"]:
        r = led["rows"][str(n)]
        if not r["priced"]:
            stop = f"{n} not priced"
            break
        if r["late_share"] is None or r["late_share"] > LATE_MAX:
            stop = f"{n}: {r['late_share']:.0%} late" if r["late_share"] is not None else f"{n}: no exit executed"
            break
        run.append(r)
    out = {"limit": run[-1]["n"] if run else 0, "stop": stop, "profit": 0, "keep90": 0, "keep23": 0}
    if not run:
        return out
    best = max(run, key=lambda r: r["net_usd_day"])
    if best["net_usd_day"] > 0:
        out["profit"] = best["n"]
    s1 = run[0]["sharpe"]
    if s1 is not None and s1 > 0:
        for key, share in (("keep90", 0.9), ("keep23", 2 / 3)):
            for r in run:
                if r["n"] > out["profit"] or r["sharpe"] is None or r["sharpe"] < share * s1:
                    break
                out[key] = r["n"]
    return out


def _stats(dates, x):
    x = np.asarray(x, float)
    sd = float(x.std(ddof=1)) if len(x) > 1 else float("nan")
    cum = np.r_[0.0, np.cumsum(x)]
    rec = np.array([d >= "2024-01-01" for d in dates])
    y = x[rec]
    sdy = float(y.std(ddof=1)) if len(y) > 1 else float("nan")
    return {"days": len(x), "net": float(x.mean()), "sd": sd, "sharpe": (float(x.mean()) / sd * math.sqrt(252) if sd > 0 else float("nan")),
            "capital": sd / VOL, "max_drawdown": float(np.max(np.maximum.accumulate(cum) - cum)), "worst_day": float(x.min()),
            "net_2024": float(y.mean()) if len(y) else float("nan"),
            "sharpe_2024": (float(y.mean()) / sdy * math.sqrt(252) if len(y) > 1 and sdy > 0 else float("nan"))}


def book(pos, T, standard):
    """pos: positions() rows. {"stats", "trading": [(strategy, inst, n)], "idle": [...], "missing": [...]}; stats None when nothing trades."""
    total, trading, idle, missing, all_dates = {}, [], [], [], set()
    for sid, role, label, name, inst, rid in pos:
        led = ledger(rid, T)
        if led is None:
            missing.append((sid, inst))
            continue
        all_dates.update(led["dates"])
        n = sizes(led)[standard]
        if not n:
            idle.append((sid, inst))
            continue
        trading.append((sid, inst, n))
        for d, v in zip(led["dates"], led["daily"][str(n)]):
            total[d] = total.get(d, 0.0) + v
    dates = sorted(all_dates)
    st = _stats(dates, [total.get(d, 0.0) for d in dates]) if trading else None
    return {"stats": st, "trading": trading, "idle": idle, "missing": missing, "first": dates[0] if dates else None, "last": dates[-1] if dates else None}


def with_alternatives(ch):
    """The delivered positions with each capacity alternative in place of its default; None when no strategy has one."""
    if not any(ch[i].get("cap_alt") for i in _ids(ch)):
        return None
    out = []
    for i in _ids(ch):
        role = "cap_alt" if ch[i].get("cap_alt") else "chosen"
        out += positions({i: ch[i]}, roles=(role,))
    return out


def _money(x):
    return mkreport._money(x)


def _mil(x):
    return f"${x / 1e6:,.2f} million" if x < 99.5e6 else f"${x / 1e6:,.0f} million"


def _cell(r):
    if not r["priced"]:
        return "not priced"
    return f"{_money(r['net_usd_day'])} ({mkreport._num(r['sharpe'])}); {r['late_share']:.1%} late"


def table(ch, T=3, pos=None, first="Strategy"):
    """One row per position at schedule length T: the result at the sizes of SHOW and the three sizes of the rules."""
    L = [f"| {first} | Version | Instr. | " + " | ".join(f"{n} contract{'s' if n > 1 else ''}" for n in SHOW)
         + " | Last size with exits on time | Size keeping 90% of the one-contract Sharpe | Size keeping 2/3 | Size with the most net profit |",
         "|---|---|---|" + "---:|" * len(SHOW) + "---|---:|---:|---:|"]
    absent = []
    for sid, role, label, name, inst, rid in (positions(ch) if pos is None else pos):
        led = ledger(rid, T)
        if led is None:
            absent.append(f"{sid} {label.split(' (')[0].lower()} on {inst}")
            continue
        z = sizes(led)

        def at(n):
            return "none" if not n else f"{n}: {_money(led['rows'][str(n)]['net_usd_day'])} ({mkreport._num(led['rows'][str(n)]['sharpe'])})"

        L.append(f"| {sid} | {label} | {inst} | " + " | ".join(_cell(led["rows"][str(n)]) for n in SHOW)
                 + f" | {z['limit'] or 'none'} ({z['stop']}) | {at(z['keep90'])} | {at(z['keep23'])} | {at(z['profit'])} |")
    return "\n".join(L), absent


def book_rows(ch):
    """[(T, variant label, standard key, book)] for the delivered versions and, where there is one, the capacity alternatives."""
    own = positions(ch, roles=("chosen",))
    variants = [("delivered versions", own)]
    alt = with_alternatives(ch)
    if alt:
        variants.append(("capacity alternatives in place", alt))
    nb = nb_positions()
    if nb:
        variants.append(("delivered versions and the six NinjaBot versions", own + nb))
        if alt:
            variants.append(("capacity alternatives in place and the six NinjaBot versions", alt + nb))
    return [(T, lab, key, book(pos, T, key)) for lab, pos in variants for T in HORIZONS for key, _ in STANDARDS]


def book_table(ch):
    L = ["| Versions | Orders worked over | Each position at the size that | Positions given a size above zero | Net $/day | Sharpe | Since 2024: $/day, Sharpe | Largest drawdown | "
         "Capital at 0.5% daily volatility | Share of the $50 million aim |", "|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    words = dict(STANDARDS)
    for T, lab, key, b in book_rows(ch):
        n = len(b["trading"]) + len(b["idle"])
        st = b["stats"]
        if st is None:
            L.append(f"| {lab} | {T} minute{'s' if T > 1 else ''} | {words[key]} | 0 of {n} | | | | | | |")
            continue
        L.append(f"| {lab} | {T} minute{'s' if T > 1 else ''} | {words[key]} | {len(b['trading'])} of {n} | {_money(st['net'])} | {mkreport._num(st['sharpe'])} | "
                 f"{_money(st['net_2024'])}, {mkreport._num(st['sharpe_2024'])} | {_money(st['max_drawdown'])} | {_mil(st['capital'])} | {st['capital'] / AIM:.1%} |")
    return "\n".join(L)


def sharpe_note(ch, T=3):
    """The Sharpe ratio of the delivered versions' book under the three rules at schedule length T, as one sentence."""
    rows = [(key, b) for t, lab, key, b in book_rows(ch) if t == T and lab == "delivered versions"]
    if any(b["stats"] is None for _, b in rows):
        return ""
    s = [mkreport._num(b["stats"]["sharpe"]) for _, b in rows]
    c = [_mil(b["stats"]["capital"]) for _, b in rows]
    return (f"Size is bought with risk-adjusted return: with orders worked over {'one minute' if T == 1 else 'three minutes' if T == 3 else str(T) + ' minutes'}, the book of the delivered versions has a "
            f"Sharpe ratio of {s[0]} at the first rule's sizes ({c[0]}), {s[1]} at the second's ({c[1]}) and {s[2]} at the third's ({c[2]}).")


def sizes_line(ch, T, key, alt=False):
    pos = with_alternatives(ch) if alt else positions(ch, roles=("chosen",))
    b = book(pos, T, key)
    return ", ".join(f"{sid} on {inst} {n}" for sid, inst, n in b["trading"]) or "none"


def tail(ch):
    """Dates covered, trades left out, and what no list passes; raises when the replays disagree on the calendar."""
    spans, left, n = set(), [], 0
    for sid, role, label, name, inst, rid in positions(ch) + nb_positions():
        for T in HORIZONS:
            led = ledger(rid, T)
            if led is None:
                continue
            sm = led["sample"]
            spans.add((sm["first_session"], sm["last_session"]))
            left.append((sm["excluded_trades"], sm["excluded_sessions"], sm["excluded_first"], sm["excluded_last"]))
            n += 1
    if not n:
        return ""
    if len(spans) != 1:
        raise ValueError(f"the replays cover different dates: {spans}")
    a, b = next(iter(spans))
    tr = sorted(x[0] for x in left)
    ses = sorted({x[1] for x in left})
    first, last = min(x[2] for x in left if x[2]), max(x[3] for x in left if x[3])
    return (f"The replays cover {a} to {b}. Each leaves out the trades of its first sessions, for which the replay's volume forecast has no history "
            f"({ses[0] if len(ses) == 1 else str(ses[0]) + ' to ' + str(ses[-1])} sessions between {first} and {last}; {tr[0]} to {tr[-1]} trades per list). "
            "A size is \"not priced\" when the replay could not price or could not finish one of its orders; its ledger then has no result from that day on, and the size is not used.")


def short(ch):
    """One sentence for "In short": the book at T=3, two-thirds and most-profit sizes; "" when no ledger is there."""
    pos = positions(ch, roles=("chosen",))
    b23, bp = book(pos, 3, "keep23"), book(pos, 3, "profit")
    if b23["stats"] is None and bp["stats"] is None:
        return ""

    def f(b):
        st = b["stats"]
        return "no position" if st is None else f"{_mil(st['capital'])} ({st['capital'] / AIM:.1%} of the $50 million aim; net {_money(st['net'])} a day, Sharpe ratio {mkreport._num(st['sharpe'])})"

    s = (f"**With every order kept inside the model's volume limits** (a replay in which orders are worked over three minutes; the classes have no setting that "
         f"does this), the delivered versions on NQ and ES carry {f(b23)} at the sizes that keep two thirds of each position's one-contract Sharpe ratio, and "
         f"{f(bp)} at the sizes with the most net profit a day")
    alt = with_alternatives(ch)
    if alt:
        a23, ap = book(alt, 3, "keep23"), book(alt, 3, "profit")
        s += f". With the capacity alternatives in place: {f(a23)} and {f(ap)}"
    nb = nb_positions()
    if nb:
        base = alt or pos
        n23, np_ = book(base + nb, 3, "keep23"), book(base + nb, 3, "profit")
        s += (f". With the six delivered NinjaBot versions added to {'those' if alt else 'the delivered versions'}: {f(n23)} and {f(np_)}")
    miss = sorted({f"{sid} on {inst}" for sid, inst in b23["missing"]})
    return s + "." + (f" Not replayed yet: {', '.join(miss)}." if miss else "")


def copy(out, ch):
    """The ledgers the tables use, gzipped, and the replay's code; returns the number of ledgers copied."""
    d = f"{out}/evidence/capacity/worked"
    n = 0
    for rid in needed(ch):
        for T in HORIZONS:
            p = f"{LED}/ledger_{rid}_T{T}.json"
            if os.path.exists(p):
                os.makedirs(d, exist_ok=True)
                with open(p, "rb") as fi, gzip.GzipFile(f"{d}/ledger_{rid}_T{T}.json.gz", "wb", mtime=0) as fo:
                    shutil.copyfileobj(fi, fo)
                n += 1
    t = f"{out}/tools/worked"
    os.makedirs(t, exist_ok=True)
    for f in ("worked.py", "worked_data.py", "worked_metrics.py", "worked_replay.py", "ats_ledger.py", "run_ledgers.sh"):
        shutil.copy(f"{S}/opt/worked/{f}", t)
    shutil.copy(__file__, f"{out}/tools/")
    return n


if __name__ == "__main__":
    import build_ats
    ch = build_ats.choices()
    if "--needed" in sys.argv:
        print("\n".join(needed(ch)))
        sys.exit(0)
    t, absent = table(ch)
    print(t)
    print("absent:", absent)
    print(table(ch, pos=nb_positions(), first="NinjaBot strategy")[0])
    print(book_table(ch))
    print(tail(ch))
    print(short(ch))
