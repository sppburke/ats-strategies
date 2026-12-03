"""Assemble the ATS deliverable folder (the Optimized classes of the independent replicas, a README and evidence).

python3 assemble_ats.py <output dir> [--no-evidence] [--draft]

Writes: one Optimized class per strategy named in choices_ats.json (build_ats.write_classes), README.md (parts_ats/*.md
in name order, generated pieces where a part has '<<name>>'), evidence/ (studies, capacity documents, the trade lists of
the reference set-ups and of every candidate that was run with one-minute fills, the runs of the check against the
replica) and tools/. The text parts are written by hand; the tables and every sentence with a figure are generated
from the saved studies and result folders. Without --draft the build stops while a hand-written fact is still PENDING."""
import glob
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, S + "/opt/lib")
sys.path.insert(0, HERE)
import assemble_nb as A  # noqa: E402
import atsfinal          # noqa: E402
import atsrun            # noqa: E402
import build_ats         # noqa: E402
import mkreport          # noqa: E402

INSTR = build_ats.INSTR
REPLICAS = "/mnt/data/ats-strategies/independent-strategies"   # the folder the deliverable is placed in (as optimized/)


def strategies(ch):
    """The tags of the strategies in the choices file, in its order (forward-test rank, best first)."""
    return [k for k in ch if not k.startswith("_")]


def label(tag):
    return str(atsrun.entry(tag)["id"])


def final_runs(ch):
    """{(strategy id, instrument): run id of the delivered settings} (only runs that are usable)."""
    out = {}
    for t in strategies(ch):
        e = atsrun.entry(t)
        for i in INSTR:
            rid = atsfinal.run_id(e, ch[t]["chosen"], i)
            if mkreport.usable(rid):
                out[(label(t), i)] = rid
    return out


def alternative_runs(ch):
    """(final_runs with every capacity alternative in place of its strategy's default, [(label, alternative)] swapped)."""
    out, swapped = {}, []
    for t in strategies(ch):
        e = atsrun.entry(t)
        name = ch[t]["chosen"]
        if ch[t].get("cap_alt"):
            name = ch[t]["cap_alt"]
            swapped.append((label(t), name))
        for i in INSTR:
            rid = atsfinal.run_id(e, name, i)
            if mkreport.usable(rid):
                out[(label(t), i)] = rid
    return out, swapped


def alt_books(ch, labels, nb_runs, nb_names):
    """(headline bullet, block for "Carrying capacity") on the book with the capacity alternatives in place of their
    defaults; ("", "") when no strategy has one."""
    fa, swapped = alternative_runs(ch)
    if not swapped:
        return "", ""
    who = build_ats._join(f"{lab} (`{n}`)" for lab, n in swapped)
    own, both_store = {}, {}
    t_own = A.sized_book_md(fa, labels, instruments=("NQ", "ES"), store=own)
    both = dict(nb_runs)
    both.update(fa)
    t_both = A.sized_book_md(both, list(nb_names) + labels, instruments=("NQ", "ES"), store=both_store)

    def fig(d):
        if not d or not d.get("positions"):
            return "nothing, because no position has a participation-limit size of one contract or more"
        return (f"{A._musd(d['aum'])} ({d['share']:.1%} of the $50 million aim; net {mkreport._money(d['usd/day'])} a day) with {d['positions']} of the {d['of']} positions given a size above zero")
    head = (f"- **With the capacity alternative of {who} in place of {'its default' if len(swapped) == 1 else 'their defaults'}** (an alternative is not a class default; NQ and ES, "
            f"each version at the smaller of its participation-limit size and its most profitable size searched): {fig(own.get('strict'))}; with the six NinjaBot versions added, "
            f"{fig(both_store.get('strict'))}.")
    block = "\n".join([
        f"**With the capacity alternatives in place of their defaults.** A capacity alternative is a labeled candidate that is not a class default (\"Capacity alternatives\"). "
        f"Here {'it is' if len(swapped) == 1 else 'they are'} {who}. The tables above use the delivered settings only. The two below repeat the book on NQ and ES with each capacity "
        "alternative in place of its strategy's default: first the strategies of this folder, then the same with the six delivered NinjaBot versions added. The sizing rules, the "
        "pricing and the conversion to capital are those of the tables above.", "", t_own, "", t_both])
    return head, block


def reference_runs(ch):
    out = {}
    for t in strategies(ch):
        e = atsrun.entry(t)
        for i in INSTR:
            rid = atsfinal.run_id(e, "reference", i)
            if mkreport.usable(rid):
                out[(label(t), i)] = rid
    return out


def summary_md(ch):
    unpriced = []
    L = ["| Strategy | Delivered settings | Instr. | Reference set-up: Sharpe, net $/day | Delivered: Sharpe, net $/day | Delivered since 2024: Sharpe, $/day | Max drawdown | Contracts with the most net profit among the sizes searched (model) | Contracts within the participation limit (model) |",
         "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    for t in strategies(ch):
        e = atsrun.entry(t)
        name = ch[t]["chosen"]
        for i in INSTR:
            v, c = atsfinal.run_id(e, "reference", i), atsfinal.run_id(e, name, i)
            ev = mkreport.evaluate(v)["sel"] if mkreport.usable(v) else None
            ec = mkreport.evaluate(c)["sel"] if mkreport.usable(c) else None
            cell = lambda x: "not run" if x is None else f"{mkreport._num(x['sharpe'])}, {mkreport._money(x['usd/day'])}"   # noqa: E731
            rec = "not run" if ec is None else f"{mkreport._num(ec['recent_sharpe'])}, {mkreport._money(ec['recent_usd/day'])}"
            dd = "" if ec is None else mkreport._money(ec["maxdd"])
            n = lim = ""
            nv, nc = mkreport.none_priced(v), mkreport.none_priced(c)     # runs none of whose trades the cost model could price
            cv = f"n/a (0 of {nv} trades priced)" if nv else cell(ev)
            cc = f"n/a (0 of {nc} trades priced)" if nc else cell(ec)
            if nc:
                rec = dd = n = lim = "n/a"
            elif ec is not None:
                d = A.cap1(c)
                n = f"{d['N_profit']} ({mkreport._money(d['usd/day at N_profit'])}/day)"
                lim = str(A._n(d["N participation"]))
            if nv or nc:
                why = sorted({w for r, k in ((v, nv), (c, nc)) if k for w in A._unpriced(r)["reasons"]})
                unpriced.append(f"{e['id']} on {i} (" + build_ats._join(([f"the reference set-up's {nv} trade{'s' if nv != 1 else ''}"] if nv else [])
                                                                      + ([f"the delivered version's {nc}"] if nc else []))
                                + (", filled " + build_ats._join(A.WHY.get(w, w) for w in why) if why else "") + ")")
            what = "the reference set-up (no candidate beat it)" if name == "reference" else f"optimized (`{name}`)"
            L.append(f"| {e['id']} | {what} | {i} | {cv} | {cc} | {rec} | {dd} | {n} | {lim} |")
    if unpriced:
        L += ["", "\"n/a\" marks a run none of whose trades the cost model could price (\"Trades the model cannot price\"). Such a run has no figures, which is not a "
                  "result of zero: " + build_ats._join(unpriced) + "."]
    return "\n".join(L)


def capacity_md(ch):
    rows = []
    for t in strategies(ch):
        e = atsrun.entry(t)
        rows += [(str(e["id"]), i, atsfinal.run_id(e, ch[t]["chosen"], i)) for i in INSTR]
    return mkreport.capacity_md(rows, what="Strategy")


def exits_md(rows, least=0.005):
    """rows: [(label, instrument, 'reference'|'delivered', run id)]. For each run: the Analyzer's trades, the share of
    them by the name of the order that closed them (the strategy's own signal names and NinjaTrader's names, as the
    trade list has them; names below `least` of the trades are added up as 'other') and the median time in a trade."""
    import pandas as pd
    import sel
    L = ["| Strategy | Instr. | Settings | Trades (Analyzer) | Trades by the name of the order that closed them | Median minutes in a trade |", "|---|---|---|---:|---|---:|"]
    for lab, inst, kind, rid in rows:
        if not rid or not mkreport.usable(rid):
            continue
        t = sel.read_trades(rid)
        tot = len(t)
        if not tot:
            L.append(f"| {lab} | {inst} | {kind} | 0 | | |")
            continue
        ex = t["exit_name"].value_counts()
        shown = [(k, v) for k, v in ex.items() if v / tot >= least]
        rest = tot - sum(v for _, v in shown)
        cells = [f"\"{k}\" {v / tot:.0%}" for k, v in shown] + ([f"other {rest / tot:.0%}"] if rest else [])
        hold = (pd.to_datetime(t["t_out"]) - pd.to_datetime(t["t_in"])).dt.total_seconds() / 60
        name = f"**{kind}**" if kind == "delivered" else kind
        L.append(f"| {lab} | {inst} | {name} | {tot:,} | {', '.join(cells)} | {float(hold.median()):,.0f} |")
    return "\n".join(L)


def needs_md(ch):
    """One sentence: the indicator files the classes of this folder need and where each is (checked on disk)."""
    by_file = {}
    for t in strategies(ch):
        e = atsrun.entry(t)
        for f in e.get("extra_files", []):
            by_file.setdefault(os.path.basename(f), {"path": f, "cls": []})["cls"].append(f"`{e['cls']}`")
    if not by_file:
        return "No class in this folder needs a file beyond itself."
    parts = []
    for name, d in sorted(by_file.items()):
        if os.path.exists(f"{REPLICAS}/{name}"):
            where = "it is in the folder above this one"
        elif "/downloads/" in d["path"]:
            where = "it is the author's file, in the archive at `" + d["path"].split("/ats-strategies/", 1)[-1] + "`"
        else:
            raise ValueError(f"{name}: no place to name for it")
        parts.append(f"{build_ats._join(d['cls'])} need{'s' if len(d['cls']) == 1 else ''} `{name}` ({where})")
    return "Indicator files to compile with a class: " + "; ".join(parts) + ". Every other class in this folder needs nothing beyond its own file."


def parity_record(ch):
    """{strategy id: the comparison of the Optimized class at the reference set-up with the replica on NQ}."""
    out = {}
    for t in strategies(ch):
        e = atsrun.entry(t)
        a, b = atsrun.parity_ids(e, "NQ")
        same, na, nb = atsrun.parity.compare(a, b, quiet=True)
        out[str(e["id"])] = {"replica_class": e["replica_cls"], "replica_run": a, "class": e["cls"], "class_run": b,
                             "trade_lists_identical": same, "trades_replica": na, "trades_class": nb}
    return out


REVIEW_FILES = {"ats_159": "ATS_159_review", "ats_210A": "ATS_210A_review_and_159_recheck", "alpha_notes": "ATS_entry_rules_check"}


def reviews():
    """[(review folder, last line of its report)] for the reviews of this folder's text that have a report."""
    out = []
    for name in REVIEW_FILES:
        p = f"{S}/opt/review/{name}/_final.md"
        if os.path.exists(p) and os.path.getsize(p) > 0:
            out.append((name, open(p).read().strip().split("\n")[-1]))
    return out


def reviews_md():
    """What the decisions list says about the reviews that have a report; the hand-written outcome of each comes from review_notes.json."""
    p = f"{HERE}/review_notes.json"
    notes = json.load(open(p)) if os.path.exists(p) else {}
    parts = [notes[name] for name, _ in reviews() if name in notes]
    waiting = [REVIEW_FILES[name] for name, _ in reviews() if name not in notes]
    t = " ".join(parts)
    if waiting:
        t += (" A further report had arrived when this document was built and had not been acted on yet: " + build_ats._join(f"`evidence/reviews/{w}.md`" for w in waiting) + ".")
    return t.strip()


def copy_evidence(out, ch):
    """Returns (runs of the reference set-ups and delivered settings, runs of the other candidates) copied."""
    ev = f"{out}/evidence"
    for sub in ("studies", "capacity", "runs", "verification"):
        os.makedirs(f"{ev}/{sub}", exist_ok=True)
    for name, _ in reviews():                      # the independent readers' reports and what they were asked
        os.makedirs(f"{ev}/reviews", exist_ok=True)
        shutil.copy(f"{S}/opt/review/{name}/_final.md", f"{ev}/reviews/{REVIEW_FILES[name]}.md")
        shutil.copy(f"{S}/opt/review/{name}/prompt.md", f"{ev}/reviews/{REVIEW_FILES[name]}_request.md")
    for t in strategies(ch):
        for p in glob.glob(f"{S}/opt/reports/ATS_{t}_*.txt") + glob.glob(f"{S}/opt/reports/ATS_{t}_*.json"):
            if "_before_" not in os.path.basename(p):
                shutil.copy(p, f"{ev}/studies/")
        p = f"{S}/opt/ats/{t}_s2_design.md"   # the note written before a second grid's runs
        if os.path.exists(p):
            shutil.copy(p, f"{ev}/studies/ATS_{t}_s2_design.md")
        for name in ("s2_corrections.md", "s1_last_trade.json", "start_design.md", "halt_design.md", "halt_result.md"):      # what was written after a note, and the count a section quotes
            p = f"{S}/opt/ats/{t}_{name}"
            if os.path.exists(p):
                shutil.copy(p, f"{ev}/studies/ATS_{t}_{name}")
        p = f"{atsfinal.OUT}/ATS_{t}_candidates.json"
        if os.path.exists(p):
            shutil.copy(p, f"{ev}/studies/")
    for p in glob.glob(f"{S}/opt/capacity/*.md") + [f"{S}/opt/capacity/capacity_params.json"]:
        if not os.path.basename(p).startswith("_"):
            shutil.copy(p, f"{ev}/capacity/")
    if os.path.exists(f"{S}/opt/worked/REPORT.md"):
        shutil.copy(f"{S}/opt/worked/REPORT.md", f"{ev}/capacity/WORKED_ORDERS_REPORT.md")
    json.dump(parity_record(ch), open(f"{ev}/verification/replica_parity.json", "w"), indent=1)
    for t in strategies(ch):       # the two runs behind each strategy's "check against the replica"
        for rid in atsrun.parity_ids(atsrun.entry(t), "NQ"):
            if mkreport.usable(rid):
                A.copy_run(rid, f"{ev}/verification")
    for p in glob.glob(f"{HERE}/verification_ats/*.txt") + glob.glob(f"{HERE}/verification_ats/*.json"):
        shutil.copy(p, f"{ev}/verification/")
    import probes_ats
    for t in strategies(ch):       # test runs that are not candidates (159: the runs behind "Why it stops trading in the back-test")
        for rid in probes_ats.runs(t):
            A.copy_run(rid, f"{ev}/runs")
    n = extra = 0
    priced = []
    for t in strategies(ch):
        e = atsrun.entry(t)
        main = {"reference", ch[t]["chosen"]}
        for name in ["reference"] + [c for c in atsfinal.load(e) if c != "reference"]:
            for i in INSTR:
                rid = atsfinal.run_id(e, name, i)
                if not mkreport.usable(rid):
                    continue
                A.copy_run(rid, f"{ev}/runs")
                if name in main:
                    n += 1
                    priced.append(rid)
                else:
                    extra += 1
    open(f"{out}/{A.LEDGER}", "w").write(A.unpriced_ledger(priced))
    return n, extra


STAMPS = ("03:01", "08:31", "09:01", "10:01", "12:01", "14:01", "15:00", "15:01", "15:16", "16:00", "18:01")
VOL_FROM = "2024-01-01"


def minute_volume():
    """{instrument: {stamp: median volume of the one-minute bars with that end stamp since VOL_FROM}, "_to": last day}.
    Cached beside the studies; recomputed when the stamps or the first day change (delete the cache after new bars)."""
    import bars
    import pandas as pd
    cache = f"{S}/opt/final/cache/minute_volume.json"
    if os.path.exists(cache):
        d = json.load(open(cache))
        if d.get("_stamps") == list(STAMPS) and d.get("_from") == VOL_FROM:
            return d
    out = {"_stamps": list(STAMPS), "_from": VOL_FROM}
    last = []
    for root in INSTR:
        b = bars.load(root)
        t = pd.to_datetime(b["time"])
        keep = t >= VOL_FROM
        v = pd.Series(b["volume"].to_numpy(float)[keep.to_numpy()], index=t[keep].dt.strftime("%H:%M").to_numpy())
        g = v.groupby(level=0)
        med, cnt = g.median(), g.size()
        out[root] = {s: float(med[s]) for s in STAMPS if s in med.index}
        out[root + "_bars"] = {s: int(cnt[s]) for s in STAMPS if s in cnt.index}
        last.append(str(t.max().date()))
    out["_to"] = max(last)
    os.makedirs(os.path.dirname(cache), exist_ok=True)
    json.dump(out, open(cache, "w"), indent=1)
    return out


def _pct(x):
    return f"{100 * x:.2f}".rstrip("0").rstrip(".") + "%"


def minute_volume_md():
    d = minute_volume()
    P = json.load(open(f"{S}/opt/capacity/capacity_params.json"))
    caps = {r: P["instruments"][r]["base"]["instant_cap"] for r in INSTR}
    L = ["| Minute ending (Central) | " + " | ".join(f"{r}: median volume" for r in INSTR) + " | "
         + " | ".join(f"{r}: {_pct(caps[r])} of it" for r in ("NQ", "ES")) + " |",
         "|---|" + "---:|" * (len(INSTR) + 2)]
    for s in d["_stamps"]:
        L.append(f"| {s} | " + " | ".join(f"{d[r][s]:,.0f}" if s in d[r] else "" for r in INSTR) + " | "
                 + " | ".join(f"{d[r][s] * caps[r]:,.1f}" if s in d[r] else "" for r in ("NQ", "ES")) + " |")
    n = [d[r + "_bars"][s] for r in INSTR for s in d["_stamps"] if s in d[r + "_bars"]]
    note = (f"One-minute bars from {d['_from']} to {d['_to']} ({min(n):,} to {max(n):,} bars per cell); a bar's stamp is the end of its minute. "
            "The last two columns apply the base parameters' share for an order sent at once to the median. The model's own limit rests on its "
            "forecast of the minute's volume and on the micro's book as well, so it differs from day to day.")

    def r(root, a, b):
        return d[root][a] / d[root][b]

    def c(root, s):
        return f"{d[root][s] * caps[root]:,.1f}" if d[root][s] * caps[root] < 10 else f"{d[root][s] * caps[root]:,.0f}"

    text = (f"  The last minute of the cash session (ending 15:00) trades about {r('NQ', '15:00', '16:00'):.0f} times the volume of the last minute of the "
            f"futures session (ending 16:00) on NQ and about {r('ES', '15:00', '16:00'):.0f} times on ES. The minute after it, where an order sent at the close "
            f"of a bar ending 15:00 is filled, trades about {r('NQ', '15:01', '16:00'):.0f} and {r('ES', '15:01', '16:00'):.0f} times that volume. At the "
            f"medians, the share for an order sent at once comes to {c('NQ', '16:00')} NQ contracts or {c('ES', '16:00')} ES contracts in the minute ending "
            f"16:00, and to {c('NQ', '15:01')} or {c('ES', '15:01')} in the minute ending 15:01. A version whose day ends with NinjaTrader's exit at the "
            "session close therefore has that exit flagged at one contract or a few, and a version that closes at the end of the cash session has that many "
            "times the room. That is why 115's capacity alternative ends its window at 15:00.")
    return "\n".join(L) + "\n\n  " + note + "\n\n" + text


def session_close_md(ch):
    """What the classes of this folder set for NinjaTrader's exit at the session close, read from their sources."""
    import re
    import atsrun
    on, secs = [], {}
    for i in ch:
        if i.startswith("_"):
            continue
        e = atsrun.entry(i)
        t = open(atsrun.src(e), encoding="utf-8-sig").read()
        m = re.findall(r"IsExitOnSessionCloseStrategy\s*=\s*(true|false)\s*;", t)
        s = re.findall(r"ExitOnSessionCloseSeconds\s*=\s*(\d+)\s*;", t)
        if len(m) != 1 or len(s) != 1:
            raise SystemExit(f"{e['cls']}: expected one assignment of each session-close property, found {len(m)} and {len(s)}")
        if m[0] == "true":
            on.append(e["id"])
            secs.setdefault(int(s[0]), []).append(e["id"])
    n = sum(1 for i in ch if not i.startswith("_"))
    if not on:
        return "No class of this folder uses that exit."
    who = ("Every class of this folder has that exit on" if len(on) == n else
           f"{len(on)} of the {n} classes of this folder have that exit on ({', '.join(on)})")
    common = max(secs, key=lambda k: len(secs[k]))
    rest = "; ".join(f"{k} in {', '.join(v)}" for k, v in sorted(secs.items()) if k != common)
    return f"{who} and sets the property to {common} seconds" + (f" ({rest})" if rest else "") + "."


WORKED = f"{S}/opt/worked/ats115"


def worked_files(ch):
    """[(label, candidate, instrument, path)] of the whole-history replays of 115's delivered version and capacity
    alternative that exist."""
    c = ch.get("115") or {}
    out = []
    for label, name in (("Delivered", c.get("chosen")), ("Capacity alternative", c.get("cap_alt"))):
        for i in ("NQ", "ES"):
            p = f"{WORKED}/frontier_afin1_115_{name}_{i}_whole.json"
            if name and name != "reference" and os.path.exists(p):
                out.append((f"{label} (`{name}`)", name, i, p))
    return out


def worked_115_md(ch, sizes=(1, 5, 10, 20), horizons=("1", "3")):
    """The replay table and the sentences that depend on its numbers; "" when no replay file is there."""
    files = worked_files(ch)
    if not files:
        return ""
    L = ["| Version | Instr. | Worked over | " + " | ".join(f"{n} contract{'s' if n > 1 else ''}" for n in sizes) + " |", "|---|---|---|" + "---:|" * len(sizes)]
    left, one, spans = set(), [], set()
    for label, name, inst, p in files:
        sc = json.load(open(p))["scenarios"]["sel"]
        if sc.get("adverse") or sc.get("cap_scale") != 1 or sc.get("delay_scale") != 1:
            raise ValueError(f"{p}: not a replay with the main parameters")
        sm = sc["sample"]
        left.add((inst, name, sm["excluded_trades"], len(sm["excluded_dates"]), sm["excluded_dates"][0], sm["excluded_dates"][-1]))
        spans.add((sm["heldout_first"], sm["last_session"]))
        for T in horizons:
            rows = {r["n"]: r for r in sc["horizons"][T]["rows"]}
            cells = []
            for n in sizes:
                r = rows[n]
                net, sh = r.get("full_supported_net_usd_day"), r.get("full_supported_sharpe")
                ex = r.get("executed_exit_orders") or 0
                late = f"{r['full_deadline_misses'] / ex:.1%} late" if ex else "n/a"
                cells.append("not priced" if net is None or net != net else f"{mkreport._money(net)} ({mkreport._num(sh)}); {late}")
            L.append(f"| {label} | {inst} | {T} minute{'s' if T != '1' else ''} | " + " | ".join(cells) + " |")
            if T == horizons[0]:
                r = rows[1]
                one.append(f"{label.split(' (')[0].lower()} on {inst} {r['full_deadline_misses']:,} of {r['executed_exit_orders']:,}")
    if len(spans) != 1:
        raise ValueError(f"the replays cover different dates: {spans}")
    a, b = next(iter(spans))
    ex = sorted(left)
    days = {(d, f, l) for _, _, _, d, f, l in ex}
    if len(days) != 1:
        raise ValueError(f"the replays leave out different sessions: {days}")
    d, f, l = next(iter(days))
    tr = sorted(n for _, _, n, _, _, _ in ex)
    tail = (f"The replays cover {a} to {b} and leave out the trades of the first {d} sessions ({f} to {l}; {tr[0]} to {tr[-1]} trades per list), for which the replay's volume "
            f"forecast has no history. Late exits at one contract worked over {horizons[0]} minute{'s' if horizons[0] != '1' else ''}: " + "; ".join(one) + ".")
    return "\n".join(L) + "\n\n" + tail


def copy_worked(out, ch):
    files = worked_files(ch)
    if files:
        os.makedirs(f"{out}/evidence/capacity/worked_115", exist_ok=True)
        for _, _, _, p in files:
            shutil.copy(p, f"{out}/evidence/capacity/worked_115/")
    return len(files)


def copy_tools(out):
    t = f"{out}/tools"
    os.makedirs(f"{t}/lib", exist_ok=True)
    for p in glob.glob(f"{S}/opt/lib/*.py") + [f"{atsrun.A}/ats_opt.py", f"{atsrun.A}/ats_grids.py"]:
        if os.path.exists(p):
            shutil.copy(p, f"{t}/lib/")
    for p in ("build_ats.py", "assemble_ats.py", "decide_ats.py", "assemble_nb.py", "build_nb.py", "choices_nb.json",
              "verify_ats.py", "status_ats.py", "compile_ats.sh", "install_ats.sh", "probes_ats.py", "ftcheck.py", "catalogue_ats.py", "catalogue_orig.py", "catalogue_common.py"):
        shutil.copy(f"{HERE}/{p}", t)
    shutil.copy(os.environ.get("ATS_CHOICES") or f"{HERE}/choices_ats.json", f"{t}/choices_ats.json")   # the decisions this build was made from
    if os.path.exists(f"{S}/opt/catalogue/ats_desc_checked.json"):   # the checked descriptions catalogue_ats.py prints
        shutil.copy(f"{S}/opt/catalogue/ats_desc_checked.json", f"{t}/catalogue_descriptions_ats.json")
    for p in ("ats_step.py", "ats_later.py", "ats_autopilot.sh", "ats_autopilot2.sh", "ats_s2.py", "ats_s2_wait.sh"):   # the unattended pipeline (which candidates were queued, and when)
        shutil.copy2(f"{S}/opt/{p}", t)
    if os.path.exists(f"{S}/opt/ats/sim210.py"):       # the rough off-box replay 210A's second-grid note quotes
        shutil.copy2(f"{S}/opt/ats/sim210.py", t)
    if os.path.exists(f"{HERE}/decide_ats.py.before_review1"):
        shutil.copy2(f"{HERE}/decide_ats.py.before_review1", f"{t}/decide_ats_as_first_applied.py")
    os.makedirs(f"{t}/box", exist_ok=True)
    for p in glob.glob(f"{S}/opt/win/*.py"):
        text = re.sub(r"\(runs in \w+'s desktop session\)", "(runs in the test account's desktop session)", open(p).read())   # no account name in the copy
        open(f"{t}/box/{os.path.basename(p)}", "w").write(text)
    for p in ("csc_check73.ps1", "check_clear.ps1", "hash_ats_optimized.ps1"):     # what compile_ats.sh runs on the test machine
        shutil.copy(f"{S}/opt/ps/{p}", f"{t}/box/")
    os.makedirs(f"{t}/parts_ats", exist_ok=True)
    for p in glob.glob(f"{HERE}/parts_ats/*.md"):
        shutil.copy(p, f"{t}/parts_ats/")
    os.makedirs(f"{t}/class_sources", exist_ok=True)
    for tag in strategies(build_ats.choices()):     # the generated classes before the chosen defaults were written in
        shutil.copy(atsrun.src(atsrun.entry(tag)), f"{t}/class_sources/")


def copy_outside(out):
    """The replicas studied outside the Strategy Analyzer (121A, B, C and 132): class files in tick-and-replay/, designs, results and simulators as evidence (2026-12-01)."""
    import shutil
    n = 0
    d = f"{out}/tick-and-replay"; os.makedirs(d, exist_ok=True)
    for f in [f"{S}/opt/tick/ports/g121/cs/Strategy121{c}Optimized.cs" for c in "ABC"] + [f"{S}/opt/k132/study/Strategy132Optimized.cs"]:
        shutil.copy(f, d); n += 1
    g, k = f"{S}/opt/tick/ports/g121", f"{S}/opt/k132"
    for name, files in (("strategy-121", [f"{g}/{x}" for x in ("design_121.md", "result_Strategy121A.json", "result_Strategy121B.json", "result_Strategy121C.json", "sets_121A.csv.gz", "sets_121B.csv.gz", "sets_121C.csv.gz", "calibration_121.json",
                                                               "port_121.py", "bars_121.py", "fills_121.py", "grid_121.py", "check_121.py", "calibrate_121.py")] + [f"{S}/opt/tick/micro_121.json"]),
                        ("strategy-132", [f"{k}/study/{x}" for x in ("DESIGN.md", "result_132_design.json", "sets_132_design.csv.gz", "study132_design.py", "result_132.json", "sets_132.csv.gz", "quality.json", "study132.py", "sim132.py", "quality.py", "AtsReplayReduce.cs")] + [f"{k}/nrd/nrd.py", f"{k}/nrd/cs/NrdReduce.cs"])):
        e = f"{out}/evidence/{name}"; os.makedirs(e, exist_ok=True)
        for f in files:
            if os.path.exists(f):
                shutil.copy(f, e); n += 1
            else:
                print("missing evidence", f)
    for root, _, fs in os.walk(f"{out}/evidence"):                # no paths of this machine in the copied scripts
        if os.path.basename(root) in ("strategy-121", "strategy-132"):
            for f in fs:
                if f.endswith((".py", ".md", ".json", ".cs")):
                    q = f"{root}/{f}"; x = open(q, encoding="utf-8").read(); y = x.replace(S, "<study folder>")
                    if x != y:
                        open(q, "w", encoding="utf-8").write(y)
    return n


def combined_md(kept):
    """The opening bullet on the NinjaBot and ATS versions as one book (kept: the rows sized_book_md stored)."""
    st, lim, k67, pro = (kept.get(k) for k in ("strict", "limit", "keep67", "profit"))
    if not lim or not lim.get("days"):
        return ""

    def fig(d):
        return f"{A._musd(d['aum'])} ({d['share']:.1%} of the $50 million aim; net {mkreport._money(d['usd/day'])} a day)"
    t = (f"- **With the six delivered NinjaBot versions added** ({' and '.join(lim['instruments'])}, {lim['days']:,} session days from {lim['from']}; the same measure, capital at 0.5% "
         "daily volatility): ")
    if st and st.get("positions"):
        t += f"**{fig(st)}** with each version at its participation-limit size, which is one contract or more for {st['positions']} of the {st['of']} positions; "
    else:
        t += "nothing with each version held to the model's participation limit, because no position has a limit size of one contract or more; "
    if lim.get("floored"):
        t += f"{fig(lim)} when the {len(lim['floored'])} others that have a profitable size trade one contract although their limit size is zero; "
    t += (f"{fig(k67)} at the sizes that keep two thirds of each version's one-contract Sharpe ratio; and {fig(pro)} at the sizes with the most net profit among those searched. "
          "The last two put orders above the participation limit, where the impact formula has no support.")
    return t


def gross_cost_210A_md():
    """'a trade makes $8.46 on NQ and $2.04 on ES before costs and is charged $17.56 and $22.01': the first grid's choice of
    210A on one-minute fills, over the trades the cost model prices (ticks of the evaluation times the tick's value)."""
    e = atsrun.entry("210A")
    out = {}
    for inst, tick_value in (("NQ", 5.0), ("ES", 12.5)):
        rid = atsfinal.run_id(e, "s1", inst)
        if not mkreport.usable(rid):
            return "a trade makes less before costs than the cost model charges for it"
        v = mkreport.evaluate(rid)["sel"]
        out[inst] = (v["gross/trade"] * tick_value, v["cost/trade"] * tick_value)
    return (f"over the trades of `s1` that the cost model prices, a trade makes ${out['NQ'][0]:.2f} on NQ and ${out['ES'][0]:.2f} on ES before costs and is charged "
            f"${out['NQ'][1]:.2f} and ${out['ES'][1]:.2f}")


def second_grid_pieces(ch):
    """The sentences that name the strategies with a second grid, from the notes that exist for strategies in this folder."""
    done = [k for k in ch if not k.startswith("_")]
    have = [k for k in done if os.path.exists(f"{S}/opt/ats/{atsrun.tag(atsrun.entry(k))}_s2_design.md")]
    names = [atsrun.entry(k)["id"] for k in have]
    words = {1: "One strategy has", 2: "Two strategies have", 3: "Three strategies have", 4: "Four strategies have", 5: "Five strategies have"}
    refs = [f'{n} ("The second grid of {n}"' + (" below)" if i == 0 else ")") for i, n in enumerate(names)]
    out = {"gross_cost_210A": gross_cost_210A_md(), "second_grid_list": (f"{words.get(len(names), str(len(names)) + ' strategies have')} a second grid, each with the candidates `s2` and `s2c`: {build_ats._join(refs)}."
                                if names else "No strategy in this folder has a second grid."),
           "second_grid_names": build_ats._join(names) if names else "none so far",
           "second_grid_210B": "", "second_grid_210B_decision": ""}
    in_cmp = [atsrun.entry(k)["id"] for k in have if any(n.startswith("s2") for n in ch[k].get("scores", {}))]
    not_in = [n for n in names if n not in in_cmp]
    if names:
        out["second_grid_list"] += (" In this build the second grid's candidates are in the final comparison for " + build_ats._join(in_cmp)
                                    if in_cmp else " In this build no second grid's candidates are in the final comparison yet")
        out["second_grid_list"] += (f"; for {build_ats._join(not_in)} they had not reached it when this document was built, and `s2` and `s2c` are planned candidates there."
                                    if in_cmp and not_in else ".")
    own = [n for n in names if n != "210B"]
    ex = ""
    if own:
        ex = (f"The exception is {own[0]}'s second grid, which was laid out after its first results had been seen." if len(own) == 1 else
              f"Among the strategies decided so far, the exceptions are the second grids of {build_ats._join(own)}, each laid out after its strategy's first results had been seen.")
    if "210B" in names:
        ex += " 210B's second grid was laid out before its own first grid ran, with 210A's first results in view."
    out["second_grid_exception"] = ex.strip()
    p = f"{S}/opt/ats/159_s1_last_trade.json"
    if os.path.exists(p):
        d = json.load(open(p))
        e19 = {i: sum(v for k, v in d[i]["last_year"].items() if int(k) <= 2019) for i in ("NQ", "ES")}
        out["first_grid_159"] = (f"Most sets of 159's first grid stop trading years before the end of the history: in the optimizer's runs, {e19['NQ']:,} of its "
                                 f"{d['NQ']['sets']:,} sets on NQ and {e19['ES']:,} on ES make their last trade in 2019, and {d['NQ']['with_trade_2024_26']:,} on NQ and "
                                 f"{d['ES']['with_trade_2024_26']:,} on ES have a trade in 2024-2026 (`evidence/studies/ATS_159_s1_last_trade.json`).")
    else:
        out["first_grid_159"] = "The versions taken from 159's first grid stop trading years before the end of the history."
    if "210B" in names:
        out["second_grid_210B"] = ("\n\n**The second grid of 210B.** 210B's class is 210A's with three additions (a cap on a pyramided position, a switch that reverses the signal, "
            "a filter by weekday and hour), and its reference set-up leaves all three off, so its rule is 210A's with a stop of 1.5 and a target of 6 times ATR in place of 1 "
            "and 4. Its first grid was laid out on one-minute bars only. The same five longer bar periods were laid out for it on 2026-11-29 at 07:00 Central, before any "
            "optimizer run of 210B, because of what 210A's first grid had shown; 210B's section quotes the note. `s2` and `s2c` are defined as for 210A, the grid has 1,620 sets "
            "per instrument, and its own first grid of 324 sets and the fourteen replays count as earlier trials. 210A's grids are not counted in 210B's figures although they "
            "test the same rule: the two strategies are one bet, not two.")
        out["second_grid_210B_decision"] = (" 210B is the same rule with a wider stop and target, so the longer bar periods were laid out for it too, before any optimizer "
            "run of it (\"The second grid of 210B\").")
    return out


def s2_159_time_md():
    """How much of the test machine's time 159's second grid and test runs took, from the runs' own records."""
    import datetime as dt
    import probes_ats
    grid = [i for r in ("NQ", "ES") if os.path.exists(f"{atsrun.OUT}/159_{r}_s2.json") for ids in atsrun.spec_ids(atsrun.entry("159"), r, "s2").values() for i in ids]
    probes = sorted(set(probes_ats.probe_ids("159")))
    secs, done = 0.0, 0
    for i, folder in [(i, "opt/runs") for i in grid] + [(i, "results") for i in probes]:
        p = f"{S}/{folder}/{i}/meta.json"
        m = json.load(open(p)) if os.path.exists(p) else {}
        if m.get("started") and m.get("finished"):
            f = lambda s: dt.datetime.strptime(s[:19], "%Y-%m-%d %H:%M:%S")
            secs += (f(m["finished"]) - f(m["started"])).total_seconds()
            done += 1
    total = len(grid) + len(probes)
    if done == total:
        return (f"By the runs' own start and finish records they took {secs / 60:.0f} minutes of the test machine's time together ({len(grid)} optimizer runs and "
                f"{len(probes)} test runs).")
    return (f"When this document was built, its builder found start and finish records for {done} of those {total} runs ({len(grid)} optimizer runs and "
            f"{len(probes)} test runs), {secs / 60:.0f} minutes of run time between them.")


def readme(out, ch):
    order = strategies(ch)
    labels = [label(t) for t in order]
    fr, ref = final_runs(ch), reference_runs(ch)
    ex_rows = [(lab, i, kind, r) for lab in labels for i in ("NQ", "ES")
               for kind, r in (("reference", ref.get((lab, i))), ("delivered", fr.get((lab, i)))) if not (kind == "delivered" and r == ref.get((lab, i)))]
    all4, same = {}, {}
    pieces = {"summary": summary_md(ch), "capacity_table": capacity_md(ch), "needs": needs_md(ch),
              "book": A.book_md(fr, labels, what="strategies"), "sized_book": A.sized_book_md(fr, labels, instruments=("NQ", "ES")),
              "sized_book_all": A.sized_book_md(fr, labels, store=all4), "headline_numbers": "",
              "half_impact": A.half_impact_md(list(fr.values())), "edge_table": A.edge_md(fr, labels, what="Strategy"),
              "nprofit_range": A.nprofit_range_md(fr), "liquidity": A.liquidity_md(fr, labels, what="Strategy"), "binding": A.binding_md(fr),
              "unsupported": A.unsupported_md(list(fr.values()) + list(ref.values())), "exits": exits_md(ex_rows)}
    pieces["sized_book_same_days"] = A.sized_book_md(fr, labels, instruments=("NQ", "ES"), store=same, days={k: v["index"] for k, v in all4.items() if "index" in v})
    pieces["target_reach"] = A.target_reach_md([A._SIZED, all4, same])
    pieces["over_target"] = A.over_target_md(fr)
    pieces["headline_numbers"] = A.headline_md(ch, what="strategies", labels=labels, fr=fr, base="the reference set-ups",
                                               vendor_run=lambda s, i: atsfinal.run_id(atsrun.entry(s), "reference", i))
    # the delivered NinjaBot versions and the delivered ATS versions as one book
    import build_nb
    both = dict(A.final_runs(build_nb.choices()))
    both.update(fr)
    names = list(A.BOTS) + labels
    kept, kept_all, kept_same = {}, {}, {}
    pieces["combined_book"] = A.sized_book_md(both, names, instruments=("NQ", "ES"), store=kept)
    pieces["combined_book_all"] = A.sized_book_md(both, names, store=kept_all)
    pieces["combined_book_same_days"] = A.sized_book_md(both, names, instruments=("NQ", "ES"), store=kept_same,
                                                        days={k: v["index"] for k, v in kept_all.items() if "index" in v})
    pieces["combined_target_reach"] = A.target_reach_md([kept, kept_all, kept_same])
    extra = combined_md(kept)
    if extra:
        pieces["headline_numbers"] += ("\n" if pieces["headline_numbers"] else "") + extra
    alt_head, pieces["alt_books"] = alt_books(ch, labels, A.final_runs(build_nb.choices()), A.BOTS)
    if alt_head:
        pieces["headline_numbers"] += ("\n" if pieces["headline_numbers"] else "") + alt_head
    tag_of = dict(zip(labels, order))
    pieces.update(A.exit_tokens([(tag_of[lab], i, kind, r) for lab, i, kind, r in ex_rows], cols=()))
    pieces.update(A.result_tokens({(tag_of[lab], i, k): r for src, k in ((ref, "v"), (fr, "d")) for (lab, i), r in src.items()}))
    pieces["worked_115"] = worked_115_md(ch)
    pieces["minute_volume"] = minute_volume_md()
    pieces["session_close"] = session_close_md(ch)
    pieces["s2_159_time"] = s2_159_time_md()
    import ftcheck
    pieces["forward"] = ftcheck.table_md(order)      # each reference set-up over the days of the author's forward test
    pieces["reviews"] = reviews_md()
    pieces.update(second_grid_pieces(ch))
    import atsworked
    wt, absent = atsworked.table(ch)
    pieces["worked_table"] = wt + ("\n\n  Not replayed when this document was built: " + ", ".join(absent) + "." if absent else "")
    pieces["worked_tail"] = atsworked.tail(ch)
    pieces["worked_table_nb"] = atsworked.table(ch, pos=atsworked.nb_positions(), first="NinjaBot strategy")[0]
    pieces["worked_book"] = atsworked.book_table(ch)
    pieces["worked_note"] = atsworked.sharpe_note(ch)
    ws = atsworked.short(ch)
    if ws:
        pieces["headline_numbers"] += ("\n" if pieces["headline_numbers"] else "") + "- " + ws
    pieces.update(ch.get("_facts", {}))
    # a position is counted when its size is above zero over the back-test, also after its strategy's last trade
    pieces = {k: v.replace(" positions trading", " positions given a size above zero") if isinstance(v, str) else v for k, v in pieces.items()}
    return A.build_readme(out, pieces, f"{HERE}/parts_ats", f"{out}/_sections_ats.md")


if __name__ == "__main__":
    out = sys.argv[1]
    ch = build_ats.choices()
    sp = os.environ.get("ATS_STATUS")       # the status paragraph written by status_ats.py from the verification records
    if sp:
        ch.setdefault("_facts", {})["status"] = open(sp).read().strip()
    pending = [k for k, v in ch.get("_facts", {}).items() if "PENDING" in v]
    if pending and "--draft" not in sys.argv:
        raise SystemExit(f"facts still pending: {pending} (pass --draft to build anyway)")
    rep = build_ats.write_classes(out)
    body = "\n\n".join(build_ats.section(i, ch[i]) for i in strategies(ch))
    open(f"{out}/_sections_ats.md", "w").write(body + "\n")
    n = readme(out, ch)
    print("README:", n, "chars; classes:", len(rep))
    if "--no-evidence" not in sys.argv:
        print("runs copied (reference and delivered, other candidates):", copy_evidence(out, ch))
        copy_tools(out)
        print("files of the replicas studied outside the Analyzer:", copy_outside(out))
        print("worked-order replay files copied:", copy_worked(out, ch))
        import atsworked
        print("worked-order ledgers copied:", atsworked.copy(out, ch))
