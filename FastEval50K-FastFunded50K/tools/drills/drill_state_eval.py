# DRILL COPY (drills/, 16 Dec 2026): cal_fe/tools/state_eval.py extended for D1 (connection cut) and D2 (NinjaTrader restart)
# drills after ordinary DEMO sessions: configurable pre-drill record baseline (--start/--floor/--confirmed-profit/--model-profit/
# --day-pnl/--verified-rt/--drill-side), --prev-route ordinary|post_drill, --drill-fault d1|d2, stages d1_check and d2_check,
# stopped routes d1 and d2, and count-only failure details (never prints raw log lines).
"""drill_state_eval.py <stage> <state_read output> --day YYYY-MM-DD [--run ID] [--prev-run ID] [--request-utc ISO] [--drill HH:mm]
                 [--marked] [--expect-recovery True|False] [--mvid GUID --build vNN] [--start N] [--floor N]
                 [--confirmed-profit N] [--model-profit N] [--day-pnl N] [--verified-rt N] [--drill-side 1|-1]
                 [--drill-fault d1|d2] [--route r1|r2|r3|d1|d2|emergency] [--prev-route r1|r2|ordinary|post_drill]
Stages: flat_start | clean_restart | handoff_ack | cal_done | d1_check | d2_check | stopped.
Exit 0 only if every check passes; 1 on any failure; 3 for a stopped/d2 run whose settlement is unresolved."""
import json, subprocess
from pathlib import Path
import argparse, os, re, sys
from datetime import datetime, timezone, timedelta
STAGES = {  # completed, held, manualHold, stateOk, validated, recoveryRequired (R101 9.2 table)
    "flat_start": ("True", "False", "False", "True", "True", "False"),
    "clean_restart": ("True", "False", "False", "True", "True", "False"),
    "handoff_ack": ("True", "True", "True", "True", "True", "False"),
    "cal_done": ("True", "True", "False", "True", "True", "True"),
    "d1_check": ("True", "True", None, "True", "True", "True"),
    "d2_check": None,
    "stopped": None,
}
FLAGS = ("completed", "held", "manualHold", "stateOk", "validated", "recoveryRequired")
BOOL = ("True", "False")
KEYS17 = ["format", "account", "mode", "FundedVersion", "start", "floor", "status", "lastEod", "confirmedProfit", "confirmedDate", "modelProfit",
          "modelDate", "dayPnl", "dayPnlDate", "recoveryRequired", "pendingSignal", "pendingDate"]
SIG_RE = r"FP[LS]\d+_[0-9a-f]{32}"   # long (FPL) or short (FPS) drill signal
HOLD_MANUAL = " HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"   # R109 2.5
HOLD_COMM = " HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"
HOLD_CONN_RE = re.compile(
    r"^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d\.\d{3} HOLD: "
    r"(?:connection lost, orders (?:Disconnected|Disconnecting|ConnectionLost|Connected|Connecting), "
    r"prices (?:Disconnected|Disconnecting|ConnectionLost|Connected|Connecting)"
    r"|order or price connection unavailable)"
    r", reconcile orders, fills, positions and cash manually before restart \(no new entries until restart\)$"
)
D1_ALLOWED_FAULTS = (
    re.compile(r"^additional safety fault: protection unverified for 15 seconds with open exposure, check closing orders and connection$"),
    re.compile(r"^additional safety fault: manual recovery, all authored order actions disabled until restart$"),
    re.compile(r"^additional safety fault: commission unverified, reconcile calibration trade and cash manually$"),
    re.compile(r"^additional safety fault: trade cash or cleanup unconfirmed for 60 seconds$"),
    re.compile(r"^additional safety fault: zero-net trade unconfirmed for 60 seconds, reconcile cash and orders manually$"),
    re.compile(r"^additional safety fault: connection lost, orders \w+, prices \w+, reconcile orders, fills, positions and cash manually before restart$"),
    re.compile(r"^additional safety fault: order or price connection unavailable, reconcile orders, fills, positions and cash manually before restart$"),
)
D2_ALLOWED_FAULTS = (
    re.compile(r"^additional safety fault: manual recovery, all authored order actions disabled until restart$"),
)
FPX_SUB_RE = re.compile(r"FPX[1-9][0-9]*_FP[LS]\d+_[0-9a-f]{32} (?:returned order |returned null|submission uncertain)")
HOLD_RE, FAULT_RE = r"\S+ \S+ HOLD: ", r"\S+ \S+ additional safety fault: "


def num_eq(actual, expected):
    try:
        return abs(float(actual) - float(expected)) <= 1e-6
    except Exception:
        return actual == expected


def d1_fault_disqualifiers(lines):
    faults = [l.rstrip() for l in lines if re.match(FAULT_RE, l)]
    return [f for f in faults if not any(p.match(f[24:]) for p in D1_ALLOWED_FAULTS)]


def d2_fault_disqualifiers(lines):
    faults = [l.rstrip() for l in lines if re.match(FAULT_RE, l)]
    return [f for f in faults if not any(p.match(f[24:]) for p in D2_ALLOWED_FAULTS)]


def d1_conn_audit(lines, cu_re, cc_re, c_cn_fn):
    """Check startup separately so a deferred pair cannot count as the D1 loss."""
    start = next((i for i, l in enumerate(lines) if trading(l)), len(lines))
    bad = conn_problems(lines[:start], scheduled=True)
    saw_loss = False
    saw_reconnect = False
    for l in lines[start:]:
        if not c_cn_fn(l):
            continue
        m = cu_re.match(l)
        if m:
            st, pst, _pv, _ppv, lst, lpst, defer = m.groups()
            if defer == "True":
                bad.append("deferral after drill activity")
            if st != "Connected" or pst != "Connected":
                saw_loss = True
            elif saw_loss and (lst, lpst) == ("Connected", "Connected"):
                saw_reconnect = True
            if (st,pst,lst,lpst)!=("Connected",)*4: saw_reconnect=False
        elif cc_re.match(l):
            bad.append("clearance after drill activity")
        else:
            bad.append("malformed connection line")
    return saw_loss, saw_reconnect, bad

def cal_faults(lines):
    """R139 E2 (calibration copy only): the one expected overnight fault of a normal calibration, "trade cash or cleanup unconfirmed
    for 60 seconds", after the NaN expected cash, the commission HOLD and the long close, at least 58 s after the cash line, is not a
    fault here; anything else is. Returns the disqualifying fault lines."""
    faults = [l for l in lines if re.match(r"\S+ \S+ additional safety fault: ", l)]
    expected = "additional safety fault: trade cash or cleanup unconfirmed for 60 seconds"
    if len(faults) != 1 or faults[0].rstrip()[24:] != expected:
        return faults
    cash = [l for l in lines if l[24:].startswith("cash expected NaN from 50565.08,")]
    if len(cash) != 1:
        return faults
    span = lines[lines.index(cash[0]) + 1:lines.index(faults[0])]
    if not any(l[24:].startswith("HOLD: commission unverified,") for l in span):
        return faults
    if not any(l[24:].startswith("closed long 1 micros,") for l in span):
        return faults
    from datetime import datetime as _cdt
    def stamp(l):
        return _cdt.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f")
    age = (stamp(faults[0]) - stamp(cash[0])).total_seconds()
    return faults if age < 58 else []
GUID_RE = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
ap = argparse.ArgumentParser()
ap.add_argument("stage", choices=sorted(STAGES)); ap.add_argument("path"); ap.add_argument("--day", required=True)
ap.add_argument("--run"); ap.add_argument("--prev-run"); ap.add_argument("--request-utc"); ap.add_argument("--drill")
ap.add_argument("--marked", action="store_true", help="handoff during a marked calibration or drill trade (recoveryRequired expected)")
ap.add_argument("--expect-recovery", choices=BOOL, help="stopped (required): the recovery flag the run's own stop line must carry")
ap.add_argument("--mvid", help="the LOADED module id (10_loaded_mvid.txt of the install in use)")
ap.add_argument("--build", help="the installed candidate's build name, e.g. v43")
ap.add_argument("--prev-route", choices=("r1", "r2", "ordinary", "post_drill"), help="clean_restart (required): previous run route")
ap.add_argument("--min-audit", help="stopped, routes r1/r2 (required): audit time accepted at the active stage before")
ap.add_argument("--route", choices=("r1", "r2", "r3", "d1", "d2", "emergency"), help="stopped (required)")
ap.add_argument("--start", default="50565.08", help="expected record start= baseline (default 50565.08)")
ap.add_argument("--floor", default="-2000", help="expected record floor= baseline (default -2000)")
ap.add_argument("--confirmed-profit", default="0", help="expected pre-trade confirmedProfit (default 0)")
ap.add_argument("--model-profit", default="0", help="expected pre-trade modelProfit (default 0)")
ap.add_argument("--day-pnl", default="0", help="expected pre-trade dayPnl (default 0)")
ap.add_argument("--verified-rt", default="-1", help="expected VerifiedRoundTurn setting (-1 for unknown, default -1)")
ap.add_argument("--drill-side", choices=("1", "-1"), default="1", help="expected DrillSide (1 long, -1 short, default 1)")
ap.add_argument("--drill-fault", choices=("d1", "d2"), help="handoff_ack during D1 or D2 drill after fault injection")
ap.add_argument("--evidence", type=Path)
a = ap.parse_args()
CLEAN = (("status", ""), ("confirmedProfit", a.confirmed_profit), ("modelProfit", a.model_profit), ("dayPnl", a.day_pnl),
         ("recoveryRequired", "0"), ("pendingSignal", ""), ("pendingDate", ""))
kv, dup, logs, recbad = {}, [], [], 0
for line in open(a.path, encoding="utf-8", errors="replace"):
    line = line.rstrip("\r\n")
    if line.startswith("log: "): logs.append(line[5:]); continue
    if line.startswith("rec.") and line.count("=") != 1: recbad += 1; continue   # R110 2.4 / R112 F2: a record line without exactly one "="
    if "=" in line and not line.startswith(" "):
        k, v = line.split("=", 1)
        if k in kv: dup.append(k)
        kv[k] = v
res = []
def ok(name, cond, detail=""): res.append((bool(cond), name, detail, "core"))
def settle(name, cond, detail=""): res.append((bool(cond), name, detail, "settle"))   # stopped stage: settlement, not authority
def t(s):
    try: return datetime.fromisoformat(re.sub(r"(\.\d{6})\d*", r"\1", str(s).replace("Z", "+00:00"))).astimezone(timezone.utc)
    except Exception: return None
def log_utc(l):   # box-local Central time; UTC-6 until 7 March 2027
    try: return datetime.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=timezone.utc) + timedelta(hours=6)
    except Exception: return None
ok("no duplicate keys outside the record", not [k for k in dup if not k.startswith("rec.")], dup)
ok("one record", kv.get("records") == "1", kv.get("records"))
for n in ("txt.heartbeat", "log", "lock"):
    ok("one " + n + " file, same stem", kv.get("files." + n) == "1" and kv.get("stem." + n) == "True", (kv.get("files." + n), kv.get("stem." + n)))
if a.stage not in ("stopped", "d1_check", "d2_check"):
    want_switch = a.stage == "handoff_ack"
    ok("manual switch %s" % ("present" if want_switch else "absent"),
       (kv.get("files.manual") == "1" and kv.get("stem.manual") == "True") if want_switch else kv.get("files.manual") == "0", (kv.get("files.manual"), kv.get("stem.manual")))
ok("record account = file stem (one account line)", kv.get("recmeta.accountMatchesStem") == "True" and kv.get("recmeta.accountLines") == "1"
   and "recmeta.accountMatchesStem" not in dup)   # R112 F2 / R113 F2: identity only from recmeta (a record line is always rec.)
ok("switch count consistent with its same-stem file", (kv.get("files.manual") == "1" and kv.get("stem.manual") == "True") or (kv.get("files.manual") == "0" and kv.get("stem.manual") == "False"),
   (kv.get("files.manual"), kv.get("stem.manual")))   # R112 F3
rec = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}   # R113 F2: a literal accountMatchesStem line is an extra record key
rchk = settle if a.stage in ("stopped", "d2_check") else ok
rchk("record lines well formed: 17 physical lines, one '=' each, no duplicate key", recbad == 0 and kv.get("recmeta.lines") == "17"
     and not [k for k in dup if k.startswith("rec.")], (recbad, kv.get("recmeta.lines"), [k for k in dup if k.startswith("rec.")]))
rchk("record has exactly the 17 keys", sorted(list(rec) + ["account"]) == sorted(KEYS17), sorted(rec))
for k, v in (("format", "9"), ("mode", "evaluation"), ("FundedVersion", "10")):
    rchk("record %s=%s" % (k, v), rec.get(k) == v, rec.get(k))
for k, v in (("start", a.start), ("floor", a.floor)):
    rchk("record %s=%s" % (k, v), num_eq(rec.get(k), v), rec.get(k))
# R107 2.5: raw identity established on the box before masking, and complete log evidence
def frac(k):
    m = re.fullmatch(r"(\d+)/(\d+)", kv.get(k) or "")
    return (int(m.group(1)), int(m.group(2))) if m else None
delivered = {"id.startup": sum(1 for l in logs if re.match(r"\S+ \S+ startup (\S+) ", l)),
             "id.drill": sum(1 for l in logs if re.match(r"\S+ \S+ Simulation drills enabled on ", l)),
             "id.manualOn": sum(1 for l in logs if re.search(r"MANUAL ON UTC \S+ ", l))}
for k in ("id.startup", "id.drill", "id.manualOn"):   # R110 2.5: numerator = denominator = the delivered lines of that kind
    f = frac(k); ok("raw identity on the box: every delivered %s line names this account" % k[3:], f is not None and f[0] == f[1] == delivered[k], (kv.get(k), delivered[k]))
sent = kv.get("log.sent") or ""
ok("full-log read (no SINCE) for tonight's acceptance stages", not kv.get("log.since"), kv.get("log.since"))   # R109 2.6
ok("log complete: lines received = lines sent%s" % ("" if kv.get("log.since") else " = lines in the file"),
   sent.isdigit() and int(sent) == len(logs) and (bool(kv.get("log.since")) or (kv.get("log.count") or "").isdigit() and int(sent) == int(kv["log.count"])),
   (sent, len(logs), kv.get("log.count"), kv.get("log.since")))
HB = ("dispatchUtc", "lastCompletedAuditUtc", "run") + FLAGS
h1 = {k: kv.get("hb1." + k) for k in HB}; h2 = {k: kv.get("hb2." + k) for k in HB}
ok("heartbeat complete (both samples)", all(v not in (None, "") for v in list(h1.values()) + list(h2.values())) and "hb1.missing" not in kv and "hb2.missing" not in kv)
now1, now2 = t(kv.get("nowUtc")), t(kv.get("nowUtc2"))
d1, d2, c1, c2 = (t(h1["dispatchUtc"]), t(h2["dispatchUtc"]), t(h1["lastCompletedAuditUtc"]), t(h2["lastCompletedAuditUtc"]))
ok("same run in both samples", h1["run"] and h1["run"] == h2["run"], (h1["run"], h2["run"]))
run = h2["run"] or "?"
# R105 7.5: the documented seven-second interval (state_read.ps1 sleeps 7 s between the box times)
ok("valid box times, at least 7 s apart", now1 and now2 and (now2 - now1).total_seconds() >= 7, (kv.get("nowUtc"), kv.get("nowUtc2")))
ok("heartbeat flags are True/False in both samples", all(h.get(k) in BOOL for h in (h1, h2) for k in FLAGS), [(k, h1.get(k), h2.get(k)) for k in FLAGS])
if a.stage in ("stopped", "d2_check"):
    if a.stage == "stopped":
        ok("--run and --expect-recovery given", a.run and a.expect_recovery, (a.run, a.expect_recovery))
        ok("--run current in the heartbeat file", a.run and run == a.run, (a.run, run))
        ok("heartbeat no longer changing (identical samples)", h1 == h2, (h1["dispatchUtc"], h2["dispatchUtc"]))
        ok("frozen heartbeat: valid times, written before the first box time (+2 s), completed audit after its dispatch",
           None not in (d1, c1, now1) and d1 <= now1 + timedelta(seconds=2) and c1 <= now1 + timedelta(seconds=2) and (h1.get("completed") != "True" or d1 <= c1),
           (h1["dispatchUtc"], h1["lastCompletedAuditUtc"], kv.get("nowUtc"), h1.get("completed")))
    else:
        ok("--run given for d2_check", bool(a.run), a.run)
else:
    # R104 7.5 B: each sample against its own acquisition time; successive audits.
    for n, d, c, nw in (("1", d1, c1, now1), ("2", d2, c2, now2)):
        ok("sample %s fresh: now-60 s <= dispatch <= audit <= now+2 s" % n,
           None not in (d, c, nw) and nw - timedelta(seconds=60) <= d <= c <= nw + timedelta(seconds=2), (str(d), str(c), str(nw)))
    ok("successive audits d1 <= c1 < d2 <= c2", None not in (d1, c1, d2, c2) and d1 <= c1 < d2 <= c2)
    want = dict(zip(FLAGS, STAGES[a.stage]))
    if a.stage == "handoff_ack" and a.marked: want["recoveryRequired"] = "True"
    for k, v in want.items():
        if v is None: continue
        ok("heartbeat %s=%s in both samples" % (k, v), h1.get(k) == v and h2.get(k) == v, (h1.get(k), h2.get(k)))
if a.run and a.stage not in ("stopped", "d2_check"): ok("current run is the expected one", run == a.run, (run, a.run))
if a.stage == "clean_restart":
    ok("--prev-run given", a.prev_run)
    ok("a new run (not %s)" % a.prev_run, a.prev_run and run != a.prev_run, run)
# ---- the run's log interval (R103 7.5 A/C) ----
_here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _here)
from observations import observations, no_requests, tab_brackets, sampled_cash, cash_events
from evidence import fault_times
_rehearsal = os.path.join(os.path.dirname(_here), "rehearsal_fe")
if os.path.isdir(_rehearsal) and _rehearsal not in sys.path:
    sys.path.append(_rehearsal)
from log_grammar import TS, RUNID, SIGF, STOP_RE, GR_SU, GR_DR, GR_MN, GR_WS, CU_RE, CC_RE, c_su, c_dr, c_mn, c_st, c_ws, c_wd, c_cn, g_su, g_ws, g_st, malformed, trading, conn_problems
odd = [l for l in logs if malformed(l)]
ok("every line in the bot's form; every startup, drill, manual, watchdog start and stop line in its exact grammar", not odd, "malformed_count=%d" % len(odd))
target_run = a.run if a.stage == "d2_check" else run
su_all = [i for i, l in enumerate(logs) if c_su(l)]
st_all = [i for i, l in enumerate(logs) if c_st(l)]
su = [i for i in su_all if g_su(logs[i]) and g_su(logs[i]).group(2) == target_run]
ok("exactly one startup line for this run", len(su) == 1, len(su))
s_idx = su[0] if su else None
lo = 0
if s_idx is not None:
    prior = [i for i in su_all + st_all if i < s_idx]
    lo = max(prior) + 1 if prior else 0
other = [i for i in su_all if s_idx is not None and i > s_idx]
hi = other[0] if other else len(logs)
if a.stage == "d2_check" or (a.stage == "stopped" and a.route == "d2"):
    settle("ordinary D2 has no subsequent startup", not other, len(other))
else:
    ok("no startup of another run after this one", not other, "later_startups=%d" % len(other))
after = logs[s_idx:hi] if s_idx is not None else []
started = [i for i, l in enumerate(after) if g_ws(l) and g_ws(l).group(1) == target_run]
stopped = [i for i, l in enumerate(after) if g_st(l) and g_st(l).group(5) == target_run]
ok("no watchdog line in the preamble and none of another run in this run's interval (R118 F1: from lo)",
   not [l for l in (logs[lo:s_idx] if s_idx is not None else []) if c_ws(l) or c_st(l) or c_wd(l)]
   and not [l for l in after if (c_ws(l) or c_st(l) or c_wd(l)) and not ((g_ws(l) and g_ws(l).group(1) == target_run) or (g_st(l) and g_st(l).group(5) == target_run))])
own = [m.group(1) for m in (re.search(r" recovery marker installed for (\S+), entry cutoff CT ", l) for l in after) if m]
ok("this run's watchdog start after its startup line", len(started) == 1, len(started))
mn_other = [l for l in (logs[lo:hi] if s_idx is not None else []) if c_mn(l) and not (re.match(GR_MN, l) and re.match(GR_MN, l).group(3) == target_run)]
ok("every manual line in this run's interval names this run (R115 F6)", not mn_other, "other_manual_count=%d" % len(mn_other))
if a.stage == "flat_start":
    ok("first run in this log (no earlier startup or stop line)", s_idx is not None and not [i for i in su_all + st_all if i < s_idx])
if a.stage in ("flat_start", "clean_restart"):
    ok("no manual transition in this run so far", not [l for l in after if c_mn(l)], "manual_count=%d" % sum(1 for l in after if c_mn(l)))
ok("log digest read (SHA-256 of the whole file)", re.fullmatch(r"[0-9a-f]{64}", kv.get("log.sha256") or ""), kv.get("log.sha256"))
ok("log snapshot ends with a line break (no cut-off last line; v31 Note() always appends one)", kv.get("log.terminated") == "True", kv.get("log.terminated"))
if a.stage not in ("stopped", "d2_check"):
    wd0 = log_utc(after[started[0]]) if len(started) == 1 else None
    ok("active samples dispatched after this run's watchdog start", wd0 is not None and d1 is not None and d1 >= wd0 - timedelta(seconds=2), (str(wd0), str(d1)))
if a.stage in ("flat_start", "clean_restart"):
    ok("no HOLD and no safety fault in this run so far", not [l for l in after if re.match(HOLD_RE, l) or re.match(FAULT_RE, l)])
if a.stage == "stopped":
    ok("this run's own watchdog stopped line", len(stopped) == 1 and started and stopped[0] > started[0], len(stopped))
    m = g_st(after[stopped[0]]) if len(stopped) == 1 else None
    ok("stop line parsed, for this run", m and m.group(5) == run, m and m.groups())
    st_utc = log_utc(after[stopped[0]]) if len(stopped) == 1 else None
    wd_utc = log_utc(after[started[0]]) if len(started) == 1 else None
    su_utc = log_utc(logs[s_idx]) if s_idx is not None else None
    two = timedelta(seconds=2)
    # R107 2.4: startup <= watchdog start <= frozen dispatch (<= completed audit) <= stop <= first box time
    ok("chronology: startup, watchdog start, frozen heartbeat, stop line, box sample",
       None not in (su_utc, wd_utc, st_utc, d1, now1) and su_utc <= wd_utc <= d1 + two and d1 <= st_utc + two and st_utc <= now1 + two
       and (h1.get("completed") != "True" or (c1 is not None and d1 <= c1 <= st_utc + two)),
       (str(su_utc), str(wd_utc), str(d1), str(c1), str(st_utc), str(now1)))
    upto = after[:stopped[0] + 1] if len(stopped) == 1 else after
    own = [m.group(1) for m in (re.search(r" recovery marker installed for (\S+), entry cutoff CT ", l) for l in upto) if m]   # restricted to the interval ending at the stop
    subs_run = [l for l in upto if re.match(r"\S+ \S+ submitting \w+ entry ", l)]
    settle("frozen heartbeat completed (internally consistent settlement evidence)", h1.get("completed") == "True", h1.get("completed"))
    # R109 2.5: the frozen held/manualHold flags match this run's own HOLD history; no additional safety fault in an ordinary settlement
    holds = [l.rstrip() for l in upto if re.match(HOLD_RE, l)]
    manual_on = [l for l in upto if re.search(r"MANUAL ON UTC \S+ .+, run=" + re.escape(run) + r", HOLD", l)]
    settle("frozen held/manualHold match the run's HOLD history", h1.get("held") == ("True" if holds else "False") and h1.get("manualHold") == ("True" if manual_on else "False"),
           (h1.get("held"), h1.get("manualHold"), len(holds), len(manual_on)))
    settle("no additional safety fault in the run",
           not (cal_faults(upto) if a.route == "r3" else d1_fault_disqualifiers(upto) if a.route == "d1" else d2_fault_disqualifiers(upto) if a.route == "d2" else [l for l in upto if re.match(FAULT_RE, l)]))
    exp = a.expect_recovery
    ok("--route given and consistent with --expect-recovery", a.route and (a.route == "emergency" or exp == ("True" if a.route in ("r3", "d1", "d2") else "False")), (a.route, exp))
    if a.route in ("r1", "r2"):
        ma = t(a.min_audit) if a.min_audit else None
        ok("--min-audit given; frozen audit not before it", ma is not None and c1 is not None and c1 >= ma, (a.min_audit, str(c1)))
    rest = after[stopped[0] + 1:] if len(stopped) == 1 else []
    settle("no evidence after this run's stop line (late fault, submission, execution, FPX outcome)", not rest, "lines_after_stop=%d" % len(rest))
    if a.route in ("r1", "r2", "r3", "d1", "d2"):
        sw = kv.get("files.manual") == "1" and kv.get("stem.manual") == "True"
        trans = [mm for mm in (re.match(GR_MN, l) for l in upto) if mm]
        if a.route == "r1":
            emb = t(trans[0].group(2)) if len(trans) == 1 and trans[0].group(1) == "ON" and trans[0].group(3) == run else None
            settle("r1: exactly one manual transition (ON for this run, no OFF); frozen audit not before its embedded UTC time", emb is not None and c1 is not None and c1 >= emb,
                   ([(x.group(1), x.group(3)[:6]) for x in trans], str(emb), str(c1)))
            mt = log_utc(manual_on[0]) if len(manual_on) == 1 else None
            settle("r1: one MANUAL ON for this run, the manual-recovery HOLD alone, switch still present, held/manualHold True, audit after the handoff",
                   len(manual_on) == 1 and len(holds) == 1 and holds[0].endswith(HOLD_MANUAL) and sw and h1.get("held") == "True" and h1.get("manualHold") == "True"
                   and mt is not None and c1 is not None and c1 >= mt - two, (len(manual_on), len(holds), sw, h1.get("held"), h1.get("manualHold"), str(mt), str(c1)))
        elif a.route == "r2":
            settle("r2: no manual transition at all in the run", not trans and not [l for l in upto if c_mn(l)], [(x.group(1), x.group(3)[:6]) for x in trans])
            settle("r2: no MANUAL ON, no HOLD, no switch, held/manualHold False", not manual_on and not holds and kv.get("files.manual") == "0"
                   and h1.get("held") == "False" and h1.get("manualHold") == "False", (len(manual_on), len(holds), kv.get("files.manual"), h1.get("held"), h1.get("manualHold")))
        elif a.route == "r3":
            ht = log_utc(holds[0]) if len(holds) == 1 else None
            settle("r3: no MANUAL ON, the commission HOLD alone, no switch, held True, manualHold False, audit after the HOLD",
                   not manual_on and len(holds) == 1 and holds[0].endswith(HOLD_COMM) and kv.get("files.manual") == "0" and h1.get("held") == "True"
                   and h1.get("manualHold") == "False" and ht is not None and c1 is not None and c1 >= ht - two, (len(manual_on), len(holds), kv.get("files.manual"), str(ht), str(c1)))
        elif a.route == "d1":
            settle("d1: primary HOLD is connection-loss HOLD", len(holds) == 1 and bool(HOLD_CONN_RE.match(holds[0])), len(holds))

            settle("d1: zero FPX orders submitted after connection loss", not any(FPX_SUB_RE.search(l) for l in upto))
            settle("d1: no MANUAL OFF transition", all(x.group(1) == "ON" for x in trans), len(trans))
        elif a.route == "d2":
            settle("d2: zero FPX orders submitted", not any(FPX_SUB_RE.search(l) for l in upto))
            settle("d2: no HOLD, manual transition, fault or cancellation", not holds and not trans and
                   not any(re.match(FAULT_RE,l) for l in upto) and no_requests(upto))
            settle("d2: one original reservation and submission", len(own)==len(subs_run)==1 and
                   (" submitting drill entry "+own[0]+" side "+a.drill_side+" qty 1 stop 40 target 80 ticks, ") in subs_run[0])
            settle("d2: completed before stop", c1 and st_utc and c1<=st_utc)
    settle("stop line: stateOk=True, validated=True", m and m.group(3) == "True" and m.group(4) == "True", m and m.groups()[2:4])
    settle("stop line: recovery required=%s" % exp, m and m.group(1) == exp, m and m.group(1))
    sig = m.group(2) if m else None
    if exp == "False":
        settle("clean stop: no pending signal", m and sig == "", sig)
        for k, v in CLEAN: settle("record %s=%r" % (k, v), num_eq(rec.get(k), v) if k in ("confirmedProfit", "modelProfit", "dayPnl") else rec.get(k) == v, rec.get(k))
        settle("clean stop: no reservation and no entry submission in the run", not own and not subs_run, (len(own), len(subs_run)))
        if manual_on: settle("clean stop after a handoff: the manual-recovery HOLD alone", len(holds) == 1 and holds[0].endswith(HOLD_MANUAL), len(holds))
        else: settle("clean stop without a handoff: no HOLD", not holds, len(holds))
    else:
        carried = re.search(r"recovery required=True (\S+) (\d{4}-\d\d-\d\d)$", logs[s_idx].rstrip()) if s_idx is not None else None
        settle("marked stop: the signal is this run's one reservation, or the marker it started with",
               m and re.fullmatch(SIG_RE, sig or "") and ((len(own) == 1 and own[0] == sig and not carried) or (not own and carried and carried.group(1) == sig)),
               (sig, len(own), bool(carried)))
        settle("record holds the same marked signal for %s" % a.day, rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1"
               and sig and rec.get("pendingSignal") == sig and rec.get("pendingDate") == a.day,
               (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingSignal"), rec.get("pendingDate")))
        settle("carried marker (if any) is from %s" % a.day, not carried or carried.group(2) == a.day, carried and carried.group(2))
        for k, v in (("confirmedProfit", a.confirmed_profit), ("modelProfit", a.model_profit), ("dayPnl", a.day_pnl)):
            settle("pre-trade %s unchanged (%s)" % (k, v), num_eq(rec.get(k), v), rec.get(k))
        if own and a.route == "r3":
            hl = [l for l in upto if re.match(r"\S+ \S+ HOLD: ", l)]
            settle("calibration run: exactly one HOLD, commission unverified", len(hl) == 1 and hl[0].rstrip().endswith(
                " HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"), len(hl))
            settle("calibration run: no additional safety fault up to the stop", not cal_faults(upto))
    settle("frozen heartbeat: stateOk=True, validated=True, recoveryRequired=%s" % exp,
           h1.get("stateOk") == "True" and h1.get("validated") == "True" and h1.get("recoveryRequired") == exp, (h1.get("stateOk"), h1.get("validated"), h1.get("recoveryRequired")))
elif a.stage != "d2_check":
    ok("no watchdog stopped line for this run", not stopped)
if a.stage == "clean_restart" and a.prev_run and s_idx is not None:
    prev_su = [i for i in su_all if i < s_idx]
    pmatch = g_su(logs[prev_su[-1]]) if prev_su else None
    ok("the preceding startup is --prev-run's", pmatch and pmatch.group(2) == a.prev_run, pmatch and pmatch.group(2)[:8])
    seg_st = [i for i in st_all if prev_su and prev_su[-1] < i < s_idx]
    stops = [g_st(logs[i]) for i in seg_st]
    verified = len(seg_st) == 1 and stops[0] is not None and stops[0].group(5) == a.prev_run
    if verified: lo = seg_st[0] + 1
    prevseg = logs[prev_su[-1]:seg_st[0] + 1] if verified else (logs[prev_su[-1]:s_idx] if prev_su else [])
    ok("--prev-route given", a.prev_route)
    if a.prev_route in ("r1", "r2"):
        ok("--prev-run's interval: no entry, order, execution, exit or booking line (R113 F4)", not [l for l in prevseg if trading(l)], "trading_lines=%d" % sum(1 for l in prevseg if trading(l)))
        if not a.drill and prev_su:
            p_prior = [i for i in su_all + st_all if i < prev_su[-1]]
            ok("--prev-run's preamble and interval: no drill line", not [l for l in logs[(max(p_prior) + 1 if p_prior else 0):prev_su[-1]] + prevseg if c_dr(l)])
        ptr = [mm for mm in (re.match(GR_MN, l) for l in prevseg) if mm]
        pho = [l.rstrip() for l in prevseg if re.match(HOLD_RE, l)]
        if a.prev_route == "r1":
            ok("--prev-run followed route r1", len(ptr) == 1 and ptr[0].group(1) == "ON" and ptr[0].group(3) == a.prev_run and len(pho) == 1 and pho[0].endswith(HOLD_MANUAL),
               ([(x.group(1), x.group(3)[:6]) for x in ptr], len(pho)))
        else:
            ok("--prev-run followed route r2", not ptr and not pho, (len(ptr), len(pho)))
        ph = [l.rstrip() for l in prevseg if re.match(HOLD_RE, l)]
        pm = [l for l in prevseg if re.search(r"MANUAL ON UTC \S+ .+, run=" + re.escape(a.prev_run) + r", HOLD", l)]
        ok("--prev-run made no reservation and no entry submission (R110 2.4)", not [l for l in prevseg if re.search(r" recovery marker installed for | submitting \w+ entry ", l)])
        ok("--prev-run's history: no additional fault; only the manual-recovery HOLD after a handoff, else none (R109 2.5)",
           not [l for l in prevseg if re.match(FAULT_RE, l)] and ((pm and len(ph) == 1 and ph[0].endswith(HOLD_MANUAL)) or (not pm and not ph)), (len(ph), len(pm)))
        ok("--prev-run stopped cleanly before this startup (one stop line, no recovery, no pending signal)", verified
           and stops[0].group(1) == "False" and stops[0].group(2) == "" and stops[0].group(3) == "True" and stops[0].group(4) == "True", [m and m.groups() for m in stops])
    elif a.prev_route == "ordinary":
        ok("--prev-run (ordinary DEMO session) stopped cleanly before this startup", verified
           and stops[0].group(1) == "False" and stops[0].group(2) == "" and stops[0].group(3) == "True" and stops[0].group(4) == "True", [m and m.groups() for m in stops])
    elif a.prev_route == "post_drill":
        ok("--prev-run (prior reconciled drill) stopped with its own stop line before this startup", verified
           and stops[0].group(3) == "True" and stops[0].group(4) == "True", [m and m.groups() for m in stops])
pre = logs[lo:s_idx] if s_idx is not None else []
drills = [l for l in pre if c_dr(l)]
if a.stage in ("flat_start", "clean_restart"):
    ALLOWED = [r"\S+ \S+ session close enabled=", r"\S+ \S+ trading hours ", r"\S+ \S+ warning: VORB needs 120 full cash sessions$",
               r"\S+ \S+ warning: no sizing until 10 cash ranges are loaded$", r"\S+ \S+ FastEval50K v\d+, module "] + ([GR_DR] if a.drill else [])
    unexpected = [l for l in pre if not any(re.match(x, l.rstrip()) for x in ALLOWED)]
    ok("only the legitimate preamble before this startup (nothing else since the previous stop)", not unexpected, "unexpected_preamble_count=%d" % len(unexpected))
flat_stage = (a.stage in ("flat_start", "clean_restart") and not a.drill) or (a.stage == "handoff_ack" and not a.marked) or (a.stage == "stopped" and a.route in ("r1", "r2"))
if flat_stage:
    span = after[:stopped[0] + 1] if (a.stage == "stopped" and len(stopped) == 1) else after
    drl = [l for l in pre + span if c_dr(l)]
    drl_ok = bool(a.drill) and len(drl) == 1 and drl[0] in pre and re.match(TS + r"Simulation drills enabled on DEMO at " + re.escape(a.drill or "?") + r" Chicago, DrillOnly=True$", drl[0].rstrip())
    tb = [l for l in pre + span if trading(l)] + ([] if drl_ok else (drl or (["(declared drill line missing)"] if a.drill else [])))
    (settle if a.stage == "stopped" else ok)("flat run: no drill, reservation, submission, entry return, execution, closing request or booking", not tb, "trading_lines=%d" % len(tb))
is_d1 = a.stage == "d1_check" or (a.stage == "stopped" and a.route == "d1") or (a.stage == "handoff_ack" and a.drill_fault == "d1")
sched = bool(a.drill) or a.stage in ("cal_done", "d1_check", "d2_check") or (a.stage == "stopped" and a.route in ("r3", "d1", "d2")) or (a.stage == "handoff_ack" and a.marked)
cspan = after[:stopped[0] + 1] if (a.stage in ("stopped", "d2_check") and len(stopped) == 1) else after
if a.evidence and (a.stage in ("d1_check", "d2_check") or
                   a.stage == "stopped" and a.route in ("d1", "d2") or
                   a.stage == "handoff_ack" and a.drill_fault):
    try:
        from drill_eval import settings, tab_time
        config = settings(a.evidence/"drill.env")
        watch = json.loads((a.evidence/"state.json").read_text())
        matched = (watch["run"] == target_run and tab_brackets(cspan, watch, int(a.drill_side), logs[:lo]))
        if config.get("EVENING") == "2026-12-21":
            expected_banner = f"FastEval50K v45, module {config['MVID']}, Calculate=OnBarClose"
            matched = (matched and config["BUILD"] == "v45" and pre[-1][24:] == expected_banner and
                       [row[24:] for row in pre+after if row[24:].startswith("FastEval50K ")] == [expected_banner])
        if "cash_series" in watch and float(config["CASH_ONLY"]) != -1:
            initial, debit, total = (float(config[k]) for k in ("PRE_CASH","CASH_ONLY","VERIFIED_RT"))
            opening, closing = watch["entry"], watch.get("exit")
            dispatch = datetime.fromisoformat(config["EVENING"]+"T"+watch["fault_started"])
            settled_cash = None
            if closing:
                settled_cash = initial + int(a.drill_side)*2*(float(closing["price"])-float(opening["price"])) - total
            # A handoff can close after the last watch sample. POST binds
            # that exit and any remaining raw callbacks to both SQL fills.
            if not watch.get("bracket_closed"):
                matched = matched and sampled_cash(watch["cash_series"], config["EVENING"], initial, debit, total,
                                                   settled_cash, opening["seen"], watch.get("exit_seen"), dispatch)
            if closing and (debit, total) == (.94, 1.88):
                matched = matched and cash_events(cspan, initial, debit, total, settled_cash,
                                                 tab_time(opening["time"]), tab_time(closing["time"]), dispatch)
    except (KeyError, TypeError, ValueError, OSError, IndexError, AttributeError):
        matched = False
    (settle if a.stage in ("stopped","d2_check") else ok)("current drill identity, protective evidence and cash path", matched)
if is_d1:
    saw_loss, saw_rec, cbad = d1_conn_audit(cspan, CU_RE, CC_RE, c_cn)
    (settle if a.stage == "stopped" else ok)("D1 connection history: clean startup, loss observed, reconnect observed, valid status tokens",
                                             saw_loss and saw_rec and not cbad, (saw_loss, saw_rec, len(cbad)))
else:
    cprob = conn_problems(cspan, scheduled=sched)
    (settle if a.stage in ("stopped", "d2_check") else ok)("connection history: only connected reports and the documented startup deferral with its clearance (R123 F1)", not cprob, "conn_problems=%d" % len(cprob))
if a.stage == "clean_restart" and a.prev_run and s_idx is not None and a.prev_route in ("r1", "r2"):
    pprob = conn_problems(prevseg)
    ok("--prev-run's connection history (R123 F1)", not pprob, "prev_conn_problems=%d" % len(pprob))
if a.stage in ("flat_start", "clean_restart") or a.mvid or a.build:
    ok("--mvid and --build given (a GUID and vNN)", re.fullmatch(GUID_RE, a.mvid or "") and re.fullmatch(r"v\d+", a.build or ""), (a.mvid, a.build))
    bl = [i for i in range(lo, hi) if logs[i][24:].startswith("FastEval50K ")] if s_idx is not None else []
    want_bl = r"\S+ \S+ FastEval50K " + re.escape(a.build or "?") + r", module " + re.escape(a.mvid or "?") + r", Calculate=OnBarClose$"
    ok("one build line, right before startup: FastEval50K %s, module <loaded module id>, Calculate=OnBarClose" % a.build,
       len(bl) == 1 and bl[0] == s_idx - 1 and re.fullmatch(want_bl, logs[bl[0]]), len(bl))
    if a.day == "2026-12-22" and a.stage == "clean_restart" and a.drill:
        previous = [i for i in su_all if s_idx is not None and i < s_idx]
        prior_start = previous[-1] if previous else 0
        prior_lo = max((i+1 for i in su_all+st_all if i < prior_start), default=0)
        prior_preamble = logs[prior_lo:prior_start]
        prior_schedule = [row[24:] for row in prior_preamble if c_dr(row)]
        ok("Monday drill and immediate predecessor use the same v45 module",
           a.prev_run and a.build == "v45" and prior_preamble and re.fullmatch(want_bl, prior_preamble[-1]) and
           sum(row[24:].startswith("FastEval50K ") for row in prior_preamble) == 1 and
           logs[s_idx][:10] == "2026-12-21" and
           ((a.drill, a.prev_route) == ("18:30","ordinary") and not prior_schedule or
            (a.drill, a.prev_route) == ("20:00","post_drill") and
            prior_schedule == ["Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True"] and
            logs[prior_start][:10] == "2026-12-21" and verified and stops[0].group(1) == "True"))
if a.stage in ("flat_start", "clean_restart"):
    if a.drill:
        ok("exactly one drill line, for %s, before this startup" % a.drill,
           len(drills) == 1 and re.search(r"Simulation drills enabled on DEMO at " + re.escape(a.drill) + r" Chicago, DrillOnly=True$", drills[0].rstrip()), len(drills))
    else:
        ok("no drill schedule for this run (empty schedule)", not drills, len(drills))
    s1 = [l for l in pre if re.match(r"\S+ \S+ session close enabled=", l)]
    s2 = [l for l in pre if re.match(r"\S+ \S+ trading hours ", l)]
    if a.verified_rt == "-1":
        fee_pat = r"unknown, first fill requires reconciliation"
        fee_desc = "fees unknown (first fill reconciled)"
    else:
        fee_pat = re.escape(str(float(a.verified_rt)).rstrip("0").rstrip(".")) + r"(?:\.0+)?"
        if "." in a.verified_rt:
            fee_pat = r"(?:" + re.escape(a.verified_rt) + r"|" + fee_pat + r")"
        fee_desc = "fees per micro=%s" % a.verified_rt
    ok("settings: session close on at 30 s, tick 0.25, point value 2, %s" % fee_desc, len(s1) == 1 and re.match(
        r"\S+ \S+ session close enabled=True, seconds=30, tick=0\.25, point value=2, fees per micro=" + fee_pat + r"$", s1[0].rstrip()), len(s1))
    ok("settings: MaxMicros 1, quantity Strategy, brackets PerEntryExecution", len(s2) == 1 and re.match(
        r"\S+ \S+ trading hours .+, MaxMicros 1, quantity Strategy, brackets PerEntryExecution$", s2[0].rstrip()), len(s2))
if a.stage in ("flat_start", "clean_restart", "handoff_ack") and s_idx is not None:
    ok("startup line: stateOk, connected, flat, no recovery",
       re.search(r"run=" + re.escape(run) + r", stateOk=True, orders and prices connected=True, flat=True, recovery required=False ?$", logs[s_idx].rstrip() + " "), run[:8])
if a.stage in ("flat_start", "clean_restart"):
    start_f = "%.2f" % float(a.start)
    lv = [re.search(r"live on MNQ (03-27|MAR27), start " + re.escape(start_f) + r", yardstick ([0-9.]+), active contract True, mode evaluation, status trading$", l.rstrip()) for l in (after[:started[0]] if started else [])]
    lv = [m for m in lv if m]
    ok("live-on line between startup and watchdog start (contract, start %s, active contract, evaluation, trading)" % start_f, len(lv) == 1)
    if a.drill: ok("positive yardstick (a zero one prevents the drill entry)", lv and float(lv[0].group(2)) > 0, lv and lv[0].group(2))
    for k, v in CLEAN: ok("record %s=%r" % (k, v), num_eq(rec.get(k), v) if k in ("confirmedProfit", "modelProfit", "dayPnl") else rec.get(k) == v, rec.get(k))
for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"):
    (settle if a.stage in ("stopped", "d2_check") else ok)("record %s=%s" % (k, a.day), rec.get(k) == a.day, rec.get(k))
if a.stage == "handoff_ack":
    ok("--run and --request-utc given", a.run and a.request_utc)
    req = t(a.request_utc) if a.request_utc else None
    mn = [re.match(GR_MN, l) for l in after if c_mn(l)]
    pth = re.search(r"MANUAL ON UTC \S+ (.+\.manual), run=", after[[i for i, l in enumerate(after) if c_mn(l)][0]]) if len(mn) == 1 else None
    emb = t(mn[0].group(2)) if len(mn) == 1 and mn[0] else None
    ok("exactly one manual transition in this run: ON for this run, after the request, before both samples, on this account's switch",
       len(mn) == 1 and mn[0] and mn[0].group(1) == "ON" and mn[0].group(3) == run and emb and req and d1 and req - timedelta(seconds=2) <= emb <= d1
       and pth and re.search(r"DEMO\.manual$", pth.group(1)), [(x.group(1), x.group(3)[:6], x.group(2)) if x else None for x in mn][:3])
    if a.marked:
        ok("marked recovery record", rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == a.day and bool(rec.get("pendingSignal")),
           (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), rec.get("pendingSignal")))
        ok("one reservation in this run, carried by the record", len(own) == 1 and re.fullmatch(SIG_RE, own[0]) and rec.get("pendingSignal") == own[0], (len(own), rec.get("pendingSignal")))
        for k, v in (("confirmedProfit", a.confirmed_profit), ("modelProfit", a.model_profit), ("dayPnl", a.day_pnl)):
            ok("pre-trade %s unchanged (%s)" % (k, v), num_eq(rec.get(k), v), rec.get(k))
    else:
        hl = [l.rstrip() for l in after if re.match(HOLD_RE, l)]
        ok("unmarked handoff: the manual-recovery HOLD alone and no safety fault (R109 2.5)", len(hl) == 1 and hl[0].endswith(HOLD_MANUAL)
           and not [l for l in after if re.match(FAULT_RE, l)], len(hl))
        for k, v in CLEAN: ok("record %s=%r" % (k, v), num_eq(rec.get(k), v) if k in ("confirmedProfit", "modelProfit", "dayPnl") else rec.get(k) == v, rec.get(k))
        ok("no reservation in this run", not own, len(own))
if a.stage == "d1_check" or (a.stage=="stopped" and a.route=="d1"):
    try:
        ev=json.loads((a.evidence/"state.json").read_text())
        cfg=dict(x.split("=",1) for x in (a.evidence/"drill.env").read_text().splitlines() if "=" in x)
        begin,down,finish=fault_times(a.evidence,cfg,ev)
        tab=lambda x: datetime.strptime(x["time"],"%m/%d/%Y %I:%M:%S %p")
        until = datetime.strptime(cspan[-1][:23],"%Y-%m-%d %H:%M:%S.%f") if a.stage=="stopped" else (now2-timedelta(hours=6)).replace(tzinfo=None)
        valid=(ev["run"]==a.run and ev["entry"]["name"]==rec.get("pendingSignal") and
               observations(cspan, tab(ev["entry"]),begin,finish,until,tab(ev["exit"]) if ev.get("exit") else None))
    except (KeyError,TypeError,ValueError,OSError,IndexError,AttributeError):
        valid=False
    (settle if a.stage=="stopped" else ok)("verified D1 loss, final reconnect audit, protection, deadline and cash timing",valid)
if a.stage == "d1_check":
    ok("no unsolicited manual switch", kv.get("files.manual")=="0" and not any(c_mn(l) for l in after))
    ok("--run given", a.run)
    ok("marked recovery record", rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == a.day and bool(rec.get("pendingSignal")),
       (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), rec.get("pendingSignal")))
    ok("record signal = this run's one reservation", len(own) == 1 and re.fullmatch(SIG_RE, own[0]) and rec.get("pendingSignal") == own[0], (len(own), rec.get("pendingSignal")))
    for k, v in (("confirmedProfit", a.confirmed_profit), ("modelProfit", a.model_profit), ("dayPnl", a.day_pnl)):
        ok("pre-trade %s unchanged (%s)" % (k, v), num_eq(rec.get(k), v), rec.get(k))
    sg = own[0] if len(own) == 1 else "?"
    subs = [l for l in after if re.match(r"\S+ \S+ submitting \w+ entry ", l)]
    ok("one submission: drill entry of the reservation, side %s qty 1 stop 40 target 80 ticks" % a.drill_side,
       len(subs) == 1 and (" submitting drill entry " + sg + " side " + a.drill_side + " qty 1 stop 40 target 80 ticks, ") in subs[0], len(subs))
    holds = [l.rstrip() for l in after if re.match(HOLD_RE, l)]
    ok("d1_check: primary HOLD is connection-loss HOLD", len(holds) == 1 and bool(HOLD_CONN_RE.match(holds[0])), len(holds))
    disq = d1_fault_disqualifiers(after)
    ok("d1_check: no unexpected safety fault", not disq, "unexpected_faults=%d" % len(disq))

    ok("d1_check: zero FPX orders submitted after connection loss", not any(FPX_SUB_RE.search(l) for l in after))
    mn_on = [l for l in after if re.search(r"MANUAL ON UTC \S+ .+, run=" + re.escape(run) + r", HOLD", l)]
    ok("d1_check: heartbeat manualHold matches manual switch state",
       h1.get("manualHold") == ("True" if mn_on else "False") and h2.get("manualHold") == ("True" if mn_on else "False"),
       (h1.get("manualHold"), h2.get("manualHold"), len(mn_on)))
if a.stage == "d2_check":
    sg = own[0] if len(own) == 1 else ""
    settle("d2_check: marked recovery record preserved across NinjaTrader restart",
           rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == a.day
           and bool(sg) and re.fullmatch(SIG_RE, sg) and rec.get("pendingSignal") == sg,
           (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), rec.get("pendingSignal")))
    for k, v in (("confirmedProfit", a.confirmed_profit), ("modelProfit", a.model_profit), ("dayPnl", a.day_pnl)):
        settle("d2_check: pre-trade %s unchanged (%s)" % (k, v), num_eq(rec.get(k), v), rec.get(k))
    subs = [l for l in after if re.match(r"\S+ \S+ submitting \w+ entry ", l)]
    settle("d2_check: one pre-restart drill entry submission",
           len(subs) == 1 and (" submitting drill entry " + sg + " side " + a.drill_side + " qty 1 stop 40 target 80 ticks, ") in subs[0], len(subs))
    settle("d2_check: zero FPX orders submitted", not any(FPX_SUB_RE.search(l) for l in after))
    settle("d2_check: pre-restart run logged graceful watchdog stopped line (recovery required=True)",
           len(stopped) == 1 and bool(g_st(after[stopped[0]])) and g_st(after[stopped[0]]).group(1) == "True"
           and g_st(after[stopped[0]]).group(2) == sg and g_st(after[stopped[0]]).group(3) == "True"
           and g_st(after[stopped[0]]).group(4) == "True", "stop_lines=%d" % len(stopped))
    try:
        offline, = a.evidence.glob("sr_d2_down_*.txt")
        row = [l for l in (a.evidence/"d2_row.txt").read_text().splitlines() if l.strip()]
        settle("verified disabled row",row[-1]=="[exit 0]" and
               "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off" in row and
               not any(l.startswith("[job.sh] still running") for l in row))
        args = [sys.executable,"-IB",__file__,"stopped",str(offline),*sys.argv[3:],"--route","d2","--expect-recovery","True"]
        settle("offline stopped chronology and settlement",subprocess.run(args,capture_output=True,timeout=60).returncode==0)
        def snapshot(lines):
            return sorted(l for l in lines if l.startswith(("hb1.","hb2.","rec.","recmeta.","log.sha256=")))
        prev = offline.read_text().splitlines()
        settle("same frozen heartbeat, log and record after start", snapshot(prev)==snapshot(Path(a.path).read_text().splitlines())
               and "files.manual=0" in prev and "files.manual=0" in Path(a.path).read_text().splitlines())
        settle("offline read before post-start read", t(next(l.split("=",1)[1] for l in prev if l.startswith("nowUtc2="))) <= now1)
    except (ValueError, OSError, AttributeError, IndexError, TypeError, StopIteration):
        settle("complete offline evidence", False)
if a.stage == "cal_done":
    ok("--run given", a.run)
    ok("marked recovery record", rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == a.day and bool(rec.get("pendingSignal")),
       (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), rec.get("pendingSignal")))
    ok("record signal = this run's one reservation", len(own) == 1 and re.fullmatch(SIG_RE, own[0]) and rec.get("pendingSignal") == own[0], (len(own), rec.get("pendingSignal")))
    for k, v in (("confirmedProfit", a.confirmed_profit), ("modelProfit", a.model_profit), ("dayPnl", a.day_pnl)):
        ok("pre-trade %s unchanged (%s)" % (k, v), num_eq(rec.get(k), v), rec.get(k))
    holds = [l for l in after if re.match(r"\S+ \S+ HOLD: ", l)]
    extra = cal_faults(after)
    ok("exactly one HOLD, the expected one: commission unverified", len(holds) == 1 and holds[0].rstrip().endswith(
        " HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"), len(holds))
    ok("no additional safety fault", not extra, "extra_faults=%d" % len(extra))
    subs = [l for l in after if re.match(r"\S+ \S+ submitting \w+ entry ", l)]
    sg = own[0] if len(own) == 1 else "?"
    ok("one submission: drill entry of the reservation, side %s qty 1 stop 40 target 80 ticks" % a.drill_side,
       len(subs) == 1 and (" submitting drill entry " + sg + " side " + a.drill_side + " qty 1 stop 40 target 80 ticks, ") in subs[0], len(subs))
    closed = [l for l in after if re.match(r"\S+ \S+ closed ", l)]
    side_w = "long" if a.drill_side == "1" else "short"
    ok("one close: %s 1 micro by its target, stop or timed exit, booked on %s" % (side_w, a.day), len(closed) == 1 and re.search(
        r" closed " + side_w + r" 1 micros, [0-9.]+ -> [0-9.]+ \((Profit target|Stop loss|FPX[1-9][0-9]*_" + re.escape(sg) + r")\), model -?[0-9.]+, daily -?[0-9.]+ on "
        + re.escape(a.day) + r"$", closed[0].rstrip()), len(closed))
    ok("one cash line for the booked trade", len([l for l in after if re.match(r"\S+ \S+ cash expected ", l)]) == 1)
if a.stage not in ("stopped","d2_check"): print("accepted audit (the next stop's --min-audit): %s" % (h2.get("lastCompletedAuditUtc") or "?"))
for good, name, detail, kind in res: print(("PASS " if good else "FAIL ") + name)
core_bad = [n for g, n, _, k in res if not g and k == "core"]
settle_bad = [n for g, n, _, k in res if not g and k == "settle"]
if core_bad: verdict, code = "FAIL (%d)" % (len(core_bad) + len(settle_bad)), 1
elif settle_bad: verdict, code = "STOPPED, RECOVERY UNRESOLVED (%d)" % len(settle_bad), 3
else: verdict, code = "PASS", 0
print("VERDICT %s: %s | run %s" % (a.stage, verdict, target_run))
sys.exit(code)
