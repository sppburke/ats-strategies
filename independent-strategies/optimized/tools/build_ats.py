"""Build the ATS deliverable: the Optimized classes of the independent replicas with the chosen settings as defaults,
and one README section per strategy (generated from the saved studies and result folders).

python3 build_ats.py <output dir> [--classes-only]
The choices and verdict texts are in choices_ats.json beside this file:
  {"<id>": {"chosen": "<candidate name or reference>", "stage": "s1", "verdict": "<markdown>", "notes": ["..."]}}
Only the strategies named there are built. An ATS class keeps plain ticks, so the settings of the NQ family and of
the ES family can differ: the class's defaults are the NQ family's, the README gives both. The bar period is not a
setting of a NinjaScript class; it is stated in the class header and in the README."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, S + "/opt/lib")
import atsfinal  # noqa: E402
import atsrun    # noqa: E402
import deliver   # noqa: E402
import mkqueue   # noqa: E402
import mkreport  # noqa: E402

INSTR = ("NQ", "MNQ", "ES", "MES")
DATE = "2026-11-29"
HEAD = "// ---- OPTIMIZED DEFAULTS"


def choices():
    """The decisions (choices_ats.json). ATS_CHOICES names a frozen copy, so that a build made in several steps while
    the decisions are still being rewritten uses one state of them throughout."""
    return json.load(open(os.environ.get("ATS_CHOICES") or HERE + "/choices_ats.json"))


def candidate(e, name):
    return atsfinal.load(e)[name]


def plist_of(e):
    return mkqueue.parse_all(atsrun.src(e))


def differing(plist, a, b):
    """Names of the settings whose values differ between two settings dicts (settings without a plain literal are
    compared as text)."""
    out = []
    for p in plist:
        n = p["name"]
        if n in a and n in b:
            s = deliver.same(p, a[n], b[n])
            if s is False or (s is None and mkreport._vp(p, a[n]) != mkreport._vp(p, b[n])):
                out.append(n)
    return out


def unused_settings(e, plist=None):
    """Names of the class settings its code never reads: with strings and comments taken out, every occurrence of the
    name in the source is its declaration or a `Name = value;` line (its default). The replicas keep such settings so
    that their panels match the author's builds; a value given to one changes nothing."""
    text = open(atsrun.src(e), encoding="utf-8-sig").read()
    code = re.sub(r'"(?:[^"\\]|\\.)*"', '""', text)
    code = re.sub(r"//[^\n]*", "", code)
    out = []
    for p in plist or plist_of(e):
        n = re.escape(p["name"])
        uses = len(re.findall(rf"\b{n}\b", code))
        decl = len(re.findall(rf"\bpublic\s+[\w<>\[\]\.]+\s+{n}\b", code))
        dflt = len(re.findall(rf"(?m)^\s*{n}\s*=\s*[^;=]+;", code))
        behind = re.search(rf"\bpublic\s+[\w<>\[\]\.]+\s+{n}\s*\{{\s*get\s*\{{\s*return\s+(\w+)\s*;", code)      # a setting with a private field behind it is read by that field's name (2026-12-01: GROK3)
        if behind and behind.group(1) != p["name"] and len(re.findall(rf"\b{behind.group(1)}\b", code)) > 3:
            continue
        if uses - decl - dflt <= 0:
            out.append(p["name"])
    return out


def live_plist(e, plist=None):
    """The class's settings without those its code never reads."""
    plist = plist or plist_of(e)
    un = set(unused_settings(e, plist))
    return [p for p in plist if p["name"] not in un]


def settings_line(e, plist, ref, c):
    """The settings of a candidate that differ from the reference set-up's, as one line of text (the bar period first)."""
    order = [p["name"] for p in plist]
    names = sorted({n for i in ("NQ", "ES") for n in differing(plist, ref, c[i])}, key=order.index)
    b = {i: int(c[i].get("BarMinutes", e["bar_value"])) for i in ("NQ", "ES")}
    parts = []
    if set(b.values()) != {int(e["bar_value"])}:
        parts.append(f"bar period {b['NQ']} minutes" if b["NQ"] == b["ES"] else f"bar period {b['NQ']} minutes on NQ and {b['ES']} on ES")
    types = {p["name"]: p for p in plist}
    for n in names:
        v = {i: mkreport._vp(types[n], c[i][n]) for i in ("NQ", "ES")}
        parts.append(f"`{n}` {v['NQ']}" if v["NQ"] == v["ES"] else f"`{n}` {v['NQ']} on NQ and {v['ES']} on ES")
    return "; ".join(parts) if parts else "no setting differs from the reference set-up's"


def class_text(e, ch):
    """(source text with the chosen NQ-family settings as defaults, names written, bar minutes NQ, bar minutes ES,
    settings in which ES differs from NQ)."""
    text = open(atsrun.src(e), encoding="utf-8-sig").read()
    if e.get("id") == "101v2":        # the author's open indicator by the name it has on the test machine and in optimized-originals/indicators (2026-12-01: six runs with it, 3,805 trades, all identical)
        text = text.replace("private VWAP vwap;", "private VWAPx vwap;").replace("vwap = VWAP();", "vwap = VWAPx(); vwap.NumDeviations = 0;   // the author's open indicator, its unread deviation bands switched off")
    plist = plist_of(e)
    cand = candidate(e, ch["chosen"])
    nq, es = dict(cand["NQ"]), dict(cand["ES"])
    bar_nq, bar_es = int(nq.pop("BarMinutes", e["bar_value"])), int(es.pop("BarMinutes", e["bar_value"]))
    known = {p["name"] for p in plist}
    nq = {k: v for k, v in nq.items() if k in known}
    es = {k: v for k, v in es.items() if k in known}
    if ch["chosen"] == "reference":
        note = f"{DATE}: the author's reference settings; none of the candidates compared improved on them"
    else:
        note = f"chosen {DATE} for NQ and MNQ on {bar_nq}-minute bars; hours on the US Central clock; see README.md beside this file"
    new, names = deliver.patch_defaults(text, plist, nq, note, only_changed=True)
    diff = differing(live_plist(e, plist), nq, es)            # a setting the class never reads needs no value for ES
    nl = "\r\n" if "\r\n" in new else "\n"
    lines = [f"{HEAD} ({DATE}) ----",
             f"// NQ and MNQ: {bar_nq}-minute bars, the defaults of this class (last block of SetDefaults; hours on the US Central clock)."]
    if diff or bar_es != bar_nq:
        vals = ", ".join(f"{k} = {mkreport._v(es[k])}" for k in diff)
        lines.append(f"// ES and MES: {bar_es}-minute bars" + (f", and set {vals}." if vals else ", same settings."))
    else:
        lines.append(f"// ES and MES: {bar_es}-minute bars, the same settings.")
    scale = [k for k in e.get("micro_scale") or [] if k in nq]
    if scale:                                                  # settings in account currency: one tenth on a micro, as every run on a micro had them
        lines.append("// On the micros the settings in account currency are one tenth: MNQ " + ", ".join(f"{k} = {mkreport._v(atsfinal.tenth(e, k, nq[k]))}" for k in scale)
                     + "; MES " + ", ".join(f"{k} = {mkreport._v(atsfinal.tenth(e, k, es[k]))}" for k in scale) + " (set them: nothing is converted by itself; a whole-number setting is rounded, as in the runs on the micros).")
    lines.append("// How they were chosen, and the results: README.md beside this file.")
    if new.startswith(HEAD):                                  # replace an earlier header block
        new = re.sub(r"\A(?://[^\n]*\n)+?(?=// OPTIMIZED version)", "", new)
    new = nl.join(lines) + nl + new
    return new, names, bar_nq, bar_es, diff, nq, es


def write_classes(out):
    rep = {}
    os.makedirs(out, exist_ok=True)
    for ident, ch in choices().items():
        if ident.startswith("_"):            # "_facts": texts for the README, not a strategy
            continue
        e = atsrun.entry(ident)
        text, names, bar_nq, bar_es, diff, nq, _ = class_text(e, ch)
        p = f"{out}/{e['cls']}.cs"
        open(p, "w", encoding="utf-8", newline="").write(text)
        got, plist = deliver.defaults_of(p)
        types = {q["name"]: q for q in plist}
        bad = {k: (got.get(k), v) for k, v in nq.items()
               if types[k]["type"] != "string" and deliver.same(types[k], got.get(k), v) is not True}
        if bad:
            raise ValueError(f"{ident}: defaults written do not read back: {bad}")
        # indicator files a class needs are named, not copied: they are the replica's (independent-strategies/) or the
        # author's own download, and a second copy would only drift
        rep[ident] = {"file": p, "written": names, "bar_nq": bar_nq, "bar_es": bar_es, "es_differs_in": diff,
                      "needs": [os.path.basename(f) for f in e.get("extra_files", [])]}
    return rep


def rows(e, name, label):
    return [(label, i, atsfinal.run_id(e, name, i)) for i in INSTR]


def scores(e):
    names = ["reference"] + [n for n in atsfinal.load(e) if n != "reference"]
    sc = mkreport.final_scores(atsrun.tag(e), names=names, run_id=lambda name, inst: atsfinal.run_id(e, name, inst))
    return four_markets(e, sc) if atsrun.tag(e).startswith("o") else sc


def markets_of(e, names):
    """{"NQ": ["NQ", "MNQ"], "ES": ["ES", "MES"]}: the markets a class's final score is taken over. A micro on which one of the candidates has no usable run is left out for all of them."""
    inst = e.get("instruments") or atsfinal.INSTRUMENTS
    use = {}
    for idx in ("NQ", "ES"):
        m = "M" + idx
        ok = m in inst and all(mkreport.no_trades(atsfinal.run_id(e, n, m)) or (mkreport.usable(atsfinal.run_id(e, n, m)) and not mkreport.none_priced(atsfinal.run_id(e, n, m))) for n in names)
        use[idx] = [idx, m] if ok else [idx]
    return use


def scoring_markets(e, sc):
    """Markets entering the final score, grouped by index."""
    use = {idx: ms for idx, ms in markets_of(e, list(sc)).items() if idx not in atsfinal.left_out(e)}      # an index on which no set of the grid makes three trades a year has no part in the score
    priced = {idx: ms for idx, ms in use.items() if not all(mkreport.none_priced(atsfinal.run_id(e, n, idx)) for n in sc)}      # a mini none of whose trades can be priced is missing, not zero (2026-12-01: Strategy 0)
    return priced or use


def four_markets(e, sc):
    """The final score of the author's classes since 2026-11-29 23:00 (Central): the mean of the two index scores; an index score is the mean of the mini's and the micro's; a market's score is the mean of the
    range-normalized Sharpe ratios of the whole history and of 2024 to 2026. The owner trades all four markets. F_mini keeps the score over NQ and ES alone, the one used until then (and by the searches)."""
    use = scoring_markets(e, sc)
    for n, d in sc.items():
        d["F_mini"] = d["F"]
        for idx in use:
            for m in use[idx]:
                if m not in d:
                    d[m] = mkreport.norm_sharpes(mkreport.evaluate(atsfinal.run_id(e, n, m)))
        d["F"] = float(sum(sum(sum(d[m]) / 2 for m in use[idx]) / len(use[idx]) for idx in use) / len(use))
    return sc


def unpriced_rows(r, res, yrs):
    """The results table and the by-year table with the rows of runs none of whose trades the cost model could price shown
    as such (the evaluation gives such a run zeros, which read as a result), and a sentence that names them.
    (res, yrs, "") when there is no such run."""
    import assemble_nb as A
    import sel
    found = []
    for label, inst, rid in r:
        if not mkreport.usable(rid) or mkreport.evaluate(rid)["sel"]["trades"]:
            continue
        n = len(sel.read_trades(rid))
        head = f"| {label} | {inst} |"
        mark = f"0 of {n}" if n else "no trade"
        res = "\n".join(f"{head} {mark} |" + " n/a |" * 11 if ln.startswith(head) else ln for ln in res.split("\n"))
        yrs = "\n".join(head + "".join(" n/a |" if c.strip() else "  |" for c in ln[len(head):].split("|")[:-1]) if ln.startswith(head) else ln
                        for ln in yrs.split("\n"))
        why = sorted(A._unpriced(rid)["reasons"]) if n else []
        found.append((label.strip("*"), inst, n, why))
    if not found:
        return res, yrs, ""
    some = [f for f in found if f[2]]
    note = []
    if some:
        why = sorted({w for f in some for w in f[3]})
        note.append("A row marked \"0 of n\" is a run whose n trades the cost model could not price, so the row has no figures; that is not a result of zero. Here: "
                    + _join(f"{lab} on {inst} ({n} trade{'s' if n != 1 else ''})" for lab, inst, n, _ in some) + ". "
                    + ("The trades were filled " + _join(A.WHY.get(w, w) for w in why) + "; " if why else "")
                    + "`evidence/capacity/unpriced_trades.csv` lists them.")
    if len(some) < len(found):
        note.append("A row marked \"no trade\" is a run without a single trade: " + _join(f"{lab} on {inst}" for lab, inst, n, _ in found if not n) + ".")
    return res, yrs, " ".join(note)


def parity_md(e):
    """One sentence on the comparison of the Optimized class at the reference set-up with the replica (NQ)."""
    a, b = atsrun.parity_ids(e, "NQ")
    same, na, nb = atsrun.parity.compare(a, b, quiet=True)
    m = atsrun.parity.meta(a) or {}
    setup = f"NQ, {m.get('bar_value')}-minute bars, {m.get('from')} to {m.get('to')}" if m else "NQ"
    if same is None:
        return (f"*Check against the replica:* not available (runs `{a}` and `{b}` are not both usable), so that this class "
                "reproduces the replica at the reference set-up is not verified.")
    if same:
        return (f"*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's "
                f"({na:,} trades; {setup}; runs `{a}` and `{b}`).")
    return (f"*Check against the replica:* **the trade lists differ** at the reference set-up ({na:,} trades for the replica, "
            f"{nb:,} for this class; {setup}; runs `{a}` and `{b}`).")


def _join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def size_md(e):
    """One sentence on how the class sets the size of its entry orders, read from its source."""
    text = open(atsrun.src(e), encoding="utf-8-sig").read()
    props = {p["name"]: p for p in plist_of(e)}
    quantities = set()
    for call in re.findall(r"\bEnter(?:Long|Short)\s*\(([^;]*?)\)\s*;", text):
        args = [arg.strip() for arg in call.split(",")]
        # The three-argument overload takes (barsInProgressIndex, quantity, signalName).
        quantities.add(args[1] if len(args) == 3 else args[0])
    if not quantities:
        return "*Size:* the class has no `EnterLong` or `EnterShort` call that this builder can read; see its source."
    out = []
    for a in sorted(quantities):
        if a in props:
            out.append(f"the class setting `{a}` (default {mkreport._v(props[a]['default'])}) is the number of contracts of every entry")
        elif a == "DefaultQuantity":
            m = re.search(r"\bDefaultQuantity\s*=\s*(\d+)\s*;", text)
            out.append("entries are sent with NinjaTrader's own `DefaultQuantity` property of the strategy"
                       + (f", which the class sets to {m.group(1)}" if m else "") + "; the class has no size setting of its own")
        elif re.fullmatch(r"\d+", a):
            out.append(f"every entry order is for {a} contract{'s' if a != '1' else ''}, written as a number in the code; the class has no size setting, and a larger order "
                       "needs a change to the source")
        elif re.search(rf"\bint\s+{re.escape(a)}\b", text):
            out.append(f"the size of an entry is computed in the class (`{a}`)")
        else:
            out.append("entries are sent without a quantity, so the platform's default quantity for the strategy applies; the class has no size setting of its own")
    t = "*Size:* " + "; ".join(dict.fromkeys(out)) + "."
    t = t[:8] + t[8].upper() + t[9:]
    if e.get("size_note"):
        t += " " + e["size_note"]
    return t


# what the code of two classes adds to the generated sentence (read from their sources)
# An entry-rule note rewritten after review, in place of the registry's (the registry file is left as it was when the grids were laid out).
ALPHA_NOTES = {"159": ("Every entry order is sent in the class's Mixed regime (\"Why it stops trading in the back-test\" below), and only while `PredictiveFactor` (13) is above "
                       "`MixedPredictiveThreshold` (10). There the class has two signals. The trend playbook's: long when EMA(20) is above EMA(50), the close is above EMA(20), "
                       "and MACD is above `MomentumLevel` (0) and above its average line; short on the mirror comparisons. The range playbook's: long when RSI(14) is below 20, "
                       "or below 30 with the close under the Bollinger middle band; short when it is above 80, or above 70 with the close over the middle band. Both can signal "
                       "on one bar. At one contract the contract then goes to the trend playbook when the class's trend weight is above 0.5 and to the range playbook otherwise. "
                       "A signal against the open position closes it, whichever playbook gives it and whether or not that playbook gets the contract. The playbook with the "
                       "contract then sends an entry unless its side is the side that was held at that bar, so an opposite signal with the contract reverses the position; "
                       "on the side already held it sends no new entry, and when it is the playbook that opened the trade it sets that trade's stop again (for the range "
                       "playbook also its target). The entry names in the trade lists (`TrendLong`, `RangeShort` and so on) name the playbook, not the regime."),
               "210A": ("The signal: at the close of a bar, follow the sign of the eight-bar net change of the close (long when the close is above the close eight bars "
                        "earlier, short when it is below; a change of zero gives no signal) when the mean absolute one-bar change of the close over those eight bars, "
                        "divided by ATR(14), is between 0.55 and 1.5 inclusive. An entry needs more than the signal: the class has 40 bars behind it and no open position, "
                        "the bar is not the session's last (in a back-test), it closes inside the entry hours (09:35 to 15:55 Central, both ends included), fewer "
                        "qualifying attempts have been made on that calendar date than `MaxTradesPerDay` (6), and the realized result since that date began is above "
                        "minus `DailyLossLimit` ($1,000). An attempt that passes those tests uses one of the date's slots even when the class's back-test rule then blocks "
                        "it: on the bar after the signal bar of a flow exit, an entry is blocked when that bar opened on the safe side of the closed trade's stop and "
                        "traded beyond its target, and a retry on the following bar is blocked when it opens beyond that target. The order is a market order for one "
                        "contract with a stop `StopAtrMult` (1) times ATR away, not less than `MinimumStopPoints` (1 point), and a target `TargetAtrMult` (4) times ATR "
                        "away, both rounded to ticks and at least one tick. A trade ends at its stop, at its target, at the session's close, or by the flow exit: "
                        "while a position is open, a bar whose eight-bar change is against it sends a market exit, before the hours and the activity are looked at. "
                        "Neither daily limit closes an open position.")}
# Entry-rule notes of the strategies decided after 210A: written from the class sources after three independent readers had checked the
# registry's two sentences against them (opt/review/alpha_notes), each clause checked by me against the lines the readers cite.
ALPHA_NOTES["5Enh"] = (
    "The signal, at the close of a bar: long when the MACD line (12, 26, 9, on closes) has crossed above its average on this bar or the one before (`CrossoverBars` 2) and "
    "the double stochastic (`DSPeriod` 10) of RSS (10, 40, 5, on closes) reads `DSUpperThreshold` (90) or more on this bar; short when the line has crossed below its average "
    "in that window and the reading is `DSLowerThreshold` (10) or less. The cross may be one bar old; the stochastic reading is always this bar's. An entry needs more than "
    "the signal: 50 bars behind it, a bar that closes inside the entry hours (`UseSessionFilter` on: from `SessionStartTime`, 07:30 Central, included, to `SessionEndTime`, "
    "14:00, not included), and no position already on that side. The order is a market order for one contract sent at that close; against a position on the other side it "
    "reverses it. In the reference set-up a trade ends by such a reversal, by the MACD exit (`UseMACDExit` on: the line crossing its average against the position on the bar "
    "that just closed, `ExitCrossoverBars` 1, looked at on every bar that sends no entry, also outside the entry hours) or at the session's close. The stop, the target, "
    "the trailing stop, the cap on entries a day, the daily profit and loss limits, the week filter and the drawdown limit are all switched off there; the grid switches the "
    "first four on and off.")
ALPHA_NOTES["210B"] = (
    "The rule is 210A's, with wider brackets. The signal: at the close of a bar, follow the sign of the eight-bar net change of the close (long when the close is above the "
    "close eight bars earlier, short when it is below; a change of zero gives no signal) when the mean absolute one-bar change of the close over those eight bars, divided "
    "by ATR(14), is between 0.55 and 1.5 inclusive. An entry needs more than the signal: the class has 40 bars behind it and no open position (`MaxPyramidContracts` is 1), "
    "the bar is not the session's last (in a back-test), it closes inside the entry hours (09:35 to 15:55 Central, both ends included), fewer qualifying attempts have been "
    "made on that calendar date than `MaxTradesPerDay` (6), and the realized result since that date began is above minus `DailyLossLimit` ($1,000). An attempt that passes "
    "those tests uses one of the date's slots even when the class's back-test rule then blocks it: on the bar after the signal bar of a flow exit, an entry is blocked when "
    "that bar opened on the safe side of the closed trade's stop and traded beyond its target, and a retry on the following bar is blocked when it opens beyond that target. "
    "The order is a market order for one contract with a stop `StopAtrMult` (1.5) times ATR away, not less than `MinimumStopPoints` (1 point), and a target `TargetAtrMult` "
    "(6) times ATR away, both rounded to ticks and at least one tick. A trade ends at its stop, at its target, at the session's close, or by the flow exit: while a position "
    "is open, a bar whose eight-bar change is against it sends a market exit, before the hours and the activity are looked at. Neither daily limit closes an open position. "
    "The class has three settings that 210A's has not, and both grids leave them as the reference set-up has them: `MaxPyramidContracts` (1; above one, further signals on "
    "the side held would add to the position), `ReverseSignals` (off; on, the class trades against the sign of the change) and `CalendarCells` (empty; a list of "
    "weekday-and-hour cells outside which no entry is made).")
ALPHA_NOTES["130"] = (
    "The signal, at the close of a bar: long when the MACD line (12, 26, 9, on closes) is above its average now and was at or below it `CrossoverLookbackBars` (1) bar "
    "ago, the line is above `MACDThreshold` (2 points on NQ; the grids use 0.4 on ES), and the close is above its 200-bar simple average; short on the mirror "
    "comparisons (the line below its average now and at or above it one bar ago, the line below minus the threshold, the close below the average). The threshold is "
    "tested on the line's value now, not on the level at which the two lines met. An entry needs more than the signal: 200 bars behind it, no open position, a bar that "
    "closes from 12:00:00 to 13:30:00 Central (both ends included), and, among the trades closed on that calendar date, losing trades that add up to fewer than "
    "`DailyLossFloorTicks` (50) ticks of loss and a net result below `DailyProfitCeilingTicks` (100) ticks. The order is a market order for one contract sent at that "
    "close, with a stop `StopLossTicks` (50) ticks away. Once the best price of the trade is `TrailActivationTicks` (100) ticks beyond the entry, the stop is moved to "
    "`TrailDistanceTicks` (60) ticks behind the best high (for a short, the best low) at each bar close; when that close has already passed the stop's new place, the "
    "class leaves at market instead. There is no target and no exit on an opposite signal: a trade ends at its stop or at the session's close, and the stop goes on "
    "being moved after 13:30.")
ALPHA_NOTES["4Enh"] = (
    "The signal, at the close of a bar: long when the MACD line (12, 26, 9, on closes) crosses above its average on that bar (`CrossoverBars` 1), short when it crosses "
    "below; on either side ADX(14) must be above `ADXThreshold` (25) and above its own value `AdxRiseBars` (2) bars earlier (the value in between is not looked at). An "
    "entry needs more than the signal: 30 bars behind it and no position already on that side. The reference set-up has no entry hours (`UseSessionFilter` off), no cap on "
    "entries a day, no daily profit or loss limit, no week filter and no drawdown limit. The order is a market order for one contract sent at that close; against a "
    "position on the other side it reverses it. With the stop, the target and the trailing stop all off, as in the reference set-up, a trade ends only by such a reversal "
    "or at the session's close: a cross against the position that fails either ADX test leaves it open. The grid switches entry hours of 02:00 to 08:30 Central on and "
    "off, switches the stop, the target and the trailing stop each on and off (the stop at 40 or 160 ticks on NQ, the target at 80 or 320) and keeps a cap on entries a "
    "day, at one or at ten. The reference set-up has no cap; its run on NQ never has more than seven entries on a day, so a cap of ten does not touch it.")
ALPHA_NOTES["4455"] = (
    "The signal, at the close of a bar, joins the tests of 4 Enhanced and 5 Enhanced: long when the MACD line (12, 26, 9, on closes) has crossed above its average on "
    "this bar or the one before (`CrossoverBars` 2), ADX(14) is above `ADXThreshold` (25) and above its own value `AdxRiseBars` (2) bars earlier, and the double "
    "stochastic (`DSPeriod` 10) of RSS (10, 40, 5, on closes) reads `DSUpperThreshold` (90) or more; short when the line has crossed below its average in that window, "
    "with the same ADX test and a reading of `DSLowerThreshold` (10) or less. ADX and the stochastic are read on the bar that just closed, also when the cross is one "
    "bar old (`UseADXFilter`, `UseDoubleStochFilter` and `RequireAllFilters` are on: both tests must pass). An entry needs more than the signal: 50 bars behind it and no "
    "position already on that side. The reference set-up has no entry hours, no cap on entries a day and no daily, weekly or drawdown limit. The order is a market order "
    "for one contract sent at that close; against a position on the other side it reverses it. In the reference set-up a trade ends by such a reversal, by the MACD exit "
    "(`UseMACDExit` on: the line crossing its average against the position on the bar that just closed, `ExitCrossoverBars` 1, looked at on every bar that sends no "
    "entry) or at the session's close; the stop, the target and the trailing stop are off. The grid switches entry hours of 17:00 to 22:00 Central on and off, switches "
    "the stop, the target, the trailing stop and the MACD exit each on and off (the stop at 40 or 160 ticks on NQ, the target at 80 or 320) and keeps a cap on entries a "
    "day, at one or at ten. The reference set-up has no cap; its run on NQ never has more than four entries on a day, so a cap of ten does not touch it.")
ALPHA_NOTES["133"] = (
    "The signal, at the close of a bar: long when the bar's low is at or below the lower Bollinger band (20 bars, `BollingerStdDev` 1.5) plus `LimitOffsetTicks` "
    "(4 on NQ; the grids use 1 on ES) ticks, short when its high is at or above the upper band minus that offset; a bar on which both tests pass, or neither, gives no "
    "signal. Nothing limits how far beyond the band the low or the high may reach, and the close need not come back inside the band. The class also has a test on the "
    "width of the bands; the reference set-up switches it off (`IceThresholdPct` 100, equal to the bypass value), and the grid leaves it off. An entry needs more than "
    "the signal: 118 bars behind it, no open position, and a bar that closes inside the trading window, 21:45 to midnight Central in the reference set-up (both ends "
    "included; `FlattenTime`, 15:00, cuts a window short only when it lies inside it, which it does not here). The reference set-up has no cap on entries or on losses "
    "a day. One more rule applies in back-tests and live alike: on the bar after a middle-band exit was signalled, an opposite signal on a bar that traded beyond the "
    "closed trade's target keeps entries to the closed trade's side until the next entry, a bar outside the window or a new session. The order is a market order for "
    "one contract sent at that close, with a stop `StopOffsetTicks` (16) ticks away and a target `Target1Pct` (40) ticks away (the setting is in ticks, whatever its "
    "name). A trade ends at its stop, at its target, by the middle-band exit (`UseMidBandExit` on: at a bar close inside the window, a long whose close is at or above "
    "the middle band is closed at market, a short whose close is at or below it), at the first bar that closes outside the window, or at the session's close.")
ALPHA_NOTES["101v2"] = (
    "The signal, at the close of a bar: long when EMA(8) is above EMA(21) and EMA(21) above EMA(55), all on closes, the close is above VWAP (the author's open "
    "`VWAPx` indicator) and above the close of the bar before (`MomentumLookbackBars` 1), RSI (14, `RsiSmooth` 1) is above `LongRsiLower` (40) and below "
    "`LongRsiUpper` (70), and the bar's volume is above `VolumeThreshold` (1.2) times the volume of the bar before (`VolumeLookbackBars` 1); short when the three "
    "averages are stacked the other way, the close is below VWAP and below the close before, RSI is above `ShortRsiLower` (30) and below `ShortRsiUpper` (60), "
    "with the same volume test. Every one of these comparisons is strict. An entry needs more than the signal: 60 bars behind it, no open position (the class never "
    "reverses), a bar that closes between 09:30:00 and 15:50:00 Central, both ends included, and `MinTimeBetweenTrades` (15) minutes since the last entry was sent, "
    "which bars of an hour or more always give. The order is a market order for one contract sent at that close, with a stop `RiskPerTradePoints` (10) points from "
    "that close and a target `RewardToRiskRatio` (2) times as far, 20 points. At each later close inside the entry hours the class looks at the open trade: once the "
    "close is `TrailingStopTrigger` (1) times the risk, 10 points, or more beyond the fill price, the stop moves to the fill price; from then on, whenever the close "
    "is more than that distance beyond the fill price, the stop moves to `TrailingStopDistance` (0.75) times the risk, 7.5 points, behind the close, and only ever "
    "towards the price. A trade ends at its stop, at its target or at the session's close, for which the class asks ten minutes early (433, 269 and 139 of the "
    "reference run's 841 trades).\n\n"
    "**The class has five halts, and in a back-test only one of them acts.** Before anything else at each close it stops entering, and closes an open trade, when "
    "`MaxDailyTrades` (4) entries have been sent on the calendar date, when the date's realized loss is `DailyLossLimit` ($600) or more, when "
    "`MaxConsecutiveLosses` (3) trades in a row have lost on the date, when the realized result is `TrailingDrawdownLimit` ($2,000) or more under its peak, or when "
    "the date's realized profit is above `ConsistencyTarget` (40) percent of a positive realized total. The cap on entries works: the class counts an entry when it "
    "sends the order. The reference run never reaches it (no date has more than three entries). The other four read realized results that the class updates in one "
    "place only, a branch of `OnExecutionUpdate` that runs when the execution's side is reported as Flat, and NinjaTrader's help guide gives that argument two "
    "possible values, Long and Short. So those results stay at zero. Two probe runs, laid out before they ran, confirm it for three of the four: the reference "
    "set-up with the drawdown limit at $500, and with the daily limit at $200 and the losing-streak limit at 2, each returned the reference run's trade list byte "
    "for byte, although that list has 826 entries after its realized result is $500 under its peak, 65 entries after a day's loss of $200 and one entry after two "
    "straight losses on its day; about the consistency test the list cannot speak. The author's protected build shows the same thing where its trade lists can "
    "show it: over 2023 to 2026 on NQ it keeps entering with its realized result $5,680 under its peak on 90-minute bars and $12,550 on 30-minute bars, which is "
    "more than the largest value the author's post gives the limit ($10,000), where the post says the halts work the same in a back-test and live. Whether they "
    "act in real time is not tested. The note written before the probe runs, and the result with its sources, are "
    "`evidence/studies/ATS_101v2_halt_design.md` and `evidence/studies/ATS_101v2_halt_result.md`.\n\n"
    "The grid varies the entry hours (from 07:30 or 09:30 to 13:50 or 15:50 Central), the stop (10 or 25 points on NQ; held at 5 points on ES, the smallest value "
    "the setting takes), the target (1, 2 or 3 times the stop), the two trailing settings, `LongRsiLower` (25, 40, 55) and `ShortRsiUpper` (45, 60, 75), on bars of "
    "60, 90 and 120 minutes. The grid first laid out also gave `DailyLossLimit` two values; it came out before the grid ran, when the probe runs had shown that the "
    "limit does not act (decisions, item 8).")

ALPHA_NOTES["120aEnhJuly"] = (
    "The signal is a clock time, not a pattern. The class buys once a day, at the close of the bar that carries the clock past `EntryHour`:`EntryMinute` (08:30:00 "
    "Central): the bar closes at or after that time, and the bar before it closed earlier than that time on the same calendar date. On the reference set-up's "
    "60-minute bars that is the bar that closes at 09:00 Central, and the order fills at the open of the next bar, 09:00 Central, half an hour after the cash open the "
    "entry time names; every one of the reference run's 2,028 entries is stamped on that bar. The class takes longs only, needs no open position and enters at most "
    "once per calendar date. The order is a market order for one contract, with a stop `StopAtrMult` (4) times ATR(`AtrPeriod` 14) under the signal bar's close and a "
    "target `TargetAtrMult` (1.5) times that ATR above it, both rounded to a tick and left where they are for the life of the trade. A trade ends at its stop, at its "
    "target or at the session's close (265, 1,092 and 671 of the reference run's trades), so none is held past the day's close. `FallbackStopTicks` and "
    "`FallbackTargetTicks` replace the two ATR distances only for an entry made in the first `AtrPeriod` bars of a run. The class never reads `MaxBarsInTrade`, "
    "`EnableShort`, `EnableRegimeFilter` or `RegimeEmaPeriod`: the replica keeps them so that its panel matches the author's. The grid varies the entry hour (07:30, "
    "08:30 or 09:30 Central), the ATR period (8, 14, 20), the stop (2 to 6 times ATR) and the target (0.75, 1.5 or 2.25 times ATR), on bars of 40, 60, 80 and 100 "
    "minutes. On another bar period the entry falls at another time of day, the first bar close at or after the entry time, so the bar period moves the entry as well "
    "as the ATR.")
ALPHA_NOTES["120aJune"] = (
    "The signal is a clock time, not a pattern. The class buys at the close of the first bar of a calendar date that closes at or after `EntryHour`:`EntryMinute` "
    "(08:30:00 Central) while it has no open position, at most once per calendar date. Unlike 120a Enhanced (July) it does not ask that the bar before closed earlier "
    "than that time, so the entry is not always the morning's. On a Sunday the first bar of the evening session qualifies: 405 of the reference run's 2,443 entries "
    "are made on a Sunday. And on a day whose morning finds the trade of the evening before still open, the class enters at a later close of that date, or in that "
    "date's evening. On the reference set-up's 60-minute bars, 1,779 entries are stamped on the bar that opens at 09:00 Central, 536 on the bar that opens at 18:00 "
    "(403 of them on a Sunday, 112 on a Monday) and the other 128 on other bars, 125 of them between those two. The class takes longs only. The order is a market order for one contract, with a stop "
    "`StopAtrMult` (4) times ATR(`AtrPeriod` 14) under the signal bar's close and a target `TargetAtrMult` (1.5) times that ATR above it, both rounded to a tick and "
    "left where they are for the life of the trade. A trade ends at its stop, at its target or at the session's close (333, 1,329 and 781 of the reference run's "
    "trades). An evening entry is held into the next day: 16.1% of the reference run's trades are held longer than ten hours, the longest 21 hours. "
    "`FallbackStopTicks` and `FallbackTargetTicks` replace the two ATR distances only for an entry made in the first `AtrPeriod` bars of a run. The grid varies the "
    "entry hour (07:30, 08:30 or 09:30 Central), the ATR period (8, 14, 20), the stop (2 to 6 times ATR) and the target (0.75, 1.5 or 2.25 times ATR), on bars of 40, "
    "60, 80 and 100 minutes.")
ALPHA_NOTES["3EnhFeb"] = (
    "The signal, at the close of every bar: long when PFE (polarized fractal efficiency of closes, `PFEPeriod` 14, `PFESmoothing` 10) is higher than at the bar "
    "before, short when it is equal or lower. There is no bar without a signal; the clock decides which signals the class may act on. With `UseSessionFilter` on, a "
    "bar that closes from 02:00 Central (`SessionStartTime`) may open longs only, from 04:00 (`FirstShortStartTime`) shorts only, from 08:30 "
    "(`BothDirectionsStartTime`) either, from 12:00 (`SecondLongStartTime`) longs only, from 14:00 (`SecondShortStartTime`) shorts only, and from 16:00 "
    "(`SessionEndTime`) to 02:00 nothing; each start is included and each end is not. An entry needs more than an allowed signal: 20 bars behind it, no position "
    "already on that side, fewer than `MaxDailyTrades` (20) entries filled on the calendar date, and the trades closed on that date not yet at a loss of "
    "`DailyLossLimit` ($1,000) or more together. Once that loss is reached the class sends no entry for the rest of the date; an open trade stays with its stop and "
    "its target. The class reads closed trades from NinjaTrader's own list, so this limit acts in a back-test. The order is a market order for one contract sent at "
    "that close, with a stop `StopLossTicks` (40) ticks and a target `TakeProfitTicks` (80) ticks from the fill; against a position on the other side it reverses "
    "it. A trade ends at its stop, at its target, by such a reversal or at the session's close (6,631, 3,630, 67 and 205 of the reference run's 10,533 trades). "
    "After a stop or a target the class is flat and the next allowed signal enters again, so one day brings several entries: 5.2 on average in the reference run, "
    "nine at the most, never the 20 of the cap. **Of the reference run's trades, 95.7% begin and end on one 88-minute bar**, where a back-test with Standard fills "
    "cannot know whether the stop or the target came first; that is the reason the final runs fill on one-minute bars, and it is why this strategy's grid figures "
    "deserve less trust than most. Two rules differ between a back-test and real time. The pause after `WinStreakPauseAfter` (3) winning trades in a row "
    "(`UseWinStreakPause`) counts winners in real time only, so no back-test here includes it. And in a back-test only, after a bar on which a reversal closed one "
    "trade, the trade it opened was stopped on that same bar and the bar traded beyond the closed trade's target, the class skips entries on the side of that bar's "
    "signal until it next enters or the date changes; the replica has this rule because the keyed build's back-test trade lists show it, and its cause inside "
    "NinjaTrader's order handling is not known (`independent-strategies/Strategy3EnhancedIndep.md`). The class never reads the settings of its four regime filters "
    "(volatility expansion, thin air, trend compression, stop cascade) or its chart switches. The grid varies the stop (40, 80 or 120 ticks on NQ), the target (80 "
    "or 160), the cap on entries (3 or 20), the daily loss limit ($500 or $1,000 on NQ) and each of the six clock times (its reference value or one hour away from "
    "it), on bars of 55, 88 and 135 minutes.")
ALPHA_NOTES["3EnhJuly"] = (
    "The signal, at the close of a bar: long when PFE (polarized fractal efficiency of closes, `PFEPeriod` 14, `PFESmoothing` 10) is higher than at the bar "
    "before, short when it is equal or lower. The class acts on it only at a bar that closes inside the window, 01:00:00 to 01:30:00 Central (`StartTime` included, "
    "`EndTime` not), and with 20 bars behind it. On the reference set-up's 32-minute bars exactly one bar a day closes there, the one that closes at 01:00, so the "
    "class makes one decision a day: every one of the reference run's 2,030 entries is filled at 01:00 Central, 1,036 of them long and 994 short. The order is a "
    "market order for one contract (`Quantity`); if a position on the other side were open it would reverse it. The reference set-up has neither stop nor target "
    "(`UseStopLoss` and `UseTakeProfit` are off), and the class does nothing outside the window: it never reads `FlattenAtWindowEnd`, which the replica keeps so that "
    "its panel matches the author's. So every trade of the reference run ends at the session's close, 16:00 Central on a full day, about fifteen hours after its "
    "fill: this strategy is one overnight position a day, taken on the side PFE last moved. Its reference set-up holds 99.8% of its trades longer than ten hours, "
    "so the rule on long holds does not bind here. The grid moves the window (a start every four hours from 01:00, an end from 01:30 to 21:30), switches the stop "
    "(40, 120 or 200 ticks on NQ) and the target (80, 240 or 400) on and off, and runs bars of 20, 26, 32, 42 and 53 minutes; a wider window lets the class decide "
    "at every bar close in it, and reverse.")
ALPHA_NOTES["131"] = (
    "The signal, at the close of a bar, compares the bar before it with the bar `SlopeComparisonBarsAgo` (2) bars back from the close: long when Force (the 14-bar "
    "exponential average of volume times the close's change over `ForceChangeBars`, 1, bar) and the MACD line (12, 26, 9) of the bar before are above zero and "
    "higher than on that earlier bar, its close is above that earlier bar's close, and its ADX(14) is `AdxThreshold` (30) or more; short on the mirror image, with "
    "the same ADX test. On top "
    "of that, `RequireOppositeDelta` asks that the last change between two closes inside the entry window, not counting the bar that just closed, went the other way: "
    "down for a long, up for a short. An entry also needs 40 bars behind it, no open position and a bar that closes inside the window, 21:30 to 01:30 Central (the "
    "start included, the end not).\n\n"
    "**With the reference set-up's numbers, that last test leaves two closes a night on which an entry can pass.** From the third close of a window on, the change "
    "it asks to be negative is the very change the signal asks to be positive (the close of the bar before against the close two bars back), so nothing passes. At "
    "the first close of a window the earlier change is the last one of the night before, and at the second it runs from the last close of the night before to the "
    "first of tonight. All 76 entries of the reference run are made at those two closes (41 and 35), fewer than ten a year. The order is a market order for one "
    "contract with a stop `InitialStopTicks` (200) ticks from the fill. At each later close the class closes the trade at market when Force or the MACD line of the "
    "bar before is lower than on that earlier bar (higher, for a short). All 76 trades of the reference run end that way, 66 of them one bar "
    "after the entry and none later than three. The class also closes a trade at the first close outside the window (`FlattenAtWindowEnd`), trails the stop "
    "`TrailDistanceTicks` (200) ticks behind the best price once a close is `TrailTriggerTicks` (200) ticks in profit, and closes at the session's close; none of "
    "the three ended a trade of the reference run.\n\n"
    "The grid varies the window (from 08:30 or 21:30 to 01:30, 08:30 or 15:30 Central), `FlattenAtWindowEnd`, the stop (100, 200 or 300 ticks on NQ), the two "
    "trailing settings, `ForceChangeBars` (1 or 2) and `SlopeComparisonBarsAgo` (2 or 3), on bars of 5 and 8 minutes. Two of these change more than a number. With "
    "`SlopeComparisonBarsAgo` at 3 the signal's change runs over two bars and the window's test over one, so both can pass at any close of the window: those "
    "sets can enter all through their window, where the reference set-up can enter only at its first two closes. And a window that starts and ends at 08:30 is no window at all to the "
    "class, so with `SlopeComparisonBarsAgo` at 2 those sets cannot trade.")

SIZE_NOTES = {"159": "The computed size is `BasePositionSize` times the regime's size factor (0.5 in the Mixed regime, the only one that enters), rounded up, then times the "
                     "volatility and RSI size factors (0.5 each when they apply), cut to a whole number, capped at `MaxPositionSize` and never below 1. The reference "
                     "set-up, every run here and the delivered class's defaults have `BasePositionSize` 1 and `MaxPositionSize` 1 (the replica's own default for the cap "
                     "is 3, and the delivered file sets it back to 1), so every order is one contract. A larger size needs both settings raised; read from the code and not "
                     "run: with both at 10 an order is 5 contracts, 2 when one of the two factors applies and 1 when both do.",
              "210B": "`MaxPyramidContracts` (default 1) caps the whole position that such one-contract orders build."}


def quantities(rid):
    """{quantity: number of trades} of a run's trade list."""
    import sel
    return {int(k): int(v) for k, v in sel.read_trades(rid)["qty"].value_counts().items()}


def study_bars(e, o):
    """The bar periods the saved study covers; raises when it is not every bar period of the strategy's grid."""
    have = sorted(int(float(b)) for b in ((o.get("marginal") or {}).get("BarMinutes") or {}))
    want = sorted(int(b) for b in e["bar_values"])
    if not have and len(want) == 1:
        return want
    if o.get("design_note"):     # a second grid has its own bar periods (the script that studies it checks them)
        return have
    if have != want:
        raise ValueError(f"{e['id']}: the study covers the bar periods {have}, the grid has {want}")
    return have


LONG_HOLD = 600   # minutes: a trade held longer than this spans more than one cash session


# how a second grid's note came to be written, where "before its runs" alone would not be exact
NOTE_LABEL = {"159": "The note written with the second grid: laid out before its runs, with an addendum written during its first run and before any result of the stage was read",
              "210B": "The note written with the longer-bar grid, before any optimizer run of 210B"}


def profile(rid):
    """Holding times and where the profit falls, from a run's trade list (the Analyzer's profit, before model costs)."""
    import sel
    d = sel.read_trades(rid)
    if not len(d):
        return None
    import numpy as np
    mins = (d["t_out"] - d["t_in"]).dt.total_seconds() / 60.0
    long = mins > LONG_HOLD
    by = d.groupby(d["t_out"].dt.year)["profit"].sum()
    y = int(by.idxmax())
    return {"trades": int(len(d)), "median": float(mins.median()), "p90": float(np.sort(mins.values)[int(np.ceil(0.9 * len(mins))) - 1]), "long": int(long.sum()),
            "long_profit": float(d.loc[long, "profit"].sum()), "total": float(d["profit"].sum()), "best_year": y, "best_year_profit": float(by.loc[y])}


def profile_md(r):
    """r: [(label, instrument, run id)] -> the table (NQ and ES rows)."""
    L = ["| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | "
         "Year with the most profit: its profit / of all years |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for label, inst, rid in r:
        if inst not in ("NQ", "ES") or not mkreport.usable(rid):
            continue
        p = profile(rid)
        if p is None:
            continue
        L.append(f"| {label} | {inst} | {p['trades']:,} | {p['median']:,.0f} | {p['p90']:,.0f} | {p['long']:,} | {mkreport._money(p['long_profit'])} / {mkreport._money(p['total'])} | "
                 f"{p['best_year']}: {mkreport._money(p['best_year_profit'])} / {mkreport._money(p['total'])} |")
    return "\n".join(L)


def repeats_md(e, stage):
    """A paragraph for a grid in which many sets returned the result of another set on the same instrument and bar period (a
    size varied while its switch is off, a limit that is never reached). '' when fewer than a tenth of the sets repeat
    another, for a family of sets (s1c, s2c), or when the runs are not here."""
    if not stage or stage[:2] not in ("s1", "s2"):
        return ""
    family = stage not in ("s1", "s2")        # a study on part of a grid, or with another rule on the same grid: the grid is what repeats
    stage = stage[:2]
    sys.path.insert(0, f"{S}/opt") if f"{S}/opt" not in sys.path else None
    import dead_axes
    sets = distinct = 0
    axes = {}
    for inst in ("NQ", "ES"):
        try:
            by_bar = atsrun.spec_ids(e, inst, stage)
        except (OSError, ValueError, KeyError):
            return ""
        for ids in by_bar.values():
            rs = []
            for rid in ids:
                if not os.path.exists(f"{dead_axes.RUNS}/{rid}/iterations.csv"):
                    return ""
                rs += dead_axes.rows(rid)
            a = dead_axes.audit_rows(rs)
            if a is None:
                return ""
            uniq = {tuple(sorted(p.items())): sig for p, sig in rs}
            sets += len(uniq)
            distinct += len(set(uniq.values()))
            for name, (same, groups, _) in a[1].items():
                x = axes.setdefault(name, [0, 0])
                x[0] += same
                x[1] += groups
    if not sets or distinct > 0.9 * sets:
        return ""
    named = sorted(((v[0] / v[1], k, v) for k, v in axes.items() if v[1] and v[0] >= 0.25 * v[1]), reverse=True)[:4]
    why = ""
    if named:
        why = (" The settings that most often changed nothing: " + _join(f"`{k}` (the same result in {v[0]:,} of the {v[1]:,} groups of sets that differ only in it)"
                                                                        for _, k, v in named)
               + ".")
    which = ("this grid" if not family else "the second grid, which this study's sets come from" if stage == "s2" else "the grid, which this study's sets come from")
    return (f"*Repeated results.* The {sets:,} sets of {which}, counted over both instruments and every bar period, returned {distinct:,} different results: a set "
            "whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets "
            f"never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes.{why} "
            "The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a "
            "set's neighbours makes that set look steadier than a neighbour that differs would.")


def study_head(e, t, stage, o, what="How the settings were chosen"):
    bars = study_bars(e, o)
    parent = f"{S}/opt/reports/ATS_{t}_s2.json"
    if stage == "s2c" and os.path.exists(parent):     # the family's sets come from the second grid, which ran on more bar periods
        bars = study_bars(e, json.load(open(parent)))
    kept = ""
    if isinstance(o.get("restricted_to"), str):
        what_sets = o["restricted_to"]
        kept = (f", kept to the {o['n_sets']:,} of its {o['parent_sets']:,} sets " + (what_sets[len("the sets "):] if what_sets.startswith("the sets ") else "that are " + what_sets))
    elif o.get("restricted_to"):
        kept = (f", kept to the {o['n_sets']:,} of its {o['parent_sets']:,} sets that leave "
                + _join(f"`{s}` at {mkreport._v(v)}" for s, v in o["restricted_to"].items()) + ", the reference set-up's value"
                + (f", and have a trading window of at most {o['restricted_window_hours']:g} hours" if o.get("restricted_window_hours") else ""))
    return (f"**{what}** (study `ATS_{t}_{stage}`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; "
            f"{'the second grid' if stage.startswith('s2') else 'one grid'}, run on NQ and on ES on {'bars of ' + _join(str(b) for b in bars) + ' minutes' if len(bars) > 1 else f'{bars[0]}-minute bars'}, the bar period "
            f"counted as one more setting{kept}; the study's choice is the eligible set with the highest neighbourhood average):")


INDEX_GAIN = 0.10


def per_index_md(e, ch, plist, cand, ref):
    """Where another tested candidate (the reference set-up included; candidates barred by the holding rule not) scores at least INDEX_GAIN more on one index than the delivered settings, judged on the mean of the
    mini and the micro. The delivered settings are not changed by it: they stay the choice over NQ and ES together."""
    if not ch.get("scores"):
        return []
    blocked = set(ch.get("carries") or {})
    names = [n for n in ch["scores"] if n in ("reference", ch["chosen"]) or n not in blocked]
    use = markets_of(e, names)

    def index_score(n, idx):
        v = [sum(mkreport.norm_sharpes(mkreport.evaluate(atsfinal.run_id(e, n, m)))) / 2 for m in use[idx]]
        return sum(v) / len(v)
    L = []
    for idx, fam in (("NQ", "NQ and MNQ"), ("ES", "ES and MES")):
        sc = {n: index_score(n, idx) for n in names}
        n = max(sc, key=sc.get)
        if n == ch["chosen"] or sc[n] - sc[ch["chosen"]] < INDEX_GAIN:
            continue
        figs = []
        for i in (idx, "M" + idx):
            ra, rb = atsfinal.run_id(e, ch["chosen"], i), atsfinal.run_id(e, n, i)
            if all(mkreport.usable(r) and not mkreport.none_priced(r) for r in (ra, rb)):
                a, b = mkreport.evaluate(ra)["sel"], mkreport.evaluate(rb)["sel"]
                figs.append(f"{i} {mkreport._money(b['usd/day'])} a day, Sharpe {mkreport._num(b['sharpe'])} (delivered {mkreport._money(a['usd/day'])}, {mkreport._num(a['sharpe'])})")
        c = dict(ref) if n == "reference" else dict(candidate(e, n)[idx])
        dflt = dict(ref, **{k: v for k, v in (cand["NQ"] if ch["chosen"] != "reference" else ref).items()})
        bar = int(c.get("BarMinutes", e["bar_value"]))
        types = {p["name"]: p for p in plist}
        diff = [k for k in differing(plist, dflt, c) if k in types]
        L.append(f"- **{fam}: " + ("the reference set-up" if n == "reference" else f"candidate `{n}`") + f"** scores {mkreport._num(sc[n])} against {mkreport._num(sc[ch['chosen']])} for the delivered settings"
                 + (": " + "; ".join(figs) if figs else "") + f". To run it there: {bar}-minute bars"
                 + (", and set " + ", ".join(f"`{k}` = {mkreport._vp(types[k], c[k])}" for k in diff) + " (the class's other defaults stay)." if diff else ", the class's defaults."))
    if not L:
        return []
    return ["**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized "
            f"Sharpe ratios of the whole history and of 2024-26), another candidate scores at least {INDEX_GAIN:.2f} more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the "
            "history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:", ""] + L + [""]


def section(ident, ch):
    e = atsrun.entry(ident)
    t = atsrun.tag(e)
    name = ch["chosen"]
    cand, ref = candidate(e, name), atsfinal.reference(e)
    plist_all = plist_of(e)
    plist = live_plist(e, plist_all)          # the tables and lists of settings leave out what the class never reads
    L = [f"### Strategy {e['id']}: `{e['cls']}`", "", ch["verdict"], "",
         f"*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* {ALPHA_NOTES.get(t, e['alpha'])}",
         "", parity_md(e), ""]
    import probes_ats
    if probes_ats.md(t):
        L += [probes_ats.md(t), ""]
    alt = ch.get("alternative")
    e = dict(e, size_note=SIZE_NOTES.get(t, ""))
    L += [size_md(e), ""]
    if e.get("id") == "101v2":
        L += ["*Needs:* the indicator `VWAPx.cs` of [optimized-originals/indicators](../optimized-originals/indicators/VWAPx.cs) compiled in the platform: the author's open indicator, its class renamed from `VWAP` to `VWAPx` and nothing else changed. "
              "The study's runs read the indicator by the name `VWAP`, which on the test machine belongs to the keyed package; six of them repeated with the open one (these settings on the four markets, the reference set-up on NQ and ES) have the same trade lists, 3,805 trades.", ""]
    elif e.get("extra_files"):
        L += ["*Needs:* " + " and ".join(f"`{os.path.basename(f)}`" for f in e["extra_files"]) + " compiled in the platform (\"Installing and running\").", ""]
    if name != "reference":
        bar = ("Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting)", str(e["bar_value"]),
               str(int(cand["NQ"].get("BarMinutes", e["bar_value"]))), str(int(cand["ES"].get("BarMinutes", e["bar_value"]))))
        L += ["**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):", "",
              mkreport.settings_md(t, cand, display=False, base=ref, plist=plist, labels=("Reference set-up", "Delivered"),
                                   extra_rows=[bar] if len({bar[1], bar[2], bar[3]}) > 1 else ()), ""]
        hidden = [n for n in unused_settings(e, plist_all) if n in differing(plist_all, ref, cand["NQ"]) + differing(plist_all, ref, cand["ES"])]
        if hidden:
            L += [f"Not in this table: {_join(f'`{n}`' for n in hidden)}. The class's code never reads "
                  f"{'it' if len(hidden) == 1 else 'them'} (the replica keeps {'it' if len(hidden) == 1 else 'them'} so that its panel matches the author's build), so the "
                  f"value{'s' if len(hidden) != 1 else ''} the runs carried, scaled for ES like every tick distance, change nothing and need not be set.", ""]
    else:
        L += [f"The class's defaults are the reference set-up ({e['bar_value']}-minute bars).", ""]
    r = rows(e, "reference", "Reference set-up") + (rows(e, name, "**Delivered**") if name != "reference" else [])
    if alt:
        r += rows(e, alt, f"Alternative (`{alt}`)")
    cap_alt = ch.get("cap_alt")
    if cap_alt:
        r += rows(e, cap_alt, f"Capacity alternative (`{cap_alt}`)")
    odd = {rid: q for _, _, rid in r if mkreport.usable(rid) for q in [quantities(rid)] if set(q) != {1}}
    if odd:
        L += ["**These are not one-contract trade lists.** Trades by quantity: "
              + "; ".join(f"`{rid}`: " + ", ".join(f"{n:,} of {k}" for k, n in sorted(q.items())) for rid, q in odd.items())
              + ". Where a table below says \"one contract\", read \"the class's own sizing at its defaults\".", ""]
    res, yrs, unpriced = unpriced_rows(r, mkreport.results_md(r), mkreport.years_md(r))
    L += ["**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):", "",
          res, ""] + ([unpriced, ""] if unpriced else []) + ["Net profit by calendar year (Sharpe ratio in brackets):", "", yrs, ""]
    L += ["**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; "
          "the year is the year a trade ended):", "", profile_md(r), ""]
    stage = ch.get("stage")
    p = f"{S}/opt/reports/ATS_{t}_{stage}.json"
    if stage and os.path.exists(p):
        o = json.load(open(p))
        L += [study_head(e, t, stage, o), "", mkreport.evidence_md(o, stages=stage.startswith("s2"), chosen="the study's choice"), ""]
        if repeats_md(e, stage):
            L += [repeats_md(e, stage), ""]
        if stage.startswith("s2"):
            L += [f"The first grid's study is `evidence/studies/ATS_{t}_s1.txt`; its choice is candidate `s1` in the table of candidates below.", ""]
        p2 = f"{S}/opt/reports/ATS_{t}_s2.json"
        if not stage.startswith("s2") and os.path.exists(p2):
            o2 = json.load(open(p2))
            twin = ch.get("second_stage") == "s2"
            L += [study_head(e, t, "s2", o2, what="What the second grid found"), "",
                  ("The second grid's choice is the delivered set again." if twin and name != "reference" else
                   "The second grid's choice is candidate `s2` in the table of candidates below.") + " The figures below are that grid's own.", "",
                  mkreport.evidence_md(o2, stages=True, chosen="the second grid's choice"), ""]
            if repeats_md(e, "s2"):
                L += [repeats_md(e, "s2"), ""]
    if e.get("notes"):
        L += ["*The note written with the grid, before the runs (quoted as written; paths are in the archive):* \"" + e["notes"].replace("/mnt/data/ats-strategies/", "").strip() + "\"", ""]
    d2 = f"{S}/opt/ats/{t}_s2_design.md"
    if os.path.exists(d2):
        L += [f"*{NOTE_LABEL.get(t, 'The note written with the second grid, before its runs')} (quoted as written):*", ""] + ["> " + x if x.strip() else ">" for x in open(d2).read().strip().split("\n")] + [""]
        c2 = f"{S}/opt/ats/{t}_s2_corrections.md"
        if os.path.exists(c2):
            L += ["*Corrections to that note.* " + open(c2).read().strip(), ""]
    dh = f"{S}/opt/ats/{t}_s2h_design.md"
    if os.path.exists(dh):
        L += ["*The note written with the second grid inside the holding family, before its runs (quoted as written):*", ""] + ["> " + x if x.strip() else ">" for x in open(dh).read().strip().split("\n")] + [""]
    for n in ch.get("notes", []):
        L.append(f"- {n}")
    if ch.get("notes"):
        L.append("")
    for a_name, a_title, a_stage, a_notes, why in (
            (alt, "Alternative", ch.get("alt_stage"), ch.get("alt_notes", []),
             ("It scores higher on the final comparison than the delivered settings and is not the default because it holds trades longer than ten hours, which the "
              "reference set-up does not: that is the test of \"The holding rule\", and it applies although none of these trades runs into the next calendar day."
              if ch.get("alt_kind") == "long" else
              "It scores higher on the final comparison than the delivered settings and is not the default because it carries trades overnight, which the reference set-up "
              "does not (\"The holding rule\").")),
            (cap_alt, "Capacity alternative", ch.get("cap_alt_stage"), ch.get("cap_alt_notes", []),
             "It is not the default because the delivered settings have the higher final score. It is shown because it earns more at its strict size in the cost model, "
             "the smaller of its participation-limit size and its most profitable size searched (\"Capacity alternatives\"; table \"Size\" below).")):
        if not a_name:
            continue
        ac = candidate(e, a_name)
        dflt = dict(ref, **{k: v for k, v in (cand["NQ"] if name != "reference" else ref).items() if k != "BarMinutes"})    # the delivered class's defaults
        dbar = int((cand["NQ"] if name != "reference" else ref).get("BarMinutes", e["bar_value"]))
        abar = ("Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting)", f"{dbar} (delivered, NQ and MNQ)",
                str(int(ac["NQ"].get("BarMinutes", e["bar_value"]))), str(int(ac["ES"].get("BarMinutes", e["bar_value"]))))
        L += [f"**{a_title} (not the class's default): candidate `{a_name}`.** {why} "
              f"Its rows in the tables above are labeled \"{a_title}\". To run it, start from the class's defaults, which are the delivered version's values for NQ and MNQ, "
              "set the values below in the strategy's dialog and use the bar period shown. The table lists every setting in which this candidate differs from those defaults "
              "on either instrument family, so it also lists settings that go back to the reference set-up's value:", "",
              mkreport.settings_md(t, ac, display=False, base=dflt, plist=plist, labels=("Class default", a_title), extra_rows=[abar]), ""]
        pa = f"{S}/opt/reports/ATS_{t}_{a_stage}.json"
        if a_stage and a_stage != stage and os.path.exists(pa):
            oa = json.load(open(pa))
            L += [study_head(e, t, a_stage, oa, what=f"How the {a_title.lower()} was chosen"), "",
                  mkreport.evidence_md(oa, stages=str(a_stage).startswith("s2"), chosen="the study's choice"), ""]
        elif a_stage and a_stage == stage:
            L += [f"It comes from the study shown above (`ATS_{t}_{a_stage}`).", ""]
        for n in a_notes:
            L.append(f"- {n}")
        if a_notes:
            L.append("")
    sc = scores(e)
    if sc:
        L += ["**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of "
              "the whole history and of 2024-2026, half each; \"reference\" is the reference set-up):", "",
              "| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |", "|---|---:|---:|---:|"]
        for nm, d in sorted(sc.items(), key=lambda kv: -kv[1]["F"]):
            L.append(f"| {nm}{' (delivered)' if nm == name else ' (alternative)' if nm == alt else ' (capacity alternative)' if nm == cap_alt else ''} | {mkreport._num(d['F'])} | {mkreport._num(d['NQ'][0])} / {mkreport._num(d['NQ'][1])} | {mkreport._num(d['ES'][0])} / {mkreport._num(d['ES'][1])} |")
        L.append("")
        allc = atsfinal.load(e)
        twins = {}
        pt = f"{S}/opt/final/ATS_{t}_same.json"
        if os.path.exists(pt):
            twins = json.load(open(pt))
        L += [f"Each candidate's settings where they differ from the reference set-up's ({e['bar_value']}-minute bars). To set one of them in the strategy's dialog, start "
              "from the reference set-up's values (the first column of \"What changed against the reference set-up\" above) and not from the class's defaults, which are "
              "the delivered version's; a setting not named in a line is at the reference set-up's value "
              "(a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):", ""]
        seen_lines = {}
        for nm, _ in sorted(sc.items(), key=lambda kv: -kv[1]["F"]):
            if nm == "reference" or nm not in allc:
                continue
            line = settings_line(e, plist, ref, allc[nm])
            if line in seen_lines:
                L.append(f"- `{nm}`: the same settings as `{seen_lines[line]}` (two studies chose one set, so these are two runs of one back-test).")
                continue
            seen_lines[line] = nm
            L.append(f"- `{nm}`: {line}.")
        for nm, tw in sorted(twins.items()):
            L.append(f"- `{nm}` has no run of its own: its study chose the set that `{tw}` is.")
        L.append("")
    try:
        L += per_index_md(e, ch, plist, cand, ref)
    except Exception as err:
        L += [f"*The index by index comparison could not be printed ({type(err).__name__}).*", ""]
    cap = mkreport.capacity_md(rows(e, name, "Delivered" if name != "reference" else "Reference set-up") + (rows(e, alt, f"Alternative (`{alt}`)") if alt else []) + (rows(e, cap_alt, f"Capacity alternative (`{cap_alt}`)") if cap_alt else []))
    if cap.count("\n") > 1:
        L += ["**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill "
              "leaves at market and can be spread over later opens.", "", cap, ""]
    return "\n".join(L)


if __name__ == "__main__":
    out = sys.argv[1]
    rep = write_classes(out)
    print(json.dumps(rep, indent=1))
    if "--classes-only" not in sys.argv:
        ch = choices()
        body = "\n\n".join(section(i, c) for i, c in ch.items() if not i.startswith("_"))
        open(f"{out}/_sections_ats.md", "w").write(body + "\n")
        print("sections:", len(body), "chars")
