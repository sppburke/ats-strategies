"""Test runs that are not candidates ("probes"), and the paragraph they support in a strategy's section of the ATS
README. Only 159 has them: its class stops trading in a back-test, and the runs here show what stops it.

python3 probes_ats.py <tag>      print the paragraph
md(tag)    -> markdown ("" for a strategy without probes)
runs(tag)  -> ids of the probe runs that are here and usable (assemble_ats.py copies them to evidence/runs/)

Every number of the paragraph is read from the run folders when the README is built. A probe that is not here yet is
left out of the table and named as not finished."""
import datetime as dt
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, S + "/opt/lib")
import mkreport  # noqa: E402
import parity    # noqa: E402
import sel       # noqa: E402

# (set-up, what differs from it, {instrument: run id})
ROWS = {"159": [
    ("reference", "", {"NQ": "aref1h_159_NQ", "ES": "aref1h_159_ES"}),
    ("reference", "`TrendThreshold` 1", {"NQ": "aprobe_159_refTT1_NQ", "ES": "aprobe_159_refTT1_ES"}),
    ("reference", "`EmptyProfitFactor` 0.0001", {"NQ": "aprobe_159_refEPF_NQ"}),
    ("reference", "started 2024-01-02", {"NQ": "aprobe_159_refS2024_NQ", "ES": "aprobe_159_refS2024_ES"}),
    ("reference", "started 2026-07-31", {"NQ": "aprobe_159_refS0731_NQ", "ES": "aprobe_159_refS0731_ES"}),
    ("`s1`", "", {"NQ": "afin1_159_s1_NQ", "ES": "afin1_159_s1_ES"}),
    ("`s1`", "`TrendThreshold` 1", {"NQ": "aprobe_159_s1TT1_NQ", "ES": "aprobe_159_s1TT1_ES"}),
    ("`s1b`", "", {"NQ": "afin1_159_s1b_NQ", "ES": "afin1_159_s1b_ES"}),
    ("`s1b`", "`TrendThreshold` 0.8", {"NQ": "aprobe_159_s1bTT08_NQ", "ES": "aprobe_159_s1bTT08_ES"}),
    ("`s1b`", "`TrendThreshold` 1", {"NQ": "aprobe_159_s1bTT1_NQ", "ES": "aprobe_159_s1bTT1_ES"}),
]}
ACTIVE_DAYS = 30      # a run "trades to the end" when its last entry is within this many days of the run's last day


def _date(s):
    return dt.datetime.strptime(s, "%m/%d/%Y").date()


def fact(rid):
    """What a run's folder says, or None while the run is not here."""
    if not mkreport.usable(rid):
        return None
    m = parity.meta(rid)
    try:
        t = sel.read_trades(rid)
    except Exception:
        t = []
    n = len(t)
    out = {"run": rid, "from": _date(m["from"]), "to": _date(m["to"]), "trades": n, "last": None, "gross": 0.0, "net": 0.0, "to_end": False}
    if n:
        ev = mkreport.evaluate(rid)     # every scenario: mkreport keeps one record per run, and the result tables read the same record
        out.update(last=t["t_in"].max().date(), gross=float(t["profit"].sum()), net=float(sum(ev["_daily"])))
        out["to_end"] = (out["to"] - out["last"]).days <= ACTIVE_DAYS
    return out


def pf_floor_md(rid, empty=0.0001, threshold=0.6):
    """A sentence on the smallest profit factor a record with both gains and losses can have in this run: the smallest
    gain over the sum of the largest losses that fit in one record beside it."""
    p = sel.read_trades(rid)["profit"].values
    look = int(float((parity.meta(rid).get("params") or {}).get("LookbackPeriodForPerformance", 36)))
    gains = sorted(x for x in p if x > 0)
    losses = sorted((-x for x in p if x < 0), reverse=True)
    if not gains or not losses:
        return ""
    worst = sum(losses[:look - 1])
    floor = gains[0] / worst
    need = empty * (1 - threshold) / threshold
    if floor > need:
        return (f"In this run none can: its smallest gain is {mkreport._money(gains[0])} and its {min(look - 1, len(losses))} largest losses add up to {mkreport._money(worst)}, "
                f"so a record of at most {look} results with a gain in it has a profit factor of at least {gains[0]:g} / {worst:,.0f}, about {floor:.5f}. ")
    return (f"In this run such a record is possible on paper (smallest gain {mkreport._money(gains[0])}, the {min(look - 1, len(losses))} largest losses "
            f"{mkreport._money(worst)}), so the weight can pass the threshold there. ")


def spacing(rid):
    """How a run's entries are spread: entries by calendar year, whether every year of the run has one, the gaps in
    calendar days between consecutive entry days, and the days from the last entry day to the run's last day."""
    m = parity.meta(rid)
    t = sel.read_trades(rid)
    days = sorted(set(t["t_in"].dt.date))
    gaps = [(b - a).days for a, b in zip(days, days[1:])]
    years = t["t_in"].dt.year.value_counts().sort_index().to_dict()
    tail = (_date(m["to"]) - days[-1]).days
    return {"years": years, "every_year": all(years.get(y, 0) for y in range(_date(m["from"]).year, _date(m["to"]).year + 1)),
            "gaps_over": sum(g > ACTIVE_DAYS for g in gaps), "longest": max(gaps) if gaps else 0, "tail": tail, "longer_than_tail": sum(g > tail for g in gaps)}


def table(tag):
    """[(set-up, change, {instrument: fact or None})], the ids not here yet."""
    rows, missing = [], []
    for setup, change, ids in ROWS.get(tag, []):
        f = {i: fact(r) for i, r in ids.items()}
        missing += [ids[i] for i, v in f.items() if v is None]
        if any(v is not None for v in f.values()):
            rows.append((setup, change, f))
    return rows, missing


def runs(tag):
    return [r for r in probe_ids(tag) if mkreport.usable(r)]


def _money(x):
    return ("−" if x < 0 else "") + f"${abs(x):,.0f}"


def _cell(f):
    if f is None:
        return ["", "", "", ""]
    return [f"{f['trades']:,}", f["last"].isoformat() if f["last"] else "none", _money(f["gross"]), _money(f["net"])]


def _join(xs):
    xs = list(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def _find(rows, setup, change):
    for s, c, f in rows:
        if s == setup and c == change:
            return f
    return None


def md_159():
    rows, missing = table("159")
    L = ["**Why it stops trading in the back-test.** Line numbers in this block are those of the research class (`tools/class_sources/Strategy159Optimized.cs`); the "
         "delivered file holds the same code a few lines further down, behind its header comments and default lines.",
         "",
         "At the reference set-up's values only one of the class's four regimes can send an entry order.",
         "",
         "- Bullish and Bearish. The entry asks for a close above the highest high of the last nine bars, or below their lowest low (lines 208 to 215). "
         "NinjaTrader's `MAX` and `MIN` include the current bar (`@MAX.cs` and `@MIN.cs` on the test machine, lines 78 to 89; those files are not in this folder), and a "
         "bar's close is never above its own high or below its own low.",
         "- Range. The entry asks for a close at or beyond a Bollinger band and outside a zone around the middle band (lines 198 and 216 to 220), and the reference set-up puts "
         "the bands 20 standard deviations from the average of the last 73 closes (`BBStdDev` 20, `BBPeriod` 73). NinjaTrader's band is that average plus or minus the "
         "multiple of the standard deviation of the same 73 closes (`@Bollinger.cs` lines 42 to 54, `@StdDev.cs` lines 49 to 55, also on the test machine only), and no "
         "value of a sample of 73 lies more than √72, about 8.5, standard deviations from the sample's average. If all 73 closes are equal the bands sit on the close, and "
         "the test for the zone, which is strict, fails.",
         "",
         "So every entry order is sent while the class is in its Mixed regime, whichever playbook's name the order carries: `TrendLong`, `TrendShort`, `RangeLong` and "
         "`RangeShort` in the trade lists name the playbook, not the regime.",
         "",
         "*How the class gets to Mixed and away from it* (`UpdateRegime`, lines 258 to 300). At each bar inside the trading window the class works out a trend weight, "
         "T / (T + R), from the profit factors of four records of closed trades, each holding at most the last 36 (`LookbackPeriodForPerformance`). In Mixed, T and R are "
         "the averages of each playbook's two records; in Range they are the two records kept for Range; in Bullish and Bearish the two kept for those. A record's profit factor is "
         "its gains divided by its losses, 10 for a record with gains and no losses, and 1 for a record that is empty or holds only results of zero; a record of losses "
         "alone gives zero. In Mixed the two factors of a playbook are averaged as they are. A T or R of zero or less is then replaced by 0.1, which in Range, Bullish "
         "and Bearish happens when the record read holds losses alone. From the weight and RSI the class "
         "proposes a regime: Bullish when the weight is above `TrendThreshold` (0.6) and RSI is above 65, Bearish when the weight is above it and RSI is below 35, otherwise "
         "Range when RSI is between 20 and 80 and Mixed when it is not. The proposal replaces the confirmed regime once that one has stood for three bars. Entries use the "
         "confirmed regime, which is Mixed when the strategy starts. So Mixed can be proposed only at a bar where RSI is at or beyond 20 or 80 and the weight, as the "
         "regime of the moment computes it, is not above the threshold.",
         "",
         "*Which records fill* (lines 302 to 325, 358 to 359). A closed trade is filed under the playbook name and the regime that the latest bar with a signal "
         "recorded, and signals arise only in Mixed. The name recorded is that of the playbook that got the contract at that bar, which is not always the playbook that "
         "opened the trade being closed: the first trade of the reference set-up's list on NQ, a `TrendShort` that made $160, was closed by a `RangeLong` signal and is "
         "filed under the range playbook. So results filed under the trend playbook go to the record the Range regime reads, results filed under the range playbook go "
         "to the record the Bullish and Bearish regimes read, and the other two records stay empty, at a profit factor of 1. Write a for the first record's profit "
         "factor and b for the second's, each with 0.1 in place of zero: the weight is a / (a + 1) in Range and 1 / (1 + b) in Bullish and Bearish. (In Mixed, where the "
         "factors are averaged before that replacement, it is (a + 1) / (a + b + 2).) The first two are both above 0.6 when a is above 1.5 and b is below 2/3, that is, "
         "when the results filed under the trend playbook hold gains of more than one and a half times their losses and those filed under the range playbook hold "
         "losses of more than one and a half times their gains.",
         "",
         "*The silent state.* When that holds and the class is flat and outside Mixed, with no closed trade left to file, it does not come back. In Range an extreme RSI "
         "now proposes Bullish or Bearish; from there the proposal is Bullish, Bearish or Range; no order is sent, so no trade closes, and the records, which change only "
         "when a trade closes, stay as they are. A position still open when the class leaves Mixed does close later (by its stop, its target, the end of the window or "
         "the session's close) and that close is filed, so the state is final only after it. The records start empty each time the strategy is started (lines 144 to "
         "166), so the records a run holds, and with them whether and when it reaches that state, depend on the day it starts and on its settings. Not every set of settings does: in the optimizer's runs of the "
         "first grid, " + first_grid_159() + ".",
         "",
         "That account is my reading of the code; the state a run ends in was not read out of the platform. Two things support it. First, the author's keyed build shows "
         "the same dependence on the start date in the two runs recorded for the replication: the replica reproduces its trade list byte for byte on NQ on 5-minute bars, "
         "250 trades when started on 01/01/2019 and run to 11/13/2026, and 78 trades over the last year of the same bars when started on 11/01/2025 "
         "(`independent-strategies/Strategy159Indep.md`, lines 74 to 79; line 38 of that note records the three weights above 0.60 at one checkpoint of the long run). "
         "What those two runs show is the keyed build's behaviour; how it comes about inside the keyed build they do not show. Second, the test runs below.",
         "",
         "Each run is one contract on 5-minute bars with fills on one-minute bars; a run without a start date covers the whole history, 2019-01-02 to 2026-11-13. The "
         "first row of each set-up is its run in the final comparison; the others are test runs and not candidates (`evidence/runs/aprobe_159_*`). \"Before costs\" is the "
         "Analyzer's total over every trade of the run. \"After costs\" is the cost model's total over the trades it could price; it leaves out the trades the model cannot "
         "price (\"Trades the model cannot price\" says which; `evidence/capacity/unpriced_trades.csv` lists them for the runs of the reference set-up and of the delivered "
         "version in the final comparison, not for the other rows), so the two columns are not sums over the same trades.",
         "",
         "| Set-up | Change | NQ trades | NQ last entry | NQ net before costs | NQ net after costs | ES trades | ES last entry | ES net before costs | ES net after costs |",
         "|---|---|---:|---|---:|---:|---:|---|---:|---:|"]
    for setup, change, f in rows:
        L.append("| " + " | ".join(["reference set-up" if setup == "reference" else setup, change or "none"] + _cell(f.get("NQ")) + _cell(f.get("ES"))) + " |")
    L.append("")
    S_ = []
    words = {2: "two", 3: "three", 4: "four", 5: "five"}
    # the threshold at 1
    tt1 = [(s, f) for s, c, f in rows if c == "`TrendThreshold` 1"]
    if tt1:
        through = [s for s, f in tt1 if all(v and v["to_end"] for v in f.values())]
        notthrough = [s for s, f in tt1 if s not in through]
        base = {s: _find(rows, s, "") for s, _ in tt1}
        stops = [s for s, _ in tt1 if base[s] and all(v and not v["to_end"] for v in base[s].values())]
        lead = ("With `TrendThreshold` at 1 the class cannot propose Bullish or Bearish at all, because the weight never exceeds 1. That does not force an entry; it "
                "removes this one way of stopping. ")
        if len(through) == len(tt1) and len(stops) == len(tt1):
            S_.append(lead + f"Each of the {words.get(len(tt1), len(tt1))} set-ups tried then enters trades in November 2026 on NQ and on ES (in this block a run "
                      f"\"trades to the end\" when its last entry is within {ACTIVE_DAYS} days of its last day), where at its own threshold of 0.6 it stops years earlier.")
        else:
            S_.append(lead + (_join(through) + " then trade" + ("s" if len(through) == 1 else "") + f" to the end of the history on NQ and on ES (last entry within {ACTIVE_DAYS} days of the last day)"
                              if through else "No set-up tried then trades to the end of the history on both instruments")
                      + ("; " + _join(notthrough) + (" does" if len(notthrough) == 1 else " do") + " not" if notthrough and through else "") + ".")
        pos = [(s, i) for s, f in tt1 for i, v in f.items() if v and v["net"] > 0]
        S_.append("None of those runs has a gain after costs." if not pos else
                  "After costs the runs with a gain are " + _join(f"{s} on {i}" for s, i in pos) + "; the others lose.")
        lost = lost_entries("aref1h_159_NQ", "aprobe_159_refTT1_NQ")
        if lost:
            S_.append(f"The threshold changes which trades are made, not only how long the class trades: {lost[0]:,} of the reference set-up's {lost[1]:,} entry "
                      "times on NQ are not among the entry times of its run at 1, because an earlier trade or a different regime moves what follows.")
    f = _find(rows, "`s1b`", "`TrendThreshold` 0.8")
    if f:
        st = [f"on {i} (last entry {v['last'].isoformat()})" for i, v in f.items() if v and v["last"] and not v["to_end"]]
        go = [i for i, v in f.items() if v and v["to_end"]]
        S_.append("A threshold of 0.8 is not enough: at `s1b`'s settings the class " + ("still stops " + _join(st) if st else "trades to the end of the history on both instruments")
                  + (" and trades to the end on " + _join(go) if st and go else "") + ".")
    f = _find(rows, "reference", "`EmptyProfitFactor` 0.0001")
    if f and f.get("NQ"):
        v = f["NQ"]
        lead = ("`EmptyProfitFactor` is the profit factor the class gives an empty record, 1 in the reference set-up. At 0.0001 the weight in Bullish and Bearish is "
                "0.0001 / (0.0001 + b), above 0.6 only while b is below 0.00007. A record of losses alone counts as 0.1 there and an empty one as 0.0001 (a weight of 0.5), "
                "so only a record holding both gains and losses could bring b that low. " + pf_floor_md(v["run"]) + "The class then leaves those regimes as soon as "
                "the confirmation allows, for Mixed if RSI is at or beyond 20 or 80 at that bar and for Range otherwise, so in this run Mixed stays within reach through "
                "that door. That is a statement about this run's trades, not about every record the class could hold. ")
        sp = spacing(v["run"]) if v["trades"] else None
        if v["to_end"]:
            S_.append(lead + f"The reference set-up then trades to the end of the history on NQ ({v['trades']:,} trades, last entry {v['last'].isoformat()}), which is what the "
                      "account above predicts.")
        elif sp and sp["every_year"] and sp["longer_than_tail"]:
            ys = sorted(sp["years"])
            S_.append(lead + f"The reference set-up then enters trades in every year of the run on NQ ({v['trades']:,} trades; {sp['years'][ys[-2]]} in {ys[-2]} and "
                      f"{sp['years'][ys[-1]]} in {ys[-1]}; last entry {v['last'].isoformat()}). By this block's rule it does not trade to the end, because its last entry is "
                      f"{sp['tail']} days before the last day. Its entries are sparse throughout, though: {sp['gaps_over']} of the gaps between its entry days are longer than "
                      f"{ACTIVE_DAYS} days, {sp['longer_than_tail']} are longer than {sp['tail']} days, and the longest is {sp['longest']} days. I read that as a run that has "
                      "not fallen silent, which agrees with the account above; it is one run on one instrument and does not prove the account.")
        else:
            S_.append(lead + f"**The reference set-up then still stops on NQ (last entry {v['last'].isoformat() if v['last'] else 'none'}), which the account above does not "
                      "predict: the step from the weight to the silence is not fully explained by it.**")
    late = [(c, f) for s, c, f in rows if s == "reference" and c.startswith("started ")]
    if late:
        parts = []
        for c, f in late:
            parts.append(c + ": " + _join(
                f"{v['trades']:,} trades on {i}" + (f", the last entered on {v['last'].isoformat()}" if v["last"] else "") for i, v in f.items() if v))
        end = next(v["to"] for _, f in late for v in f.values() if v)
        S_.append("The reference set-up started later, to the same last day (" + end.isoformat() + "): " + "; ".join(parts) + ".")
        full = _find(rows, "reference", "")
        if full and all(full.get(i) and full[i]["last"] for i in ("NQ", "ES")):
            S_.append(f"The run started on {full['NQ']['from'].isoformat()} makes its last entry on {full['NQ']['last'].isoformat()} on NQ and on {full['ES']['last'].isoformat()} "
                      "on ES, so the entries a run shows, and whether it trades to the end by this block's rule, change with the day it is started. The runs do not record "
                      "the regime or the records they end with.")
    if missing:
        S_.append("Not finished when this README was built: " + _join(f"`{r}`" for r in missing) + ".")
    L.append(" ".join(S_))
    L += ["",
          "What this means for use. A back-test of this class from 2019 says nothing about it after the day it falls silent, and a strategy started on a chart begins "
          "with empty records and files the trades of the days that chart loads, not those of a back-test. In the final comparison the silent days stay in a candidate's "
          "whole-history figure as days with a result of zero, and its 2024-26 figure is zero where it has no trade in those years (a window whose daily results do not "
          "vary scores zero). "
          "The second grid (\"The second grid of 159\") holds `TrendThreshold` at 1, so that its versions are compared with the switch out of the way."]
    return "\n".join(L)


def lost_entries(a, b):
    """(entry times of run a that are not entry times of run b, entries of a), or None while one of the runs is not here."""
    if not (mkreport.usable(a) and mkreport.usable(b)):
        return None
    ta, tb = sel.read_trades(a), sel.read_trades(b)
    if not len(ta) or not len(tb):
        return None
    sb = set(tb["t_in"])
    return int(sum(t not in sb for t in ta["t_in"])), int(len(ta))


def first_grid_159():
    """What the optimizer's runs of 159's first grid say about when its sets stop (opt/ats/159_s1_last_trade.json, written
    from the per-day trade counts of the 1,296 sets of each instrument)."""
    import json
    p = f"{S}/opt/ats/159_s1_last_trade.json"
    if not os.path.exists(p):
        return "the count of sets that trade to the end was not made"
    d = json.load(open(p))
    out = []
    for i in ("NQ", "ES"):
        x = d[i]
        early = sum(v for k, v in x["last_year"].items() if int(k) <= 2019)
        out.append(f"on {i} {early:,} of the {x['sets']:,} sets make their last trade in 2019, {x['with_trade_2024_26']:,} have a trade in 2024-26 and "
                   f"{x['to_end_30d']:,} trade within 30 days of the last day")
    return "; ".join(out) + " (`evidence/studies/ATS_159_s1_last_trade.json`)"


# ------------------------------------------------------------------------------------------ the start-day test of 159
# Laid out in opt/ats/159_start_design.md before its runs: candidates s2c and s2 again, on NQ and ES, from later first days.
START_DAYS = {"1904": "2019-04-01", "1907": "2019-07-01", "1910": "2019-10-01", "2001": "2020-01-02"}
START_CANDS = ("s2c", "s2")
RECORD_FROM = "2019-01-02"
COMMON_FROM = "2020-01-02"
POINT = {"NQ": 20.0, "MNQ": 2.0, "ES": 50.0, "MES": 5.0}
MICRO = {"NQ": "MNQ", "ES": "MES"}


def start_runs(tag="159"):
    """{(candidate, instrument): [(first day, run id)]}, the run of record first."""
    if tag != "159":
        return {}
    return {(c, r): [(RECORD_FROM, f"afin1_159_{c}_{r}")] + [(d, f"aprobe_159_{c}S{k}_{r}") for k, d in START_DAYS.items()]
            for c in START_CANDS for r in ("NQ", "ES")}


def probe_ids(tag):
    """Every test run of a strategy that is not a candidate, here or not."""
    ids = [r for _, _, x in ROWS.get(tag, []) for r in x.values() if r.startswith("aprobe_")]
    return ids + [r for v in start_runs(tag).values() for _, r in v if r.startswith("aprobe_")]


def _entries(rid, since=None):
    import pandas as pd
    try:
        t = sel.read_trades(rid)
    except Exception:
        return None
    if since is not None and len(t):
        t = t[t["t_in"] >= pd.Timestamp(since)]
    return t


def window_fact(rid, since=COMMON_FROM):
    """A run over the window from `since`: trades entered, net dollars a day after costs, Sharpe ratio, session days.
    None while the run is not here."""
    import numpy as np
    import pandas as pd
    if not mkreport.usable(rid):
        return None
    t = _entries(rid, since)
    n = 0 if t is None else len(t)
    if _entries(rid) is None or not len(_entries(rid)):
        return {"trades": 0, "usd": 0.0, "sharpe": None, "days": 0, "net": 0.0}
    e = mkreport.evaluate(rid)
    d, cal = np.asarray(e["_daily"], float), e["_cal"]
    x = d[np.asarray(cal >= pd.Timestamp(since))]
    sd = float(x.std(ddof=1)) if len(x) > 1 else 0.0
    return {"trades": n, "usd": float(x.mean()) if len(x) else 0.0, "sharpe": (float(x.mean()) * sel.ANN ** 0.5 / sd) if sd > 0 else None,
            "days": int(len(x)), "net": float(x.sum())}


def shared_entries(a, b, since=None):
    """(entry times two runs share, those of them on the same side); None while a run is not here."""
    ta, tb = _entries(a, since), _entries(b, since)
    if ta is None or tb is None:
        return None
    m = ta.drop_duplicates("t_in").merge(tb.drop_duplicates("t_in"), on="t_in", suffixes=("_a", "_b"))
    return len(m), int((m["side_a"] == m["side_b"]).sum())


def mini_micro(c, mini):
    """A candidate's run on a mini against its run on the micro, over the micro's history: dict, or None while a run is not here."""
    micro = MICRO[mini]
    ra, rb = f"afin1_159_{c}_{mini}", f"afin1_159_{c}_{micro}"
    if not (mkreport.usable(ra) and mkreport.usable(rb)):
        return None
    tb = _entries(rb)
    if tb is None or not len(tb):
        return None
    first = tb["t_in"].min()
    ta = _entries(ra, first)
    sh = shared_entries(ra, rb, first)
    return {"mini": mini, "micro": micro, "first": first.date(), "n_mini": len(ta), "n_micro": len(tb),
            "pts_mini": float((ta["profit"] / POINT[mini] / ta["qty"]).sum()), "pts_micro": float((tb["profit"] / POINT[micro] / tb["qty"]).sum()),
            "shared": sh[0], "same": sh[1]}


def _pts(x):
    return ("−" if x < 0 else "") + f"{abs(x):,.0f}"


def _usd(x):
    """Dollars a day: whole dollars, with one decimal below ten so that a small loss does not print as minus zero."""
    if abs(x) < 0.05:
        return "$0"
    return ("−" if x < 0 else "") + (f"${abs(x):,.1f}" if abs(x) < 9.95 else f"${abs(x):,.0f}")


def _signs(sp):
    """'a gain on NQ and a loss on ES' for a spread whose sign does not change on any instrument."""
    return _join(f"{'a gain' if lo > 0 else 'a loss'} on {r}" for r, (lo, hi, _) in sp.items())


def _sign_words(sp):
    """('keeps'|'changes', [instruments where the sign changes]) of a candidate's spread over first days."""
    flips = [r for r, (lo, hi, _) in sp.items() if lo < 0 < hi]
    return ("changes" if flips else "keeps"), flips


def start_table(tag="159"):
    """[(candidate, instrument, [(first day, run id, window fact or None, shared entries or None)])] and the ids not here."""
    out, missing = [], []
    for (c, r), runs_ in start_runs(tag).items():
        rec = runs_[0][1]
        rows = []
        for day, rid in runs_:
            f = window_fact(rid)
            if f is None:
                missing.append(rid)
            rows.append((day, rid, f, None if rid == rec or f is None else shared_entries(rec, rid, COMMON_FROM)))
        out.append((c, r, rows))
    return out, missing


def start_spread(tag, cand):
    """{instrument: (lowest, highest net dollars a day over the common window, number of first days)} for a candidate,
    over the runs that are here; {} when fewer than two first days are here for an instrument."""
    out = {}
    for c, r, rows in start_table(tag)[0]:
        v = [f["usd"] for _, _, f, _ in rows if f is not None]
        if c == cand and len(v) >= 2:
            out[r] = (min(v), max(v), len(v))
    return out


def start_verdict(tag, cand):
    """One sentence for a verdict: how far a candidate's result moves with the first day of the run ('' when not tested)."""
    sp = start_spread(tag, cand)
    if not sp:
        return ""
    parts = [f"between {_usd(lo)} and {_usd(hi)} a day on {r}" for r, (lo, hi, _) in sp.items()]
    kind, flips = _sign_words(sp)
    n = max(k for _, _, k in sp.values())
    lead = ("**Its result depends on the day the run starts.**" if flips else "**Started on other days, its result keeps its sign.**")
    return (lead + " The class gives its contract to one of two playbooks by a weight worked out from its own closed trades, so a run's trades depend on the trades "
            f"before them. Run from {n} first days in 2019 and early 2020, the delivered settings net " + _join(parts)
            + f" after costs over the window all those runs share, {COMMON_FROM} to the end"
            + (f"; the sign changes on {_join(flips)}" if flips else f": {_signs(sp)} from every first day") + ". The tables of this section are the runs started on " + RECORD_FROM
            + ", one of those draws (\"How much a result depends on the day the run starts\" below).")


def start_note(tag, cand):
    """One sentence for a candidate's note (an alternative, say): its spread over first days ('' when not tested)."""
    sp = start_spread(tag, cand)
    if not sp:
        return ""
    kind, flips = _sign_words(sp)
    n = max(k for _, _, k in sp.values())
    return (f"Run from {n} first days, it nets " + _join(f"between {_usd(lo)} and {_usd(hi)} a day on {r}" for r, (lo, hi, _) in sp.items())
            + f" after costs over the window those runs share, {COMMON_FROM} to the end"
            + (f": the sign changes on {_join(flips)}, so its score on the runs of record is one draw and not a property of its settings" if flips else "")
            + " (\"How much a result depends on the day the run starts\" above).")


def md_start_159():
    tab, missing = start_table("159")
    if not any(f is not None for _, _, rows in tab for d, rid, f, _ in rows if rid.startswith("aprobe_")):
        return ""
    L = ["**How much a result depends on the day the run starts.** The class gives its one contract to the trend playbook or to the range playbook by a weight it works out "
         "from its own closed trades (\"What it trades on\" above), and on one bar the two playbooks can point in opposite directions. Which trades a run makes "
         "therefore depends on the trades it made before, back to its first day. Two comparisons show how much.", ""]
    mm = [(c, mini_micro(c, r)) for c in START_CANDS for r in ("NQ", "ES")]
    mm = [(c, m) for c, m in mm if m]
    if mm:
        L += ["*A mini and its micro.* The micro contracts' histories on the test machine begin later than the minis', and a micro's prices differ from its mini's by a "
              "tick here and there, so this comparison mixes other prices with another first day. Each line is over the micro's history, in index points before costs.", ""]
        for c, m in mm:
            L.append(f"- Candidate `{c}`, {m['mini']} against {m['micro']}, from {m['first'].isoformat()}: {m['n_mini']:,} trades and {_pts(m['pts_mini'])} points on {m['mini']}, "
                     f"{m['n_micro']:,} trades and {_pts(m['pts_micro'])} points on {m['micro']}"
                     + f"; of the {m['shared']:,} entry times the two runs share, {m['same']:,} are on the same side.")
        L.append("")
    end = next((parity.meta(rid)["to"] for _, _, rows in tab for _, rid, f, _ in rows if f is not None), None)
    L += ["*The same instrument, another first day.* Candidates " + _join(f"`{c}`" for c in START_CANDS) + " were run again on NQ and on ES, with one-minute fills and their "
          "own settings, from four later first days (the note written before these runs is `evidence/studies/ATS_159_start_design.md`). The table gives each run over the "
          f"window all five share, {COMMON_FROM} to the last day" + (f" ({_date(end).isoformat()})" if end else "") + ", after costs, and how its entries in that window "
          "compare with those of the run of record, the one the tables of this section use.", "",
          "| Candidate | Instr. | Run started | Trades entered in the window | Net $/day in the window | Sharpe in the window | Entry times shared with the run of record | Of those, on the same side |",
          "|---|---|---|---:|---:|---:|---:|---:|"]
    for c, r, rows in tab:
        for day, rid, f, sh in rows:
            if f is None:
                continue
            L.append(f"| `{c}` | {r} | {day}" + (" (run of record)" if rid.startswith("afin1_") else "") + f" | {f['trades']:,} | {_usd(f['usd'])} | "
                     + (mkreport._num(f["sharpe"]) if f["sharpe"] is not None else "n/a") + " | " + (f"{sh[0]:,}" if sh else "") + " | " + (f"{sh[1]:,}" if sh else "") + " |")
    L.append("")
    S_, R_ = [], []
    for c in START_CANDS:
        sp = start_spread("159", c)
        if sp:
            S_.append(f"`{c}`: " + _join(f"{_usd(lo)} to {_usd(hi)} a day on {r} over {k} first days" for r, (lo, hi, k) in sp.items()))
            kind, flips = _sign_words(sp)
            R_.append(f"the draws of `{c}` " + (f"change sign on {_join(flips)}" if flips else f"keep their sign ({_signs(sp)})"))
    if S_:
        L.append("The range of the net result over the window, by candidate: " + "; ".join(S_) + ". The settings, the prices and the costs are the same in every run of a "
                 "line; only the first day differs. A figure of this class in a back-test is therefore one draw of a process that depends on where the run begins, and a "
                 "strategy started on a chart begins with empty records on the day that chart loads. In this test " + _join(R_) + ". The final comparison was made on "
                 "the runs of record and was not changed by this test (the note fixed that before the runs).")
    if missing:
        L.append("")
        L.append("Not finished when this README was built: " + _join(f"`{r}`" for r in missing) + ".")
    return "\n".join(L)


def md(tag):
    if tag != "159":
        return ""
    extra = md_start_159()
    return md_159() + ("\n\n" + extra if extra else "")


if __name__ == "__main__":
    print(md(sys.argv[1]))
