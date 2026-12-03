"""Catalogue pages of the ATS author's own open-source strategy classes.

    python3 -B catalogue_orig.py            write independent-strategies/catalogue/ (README.md and one page per strategy
                                            number) and opt/catalogue/orig_index.md (the section catalogue_ats.py embeds)
    python3 -B catalogue_orig.py --check    say what is there and what is missing; write nothing

What a page holds for each class: names, version, files, a description written from its source (opt/orig/accepted/desc),
the author's published figures (the simulated forward test saved from atsforwardtest.com and the rows of the author's
result sheets and posts that name the class), the back-test made here on 2026-11-17 at the code defaults, and the state
and result of the optimization study. Figures of the author are labeled as the author's; nothing here is a live result.
"""
import collections
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
for _p in (HERE, S + "/opt/lib", S + "/opt", S + "/opt/atsopt"):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from catalogue_common import desc_block, link, plain, when   # noqa: E402

REPO = "/mnt/data/ats-strategies"
OUT = REPO + "/independent-strategies/catalogue"
O = S + "/opt/orig"
B = "/mnt/data/ats-strategies-backtests/2026-11-17"
INDEX = S + "/opt/catalogue/orig_index.md"
SAVED = "2026-11-17"            # forwardtest/README.md: the day the forward-test site was saved
PRIVATE = re.compile(r"account|licen|key|mail|user", re.I)
EXCLUDED = {"ShowcaseFeed": "writes a file for the author's showcase website and sends no orders (its own Description says so)"}
STAGE_TEXT = {None: "waiting for its set-up to be written", "accepted": "set-up written and reviewed; waiting for the compile check",
              "compiled": "compiles; waiting to be installed on the test machine", "compile_error": "the Optimized copy does not compile yet",
              "deployed": "installed; the trade-list comparison with the author's class is queued",
              "parity_es": "installed; the trade-list comparison is being repeated on ES",
              "stage1": "identical to the author's class at the reference set-up; the search is running",
              "finals": "search finished; the final comparison runs are queued", "decided": "decided",
              "hold": "a first decision is on hold while a second search runs",
              "not_listed": "the Optimized copy is not accepted by NinjaTrader yet", "parity_differs": "the Optimized copy's trades differ from the author's class; being corrected",
              "parity_vacuous": "the reference set-up makes too few trades for a comparison; set aside for a look",
              "parity_unusable": "the comparison run could not be used; being repeated", "step_failed": "the study stopped with an error; set aside for a look",
              "decide_failed": "the decision step stopped with an error; set aside for a look"}



def month_note(s):
    """An added contract's month (2026-12-01): the delivered classes take it from the chart (ZN, GC, CL: NinjaTrader's current contract); the study's copies named 12-26."""
    def f(m):
        how = "NinjaTrader's current contract" if m.group(1) in ("ZN", "GC", "CL") else "the chart's contract month"
        return f"Adds another instrument: {m.group(1)} ({how} in the delivered class; {m.group(2)} in the study's copy)"
    return re.sub(r"Adds another instrument: ([A-Z0-9]{1,4}) (\d\d-\d\d)", f, s)

def jload(p, default=None):
    try:
        return json.load(open(p, encoding="utf-8"))
    except (OSError, ValueError):
        return default


def money(x):
    try:
        v = float(str(x).replace("$", "").replace(",", ""))
    except ValueError:
        return str(x)
    return f"{'-' if v < 0 else ''}${abs(v):,.0f}"


def num(x, nd=0):
    try:
        return f"{float(x):,.{nd}f}"
    except (TypeError, ValueError):
        return "" if x in (None, "") else str(x)


def natural(k):
    return [(0, int(t), "") if t.isdigit() else (1, 0, t.lower()) for t in re.findall(r"\d+|\D+", str(k))]


# ------------------------------------------------------------------ sources
def worklist():
    return jload(O + "/worklist.json", [])


def page_key(w, entry):
    if entry and str(entry.get("number") or "").strip():
        return str(entry["number"]).strip()
    m = re.match(r"Strategy(\d+[a-z]?)(?:v\d)?(?:_[A-D])?_Enhanced$", w["cls"])
    if m:
        return m.group(1)
    ns = [n for n in (w.get("numbers") or []) if n]
    return ns[0] if len(ns) == 1 else (ns[0] if ns and not w.get("pack") and len(ns) < 3 else "other")


def book():
    p = REPO + "/forwardtest/book.csv"
    return [dict(r, _line=i + 2) for i, r in enumerate(csv.DictReader(open(p, encoding="utf-8")))]


def recipes():
    by = collections.defaultdict(list)
    p = B + "/data/recipes/recipes.jsonl"
    if not os.path.exists(p):
        return by
    for line in open(p, encoding="utf-8"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("class"):
            by[r["class"]].append(r)
    for r in jload(S + "/opt/catalogue/author_rows_manual.json", []) or []:      # results the parser did not match (found by the review of 2026-11-29; read from the posts and their images by hand)
        by[r["cls"]].append(r)
    return by


def loc_text(loc):
    if isinstance(loc, dict):
        p, ln = loc.get("path"), loc.get("line") or loc.get("row")
        return f"{p}:{ln}" if p and ln else (p or "")
    return str(loc or "")


def loc_path(loc):
    t = loc_text(loc)
    return re.sub(r":[\w!$:.-]*$", "", t) if t else ""


def doc_of(r):
    """The document a row of the author's sheets comes from (the archived file's path)."""
    loc, doc = r.get("loc"), str(r.get("doc") or "")
    if isinstance(loc, dict) and loc.get("path"):
        return loc["path"]
    return doc if "/" in doc else (doc or str(loc or ""))


def source_cell(r):
    """Where a row of the author's sheets stands: `path:line`, or the document with the sheet and row. Nothing else of the
    parser's location text is printed (it can carry labels of the author's sheet, such as simulated account names)."""
    loc, doc = r.get("loc"), str(r.get("doc") or "")
    if isinstance(loc, dict) and loc.get("path"):
        return f"`{loc['path']}:{loc['line']}`" if loc.get("line") else f"`{loc['path']}`"
    path = doc if "/" in doc else ""
    m = re.match(r"sheet '([^']*)' row (\d+)", str(loc or ""))
    if m and path and not PRIVATE.search(m.group(1)):
        return f"`{path}`, sheet \"{plain(m.group(1))}\", row {m.group(2)}"
    m = re.match(r"line (\d+)\b", str(loc or ""))
    if m and path:
        return f"`{path}:{m.group(1)}`"
    return f"`{path}`" if path else ""


def metric(m, key, fmt):
    v = m.get(key)
    if v in (None, ""):
        return ""
    s = str(v).strip()
    neg = s.startswith("(") and s.endswith(")") or s.startswith("-")
    try:
        x = abs(float(re.sub(r"[$,()%\s-]", "", s)))
    except ValueError:
        return plain(s)
    x = -x if neg else x
    return money(x) if fmt == "money" else (f"{x:,.2f}" if fmt == "ratio" else f"{x:,.0f}")


# ------------------------------------------------------------------ blocks of a class entry
def parity_line(cls):
    """What the trade-list comparison with the author's class was: market, bars, period, fills, slippage (from the runs' own records)."""
    try:
        import atsrun
        import parity
        e = atsrun.entry("o-" + cls)
        stt = json.load(open(f"{S}/opt/orig/state/{cls}.json")) if os.path.exists(f"{S}/opt/orig/state/{cls}.json") else {}
        if "looser settings" in str(stt.get("note")) and stt.get("parity_trades"):      # 77c A and B: hardly a trade at the reference set-up
            first = f"{stt['parity_trades_nq']} identical trade on NQ" if stt.get("parity_trades_nq") else "no trade in either class on NQ"
            return (f"- **Comparison with the author's class:** at the settings of the first line above {first}, which shows little; at looser settings, chosen for this comparison alone, {stt['parity_trades']:,} identical trades, with NinjaTrader's Standard fills. It shows that the copy is the "
                    "author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).")
        for inst in ("NQ", "ES"):
            a, b = atsrun.parity_ids(e, inst)
            m = parity.meta(a)
            if m is None or parity.meta(b) is None:
                continue
            same, na, nb = parity.compare(a, b, quiet=True)
            if not same:
                continue
            act = m.get("settings_actual") or {}
            slip = next((v for k, v in act.items() if k.endswith("_Slippage")), None)
            return (f"- **Comparison with the author's class:** {na:,} identical trades on {inst}, {m.get('bar_value')}-{str(m.get('bar_type') or 'Minute').lower()} bars, {m.get('from')} to {m.get('to')}, at the settings of the "
                    f"first line above, with NinjaTrader's {m.get('fill_resolution') or 'Standard'} fills" + (f" and the class's own slippage setting ({slip} tick{'s' if str(slip) != '1' else ''})" if slip is not None else "")
                    + ". It shows that the copy is the author's class; the study's figures below come from other runs ("
                    + ("Standard fills too" if e.get("fill") == "Standard" else "one-minute fills") + ", slippage 0, modeled costs, the reference set-up of the study"
                    + (", with " + ", ".join(f"`{k}` {v}" for k, v in e["base_settings"].items()) + " in the Analyzer" if e.get("base_settings") else "") + ").")
    except Exception:
        return None
    return None


def version_of(w):
    c = w["cls"]
    if w.get("pack"):
        m = re.match(r"(?:Auto)?Strategy(\d+[a-z]?)(v\d)?(?:_([A-D]))?_Enhanced$", c)
        dep = f", deployment {m.group(3)}" if m and m.group(3) else ""
        return f"\"Enhanced\" build of the author's 2026 forward-test package (v4){dep}"
    if re.search(r"rev(ersed)?$", c, re.I):
        return "reversed version"
    m = re.search(r"v(\d)$", c)
    if m:
        return f"version {m.group(1)}"
    if c.endswith("CT"):
        return "Central-time copy"
    return "the author's release"


def forward_rows(key, classes, bk):
    autos = {m.group(1) for c in classes for m in [re.match(r"AutoStrategy(\d+)", c)] if m}
    rows = [r for r in bk if (r["series"] == "ATS" and key.lower() in (r["ats_id"].lower(), (r["ats_id"] + r["variant"]).lower()))
            or (r["series"] != "ATS" and r["variant"] in autos)]
    return rows


def forward_block(rows, key=None):
    if not rows:
        return ["The forward-test table saved on " + SAVED + " has no deployment of this strategy number.", ""]
    L = ["| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |",
         "|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for r in sorted(rows, key=lambda r: -float(r["net"] or 0)):
        L.append(f"| {r['name']} | {r['instrument']} | {r['stage']} | {r['status']} | {r['days_running']} | {num(r['closed_trades'])} | {r['win_rate_pct']} | "
                 f"{r['profit_factor']} | {money(r['net'])} | {money(r['net_per_day'])} | {money(r['worst_stretch'])} |")
    lines = ", ".join(str(r["_line"]) for r in sorted(rows, key=lambda r: r["_line"]))
    match = "Deployments are matched to classes by the strategy number only: the site does not say"
    if key and all(r["series"] == "ATS" and r["variant"] and (r["ats_id"] + r["variant"]).lower() == key.lower() for r in rows):
        match = "The book identifies the deployment by strategy number and variant. It does not say"
    L += ["", f"The author's simulation on live market data, before costs, as saved on {SAVED} (`forwardtest/book.csv`, line{'s' if len(rows) > 1 else ''} {lines}). "
              "The evidence stage says how much evidence there is, not how good a strategy is. \"Auto Strategy\" rows are the AI Generate numbering. "
              f"{match} which version ran, with which settings, or how many copies.", ""]
    return L


def recipe_block(cls, rec):
    rows = rec.get(cls) or []
    if not rows:
        return ["No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)", ""]
    kinds = collections.Counter(r.get("kind") or "other" for r in rows)
    docs = collections.Counter(doc_of(r) for r in rows)
    L = [f"{len(rows)} row{'s' if len(rows) != 1 else ''} of the author's own result sheets and posts name this class "
         f"({', '.join(f'{n} {k.replace(chr(95), chr(32))}' for k, n in kinds.most_common())}), in {len(docs)} document{'s' if len(docs) != 1 else ''}. "
         + ("The back-tests are from the October 2022 release chart. The forward-test figures are parsed rows, including republications of the same result."
          if cls == "Strategy56c" else "They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.")]

    def netv(r):
        try:
            return float(str((r.get("metrics") or {}).get("net_profit")).replace("$", "").replace(",", "").replace("(", "-").replace(")", ""))
        except ValueError:
            return None
    withnet = [r for r in rows if netv(r) is not None]
    # the most recent test window first; within a document the row with the highest net result
    best = {}
    for r in withnet:
        k = (doc_of(r), r.get("instrument"), r.get("bar_type"), r.get("bar_value"))
        if k not in best or netv(r) > netv(best[k]):
            best[k] = r
    order = {"backtest": 0, "optimization": 1, "other": 2, "forward_test": 3}
    def count(r):
        try:
            return round(float(re.sub(r"[^0-9.]", "", str((r.get("metrics") or {}).get("trades") or ""))))
        except ValueError:
            return None
    three = lambda r: re.sub(r"[^A-Z]", "", str(r.get("instrument") or "").upper())[:3]   # noqa: E731
    bar_of = lambda r: (str(r.get("bar_value") or ""), str(r.get("bar_type") or "").lower())   # noqa: E731
    def repeated_56c(r):
        # Three publications of the March 2023 contract omit the trade count (review b02).
        return (cls == "Strategy56c" and r.get("kind") == "forward_test" and r.get("instrument") == "NQ"
                and r.get("contract") == "03-23" and netv(r) == 34650)
    pick = []                                       # [row shown, sources of the same result in other documents]
    for r in sorted(best.values(), key=lambda r: (order.get(r.get("kind"), 2), [-ord(c) for c in str(r.get("window_to") or "")], -netv(r))):
        hit = next((g for g in pick if count(r) is not None and count(g[0]) == count(r) and abs(netv(g[0]) - netv(r)) < 0.005 and (three(g[0]) == three(r) or not three(g[0]) or not three(r))
                    and (bar_of(g[0]) == bar_of(r) or not bar_of(g[0])[0] or not bar_of(r)[0])), None)
        if hit is None and repeated_56c(r):
            hit = next((g for g in pick if repeated_56c(g[0])), None)
        if hit:                                     # the same result printed in another document (a public copy of a subscriber sheet, a text and a sheet): one row, every source
            hit[1].append(source_cell(r))
            hit[0] = dict(hit[0], instrument=hit[0].get("instrument") or r.get("instrument"), bar_value=hit[0].get("bar_value") or r.get("bar_value"), bar_type=hit[0].get("bar_type") or r.get("bar_type"))
            continue
        pick.append([r, []])
    limit = 6 + kinds["backtest"] if cls == "Strategy56c" else 6
    pick = pick[:limit]
    if pick:
        L += ["", "| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |", "|---|---|---|---|---:|---:|---:|---:|---|"]
        for r, also in pick:
            m = r.get("metrics") or {}
            win = " to ".join(x for x in (r.get("window_from"), r.get("window_to")) if x) or (r.get("time_window") or "")
            bars = " ".join(str(x) for x in (r.get("bar_value"), r.get("bar_type")) if x)
            net = metric(m, 'net_profit', 'money')
            drawdown = metric(m, 'max_drawdown', 'money')
            if cls == "Strategy56c":
                also = [source for source in also if source != source_cell(r)]
                if not win and m.get("Start Date") == "1/3/23 13:30":
                    win = "2023-01-03"
                if r.get("kind") == "backtest" and doc_of(r).endswith("/2022-10-23-automated-trading-strategy-56/index.md"):
                    net = m.get("net_profit") or net  # retain the launch chart's cents
                    drawdown = m.get("max_drawdown") or drawdown
            L.append(f"| {str(r.get('kind') or '').replace('_', ' ')} | {r.get('instrument') or ''} | {bars} | {plain(str(win))} | {net} | "
                     f"{metric(m, 'profit_factor', 'ratio')} | {drawdown} | {metric(m, 'trades', 'count')} | {source_cell(r)}{'; the same result in ' + ', '.join(sorted(set(also))[:2]) if also else ''} |")
        L += ["", f"Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then "
                  f"forward-test sheets, the latest test window first" + (f" ({len(pick)} of {len(best)})" if len(best) > len(pick) else "") + "."]
    L.append("")
    return L


def called(w):
    """The custom indicators the work list names for a class that its code really calls (a word such as VWAP in a comment or a name is not a call)."""
    src = ""
    for d in w.get("downloads") or []:
        try:
            src += open(os.path.join("/mnt/data/ats-strategies", d), encoding="utf-8-sig", errors="replace").read()
        except OSError:
            return list(w.get("uses_custom_indicators") or [])
    src = re.sub(r"/\*.*?\*/", "", re.sub(r"//[^\n]*", "", src), flags=re.S)
    return [i for i in w.get("uses_custom_indicators") or [] if not src or re.search(r"\b" + re.escape(i) + r"\s*\(", src)]


def pinned(w):
    """Contract months written into the class's code for an added series or an indicator (`"NQ 06-23"`)."""
    out = set()
    for d in w.get("downloads") or []:
        try:
            src = open(os.path.join("/mnt/data/ats-strategies", d), encoding="utf-8-sig", errors="replace").read()
        except OSError:
            continue
        src = re.sub(r"/\*.*?\*/", "", re.sub(r"//[^\n]*", "", src), flags=re.S)
        out |= set(re.findall(r'"([A-Z0-9]{1,4} \d\d-\d\d)"', src))
    return sorted(out)


_UPD = {}


def update_effect(cls):
    """The row of the contract-update table of the report of 2026-11-17, when the class has one."""
    if not _UPD:
        try:
            import csv
            for r in csv.DictReader(open("/mnt/data/ats-strategies-backtests/2026-11-17/data/contract_update_effect.csv", newline="")):
                _UPD[r["run_id"][4:] if r["run_id"].startswith("doc_") else r["run_id"]] = r
        except OSError:
            _UPD[""] = {}
    return _UPD.get(cls)


FLAG_WORDS = (("reference is the Central-time copy", "the comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests)"),
              ("added series follows the primary instrument", "the added data series follows the market on the chart (the author's code fixes one contract)"))


def flag_words(text):
    for a, b in FLAG_WORDS:
        text = text.replace(a, b)
    return re.sub(r"^documented on (YM|RTY|MYM|M2K|GC|MGC|CL|MCL|NKD|FDAX|6E|M6E|BTC|MBT)\b", r"the author's recipe is for \1; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted)", text)


def here_block(w):
    runs = w.get("doc_runs") or []
    if not runs:
        return []
    L = ["| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |", "|---|---|---|---:|---:|---:|---|"]
    for r in runs:
        note = "trades only on dates written into the code" if str(r.get("date_locked")) == "True" else ("" if r.get("status") == "ok" else str(r.get("status")))
        L.append(f"| {r.get('instrument')} | {r.get('bars')} | {str(r.get('window')).replace('..', ' to ')} | {num(r.get('trades'))} | "
                 f"{money(r.get('net')) if r.get('net') is not None else ''} | {num(r.get('sharpe'), 2)} | {note} |")
    pin, eff = pinned(w), update_effect(w["cls"])
    what = ("The class as downloaded, at its code defaults," if not pin else
            "The class at its code defaults with one change: the contract month written into its code (" + ", ".join(f"`{x}`" for x in pin) + ") replaced by the current one, as the author tells subscribers to do"
            + (f" (the file as downloaded makes {int(float(eff['before_trades'])):,} trades there)" if eff else "") + ",")
    L += ["", what + " on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, "
              "one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each "
              "contract and round turn; Sharpe is annualized from daily results.", ""]
    return L


def choice_label(cls, entry, chosen):
    if chosen == "reference":
        return "the study's one-contract reference settings stand" if (entry or {}).get("one_contract") else "the author's settings stand"
    return "optimized chart period" if cls == "AutoStrategy63" else "optimized settings"


def study_block(w, entry, state, choice):
    cls = w["cls"]
    if cls in EXCLUDED:
        return [f"No optimized version: the class {EXCLUDED[cls]}.", ""]
    stage = (state or {}).get("stage")
    L = []
    if entry:
        par = ", ".join(f"`{k}={json.dumps(v) if not isinstance(v, str) else v}`" for k, v in entry["parity"].items()) or "no settings"
        L += [f"- **Reference set-up** (the author's documented settings, the starting point): {entry['ref_instrument']} "
              f"{entry['bar_value']}-minute bars" + (f" (documented on {entry['ref_bar_type']} bars)" if entry["ref_bar_type"] != "Minute" else "")
              + f"; {plain(par)}."]
        if entry.get("new_settings"):
            L.append("- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): "
                     + ", ".join(f"`{k}={v}`" for k, v in entry["new_settings"].items()) + ".")
        if entry.get("flags"):
            L.append("- **To know before running it:** " + month_note(plain(" ".join(x[0].upper() + x[1:] + "." for x in (flag_words(f.rstrip(".")) for f in entry["flags"])))))
    if entry:
        try:                                                       # a price series that the author loads and the rules never read (review b12: Strategy 100)
            import atsrun
            m = re.search(r"// Series that the author loads and the rules never read are left out: ([^\r\n]*)", open(atsrun.src(atsrun.entry("o-" + cls)), encoding="utf-8-sig").read())
            if m:
                L.append("- **Price series left out:** the author's class also loads " + ", ".join(f"`{x.strip()}`" for x in m.group(1).split(";") if x.strip()) + ", which its rules never read. The delivered copy does not load "
                         "it (the trade lists of the two were compared and agree), so a remark above that the class needs tick or range data concerns the author's file.")
        except Exception:
            pass
    if entry and stage in ("stage1", "finals", "decided"):
        pl = parity_line(cls)
        if pl:
            L.append(pl)
    L.append(f"- **State:** {STAGE_TEXT.get(stage, stage)}"
             + (f" ({state['note']})" if state and state.get("note") and stage not in ("stage1", "finals", "decided") else "") + ".")
    block = None
    if choice and stage == "decided" and choice.get("scores"):
        try:
            import atsrun
            import build_orig
            block = build_orig.page_block(cls, atsrun.entry("o-" + cls), choice)
        except Exception as err:          # the short form below still says what was decided
            block = None
            L.append(f"- *The figures of the delivered version could not be printed ({type(err).__name__}).*")
    if block:
        L += block
    elif choice and stage == "decided":
        sc = choice.get("scores") or {}
        ch = choice.get("chosen")
        label = choice_label(cls, entry, ch)
        if ch == "reference":
            L.append(f"- **Result:** {label} (score {sc.get('reference', {}).get('F', float('nan')):.2f}).")
        else:
            L.append(f"- **Result:** {label} chosen (candidate `{ch}`): score {sc.get(ch, {}).get('F', float('nan')):.2f} against "
                     f"{sc.get('reference', {}).get('F', float('nan')):.2f} for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after "
                     "modeled costs, averaged over NQ and ES and over the whole history and 2024 to 2026; the settings were chosen on the same history.")
    if not block and entry:                # the each-tick variant can be ready before the bar-close study of the class
        try:
            import atsrun
            import build_orig
            L += build_orig.each_tick_block(cls, atsrun.entry("o-" + cls))
        except Exception:
            pass
    L.append("")
    return L


def class_entry(w, D, E, ST, CH, rec):
    cls = w["cls"]
    d, e = D.get(cls), E.get(cls)
    L = [f"### `{cls}`", "", f"*Version:* {version_of(w)}.", ""]
    L += desc_block(d) if d else ["*Description not written yet (the class's set-up is still being prepared).*", ""]
    files = (d or {}).get("files") or w.get("downloads") or []
    files = [files] if isinstance(files, str) else files
    files = [x.strip() for f in files for x in str(f).split(",") if x.strip()]          # some descriptions give one comma-separated string
    files = [f for f in files if os.path.exists(f"{REPO}/{f}")] or [f for f in (w.get("downloads") or []) if os.path.exists(f"{REPO}/{f}")]
    L += [("**Files.** " + ", ".join(f"[`{os.path.basename(f)}`](../../{link(f)})" for f in files if f) + ". "
          + ("Calls the author's indicator" + ("s " if len(called(w)) > 1 else " ")
             + ", ".join(f"`{i}`" for i in called(w)) + ". " if called(w) else "")
           + ("A Central-time copy is used on the test machine. " if w.get("ct_source") else "")).rstrip(), ""]
    L += ["**The author's published back-tests and sheets.**", ""] + recipe_block(cls, rec)
    hb = here_block(w)
    if hb:
        L += ["**Back-test here at the code defaults.**", ""] + hb
    L += ["**Optimized version.**", ""] + study_block(w, e, ST.get(cls), CH.get(cls))
    return L


# ------------------------------------------------------------------ build
def collect():
    wl = worklist()
    E = {os.path.basename(p)[:-5]: jload(p) for p in sorted(_glob(O + "/accepted/entries"))}
    D = {os.path.basename(p)[:-5]: jload(p) for p in sorted(_glob(O + "/accepted/desc"))}
    ST = {os.path.basename(p)[:-5]: jload(p) for p in sorted(_glob(O + "/state"))}
    raw = jload(O + "/choices_orig.json", {}) or {}
    import atsrun
    CH = {c: raw.get(atsrun.tag({"id": "o-" + c})) for c in E}
    pages = collections.defaultdict(list)
    for w in wl:
        pages[page_key(w, E.get(w["cls"]))].append(w)
    return wl, E, D, ST, CH, pages


def _glob(d):
    return [os.path.join(d, f) for f in os.listdir(d) if f.endswith(".json")] if os.path.isdir(d) else []


def title_of(key):
    return "Classes shipped inside several packages" if key == "other" else f"Strategy {key}"


def build_page(key, ws, E, D, ST, CH, bk, rec):
    import build_orig
    ws = sorted(ws, key=lambda w: w["rank"])
    L = [f"# {title_of(key)}: the author's open-source classes", "",
         f"Written {when()} Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md)."
         + (f" The archive's page for this number, with every post and file: [`strategies/strategy-{key}.md`](../../strategies/strategy-{link(key)}.md)."
            if os.path.exists(f"{REPO}/strategies/strategy-{key}.md") else ""), "",
         "The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from "
         "their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; "
         "nothing on this page is advice.", "",
         "## The author's forward test of this strategy", ""]
    L += forward_block(forward_rows(key, [w["cls"] for w in ws], bk), key)
    L += ["## Classes", ""]
    for w in ws:
        L += class_entry(w, D, E, ST, CH, rec)
        if w["cls"] in build_orig.NQ_FEED_PRESETS:
            L += build_orig.nq_feed_lines(w["cls"], "../optimized-originals")
    return "\n".join(L).rstrip() + "\n"


def forward_cell(key, w, bk):
    """The forward-test figure of the index: the deployment built from this class (a build of the forward-test package, or an
    "Auto Strategy" row of the same AI Generate number), else the best deployment of the page's strategy number."""
    cls = w["cls"]
    auto = re.match(r"AutoStrategy(\d+)", cls)
    if auto:                                   # the AI Generate numbering is a series of its own
        rows = [r for r in bk if r["series"] != "ATS" and r["variant"] == auto.group(1)]
        own = rows
    else:
        rows = forward_rows(key, [], bk)
        norm = re.sub(r"_Enhanced$|_", "", cls).lower()
        own = [r for r in rows if w.get("pack") and re.sub(r"\W", "", r["name"]).lower() == norm]
    if not rows and auto:                      # no row of that AI Generate number: the deployments of the strategy number the class was published under
        rows, own = forward_rows(key, [], bk), []
    if not rows:
        return "no deployment"
    r = sorted(own or rows, key=lambda r: -float(r["net"] or 0))[0]
    return ("" if own else "same number, deployment ") + f"{r['name']}: {money(r['net'])} in {r['days_running']} days, {r['stage']}"


def index_lines(pages, E, D, ST, CH, bk):
    L = ["| Strategy | Class | Version | The author's forward test (best matching deployment) | Optimized version | Page |", "|---|---|---|---|---|---|"]
    for key in sorted(pages, key=natural):
        for w in sorted(pages[key], key=lambda w: w["rank"]):
            cls = w["cls"]
            ftc = forward_cell(key, w, bk)
            st, ch = ST.get(cls) or {}, CH.get(cls)
            if cls in EXCLUDED:
                oc = "none (sends no orders)"
            elif st.get("stage") == "decided" and ch:
                f, fr = (ch["scores"].get(ch["chosen"]) or {}).get("F"), ch["scores"]["reference"]["F"]
                label = choice_label(cls, E.get(cls), ch["chosen"])
                oc = (f"{label}, score {f:.2f} against {fr:.2f}" if ch["chosen"] != "reference" else f"{label} ({fr:.2f})")
                try:                                       # the README's mark (review b21)
                    import atsrun as _a, build_orig as _b
                    if ch.get("weak") or _b.short_history(_a.entry("o-" + cls), ch["chosen"]):
                        oc += "; weak evidence"
                    if cls in _b.README_MARK:
                        oc += f"; {_b.README_MARK[cls]}"
                except Exception as err:
                    print("index mark", cls, type(err).__name__, err)
            else:
                oc = {None: "set-up not written yet", "stage1": "search running", "finals": "final comparison queued", "hold": "second search running"}.get(st.get("stage"), "in preparation")
            L.append(f"| {key if key != 'other' else ''} | `{cls}` | {version_of(w)} | {ftc} | {oc} | [page](catalogue/strategy-{link(key)}.md#{cls.lower()}) |")
    return L


def build(write=True):
    wl, E, D, ST, CH, pages = collect()
    bk, rec = book(), recipes()
    out = {f"strategy-{key}.md": build_page(key, ws, E, D, ST, CH, bk, rec) for key, ws in pages.items()}
    n_desc = sum(1 for w in wl if w["cls"] in D)
    n_dec = sum(1 for w in wl if (ST.get(w["cls"]) or {}).get("stage") == "decided")
    idx = ["## The author's open-source strategies", "",
           f"The author published {len(wl)} strategy classes as open source. They are on {len(pages)} pages, one for each strategy number"
           + (" and one for the classes shipped inside several packages" if "other" in pages else "") + ", "
           "under [`catalogue/`](catalogue/README.md) with, for every class: its names and version, a description written from its source, the author's published "
           "figures (the simulated forward test and the rows of the author's result sheets), the back-test made here at the code defaults, and the state of its "
           f"optimized version. Descriptions written: {n_desc} of {len(wl)}; optimized versions decided: {n_dec}. \"Weak evidence\" is the mark of the README of [`optimized-originals/`](optimized-originals/README.md): in at least half of the half/half splits of the search the set chosen on one half ranked in the lower half on the other, or the history is short. The optimized versions are "
           "copies in which the fixed numbers of the author's code become settings; a copy is used only after its trade list equals the author's class at "
           "the author's settings. The delivered class files are in [`optimized-originals/`](optimized-originals/README.md).", ""]
    idx += index_lines(pages, E, D, ST, CH, bk)
    idx += ["", "The forward-test column is the author's simulation on live data before costs, saved " + SAVED + "; where the class is not a forward-test build "
                "of that name, it is the best deployment of the same strategy number (marked \"same number\"); a class named `AutoStrategy<n>` is first matched to the \"Auto Strategy <n>\" rows of the same AI Generate number, then to its strategy "
                "number. The score of an optimized version here is the mean over NQ, MNQ, ES and MES, as in [`optimized-originals/`](optimized-originals/README.md) (the replicas above are scored over NQ and ES). "
                "The classes are worked in descending order of the net Sharpe ratio of an earlier back-test study of this archive (Strategy 57 first), which is not the order of the author's forward test; `ShowcaseFeed` sends no orders and is left out. `Strategy93`, a standalone download that the first inventory (built from the packages) missed, was found on 2026-12-02. Its study chose `s2` and the delivered class matched its NQ and ES trade lists that day. Not in the study: the three portfolio managers of the archive (`PortfolioManager_Hadiya_v24_LIC`, `_v25_LIC`, `_v26_LIC`, licensed source): they copy and filter the trades of other strategies running on an account, so a back-test gives them nothing to act on, and the owner chose on 2026-11-26 to leave portfolio managers out.", ""]
    readme = [f"# The author's open-source ATS strategies, by number", "", f"Written {when()} Central by the study's generator (`catalogue_orig.py`). "
              "The index with every class is in [the catalogue](../CATALOGUE.md#the-authors-open-source-strategies).", "",
              "| Page | Classes |", "|---|---|"]
    for key in sorted(pages, key=natural):
        readme.append(f"| [{title_of(key)}](strategy-{link(key)}.md) | " + ", ".join(f"`{w['cls']}`" for w in sorted(pages[key], key=lambda w: w["rank"])) + " |")
    out["README.md"] = "\n".join(readme) + "\n"
    import build_orig as _bo
    out = {k: _bo.pair_root(v) for k, v in out.items()}     # 85v3's micro leg: root only (2026-12-01)
    if write:
        os.makedirs(OUT, exist_ok=True)
        for name, text in out.items():
            p = f"{OUT}/{name}"
            if not os.path.exists(p) or _body(open(p, encoding="utf-8").read()) != _body(text):
                open(p, "w", encoding="utf-8").write(text)
        for f in os.listdir(OUT):          # pages this program wrote earlier and no longer writes
            if re.fullmatch(r"strategy-[\w.-]+\.md", f) and f not in out:
                os.remove(f"{OUT}/{f}")
        os.makedirs(os.path.dirname(INDEX), exist_ok=True)
        open(INDEX, "w", encoding="utf-8").write("\n".join(idx) + "\n")
    return out, idx, (len(wl), len(pages), n_desc, n_dec)


def _body(text):
    """A page without its time stamp, so that a page whose content did not change is not rewritten."""
    return re.sub(r"Written \d{4}-\d\d-\d\d \d\d:\d\d Central", "Written", text)


if __name__ == "__main__":
    out, idx, (n, npages, n_desc, n_dec) = build(write="--check" not in sys.argv)
    print(f"classes {n}, pages {npages}, descriptions {n_desc}, decided {n_dec}, bytes {sum(len(t) for t in out.values())}, largest page "
          f"{max(out, key=lambda k: len(out[k]))} {max(len(t) for t in out.values())}")
