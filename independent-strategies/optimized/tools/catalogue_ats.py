"""The catalogue of the open-source ATS strategies: independent-strategies/CATALOGUE.md.

    python3 -B catalogue_ats.py [--out FILE] [--check]

One entry per open-source class of `independent-strategies/`: its name, what it does, its versions (the independent
replica, the optimized version and its labeled alternatives), its figures and where to read more. The figures are the
ones the README of `optimized/` shows: this program reads the same decisions (choices_ats.json) and the same run
folders through the same functions, so the two documents cannot drift apart. The descriptions come from
catalogue/ats_desc_checked.json (written from the sources and the documents beside them, then checked).

The published-rule section uses the manifest and record pinned by catalogue_published_rules.py and the authored
descriptions in catalogue_published_descriptions.py.

--published-rules updates only the new section, its index rows and its introductory text.
--check prints what is missing (descriptions, pages) and writes nothing.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if __name__ == "__main__" and "--published-rules" in sys.argv:
    from catalogue_published_rules import main
    sys.argv.remove("--published-rules")
    main()
    sys.exit(0)

from catalogue_common import (FIG_HEAD, INSTR, S, _money, _num, anchor, cell, desc_block, fig_row, link, same_cell, section, short_status,  # noqa: E402
                              size_line, summary_rows, table_after, verdict_short, when)
from catalogue_published_rules import (CONTENTS_PHRASE, FIGURES_SENTENCE, POINTER, REPLICA_FIGURES_NOTE, STATE_SENTENCES,  # noqa: E402
                                       load_published_rules, published_index_rows, published_rules_section)
import atsfinal    # noqa: E402
import atsrun      # noqa: E402
import build_ats   # noqa: E402
import ftcheck     # noqa: E402
import mkreport    # noqa: E402
import sel         # noqa: E402

REPO = "/mnt/data/ats-strategies"
DEST = REPO + "/independent-strategies/CATALOGUE.md"
DESC = next((p for p in (HERE + "/catalogue_descriptions_ats.json",) if os.path.exists(p)), S + "/opt/catalogue/ats_desc_checked.json")
README = REPO + "/independent-strategies/optimized/README.md"     # the installed one: its tables are quoted and compared
INSTALLED = S + "/opt/deliver/frozen/installed.json"                # the decisions of the build that is installed
IND_FIELDS = (("What it computes", "entry_rule"), ("Settings", "filters_and_limits"), ("Documented set-up", "documented_setup"), ("Needs", "dependencies"),
              ("Limits", "caveats"))
LAST = "2026-11-13"

# The seventeen replicas with an optimized version or in the queue for one, in the order of work (forward-test rank).
ORDER = ["115", "134", "2Enh", "159", "210A", "5Enh", "210B", "130", "4Enh", "4455", "133", "101v2", "120aEnhJuly", "3EnhFeb", "3EnhJuly",
         "120aJune", "131"]
# The document beside a class, where it is not <class>.md.
DOC = {"210A": "Strategy210Indep.md", "210B": "Strategy210Indep.md", "1Enh": "replica/Strategy1Enhanced/Strategy1EnhancedIndep.md", "120bJune": "Strategy120bcIndep.md", "120cJune": "Strategy120bcIndep.md"}
# The class file, where it is not beside this catalogue.
SRC = {"1Enh": "replica/Strategy1Enhanced/Strategy1EnhancedIndep.cs"}
# The archive's generated catalog page of the author's strategy each replica comes from.
PAGE = {"115": "115", "134": "134", "2Enh": "2", "159": "159", "210A": "210", "5Enh": "5", "210B": "210", "130": "130", "4Enh": "4", "4455": "4455",
        "133": "133", "101v2": "101", "120aEnhJuly": "120", "3EnhFeb": "3", "3EnhJuly": "3", "120aJune": "120", "131": "131"}
# Classes of the folder outside that list: (heading, [class names], why there is no optimized version).
OTHERS = [
    ("120b and 120c", ["Strategy120bIndep", "Strategy120cIndep"],
     "No optimized version: the two classes decide on the data provider's daily bars, which the study's minute-bar runs cannot supply."),
    ("121 A, B and C", ["Strategy121AIndep", "Strategy121BIndep", "Strategy121CIndep"],
     "No optimized version: the three classes read Order Flow Volumetric bars, which the study's minute-bar runs cannot supply."),
    ("Strategy45Indep (superseded)", ["Strategy45Indep"],
     "No optimized version: superseded for parity by the three exact replicas 4 Enhanced, 5 Enhanced and 4455, which have their own entries above."),
    ("SessionPfeMomentum (superseded)", ["SessionPfeMomentum"],
     "No optimized version: superseded for parity by the two exact replicas of 3 Enhanced, which have their own entries above."),
    ("Enhanced 1", ["Strategy1EnhancedIndep"], "No optimized version yet: its gates were identified on 2026-11-30, and it joins the optimization behind the other replicas."),
    ("132", ["Strategy132Indep"], "No optimized version: the rule reads quote sizes, which NinjaTrader's historical data does not have."),
]
RECORDS = [
    ("112 (research record)", ["Strategy112Indep"], "No optimized version: the entry signal of the licensed build is not recovered."),
]
# The replicas whose rules were found on 2026-11-30 join the list as soon as the optimizer has an entry for them.
for _tag, _page, _title in (("1Enh", "1", "Enhanced 1"), ("112", "112", "112"), ("120bJune", "120", "120b and 120c"), ("120cJune", "120", "120b and 120c")):
    try:
        atsrun.entry(_tag)
    except Exception:
        continue
    ORDER.append(_tag)
    PAGE[_tag] = _page
    OTHERS = [o for o in OTHERS if o[0] != _title]
    RECORDS = [o for o in RECORDS if o[0] not in (_title, _title + " (research record)")]
# Replicas optimized outside the Strategy Analyzer (2026-12-01): their classes are in optimized/tick-and-replay/. (heading, replicas, optimized classes, text, NQ cell, ES cell)
OUTSIDE = []
OUT_DIR = REPO + "/independent-strategies/optimized/tick-and-replay"
OUT_LINK = "optimized/README.md#studied-outside-the-strategy-analyzer-121a-121b-121c-and-132"


def _outside():
    g, k = S + "/opt/tick/ports/g121", S + "/opt/k132/study"
    f = lambda x: f"{x:.2f}".replace("-", "−")
    u = lambda x: ("−" if x < -0.5 else "") + f"${abs(x):,.0f}"
    if os.path.exists(OUT_DIR + "/Strategy121AOptimized.cs"):
        r = {c: json.load(open(f"{g}/result_Strategy121{c}.json")) for c in "ABC"}
        ar = lambda m: "; ".join(f"{c} {f(r[c]['reference'][m]['sharpe'])}, {u(r[c]['reference'][m]['usd_per_day'])} → {f(r[c]['chosen'][m]['sharpe'])}, {u(r[c]['chosen'][m]['usd_per_day'])}" for c in "ABC")
        OUTSIDE.append(("121 A, B and C", ["Strategy121AIndep", "Strategy121BIndep", "Strategy121CIndep"], ["Strategy121AOptimized", "Strategy121BOptimized", "Strategy121COptimized"],
                        "Searched on twelve months of ticks with a simulator of the Order Flow bars, by a rule written before the search. **No set of any of the three makes money in both halves of the year on both minis**; "
                        f"every set scores below zero in its weaker half. The optimized B gains on NQ in both halves and loses on ES in both; A and C lose less than the replicas' settings, and that is all. Scores, figures on four markets and the tests: [`optimized/README.md`]({OUT_LINK}).", ar("NQ") + " (12 months)", ar("ES") + " (12 months)"))
    if os.path.exists(OUT_DIR + "/Strategy132Optimized.cs"):
        r = json.load(open(k + "/result_132_design.json")); a, b = r["reference_figures"], r["figures"]   # the run as its design says (2026-12-01)
        ar = lambda m: f"{f(a[m]['sharpe'])}, {u(a[m]['per_day'])} → {f(b[m]['sharpe'])}, {u(b[m]['per_day'])} ({r['sessions']} sessions)"
        OUTSIDE.append(("132", ["Strategy132Indep"], ["Strategy132Optimized"],
                        f"Searched on {r['sessions']} Market Replay days ({r['first']} to {r['last']}; quote sizes have no history), {r['sets']:,} sets, by a rule written before the search. **Weak evidence**: three months, both micros lose "
                        f"at the same settings, the choice made on the first half alone scores {f(r['first_half_choice']['F_second'])} in the rest. Figures and tests: [`optimized/README.md`]({OUT_LINK}).", ar("NQ"), ar("ES")))


_outside()
OTHERS = [o for o in OTHERS if o[0] not in [x[0] for x in OUTSIDE]]
INDICATORS = [("Auction Translator, versions 1 and 2", ["AuctionTranslatorIndep", "AuctionTranslatorV2Indep"]),
              ("Bar Frequency Curve", ["ATSBarFrequencyCurveIndep"]),
              ("DoubleStochasticsinput (the author's own open indicator)", ["DoubleStochasticsinput"])]


def _word(n):
    return {0: "no", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight"}.get(n, str(n))


def descriptions():
    if not os.path.exists(DESC):
        return {}
    return {c["class"]: c for c in json.load(open(DESC))["classes"]}


def choices():
    """The decisions of the installed build (the installer names them in ATS_CHOICES and keeps a copy), so that the catalogue never runs ahead of the folder."""
    if not os.environ.get("ATS_CHOICES") and os.path.exists(INSTALLED):
        os.environ["ATS_CHOICES"] = INSTALLED
    return {k: v for k, v in build_ats.choices().items() if not k.startswith("_")}


def readme():
    return open(README, encoding="utf-8").read() if os.path.exists(README) else ""


def gross(rid):
    """(trades, share of winners in %, result before costs, first entry day, last exit day) of a run's trade list."""
    t = sel.read_trades(rid)
    if t is None or not len(t):
        return None
    return len(t), 100.0 * float((t["profit"] > 0).mean()), float(t["profit"].sum()), str(t["t_in"].min())[:10], str(t["t_out"].max())[:10]


def setting(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, float) and v == int(v):
        v = int(v)
    return str(v).replace("-", "−") if isinstance(v, (int, float)) else str(v)


def recipe(e):
    """The reference set-up in the replica's own settings."""
    s = ", ".join(f"`{k}` {setting(v)}" for k, v in e["parity"].items())
    return f"{e['bar_value']}-minute bars" + (f"; {s}" if s else "") + "; every other setting at the replica's default"


def site_line(tag):
    r = ftcheck.site_row(tag)
    if not r:
        return "- **Author's forward test:** atsforwardtest.com, as saved on 2026-11-17, has no row under this strategy's name."
    return (f"- **Author's forward test:** the row \"{r['name']}\" on atsforwardtest.com, as saved on 2026-11-17: evidence stage {r['stage']}, running since "
            f"{r['since']} 2026, {int(float(r['closed_trades'])):,} closed trades, {float(r['win_rate_pct']):.0f}% winners, profit factor {r['profit_factor']}, "
            f"{_money(float(r['net']))} (the author's simulation on live data, before costs; the stage says how much evidence there is, not how good the strategy "
            f"is). The site gives no settings, and that row is not a record of the settings here "
            f"([the comparison](optimized/README.md#the-strategies-best-forward-test-rank-first)).")


def files_cell(d, fallback):
    fs = (d or {}).get("files") or fallback
    if isinstance(fs, str):
        fs = [x.strip() for x in re.split(r"\s*\|\s*|,\s*", fs) if x.strip()]
    return ", ".join(f"[`{os.path.basename(f)}`]({link(f)})" for f in fs)


def status(d):
    return re.sub(r"\s+", " ", (d or {}).get("replication_status", "see the document")).strip().replace("|", "/")


def entry_17(tag, ch, D):
    e = atsrun.entry(tag)
    sid, cls, rep = str(e["id"]), e["cls"], e["replica_cls"]
    d = D.get(rep)
    done = tag in ch
    c = ch.get(tag, {})
    name = c.get("chosen")
    doc = DOC.get(tag, f"{rep}.md")
    src, docn = SRC.get(tag, f"{rep}.cs"), DOC.get(tag, f"{rep}.md").split("/")[-1]
    sec = f"optimized/README.md#{anchor(f'Strategy {sid}: {cls}')}"
    L = [f"### Strategy {sid}", ""]
    L += desc_block(d)
    if L[-1] == "":
        L.pop()
    L.append(f"- **Entry rule in one line** (as the optimization study records it): {e['alpha']}")
    L.append(f"- **The documented recipe** (the *reference set-up* every optimized version is measured against): {recipe(e)}.")
    L.append("")
    # versions
    L += ["**Versions**", "", "| Version | Class and file | What it is | State |", "|---|---|---|---|"]
    target = (d or {}).get("targets", "").strip().rstrip(".")
    L.append(f"| Replica | `{rep}` ([`{rep}.cs`]({src}), [`{docn}`]({doc})) | Independent source written here"
             + (f" for: {target.replace('|', '/')}" if target else " for the author's licensed build") + ". Needs no key | " + status(d) + " |")
    if done and name != "reference":
        sc = c.get("scores") or {}
        f_new, f_ref = (sc.get(name) or {}).get("F"), (sc.get("reference") or {}).get("F")
        score = f"final score {_num(f_new)} against {_num(f_ref)} for the reference set-up" if f_new is not None and f_ref is not None else "delivered"
        weak = " **The section's verdict calls the evidence weak.**" if c.get("weak") else ""
        L.append(f"| Optimized, label `{name}` | `{cls}` ([`{cls}.cs`](optimized/{cls}.cs)) | The replica's source under a new name, with default settings chosen by the "
                 f"study for NQ and MNQ; the file's header gives the ES and MES values | Delivered 2026-11-29: {score}.{weak} [Section]({sec}) |")
        for key, kind in (("alternative", "Alternative"), ("cap_alt", "Capacity alternative")):
            a = c.get(key)
            if a:
                fa = (sc.get(a) or {}).get("F")
                why = ("it scores higher but holds trades longer than ten hours, which the reference set-up does not" if key == "alternative"
                       else "it earns more at the size the cost model accepts")
                L.append(f"| {kind}, label `{a}` | `{cls}` with other settings (listed in the section) | Not the class default: {why} | "
                         f"Final score {_num(fa)}; settings and results in the [section]({sec}) |")
    elif done:
        L.append(f"| Optimized | `{cls}` ([`{cls}.cs`](optimized/{cls}.cs)) | The replica's source under a new name | No candidate beat the reference set-up: the class keeps "
                 f"the reference set-up as its defaults. [Section]({sec}) |")
    else:
        L.append(f"| Optimized | `{cls}` (not delivered yet) | | In the queue of the optimization study when this catalogue was written |")
    L.append("")
    if done and name != "reference":
        tab = table_after(section(readme(), f"### Strategy {sid}: "), "**What changed against the reference set-up**")
        if tab:
            L += ["**What the optimized version changes** (hours on the US Central clock; every setting not listed is the reference set-up's):", ""] + tab + [""]
    # figures
    ref_ids = {i: atsfinal.run_id(e, "reference", i) for i in INSTR}
    have_ref = all(mkreport.usable(r) for r in ref_ids.values())
    if done or have_ref:
        L += ["**Figures** (back-tests, one contract, after modeled costs, to " + LAST + ", fills on one-minute bars)", ""] + FIG_HEAD
        L += [fig_row("Replica's recipe (reference set-up)", i, ref_ids[i]) for i in INSTR]
        if done and name != "reference":
            L += [fig_row(f"Optimized `{name}`", i, atsfinal.run_id(e, name, i)) for i in INSTR]
            for key, kind in (("alternative", "Alternative"), ("cap_alt", "Capacity alternative")):
                a = c.get(key)
                if a:
                    L += [fig_row(f"{kind} `{a}`", i, atsfinal.run_id(e, a, i)) for i in INSTR]
        L.append("")
    else:
        L += ["**Figures.** The runs with one-minute fills and modeled costs are made when the strategy's turn comes in the study; until then it has only the "
              "replica's own run below.", ""]
    if done and name != "reference":
        L.append(size_line(lambda i: atsfinal.run_id(e, name, i)))
    a, b = atsrun.parity_ids(e, "NQ")
    g = gross(a) if a and mkreport.usable(a) else None
    if g:
        same = None
        try:
            same = atsrun.parity.compare(a, b, quiet=True)[0] if b and mkreport.usable(b) else None
        except Exception:
            same = None
        chk = (" The class of `optimized/` at the reference set-up makes the same trade list (compared file against file)." if same
               else "" if same is None else " **The class of `optimized/` at the reference set-up does not make the same trade list.**")
        L.append(f"- **The replica itself, at the documented recipe, on NQ** (Strategy Analyzer, standard fills, before costs, {g[3]} to {g[4]}): {g[0]:,} trades, "
                 f"{g[1]:.0f}% winners, {_money(g[2])}.{chk}")
    if done:
        v = verdict_short(c.get("verdict"))
        if v:
            L.append(f"- **Verdict of the study:** {v}")
    L.append(site_line(tag))
    L.append(f"- **Read more:** [`{docn}`]({doc}) (the replica and how it was verified); " + (f"[the optimized section]({sec}); " if done else "")
             + f"[the author's posts and files](../strategies/strategy-{PAGE[tag]}.md) in the archive's catalog.")
    L.append("")
    return L


def entry_other(title, classes, why, D, kind="strategy"):
    L = [f"### {title}", ""]
    for cls in classes:
        if len(classes) > 1:
            L += [f"**`{cls}`**", ""]
        L += desc_block(D.get(cls), IND_FIELDS) if kind == "indicator" else desc_block(D.get(cls))
    L += ["**Versions**", "", "| Version | Class and file | State |", "|---|---|---|"]
    for cls in classes:
        d = D.get(cls)
        L.append(f"| {'Replica' if kind == 'strategy' else 'Indicator'} | `{cls}` ({files_cell(d, cls + '.cs')}) | {status(d)} |")
    L.append("")
    if why:
        L += [why + " This catalogue therefore has no table of figures for " + ("it" if len(classes) == 1 else "them")
              + "; what was established against the licensed build is in the State column above.", ""]
    return L


OUTSIDE_README = {"121 A, B and C": "### Strategies 121A", "132": "### Strategy 132:"}     # the README section whose first table holds the figures (2026-12-02)


def outside_table(title):
    """The figures table of the replicas' README for one of the four (one contract, after modeled costs), as it stands there."""
    p = REPO + "/independent-strategies/optimized/README.md"
    head = OUTSIDE_README.get(title)
    if not head or not os.path.exists(p):
        return []
    lines = open(p, encoding="utf-8").read().splitlines()
    k = next((i for i, l in enumerate(lines) if l.startswith(head)), None)
    if k is None:
        return []
    out = []
    for l in lines[k + 1:]:
        if l.startswith("### ") or l.startswith("## "):
            break
        if l.startswith("|"):
            out.append(l)
        elif out:
            break
    return out


def entry_outside(title, classes, opt, text, D):
    L = entry_other(title, classes, "", D)
    k = max(i for i, l in enumerate(L) if l.startswith("| Replica"))
    for n, o in enumerate(opt):
        L.insert(k + 1 + n, f"| Optimized | `{o}` ([`optimized/tick-and-replay/{o}.cs`](optimized/tick-and-replay/{o}.cs)) | weak evidence; searched outside the Strategy Analyzer |")
    tab = outside_table(title)
    return L + [text, ""] + ((["**Figures** (the table of [`optimized/README.md`](" + OUT_LINK + "), copied: one contract, after modeled costs; the replica's settings against the delivered ones):", ""] + tab + [""]) if tab else [])


def index(ch, D, published_descriptions=()):
    L = ["| Strategy | Open-source versions | Compared with the licensed build | Optimized version | NQ: Sharpe, net $ a day (recipe → optimized) | "
         "ES: Sharpe, net $ a day (recipe → optimized) |", "|---|---|---|---|---|---|"]

    for tag in ORDER:
        e = atsrun.entry(tag)
        sid, cls, rep = str(e["id"]), e["cls"], e["replica_cls"]
        c = ch.get(tag)
        st = short_status(status(D.get(rep)))
        if c:
            name = c["chosen"]
            opt = f"`{cls}`, label `{name}`" if name != "reference" else f"`{cls}`, reference set-up kept"
            if c.get("weak"):
                opt += " (weak evidence)"
            alts = [c.get(k) for k in ("alternative", "cap_alt") if c.get(k)]
            if alts:
                opt += "; alternative" + ("s " if len(alts) > 1 else " ") + ", ".join(f"`{a}`" for a in alts)
            nq = f"{cell(atsfinal.run_id(e, 'reference', 'NQ'))} → {cell(atsfinal.run_id(e, name, 'NQ'))}"
            es = f"{cell(atsfinal.run_id(e, 'reference', 'ES'))} → {cell(atsfinal.run_id(e, name, 'ES'))}"
        else:
            opt, nq, es = "not delivered yet", "", ""
        L.append(f"| [{sid}](#{anchor('Strategy ' + sid)}) | `{rep}`" + (f", `{cls}`" if c else "") + f" | {st} | {opt} | {nq} | {es} |")
    for title, classes, opt, _, nq, es in OUTSIDE:
        L.append(f"| [{title}](#{anchor(title)}) | " + ", ".join(f"`{c}`" for c in classes + opt) + f" | {short_status(status(D.get(classes[0])))} | " + ", ".join(f"`{o}`" for o in opt) + f" (weak evidence) | {nq} | {es} |")
    L += published_index_rows(published_descriptions)
    for title, classes, _ in OTHERS + RECORDS:
        st = short_status(status(D.get(classes[0])))
        L.append(f"| [{title}](#{anchor(title)}) | " + ", ".join(f"`{c}`" for c in classes) + f" | {st} | none | | |")
    return L


def originals():
    """The index of the author's own open-source classes (catalogue_orig.py writes their pages under catalogue/)."""
    try:
        import catalogue_orig
        _, idx, counts = catalogue_orig.build(write=False)
        return idx, counts
    except Exception as err:      # the pages' own tool failed: the index as it was last written, and a line saying so
        p = S + "/opt/catalogue/orig_index.md"
        old = open(p, encoding="utf-8").read().splitlines() if os.path.exists(p) else ["## The author's open-source strategies", ""]
        return old + ["", f"*This index could not be rewritten at {when()} Central ({type(err).__name__}); it is the last one written.*", ""], None


def build():
    ch = choices()
    orig_idx, orig_counts = originals()
    D = descriptions()
    manifest, published_record, published_descriptions = load_published_rules(REPO)
    done = [t for t in ORDER if t in ch]
    todo = [t for t in ORDER if t not in ch]
    ids = lambda ts: build_ats._join(str(atsrun.entry(t)["id"]) for t in ts)   # noqa: E731
    L = ["# Catalogue of the open-source ATS strategies", "",
         POINTER, "",
         f"Written {when()} Central by `optimized/tools/catalogue_ats.py`, from the decisions and run folders of the optimization study as they stood then. "
         "It is rewritten whenever a strategy is decided.", "",
         "**What is in it.** Every open-source ATS strategy class. First the classes of this folder: the independent NinjaTrader 8 classes written here to do what "
         "the author's licensed builds do (the *replicas*), the *optimized* versions made from them (`optimized/`), " + CONTENTS_PHRASE +
         "and the indicators and research records beside "
         "them. Then [the author's own open-source classes](#the-authors-open-source-strategies), which have one page for each strategy number under "
         "[`catalogue/`](catalogue/README.md). For each class: its name, what it does, its versions, its figures and where to read more.", "",
         "**What is not in it.** The author's licensed builds (compiled, run only with the reader's key; never opened here) are not open source and have no entry. "
         "The author's source releases are subscriber material: this catalogue describes them and links to the archived files, and the archive's generated "
         "catalog lists every post, file and forward-test row of a number ([`strategies/README.md`](../strategies/README.md)).", "",
         "**How to read the figures.** Most optimization figures come from back-tests on historical bars. The 121A, 121B and 121C searches used a simulator on exported ticks. The 132 search used quotes from Market Replay sessions. None is a live result and none is advice. " + FIGURES_SENTENCE +
         REPLICA_FIGURES_NOTE + "\"After modeled costs\" means the "
         "per-fill cost model of the study ([how the optimization was done](optimized/README.md#how-the-optimization-was-done)). Sharpe is the annualized Sharpe "
         "ratio of the daily net profit of one contract. A replica's recipe and its optimized version are measured in the same class on the same data, so the rows "
         "of one strategy can be compared with each other. The optimized settings were chosen on the same history the figures show, so they are not out-of-sample "
         "results; each section of the optimized folder gives the tests of that choice. The verdicts quote the study's *score*, a range-normalized Sharpe ratio averaged "
         "over NQ and ES (for the author's own classes over NQ, MNQ, ES and MES) and over the whole history and 2024 to 2026; it is not the plain Sharpe ratio of the tables. One contract means one base unit (a class that scales in or trades a pair holds more; its page says how many). The forward-test figures are the author's simulation on live data before "
         "costs and are not comparable with either.", "",
         f"**State.** Optimized and delivered: {ids(done) if done else 'none yet'}. " + (f"In the queue: {ids(todo)}. " if todo else "The queue is empty. ")
         + (f"Optimized outside the Strategy Analyzer, with short and weak evidence: {build_ats._join(x[0] for x in OUTSIDE)}. " if OUTSIDE else "")
         + STATE_SENTENCES
         + f"{_word(len(OTHERS)).capitalize()} group{'s' if len(OTHERS) != 1 else ''} of classes {'have' if len(OTHERS) != 1 else 'has'} no optimized version"
         + (f" and {_word(len(RECORDS))} replica{'s are' if len(RECORDS) != 1 else ' is a'} research record{'s' if len(RECORDS) != 1 else ''}" if RECORDS else "") + "; their entries say why. "
         + (f"The author's own classes: {orig_counts[2]} of {orig_counts[0]} described, {orig_counts[3]} with a decided optimized version (worked "
            "in descending order of the net Sharpe ratio of an earlier back-test study of this archive, Strategy 57 first)"
            + ("; the remaining one, `ShowcaseFeed`, sends no orders." if orig_counts[0] - orig_counts[3] == 1 else "; the others are in work." if orig_counts[0] > orig_counts[3] else ".") if orig_counts else "")
         + " Four pairs of a delivered bar-close class and a micro contract have no run (the README of [`optimized-originals/`](optimized-originals/README.md) names them and says why).", "",
         "## Index", ""]
    L += index(ch, D, published_descriptions)
    L += ["", "The recipe is the replica's documented set-up (the *reference set-up*). The arrow goes from it to the delivered optimized version; both are after "
              "modeled costs with one contract. The micros and every other figure are in the entries.", "",
          "## Replicas with an optimized version, or in the queue for one", "",
          "In the order of the author's forward-test ranking, which is the order they were worked in; the replicas whose rules were found on 2026-11-30 come last.", ""]
    for t in ORDER:
        L += entry_17(t, ch, D)
    if OUTSIDE:
        L += ["## Replicas optimized outside the Strategy Analyzer", "", "NinjaTrader's Analyzer cannot search these four (Order Flow bars over a year of ticks; quote sizes). Their evidence is short; they are in no book and not in the capacity study.", ""]
    for title, classes, opt, text, _, _ in OUTSIDE:
        L += entry_outside(title, classes, opt, text, D)
    L += published_rules_section(manifest, published_record, published_descriptions).splitlines() + [""]
    L += ["## Replicas without an optimized version", ""]
    for title, classes, why in OTHERS:
        L += entry_other(title, classes, why, D)
    if RECORDS:
        L += ["## Research records", "", "Classes that reproduce part of a licensed build's behaviour, or that could not be compared. They are in `replica/`.", ""]
    for title, classes, why in RECORDS:
        L += entry_other(title, classes, why, D)
    L += ["## Indicators", ""]
    for title, classes in INDICATORS:
        L += entry_other(title, classes, "", D, kind="indicator")
    L += orig_idx
    if orig_counts:
        import build_orig
        feed_index = []
        for cls in build_orig.NQ_FEED_PRESETS:
            feed_index += build_orig.nq_feed_lines(cls, "optimized-originals", compact=True)
        if feed_index:
            L += ["### Author's NQ feed for Strategies 24 and 45", "", *feed_index]
    L += ["## Where the figures come from", "",
          "- **Runs.** NinjaTrader 8.1.9.1 Strategy Analyzer on the test machine, 2019-01-02 (or the instrument's first day of history) to " + LAST + ", one contract. "
          "The figures after costs use runs with fills on one-minute bars and the study's per-fill cost model; the line \"The replica itself\" uses the replica's own "
          "run with standard fills, before costs.",
          "- **Replica against licensed build.** [`replay/RESULTS.md`](replay/RESULTS.md) is the record of every comparison; [`WORKFLOW.md`](WORKFLOW.md) says what "
          "\"key-free\" means here and what was and was not done with the licensed builds.",
          "- **Optimized against replica.** [`optimized/README.md`](optimized/README.md) has the method, every candidate, the tests of each choice, the capacity "
          "estimates and the list of decisions made without asking.",
          "- **What is in git.** By this repository's ignore rule for `independent-strategies/`, git holds the `.cs`, `.md` and `.py` files. The run folders, trade "
          "lists and study data the figures were computed from are generated data and stay on the machine that made them.",
          "- **Licence.** The folder's [`LICENSE`](LICENSE) is the BSD Zero Clause licence; `SessionPfeMomentum.md` applies it to that class, and the other classes' "
          "documents do not state a licence. `DoubleStochasticsinput.cs` is the author's own open file, kept beside the classes that call it.", ""]
    return "\n".join(L).rstrip() + "\n"


def check():
    ch = choices()
    D = descriptions()
    want = [atsrun.entry(t)["replica_cls"] for t in ORDER] + [c for x in OTHERS + RECORDS for c in x[1]] + [c for x in OUTSIDE for c in x[1]] + [c for _, cs in INDICATORS for c in cs]
    published_rules_section(*load_published_rules(REPO))
    print("descriptions missing:", [c for c in want if c not in D] or "none")
    print("catalog pages missing:", [p for p in sorted(set(PAGE.values())) if not os.path.exists(f"{REPO}/strategies/strategy-{p}.md")] or "none")
    print("decided:", [t for t in ORDER if t in ch])
    rows, bad, n = summary_rows(readme()), 0, 0
    for t in ORDER:
        if t not in ch:
            continue
        e = atsrun.entry(t)
        name = ch[t]["chosen"]
        for i in INSTR:
            n += 1
            mine = (cell(atsfinal.run_id(e, "reference", i)), cell(atsfinal.run_id(e, name, i)))
            theirs = rows.get((str(e["id"]), i))
            if not theirs or not same_cell(mine[0], theirs[0]) or not same_cell(mine[1], theirs[1]):
                bad += 1
                print("FIGURES DIFFER FROM THE README:", t, i, mine, theirs)
    extra = sorted(set(k[0] for k in rows) - set(str(atsrun.entry(t)["id"]) for t in ORDER if t in ch))
    if extra:
        bad += 1
        print("IN THE README'S TABLE BUT NOT IN THE CATALOGUE'S DECISIONS:", extra)
    print(f"figures compared with the README's table: {n} rows, {bad} differing")
    return bad


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(1 if check() else 0)
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else DEST
    text = build()
    with open(out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"written {out}: {len(text):,} characters, {text.count(chr(10)):,} lines")
