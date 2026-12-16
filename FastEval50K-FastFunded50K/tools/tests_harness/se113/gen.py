import subprocess, sys, re
SE = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal/state_eval.py"
G = "4e30931a-0000-4000-8000-123456789abc"; DAY = "2026-12-16"
SIG = "FPL1_" + "ab" * 16
def rec(status="", rr="0", ps="", pd="", cp="0", mp="0", dp="0"):
    return {"format": "9", "mode": "evaluation", "FundedVersion": "10", "start": "50565.08", "floor": "-2000", "status": status, "lastEod": DAY,
            "confirmedProfit": cp, "confirmedDate": DAY, "modelProfit": mp, "modelDate": DAY, "dayPnl": dp, "dayPnlDate": DAY,
            "recoveryRequired": rr, "pendingSignal": ps, "pendingDate": pd}
def hb(run, d, c, flags):
    k = ("completed", "held", "manualHold", "stateOk", "validated", "recoveryRequired")
    return dict([("dispatchUtc", d), ("lastCompletedAuditUtc", c), ("run", run)] + list(zip(k, flags)))
def pre(run, build="v29", mvid=G, drill=None, ts="17:05:00", rr="False", carried=""):
    L = []
    if drill: L.append("2026-12-15 %s.100 Simulation drills enabled on DEMO at %s Chicago, DrillOnly=True" % (ts, drill))
    L += ["2026-12-15 %s.150 session close enabled=True, seconds=30, tick=0.25, point value=2, fees per micro=unknown, first fill requires reconciliation" % ts,
          "2026-12-15 %s.160 trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 140, ranges 20, MaxMicros 1, quantity Strategy, brackets PerEntryExecution" % ts,
          "2026-12-15 %s.200 FastPass50K %s, module %s, Calculate=OnBarClose" % (ts, build, mvid),
          "2026-12-15 %s.300 startup DEMO MNQ 03-27, run=%s, stateOk=True, orders and prices connected=True, flat=True, recovery required=%s %s" % (ts, run, rr, carried),
          "2026-12-15 %s.400 live on MNQ 03-27, start 50565.08, yardstick 540.10, active contract True, mode evaluation, status trading" % ts,
          "2026-12-15 %s.500 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=%s" % (ts, run)]
    return L
def stop(run, ts, rr="False", sig="", sok="True", val="True"):
    return ["2026-12-15 %s.000 watchdog stopped, recovery required=%s %s, stateOk=%s, validated=%s, run=%s" % (ts, rr, sig, sok, val, run)]
def trade(run, sig=SIG, closer="Profit target"):
    return ["2026-12-15 18:30:00.010 recovery marker installed for %s, entry cutoff CT 2026-12-16T15:30:00" % sig,
            "2026-12-15 18:30:00.020 submitting drill entry %s side 1 qty 1 stop 40 target 80 ticks, CT deadline 2026-12-15T18:40:00, cash 50565.08, model 0.00, room 2000.00" % sig,
            "2026-12-15 18:34:00.000 cash expected NaN from 50565.08, gross 40.00, modeled net 38.00, execution fees 0, execution sequence 2",
            "2026-12-15 18:34:00.001 HOLD: commission unverified, reconcile calibration trade and cash manually (no new entries until restart)",
            "2026-12-15 18:34:00.002 realized model 2026-12-16 38.00",
            "2026-12-15 18:34:00.003 closed long 1 micros, 25900.25 -> 25920.25 (%s), model 38.00, daily 38.00 on 2026-12-16" % closer]
def ids(logs, other_manual=False):
    su = [l for l in logs if re.match(r"^\S+ \S+ startup (\S+) ", l)]
    dr = [l for l in logs if re.match(r"^\S+ \S+ Simulation drills enabled on ", l)]
    mo = [l for l in logs if "MANUAL ON UTC" in l]
    return ["id.startup=%d/%d" % (len(su), len(su)), "id.drill=%d/%d" % (len(dr), len(dr)), "id.manualOn=%d/%d" % (0 if other_manual else len(mo), len(mo))]
def sample(r, h1, h2, logs, n1="2026-12-16T00:40:20.0Z", n2="2026-12-16T00:40:27.5Z", manual=0, other_manual=False, sent=None, drop=None):
    out = ["nowUtc=" + n1, "records=1"]
    for n in ("txt.heartbeat", "log", "lock"): out.append("files.%s=1" % n)
    out += ["files.manual=%d" % manual, "files.manual.gate=0"]
    for n in ("txt.heartbeat", "log", "lock"): out.append("stem.%s=True" % n)
    out += ["stem.manual=%s" % bool(manual), "stem.manual.gate=False", "recmeta.accountLines=1", "recmeta.accountMatchesStem=True"]
    out += ["recmeta.lines=%d" % (len(r) + 1)] + ["rec.%s=%s" % (k, v) for k, v in r.items()]   # + the account line
    out += ["hb1.%s=%s" % (k, v) for k, v in h1.items()] + ["hb2.%s=%s" % (k, v) for k, v in h2.items()]
    out += ["nowUtc2=" + n2, "log.count=%d" % len(logs), "log.sha256=" + "5e" * 32, "log.terminated=True"] + ids(logs, other_manual) + ["log.since=", "log.sent=%d" % (len(logs) if sent is None else sent)]
    out += ["log: " + l for l in logs if drop is None or drop not in l]
    return "\n".join(out) + "\n"
HEXID = {"r%d" % i: str(i) * 32 for i in range(10)}   # R116: v31 run ids are 32 lowercase hex characters (Guid "N")
def hexify(text): return re.sub(r"\brun=(r\d)\b", lambda m: "run=" + HEXID[m.group(1)], text)
def run(name, text, args, want):
    text = hexify(text); args = [HEXID.get(x, x) if i and args[i - 1] in ("--run", "--prev-run") else x for i, x in enumerate(args)]
    p = "/tmp/claude-1000/s/871084502059/scratchpad/se113/" + re.sub(r"\W", "_", name) + ".txt"
    open(p, "w").write(text)
    if args[0] == "stopped" and ("r1" in args or "r2" in args) and "--min-audit" not in args and not NOMIN.get(name): args = args + ["--min-audit", "2026-12-15T23:00:00Z"]
    r = subprocess.run([sys.executable, SE] + args[:1] + [p] + args[1:] + ["--day", DAY], capture_output=True, text=True)
    OUT[name] = r.stdout
    v = [l for l in r.stdout.splitlines() if l.startswith("VERDICT")]
    fails = [l[5:80] for l in r.stdout.splitlines() if l.startswith("FAIL")]
    got = {0: "PASS", 1: "FAIL", 3: "UNRESOLVED"}.get(r.returncode, "rc%d" % r.returncode)
    print(("ok   " if got == want else "BAD  ") + "%-62s want %-10s got %-10s %s" % (name, want, got, (fails[:2] if got != "PASS" else "") or (r.stderr[-200:] if r.returncode not in (0, 1, 3) else "")))
    return got == want
A = []
NOMIN, OUT = {}, {}
T, F = "True", "False"
live = lambda run, a, b: (hb(run, "2026-12-16T00:40:15.1Z", "2026-12-16T00:40:15.2Z", a), hb(run, "2026-12-16T00:40:25.1Z", "2026-12-16T00:40:25.2Z", b))
# flat_start
h = live("r1", (T, F, F, T, T, F), (T, F, F, T, T, F))
L1 = pre("r1")
A.append(run("flat_start ok", sample(rec(), *h, L1), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "PASS"))
A.append(run("flat_start without --mvid", sample(rec(), *h, L1), ["flat_start", "--run", "r1", "--build", "v29"], "FAIL"))
A.append(run("flat_start wrong build name", sample(rec(), *h, L1), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v28"], "FAIL"))
Lb = L1[:2] + ["2026-12-15 17:05:00.170 FastPass50K v29, module %s, Calculate=OnBarClose" % G] + L1[2:3] + ["2026-12-15 17:05:00.250 FastPass50K v28, module %s, Calculate=OnBarClose" % G] + L1[3:]
del Lb[4]
A.append(run("R105: correct build line, different build right before startup", sample(rec(), *h, [l for l in Lb]), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
Lc = [l for l in L1]; Lc[1], Lc[2] = Lc[2], Lc[1]   # build line not adjacent to startup
Lc2 = L1[:1] + [L1[2]] + [L1[1]] + L1[3:]
A.append(run("build line not immediately before startup", sample(rec(), *h, Lc2), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
Ld = [l.replace("quantity Strategy", "quantity DefaultQuantity") for l in L1]
A.append(run("R105: quantity DefaultQuantity", sample(rec(), *h, Ld), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
Le = [l.replace("brackets PerEntryExecution", "brackets ByStrategyPosition") for l in L1]
A.append(run("R105: brackets ByStrategyPosition", sample(rec(), *h, Le), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
Lf = [l.replace("enabled=True, seconds=30", "enabled=False, seconds=30") for l in L1]
A.append(run("session close disabled", sample(rec(), *h, Lf), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
A.append(run("samples 5 s apart", sample(rec(), *h, L1, n2="2026-12-16T00:40:25.1Z"), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
# stopped clean
S1 = L1 + stop("r1", "17:20:00")
fz = hb("r1", "2026-12-15T23:19:58.1Z", "2026-12-15T23:19:58.2Z", (T, F, F, T, T, F))
A.append(run("stopped clean ok", sample(rec(), fz, dict(fz), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "PASS"))
A.append(run("stopped without --expect-recovery", sample(rec(), fz, dict(fz), S1), ["stopped", "--run", "r1", "--route", "r2"], "FAIL"))
bad = dict(fz); bad["dispatchUtc"] = "garbage"
A.append(run("R105: stopped, invalid identical timestamps", sample(rec(), bad, dict(bad), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
bad = dict(fz); bad["held"] = "Maybe"
A.append(run("R105: stopped, invalid identical flags", sample(rec(), bad, dict(bad), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
A.append(run("R105: stopped, samples 5 s apart", sample(rec(), fz, dict(fz), S1, n2="2026-12-16T00:40:25.0Z"), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
late = hb("r1", "2026-12-15T23:25:00.1Z", "2026-12-15T23:25:00.2Z", (T, F, F, T, T, F))
A.append(run("stopped, frozen heartbeat after the stop line", sample(rec(), late, dict(late), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
S2 = L1 + stop("r1", "17:20:00", sig=SIG)
A.append(run("R105: clean stop carrying a pending signal", sample(rec(), fz, dict(fz), S2), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
S3 = L1 + stop("r1", "17:20:00", sok="False")
A.append(run("stopped with stateOk=False (fault)", sample(rec(), fz, dict(fz), S3), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
A.append(run("stopped, no stop line at all", sample(rec(), fz, dict(fz), L1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
# clean_restart after r1
h2 = live("r2", (T, F, F, T, T, F), (T, F, F, T, T, F))
R2 = L1 + stop("r1", "17:20:00") + pre("r2", ts="17:30:00")
A.append(run("clean_restart ok", sample(rec(), *h2, R2), ["clean_restart", "--run", "r2", "--prev-run", "r1", "--prev-route", "r2", "--mvid", G, "--build", "v29"], "PASS"))
R2b = L1 + stop("r1", "17:20:00", sig=SIG) + pre("r2", ts="17:30:00")
A.append(run("R105: previous clean stop with a stray signal", sample(rec(), *h2, R2b), ["clean_restart", "--run", "r2", "--prev-run", "r1", "--prev-route", "r2", "--mvid", G, "--build", "v29"], "FAIL"))
R3 = R2 + stop("r2", "17:40:00") + pre("r3", ts="18:10:00", drill="18:30")
h3 = live("r3", (T, F, F, T, T, F), (T, F, F, T, T, F))
A.append(run("clean_restart with the 18:30 drill ok", sample(rec(), *h3, R3), ["clean_restart", "--run", "r3", "--prev-run", "r2", "--prev-route", "r2", "--drill", "18:30", "--mvid", G, "--build", "v29"], "PASS"))
# handoff (unmarked) on r3
hh = live("r3", (T, T, T, T, T, F), (T, T, T, T, T, F))
man = ["2026-12-15 18:40:13.900 HOLD: manual recovery, all authored order actions disabled until restart (no new entries until restart)",
       "2026-12-15 18:40:14.000 MANUAL ON UTC 2026-12-16T00:40:14.0000000Z C:\\x\\DEMO.manual, run=r3, HOLD, no authored orders until reconciliation and restart"]
A.append(run("handoff_ack unmarked ok", sample(rec(), *hh, R3 + man, manual=1), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z", "--drill", "18:30"], "PASS"))
A.append(run("R105: unmarked handoff with changed pre-trade profit", sample(rec(dp="12.50"), *hh, R3 + man, manual=1), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z"], "FAIL"))
# marked handoff
hm = live("r3", (T, T, T, T, T, T), (T, T, T, T, T, T))
mk = trade("r3")[:2]
A.append(run("handoff_ack marked ok", sample(rec("RECOVERY", "1", SIG, DAY), *hm, R3 + mk + man, manual=1), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z", "--marked"], "PASS"))
SIG2 = "FPL2_" + "cd" * 16
mk2 = trade("r3", sig=SIG2)[:2] + mk
A.append(run("R105: two reservations, record = the last", sample(rec("RECOVERY", "1", SIG, DAY), *hm, R3 + mk2 + man, manual=1), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z", "--marked"], "FAIL"))
# cal_done
hc = live("r3", (T, T, F, T, T, T), (T, T, F, T, T, T))
C = R3 + trade("r3")
A.append(run("cal_done ok (target)", sample(rec("RECOVERY", "1", SIG, DAY), *hc, C), ["cal_done", "--run", "r3"], "PASS"))
A.append(run("cal_done ok (FPX)", sample(rec("RECOVERY", "1", SIG, DAY), *hc, R3 + trade("r3", closer="FPX1_" + SIG)), ["cal_done", "--run", "r3"], "PASS"))
A.append(run("R105: cal_done plus an additional safety fault", sample(rec("RECOVERY", "1", SIG, DAY), *hc, C + ["2026-12-15 18:35:00.000 additional safety fault: something"]), ["cal_done", "--run", "r3"], "FAIL"))
A.append(run("cal_done, a different first HOLD", sample(rec("RECOVERY", "1", SIG, DAY), *hc, [l.replace("HOLD: commission unverified", "HOLD: watchdog dispatch") for l in C]), ["cal_done", "--run", "r3"], "FAIL"))
A.append(run("cal_done without the submission line", sample(rec("RECOVERY", "1", SIG, DAY), *hc, [l for l in C if " submitting " not in l]), ["cal_done", "--run", "r3"], "FAIL"))
A.append(run("cal_done, close on another day", sample(rec("RECOVERY", "1", SIG, DAY), *hc, [l.replace("on 2026-12-16", "on 2026-12-15") for l in C]), ["cal_done", "--run", "r3"], "FAIL"))
A.append(run("cal_done, two reservations", sample(rec("RECOVERY", "1", SIG, DAY), *hc, R3 + trade("r3", sig=SIG2)[:1] + trade("r3")), ["cal_done", "--run", "r3"], "FAIL"))
# stopped marked (after cal)
fm = hb("r3", "2026-12-16T00:49:58.1Z", "2026-12-16T00:49:58.2Z", (T, T, F, T, T, T))
SM = C + stop("r3", "18:50:00", rr="True", sig=SIG)
A.append(run("stopped marked ok", sample(rec("RECOVERY", "1", SIG, DAY), fm, dict(fm), SM, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z"), ["stopped", "--run", "r3", "--expect-recovery", "True", "--route", "r3"], "PASS"))
SMw = C + stop("r3", "18:50:00", rr="True", sig=SIG2)
A.append(run("R105: marked stop with the wrong signal", sample(rec("RECOVERY", "1", SIG, DAY), fm, dict(fm), SMw, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z"), ["stopped", "--run", "r3", "--expect-recovery", "True", "--route", "r3"], "UNRESOLVED"))
A.append(run("marked stop, record pendingDate wrong", sample(rec("RECOVERY", "1", SIG, "2026-12-15"), fm, dict(fm), SM, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z"), ["stopped", "--run", "r3", "--expect-recovery", "True", "--route", "r3"], "UNRESOLVED"))
A.append(run("marked stop checked as clean", sample(rec("RECOVERY", "1", SIG, DAY), fm, dict(fm), SM, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z"), ["stopped", "--run", "r3", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
# ---- R107 2.4 / 2.5 cases ----
fzlate = hb("r1", "2026-12-15T23:19:58.1Z", "2026-12-15T23:29:58.2Z", (T, F, F, T, T, F))
A.append(run("R107: frozen dispatch before the stop, completed audit 10 min after", sample(rec(), fzlate, dict(fzlate), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
fzearly = hb("r1", "2026-12-15T23:04:58.1Z", "2026-12-15T23:04:58.2Z", (T, F, F, T, T, F))
A.append(run("R107: frozen heartbeat before this run's startup", sample(rec(), fzearly, dict(fzearly), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
S1late = L1 + stop("r1", "18:59:00")
fz2 = hb("r1", "2026-12-16T00:39:58.1Z", "2026-12-16T00:39:58.2Z", (T, F, F, T, T, F))
A.append(run("R107: stop line later than the box samples", sample(rec(), fz2, dict(fz2), S1late, n1="2026-12-16T00:40:20.0Z", n2="2026-12-16T00:40:27.5Z"), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
A.append(run("R107: clean stop with changed daily profit", sample(rec(dp="5.00"), fz, dict(fz), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
S1res = L1 + trade("r1")[:2] + stop("r1", "18:35:00")
fz3 = hb("r1", "2026-12-16T00:34:58.1Z", "2026-12-16T00:34:58.2Z", (T, F, F, T, T, F))
A.append(run("R107: clean stop with a reservation and submission in its history", sample(rec(), fz3, dict(fz3), S1res, n1="2026-12-16T00:40:20.0Z"), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
Lcar = pre("r4", ts="19:00:00", rr="True", carried=SIG + " 2026-12-15") + stop("r4", "19:10:00", rr="True", sig=SIG)
fz4 = hb("r4", "2026-12-16T01:09:58.1Z", "2026-12-16T01:09:58.2Z", (T, T, F, T, T, T))
A.append(run("R107: marked stop carrying a marker from another date", sample(rec("RECOVERY", "1", SIG, DAY), fz4, dict(fz4), Lcar, n1="2026-12-16T01:12:00.0Z", n2="2026-12-16T01:12:07.2Z"), ["stopped", "--run", "r4", "--expect-recovery", "True", "--route", "emergency"], "UNRESOLVED"))
bad_date = rec(); bad_date["lastEod"] = "2026-12-15"
A.append(run("R107: proven stop with a wrong record date = exit 3", sample(bad_date, fz, dict(fz), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
A.append(run("R107: handoff on another account's switch (raw)", sample(rec(), *hh, R3 + man, manual=1, other_manual=True), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z"], "FAIL"))
A.append(run("R107: a fault line dropped from the delivered log", sample(rec("RECOVERY", "1", SIG, DAY), *hc, C + ["2026-12-15 18:35:00.000 additional safety fault: something"], drop="additional safety fault"), ["cal_done", "--run", "r3"], "FAIL"))
SMf = C + ["2026-12-15 18:45:00.000 additional safety fault: late"] + stop("r3", "18:50:00", rr="True", sig=SIG)
A.append(run("R107: fault after cal_done, then a marked stop", sample(rec("RECOVERY", "1", SIG, DAY), fm, dict(fm), SMf, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z"), ["stopped", "--run", "r3", "--expect-recovery", "True", "--route", "r3"], "UNRESOLVED"))
fmi = hb("r3", "2026-12-16T00:49:58.1Z", "2026-12-16T00:49:58.2Z", (F, T, F, T, T, T))
A.append(run("R107: marked stop with an incomplete frozen heartbeat", sample(rec("RECOVERY", "1", SIG, DAY), fmi, dict(fmi), SM, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z"), ["stopped", "--run", "r3", "--expect-recovery", "True", "--route", "r3"], "UNRESOLVED"))
# ---- R109 2.5 / 2.6 cases ----
safety = ["2026-12-15 18:39:00.000 HOLD: watchdog dispatch: boom (no new entries until restart)"]
man_after = [man[0].replace("HOLD: manual recovery", "additional safety fault: manual recovery").replace(" (no new entries until restart)", ""), man[1]]
A.append(run("R109: safety HOLD, then manual recovery, unmarked ack", sample(rec(), *hh, R3 + safety + man_after, manual=1), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z"], "FAIL"))
R3h = R3 + safety + man_after + stop("r3", "18:45:00")
fzh = hb("r3", "2026-12-16T00:44:58.1Z", "2026-12-16T00:44:58.2Z", (T, T, T, T, T, F))
A.append(run("R109: stopped with the safety HOLD retained", sample(rec(), fzh, dict(fzh), R3h, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=1), ["stopped", "--run", "r3", "--expect-recovery", "False", "--route", "r1"], "UNRESOLVED"))
R3m = R3 + man + stop("r3", "18:45:00")
A.append(run("clean stop after a handoff (manual HOLD alone) ok", sample(rec(), fzh, dict(fzh), R3m, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=1), ["stopped", "--run", "r3", "--expect-recovery", "False", "--route", "r1", "--drill", "18:30"], "PASS"))
A.append(run("R114 F4: drill-scheduled run handoff without --drill", sample(rec(), *hh, R3 + man, manual=1), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z"], "FAIL"))
A.append(run("R114 F4: drill-scheduled run handoff with another --drill time", sample(rec(), *hh, R3 + man, manual=1), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z", "--drill", "18:45"], "FAIL"))
fzx = hb("r3", "2026-12-16T00:44:58.1Z", "2026-12-16T00:44:58.2Z", (T, F, T, T, T, F))
A.append(run("R109: frozen manualHold=True, held=False", sample(rec(), fzx, dict(fzx), R3m, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=1), ["stopped", "--run", "r3", "--expect-recovery", "False", "--route", "r1"], "UNRESOLVED"))
fmh = hb("r3", "2026-12-16T00:49:58.1Z", "2026-12-16T00:49:58.2Z", (T, F, F, T, T, T))
A.append(run("R109: commission-HOLD calibration stopped with held=False", sample(rec("RECOVERY", "1", SIG, DAY), fmh, dict(fmh), SM, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z"), ["stopped", "--run", "r3", "--expect-recovery", "True", "--route", "r3"], "UNRESOLVED"))
bad_floor = rec(); bad_floor["floor"] = "-1500"
A.append(run("R109: proven stop with a changed record floor = exit 3", sample(bad_floor, fz, dict(fz), S1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
R4 = R3h + pre("r4", ts="19:00:00")
h4 = (hb("r4", "2026-12-16T01:40:15.1Z", "2026-12-16T01:40:15.2Z", (T, F, F, T, T, F)), hb("r4", "2026-12-16T01:40:25.1Z", "2026-12-16T01:40:25.2Z", (T, F, F, T, T, F)))
A.append(run("R109: clean restart after a run with a safety HOLD", sample(rec(), *h4, R4, n1="2026-12-16T01:40:20.0Z", n2="2026-12-16T01:40:27.5Z"), ["clean_restart", "--run", "r4", "--prev-run", "r3", "--prev-route", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
def with_since(t): return t.replace("log.since=\n", "log.since=2026-12-15 17:00\n")
A.append(run("R109: SINCE used (not a full-log read)", with_since(sample(rec(), *h, L1)), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
hearly = (hb("r1", "2026-12-15T23:04:15.1Z", "2026-12-15T23:04:15.2Z", (T, F, F, T, T, F)), hb("r1", "2026-12-15T23:04:25.1Z", "2026-12-15T23:04:25.2Z", (T, F, F, T, T, F)))
A.append(run("R109: active samples from before this run's watchdog start", sample(rec(), *hearly, L1, n1="2026-12-15T23:04:20.0Z", n2="2026-12-15T23:04:27.5Z"), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
# ---- R110 2.4 / 2.5 / 2.9 cases ----
R2man = L1 + man[:1] + [man[1].replace("run=r3", "run=r1")] + stop("r1", "18:45:00")
fzr2 = hb("r1", "2026-12-16T00:44:58.1Z", "2026-12-16T00:44:58.2Z", (T, T, T, T, T, F))
A.append(run("R110: r2 run with an unexpected handoff", sample(rec(), fzr2, dict(fzr2), R2man, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=1), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
fzpre = hb("r3", "2026-12-16T00:30:58.1Z", "2026-12-16T00:30:58.2Z", (T, T, T, T, T, F))
A.append(run("R110: r1 frozen audit before its handoff", sample(rec(), fzpre, dict(fzpre), R3m, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=1), ["stopped", "--run", "r3", "--expect-recovery", "False", "--route", "r1"], "UNRESOLVED"))
A.append(run("R110: r1 with the switch already absent", sample(rec(), fzh, dict(fzh), R3m, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=0), ["stopped", "--run", "r3", "--expect-recovery", "False", "--route", "r1"], "UNRESOLVED"))
SMman = C + man + stop("r3", "18:50:00", rr="True", sig=SIG)
fmm = hb("r3", "2026-12-16T00:49:58.1Z", "2026-12-16T00:49:58.2Z", (T, T, T, T, T, T))
A.append(run("R110: r3 commission HOLD then MANUAL ON", sample(rec("RECOVERY", "1", SIG, DAY), fmm, dict(fmm), SMman, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=1), ["stopped", "--run", "r3", "--expect-recovery", "True", "--route", "r3"], "UNRESOLVED"))
R4s = L1 + trade("r1")[:2] + stop("r1", "18:35:00") + pre("r4", ts="19:00:00")
A.append(run("R110: clean restart after a predecessor with a submission", sample(rec(), *h4, R4s, n1="2026-12-16T01:40:20.0Z", n2="2026-12-16T01:40:27.5Z"), ["clean_restart", "--run", "r4", "--prev-run", "r1", "--prev-route", "r2", "--mvid", G, "--build", "v29"], "FAIL"))
A.append(run("R110: proven stop with a malformed record line", sample(rec(), fz, dict(fz), S1).replace("rec.floor=-2000\n", "rec.floor=-2000\nrec.garbage\n"), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
A.append(run("R110: proven stop with a duplicate record key = exit 3", sample(rec(), fz, dict(fz), S1).replace("rec.floor=-2000\n", "rec.floor=-2000\nrec.floor=-2000\n"), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
A.append(run("R110: a MANUAL ON line with id.manualOn=0/0", sample(rec(), *hh, R3 + man, manual=1).replace("id.manualOn=1/1", "id.manualOn=0/0"), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z"], "FAIL"))
A.append(run("R110: a startup line with id.startup=0/0", sample(rec(), *h, L1).replace("id.startup=1/1", "id.startup=0/0"), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
A.append(run("R110: a late fault after the stop line", sample(rec(), fz, dict(fz), S1 + ["2026-12-15 17:20:01.000 additional safety fault: late"]), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
A.append(run("R110: stopped without --route", sample(rec(), fz, dict(fz), S1), ["stopped", "--run", "r1", "--expect-recovery", "False"], "FAIL"))
# ---- R112 F1-F5 cases ----
two_sp = L1[:3] + [L1[3].replace(" startup DEMO", "  startup DEMO")] + L1[4:]
A.append(run("R112 F1: startup line with two spaces (escapes the identity count)", sample(rec(), *h, two_sp).replace("id.startup=1/1", "id.startup=0/0"), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
blank = sample(rec(), *h, L1).replace("recmeta.lines=17", "recmeta.lines=18").replace("rec.floor=-2000\n", "rec.floor=-2000\nrec.\n")
A.append(run("R112 F2: record with an interior blank line", blank, ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
dupacc = sample(rec(), fz, dict(fz), S1).replace("recmeta.accountLines=1\nrecmeta.accountMatchesStem=True\n", "recmeta.accountLines=2\nrecmeta.accountMatchesStem=False\nrecmeta.accountMatchesStem=True\n")
A.append(run("R112 F2: conflicting account lines (False then True) = exit 1", dupacc, ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
moff = ["2026-12-15 18:42:00.000 MANUAL OFF UTC 2026-12-16T00:42:00.0000000Z C:\\x\\DEMO.manual, run=r3, HOLD, no authored orders until reconciliation and restart"]
R3off = R3 + man + moff + stop("r3", "18:45:00")
A.append(run("R112 F3: r1 with a MANUAL OFF before the stop", sample(rec(), fzh, dict(fzh), R3off, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=1), ["stopped", "--run", "r3", "--expect-recovery", "False", "--route", "r1"], "UNRESOLVED"))
fzjust = hb("r3", "2026-12-16T00:40:12.9Z", "2026-12-16T00:40:13.0Z", (T, T, T, T, T, F))
A.append(run("R112 F3: r1 frozen audit 1 s before the embedded handoff time", sample(rec(), fzjust, dict(fzjust), R3m, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z", manual=1), ["stopped", "--run", "r3", "--expect-recovery", "False", "--route", "r1"], "UNRESOLVED"))
R2r1 = L1 + [man[1].replace("run=r3", "run=r0")] + stop("r1", "18:45:00")
# R115 F6 (15:3x): another run's manual line inside this run's interval is now a core failure (exit 1), no longer exit 3; both go to A-abort
A.append(run("R112 F3: r2 interval holding a MANUAL ON of another run", sample(rec(), fzr2, dict(fzr2), R2r1, n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z"), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "FAIL"))
A.append(run("R112 F3: files.manual=0 with stem.manual=True", sample(rec(), *h, L1).replace("stem.manual=False", "stem.manual=True"), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
R2b2 = L1 + stop("r1", "17:20:00") + pre("r2", ts="17:30:00")
A.append(run("R112 F3: A11 with --prev-route r1 but no handoff in R1", sample(rec(), *h2, R2b2), ["clean_restart", "--run", "r2", "--prev-run", "r1", "--prev-route", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
R1h = L1 + man[:1] + [man[1].replace("run=r3", "run=r1")] * 2 + stop("r1", "17:20:00") + pre("r2", ts="17:30:00")
A.append(run("R112 F3: A11 predecessor with duplicate MANUAL ON", sample(rec(), *h2, R1h), ["clean_restart", "--run", "r2", "--prev-run", "r1", "--prev-route", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
R1ok = L1 + man[:1] + [man[1].replace("run=r3", "run=r1")] + stop("r1", "17:20:00") + pre("r2", ts="17:30:00")
A.append(run("A11 after a proper r1 handoff (ok)", sample(rec(), *h2, R1ok), ["clean_restart", "--run", "r2", "--prev-run", "r1", "--prev-route", "r1", "--mvid", G, "--build", "v29"], "PASS"))
A.append(run("R112 F4: reservation + submission in a clean startup", sample(rec(), *h, L1 + trade("r1")[:2]), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
A.append(run("R112 F4: submission (no reservation) during an unmarked handoff", sample(rec(), *hh, R3 + trade("r3")[1:2] + man, manual=1), ["handoff_ack", "--run", "r3", "--request-utc", "2026-12-16T00:40:13Z"], "FAIL"))
A.append(run("R112 F4: drill authorisation after the startup line", sample(rec(), *h, L1 + ["2026-12-15 17:06:00.000 Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True"]), ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"], "FAIL"))
xl = ["2026-12-15 17:10:00.000 execution 747786120101_1 order 747786120101 X Buy qty 1 price 25900.25 signal  at 2026-12-15T17:10:00.0000000 commission 0"]
A.append(run("R112 F4: an execution observation during R2", sample(rec(), fz, dict(fz), L1 + xl + stop("r1", "17:20:00")), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r2"], "UNRESOLVED"))
R2late = L1 + stop("r1", "17:20:00") + xl[:1] + pre("r2", ts="17:30:00")
A.append(run("R112 F5: an execution line between R1's stop and R2's preamble", sample(rec(), *h2, R2late), ["clean_restart", "--run", "r2", "--prev-run", "r1", "--prev-route", "r2", "--mvid", G, "--build", "v29"], "FAIL"))
exec(open("/tmp/claude-1000/s/871084502059/scratchpad/se113/new_cases.py").read())
print("cases %d, as intended %d" % (len(A), sum(A)))
