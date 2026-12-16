# ---- R113 F1-F5 cases: tonight's flat sequence A4, A7, A8, A11, A12 and their adverse variants (exec'd inside gen.py) ----
manR1 = [man[0], man[1].replace("run=r3", "run=r1")]                      # HOLD + MANUAL ON for r1 at 18:40:14 CT (00:40:14Z)
hh1 = live("r1", (T, T, T, T, T, F), (T, T, T, T, T, F))                  # A7 samples 00:40:15-00:40:25.2Z
REQ = "2026-12-16T00:40:13Z"; A7AUD = "2026-12-16T00:40:25.2Z"
A7 = L1 + manR1
A8 = L1 + manR1 + stop("r1", "18:45:00")
fz1 = hb("r1", "2026-12-16T00:44:58.1Z", "2026-12-16T00:44:58.2Z", (T, T, T, T, T, F))
N8 = dict(n1="2026-12-16T00:52:00.0Z", n2="2026-12-16T00:52:07.2Z")
A11 = A8 + pre("r2", ts="18:50:00")
h11 = (hb("r2", "2026-12-16T00:55:15.1Z", "2026-12-16T00:55:15.2Z", (T, F, F, T, T, F)), hb("r2", "2026-12-16T00:55:25.1Z", "2026-12-16T00:55:25.2Z", (T, F, F, T, T, F)))
N11 = dict(n1="2026-12-16T00:55:20.0Z", n2="2026-12-16T00:55:27.5Z")
A11AUD = "2026-12-16T00:55:25.2Z"
A12 = A11 + stop("r2", "19:00:00")
fz12 = hb("r2", "2026-12-16T00:59:58.1Z", "2026-12-16T00:59:58.2Z", (T, F, F, T, T, F))
N12 = dict(n1="2026-12-16T01:02:00.0Z", n2="2026-12-16T01:02:07.2Z")
a4 = ["flat_start", "--run", "r1", "--mvid", G, "--build", "v29"]
a7 = ["handoff_ack", "--run", "r1", "--request-utc", REQ]
a8 = ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "r1", "--min-audit", A7AUD]
a11 = ["clean_restart", "--run", "r2", "--prev-run", "r1", "--prev-route", "r1", "--mvid", G, "--build", "v29"]
a12 = ["stopped", "--run", "r2", "--expect-recovery", "False", "--route", "r2", "--min-audit", A11AUD]
s4 = lambda L, **k: sample(rec(), *h, L, **k)
s7 = lambda L, **k: sample(rec(), *hh1, L, manual=1, **k)
s8 = lambda L, **k: sample(rec(), fz1, dict(fz1), L, manual=1, **dict(N8, **k))
s11 = lambda L, **k: sample(rec(), *h11, L, **dict(N11, **k))
s12 = lambda L, **k: sample(rec(), fz12, dict(fz12), L, **dict(N12, **k))
A.append(run("R113 seq A4 flat_start ok", s4(L1), a4, "PASS"))
A.append(run("R113 seq A7 handoff_ack ok", s7(A7), a7, "PASS"))
A.append(run("R113 seq A8 stopped r1 ok", s8(A8), a8, "PASS"))
A.append(run("R113 seq A11 clean_restart after r1 ok", s11(A11), a11, "PASS"))
A.append(run("R113 seq A12 stopped r2 ok", s12(A12), a12, "PASS"))
# printed hand-over values
A.append(("accepted audit (the next stop's --min-audit): " + A7AUD) in OUT["R113 seq A7 handoff_ack ok"]); print(("ok   " if A[-1] else "BAD  ") + "R113 A7 prints its accepted audit for A8")
A.append(("A10 release argument (log lines:digest): %d:%s" % (len(A8), "5e" * 32)) in OUT["R113 seq A8 stopped r1 ok"]); print(("ok   " if A[-1] else "BAD  ") + "R113 A8 prints the release argument lines:digest")
# F1: candidates independent of spacing and account text
ins_after_wd = lambda L, x: L + [x]
A.append(run("R113 F1: a second 'startup  DEMO' (two spaces) after A4's run", s4(L1 + ["2026-12-15 17:06:00.000 startup  DEMO MNQ 03-27, run=r9, stateOk=True, orders and prices connected=True, flat=True, recovery required=False "]), a4, "FAIL"))
A.append(run("R113 F1: 'Simulation  drills' (two spaces) in A4's preamble", s4(["2026-12-15 17:05:00.050 Simulation  drills enabled on DEMO at 18:30 Chicago, DrillOnly=True"] + L1), a4, "FAIL"))
A.append(run("R113 F1: a startup line naming another account (only startup)", s4([l.replace("startup DEMO MNQ", "startup Sim101 MNQ") for l in L1]), a4, "FAIL"))
A.append(run("R113 F1: a truncated stop prefix inside R1 before its stop (A8)", s8(L1 + manR1 + ["2026-12-15 18:44:00.000 watchdog stopped, "] + stop("r1", "18:45:00")), a8, "FAIL"))
A.append(run("R113 F1: another run's watchdog start inside A4's run", s4(L1 + ["2026-12-15 17:06:00.000 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9"]), a4, "FAIL"))
A.append(run("R113 F1: a 'MANUAL  ON' (two spaces) line at A7", s7(L1 + [manR1[0], manR1[1].replace("MANUAL ON", "MANUAL  ON")]), a7, "FAIL"))
# F2: identity only from recmeta
lit = s4(L1).replace("recmeta.lines=17", "recmeta.lines=18").replace("rec.floor=-2000\n", "rec.floor=-2000\nrec.accountMatchesStem=True\n")
A.append(run("R113 F2: a literal accountMatchesStem=True record line", lit, a4, "FAIL"))
noacc = s4(L1).replace("recmeta.lines=17", "recmeta.lines=16").replace("recmeta.accountLines=1\nrecmeta.accountMatchesStem=True\n", "recmeta.accountLines=0\n")
A.append(run("R113 F2: no account line in the record", noacc, a4, "FAIL"))
A.append(run("R113 F2: account line of another stem", s4(L1).replace("recmeta.accountMatchesStem=True", "recmeta.accountMatchesStem=False"), a4, "FAIL"))
# F3: route history at the active stages, minimum audit at the stops
moff1 = [moff[0].replace("run=r3", "run=r1")]
A.append(run("R113 F3: A7 with ON, OFF, ON for this run", s7(L1 + manR1 + moff1 + [manR1[1].replace("18:40:14.000", "18:40:14.500")]), a7, "FAIL"))
A.append(run("R113 F3: A7 with an OFF only (no ON)", s7(L1 + [manR1[0]] + moff1), a7, "FAIL"))
A.append(run("R113 F3: A11 with an R2 MANUAL OFF", s11(A11 + ["2026-12-15 18:51:00.000 MANUAL OFF UTC 2026-12-16T00:51:00.0000000Z C:\\x\\DEMO.manual, run=r2, HOLD, no authored orders until reconciliation and restart"]), a11, "FAIL"))
A.append(run("R113 F3: A4 with a MANUAL ON in R1 (flat start)", s4(L1 + manR1), a4, "FAIL"))
A.append(run("R113 F3: A8 frozen audit older than A7's accepted audit", s8(A8), a8[:-1] + ["2026-12-16T00:44:59.0Z"], "FAIL"))
NOMIN["R113 F3: A8 without --min-audit"] = True
A.append(run("R113 F3: A8 without --min-audit", s8(A8), a8[:-2], "FAIL"))
NOMIN["R113 F3: A12 without --min-audit"] = True
A.append(run("R113 F3: A12 without --min-audit", s12(A12), a12[:-2], "FAIL"))
# F4: order and exit-request forms (and the other entry/booking forms) in all five flat stages
ORD = "2026-12-15 %s order 747786120101 Entry (FPL1_" + "ab" * 16 + ") Submitted Buy qty 1 filled 0 stop 0 limit 0 error NoError  OCO  at 2026-12-16T00:10:00.0000000Z"
EXW = "2026-12-15 %s exit wanted: session close"
for tag, x in (("order", ORD), ("exit wanted", EXW)):
    A.append(run("R113 F4: '%s' line in A4" % tag, s4(L1 + [x % "17:10:00.000"]), a4, "FAIL"))
    A.append(run("R113 F4: '%s' line in A7" % tag, s7(L1 + [x % "17:10:00.000"] + manR1), a7, "FAIL"))
    A.append(run("R113 F4: '%s' line in A8" % tag, s8(L1 + [x % "17:10:00.000"] + manR1 + stop("r1", "18:45:00")), a8, "UNRESOLVED"))
    A.append(run("R113 F4: '%s' line in A11 (R2's run)" % tag, s11(A11 + [x % "18:52:00.000"]), a11, "FAIL"))
    A.append(run("R113 F4: '%s' line in A11 (R1's interval)" % tag, s11(L1 + [x % "17:10:00.000"] + manR1 + stop("r1", "18:45:00") + pre("r2", ts="18:50:00")), a11, "FAIL"))
    A.append(run("R113 F4: '%s' line in A12" % tag, s12(A11 + [x % "18:52:00.000"] + stop("r2", "19:00:00")), a12, "UNRESOLVED"))
for form in ("no entry: CT 2026-12-15T17:10:00, bar 2026-12-15T17:09:00, age 1.00s, session end 2026-12-16T16:00:00, cutoff 2026-12-16T15:30:00, date 2026-12-16, reconciled 2026-12-16",
             "drill skipped, insufficient room or funded daily cap", "retired FPL1_" + "ab" * 16 + ", flat and cleaned up, recovery marker cleared, status trading",
             "entry skipped: account, time or yardstick unavailable", "cash confirmed 50565.08, real profit 0.00, model 0.00, sizing 2000.00"):
    A.append(run("R113 F4: '%s' in A4" % form[:22], s4(L1 + ["2026-12-15 17:10:00.000 " + form]), a4, "FAIL"))
A.append(run("R113 F4 control: 'signal skipped' (not trading evidence) in A4", s4(L1 + ["2026-12-15 17:10:00.000 signal skipped, reserved or unreconciled date, status trading"]), a4, "PASS"))
# F5: preamble boundary from the verified predecessor stop; first run of the log; the log digest
XL = "2026-12-15 18:46:00.000 execution 747786120101_1 order 747786120101 X Buy qty 1 price 25900.25 signal  at 2026-12-16T00:46:00.0000000Z commission 0"
A.append(run("R113 F5: truncated stop prefix hides an execution before R2's preamble", s11(A8 + [XL, "2026-12-15 18:47:00.000 watchdog stopped, "] + pre("r2", ts="18:50:00")), a11, "FAIL"))
A.append(run("R113 F5: execution between R1's stop and R2's preamble", s11(A8 + [XL] + pre("r2", ts="18:50:00")), a11, "FAIL"))
A.append(run("R113 F5: A4 that is not the first run of the log", sample(rec(), *h2, R2), ["flat_start", "--run", "r2", "--mvid", G, "--build", "v29"], "FAIL"))
A.append(run("R113 F5: log digest missing", s4(L1).replace("log.sha256=" + "5e" * 32 + "\n", ""), a4, "FAIL"))
A.append(run("R113 F5: log digest malformed", s4(L1).replace("log.sha256=" + "5e" * 32, "log.sha256=" + "5e" * 31 + "5"), a4, "FAIL"))
A.append(run("R113 F5: two stop lines of R1 before R2", s11(A8 + stop("r1", "18:46:00") + pre("r2", ts="18:50:00")), a11, "FAIL"))
# ---- R114 F1 / F4 cases ----
A.append(run("R114 F1: A7 with a truncated MANUAL ON (ends after 'HOLD, ')", s7(L1 + [manR1[0], manR1[1].split("HOLD, ")[0] + "HOLD, "]), a7, "FAIL"))
A.append(run("R114 F1: A8 with a truncated startup line", s8([l if " startup DEMO " not in l else l.split("orders and prices")[0] for l in L1] + manR1 + stop("r1", "18:45:00")), a8, "FAIL"))
A.append(run("R114 F1: A4 with 'watchdogstopped'", s4(L1 + ["2026-12-15 17:06:00.000 watchdogstopped, recovery required=False , stateOk=True, validated=True, run=r1"]), a4, "FAIL"))
A.append(run("R114 F1: A4 with a second 'startupDEMO' line", s4(L1 + ["2026-12-15 17:06:00.000 startupDEMO MNQ 03-27, run=r9, stateOk=True, orders and prices connected=True, flat=True, recovery required=False "]), a4, "FAIL"))
A.append(run("R114 F1: A4 with a startup glued to its time stamp", s4(L1 + ["2026-12-15 17:06:00.000startup DEMO MNQ 03-27, run=r9, stateOk=True, orders and prices connected=True, flat=True, recovery required=False "]), a4, "FAIL"))
A.append(run("R114 F1: A12 with 'watchdogstarted' of another run", s12(A11 + ["2026-12-15 18:55:00.000 watchdogstarted, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9"] + stop("r2", "19:00:00")), a12, "FAIL"))
for form in ("retaining account evidence FPX1_x order 747786120101", "account obstacle: unresolved order 747786120101 Entry Working MNQ 03-27",
             "stop coverage 1/1, targets 1, protected", "cash observed 50565.08, update 50565.08 sequence 3, pre-trade sequence 2"):
    k = form[:18]
    A.append(run("R114 F4: '%s' in A4" % k, s4(L1 + ["2026-12-15 17:10:00.000 " + form]), a4, "FAIL"))
    A.append(run("R114 F4: '%s' in A7" % k, s7(L1 + ["2026-12-15 17:10:00.000 " + form] + manR1), a7, "FAIL"))
    A.append(run("R114 F4: '%s' in A8" % k, s8(L1 + ["2026-12-15 17:10:00.000 " + form] + manR1 + stop("r1", "18:45:00")), a8, "UNRESOLVED"))
    A.append(run("R114 F4: '%s' in A11" % k, s11(A11 + ["2026-12-15 18:52:00.000 " + form]), a11, "FAIL"))
    A.append(run("R114 F4: '%s' in A12" % k, s12(A11 + ["2026-12-15 18:52:00.000 " + form] + stop("r2", "19:00:00")), a12, "UNRESOLVED"))
A.append(run("R114 F4 control: 'USD CashValue' line in A4 (no trade needed)", s4(L1 + ["2026-12-15 17:10:00.000 USD CashValue #1 50565.08 UTC 2026-12-15T23:10:00.0000000Z"]), a4, "PASS"))
DRL = "2026-12-15 %s Simulation drills enabled on DEMO at 18:30 Chicago, DrillOnly=True"
A.append(run("R114 F4: drill line in R1's preamble at A7", s7([DRL % "17:05:00.050"] + A7), a7, "FAIL"))
A.append(run("R114 F4: drill line in R1's preamble at A8", s8([DRL % "17:05:00.050"] + A8), a8, "UNRESOLVED"))
A.append(run("R114 F4: drill line in R1's preamble at A11", s11([DRL % "17:05:00.050"] + A11), a11, "FAIL"))
A.append(run("R114 F4: drill line in R2's preamble at A12", s12(A8 + [DRL % "18:50:00.050"] + pre("r2", ts="18:50:00") + stop("r2", "19:00:00")), a12, "UNRESOLVED"))
# ---- R115 F1 / F4 / F6 cases ----
nodate = [l.replace("recovery required=False ", "recovery required=True FPL1_" + "ab" * 16) if " startup DEMO " in l else l for l in L1]
A.append(run("R115 F1: A8 startup 'recovery required=True <signal>' without its date", s8(nodate + manR1 + stop("r1", "18:45:00")), a8, "FAIL"))
A.append(run("R115 F1: A8 with a cut-off 'watchdog stoppe' line", s8(L1 + manR1 + ["2026-12-15 18:44:59.000 watchdog stoppe"] + stop("r1", "18:45:00")), a8, "FAIL"))
for frag in ("watchdog", "MANUAL", "Simulation dri", "startu", "watchdog st"):
    A.append(run("R115 F1: A4 with a line cut to '%s'" % frag, s4(L1 + ["2026-12-15 17:06:00.000 " + frag]), a4, "FAIL"))
A.append(run("R115 F1 control: HOLD text naming the watchdog is not an event line (A7 still FAIL by HOLD rule)", s7(L1 + ["2026-12-15 18:39:00.000 HOLD: watchdog dispatch: boom (no new entries until restart)"] + manR1), a7, "FAIL"))
A.append(run("R115 F1 control: refused fresh manual startup text is not a startup line", s4(L1 + ["2026-12-15 17:06:00.000 waiting for account cash"]), a4, "PASS"))
EXP1 = "signed strategy 1, PositionAccount 1, account row 1, ledger 1, other exposure False: agree"
A.append(run("R115 F4: non-zero exposure line in A4", s4(L1 + ["2026-12-15 17:10:00.000 " + EXP1]), a4, "FAIL"))
A.append(run("R115 F4: non-zero exposure line in A7", s7(L1 + ["2026-12-15 17:10:00.000 " + EXP1] + manR1), a7, "FAIL"))
A.append(run("R115 F4: non-zero exposure line in A8", s8(L1 + ["2026-12-15 17:10:00.000 " + EXP1] + manR1 + stop("r1", "18:45:00")), a8, "UNRESOLVED"))
A.append(run("R115 F4: non-zero exposure line in A11", s11(A11 + ["2026-12-15 18:52:00.000 " + EXP1]), a11, "FAIL"))
A.append(run("R115 F4: non-zero exposure line in A12", s12(A11 + ["2026-12-15 18:52:00.000 " + EXP1] + stop("r2", "19:00:00")), a12, "UNRESOLVED"))
A.append(run("R115 F4: zero exposure with a discrepancy in A4", s4(L1 + ["2026-12-15 17:10:00.000 signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure True: discrepancy"]), a4, "FAIL"))
A.append(run("R115 F4 control: the all-zero agreeing exposure line in A4", s4(L1 + ["2026-12-15 17:10:00.000 signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree"]), a4, "PASS"))
MOFF2 = "2026-12-15 18:42:00.000 MANUAL OFF UTC 2026-12-16T00:42:00.0000000Z C:\\x\\DEMO.manual, run=r2, HOLD, no authored orders until reconciliation and restart"
A.append(run("R115 F6: an R2 MANUAL OFF inside R1's interval at A8", s8(L1 + manR1 + [MOFF2] + stop("r1", "18:45:00")), a8, "FAIL"))
A.append(run("R115 F6: an R2 MANUAL OFF inside R1's interval, emergency route", s8(L1 + manR1 + [MOFF2] + stop("r1", "18:45:00")), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "emergency"], "FAIL"))
# ---- R116 F1 / F4 / F6 cases ----
for frag in ("sta", "wat", "MAN", "S", "w"):
    A.append(run("R116 F1: cut-off '%s' in A4" % frag, s4(L1 + ["2026-12-15 17:06:00.000 " + frag]), a4, "FAIL"))
    A.append(run("R116 F1: cut-off '%s' in A8" % frag, s8(L1 + manR1 + ["2026-12-15 18:44:00.000 " + frag] + stop("r1", "18:45:00")), a8, "FAIL"))
A.append(run("R116 F1: cut-off 'wat' in A7", s7(L1 + ["2026-12-15 17:06:00.000 wat"] + manR1), a7, "FAIL"))
A.append(run("R116 F1: cut-off 'MAN' in A11", s11(A11 + ["2026-12-15 18:52:00.000 MAN"]), a11, "FAIL"))
A.append(run("R116 F1: cut-off 'sta' in A12", s12(A11 + ["2026-12-15 18:52:00.000 sta"] + stop("r2", "19:00:00")), a12, "FAIL"))
A.append(run("R116 F1: time-stamp-only line in A4", s4(L1 + ["2026-12-15 17:06:00.000 "]), a4, "FAIL"))
A.append(run("R116 F1: A8 startup 'recovery required=False <date>'", s8([l.replace("recovery required=False ", "recovery required=False 2026-12-16") if " startup DEMO " in l else l for l in L1] + manR1 + stop("r1", "18:45:00")), a8, "FAIL"))
A.append(run("R116 F1: A8 stop line without the signal separator", s8(L1 + manR1 + [stop("r1", "18:45:00")[0].replace("recovery required=False , stateOk", "recovery required=False, stateOk")]), a8, "FAIL"))
A.append(run("R116 F1: A4 run id not in v31 form", s4(L1).replace("run=r1", "run=R1-not-hex"), ["flat_start", "--run", "R1-not-hex", "--mvid", G, "--build", "v29"], "FAIL"))
SP1 = "signed stra tegy 1, PositionAccount 1, account row 1, ledger 1, other exposure False: agree"
A.append(run("R116 F4: spaced non-zero exposure in A4", s4(L1 + ["2026-12-15 17:10:00.000 " + SP1]), a4, "FAIL"))
A.append(run("R116 F4: spaced non-zero exposure in A7", s7(L1 + ["2026-12-15 17:10:00.000 " + SP1] + manR1), a7, "FAIL"))
A.append(run("R116 F4: spaced non-zero exposure in A8", s8(L1 + ["2026-12-15 17:10:00.000 " + SP1] + manR1 + stop("r1", "18:45:00")), a8, "UNRESOLVED"))
A.append(run("R116 F4: spaced non-zero exposure in A11", s11(A11 + ["2026-12-15 18:52:00.000 " + SP1]), a11, "FAIL"))
A.append(run("R116 F4: spaced non-zero exposure in A12", s12(A11 + ["2026-12-15 18:52:00.000 " + SP1] + stop("r2", "19:00:00")), a12, "UNRESOLVED"))
A.append(run("R116 F4: the zero exposure line with a trailing space in A4", s4(L1 + ["2026-12-15 17:10:00.000 signed strategy 0, PositionAccount 0, account row 0, ledger 0, other exposure False: agree "]), a4, "FAIL"))
A.append(run("R116 F4: spaced 'or der' line in A4", s4(L1 + ["2026-12-15 17:10:00.000 or der 747786120101 Entry Submitted"]), a4, "FAIL"))
MOFF9 = "2026-12-15 17:04:00.000 MANUAL OFF UTC 2026-12-15T23:04:00.0000000Z C:\\x\\DEMO.manual, run=r9, HOLD, no authored orders until reconciliation and restart"
A.append(run("R116 F6: another run's MANUAL OFF right before R1's startup, A7", s7([MOFF9] + A7), a7, "FAIL"))
A.append(run("R116 F6: same, A8", s8([MOFF9] + A8), a8, "FAIL"))
A.append(run("R116 F6: same, emergency route", s8([MOFF9] + A8), ["stopped", "--run", "r1", "--expect-recovery", "False", "--route", "emergency"], "FAIL"))
A.append(run("R116 F6: another run's MANUAL OFF right before R2's startup, A12", s12(A8 + [MOFF9.replace("17:04:00.000", "18:49:00.000")] + pre("r2", ts="18:50:00") + stop("r2", "19:00:00")), a12, "FAIL"))
# ---- R117 F1 / F4 cases ----
WS9 = "2026-12-15 17:06:00.000 watch dog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9"
A.append(run("R117 F1: 'watch dog started' of another run in A4", s4(L1 + [WS9]), a4, "FAIL"))
A.append(run("R117 F1: 'watch dog started' of another run in A8", s8(L1 + [WS9] + manR1 + stop("r1", "18:45:00")), a8, "FAIL"))
A.append(run("R117 F1: 'Watchdog Stopped' (case) in A4", s4(L1 + ["2026-12-15 17:06:00.000 Watchdog Stopped, recovery required=False , stateOk=True, validated=True, run=r1"]), a4, "FAIL"))
JOIN = L1[5] + "2026-12-15 17:05:00.600 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9"
A.append(run("R117 F1: two watchdog starts joined without a line break (A4)", s4(L1[:5] + [JOIN]), a4, "FAIL"))
A.append(run("R117 F1: same, A12", s12(A11[:-1] + [A11[-1] + "2026-12-15 18:50:00.600 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9"] + stop("r2", "19:00:00")), a12, "FAIL"))
A.append(run("R117 F4: execution line with a space before its time stamp (A4)", s4(L1 + [" 2026-12-15 17:10:00.000 execution 747786120101_1 order 747786120101 X Buy qty 1 price 25900.25 signal  at 2026-12-16T00:10:00.0000000Z commission 0"]), a4, "FAIL"))
A.append(run("R117 F4: same, A8", s8(L1 + [" 2026-12-15 17:10:00.000 execution 747786120101_1 order 747786120101"] + manR1 + stop("r1", "18:45:00")), a8, "FAIL"))
A.append(run("R117 F4: 'Execution' capitalised in A4", s4(L1 + ["2026-12-15 17:10:00.000 Execution 747786120101_1 order 747786120101"]), a4, "FAIL"))
A.append(run("R117 F4: an execution glued to a benign line (A4)", s4(L1[:-1] + [L1[-1] + "2026-12-15 17:10:00.000 execution 747786120101_1 order 747786120101"]), a4, "FAIL"))
A.append(run("R117 F1: time stamp with two spaces before the text (A4)", s4(L1 + ["2026-12-15 17:10:00.000  waiting for account cash"]), a4, "FAIL"))
# ---- R118 F1 / F4 cases ----
PATHRUN = "2026-12-15 17:05:00.500 watchdog started, heartbeat , run=r9 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r1"
A.append(run("R118 F1: heartbeat path beginning ', run=<R9> watchdog started' (A4)", s4(L1[:5] + [PATHRUN]), a4, "FAIL"))
A.append(run("R118 F1: impossible stop time 99:99:99.000 (A8)", s8(L1 + manR1 + [stop("r1", "18:45:00")[0].replace("2026-12-15 18:45:00.000", "2026-12-15 99:99:99.000")]), a8, "FAIL"))
WSO = "2026-12-15 17:04:59.000 watchdog started, heartbeat C:\\x\\DEMO.txt.heartbeat, run=r9"
A.append(run("R118 F1: orphan watchdog start right before R1's startup (A7)", s7([WSO] + A7), a7, "FAIL"))
A.append(run("R118 F1: same (A8)", s8([WSO] + A8), a8, "FAIL"))
A.append(run("R118 F1: orphan watchdog start right before R2's startup (A12)", s12(A8 + [WSO.replace("17:04:59.000", "18:49:59.000")] + pre("r2", ts="18:50:00") + stop("r2", "19:00:00")), a12, "FAIL"))
RCN = "reconnect 1, new order callback=True, position callback=True, changed cash=True, matching executions 2, replay completion unverified, manual reconciliation required"
A.append(run("R118 F4: reconnect audit line in A4", s4(L1 + ["2026-12-15 17:10:00.000 " + RCN]), a4, "FAIL"))
A.append(run("R118 F4: reconnect audit line in A7", s7(L1 + ["2026-12-15 17:10:00.000 " + RCN] + manR1), a7, "FAIL"))
A.append(run("R118 F4: reconnect audit line in A8", s8(L1 + ["2026-12-15 17:10:00.000 " + RCN] + manR1 + stop("r1", "18:45:00")), a8, "UNRESOLVED"))
A.append(run("R118 F4: reconnect audit line in A11", s11(A11 + ["2026-12-15 18:52:00.000 " + RCN]), a11, "FAIL"))
A.append(run("R118 F4: reconnect audit line in A12", s12(A11 + ["2026-12-15 18:52:00.000 " + RCN] + stop("r2", "19:00:00")), a12, "UNRESOLVED"))
# ---- R119 F4 cases: a cut-off last line (the snapshot lacks its final line break) ----
A.append(run("R119: A7 whose last line is cut to 'account obstacle'", s7(A7 + ["2026-12-15 18:40:20.000 account obstacle"]).replace("log.terminated=True", "log.terminated=False"), a7, "FAIL"))
A.append(run("R119: A7 whose last line is cut to 'additional safety fault:'", s7(A7 + ["2026-12-15 18:40:20.000 additional safety fault:"]).replace("log.terminated=True", "log.terminated=False"), a7, "FAIL"))
A.append(run("R119: A4 without the terminated flag", s4(L1).replace("log.terminated=True\n", ""), a4, "FAIL"))
A.append(run("R119: A12 with an unterminated snapshot", s12(A12).replace("log.terminated=True", "log.terminated=False"), a12, "FAIL"))
