#!/usr/bin/env python3
"""
W4 Strategy Showcase — builds site/index.html (+ data.json) from the LIVE NT8 db.

Runs on the VPS with the seed bundle's embedded Python (stdlib only).
Usage:
    python showcase_build.py                      # auto-find NT8 db
    python showcase_build.py <path-to-db>         # explicit db (or a snapshot)

Method (validated 2026-06-04 against NT8's own Trade Performance report):
  1. Snapshot the db first — NT8 writes it live; reading in place mid-write
     returns "disk image is malformed".
  2. Direction from Orders.OrderAction joined on (OrderId, Account):
     0 Buy / 1 BuyToCover -> +1;  2 Sell / 3 SellShort -> -1.
  3. Group per CONTRACT (Instrument id), window-bound fills FIRST, then FIFO
     from flat. P&L via canonical point values.
"""
import html
import json
import os
import shutil
import sqlite3
import sys
import tempfile
from collections import defaultdict, deque
from datetime import datetime, timedelta, timezone

# ----------------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------------
FORWARD_TEST_START_CT = datetime(2026, 7, 19)   # W4 book go-live
UTC_TO_CT = -5                                   # CDT; flip to -6 after Nov 1
ACTIVE_WITHIN_HOURS = 30                         # last trade newer than this -> LIVE
QUARANTINE_106 = True                            # drop 106 out-of-window trades
                                                 # (pre-patch churn; set False once
                                                 # the 2026-07-22 patch is deployed)
SHOW_STORE_BUTTONS = False                       # True on the public site build;
                                                 # subscribers don't need Buy/License
SHOW_NEW_BADGE = False                           # subscriber site: off (user 7/23);
                                                 # public site: on, marks young records
FEED_MAX_AGE_MIN = 15                            # ignore showcase_feed.csv older than this
SITE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "site")

PV = {'NQ': 20, 'MNQ': 2, 'ES': 50, 'MES': 5, 'GC': 100, 'MGC': 10,
      'HG': 25000, 'MHG': 2500, 'CL': 1000, 'MCL': 100, 'M2K': 5, 'RTY': 50,
      'YM': 5, 'MYM': 0.5, 'ZB': 1000, 'ZN': 1000, '6E': 125000}

# Clean-name bridge: VPS account -> (strategy, instrument, tier, backtest PF,
# window CT).  Source of truth: Wave4_41_account_map.csv reconciled against the
# VPS Accounts table 2026-07-23.
BOOK = {
    "SimAccount3_NQ_59":                ("Strategy 3",      "NQ",  "Core",      2.47,  "01:45-04:45"),
    "SimAccount15_NQ57min_811":         ("Strategy 15c",    "NQ",  "Core",      24.26, "07:15-09:15"),
    "SimAccount99_1400tick":            ("AutoStrategy 99", "NQ",  "Core",      16.42, "11:30-15:00"),
    "SimAccount108v2_min5":             ("Strategy 108",    "NQ",  "Core",      2.73,  "08:30-11:00"),
    "SimAccount42_NQ_86min":            ("Strategy 42",     "NQ",  "Core",      4.20,  "07:00-11:00"),
    "SimAccount115_NQ_73min":           ("Strategy 115",    "NQ",  "Core",      3.45,  "12:30-16:00"),
    "SimAccount14_GC_88min":            ("Strategy 14",     "GC",  "Core",      2.26,  "17:00-20:00"),
    "SimAccount14__ES_62min":           ("Strategy 14",     "ES",  "Core",      3.43,  "03:15-06:30"),
    "SimAccount5_NQ_44min":             ("Strategy 5",      "NQ",  "Core",      2.51,  "21:30-01:00"),
    "SimAccount6_NQ_59min":             ("Strategy 6",      "NQ",  "Core",      12.46, "14:30-16:00"),
    "SimAccount44_NQ16min_00-224":      ("Strategy 44",     "NQ",  "Core",      2.56,  "05:30-09:15"),
    "SimAccount3enhanced":              ("Strategy 3Enh",   "NQ",  "Core",      4.84,  "01:00-01:30"),
    "SimAccount104_NQ_33min":           ("Strategy 104",    "NQ",  "Core",      2.50,  "00:30-01:00"),
    "SimAccount108v2":                  ("Strategy 108v2",  "NQ",  "Core",      7.99,  "17:00-18:15"),
    "SimAccountStrategy41ES_22min":     ("Strategy 41",     "ES",  "Core",      10.72, "17:15-18:30"),
    "SimAccount54_NQ_28min":            ("Strategy 54",     "NQ",  "Core",      2.79,  "13:00-15:45"),
    "SimAccount3_ZN_59min":             ("Strategy 3",      "ZN",  "Core",      2.06,  "05:45-09:45"),
    "SimAccount77_MNQ_70min":           ("Strategy 77c",    "MNQ", "Core",      13.10, "07:00-09:15"),
    "SimAccount77_MNQ74min":            ("Strategy 77c",    "MNQ", "Core",      12.52, "09:00-11:30"),
    "SimAccountStrategy49_ZB_90min_50SL": ("Strategy 49",   "ZB",  "Core",      7.33,  "09:15-09:45"),
    "SimAccount121A_NQ_1000tick":       ("Strategy 121",    "NQ",  "Core",      2.11,  "01:45-05:30"),
    "SimAccount49_ZB_42min":            ("Strategy 49",     "ZB",  "Core",      4.44,  "17:45-20:30"),
    "SimAccount47_CL_3min_100SL":       ("Strategy 47",     "CL",  "Core",      99.0,  "05:00-06:45"),
    "SimAccount47_RTY_5min_100SL":      ("Strategy 47",     "RTY", "Core",      99.0,  "00:15-03:15"),
    "SimAccount130_NQ_1000tick":        ("Strategy 130",    "NQ",  "Core",      4.77,  "12:00-13:30"),
    "SimAccount131_NQ_OF5min":          ("Strategy 131",    "NQ",  "Core",      4.14,  "21:30-01:30"),
    "SimAccount132_NQ_OF5min":          ("Strategy 132",    "NQ",  "Core",      3.63,  "09:45-11:45"),
    "SimAccount133_MNQ_150tick":        ("Strategy 133",    "MNQ", "Core",      2.63,  "21:45-00:00"),
    "SimAccount134_NQ_34min":           ("Strategy 134",    "NQ",  "Core",      2.37,  "17:30-22:45"),
    "SimAccount3_NQ_32min":             ("Strategy 3",      "NQ",  "Satellite", 1.92,  "01:00-05:45"),
    "SimAccount3_NQ_88min":             ("Strategy 3",      "NQ",  "Satellite", 1.60,  "06:15-10:30"),
    "SimAccount89GC_1000":              ("Strategy 89",     "GC",  "Satellite", 1.47,  "17:00-21:45"),
    "SimAccountStrategy6_33min":        ("Strategy 6",      "NQ",  "Satellite", 1.43,  "17:00-19:15"),
    "SimAccount9_NQ_73min":             ("Strategy 9",      "NQ",  "Satellite", 1.85,  "07:30-11:15"),
    "SimAccount106_MGC":                ("Strategy 106",    "MGC", "Satellite", 1.31,  "06:45-10:30"),
    "SimAccount42_ES_83min":            ("Strategy 42",     "ES",  "Satellite", 1.68,  "17:00-21:15"),
    "SimAccount94NQ1000ticks":          ("Strategy 94",     "NQ",  "Satellite", 1.47,  "22:30-05:00"),
    "SimAccount1_GC_88min":             ("Strategy 1",      "GC",  "Satellite", 1.57,  "09:15-12:30"),
    "SimAccount0_GC_1000tick":          ("Strategy 0",      "GC",  "Satellite", 1.59,  "02:00-06:15"),
    "SimAccount121B_NQ_OF5min":         ("Strategy 121",    "NQ",  "Satellite", 1.84,  "22:00-01:45"),
    "SimAccount121C_NQ_OF5min":         ("Strategy 121",    "NQ",  "Satellite", 1.61,  "09:45-12:15"),
    "SimAccount0_NQ_1000tick":          ("Strategy 0",      "NQ",  "Satellite", 1.43,  "23:30-06:15"),
    "SimAccount106_MHG":                ("Strategy 106",    "MHG", "Satellite", 1.35,  "17:00-22:00"),
    "SimAccount39_ES_20min":            ("Strategy 39",     "ES",  "Tactical",  5.17,  "all-session"),
    "SimAccount120a_NQ_60min":          ("Strategy 120a",   "NQ",  "Tactical",  99.0,  "all-session"),
    "SimAccountStrategy47_NQ_16min":    ("Strategy 47",     "NQ",  "Tactical",  8.65,  "all-session"),
}

QUARANTINE_WINDOWS = {          # account -> entry window (CT) enforced pre-patch
    "SimAccount106_MGC": ("06:45", "10:30"),
    "SimAccount106_MHG": ("17:00", "22:00"),
}

# The W4 APM fleet. APMs copy the children's trades, so their P&L is shown in
# its own section and never mixed into the strategy book (that would double-count).
APMS = {
    "SimPMSentinel_W4":          "Sentinel",
    "SimPMHadiyav24_W4":         "Hadiya v24",
    "SimPMHadiyav25_W4":         "Hadiya v25",
    "SimPMHadiyav26_W4":         "Hadiya v26",
    "SimPMHadiya27_v1_W4":       "Hadiya v27",
    "SimPMTessaTarget_v1_W4":    "Tessa Target",
    "SimPMTracyTrail_v1_W4":     "Tracy Trail",
    "SimPMCaryConformal_v1_W4":  "Cary Conformal",
    "SimPMContraryCarl_v1_W4":   "Contrary Carl",
}

CONTACT = "celanbryant@gmail.com"

# ----------------------------------------------------------------------------
# Extraction
# ----------------------------------------------------------------------------
EPOCH_TICKS = 621355968000000000


def ticks_to_ct(t):
    return (datetime(1970, 1, 1) + timedelta(seconds=(t - EPOCH_TICKS) / 1e7)
            + timedelta(hours=UTC_TO_CT))


def find_db():
    for cand in (
        os.path.expanduser("~/Documents/NinjaTrader 8/db/NinjaTrader.sqlite"),
        os.path.join(os.environ.get("USERPROFILE", ""),
                     "Documents", "NinjaTrader 8", "db", "NinjaTrader.sqlite"),
        os.path.join(os.environ.get("ONEDRIVE", ""),
                     "Documents", "NinjaTrader 8", "db", "NinjaTrader.sqlite"),
    ):
        if cand and os.path.isfile(cand):
            return cand
    sys.exit("NT8 db not found - pass its path: python showcase_build.py <db>")


def snapshot(db_path):
    fd, snap = tempfile.mkstemp(suffix=".sqlite")
    os.close(fd)
    shutil.copy2(db_path, snap)
    return snap


def hhmm(s):
    h, m = s.split(":")
    return int(h) * 60 + int(m)


def in_window(minute_of_day, w):
    lo, hi = hhmm(w[0]), hhmm(w[1])
    return lo <= minute_of_day <= hi if lo <= hi else (minute_of_day >= lo or minute_of_day <= hi)


def closed_trades(conn, start_ct):
    """FIFO-from-flat closed round trips per account since start_ct (CT)."""
    root = {i: n for i, n in conn.execute(
        "SELECT i.Id, m.Name FROM Instruments i "
        "JOIN MasterInstruments m ON i.MasterInstrument = m.Id")}
    aname = {r[0]: r[1] for r in conn.execute("SELECT Id, Name FROM Accounts")}
    rows = conn.execute(
        "SELECT e.Account, e.Instrument, e.Time, e.Price, e.Quantity, o.OrderAction "
        "FROM Executions e JOIN Orders o "
        "  ON e.OrderId = o.OrderId AND e.Account = o.Account "
        "ORDER BY e.Account, e.Instrument, e.Time, e.Id").fetchall()

    fills = defaultdict(list)
    for a, i, t, p, q, oa in rows:
        ct = ticks_to_ct(t)
        if ct < start_ct:
            continue
        name = aname.get(a, str(a))
        if not (name.startswith("SimAccount") or name in APMS):
            continue
        d = 1 if oa in (0, 1) else -1
        fills[(name, i)].append((ct, p, q, d))

    trades = defaultdict(list)          # account -> [(entry_ct, exit_ct, pnl)]
    quarantined = defaultdict(int)
    for (name, inst), evs in fills.items():
        pv = PV.get(root.get(inst))
        if pv is None:
            continue
        open_lots = deque()             # (dir, price, qty, entry_ct)
        for ct, price, qty, d in evs:
            q = qty
            while q > 0 and open_lots and open_lots[0][0] != d:
                od, op, oq, oct = open_lots.popleft()
                take = min(q, oq)
                pnl = (price - op) * take * pv * od
                keep = True
                if QUARANTINE_106 and name in QUARANTINE_WINDOWS:
                    if not in_window(oct.hour * 60 + oct.minute,
                                     QUARANTINE_WINDOWS[name]):
                        quarantined[name] += 1
                        keep = False
                if keep:
                    trades[name].append((oct, ct, pnl))
                q -= take
                if oq > take:
                    open_lots.appendleft((od, op, oq - take, oct))
            if q > 0:
                open_lots.append((d, price, q, ct))
    for name in trades:
        trades[name].sort(key=lambda x: x[0])
    return trades, quarantined


def read_feed(db_path):
    """showcase_feed.csv written by ShowcaseFeed.cs inside NT8 (unrealized P&L).
    Returns {account: (unrealized, position_str)}, or {} if absent/stale."""
    feed_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(db_path))),
                             "showcase_feed.csv")
    if not os.path.isfile(feed_path):
        return {}
    try:
        with open(feed_path, encoding="utf-8-sig") as f:
            header = f.readline()                     # "# showcase_feed v1,<utc> UTC"
            ts = datetime.strptime(header.split(",", 1)[1].strip()[:19],
                                   "%Y-%m-%d %H:%M:%S")
            if datetime.now(timezone.utc).replace(tzinfo=None) - ts > timedelta(minutes=FEED_MAX_AGE_MIN):
                return {}
            f.readline()                              # column header
            out = {}
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 3:
                    out[parts[0]] = (float(parts[1]), parts[2])
            return out
    except Exception:
        return {}


def registered_classes(conn):
    return {r[0].rsplit(".", 1)[-1] for r in
            conn.execute("SELECT Classname FROM Strategies")}


# ----------------------------------------------------------------------------
# Stats
# ----------------------------------------------------------------------------
def trading_day_start(ts):
    """CME-style trading day: rolls at 17:00 CT. Returns the day's 17:00 open."""
    base = ts.replace(hour=17, minute=0, second=0, microsecond=0)
    return base if ts.hour >= 17 else base - timedelta(days=1)


def week_start(ts):
    """Trading week opens Sunday 17:00 CT."""
    d = trading_day_start(ts)
    return d - timedelta(days=(d.weekday() - 6) % 7)


def trading_days_elapsed(start_ct, now_ct):
    """Rough count of CME trading days between start and now (skips Saturday)."""
    n, d = 0, trading_day_start(start_ct)
    end = trading_day_start(now_ct)
    while d <= end:
        if d.weekday() != 5:            # Saturday 17:00 opens nothing
            n += 1
        d += timedelta(days=1)
    return max(n, 1)


def build_rows(trades, now_ct):
    day0 = trading_day_start(now_ct)
    wk0 = week_start(now_ct)
    days = trading_days_elapsed(FORWARD_TEST_START_CT, now_ct)
    out = []
    for acct, meta in BOOK.items():
        strat, instr, tier, bt_pf, window = meta
        ts = trades.get(acct, [])
        gp = sum(p for _, _, p in ts if p > 0)
        gl = -sum(p for _, _, p in ts if p < 0)
        wins = sum(1 for _, _, p in ts if p > 0)
        curve, cum, peak, maxdd = [0.0], 0.0, 0.0, 0.0
        for _, _, p in ts:
            cum += p
            curve.append(round(cum, 2))
            peak = max(peak, cum)
            maxdd = max(maxdd, peak - cum)
        last = ts[-1][1] if ts else None
        status = ("live" if last and (now_ct - last) <= timedelta(hours=ACTIVE_WITHIN_HOURS)
                  else "armed")
        net = round(gp - gl, 2)
        out.append({
            "account": acct, "strategy": strat, "instrument": instr,
            "tier": tier, "window": window, "backtest_pf": bt_pf,
            "trades": len(ts), "net": net,
            "today": round(sum(p for _, x, p in ts if x >= day0), 2),
            "week": round(sum(p for _, x, p in ts if x >= wk0), 2),
            "days": days,
            "per_day": round(net / days, 2),
            "young": days < 10,
            "pf": (round(gp / gl, 2) if gl > 0 else (None if gp == 0 else float("inf"))),
            "wr": (round(100.0 * wins / len(ts), 1) if ts else None),
            "maxdd": round(maxdd, 2), "curve": curve,
            "last_trade": last.strftime("%m/%d %H:%M") if last else None,
            "status": status,
        })
    out.sort(key=lambda r: r["net"], reverse=True)
    return out


def build_apm_rows(trades, now_ct):
    out = []
    for acct, label in APMS.items():
        ts = trades.get(acct, [])
        gp = sum(p for _, _, p in ts if p > 0)
        gl = -sum(p for _, _, p in ts if p < 0)
        wins = sum(1 for _, _, p in ts if p > 0)
        curve, cum, peak, maxdd = [0.0], 0.0, 0.0, 0.0
        for _, _, p in ts:
            cum += p
            curve.append(round(cum, 2))
            peak = max(peak, cum)
            maxdd = max(maxdd, peak - cum)
        last = ts[-1][1] if ts else None
        out.append({
            "account": acct, "name": label,
            "trades": len(ts), "net": round(gp - gl, 2),
            "pf": (round(gp / gl, 2) if gl > 0 else (None if gp == 0 else float("inf"))),
            "wr": (round(100.0 * wins / len(ts), 1) if ts else None),
            "maxdd": round(maxdd, 2), "curve": curve,
            "status": ("live" if last and (now_ct - last) <= timedelta(hours=ACTIVE_WITHIN_HOURS)
                       else "armed"),
        })
    out.sort(key=lambda r: r["net"], reverse=True)
    return out


# ----------------------------------------------------------------------------
# Page
# ----------------------------------------------------------------------------
CSS = """
:root{color-scheme:dark;
 --page:#0d0d0d;--surface:#1a1a19;--surface2:#222220;
 --ink:#ffffff;--ink2:#c3c2b7;--muted:#898781;
 --grid:#2c2c2a;--baseline:#383835;--ring:rgba(255,255,255,0.10);
 --spark:#3987e5;--up:#0ca30c;--dn:#d03b3b;
 --core:#3987e5;--satellite:#199e70;--tactical:#c98500}
*{margin:0;box-sizing:border-box}
body{background:var(--page);color:var(--ink);
 font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif;padding:0 0 64px}
a{color:inherit}
.wrap{max-width:1560px;margin:0 auto;padding:0 28px}
header{padding:44px 0 10px}
.brand{font-size:13px;letter-spacing:.18em;color:var(--muted);text-transform:uppercase}
h1{font-size:34px;font-weight:650;margin:6px 0 4px}
.sub{color:var(--ink2);max-width:64ch}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));
 gap:12px;margin:26px 0 8px}
.tile{background:var(--surface);border:1px solid var(--ring);border-radius:10px;
 padding:14px 16px}
.tile .lbl{font-size:12px;color:var(--muted);text-transform:uppercase;
 letter-spacing:.08em}
.tile .val{font-size:26px;font-weight:650;margin-top:2px}
.tile .note{font-size:12px;color:var(--muted);margin-top:2px}
h2{font-size:19px;font-weight:650;margin:34px 0 12px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}
.card{background:var(--surface);border:1px solid var(--ring);border-radius:12px;
 padding:18px 18px 14px}
.card h3{font-size:17px;font-weight:650}
.card .meta{font-size:12.5px;color:var(--muted);margin:2px 0 10px}
.card .big{font-size:24px;font-weight:650;margin:8px 0 2px}
.kv{display:flex;gap:18px;font-size:13px;color:var(--ink2);margin-top:6px}
.kv b{color:var(--ink);font-weight:600}
.up{color:var(--up)}.dn{color:var(--dn)}
.badge{display:inline-block;font-size:11px;font-weight:600;letter-spacing:.06em;
 text-transform:uppercase;padding:2px 8px;border-radius:99px;
 border:1px solid var(--ring);color:var(--ink2)}
.badge.core{border-color:var(--core);color:var(--core)}
.badge.satellite{border-color:var(--satellite);color:var(--satellite)}
.badge.tactical{border-color:var(--tactical);color:var(--tactical)}
.badge.apm{border-color:#9085e9;color:#9085e9}
.newchip{display:inline-block;font-size:10px;font-weight:700;letter-spacing:.08em;
 padding:1px 6px;border-radius:99px;background:var(--spark);color:#fff;
 margin-left:6px;vertical-align:2px}
.status{font-size:12px;color:var(--ink2);white-space:nowrap}
.dot{display:inline-block;width:7px;height:7px;border-radius:99px;
 background:var(--muted);margin-right:5px;vertical-align:1px}
.dot.live{background:var(--up)}
.tblwrap{overflow-x:auto;background:var(--surface);border:1px solid var(--ring);
 border-radius:12px}
table{border-collapse:collapse;width:100%;min-width:900px}
td .badge{margin-left:8px;font-size:10px;padding:1px 7px;vertical-align:1px}
th,td{padding:8px 10px;text-align:right;font-variant-numeric:tabular-nums;
 border-top:1px solid var(--grid);font-size:13px;white-space:nowrap}
th{color:var(--muted);font-size:11px;text-transform:uppercase;
 letter-spacing:.06em;border-top:none;cursor:pointer;user-select:none;
 position:sticky;top:0;background:var(--surface);z-index:3}
th:first-child,td:first-child{position:sticky;left:0;background:var(--surface);z-index:2}
th:first-child{z-index:4}
tr:hover td:first-child{background:var(--surface2)}
th.sorted{color:var(--ink)}
td.l,th.l{text-align:left}
td .nm{font-weight:600;color:var(--ink)}
td .acct{display:block;font-size:11px;color:var(--muted)}
tr:hover td{background:var(--surface2)}
.cta{display:inline-block;font-size:12px;font-weight:600;padding:4px 10px;
 border-radius:7px;border:1px solid var(--ring);color:var(--ink2);
 text-decoration:none;margin-left:6px}
.cta:hover{border-color:var(--spark);color:var(--ink)}
.cta.buy{border-color:var(--spark);color:var(--spark)}
footer{margin-top:36px;color:var(--muted);font-size:12.5px;max-width:90ch}
footer p{margin-top:6px}
svg.spark{display:block}
"""

JS = """
document.querySelectorAll("th[data-k]").forEach(th => th.addEventListener("click", () => {
  const tb = document.querySelector("#rows"), k = th.dataset.k;
  const dir = th.dataset.dir === "asc" ? "desc" : "asc";
  document.querySelectorAll("th[data-k]").forEach(h => {h.classList.remove("sorted"); h.dataset.dir="";});
  th.classList.add("sorted"); th.dataset.dir = dir;
  [...tb.querySelectorAll("tr")]
    .sort((a, b) => {
      let x = a.dataset[k], y = b.dataset[k];
      const nx = parseFloat(x), ny = parseFloat(y);
      if (!isNaN(nx) && !isNaN(ny)) { x = nx; y = ny; }
      return (x < y ? -1 : x > y ? 1 : 0) * (dir === "asc" ? 1 : -1);
    })
    .forEach(tr => tb.appendChild(tr));
}));
"""


def money(v, signed=True):
    s = "-" if v < 0 else ("+" if signed and v > 0 else "")
    return f"{s}${abs(v):,.0f}"


def spark(curve, w=120, h=30, stroke="var(--spark)"):
    if len(curve) < 2:
        return (f'<svg class="spark" width="{w}" height="{h}">'
                f'<line x1="0" y1="{h-2}" x2="{w}" y2="{h-2}" '
                f'stroke="var(--baseline)" stroke-width="1"/></svg>')
    lo, hi = min(curve), max(curve)
    span = (hi - lo) or 1.0
    pts = []
    n = len(curve) - 1
    for i, v in enumerate(curve):
        x = 2 + i * (w - 4) / n
        y = 3 + (hi - v) * (h - 6) / span
        pts.append(f"{x:.1f},{y:.1f}")
    zero_y = 3 + (hi - 0) * (h - 6) / span if lo <= 0 <= hi else None
    zline = (f'<line x1="0" y1="{zero_y:.1f}" x2="{w}" y2="{zero_y:.1f}" '
             f'stroke="var(--grid)" stroke-width="1"/>') if zero_y is not None else ""
    ex, ey = pts[-1].split(",")
    return (f'<svg class="spark" width="{w}" height="{h}">{zline}'
            f'<polyline points="{" ".join(pts)}" fill="none" stroke="{stroke}" '
            f'stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<circle cx="{ex}" cy="{ey}" r="2.5" fill="{stroke}"/></svg>')


def status_cell(r):
    pos = r.get("pos", "flat")
    if pos != "flat":
        label = ("Long " + pos[1:] if pos.startswith("+")
                 else "Short " + pos[1:] if pos.startswith("-") else pos)
        return ('<span class="status"><span class="dot live"></span>'
                + html.escape(label) + '</span>')
    if r["status"] == "live":
        return '<span class="status"><span class="dot live"></span>Live</span>'
    return '<span class="status"><span class="dot"></span>Armed</span>'


def cta(kind, strat, instr):
    if not SHOW_STORE_BUTTONS:
        return ""
    subj = f"{kind} inquiry - {strat} ({instr})"
    cls = "cta buy" if kind == "Purchase" else "cta"
    return (f'<a class="{cls}" href="mailto:{CONTACT}'
            f'?subject={html.escape(subj.replace(" ", "%20"), quote=True)}">'
            f'{"License" if kind == "License" else "Buy"}</a>')


def render(rows, apm_rows, meta):
    live = sum(1 for r in rows if r["status"] == "live")
    traded = [r for r in rows if r["trades"] > 0]
    book_net = sum(r["net"] for r in rows)
    apm_net = sum(r["net"] for r in apm_rows)
    total_trades = sum(r["trades"] for r in rows)
    featured = sorted(traded, key=lambda r: r["net"], reverse=True)[:3]

    open_net = sum(r.get("unreal", 0.0) for r in rows)
    total_net = book_net + (open_net if meta["has_feed"] else 0.0)
    qq_tiles = (f'<div class="tile"><div class="lbl">Full book realized</div>'
                f'<div class="val {"up" if book_net >= 0 else "dn"}">{money(book_net)}</div>'
                f'<div class="note">closed trades since {meta["start"]}</div></div>')
    if meta["has_feed"]:
        qq_tiles += (f'<div class="tile"><div class="lbl">Full book unrealized</div>'
                     f'<div class="val {"up" if open_net >= 0 else "dn"}">{money(open_net)}</div>'
                     f'<div class="note">open positions, live from NT8</div></div>'
                     f'<div class="tile"><div class="lbl">Full book total</div>'
                     f'<div class="val {"up" if total_net >= 0 else "dn"}">{money(total_net)}</div>'
                     f'<div class="note">realized + unrealized</div></div>')
    tiles = f"""
<div class="tiles">
 {qq_tiles}
 <div class="tile"><div class="lbl">APM book net</div>
  <div class="val {'up' if apm_net >= 0 else 'dn'}">{money(apm_net)}</div>
  <div class="note">{len(apm_rows)} portfolio managers</div></div>
 <div class="tile"><div class="lbl">Strategies deployed</div>
  <div class="val">{len(rows)}</div><div class="note">{live} traded in last {ACTIVE_WITHIN_HOURS}h</div></div>
 <div class="tile"><div class="lbl">Closed trades</div>
  <div class="val">{total_trades}</div><div class="note">{len(traded)} strategies with fills</div></div>
 <div class="tile"><div class="lbl">Data as of</div>
  <div class="val" style="font-size:19px">{meta['asof']} CT</div>
  <div class="note">refreshed every {meta['refresh']} min</div></div>
</div>"""

    apm_cards = []
    for r in sorted([a for a in apm_rows if a["trades"] > 0],
                    key=lambda a: a["net"], reverse=True)[:3]:
        pf = "—" if r["pf"] is None else ("∞" if r["pf"] == float("inf") else f'{r["pf"]:.2f}')
        apm_cards.append(f"""
<div class="card">
 <span class="badge apm">APM</span>
 <h3>{html.escape(r["name"])}</h3>
 <div class="meta">{r["trades"]} trades</div>
 {spark(r["curve"], 244, 56)}
 <div class="big {'up' if r['net'] >= 0 else 'dn'}">{money(r['net'])}</div>
 <div class="kv"><span>PF <b>{pf}</b></span><span>Win <b>{r['wr']:.0f}%</b></span></div>
</div>""")

    cards = []
    for r in featured:
        pf = "—" if r["pf"] is None else ("∞" if r["pf"] == float("inf") else f'{r["pf"]:.2f}')
        cards.append(f"""
<div class="card">
 <span class="badge {r['tier'].lower()}">{r['tier']}</span>
 <h3>{html.escape(r['strategy'])} · {r['instrument']}</h3>
 <div class="meta">window {r['window']} CT · {r['trades']} trades</div>
 {spark(r['curve'], 244, 56)}
 <div class="big {'up' if r['net'] >= 0 else 'dn'}">{money(r['net'])}</div>
 <div class="kv"><span>PF <b>{pf}</b></span><span>Win <b>{r['wr']:.0f}%</b></span></div>
{f"<div style='margin-top:12px'>{cta('License', r['strategy'], r['instrument'])}{cta('Purchase', r['strategy'], r['instrument'])}</div>" if SHOW_STORE_BUTTONS else ""}
</div>""")

    trs = []
    for r in rows:
        pf = "—" if r["pf"] is None else ("∞" if r["pf"] == float("inf") else f'{r["pf"]:.2f}')
        pf_sort = -1 if r["pf"] is None else (999 if r["pf"] == float("inf") else r["pf"])
        wr = "—" if r["wr"] is None else f'{r["wr"]:.0f}%'
        stat = status_cell(r)
        newchip = '<span class="newchip">NEW</span>' if (SHOW_NEW_BADGE and r["young"]) else ""
        trs.append(
            f'<tr data-strategy="{html.escape(r["strategy"])}" data-tier="{r["tier"]}" '
            f'data-net="{r["net"]}" data-pf="{pf_sort}" data-wr="{r["wr"] or -1}" '
            f'data-trades="{r["trades"]}" data-maxdd="{r["maxdd"]}" '
            f'data-today="{r["today"]}" data-week="{r["week"]}" data-perday="{r["per_day"]}" '
            f'data-unreal="{r.get("unreal", 0)}">'
            f'<td class="l"><span class="nm">{html.escape(r["strategy"])} · {r["instrument"]}</span>'
            f'<span class="badge {r["tier"].lower()}">{r["tier"]}</span>{newchip}'
            f'<span class="acct">{html.escape(r["account"])} · {r["window"]} CT</span></td>'
            f'<td class="l">{stat}</td>'
            f'<td>{r["trades"]}</td>'
            f'<td>{wr}</td>'
            f'<td>{pf}</td>'
            f'<td class="{"up" if r["today"] > 0 else "dn" if r["today"] < 0 else ""}">{money(r["today"]) if r["today"] else "$0"}</td>'
            f'<td class="{"up" if r["week"] > 0 else "dn" if r["week"] < 0 else ""}">{money(r["week"]) if r["week"] else "$0"}</td>'
            f'<td class="{"up" if r["net"] > 0 else "dn" if r["net"] < 0 else ""}">{money(r["net"])}</td>'
            + ((f'<td class="{"up" if r["unreal"] > 0 else "dn" if r["unreal"] < 0 else ""}">'
                f'{money(r["unreal"]) if r["unreal"] else "$0"}</td>') if meta["has_feed"] else "")
            + f'<td class="l">{spark(r["curve"])}</td>'
            + (f'<td class="l">{cta("License", r["strategy"], r["instrument"])}'
               f'{cta("Purchase", r["strategy"], r["instrument"])}</td>'
               if SHOW_STORE_BUTTONS else "")
            + '</tr>')

    apm_trs = []
    for r in apm_rows:
        pf = "—" if r["pf"] is None else ("∞" if r["pf"] == float("inf") else f'{r["pf"]:.2f}')
        wr = "—" if r["wr"] is None else f'{r["wr"]:.0f}%'
        stat = status_cell(r)
        apm_trs.append(
            f'<tr><td class="l"><span class="nm">{html.escape(r["name"])}</span>'
            f'<span class="acct">{html.escape(r["account"])}</span></td>'
            f'<td class="l">{stat}</td><td>{r["trades"]}</td><td>{wr}</td><td>{pf}</td>'
            f'<td class="{"up" if r["net"] > 0 else "dn" if r["net"] < 0 else ""}">{money(r["net"])}</td>'
            + ((f'<td class="{"up" if r["unreal"] > 0 else "dn" if r["unreal"] < 0 else ""}">'
                f'{money(r["unreal"]) if r["unreal"] else "$0"}</td>') if meta["has_feed"] else "")
            + f'<td class="l">{spark(r["curve"])}</td></tr>')

    quarantine_note = ("Strategy 106 (MGC/MHG) trades outside the designed window are "
                       "excluded pending deployment of the 2026-07-22 patch. "
                       if meta["quarantined"] else "")

    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Live Strategy Book</title><style>{CSS}</style></head><body>
<div class="wrap">
<header>
 <div class="brand">Forward-Test Book · NinjaTrader 8 · Live Sim</div>
 <div class="sub">This table is generated directly from the NinjaTrader database on the
 machine running the book — every closed trade, every drawdown, refreshed automatically.{
 ' Each strategy is available to license or purchase outright.' if SHOW_STORE_BUTTONS else ''}</div>
</header>
{tiles}
<h2>APM leaderboard</h2>
<div class="cards">{''.join(apm_cards)}</div>
<h2>Portfolio managers</h2>
<div class="tblwrap"><table>
<thead><tr>
 <th class="l">APM</th><th class="l">Status</th><th>Trades</th>
 <th>Win</th><th>PF</th><th>Net P&amp;L</th>
 {'<th>Open P&amp;L</th>' if meta["has_feed"] else ''}
 <th class="l">Equity</th>
</tr></thead>
<tbody>{''.join(apm_trs)}</tbody></table></div>
<h2>Strategy leaders</h2>
<div class="cards">{''.join(cards)}</div>
<h2>The full book</h2>
<div class="tblwrap"><table>
<thead><tr>
 <th class="l" data-k="strategy">Strategy</th>
 <th class="l">Status</th>
 <th data-k="trades">Trades</th><th data-k="wr">Win</th><th data-k="pf">PF</th>
 <th data-k="today">Today</th><th data-k="week">Week</th>
 <th class="sorted" data-k="net" data-dir="desc">Net P&amp;L</th>
 {'<th data-k="unreal">Open P&amp;L</th>' if meta["has_feed"] else ''}
 <th class="l">Equity</th>{'<th class="l">Get it</th>' if SHOW_STORE_BUTTONS else ''}
</tr></thead>
<tbody id="rows">{''.join(trs)}</tbody></table></div>
</div><script>{JS}</script></body></html>"""


# ----------------------------------------------------------------------------
def main():
    db = sys.argv[1] if len(sys.argv) > 1 else find_db()
    snap = snapshot(db)
    try:
        conn = sqlite3.connect(snap)
        ok = conn.execute("PRAGMA integrity_check").fetchone()[0]
        if ok != "ok":
            sys.exit(f"snapshot failed integrity_check: {ok}")
        trades, quarantined = closed_trades(conn, FORWARD_TEST_START_CT)
        classes = registered_classes(conn)
        conn.close()
    finally:
        os.unlink(snap)

    now_ct = datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=UTC_TO_CT)
    rows = build_rows(trades, now_ct)
    apm_rows = build_apm_rows(trades, now_ct)
    feed = read_feed(db)
    for r in rows + apm_rows:
        u, p = feed.get(r["account"], (0.0, "flat"))
        r["unreal"] = round(u, 2)
        r["pos"] = p
    meta = {
        "start": FORWARD_TEST_START_CT.strftime("%b %d, %Y"),
        "asof": now_ct.strftime("%b %d %H:%M"),
        "refresh": 5,
        "quarantined": sum(quarantined.values()),
        "has_feed": bool(feed),
    }

    os.makedirs(SITE_DIR, exist_ok=True)
    with open(os.path.join(SITE_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(render(rows, apm_rows, meta))
    with open(os.path.join(SITE_DIR, "data.json"), "w", encoding="utf-8") as f:
        json.dump({"generated_ct": now_ct.isoformat(), "rows": rows,
                   "apms": apm_rows, "quarantined_106": quarantined,
                   "registered_classes": sorted(classes)}, f, indent=1)

    print(f"[{now_ct:%H:%M:%S}] wrote site/index.html - "
          f"{len(rows)} strategies, {sum(r['trades'] for r in rows)} closed trades, "
          f"book net {sum(r['net'] for r in rows):+,.0f}"
          + (f", quarantined {sum(quarantined.values())} 106 OOW trades" if quarantined else ""))


if __name__ == "__main__":
    main()
