"""state_eval.py <stage> <state_read output> --day YYYY-MM-DD [--run ID] [--prev-run ID] [--request-utc ISO] [--drill HH:mm] [--marked]
                 [--expect-recovery True|False] [--mvid GUID --build vNN]
R101 9.2 / R102-R105 7.5 checks on the output of state_read.ps1 (FastEval50K messages). Stages:
  flat_start     first start of the empty-schedule row (record clean, flags T/F/F/T/T/F); --mvid and --build required
  clean_restart  a later start; --prev-run (a different run that stopped cleanly right before), --mvid and --build required
  handoff_ack    manual HOLD acknowledged for --run after --request-utc; --marked when a calibration trade is marked (recoveryRequired)
  cal_done       the calibration run --run after its exit (one HOLD, "commission unverified"; marker retained)
  stopped        --run has logged its own "watchdog stopped" and its heartbeat no longer changes; --expect-recovery required.
                 VERDICT PASS = stopped and settled as expected. "STOPPED, RECOVERY UNRESOLVED" (exit 3) = the run gave up
                 submission authority, but its stop line, record or heartbeat does not show the expected settlement.
The run's log interval starts after the previous run's stop (or the beginning) and contains, in this order:
optional "Simulation drills enabled ...", the two settings lines, "FastEval50K <build>, module <id>, Calculate=OnBarClose"
immediately followed by "startup <account> <contract>, run=<id>, ...", then "live on ...", "watchdog started ..., run=<id>",
and later "watchdog stopped, ..., run=<id>". Log lines are "yyyy-MM-dd HH:mm:ss.fff <text>" in the box's local time (Central).
Exit 0 only if every check passes; 1 on any failure; 3 for a stopped run whose settlement is unresolved."""
import argparse, os, re, sys
from datetime import datetime, timezone, timedelta
STAGES = {  # completed, held, manualHold, stateOk, validated, recoveryRequired (R101 9.2 table)
    "flat_start": ("True", "False", "False", "True", "True", "False"),
    "clean_restart": ("True", "False", "False", "True", "True", "False"),
    "handoff_ack": ("True", "True", "True", "True", "True", "False"),
    "cal_done": ("True", "True", "False", "True", "True", "True"),
    "stopped": None,
}
FLAGS = ("completed", "held", "manualHold", "stateOk", "validated", "recoveryRequired")
BOOL = ("True", "False")
KEYS17 = ["format", "account", "mode", "FundedVersion", "start", "floor", "status", "lastEod", "confirmedProfit", "confirmedDate", "modelProfit",
          "modelDate", "dayPnl", "dayPnlDate", "recoveryRequired", "pendingSignal", "pendingDate"]
SIG_RE = r"FPL\d+_[0-9a-f]{32}"   # the calibration is long
HOLD_MANUAL = " HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)"   # R109 2.5
HOLD_COMM = " HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"
HOLD_RE, FAULT_RE = r"\S+ \S+ HOLD: ", r"\S+ \S+ additional safety fault: "
GUID_RE = r"[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}"
CLEAN = (("status", ""), ("confirmedProfit", "0"), ("modelProfit", "0"), ("dayPnl", "0"), ("recoveryRequired", "0"), ("pendingSignal", ""), ("pendingDate", ""))
ap = argparse.ArgumentParser()
ap.add_argument("stage", choices=sorted(STAGES)); ap.add_argument("path"); ap.add_argument("--day", required=True)
ap.add_argument("--run"); ap.add_argument("--prev-run"); ap.add_argument("--request-utc"); ap.add_argument("--drill")
ap.add_argument("--marked", action="store_true", help="handoff during a marked calibration trade (recoveryRequired expected)")
ap.add_argument("--expect-recovery", choices=BOOL, help="stopped (required): the recovery flag the run's own stop line must carry")
ap.add_argument("--mvid", help="the LOADED module id (10_loaded_mvid.txt of the install in use, e.g. install_next/<evening>/: seeded by its pinned first Analyzer attempt, never reseeded; not 05_mvid.txt, the DLL file id): the run's build line must carry it")
ap.add_argument("--build", help="the installed candidate's build name, e.g. v37: the run's build line must carry it")
ap.add_argument("--prev-route", choices=("r1", "r2"), help="clean_restart (required, R112 F3): the previous run's route (tonight's A11: r1)")
ap.add_argument("--min-audit", help="latest accepted active audit for a stopped route, or prior qualification before repeating FLAT")
ap.add_argument("--route", choices=("r1", "r2", "r3", "emergency"), help="stopped (required, R110 2.4): r1 = flat run with handoff, r2 = flat run "
                "without handoff, r3 = ordinary calibration run, emergency = no ordinary settlement expected")
ap.add_argument("--after-utc", help="completion of independent FLAT, before both new dispatches")
ap.add_argument("--accepted-active", help="A8/A12 last authorized SR and dispatch receipt")
a = ap.parse_args()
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
def full_utc(value):
    return t(value) if re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,7})?Z", value or "") else None
def precise(value):
    return value.split(".")[0].rstrip("Z"), (value.split(".")[1][:-1] if "." in value else "").ljust(7,"0")
def log_utc(l):   # box-local Central time; UTC-6 until 7 March 2027
    try: return datetime.strptime(l[:23], "%Y-%m-%d %H:%M:%S.%f").replace(tzinfo=timezone.utc) + timedelta(hours=6)
    except Exception: return None
ok("no duplicate keys outside the record", not [k for k in dup if not k.startswith("rec.")], dup)
ok("one record", kv.get("records") == "1", kv.get("records"))
for n in ("txt.heartbeat", "log", "lock"):
    ok("one " + n + " file, same stem", kv.get("files." + n) == "1" and kv.get("stem." + n) == "True", (kv.get("files." + n), kv.get("stem." + n)))
if a.stage != "stopped":
    want_switch = a.stage == "handoff_ack"
    ok("manual switch %s" % ("present" if want_switch else "absent"),
       (kv.get("files.manual") == "1" and kv.get("stem.manual") == "True") if want_switch else kv.get("files.manual") == "0", (kv.get("files.manual"), kv.get("stem.manual")))
ok("record account = file stem (one account line)", kv.get("recmeta.accountMatchesStem") == "True" and kv.get("recmeta.accountLines") == "1"
   and "recmeta.accountMatchesStem" not in dup)   # R112 F2 / R113 F2: identity only from recmeta (a record line is always rec.)
ok("switch count consistent with its same-stem file", (kv.get("files.manual") == "1" and kv.get("stem.manual") == "True") or (kv.get("files.manual") == "0" and kv.get("stem.manual") == "False"),
   (kv.get("files.manual"), kv.get("stem.manual")))   # R112 F3
rec = {k[4:]: v for k, v in kv.items() if k.startswith("rec.")}   # R113 F2: a literal accountMatchesStem line is an extra record key
rchk = settle if a.stage == "stopped" else ok   # R109 2.5: after a proven stop a damaged record is exit 3, not a missing authority
rchk("record lines well formed: 17 physical lines, one '=' each, no duplicate key", recbad == 0 and kv.get("recmeta.lines") == "17"
     and not [k for k in dup if k.startswith("rec.")], (recbad, kv.get("recmeta.lines"), [k for k in dup if k.startswith("rec.")]))
rchk("record has exactly the 17 keys", sorted(list(rec) + ["account"]) == sorted(KEYS17), sorted(rec))
for k, v in (("format", "9"), ("mode", "evaluation"), ("FundedVersion", "10"), ("start", "50565.08"), ("floor", "-2000")):
    rchk("record %s=%s" % (k, v), rec.get(k) == v, rec.get(k))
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
now1, now2 = full_utc(kv.get("nowUtc")), full_utc(kv.get("nowUtc2"))
d1, d2, c1, c2 = (full_utc(h1["dispatchUtc"]), full_utc(h2["dispatchUtc"]), full_utc(h1["lastCompletedAuditUtc"]), full_utc(h2["lastCompletedAuditUtc"]))
ok("same run in both samples", h1["run"] and h1["run"] == h2["run"], (h1["run"], h2["run"]))
run = h2["run"] or "?"
# R105 7.5: the documented seven-second interval (state_read.ps1 sleeps 7 s between the box times)
ok("valid box times, at least 7 s apart", now1 and now2 and (now2 - now1).total_seconds() >= 7, (kv.get("nowUtc"), kv.get("nowUtc2")))
ok("heartbeat flags are True/False in both samples", all(h.get(k) in BOOL for h in (h1, h2) for k in FLAGS), [(k, h1.get(k), h2.get(k)) for k in FLAGS])
if a.stage == "stopped":
    ok("--run and --expect-recovery given", a.run and a.expect_recovery, (a.run, a.expect_recovery))
    ok("--run current in the heartbeat file", a.run and run == a.run, (a.run, run))
    ok("heartbeat no longer changing (identical samples)", h1 == h2, (h1["dispatchUtc"], h2["dispatchUtc"]))
    # R105 7.5: parse the frozen sample: valid times, not after the first box time, audit not before dispatch when completed
    ok("frozen heartbeat: valid times, written before the first box time (+2 s), completed audit after its dispatch",
       None not in (d1, c1, now1) and d1 <= now1 + timedelta(seconds=2) and c1 <= now1 + timedelta(seconds=2) and (h1.get("completed") != "True" or d1 <= c1),
       (h1["dispatchUtc"], h1["lastCompletedAuditUtc"], kv.get("nowUtc"), h1.get("completed")))
else:
    # R104 7.5 B: each sample against its own acquisition time; successive audits.
    for n, d, c, nw in (("1", d1, c1, now1), ("2", d2, c2, now2)):
        ok("sample %s fresh: now-60 s <= dispatch <= audit <= now+2 s" % n,
           None not in (d, c, nw) and nw - timedelta(seconds=60) <= d <= c <= nw + timedelta(seconds=2), (str(d), str(c), str(nw)))
    ok("successive audits d1 <= c1 < d2 <= c2", None not in (d1, c1, d2, c2) and d1 <= c1 < d2 <= c2)
    want = dict(zip(FLAGS, STAGES[a.stage]))
    if a.stage == "handoff_ack" and a.marked: want["recoveryRequired"] = "True"
    for k, v in want.items(): ok("heartbeat %s=%s in both samples" % (k, v), h1.get(k) == v and h2.get(k) == v, (h1.get(k), h2.get(k)))
if a.run and a.stage != "stopped": ok("current run is the expected one", run == a.run, (run, a.run))
if a.stage == "clean_restart":
    ok("--prev-run given", a.prev_run)
    ok("a new run (not %s)" % a.prev_run, a.prev_run and run != a.prev_run, run)
# ---- the run's log interval (R103 7.5 A/C) ----
# R113-R117 F1/F4: one shared, exact v35 grammar (log_grammar.py next to this file): event candidates found on the white-space-free text,
# case ignored, cut-offs included; every line must begin with the exact time stamp, hold no second one, and every candidate must parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from log_grammar import TS, RUNID, SIGF, STOP_RE, GR_SU, GR_DR, GR_MN, GR_WS, c_su, c_dr, c_mn, c_st, c_ws, c_wd, g_su, g_ws, g_st, malformed, trading, conn_problems
odd = [l for l in logs if malformed(l)]
ok("every line in the bot's form; every startup, drill, manual, watchdog start and stop line in its exact grammar", not odd, [l[:90] for l in odd[:2]])
su_all = [i for i, l in enumerate(logs) if c_su(l)]
st_all = [i for i, l in enumerate(logs) if c_st(l)]
su = [i for i in su_all if g_su(logs[i]) and g_su(logs[i]).group(2) == run]
ok("exactly one startup line for this run", len(su) == 1, len(su))
s_idx = su[0] if su else None
lo = 0
if s_idx is not None:   # the last startup or stop line before this startup (each held to the grammar above); clean_restart narrows it below
    prior = [i for i in su_all + st_all if i < s_idx]
    lo = max(prior) + 1 if prior else 0
other = [i for i in su_all if s_idx is not None and i > s_idx]
hi = other[0] if other else len(logs)
ok("no startup of another run after this one", not other, [logs[i][:80] for i in other[:1]])
after = logs[s_idx:hi] if s_idx is not None else []
started = [i for i, l in enumerate(after) if g_ws(l) and g_ws(l).group(1) == run]
stopped = [i for i, l in enumerate(after) if g_st(l) and g_st(l).group(5) == run]
ok("no watchdog line in the preamble and none of another run in this run's interval (R118 F1: from lo)",
   not [l for l in (logs[lo:s_idx] if s_idx is not None else []) if c_ws(l) or c_st(l) or c_wd(l)]
   and not [l for l in after if (c_ws(l) or c_st(l) or c_wd(l)) and not ((g_ws(l) and g_ws(l).group(1) == run) or (g_st(l) and g_st(l).group(5) == run))])
own = [m.group(1) for m in (re.search(r" recovery marker installed for (\S+), entry cutoff CT ", l) for l in after) if m]   # this run's reservations
ok("this run's watchdog start after its startup line", len(started) == 1, len(started))
mn_other = [l for l in (logs[lo:hi] if s_idx is not None else []) if c_mn(l) and not (re.match(GR_MN, l) and re.match(GR_MN, l).group(3) == run)]   # R116 F6: from lo
ok("every manual line in this run's interval names this run (R115 F6)", not mn_other, [l[24:90] for l in mn_other[:2]])
if a.stage == "flat_start":   # R113 F5: the first run of the new log (no SINCE): nothing but the preamble before it
    ok("first run in this log (no earlier startup or stop line)", s_idx is not None and not [i for i in su_all + st_all if i < s_idx])
if a.stage in ("flat_start", "clean_restart"):   # R113 F3: route history at the active stages: no switch transition at all so far
    ok("no manual transition in this run so far", not [l for l in after if c_mn(l)], [l[24:80] for l in after if c_mn(l)][:2])
ok("log digest read (SHA-256 of the whole file)", re.fullmatch(r"[0-9a-f]{64}", kv.get("log.sha256") or ""), kv.get("log.sha256"))   # R113 F5
ok("log snapshot ends with a line break (no cut-off last line; v35 Note() always appends one)", kv.get("log.terminated") == "True", kv.get("log.terminated"))   # R119
if a.stage != "stopped":   # R109 2.5: both active samples belong to this run's watchdog (dispatched after its start)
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
    if a.route!="emergency": settle("no additional safety fault in the run", not [l for l in upto if re.match(FAULT_RE, l)])
    exp = a.expect_recovery
    ok("--route given and consistent with --expect-recovery", a.route and (a.route == "emergency" or exp == ("True" if a.route == "r3" else "False")), (a.route, exp))
    if a.route in ("r1", "r2", "r3", "emergency"):   # R113 F3: the frozen audit is not older than the audit accepted at the active stage before (A7 / A11)
        ma = full_utc(a.min_audit)
        if a.build:
            ok("bound audit belongs to this run", ma and wd_utc and st_utc and wd_utc-two <= ma <= st_utc+two)
        ok("--min-audit given; frozen audit not before it", ma is not None and c1 is not None and c1 >= ma and precise(h1["lastCompletedAuditUtc"])>=precise(a.min_audit), (a.min_audit, str(c1)))
    rest = after[stopped[0] + 1:] if len(stopped) == 1 else []
    settle("no evidence after this run's stop line (late fault, submission, execution, FPX outcome)", not rest, [l[24:80] for l in rest[:2]])   # R110 2.9
    if a.route in ("r1", "r2", "r3"):   # R110 2.4: the authorised route's HOLD history, switch disposition, flags and audit timing
        sw = kv.get("files.manual") == "1" and kv.get("stem.manual") == "True"
        trans = [mm for mm in (re.match(GR_MN, l) for l in upto) if mm]   # R112 F3: every manual transition in the run, any run id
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
        else:
            ht = log_utc(holds[0]) if len(holds) == 1 else None
            settle("r3: no MANUAL ON, the commission HOLD alone, no switch, held True, manualHold False, audit after the HOLD",
                   not manual_on and len(holds) == 1 and holds[0].endswith(HOLD_COMM) and kv.get("files.manual") == "0" and h1.get("held") == "True"
                   and h1.get("manualHold") == "False" and ht is not None and c1 is not None and c1 >= ht - two, (len(manual_on), len(holds), kv.get("files.manual"), str(ht), str(c1)))
    if a.route in ("r3","emergency") and a.prev_run:
        ok("successor differs from predecessor", run != a.prev_run)
    if a.route == "emergency":
        settle("emergency retains one acknowledged switch", kv.get("files.manual")=="1" and
               len(manual_on)==1 and len([l for l in upto if c_mn(l)])==1)
    settle("stop line: stateOk=True, validated=True", m and m.group(3) == "True" and m.group(4) == "True", m and m.groups()[2:4])
    settle("stop line: recovery required=%s" % exp, m and m.group(1) == exp, m and m.group(1))
    sig = m.group(2) if m else None
    if exp == "False":
        # R105 7.5: a clean stop carries no pending signal and leaves a clean record
        settle("clean stop: no pending signal", m and sig == "", sig)
        for k, v in CLEAN: settle("record %s=%r" % (k, v), rec.get(k) == v, rec.get(k))   # R107 2.4: the complete clean baseline
        settle("clean stop: no reservation and no entry submission in the run", not own and not subs_run, (len(own), len(subs_run)))
        if manual_on: settle("clean stop after a handoff: the manual-recovery HOLD alone", len(holds) == 1 and holds[0].endswith(HOLD_MANUAL), len(holds))
        else: settle("clean stop without a handoff: no HOLD", not holds, len(holds))
    else:
        # R105 7.5: a marked stop carries the one reservation of this run (or the marker it started with), as does the record
        carried = re.search(r"recovery required=True (\S+) (\d{4}-\d\d-\d\d)$", logs[s_idx].rstrip()) if s_idx is not None else None
        settle("marked stop: the signal is this run's one reservation, or the marker it started with",
               m and re.fullmatch(SIG_RE, sig or "") and ((len(own) == 1 and own[0] == sig and not carried) or (not own and carried and carried.group(1) == sig)),
               (sig, own, carried and carried.group(1)))
        settle("record holds the same marked signal for %s" % a.day, rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1"
               and sig and rec.get("pendingSignal") == sig and rec.get("pendingDate") == a.day,
               (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingSignal"), rec.get("pendingDate")))
        settle("carried marker (if any) is from %s" % a.day, not carried or carried.group(2) == a.day, carried and carried.group(2))
        for k in ("confirmedProfit", "modelProfit", "dayPnl"): settle("pre-trade %s unchanged (0)" % k, rec.get(k) == "0", rec.get(k))
        if own and a.route!="emergency":   # this run made the reservation (the calibration run): the expected commission HOLD alone, no other fault, up to the stop
            hl = [l for l in upto if re.match(r"\S+ \S+ HOLD: ", l)]
            settle("calibration run: exactly one HOLD, commission unverified", len(hl) == 1 and hl[0].rstrip().endswith(
                " HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"), len(hl))
            settle("calibration run: no additional safety fault up to the stop", not [l for l in upto if re.match(r"\S+ \S+ additional safety fault: ", l)])
    settle("frozen heartbeat: stateOk=True, validated=True, recoveryRequired=%s" % exp,
           h1.get("stateOk") == "True" and h1.get("validated") == "True" and h1.get("recoveryRequired") == exp, (h1.get("stateOk"), h1.get("validated"), h1.get("recoveryRequired")))
else:
    ok("no watchdog stopped line for this run", not stopped)
if a.stage == "clean_restart" and a.prev_run and s_idx is not None:
    # R104 7.5 C: the startup right before this one belongs to --prev-run, which stopped cleanly in between (R105: with no pending signal).
    prev_su = [i for i in su_all if i < s_idx]
    pmatch = g_su(logs[prev_su[-1]]) if prev_su else None
    ok("the preceding startup is --prev-run's", pmatch and pmatch.group(2) == a.prev_run, prev_su and logs[prev_su[-1]][:90])
    seg_st = [i for i in st_all if prev_su and prev_su[-1] < i < s_idx]   # R113 F5: every stop candidate between the two startups
    stops = [g_st(logs[i]) for i in seg_st]
    verified = len(seg_st) == 1 and stops[0] is not None and stops[0].group(5) == a.prev_run
    if verified: lo = seg_st[0] + 1   # R113 F5: the preamble boundary is the verified predecessor stop
    prevseg = logs[prev_su[-1]:seg_st[0] + 1] if verified else (logs[prev_su[-1]:s_idx] if prev_su else [])
    ok("--prev-run's interval: no entry, order, execution, exit or booking line (R113 F4)", not [l for l in prevseg if trading(l)], [l[24:80] for l in prevseg if trading(l)][:2])
    if not a.drill and prev_su:   # R114 F4: the flat sequence: no drill authorisation in R1's preamble or interval either
        p_prior = [i for i in su_all + st_all if i < prev_su[-1]]
        ok("--prev-run's preamble and interval: no drill line", not [l for l in logs[(max(p_prior) + 1 if p_prior else 0):prev_su[-1]] + prevseg if c_dr(l)])
    ok("--prev-route given", a.prev_route)
    ptr = [mm for mm in (re.match(GR_MN, l) for l in prevseg) if mm]
    pho = [l.rstrip() for l in prevseg if re.match(HOLD_RE, l)]
    if a.prev_route == "r1":   # R112 F3: tonight's A11: R1 had exactly one handoff (ON, no OFF) and the manual-recovery HOLD alone
        ok("--prev-run followed route r1", len(ptr) == 1 and ptr[0].group(1) == "ON" and ptr[0].group(3) == a.prev_run and len(pho) == 1 and pho[0].endswith(HOLD_MANUAL),
           ([(x.group(1), x.group(3)[:6]) for x in ptr], len(pho)))
    elif a.prev_route == "r2":
        ok("--prev-run followed route r2", not ptr and not pho, (len(ptr), len(pho)))
    ph = [l.rstrip() for l in prevseg if re.match(HOLD_RE, l)]
    pm = [l for l in prevseg if re.search(r"MANUAL ON UTC \S+ .+, run=" + re.escape(a.prev_run) + r", HOLD", l)]
    ok("--prev-run made no reservation and no entry submission (R110 2.4)", not [l for l in prevseg if re.search(r" recovery marker installed for | submitting \w+ entry ", l)])
    ok("--prev-run's history: no additional fault; only the manual-recovery HOLD after a handoff, else none (R109 2.5)",
       not [l for l in prevseg if re.match(FAULT_RE, l)] and ((pm and len(ph) == 1 and ph[0].endswith(HOLD_MANUAL)) or (not pm and not ph)), (len(ph), len(pm)))
    ok("--prev-run stopped cleanly before this startup (one stop line, no recovery, no pending signal)", verified
       and stops[0].group(1) == "False" and stops[0].group(2) == "" and stops[0].group(3) == "True" and stops[0].group(4) == "True", [m and m.groups() for m in stops])
pre = logs[lo:s_idx] if s_idx is not None else []
drills = [l for l in pre if c_dr(l)]
# R112 F5: only the legitimate preamble between the previous stop (or the file start) and this startup
if a.stage in ("flat_start", "clean_restart"):
    ALLOWED = [r"\S+ \S+ session close enabled=", r"\S+ \S+ trading hours ", r"\S+ \S+ warning: VORB needs 120 full cash sessions$",
               r"\S+ \S+ warning: no sizing until 10 cash ranges are loaded$", r"\S+ \S+ FastEval50K v\d+, module "] + ([GR_DR] if a.drill else [])
    unexpected = [l for l in pre if not any(re.match(x, l.rstrip()) for x in ALLOWED)]
    ok("only the legitimate preamble before this startup (nothing else since the previous stop)", not unexpected, [l[24:80] for l in unexpected[:2]])
# R112 F4 / R113 F4: even a scheduled clean start must show no trading evidence anywhere in its interval (FLAT_BAD above)
flat_stage = a.stage in ("flat_start", "clean_restart") or (a.stage == "handoff_ack" and not a.marked) or (a.stage == "stopped" and (a.route in ("r1", "r2") or (a.route == "emergency" and a.expect_recovery == "False")))
if flat_stage:
    # Full independent parsing of every currency event, including transient reversals.
    sequence, prior, cash_ok = 0, None, True
    for line in after:
        compact = "".join(line[24:].split()).lower()
        if "cashvalue" not in compact and not compact.startswith("usd"):
            continue
        event = re.fullmatch(TS + r"USD CashValue #([1-9]\d*) 50565\.080* UTC (\S+)", line)
        sequence += 1
        at = full_utc(event[2]) if event else None
        cash_ok = cash_ok and bool(event and int(event[1]) == sequence and at and
                                    (not prior or prior <= at) and log_utc(line) and at <= log_utc(line)+timedelta(milliseconds=1))
        prior = at
    (settle if a.stage == "stopped" else ok)("all flat USD CashValue events at 50565.08, consecutive sequence", cash_ok, sequence)
    span = after[:stopped[0] + 1] if (a.stage == "stopped" and len(stopped) == 1) else after
    drl = [l for l in pre + span if c_dr(l)]   # R114 F4: no drill line in the preamble either, unless the run declares its schedule (--drill)
    drl_ok = bool(a.drill) and len(drl) == 1 and drl[0] in pre and re.match(TS + r"Simulation drills enabled on DEMO at " + re.escape(a.drill or "?") + r" Chicago, DrillOnly=True$", drl[0].rstrip())
    tb = [l for l in pre + span if trading(l)] + ([] if drl_ok else (drl or (["(declared drill line missing)"] if a.drill else [])))
    (settle if a.stage == "stopped" else ok)("flat history: only the declared preamble drill, no reservation, submission, entry return, execution, closing request or booking", not tb, [l[24:80] for l in tb[:2]])
# 16 Dec (R123 F1): the connection history of this run's interval and, at a restart, of the predecessor's (log_grammar.conn_problems):
# only fully connected reports and, on an unscheduled run, the documented startup deferral followed by its clearance.
sched = bool(a.drill) or a.stage == "cal_done" or (a.stage == "stopped" and a.route == "r3") or (a.stage == "handoff_ack" and a.marked)
cspan = after[:stopped[0] + 1] if (a.stage == "stopped" and len(stopped) == 1) else after
cprob = conn_problems(cspan, scheduled=sched)
(settle if a.stage == "stopped" else ok)("connection history: only connected reports%s (R123 F1)" % (" (no deferral on a scheduled run)" if sched else " and the documented startup deferral with its clearance"), not cprob, cprob[:2])
if a.stage == "clean_restart" and a.prev_run and s_idx is not None:
    pprob = conn_problems(prevseg)
    ok("--prev-run's connection history (R123 F1)", not pprob, pprob[:2])
if a.stage in ("flat_start", "clean_restart") or a.mvid or a.build:
    # R105 7.3/7.5: exactly one build line in the run's preamble, immediately before its startup line, naming the candidate and the installed DLL.
    ok("--mvid and --build given (a GUID and vNN)", re.fullmatch(GUID_RE, a.mvid or "") and re.fullmatch(r"v\d+", a.build or ""), (a.mvid, a.build))
    bl = [i for i in range(lo, s_idx) if re.match(r"\S+ \S+ FastEval50K v\d+, module ", logs[i])] if s_idx is not None else []
    want_bl = r"\S+ \S+ FastEval50K " + re.escape(a.build or "?") + r", module " + re.escape(a.mvid or "?") + r", Calculate=OnBarClose$"
    ok("one build line, right before startup: FastEval50K %s, module <loaded module id>, Calculate=OnBarClose" % a.build,
       len(bl) == 1 and bl[0] == s_idx - 1 and re.match(want_bl, logs[bl[0]].rstrip()), [logs[i][24:110] for i in bl])
if a.stage in ("flat_start", "clean_restart"):
    expected_session = (f"session {a.day}, confirmed cash 50565.08, model 0.00, floor -2000.00, "
                        "room 2000.00, daily 0.00, status trading")
    sessions = [l for l in after if l[24:].lower().startswith("session")]
    ok("successful current session before both audits", sessions and
       all(l[24:]==expected_session and d1 and log_utc(l) and log_utc(after[0]) and
           log_utc(after[0])<=log_utc(l)<d1 for l in sessions))
    if a.run or a.after_utc:
        boundary = full_utc(a.after_utc)
        prior = full_utc(a.min_audit)
        ok("two advancing audits strictly after FLAT and prior qualification",
           prior and boundary and d1 and prior<=boundary<d1 and
           sessions and log_utc(sessions[-1]) and log_utc(sessions[-1])<=boundary)
    if a.drill:
        ok("exactly one drill line, for %s, before this startup" % a.drill,
           len(drills) == 1 and re.search(r"Simulation drills enabled on DEMO at " + re.escape(a.drill) + r" Chicago, DrillOnly=True$", drills[0].rstrip()), drills)
    else:
        ok("no drill schedule for this run (empty schedule)", not drills, drills)
    # R105 7.5: the exact settings, one line each
    s1 = [l for l in pre if re.match(r"\S+ \S+ session close enabled=", l)]
    s2 = [l for l in pre if re.match(r"\S+ \S+ trading hours ", l)]
    ok("settings: session close on at 30 s, tick 0.25, point value 2, fees unknown (first fill reconciled)", len(s1) == 1 and re.match(
        r"\S+ \S+ session close enabled=True, seconds=30, tick=0\.25, point value=2, fees per micro=unknown, first fill requires reconciliation$", s1[0].rstrip()), [l[24:150] for l in s1])
    ok("settings: MaxMicros 1, quantity Strategy, brackets PerEntryExecution", len(s2) == 1 and re.match(
        r"\S+ \S+ trading hours .+, MaxMicros 1, quantity Strategy, brackets PerEntryExecution$", s2[0].rstrip()), [l[-80:] for l in s2])
if a.stage in ("flat_start", "clean_restart", "handoff_ack") and s_idx is not None:
    ok("startup line: stateOk, connected, flat, no recovery",
       re.search(r"run=" + re.escape(run) + r", stateOk=True, orders and prices connected=True, flat=True, recovery required=False ?$", logs[s_idx].rstrip() + " "), logs[s_idx][:160])
if a.stage in ("flat_start", "clean_restart"):
    lv = [re.search(r"live on MNQ (03-27|MAR27), start 50565\.08, yardstick ([0-9.]+), active contract True, mode evaluation, status trading$", l.rstrip()) for l in (after[:started[0]] if started else [])]
    lv = [m for m in lv if m]
    ok("live-on line between startup and watchdog start (contract, start, active contract, evaluation, trading)", len(lv) == 1)
    if a.drill: ok("positive yardstick (a zero one prevents the drill entry)", lv and float(lv[0].group(2)) > 0, lv and lv[0].group(2))
    for k, v in CLEAN: ok("record %s=%r" % (k, v), rec.get(k) == v, rec.get(k))
for k in ("lastEod", "confirmedDate", "modelDate", "dayPnlDate"):
    (settle if a.stage == "stopped" else ok)("record %s=%s" % (k, a.day), rec.get(k) == a.day, rec.get(k))   # R107 2.4: a damaged record after a proven stop = exit 3
if a.stage == "handoff_ack":
    ok("--run and --request-utc given", a.run and a.request_utc)
    req = full_utc(a.request_utc)
    mn = [re.match(GR_MN, l) for l in after if c_mn(l)]   # R113 F3: the run's whole switch history so far: exactly one transition, ON, this run
    pth = re.search(r"MANUAL ON UTC \S+ (.+\.manual), run=", after[[i for i, l in enumerate(after) if c_mn(l)][0]]) if len(mn) == 1 else None
    emb = t(mn[0].group(2)) if len(mn) == 1 and mn[0] else None
    ok("exactly one manual transition in this run: ON for this run, after the request, before both samples, on this account's switch",
       len(mn) == 1 and mn[0] and mn[0].group(1) == "ON" and mn[0].group(3) == run and emb and req and d1 and req <= emb <= d1
       and precise(mn[0].group(2)) >= precise(a.request_utc)
       and pth and re.search(r"DEMO\.manual$", pth.group(1)), [(x.group(1), x.group(3)[:6], x.group(2)) if x else None for x in mn][:3])
    if a.marked:
        ok("marked recovery record", rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == a.day and bool(rec.get("pendingSignal")),
           (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), rec.get("pendingSignal")))
        # R105 7.5: exactly one reservation in this scheduled exercise, and the record carries it
        ok("one reservation in this run, carried by the record", len(own) == 1 and re.fullmatch(SIG_RE, own[0]) and rec.get("pendingSignal") == own[0], (own, rec.get("pendingSignal")))
        for k in ("confirmedProfit", "modelProfit", "dayPnl"): ok("pre-trade %s unchanged (0)" % k, rec.get(k) == "0", rec.get(k))
    else:
        hl = [l.rstrip() for l in after if re.match(HOLD_RE, l)]
        ok("unmarked handoff: the manual-recovery HOLD alone and no safety fault (R109 2.5)", len(hl) == 1 and hl[0].endswith(HOLD_MANUAL)
           and not [l for l in after if re.match(FAULT_RE, l)], len(hl))
        # R105 7.5: an unmarked acknowledgment keeps the same unchanged baseline as a clean start
        for k, v in CLEAN: ok("record %s=%r" % (k, v), rec.get(k) == v, rec.get(k))
        ok("no reservation in this run", not own, own)
if a.stage == "cal_done":
    ok("--run given", a.run)
    ok("marked recovery record", rec.get("status") == "RECOVERY" and rec.get("recoveryRequired") == "1" and rec.get("pendingDate") == a.day and bool(rec.get("pendingSignal")),
       (rec.get("status"), rec.get("recoveryRequired"), rec.get("pendingDate"), rec.get("pendingSignal")))
    ok("record signal = this run's one reservation", len(own) == 1 and re.fullmatch(SIG_RE, own[0]) and rec.get("pendingSignal") == own[0], (own, rec.get("pendingSignal")))
    for k in ("confirmedProfit", "modelProfit", "dayPnl"): ok("pre-trade %s unchanged (0)" % k, rec.get(k) == "0", rec.get(k))
    # R105 7.5: the expected commission HOLD alone, with matching submission and close evidence
    holds = [l for l in after if re.match(r"\S+ \S+ HOLD: ", l)]
    extra = [l for l in after if re.match(r"\S+ \S+ additional safety fault: ", l)]
    ok("exactly one HOLD, the expected one: commission unverified", len(holds) == 1 and holds[0].rstrip().endswith(
        " HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)"), [l[24:120] for l in holds])
    ok("no additional safety fault", not extra, [l[24:120] for l in extra[:2]])
    subs = [l for l in after if re.match(r"\S+ \S+ submitting \w+ entry ", l)]
    sg = own[0] if len(own) == 1 else "?"
    ok("one submission: drill entry of the reservation, long 1, stop 40, target 80 ticks",
       len(subs) == 1 and (" submitting drill entry " + sg + " side 1 qty 1 stop 40 target 80 ticks, ") in subs[0], [l[24:140] for l in subs])
    closed = [l for l in after if re.match(r"\S+ \S+ closed ", l)]
    ok("one close: long 1 micro by its target, stop or timed exit, booked on %s" % a.day, len(closed) == 1 and re.search(
        r" closed long 1 micros, [0-9.]+ -> [0-9.]+ \((Profit target|Stop loss|FPX[12]_" + re.escape(sg) + r")\), model -?[0-9.]+, daily -?[0-9.]+ on "
        + re.escape(a.day) + r"$", closed[0].rstrip()), [l[24:160] for l in closed])
    ok("one cash line for the booked trade", len([l for l in after if re.match(r"\S+ \S+ cash expected ", l)]) == 1)
if ((a.stage=="handoff_ack" and not a.drill and not a.marked) or
        (a.stage=="stopped" and a.route in ("r1","r2") and a.build!="v33" and
         (a.route=="r1" or a.accepted_active or delivered['id.manualOn']))):
    ok("persistent gate on the same account", kv.get("files.manual.gate")=="1" and kv.get("stem.manual.gate")=="True")
if a.stage=="stopped" and a.route in ("r1","r2") and a.build and a.build!="v33":
    expected = (f"session {a.day}, confirmed cash 50565.08, model 0.00, floor -2000.00, "
                "room 2000.00, daily 0.00, status trading")
    sessions = [l for l in after if l[24:].lower().startswith("session")]
    ok("stopped flat session retained", sessions and all(l[24:]==expected and d1 and
       log_utc(after[0])<=log_utc(l)<d1 for l in sessions))
if a.accepted_active:
    from flat_proof import link
    try:
        ok("accepted A history through dispatch and stop", a.stage=="stopped" and a.route in ("r1","r2")
           and link(a.accepted_active,a.path,"stop"))
    except (ValueError, KeyError, TypeError, OSError, IndexError):
        ok("accepted A history through dispatch and stop",False)
# B5: reject contradictory execution evidence already visible at qualification.
# CAL requires both observations and compares them with the independent database.
if a.stage in ("handoff_ack","cal_done") or (a.stage=="stopped" and a.route in ("emergency","r3")):
    report = settle if a.stage=="stopped" else ok
    from events import history
    try:
        ledger = history(cspan,own[0] if len(own)==1 else "-",a.day,final=a.stage!="handoff_ack",
                         manual=a.stage=="handoff_ack" or a.route=="emergency")
        bound = max(ledger["ack"] or 0, ledger["booking"] or 0, ledger["session"])
        report("active or frozen audit covers handoff and booking", c1 and c1.timestamp()>=bound)
    except (ValueError,KeyError,IndexError,TypeError,OverflowError):
        report("complete route and event history",False)
if a.stage == "cal_done" or (a.stage == "stopped" and a.route == "r3"):
    report = settle if a.stage == "stopped" else ok
    seen = []
    signal = own[0] if len(own) == 1 else "?"
    for i, l in enumerate(cspan):
        if l[24:].startswith("execution "):
            x = re.fullmatch(TS + r"execution (\d+_\d+) order \d+ (.+) (Buy|Sell) qty 1 price \S+ signal (\S*) at \S+ commission \S+", l)
            report("execution attributed to this reservation", x and
                   ((x[3] == "Buy" and x[2] == signal and x[4] == "") or
                    (x[3] == "Sell" and x[4] == signal and x[2] in ("Stop loss", "Profit target", "FPX1_"+signal, "FPX2_"+signal))))
            if x: seen.append((x[3], i, l[:23]))
    bookings = [(i, l[:23]) for i,l in enumerate(cspan) if l[24:].startswith(("cash expected ", "closed "))]
    report("both execution observations before booking", len(bookings) == 2 and
           all(any(side == want and i < j and when <= booked for side,i,when in seen)
               for j,booked in bookings for want in ("Buy","Sell")))
if a.stage == "stopped": print("A10 release argument (log lines:digest): %s:%s" % (kv.get("log.count"), kv.get("log.sha256")))   # R113 F5
else: print("accepted audit (the next stop's --min-audit): %s" % (h2.get("lastCompletedAuditUtc") or "?"))   # R113 F3
for good, name, detail, kind in res: print(("PASS " if good else "FAIL ") + name + ("" if good else "  -> " + str(detail)[:200]))
core_bad = [n for g, n, _, k in res if not g and k == "core"]
settle_bad = [n for g, n, _, k in res if not g and k == "settle"]
if core_bad: verdict, code = "FAIL (%d)" % (len(core_bad) + len(settle_bad)), 1
elif settle_bad: verdict, code = "STOPPED, RECOVERY UNRESOLVED (%d)" % len(settle_bad), 3
else: verdict, code = "PASS", 0
print("VERDICT %s: %s | run %s" % (a.stage, verdict, run))
sys.exit(code)
