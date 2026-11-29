"""The reference set-up of each strategy over the days of the author's forward test, beside the site's own figures.

The order of the sections follows the ranking of atsforwardtest.com, and each reference set-up is the published recipe
of its strategy. The saved site gives results and no settings, so whether a row there runs the published recipe can only
be judged from its figures. This module puts the two side by side over the same days:

  the site    forwardtest/book.csv of the archive (the site as saved on 2026-11-17): closed trades, share of winners, result;
              a simulation in real time, before costs
  here        the research class's run of the reference set-up on NQ in the Analyzer (standard fills, one contract, before
              costs), trades that end from the row's first day to the last day of the history here

    python3 -B ftcheck.py            the table for every strategy of the registry, as text
"""
import csv
import os
import re
import sys

S = "/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad"
for _p in ("/opt", "/opt/lib", "/opt/deliver", "/opt/atsopt"):
    if S + _p not in sys.path:
        sys.path.insert(0, S + _p)
import pandas as pd   # noqa: E402
import atsrun         # noqa: E402
import sel            # noqa: E402

ARCHIVE = "/mnt/data/ats-strategies"
BOOK = ARCHIVE + "/forwardtest/book.csv"
SAVED = "2026-11-17"
LAST = pd.Timestamp("2026-11-13")       # the last day of the back-test history
# registry tag -> the name of the site's row that carries the strategy's own name (None: the saved site has no such row)
ROWS = {"115": "Strategy 115", "134": "Strategy 134", "2Enh": "Strategy 2 Enhanced", "159": "Strategy 159", "210A": "Strategy 210 A",
        "210B": "Strategy 210 B", "5Enh": "Strategy 5 Enhanced", "130": "Strategy 130", "4Enh": "Strategy 4 Enhanced", "4455": "Strategy 4455",
        "133": "Strategy 133 — 27 Min", "101v2": "Strategy 101 V2", "120aEnhJuly": "Strategy 120 A", "120aJune": "Strategy 120 A",
        "3EnhFeb": None, "3EnhJuly": None, "131": None}
ALL = ("115", "134", "2Enh", "159", "210A", "5Enh", "210B", "130", "4Enh", "4455", "133", "101v2", "120aEnhJuly", "3EnhFeb", "3EnhJuly", "120aJune", "131")


def _money(v):
    return ("−" if v < 0 else "") + f"${abs(v):,.0f}"


def site_row(tag):
    name = ROWS.get(tag)
    if not name:
        return None
    for r in csv.DictReader(open(BOOK, encoding="utf-8")):
        if r["name"] == name:
            return r
    return None


def page_measures(slug):
    """The measures table of a saved strategy page -> {measure: text}; {} when the page was not saved."""
    p = f"{ARCHIVE}/forwardtest/strategy/{slug}.md"
    if not os.path.exists(p):
        return {}
    out = {}
    for line in open(p, encoding="utf-8"):
        m = re.match(r"\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|\s*$", line)
        if m and m.group(1) not in ("Measure", "---"):
            out[m.group(1)] = m.group(2)
    return out


def reference_trades(tag):
    _, rid = atsrun.parity_ids(atsrun.entry(tag), "NQ")
    if not os.path.exists(f"{sel.S}/results/{rid}/trades.csv"):
        return None, rid
    return sel.read_trades(rid), rid


def window(t, since):
    """The trades of a list that end from `since` to the last day of the history -> counts and sums."""
    d = pd.to_datetime(t.t_out)
    w = t[(d >= since) & (d < LAST + pd.Timedelta(days=1))]
    out = dict(trades=len(w), days=0, net=0.0, win=None, avg_loss=None, avg_win=None, last=None)
    if len(t):
        out["last"] = pd.to_datetime(t.t_out).max().date()
    if len(w):
        lose, gain = w.profit[w.profit <= 0], w.profit[w.profit > 0]
        out.update(days=pd.to_datetime(w.t_out).dt.date.nunique(), net=float(w.profit.sum()), win=100.0 * len(gain) / len(w),
                   avg_loss=float(lose.mean()) if len(lose) else None, avg_win=float(gain.mean()) if len(gain) else None)
    return out


def compare(tag):
    """-> None when the reference run is not here, else {'tag', 'label', 'site' (row or None), 'since', 'ref' (window figures), 'ratio'}."""
    e = atsrun.entry(tag)
    t, rid = reference_trades(tag)
    if t is None:
        return None
    r = site_row(tag)
    out = {"tag": tag, "label": e["id"], "site": r, "run": rid, "since": None, "ref": None, "ratio": None}
    if r:
        out["since"] = pd.Timestamp(f"{r['since']} 2026")
        out["ref"] = window(t, out["since"])
        n = float(r["closed_trades"])
        out["ratio"] = out["ref"]["trades"] / n if n else None
    else:
        out["ref"] = window(t, LAST + pd.Timedelta(days=1))
    return out


def _near(c):
    return c["ratio"] is not None and 0.75 <= c["ratio"] <= 4.0 / 3.0


def _join(names):
    names = list(names)
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def _extra_5enh(c):
    """What the first grid's nearest set to a deployment with the default stop does, in the window and over the history."""
    import numpy as np
    pg = page_measures(c["site"]["page_slug"])
    if not pg.get("Median trade") or not pg.get("Average loss"):
        return ""
    e = atsrun.entry("5Enh")
    try:
        g = atsrun.load_stage1(e, "NQ", "s1")
    except Exception:
        return ""
    P = g.params.reset_index(drop=True)
    want = dict(BarMinutes=33, StopLossTicks=40, TakeProfitTicks=80, ExitCrossoverBars=1, SessionStartTime=123000, SessionEndTime=100000)
    flags = dict(UseStopLoss="True", UseTakeProfit="False", UseTrailingStop="False", UseMaxDailyTrades="False")
    m = np.ones(len(P), bool)
    for k, v in want.items():
        m &= P[k].astype(float) == float(v)
    for k, v in flags.items():
        m &= P[k].astype(str) == v
    idx = np.where(m)[0]
    if len(idx) != 1:
        return ""
    i = int(idx[0])
    w = (g.cal >= c["since"]) & (g.cal <= LAST)
    gross = g.ticks[i] * g.tick_value
    net = g.net("sel")[i] * g.tick_value
    by_year = {int(y): float(gross[g.years == y].sum()) for y in sorted(set(g.years))}
    years = [y for y, v in by_year.items() if v < 0]
    best = max(by_year, key=by_year.get)
    return (f"- **5 Enhanced.** The site's page gives a median trade of {pg['Median trade']} and an average loss of {_loss(pg['Average loss'])}. On NQ that is the size of the "
            "class's default stop of 40 ticks ($200), which the reference set-up switches off as the author's June post did for its back-tests (\"All strategies come "
            "with take profit and stop loss as TRUE in default. I set these to FALSE for all backtests shown above.\"). The reference set-up's average loss in the "
            f"window is {_money(-c['ref']['avg_loss'])}. In the first grid, the set nearest to a deployment with that stop on and entries through most of the day "
            "(33-minute bars, entry hours 12:30 to 10:00 Central, the stop on at 40 ticks, target, trailing stop and daily cap off) makes "
            f"{int(g.trades[i][w].sum())} trades on {int((g.trades[i][w] > 0).sum())} days in the window and {_money(gross[w].sum())} before costs, against the site's "
            f"{c['site']['closed_trades']} trades and {_money(float(c['site']['net']))}. Over the whole history that set makes {_money(gross.sum())} before costs on "
            f"{int(g.trades[i].sum()):,} trades and {_money(net.sum())} after the grid study's approximate costs. Before costs it loses in "
            f"{_join(str(y) for y in years)}, and {best} is its best year ({_money(by_year[best])}).")


def _loss(text):
    """A loss as the site prints it ("−$205") without its sign."""
    return text.lstrip("−-").strip()


def _extra(c):
    tag, ref = c["tag"], c["ref"]
    if tag == "159" and ref["trades"] == 0:
        return (f"- **159.** Its reference set-up makes its last trade on {ref['last']} (\"The second grid of 159\"), so it has no trade in the window; "
                f"the site's row has {int(float(c['site']['closed_trades'])):,} closed trades there, so it runs other settings.")
    if tag == "5Enh":
        return _extra_5enh(c)
    if tag == "4Enh":
        pg = page_measures(c["site"]["page_slug"])
        if pg.get("Median trade") and pg.get("Average loss") and ref["avg_loss"] is not None:
            return (f"- **4 Enhanced.** The site's page gives a median trade of {pg['Median trade']} and an average loss of {_loss(pg['Average loss'])}, the size of the class's "
                    f"default stop of 40 ticks on NQ. The reference set-up has the stop off, as in the author's June back-tests, and its average loss in the window is "
                    f"{_money(-ref['avg_loss'])}. The first grid runs the stop both off and on (40 or 160 ticks on NQ).")
    if tag == "130":
        return ("- **130.** The author's table of July 2026 lists 130 on 1,000-tick bars; the classes here run it on 5-minute bars, the minute series its replica "
                "was audited on (2025-11-01 to 2026-11-13).")
    if tag == "3EnhFeb":
        return ("- **3 Enhanced.** The site has rows named \"Strategy 3 A\" to \"Strategy 3 D\". The author's forward-test package of July 2026 has open classes of "
                "those names (`Strategy3_A_Enhanced.cs` to `Strategy3_D_Enhanced.cs`), so they are not taken here as rows of the licensed 3 Enhanced builds "
                "this folder's classes come from.")
    if tag in ("120aEnhJuly", "120aJune"):
        return ""
    return ""


def table_md(tags):
    """The paragraph, the table and the notes for the strategies of a document ('' when none of them has a reference run here)."""
    cs = [c for c in (compare(t) for t in tags) if c]
    if not cs:
        return ""
    L = ["| Strategy | Row on the site (first day) | Site: closed trades | Site: winners | Site: result | Reference set-up, same days: trades | Winners | Result before costs |",
         "|---|---|---:|---:|---:|---:|---:|---:|"]
    for c in cs:
        r, w = c["site"], c["ref"]
        if not r:
            L.append(f"| {c['label']} | no row under this name | | | | | | |")
            continue
        win = f"{w['win']:.0f}%" if w["win"] is not None else "n/a"
        L.append(f"| {c['label']} | \"{r['name']}\" ({c['since'].strftime('%Y-%m-%d')}) | {int(float(r['closed_trades'])):,} | {float(r['win_rate_pct']):.0f}% | "
                 f"{_money(float(r['net']))} | {w['trades']:,} | {win} | {_money(w['net']) if w['trades'] else 'n/a'} |")
    with_row = [c for c in cs if c["site"]]
    near = [c for c in with_row if _near(c)]
    far = [c for c in with_row if not _near(c)]
    s = ("**The reference set-ups against the author's forward test.** The sections follow the ranking of atsforwardtest.com, and each reference set-up is the "
         "published recipe of its strategy (the note quoted in each section says where it comes from). The saved site gives results and no settings, so whether a "
         "row there runs the published recipe can only be judged from its figures. The table puts the two side by side over the same days: the site's row as saved "
         f"on {SAVED} (closed trades, share of winners, result; a simulation in real time, before costs) and the reference set-up in the Analyzer on NQ, from the "
         f"row's first day to {LAST.strftime('%Y-%m-%d')}, the last day of the history here (standard fills, one contract, before costs; the site's rows run on "
         "to the day the pages were saved).\n\n" + "\n".join(L) + "\n\n")
    if near:
        s += (f"The number of trades is within a quarter of the site's for {_join(c['label'] for c in near)}. ")
        opp = [c for c in near if (c["ref"]["net"] < 0) != (float(c["site"]["net"]) < 0)]
        if opp:
            s += (f"Agreement in number is not agreement in result: {_join(c['label'] for c in opp)} "
                  f"{'ends' if len(opp) == 1 else 'end'} the window on the other side of zero from the site's row. ")
    if far:
        s += (f"For {_join(c['label'] for c in far)} the reference set-up trades much less or much more often than the site's row, or not at all. ")
    s += ("A difference can come from settings the site does not publish, from another bar series, or from the difference between a simulation in real time and a "
          "back-test on bars; the comparison cannot say which. What follows from it is narrow: the site's record of a strategy is not a record of the reference "
          "set-up of this folder, and less still of the settings delivered here. The ranking only fixes the order of the sections.")
    notes = [x for x in (_extra(c) for c in cs) if x]
    if notes:
        s += "\n\n" + "\n".join(notes)
    return s


if __name__ == "__main__":
    print(table_md(sys.argv[1:] or ALL))
