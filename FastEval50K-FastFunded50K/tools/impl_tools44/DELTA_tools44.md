# FastEval50K v44 tool changes

This folder contains an overlay for the seven approved tool directories. Only changed files are present. The approved files and strategy sources were left in place. The checks ran offline. No desktop job, installation, compile or account operation ran.

## Connection history

| Changed copies | Reason |
| --- | --- |
| `rehearsal_fe/log_grammar.py`, `cal_fe/tools/log_grammar.py`, `ord_fe/log_grammar.py`, `ord_ff/log_grammar.py` | Remove the scheduled-only refusal. All four copies are identical. Preserve the `scheduled` argument for callers. One or more deferred Connecting/Connecting reports with live Connected/Connected can precede a single clearance. Reject every other deferral, bad live value, malformed status, missing or extra clearance, renewed deferral and adverse report as before. |
| `rehearsal_fe/state_eval.py`, `cal_fe/tools/state_eval.py` | Correct the comment and the displayed check description. Both already pass the relevant run interval to the grammar. |
| `cal_fe/diag_conn.py` | Keep the factual yes/no report and counts. Exit 0 accepts a valid cleared pair, exit 2 still means unknown and exit 3 signals a connection problem. Check exact lines in order within each run. Keep the full ID internally so matching display prefixes cannot join a deferral in one run to a clearance in another. |
| `ord_fe/state_eval.py`, `drills/baseline.py` | Both had an independent v43-only build check. Allow v43 or v44 and retain the module and other settings checks. |
| `drills/drill_state_eval.py` | Load the sibling rehearsal grammar so a copied drill kit uses the corresponding copy. Check the startup interval separately before drill activity. The D1 outage still needs its own loss and reconnect. Correct the verdict descriptions. |
| `drills/observations.py` | This code is embedded in the standalone SQLite reader. Accept only the exact deferral and clearance before reservation and entry. A startup pair cannot supply evidence of the planned fault. Keep the loss window, final reconnect, audit and timing checks. |
| `cal_fe/RUNBOOK_cal_fe.md`, `drills/RUNBOOK_drills_fe.md` | Align the manual P3 gate with the diagnostic exit code for v44. Keep the earlier build precaution. Identify the drill build setting. |
| `ord_fe/RUNBOOK_ord_fe.md`, `ord_ff/RUNBOOK_ord_ff.md` | Remove the blanket prohibition on the cleared startup pair. Identify the reviewed Eval pin for v44. The funded strategy build stays unchanged. |

The diagnostic answers whether Connecting occurred. A valid cleared pair still reports **yes**. Its exit code now distinguishes that occurrence from a problem. A lost or unavailable service, malformed connection evidence, or an invalid sequence cannot qualify.

**Other callers checked.** Both ordinary controllers bundle their own grammar and state evaluator. Both keep the extra previous-ConnectionLost check. The funded evaluator has no further deferral gate. `cal_fe/cal_eval.py` and `drills/drill_eval.py` use the state evaluator verdict for scheduled startup. The watch scripts consume those decisions. `runs_check.py` checks run boundaries. D2 uses the shared history rule. The D1 state check and POST reconciliation both use `observations.py`. None of these other callers needed edits.

## Installation

| Changed copies | Reason |
| --- | --- |
| `install_fe/install_fe.sh` | Change only step 4. Read the three prior pins in a subshell with inherited pins cleared. Validate nonempty values and permit only earlier versions. Keep an absent destination on the first-install path and an exact NEW match untouched. For a pinned predecessor, verify the uploaded bytes against NEW before overwrite. Append the replaced source SHA-256 to `04_fe_replaced_sha256.txt` from masked output. A retry with NEW leaves this record intact. Preserve pipeline failure handling and the independent FastPass hash in `04_old_sha256.txt`. |
| `install_fe/stage_fe.sh`, `install_fe/pins.env` | Add v44 with `review_live41` and `impl_v44`. Ignore inherited V44. The delivered `V44=` is deliberately empty, so staging refuses until the reviewed pin is supplied. The older arms did not change. |
| `install_ff/install_ff.sh` | Add optional V44 to the existing pinned Eval list. Clear the ambient variable, prevent multiline pins from spilling into other fields, validate the nonempty hash and keep the old choices when V44 is empty. |
| `rehearsal_fe/RUNBOOK_fe.md`, `install_ff/RUNBOOK_ff.md` | Match the staging choices, replacement hash record and allowed predecessors in the manual checks. |

The Eval installer still verifies FastPass, compile output, DLL identity, module identity, snapshots and state. Step 12 retains the original fresh-state requirement. Existing state may stop a full install there. No state is moved or removed by this change.

## Tests and reproduction

| Added file | Reason |
| --- | --- |
| `tests/offline.py` | Restrict Linux test children with Landlock, verify that real job, run and put helpers cannot be opened, and give tests a temporary home and scratch directory. |
| `tests/connections.py` | Compare the approved and updated grammars, B3 and B5, diagnostics, ordinary startup and follow-up, drill validation, D1 state and standalone outage checks using synthetic histories. |
| `tests/installers.py` | Exercise the approved and updated staging and step 4 scripts in disposable trees using actual earlier source bytes, a synthetic v44, stub guard, upload and transport. Compare the untouched installer sections byte for byte. |
| `tests/placement.py` | Interpret the emitted Eval placement predicates and copy modes locally. PowerShell is unavailable in this environment. |
| `tests/suites.py` | Assemble disposable copies and replay the supplied suites. Only masked totals are retained. |
| `TEST_RESULTS_tools44.txt` | Record results, fixture adaptations and verification limits. |

Run from `impl_tools44` in this Linux workspace with the sibling tools and test kits available.

```sh
python3 -IB tests/offline.py python3 -B tests/connections.py
python3 -IB tests/offline.py python3 -B tests/installers.py
python3 -IB tests/offline.py python3 -B tests/suites.py
```

## Unified diffs

Paths are relative to the approved bot directory. The test files are local additions for this review. Runbook hunks use zero context to limit unrelated text.

```diff
--- a/rehearsal_fe/RUNBOOK_fe.md
+++ b/rehearsal_fe/RUNBOOK_fe.md
@@ -28 +28 @@
-| A0 | Stage the approved build before A0a. Log the choice in LOG.md first. | `bash I/stage_fe.sh v40` or `bash I/stage_fe.sh v39`. For v40 fill `V40=<sha256>` in `I/pins.env` after review. Empty refuses. | `src = <BUILD>` and the installer's header test ends `INSTALL <TAG> DONE ...` with no STOP. I/target.env holds NEW equal to the reviewed hash (v40 from pins.env or v39 `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a`), CHECK `FastEval50K <BUILD>, module `, BUILD and TAG. |
+| A0 | Stage the approved build before A0a. Log the choice in LOG.md first. | `bash I/stage_fe.sh v44` (also v43, v41, v40 and v39). For v44 fill `V44=<sha256>` in `I/pins.env` after review. Empty refuses. | `src = <BUILD>` and the installer's header test ends `INSTALL <TAG> DONE ...` with no STOP. I/target.env holds NEW equal to the reviewed hash (v44/v43/v41/v40 from pins.env or v39 `15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a`), CHECK `FastEval50K <BUILD>, module `, BUILD and TAG. |
@@ -31 +31 @@
-| A1 | Install (start 16:00-16:50) | `bash I/launch_fe.sh` (started before 16:00; runs `I/install_fe.sh` once at 16:00:15) | every step (job_ok and whole-pipeline status on every producer); step 4 prints the SHA-256 of FastPass50K.cs (v33, v32 or v31), leaves it in place and adds FastEval50K.cs alongside it (an existing file must equal NEW). Compile and DLL checks require `FastEval50K <BUILD>, module ` and `NinjaTrader.NinjaScript.Strategies.FastEval`; exactly one DLL file module id (`05_mvid.txt`, recorded only); `SNAPSHOT OK` (Strategies/FastEval50K.cs = NEW, Strategies/FastPass50K.cs = step 4 hash, DLL = step 5) and `PF PICKER OK` for FastEval50K; NinjaScript Output open (step 10); runner started and `alive after wait: 0`; before each attempt `OUTPUT CLEARED` (Output 1 cleared and free of any "FastEval50K v" line, R107 2.1); both `META: OK`, which includes every queued setting read back in the property grid and (R105 7.11.1) the loaded build: the Analyzer run's own output holds exactly one `FastEval50K <BUILD>, module <the loaded module id, I/10_loaded_mvid.txt>, Calculate=OnBarClose`; after each attempt `log acquired: True` and `relevant error lines: 0` over the complete NinjaTrader log window (R107 2.2); both comparisons exit 0 with `RESULT: IDENTICAL`; step 12: a fresh `reconcile.sh ACCOUNT` = RECONCILED (nine orders, five executions, no position or working order, $50,565.08), then `DEMO files now: 0` in `Documents\NinjaTrader 8\FastEval50K` (any `DEMO.*` file stops the install). Print the old FastPass50K DEMO names and byte sizes and leave all files in place; step 10 additionally prints `first baseline attempt pinned for the loaded module id: <attempt>` and `loaded module id seeded from this install's first attempt (...): <id>` (R123 I2) |
+| A1 | Install (start 16:00-16:50) | `bash I/launch_fe.sh` (started before 16:00; runs `I/install_fe.sh` once at 16:00:15) | every step (job_ok and whole-pipeline status on every producer); step 4 prints the SHA-256 of FastPass50K.cs (v33, v32 or v31), leaves it in place and adds FastEval50K.cs alongside it (keep NEW unchanged or replace only an earlier build pinned as V43, V41 or V40 and append its hash to `04_fe_replaced_sha256.txt`). Compile and DLL checks require `FastEval50K <BUILD>, module ` and `NinjaTrader.NinjaScript.Strategies.FastEval`; exactly one DLL file module id (`05_mvid.txt`, recorded only); `SNAPSHOT OK` (Strategies/FastEval50K.cs = NEW, Strategies/FastPass50K.cs = step 4 hash, DLL = step 5) and `PF PICKER OK` for FastEval50K; NinjaScript Output open (step 10); runner started and `alive after wait: 0`; before each attempt `OUTPUT CLEARED` (Output 1 cleared and free of any "FastEval50K v" line, R107 2.1); both `META: OK`, which includes every queued setting read back in the property grid and (R105 7.11.1) the loaded build: the Analyzer run's own output holds exactly one `FastEval50K <BUILD>, module <the loaded module id, I/10_loaded_mvid.txt>, Calculate=OnBarClose`; after each attempt `log acquired: True` and `relevant error lines: 0` over the complete NinjaTrader log window (R107 2.2); both comparisons exit 0 with `RESULT: IDENTICAL`; step 12: a fresh `reconcile.sh ACCOUNT` = RECONCILED (nine orders, five executions, no position or working order, $50,565.08), then `DEMO files now: 0` in `Documents\NinjaTrader 8\FastEval50K` (any `DEMO.*` file stops the install). Print the old FastPass50K DEMO names and byte sizes and leave all files in place; step 10 additionally prints `first baseline attempt pinned for the loaded module id: <attempt>` and `loaded module id seeded from this install's first attempt (...): <id>` (R123 I2) |
--- a/rehearsal_fe/log_grammar.py
+++ b/rehearsal_fe/log_grammar.py
@@ -59,7 +59,5 @@
 # (v32 CHANGES.md lines 27-38); v33 writes the same two texts and "?" for a live value it could not read (v33 CHANGES.md 27-42),
 # reported below as a live service not Connected. The connection history of a qualification interval may hold only fully connected reports and,
-# on an observation-only (unscheduled) run, the documented startup deferral: Connecting/Connecting reported while both live values
-# are Connected, followed by its clearance. Everything else is a problem: other adverse reports, live services not Connected, a
-# deferral on a scheduled run, a deferral never cleared, a clearance without a permitted deferral, a malformed connection line.
+# on any start (v44 C4), Connecting/Connecting deferred while both live values are Connected, followed by one clearance.
 # R125 F1: every status token must be a value of NinjaTrader.Cbi.ConnectionStatus as installed (8.1.9.1, read by reflection,
 # tests_1216/enum_probe_box.txt: Disconnected, Disconnecting, ConnectionLost, Connected, Connecting); "?" only for a live value v33 could not read.
@@ -79,6 +77,5 @@
             if (lst, lpst) != ("Connected", "Connected"): out.append("live service not Connected: " + l[24:120])
             elif d == "True":
-                if scheduled: out.append("deferred connection exception on a scheduled run: " + l[24:120])
-                elif (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
+                if (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
                 elif cleared: out.append("renewed deferral after the clearance (the startup check completes once): " + l[24:120])   # R125 F1
                 else: open_ = True
--- a/rehearsal_fe/state_eval.py
+++ b/rehearsal_fe/state_eval.py
@@ -293,9 +293,9 @@
     (settle if a.stage == "stopped" else ok)("flat run: no drill, reservation, submission, entry return, execution, closing request or booking", not tb, [l[24:80] for l in tb[:2]])
 # 16 Dec (R123 F1): the connection history of this run's interval and, at a restart, of the predecessor's (log_grammar.conn_problems):
-# only fully connected reports and, on an unscheduled run, the documented startup deferral followed by its clearance.
+# only fully connected reports and the documented startup deferral followed by its clearance.
 sched = bool(a.drill) or a.stage == "cal_done" or (a.stage == "stopped" and a.route == "r3") or (a.stage == "handoff_ack" and a.marked)
 cspan = after[:stopped[0] + 1] if (a.stage == "stopped" and len(stopped) == 1) else after
 cprob = conn_problems(cspan, scheduled=sched)
-(settle if a.stage == "stopped" else ok)("connection history: only connected reports%s (R123 F1)" % (" (no deferral on a scheduled run)" if sched else " and the documented startup deferral with its clearance"), not cprob, cprob[:2])
+(settle if a.stage == "stopped" else ok)("connection history: only connected reports and the documented startup deferral with its clearance (R123 F1)", not cprob, cprob[:2])
 if a.stage == "clean_restart" and a.prev_run and s_idx is not None:
     pprob = conn_problems(prevseg)
--- a/cal_fe/RUNBOOK_cal_fe.md
+++ b/cal_fe/RUNBOOK_cal_fe.md
@@ -46 +46 @@
-| P3 | Startup: every start of that build so far (A4, A11; the v33 starts were not run, owner 16 Dec ~09:30) showed no startup HOLD and no Connecting notice: `python3 -I C/diag_conn.py <the step's SR file>` prints `CONNECTING AT START: no` (exit 0) for each; `unknown` (exit 2, no complete read with the startup line, R139 note 4) does not count. R135/R137 4.2: "No scheduled-start exemption is justified by the supplied evidence"; the watch's B3 enforces the scheduled clean start. |
+| P3 | Check the complete startup reads for every start of that build (A4, A11). Require no startup HOLD and exit 0 from `python3 -I C/diag_conn.py <the step's SR file>` for each. On v44, `CONNECTING AT START: yes` with exit 0 means the documented pair occurred with both live services Connected and cleared once. Earlier scheduled builds still require `no`. An unknown result (exit 2) or a connection problem (exit 3) fails P3. B3 checks the scheduled start. |
--- a/cal_fe/diag_conn.py
+++ b/cal_fe/diag_conn.py
@@ -2,7 +2,5 @@
 """diag_conn.py <state read file> [run id prefix]: the startup connection diagnostics of the strategy (v33 and later: FastPass50K /
 FastEval50K), read OFFLINE from a state read already saved by state_read.ps1 (no box access). Prints counts and connection-status
-names only, never a log line. Used for the calibration's precondition P3 (RUNBOOK_cal_fe.md): a scheduled start is not eligible
-for the deferral of a Connecting / Connecting update (R122-R135: "no scheduled-start exemption"), so any such update at a start
-means the scheduled calibration start would be held at once.
+names only, never a log line. P3 permits the documented startup deferral on every v44 start.
 
 Counted per run (runs are delimited by the strategy's startup lines; the run id is printed by prefix only):
@@ -11,7 +9,10 @@
   "connection lost" HOLD lines and "order or price connection unavailable" lines
 Verdict line: CONNECTING AT START: yes|no|unknown (yes when any update or connection-lost HOLD shows Connecting; unknown without a
-complete read holding the run's startup line, R139 note 4). Exit 0 = no, 3 = yes, 2 = unknown."""
-import re, sys
+complete read holding the run's startup line, R139 note 4). Exit 0 = clean, including a properly cleared pair,
+3 = connection problem, 2 = unknown."""
+import os, re, sys
 from collections import Counter, OrderedDict
+sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
+from log_grammar import CU_RE, CC_RE, conn_problems
 
 path = sys.argv[1]; want = sys.argv[2] if len(sys.argv) > 2 else ""
@@ -23,6 +24,7 @@
 for l in logs:
     m = SU.search(l)
-    if m: cur = m.group(1)[:8]
-    r = runs.setdefault(cur, {"updates": Counter(), "cleared": 0, "lost": 0, "lost_status": Counter(), "unavailable": 0})
+    if m: cur = m.group(1)   # Never use one run's clearance for another with the same printed prefix.
+    r = runs.setdefault(cur, {"lines": [], "updates": Counter(), "cleared": 0, "lost": 0, "lost_status": Counter(), "unavailable": 0})
+    r["lines"].append(l)
     u = UPD.search(l)
     if u: r["updates"][(u.group(1), u.group(2), u.group(5), u.group(6), u.group(7))] += 1
@@ -31,5 +33,5 @@
     if lm and "connection update" not in l: r["lost"] += 1; r["lost_status"][(lm.group(1), lm.group(2))] += 1
     if "order or price connection unavailable" in l: r["unavailable"] += 1
-any_connecting = False
+any_connecting = problem = False
 kv = {}
 for l in open(path, encoding="utf-8", errors="replace"):
@@ -45,5 +47,11 @@
     if want and not k.startswith(want[:8]): continue
     n = sum(r["updates"].values())
-    print("run %s: connection updates %d, deferred-update cleared %d, connection-lost lines %d, unavailable lines %d" % (k, n, r["cleared"], r["lost"], r["unavailable"]))
+    # Keep the occurrence report separate from qualification. Substring counts alone cannot prove a valid sequence.
+    if (r["lost"] or r["unavailable"] or conn_problems(r["lines"], scheduled=True)
+            or n != sum(bool(CU_RE.match(l)) for l in r["lines"])
+            or r["cleared"] != sum(bool(CC_RE.match(l)) for l in r["lines"])
+            or (k not in started and r["cleared"])):
+        problem = True
+    print("run %s: connection updates %d, deferred-update cleared %d, connection-lost lines %d, unavailable lines %d" % (k[:8] if k in started else k, n, r["cleared"], r["lost"], r["unavailable"]))
     for (s, p, ls, lp, d), c in sorted(r["updates"].items()):
         print("   %d x Status=%s PriceStatus=%s | live %s/%s | deferred=%s" % (c, s, p, ls, lp, d))
@@ -53,3 +61,3 @@
         if "Connecting" in (s, p): any_connecting = True
 print("CONNECTING AT START: %s" % ("yes" if any_connecting else "no"))
-sys.exit(3 if any_connecting else 0)
+sys.exit(3 if problem else 0)
--- a/cal_fe/tools/log_grammar.py
+++ b/cal_fe/tools/log_grammar.py
@@ -59,7 +59,5 @@
 # (v32 CHANGES.md lines 27-38); v33 writes the same two texts and "?" for a live value it could not read (v33 CHANGES.md 27-42),
 # reported below as a live service not Connected. The connection history of a qualification interval may hold only fully connected reports and,
-# on an observation-only (unscheduled) run, the documented startup deferral: Connecting/Connecting reported while both live values
-# are Connected, followed by its clearance. Everything else is a problem: other adverse reports, live services not Connected, a
-# deferral on a scheduled run, a deferral never cleared, a clearance without a permitted deferral, a malformed connection line.
+# on any start (v44 C4), Connecting/Connecting deferred while both live values are Connected, followed by one clearance.
 # R125 F1: every status token must be a value of NinjaTrader.Cbi.ConnectionStatus as installed (8.1.9.1, read by reflection,
 # tests_1216/enum_probe_box.txt: Disconnected, Disconnecting, ConnectionLost, Connected, Connecting); "?" only for a live value v33 could not read.
@@ -79,6 +77,5 @@
             if (lst, lpst) != ("Connected", "Connected"): out.append("live service not Connected: " + l[24:120])
             elif d == "True":
-                if scheduled: out.append("deferred connection exception on a scheduled run: " + l[24:120])
-                elif (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
+                if (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
                 elif cleared: out.append("renewed deferral after the clearance (the startup check completes once): " + l[24:120])   # R125 F1
                 else: open_ = True
--- a/cal_fe/tools/state_eval.py
+++ b/cal_fe/tools/state_eval.py
@@ -316,9 +316,9 @@
     (settle if a.stage == "stopped" else ok)("flat run: no drill, reservation, submission, entry return, execution, closing request or booking", not tb, [l[24:80] for l in tb[:2]])
 # 16 Dec (R123 F1): the connection history of this run's interval and, at a restart, of the predecessor's (log_grammar.conn_problems):
-# only fully connected reports and, on an unscheduled run, the documented startup deferral followed by its clearance.
+# only fully connected reports and the documented startup deferral followed by its clearance.
 sched = bool(a.drill) or a.stage == "cal_done" or (a.stage == "stopped" and a.route == "r3") or (a.stage == "handoff_ack" and a.marked)
 cspan = after[:stopped[0] + 1] if (a.stage == "stopped" and len(stopped) == 1) else after
 cprob = conn_problems(cspan, scheduled=sched)
-(settle if a.stage == "stopped" else ok)("connection history: only connected reports%s (R123 F1)" % (" (no deferral on a scheduled run)" if sched else " and the documented startup deferral with its clearance"), not cprob, cprob[:2])
+(settle if a.stage == "stopped" else ok)("connection history: only connected reports and the documented startup deferral with its clearance (R123 F1)", not cprob, cprob[:2])
 if a.stage == "clean_restart" and a.prev_run and s_idx is not None:
     pprob = conn_problems(prevseg)
--- a/ord_fe/RUNBOOK_ord_fe.md
+++ b/ord_fe/RUNBOOK_ord_fe.md
@@ -1 +1 @@
-# FastEval50K v43 ordinary DEMO sessions
+# FastEval50K v43 and v44 ordinary DEMO sessions
@@ -7 +7 @@
-- Confirm the installed corrected v43 source SHA-256 `f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b`, the installed Analyzer comparisons, the loaded module ID and the approved flat tests. Finish the FastFunded50K Analyzer check first if sharing the day. Keep other jobs off the desktop during setup, enable and the checks.
+- Confirm the installed source SHA-256 (reviewed `V44` from `install_fe/pins.env` for v44, or corrected v43 `f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b`), the installed Analyzer comparisons, the loaded module ID and the approved flat tests. Finish the FastFunded50K Analyzer check first if sharing the day. Keep other jobs off the desktop during setup, enable and the checks.
@@ -66 +66 @@
-Each check requires the full history of the current run with the pinned startup, no stop, no manual or drill transition, no HOLD or other safety fault and no adverse or deferred connection history. The calibration exception for an overnight timeout never applies. Two heartbeat samples at least seven seconds apart must advance, be fresh within 60 seconds with two seconds of forward tolerance, and show completed, stateOk and validated true with held, manualHold and recoveryRequired false. Check the 17 record fields, all four dates and the successful trading session. The complete account scan checks both reads of material fields, terminal orders, no open position and the connected Simulation row.
+Each check requires the full history of the current run with the pinned startup, no stop, no manual or drill transition, no HOLD or other safety fault and no adverse connection history. Only the documented Connecting/Connecting startup pair may be deferred, with both live services Connected and one clearance. The calibration exception for an overnight timeout never applies. Two heartbeat samples at least seven seconds apart must advance, be fresh within 60 seconds with two seconds of forward tolerance, and show completed, stateOk and validated true with held, manualHold and recoveryRequired false. Check the 17 record fields, all four dates and the successful trading session. The complete account scan checks both reads of material fields, terminal orders, no open position and the connected Simulation row.
--- a/ord_fe/log_grammar.py
+++ b/ord_fe/log_grammar.py
@@ -59,7 +59,5 @@
 # (v32 CHANGES.md lines 27-38); v33 writes the same two texts and "?" for a live value it could not read (v33 CHANGES.md 27-42),
 # reported below as a live service not Connected. The connection history of a qualification interval may hold only fully connected reports and,
-# on an observation-only (unscheduled) run, the documented startup deferral: Connecting/Connecting reported while both live values
-# are Connected, followed by its clearance. Everything else is a problem: other adverse reports, live services not Connected, a
-# deferral on a scheduled run, a deferral never cleared, a clearance without a permitted deferral, a malformed connection line.
+# on any start (v44 C4), Connecting/Connecting deferred while both live values are Connected, followed by one clearance.
 # R125 F1: every status token must be a value of NinjaTrader.Cbi.ConnectionStatus as installed (8.1.9.1, read by reflection,
 # tests_1216/enum_probe_box.txt: Disconnected, Disconnecting, ConnectionLost, Connected, Connecting); "?" only for a live value v33 could not read.
@@ -79,6 +77,5 @@
             if (lst, lpst) != ("Connected", "Connected"): out.append("live service not Connected: " + l[24:120])
             elif d == "True":
-                if scheduled: out.append("deferred connection exception on a scheduled run: " + l[24:120])
-                elif (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
+                if (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
                 elif cleared: out.append("renewed deferral after the clearance (the startup check completes once): " + l[24:120])   # R125 F1
                 else: open_ = True
--- a/ord_fe/state_eval.py
+++ b/ord_fe/state_eval.py
@@ -174,5 +174,6 @@
             issue("connection")
     need(not any(c_mn(l) or c_dr(l) for l in logs[lo:]), "manual or drill")
-    need(len(pre) == 3 and pre[-1] == "FastEval50K v43, module " + SETTINGS["mvid"] + ", Calculate=OnBarClose",
+    need(len(pre) == 3 and any(pre[-1] == "FastEval50K " + v + ", module " + SETTINGS["mvid"] + ", Calculate=OnBarClose"
+                              for v in ("v43", "v44")),
          "build or preamble")
     fee = re.fullmatch(r"session close enabled=True, seconds=30, tick=0\.25, point value=2, fees per micro=" + NUM, pre[0])
--- a/ord_ff/RUNBOOK_ord_ff.md
+++ b/ord_ff/RUNBOOK_ord_ff.md
@@ -78 +78 @@
-- **Running state and record:** Requires `Documents\NinjaTrader 8\FastFunded50K\<stem>.*`, format 9, `mode=funded`, `FundedVersion=11`, `status=""`, all four dates equal to `DAY`, `recoveryRequired=0`, `FastFunded50K v4, module <id>, Calculate=OnBarClose`, `live on ... mode funded 11, status trading`, advancing fresh heartbeats (7+ seconds apart, <= 60s old), zero HOLDs, zero safety faults, no adverse/deferred connection or prior `ConnectionLost`, and no manual/drill transition.
+- **Running state and record:** Requires `Documents\NinjaTrader 8\FastFunded50K\<stem>.*`, format 9, `mode=funded`, `FundedVersion=11`, `status=""`, all four dates equal to `DAY`, `recoveryRequired=0`, `FastFunded50K v4, module <id>, Calculate=OnBarClose`, `live on ... mode funded 11, status trading`, advancing fresh heartbeats (7+ seconds apart, <= 60s old), zero HOLDs, zero safety faults, no adverse connection or prior `ConnectionLost` (the checker permits only the deferred Connecting/Connecting startup pair with both live services Connected and one clearance), and no manual/drill transition.
--- a/ord_ff/log_grammar.py
+++ b/ord_ff/log_grammar.py
@@ -59,7 +59,5 @@
 # (v32 CHANGES.md lines 27-38); v33 writes the same two texts and "?" for a live value it could not read (v33 CHANGES.md 27-42),
 # reported below as a live service not Connected. The connection history of a qualification interval may hold only fully connected reports and,
-# on an observation-only (unscheduled) run, the documented startup deferral: Connecting/Connecting reported while both live values
-# are Connected, followed by its clearance. Everything else is a problem: other adverse reports, live services not Connected, a
-# deferral on a scheduled run, a deferral never cleared, a clearance without a permitted deferral, a malformed connection line.
+# on any start (v44 C4), Connecting/Connecting deferred while both live values are Connected, followed by one clearance.
 # R125 F1: every status token must be a value of NinjaTrader.Cbi.ConnectionStatus as installed (8.1.9.1, read by reflection,
 # tests_1216/enum_probe_box.txt: Disconnected, Disconnecting, ConnectionLost, Connected, Connecting); "?" only for a live value v33 could not read.
@@ -79,6 +77,5 @@
             if (lst, lpst) != ("Connected", "Connected"): out.append("live service not Connected: " + l[24:120])
             elif d == "True":
-                if scheduled: out.append("deferred connection exception on a scheduled run: " + l[24:120])
-                elif (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
+                if (st, pst) != ("Connecting", "Connecting"): out.append("deferral other than the documented Connecting pair: " + l[24:120])
                 elif cleared: out.append("renewed deferral after the clearance (the startup check completes once): " + l[24:120])   # R125 F1
                 else: open_ = True
--- a/drills/RUNBOOK_drills_fe.md
+++ b/drills/RUNBOOK_drills_fe.md
@@ -1 +1 @@
-# FastEval50K v43 supervised Simulation drills
+# FastEval50K v43 and v44 supervised Simulation drills
@@ -24 +24 @@
-| P1 | Verify installed v43 and loaded MVID, prior reconciliation and complete shutdown. Use the approved strategy state reader through the drill PowerShell wrapper. Require the complete runs check, a single same-stem 17-key format-9 evaluation record, FundedVersion 10, empty status and pending fields, recoveryRequired 0, no manual switch, flat account and no working orders. Preserve the start balance and the prior history archive. |
+| P1 | Verify the installed v43 or v44 build (set `BUILD` to match) and loaded MVID, prior reconciliation and complete shutdown. Use the approved strategy state reader through the drill PowerShell wrapper. Require the complete runs check, a single same-stem 17-key format-9 evaluation record, FundedVersion 10, empty status and pending fields, recoveryRequired 0, no manual switch, flat account and no working orders. Preserve the start balance and the prior history archive. |
@@ -26 +26 @@
-| P3 | Use the saved complete startup read from the relevant prior run, captured before any planned fault. Run `python3 -I "$C/diag_conn.py" "$PRIOR_STARTUP" "$PREV_RUN"` with the run prefix and require exit 0 and CONNECTING AT START equal to no. A full later history includes the planned reconnect. |
+| P3 | Use the saved complete startup read from the relevant prior run, captured before any planned fault. Run `python3 -I "$C/diag_conn.py" "$PRIOR_STARTUP" "$PREV_RUN"` with the run prefix and require exit 0. For v43 also require `CONNECTING AT START: no`. On v44 a `yes` with exit 0 identifies the deferred startup pair with both live services Connected and one clearance. A full later history includes the planned reconnect. |
--- a/drills/baseline.py
+++ b/drills/baseline.py
@@ -80,5 +80,5 @@
 def validate(env,s):
     require(env["AUTO_HANDOFF_OPEN"] in ("yes","no"))
-    require(env["PREV_ROUTE"] in ("ordinary","post_drill","r1","r2") and re.fullmatch("[0-9a-f-]{36}",env["MVID"]) and env["BUILD"]=="v43")
+    require(env["PREV_ROUTE"] in ("ordinary","post_drill","r1","r2") and re.fullmatch("[0-9a-f-]{36}",env["MVID"]) and env["BUILD"] in ("v43","v44"))
     for k in ("HOLD_MIN","BASE_EXEC","CUT_DURATION_SEC","FAULT_AFTER_SEC","FAULT_MAX_SEC","RESTART_DOWN_SEC"):
         require(re.fullmatch(r"0|[1-9]\d{0,3}",env[k]))
--- a/drills/drill_state_eval.py
+++ b/drills/drill_state_eval.py
@@ -70,9 +70,10 @@
 
 def d1_conn_audit(lines, cu_re, cc_re, c_cn_fn):
-    """Verify D1 connection-update sequence: valid enum tokens, zero deferred=True, at least one loss followed by Connected/Connected."""
-    bad = []
+    """Check startup separately so a deferred pair cannot count as the D1 loss."""
+    start = next((i for i, l in enumerate(lines) if trading(l)), len(lines))
+    bad = conn_problems(lines[:start], scheduled=True)
     saw_loss = False
     saw_reconnect = False
-    for l in lines:
+    for l in lines[start:]:
         if not c_cn_fn(l):
             continue
@@ -81,5 +82,5 @@
             st, pst, _pv, _ppv, lst, lpst, defer = m.groups()
             if defer == "True":
-                bad.append("deferred=True on scheduled drill")
+                bad.append("deferral after drill activity")
             if st != "Connected" or pst != "Connected":
                 saw_loss = True
@@ -88,5 +89,5 @@
             if (st,pst,lst,lpst)!=("Connected",)*4: saw_reconnect=False
         elif cc_re.match(l):
-            bad.append("unexpected deferred clearance on scheduled drill")
+            bad.append("clearance after drill activity")
         else:
             bad.append("malformed connection line")
@@ -230,5 +231,5 @@
 from observations import observations, no_requests
 from evidence import fault_times
-_rehearsal = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe"
+_rehearsal = os.path.join(os.path.dirname(_here), "rehearsal_fe")
 if os.path.isdir(_rehearsal) and _rehearsal not in sys.path:
     sys.path.append(_rehearsal)
@@ -419,9 +420,9 @@
 if is_d1:
     saw_loss, saw_rec, cbad = d1_conn_audit(cspan, CU_RE, CC_RE, c_cn)
-    (settle if a.stage == "stopped" else ok)("D1 connection history: loss observed, reconnect observed, no deferral, valid status tokens",
+    (settle if a.stage == "stopped" else ok)("D1 connection history: clean startup, loss observed, reconnect observed, valid status tokens",
                                              saw_loss and saw_rec and not cbad, (saw_loss, saw_rec, len(cbad)))
 else:
     cprob = conn_problems(cspan, scheduled=sched)
-    (settle if a.stage in ("stopped", "d2_check") else ok)("connection history: only connected reports%s (R123 F1)" % (" (no deferral on a scheduled run)" if sched else " and the documented startup deferral with its clearance"), not cprob, "conn_problems=%d" % len(cprob))
+    (settle if a.stage in ("stopped", "d2_check") else ok)("connection history: only connected reports and the documented startup deferral with its clearance (R123 F1)", not cprob, "conn_problems=%d" % len(cprob))
 if a.stage == "clean_restart" and a.prev_run and s_idx is not None and a.prev_route in ("r1", "r2"):
     pprob = conn_problems(prevseg)
--- a/drills/observations.py
+++ b/drills/observations.py
@@ -1,3 +1,3 @@
-"""v43 observations shared with the staged, standalone SQLite reader."""
+"""D1 observations shared with the staged, standalone SQLite reader."""
 import re
 from datetime import datetime, timedelta
@@ -5,5 +5,5 @@
 STATUS = r"(Disconnected|Disconnecting|ConnectionLost|Connected|Connecting)"
 UPDATE = re.compile(r"connection update Status="+STATUS+r", PriceStatus="+STATUS+r", PreviousStatus="+STATUS+
-                    r", PreviousPriceStatus="+STATUS+r", live Status="+STATUS+r", live PriceStatus="+STATUS+r", deferred=False")
+                    r", PreviousPriceStatus="+STATUS+r", live Status="+STATUS+r", live PriceStatus="+STATUS+r", deferred=(True|False)")
 RECONNECT = re.compile(r"reconnect (?:[1-9]\d*, new order callback=(?:True|False), position callback=(?:True|False), "
                        r"changed cash=(?:True|False), (?:matching views=(?:True|False)|matching executions \d+, "
@@ -29,9 +29,22 @@
     if holds[0][1].groups()==("Connected","Connected"):
         return False
-    for t,msg in rows:
-        if msg.startswith("connection "):
+    pending = cleared = reserved = False
+    for line,(t,msg) in zip(lines,rows):
+        if msg.startswith(("recovery marker installed for ", "submitting ")):
+            reserved = True
+        candidate = "".join(msg.lower().split())
+        if candidate.startswith("connection") or (candidate and "connection".startswith(candidate)):
+            if line[24:] == "connection confirmed, deferred update cleared":
+                if not pending or reserved or t >= entry: return False
+                pending, cleared = False, True
+                continue
             m = UPDATE.fullmatch(msg)
             if not m: return False
-            o,p,_,_,lo,lp = m.groups()
+            o,p,_,_,lo,lp,defer = m.groups()
+            if defer == "True":
+                if cleared or reserved or t >= entry or msg != line[24:]: return False
+                if (o,p,lo,lp) != ("Connecting","Connecting","Connected","Connected"): return False
+                pending = True
+                continue
             if (o,p,lo,lp)!=("Connected",)*4:
                 if not begin <= t < end + timedelta(seconds=1): return False
@@ -43,5 +56,5 @@
             if not RECONNECT.fullmatch(msg) or not reconnect or t < reconnect: return False
             audit = t
-    if not (loss and reconnect and audit and loss <= reconnect < end + timedelta(seconds=1)): return False
+    if pending or not (loss and reconnect and audit and loss <= reconnect < end + timedelta(seconds=1)): return False
     deadlines = [(t,msg.split()[-1]) for t,msg in rows if msg.startswith("drill deadline CT ")]
     if len(deadlines)!=1 or not entry <= deadlines[0][0] <= begin: return False
--- a/install_fe/install_fe.sh
+++ b/install_fe/install_fe.sh
@@ -67,4 +67,17 @@
 
 if step 4 "place the new strategy file alongside the old one"; then
+  FE_ALLOW=$(
+    unset V43 V41 V40
+    [ ! -e "$I/pins.env" ] || . "$I/pins.env" >/dev/null 2>&1 || exit 1
+    sep=
+    for version in 43 41 40; do
+      name=V$version; pin=${!name:-}
+      [ -n "$pin" ] || continue
+      [[ "$pin" =~ ^[0-9a-f]{64}$ ]] || exit 1
+      (( version < 10#${BUILD#v} )) || continue   # staging an older target must not authorize a downgrade
+      printf "%s'%s'" "$sep" "$pin"
+      sep=", "
+    done
+  ) || stop "unreadable or invalid predecessor pins.env"
   bash $T/put.sh $B/src/FastEval50K.cs C:/ats/fasteval_FastEval50K_${TAG}.cs > $I/04_put.log 2>&1 || stop "upload failed"
   cat > $I/04_place.ps1 <<PS
@@ -75,12 +88,23 @@
 if (\$old -notin '$V33', '$V32', '$V31') { throw 'unknown installed FastPass50K.cs' }
 \$dst = Join-Path \$dir 'FastEval50K.cs'
+\$src = 'C:\ats\fasteval_FastEval50K_${TAG}.cs'
 if (Test-Path -LiteralPath \$dst) {
-    if ((Get-FileHash -LiteralPath \$dst -Algorithm SHA256).Hash.ToLowerInvariant() -ne '$NEW') { throw 'existing FastEval50K.cs is not NEW' }
+    \$current = (Get-FileHash -LiteralPath \$dst -Algorithm SHA256).Hash.ToLowerInvariant()
+    if (\$current -ne '$NEW') {
+        if (\$current -notin @($FE_ALLOW)) { throw 'existing FastEval50K.cs is not NEW or a pinned predecessor' }
+        if ((Get-FileHash -LiteralPath \$src -Algorithm SHA256).Hash.ToLowerInvariant() -ne '$NEW') { throw 'upload is not NEW' }
+        [IO.File]::Copy(\$src, \$dst, \$true)
+        "replaced FastEval50K: \$current"
+    }
 } else {
-    [IO.File]::Copy('C:\ats\fasteval_FastEval50K_${TAG}.cs', \$dst, \$false)
+    [IO.File]::Copy(\$src, \$dst, \$false)
 }
 "placed: " + (Get-FileHash -LiteralPath \$dst -Algorithm SHA256).Hash.ToLowerInvariant()
 PS
-  o=$(A7_TIMEOUT=90 bash $T/run.sh $I/04_place.ps1 2>&1 | tr -d '\r' | grep -v -E 'CLIXML|<Objs' | M) || { echo "$o" | grep "^installed before: "; stop "file placement command failed"; }; echo "$o" | tail -2   # R107 2.3
+  o=$(A7_TIMEOUT=90 bash $T/run.sh $I/04_place.ps1 2>&1 | tr -d '\r' | grep -v -E 'CLIXML|<Objs' | M); rc=$?
+  if grep -q '^replaced FastEval50K: ' <<<"$o"; then
+    grep -xE 'replaced FastEval50K: [0-9a-f]{64}' <<<"$o" | cut -d' ' -f3 >> $I/04_fe_replaced_sha256.txt || stop "replaced FastEval50K hash not saved"
+  fi
+  [ "$rc" = 0 ] || { echo "$o" | grep "^installed before: "; stop "file placement command failed"; }; echo "$o" | tail -3   # R107 2.3
   grep -xE 'installed before: [0-9a-f]{64}' <<<"$o" | cut -d' ' -f3 > $I/04_old_sha256.txt || stop "old source hash not saved"
   grep -q "^placed: $NEW" <<<"$o" || stop "file not placed"
--- a/install_fe/pins.env
+++ b/install_fe/pins.env
@@ -2,2 +2,3 @@
 V41=0cee994c9f458e2039ab58d3623876f91ad937e9eecec034aab1ec68478499e5
 V43=f46772fdca325e93d6ee8f8d72426de4a0f1bffe366b3060cf0edd76379ea37b
+V44=
--- a/install_fe/stage_fe.sh
+++ b/install_fe/stage_fe.sh
@@ -3,7 +3,9 @@
 set -euo pipefail
 B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; I=$B/install_fe
-[ "$#" = 1 ] || { echo "usage: stage_fe.sh v43|v41|v40|v39"; exit 2; }
+[ "$#" = 1 ] || { echo "usage: stage_fe.sh v44|v43|v41|v40|v39"; exit 2; }
 BUILD=$1
 case "$BUILD" in
+  v44) unset V44; . "$I/pins.env"; V=${V44:-}; review=review_live41
+       [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v44 has no reviewed sha256 in pins.env"; exit 2; } ;;
   v43) . "$I/pins.env"; V=${V43:-}; review=review_live40
        [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v43 has no reviewed sha256 in pins.env"; exit 2; } ;;
@@ -13,5 +15,5 @@
        [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v40 has no reviewed sha256 in pins.env"; exit 2; } ;;
   v39) V=15042cc43a987cd21ec6e36ccbac3093909fc71d230c31165cafa7440b9e164a; review=review_live36 ;;
-  *) echo "usage: stage_fe.sh v43|v41|v40|v39"; exit 2 ;;
+  *) echo "usage: stage_fe.sh v44|v43|v41|v40|v39"; exit 2 ;;
 esac
 TAG=$(TZ=America/Chicago date +%m%d)
--- a/install_ff/RUNBOOK_ff.md
+++ b/install_ff/RUNBOOK_ff.md
@@ -14 +14 @@
-| A0 | Stage the reviewed build before 16:00 (after logging the build choice). | `bash $I/stage_ff.sh v4`, `bash $I/stage_ff.sh v3`, or `bash $I/stage_ff.sh v2`. For `v4` or `v3`, fill `V4=<sha256>` or `V3=<sha256>` in `$I/pins_ff.env` after its review (empty refuses). | `src = <BUILD>` and the installer header test ends `INSTALL <TAG> DONE ...` with no `STOP`. `$I/target.env` holds `NEW` equal to the reviewed SHA-256 (`v2` = `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4`, or `v4`/`v3` from `$I/pins_ff.env`), `CHECK='FastFunded50K <BUILD>, module '`, `BUILD`, and `TAG`. `$B/install_fe/pins.env` has at least one pinned `V43`/`V41`/`V40` hash. |
+| A0 | Stage the reviewed build before 16:00 (after logging the build choice). | `bash $I/stage_ff.sh v4`, `bash $I/stage_ff.sh v3`, or `bash $I/stage_ff.sh v2`. For `v4` or `v3`, fill `V4=<sha256>` or `V3=<sha256>` in `$I/pins_ff.env` after its review (empty refuses). | `src = <BUILD>` and the installer header test ends `INSTALL <TAG> DONE ...` with no `STOP`. `$I/target.env` holds `NEW` equal to the reviewed SHA-256 (`v2` = `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4`, or `v4`/`v3` from `$I/pins_ff.env`), `CHECK='FastFunded50K <BUILD>, module '`, `BUILD`, and `TAG`. `$B/install_fe/pins.env` has at least one pinned `V44`/`V43`/`V41`/`V40` hash. |
@@ -19 +19 @@
-- **Header:** `$I/target.env` matches `$B/src/FastFunded50K.cs`, `$B/install_fe/pins.env` supplies pinned `V43`/`V41`/`V40` hash(es), outside guard window, inside weekday 16:00–16:50 CT.
+- **Header:** `$I/target.env` matches `$B/src/FastFunded50K.cs`, `$B/install_fe/pins.env` supplies pinned `V44`/`V43`/`V41`/`V40` hash(es), outside guard window, inside weekday 16:00–16:50 CT.
@@ -22 +22 @@
-- **Step 4 (placement):** Prints both existing hashes: `FastEval50K.cs` matches a pinned `V43`, `V41` or `V40` hash from `$B/install_fe/pins.env`, `FastPass50K.cs` matches `v33`, `v32` or `v31`; places `FastFunded50K.cs` as `NEW` (or keeps an existing file already equal to `NEW`), saving `04_fe_sha256.txt` and `04_fp_sha256.txt`.
+- **Step 4 (placement):** Prints both existing hashes: `FastEval50K.cs` matches a pinned `V44`, `V43`, `V41` or `V40` hash from `$B/install_fe/pins.env`, `FastPass50K.cs` matches `v33`, `v32` or `v31`; places `FastFunded50K.cs` as `NEW` (or keeps an existing file already equal to `NEW`), saving `04_fe_sha256.txt` and `04_fp_sha256.txt`.
@@ -41 +41 @@
-- Unknown `FastEval50K.cs` (not V43/V41/V40 in `$B/install_fe/pins.env`), unknown `FastPass50K.cs` (not v31/v32/v33), or an existing `FastFunded50K.cs` whose SHA-256 differs from `NEW`.
+- Unknown `FastEval50K.cs` (not V44/V43/V41/V40 in `$B/install_fe/pins.env`), unknown `FastPass50K.cs` (not v31/v32/v33), or an existing `FastFunded50K.cs` whose SHA-256 differs from `NEW`.
--- a/install_ff/install_ff.sh
+++ b/install_ff/install_ff.sh
@@ -25,14 +25,18 @@
 V31=dcffcf43fdd50ed78fc4caab6cf71878b871c6be4f4b2e1e7a50beafdd1e6f9f
 [ -r "$B/install_fe/pins.env" ] || stop "no install_fe/pins.env"
-fe_pins=$( unset V40 V41 V43; . "$B/install_fe/pins.env" > /dev/null 2>&1 && printf '%s\n%s\n%s\n' "${V41:-}" "${V40:-}" "${V43:-}" ) || stop "install_fe/pins.env unreadable"
-FE_V41=$(sed -n 1p <<<"$fe_pins"); FE_V40=$(sed -n 2p <<<"$fe_pins"); FE_V43=$(sed -n 3p <<<"$fe_pins")
+fe_pins=$( unset V40 V41 V43 V44; . "$B/install_fe/pins.env" > /dev/null 2>&1 &&
+  [[ "${V41:-}${V40:-}${V43:-}${V44:-}" != *$'\n'* ]] &&
+  printf '%s\n%s\n%s\n%s\n' "${V41:-}" "${V40:-}" "${V43:-}" "${V44:-}" ) || stop "install_fe/pins.env unreadable"
+FE_V41=$(sed -n 1p <<<"$fe_pins"); FE_V40=$(sed -n 2p <<<"$fe_pins"); FE_V43=$(sed -n 3p <<<"$fe_pins"); FE_V44=$(sed -n 4p <<<"$fe_pins")
 [ -z "$FE_V41" ] || [[ "$FE_V41" =~ ^[0-9a-f]{64}$ ]] || stop "V41 in install_fe/pins.env is not a sha256"
 [ -z "$FE_V40" ] || [[ "$FE_V40" =~ ^[0-9a-f]{64}$ ]] || stop "V40 in install_fe/pins.env is not a sha256"
 [ -z "$FE_V43" ] || [[ "$FE_V43" =~ ^[0-9a-f]{64}$ ]] || stop "V43 in install_fe/pins.env is not a sha256"
+[ -z "$FE_V44" ] || [[ "$FE_V44" =~ ^[0-9a-f]{64}$ ]] || stop "V44 in install_fe/pins.env is not a sha256"
 FE_ALLOW=""
-[ -n "$FE_V43" ] && FE_ALLOW="'$FE_V43'"
+[ -n "$FE_V44" ] && FE_ALLOW="'$FE_V44'"
+[ -n "$FE_V43" ] && FE_ALLOW="${FE_ALLOW:+$FE_ALLOW, }'$FE_V43'"
 [ -n "$FE_V41" ] && FE_ALLOW="${FE_ALLOW:+$FE_ALLOW, }'$FE_V41'"
 [ -n "$FE_V40" ] && FE_ALLOW="${FE_ALLOW:+$FE_ALLOW, }'$FE_V40'"
-[ -n "$FE_ALLOW" ] || stop "no pinned FastEval50K build (V43, V41 or V40) in install_fe/pins.env"
+[ -n "$FE_ALLOW" ] || stop "no pinned FastEval50K build (V44, V43, V41 or V40) in install_fe/pins.env"
 [[ "${NEW:-}" =~ ^[0-9a-f]{64}$ ]] || stop "NEW is not a sha256"
 [ -n "${CHECK:-}" ] || stop "CHECK text is empty"
--- /dev/null
+++ b/tests/connections.py
@@ -0,0 +1,180 @@
+"""Synthetic C4 history and caller regressions on both sets of tools. Print only case totals."""
+from datetime import datetime
+import json
+import os
+from pathlib import Path
+import runpy
+import shutil
+import subprocess
+import sys
+import tempfile
+from unittest.mock import patch
+from offline import BOT, HERE
+
+def check(ok, label):
+    global count
+    if not ok:
+        sys.exit('FAIL ' + label)
+    count += 1
+
+def fixture(file, end):
+    ns = dict(__file__=str(file))
+    exec(file.read_text().split(end, 1)[0], ns)
+    return ns
+
+# Reuse the supplied synthetic builders. No state reads or log files from a machine.
+kit = BOT/'impl_toolsfe/tests'
+src = kit/'tests_1216/se_conn_run.py'
+ns = {}
+exec('def cu(' + src.read_text().split('def cu(')[1].split('def hist(')[0], ns)
+update = ns['cu']('18:10:01.000', 'Connecting', 'Connecting')
+clear = ns['cl']('18:10:05.500')
+pair = [update, clear]
+bad = [[update], [clear], pair+[clear], pair*2, pair+[update],
+       [update.replace('True', 'False'),clear],
+       [update.replace('PriceStatus=Connecting', 'PriceStatus=Disconnected'),clear],
+       [update.replace('PreviousStatus=Connected','PreviousStatus=bad'),clear],
+       [update.replace('live Status=Connected','live Status=ConnectionLost'),clear],
+       [update.replace('live PriceStatus=Connected','live PriceStatus=?'),clear],
+       [update,clear+' '], [update,'2026-12-15 18:10:02.100 connec',clear]]
+valid = [pair, [update]+pair]
+
+def grammar():
+    for part in ('rehearsal_fe','cal_fe/tools','ord_fe','ord_ff'):
+        fn = runpy.run_path(str(root/part/'log_grammar.py'))['conn_problems']
+        for scheduled in (False,True):
+            for rows in valid:
+                check(bool(fn(rows, scheduled=scheduled)) == (scheduled and old), part+' cleared')
+            for rows in bad:
+                check(fn(rows, scheduled=scheduled), part+' invalid')
+            check(not fn([],scheduled=scheduled), part+' quiet')
+
+def calibration():
+    g = fixture(kit/'tests_harness/se113/gen.py', 'A.append(run(')
+    pre, stop = g['pre'], g['stop']
+    prior = g['L1'] + stop('r1','17:20:00') + pre('r2',ts='17:30:00') + stop('r2','17:40:00')
+    start = prior + pre('r3',ts='18:10:00',drill='18:30')
+    sample = work/'sample'
+    def write(log, done=False):
+        flags = ('True',str(done),'False','True','True',str(done))
+        rec = g['rec']('RECOVERY','1',g['SIG'],g['DAY']) if done else g['rec']()
+        data = g['hexify'](g['sample'](rec,*g['live']('r3',flags,flags),log))
+        sample.write_text(data.replace('FastPass50K','FastEval50K').replace('v29','v44').replace('C:\\x\\','C:\\FastEval50K\\'))
+    for done in (False,True):
+        for rows in [[],pair,*bad]:
+            write(start+rows+(g['trade']('r3') if done else []),done)
+            stage = 'cal_done' if done else 'clean_restart'
+            args = ['--day',g['DAY'],'--run','3'*32]
+            if not done:
+                args += ['--prev-run','2'*32,'--prev-route','r2','--drill','18:30','--mvid',g['G'],'--build','v44']
+            for part in ('rehearsal_fe','cal_fe/tools'):
+                p = subprocess.run([sys.executable,'-IB',root/part/'state_eval.py',stage,sample,*args], capture_output=True)
+                check(p.returncode == int(rows in bad or (old and rows == pair)), part+' '+stage)
+    def diag(code, prefix='33333333', verdict='yes'):
+        p = subprocess.run([sys.executable,'-IB',root/'cal_fe/diag_conn.py',sample,prefix],capture_output=True,text=True)
+        check(p.returncode == code and 'CONNECTING AT START: '+verdict in p.stdout
+              and 'log: ' not in p.stdout and '18:10:01' not in p.stdout and '3'*32 not in p.stdout, 'P3 '+verdict)
+    write(start)
+    diag(0,verdict='no')
+    write(start+pair)
+    diag(3 if old else 0)
+    diag(2,'99999999','unknown')
+    sample.write_text(sample.read_text().replace('log.count=', 'log.count=9'))
+    diag(2,verdict='unknown')
+    for rows in bad:
+        write(start+rows)
+        if not old:
+            diag(3,verdict='no' if rows==[clear] else 'yes')
+    write(start+pair+['2026-12-15 18:10:06.000 HOLD: connection lost, orders Connecting, prices Connected'])
+    diag(3)
+    write(prior[:-1]+[update]+start[len(prior)-1:]+[clear])
+    diag(3,'')
+    sample.write_text(sample.read_text().replace('2'*32,'3'*8+'2'*24))
+    diag(3)
+    write(prior[:-1]+[update]+start[len(prior)-1:]+pair)
+    diag(3,'')
+    diag(3 if old else 0)
+
+def ordinary(part):
+    # Exercise the bundled evaluator inside the approved stub desktop at START and the next check.
+    dst = work/part
+    shutil.copytree(BOT/part,dst)
+    if not old:
+        shutil.copytree(HERE/part,dst,dirs_exist_ok=True)
+    sys.path.insert(0,str(dst/'tests'))
+    sys.modules.pop('fixture',None)
+    g = runpy.run_path(str(dst/'tests/test_ord.py'))
+    sys.path.pop(0)
+    cls = g.get('Ordinary') or g['OrdinaryFunded']
+    cases = [('v43',pair,'connection' if old else ''),('v43',[update],'connection')]
+    if part == 'ord_fe':
+        cases += [('v44',[],'build or preamble' if old else ''),('v44',pair,'connection' if old else ''),
+                  ('v45',[],'build or preamble')]
+    for build, rows, issue in cases:
+        def inject(*args,**kwargs):
+            f = g['Fixture'](*args,**kwargs)
+            f.log = [l.replace('FastEval50K v43,','FastEval50K '+build+',') for l in f.log]
+            f.log += [g['START'].replace('T',' ')[:17]+l[17:] for l in rows]
+            return f
+        test = cls()
+        test.setUp()
+        try:
+            with patch.dict(cls.begin.__globals__, Fixture=inject):
+                if issue:
+                    with test.assertRaises(AssertionError):
+                        test.begin()
+                    check(issue in json.loads((test.r/'evidence.json').read_text())['issues'], part+' refusal')
+                else:
+                    test.begin()
+                    check(test.check()['running'],part+' startup and next check')
+        finally:
+            test.doCleanups()
+
+def drill():
+    folder = work/'drills'
+    shutil.copytree(BOT/'drills',folder)
+    if not old:
+        shutil.copytree(HERE/'drills',folder,dirs_exist_ok=True)
+    shutil.copytree(root/'rehearsal_fe',work/'rehearsal_fe',ignore=shutil.ignore_patterns('*.txt'))
+    d = fixture(folder/'tests/test_drill_state_eval.py','good = 0')
+    convert = lambda rows: [l.replace('2026-12-15','2026-12-18') for l in rows]
+    start = d['prev_ordinary_lines']()+[l.replace('v43','v44') for l in d['preamble_lines']()]
+    obs = runpy.run_path(str(folder/'observations.py'))['observations']
+    when = lambda t: datetime.fromisoformat('2026-12-18T'+t)
+    def observe(lines):
+        return obs(lines,when('18:30:01'),when('18:32:00'),when('18:33:06'),when('18:46:00'))
+    for rows in [[],*valid,*bad]:
+        ok = not rows or (rows in valid and not old)
+        logs = start+convert(rows)
+        result = d['call_se'](d['make_sr'](logs),'clean_restart','--prev-run',d['R_PREV'],'--prev-route','ordinary',
+                              '--drill','18:30','--mvid',d['MVID'],'--build','v44')
+        check(result[0]==int(not ok),'scheduled drill')
+        check(d['d1change'](lambda body: convert(rows)+body)==int(not ok),'D1 audit')
+        check(observe(logs[len(d["prev_ordinary_lines"]()):]+d['d1_body']())==ok,'standalone D1 '+str([[],*valid,*bad].index(rows)))
+    body = d['d1_body']()
+    for lines in (convert(pair)+[l for l in body if 'Status=Disconnected, PriceStatus=Disconnected' not in l],
+                  body[:1]+convert(pair)+body[1:], body+convert(pair)):
+        check(not observe(lines) and d['d1change'](lambda _: lines)!=0, 'D1 false loss or late pair')
+    c = runpy.run_path(str(folder/'tests/test_drill_eval.py'))['Case']('v44')
+    path = Path(c.env)
+    env = path.read_text()
+    (path.parent/'pre_first.json').write_text(json.dumps(dict(exec_ids=list(range(7)),lastEod=d['DAY'],
+        cash=50690.58,start=50565.08,floor=-1874.5,modelProfit=120,confirmedProfit=125.5,dayPnl=40)))
+    for version in ('v43','v44','v45'):
+        path.write_text(env.replace('BUILD=v43','BUILD='+version))
+        p = subprocess.run([sys.executable,'-IB',folder/'baseline.py',path.parent,'validate'],capture_output=True)
+        check(p.returncode==int(version=='v45' or (old and version=='v44')), 'drill build '+version)
+
+if __name__ == '__main__':
+    assert os.environ.get('TOOLS44_OFFLINE') == '1', 'Run through tests/offline.py'
+    for root in (BOT,HERE):
+        old = root == BOT
+        for fn in (grammar,calibration,drill,'ord_fe','ord_ff'):
+            count = 0
+            with tempfile.TemporaryDirectory() as td:
+                work = Path(td)
+                if isinstance(fn,str):
+                    ordinary(fn)
+                else:
+                    fn()
+            print('PASS', 'approved' if old else 'updated', getattr(fn,'__name__',fn), count, flush=True)
--- /dev/null
+++ b/tests/installers.py
@@ -0,0 +1,184 @@
+"""Offline v44 staging, replacement and funded predecessor checks with real prior source bytes."""
+import hashlib
+import os
+from pathlib import Path
+import re
+import shutil
+import subprocess
+import tempfile
+from offline import BOT, HERE
+from placement import sha
+
+reviews = {40:37, 41:38, 43:40, 44:41}
+builds = {v:(BOT/f'impl_v{v}/FastEval50K.cs').read_bytes() for v in (40,41,43)}
+builds[44] = b'// synthetic candidate for offline tests only\n'
+fp = (BOT/'impl_toolsfe/src/FastPass50K_v33.cs').read_bytes()
+new = hashlib.sha256(builds[44]).hexdigest()
+pins = (BOT/'install_fe/pins.env').read_text()
+assert (HERE/'install_fe/pins.env').read_text() == pins+'V44=\n'
+for v in (43,41,40):
+    assert f'V{v}='+hashlib.sha256(builds[v]).hexdigest()+'\n' in pins
+for tool in ('install_fe','install_ff'):
+    path = f'{tool}/{tool}.sh'
+    a,b = [(p/path).read_text() for p in (BOT,HERE)]
+    start,end = ('if step 4 ','if step 5 ') if tool=='install_fe' else ('fe_pins=', '[[ "${NEW:-}"')
+    assert a.split(start)[0]==b.split(start)[0] and a.split(end)[1]==b.split(end)[1]
+
+def check(ok, label):
+    global count
+    if not ok:
+        raise SystemExit('FAIL '+label)
+    count += 1
+
+def invoke(shell,*args,**env):
+    return subprocess.run(['bash',shell,*args], cwd=work, capture_output=True, text=True,
+                          env=dict(os.environ,HOME=str(work),ANYTIME='1',V44=new,**env))
+
+def local(file):
+    body = (root/file).read_text().replace(str(BOT),str(work))
+    body = body.replace('/mnt/data/orderflox-research/box/guard.sh',str(work/'guard'))
+    body = re.sub(r'^S=/tmp/.*$', 'T='+str(work), body, flags=re.M)
+    return body.replace('python3 -I $PB/mask.py','cat')
+
+def stage(v, fault=None):
+    (work/'src').mkdir()
+    dest = work/'src/FastEval50K.cs'
+    dest.write_bytes(b'previous')
+    rev = work/f'review_live{reviews[v]}/FastEval50K_v{v}.cs'
+    impl = work/f'impl_v{v}/FastEval50K.cs'
+    rev.parent.mkdir()
+    impl.parent.mkdir()
+    rev.write_bytes(builds[v] if v==44 else (BOT/rev.relative_to(work)).read_bytes())
+    impl.write_bytes(builds[v])
+    if fault in ('review','impl'):
+        (rev if fault=='review' else impl).write_bytes(b'wrong')
+    if fault=='backup':
+        tag = subprocess.check_output(['date','+%m%d'],text=True).strip()
+        (inst/f'FastEval50K_v{v}_{tag}.cs').write_bytes(b'wrong')
+    pin = dict(empty='',short=new[:-1],uppercase=new.upper()).get(fault,new)
+    (inst/'pins.env').write_text(pins+('' if fault=='missing' else 'V44='+pin+'\n'))
+    for script in ('stage_fe.sh','install_fe.sh'):
+        (inst/script).write_text(local('install_fe/'+script))
+    p = invoke(inst/'stage_fe.sh',f'v{v}')
+    target = inst/'target.env'
+    if fault or (old and v==44):
+        check(p.returncode==2 and dest.read_bytes()==b'previous' and not target.exists(),f'stage v{v} {fault}')
+    else:
+        check(p.returncode==0 and 'DONE' in p.stdout and dest.read_bytes()==builds[v]
+              and 'NEW='+sha(dest) in target.read_text() and f"CHECK='FastEval50K v{v}, module '" in target.read_text()
+              and f'BUILD=v{v}\n' in target.read_text() and next(inst.glob(f'FastEval50K_v{v}_*.cs')).read_bytes()==builds[v],
+              f'stage v{v}')
+
+def place(version, fault=None, target=44):
+    (work/'src').mkdir()
+    src = work/'src/FastEval50K.cs'
+    src.write_bytes(builds[target])
+    (inst/'target.env').write_text(f"BUILD=v{target}\nTAG=1217\nNEW={sha(src)}\nCHECK='FastEval50K v{target}, module '\n")
+    (work/'put.sh').write_text('cp "$1" "$HOME/upload"\n' if fault!='upload' else 'echo damaged > "$HOME/upload"\n')
+    (work/'run.sh').write_text(f'python3 -IB "{HERE}/tests/placement.py" "$1"\n')
+    (inst/'install_fe.sh').write_text(local('install_fe/install_fe.sh').split('if step 5 ')[0])
+    fe, legacy = work/'FastEval50K.cs',work/'FastPass50K.cs'
+    legacy.write_bytes(b'altered' if fault=='legacy' else fp)
+    before = sha(legacy)
+    initial = builds.get(version,b'unknown')
+    if version:
+        fe.write_bytes(initial)
+    allowed = pins+'V44='+hashlib.sha256(b'unknown').hexdigest()+'\n'
+    if fault=='missing': allowed = 'V44='+new+'\n'
+    if fault=='invalid': allowed = pins.replace('V41=','V41=X')
+    if fault=='guard': (work/'guard').write_text('exit 0\n')
+    (inst/'pins.env').write_text(allowed)
+    def step():
+        return invoke(inst/'install_fe.sh','4',V43=hashlib.sha256(initial).hexdigest(),BAD_RC='1' if fault=='transport' else '')
+    p = step()
+    record = inst/'04_fe_replaced_sha256.txt'
+    upgrade = version in (43,41,40) and version < target and not old
+    success = not fault and (upgrade or version in (None,target))
+    assert sha(legacy)==before
+    assert p.returncode==(0 if success else 9)
+    if fault=='guard': assert not (work/'upload').exists()
+    if success:
+        assert (inst/'04_old_sha256.txt').read_text()==before+'\n'
+    if upgrade and fault in (None,'transport'):
+        assert record.read_text()==hashlib.sha256(initial).hexdigest()+'\n'
+        if success:
+            kept = fe.stat().st_mtime_ns
+            assert step().returncode==0 and fe.stat().st_mtime_ns==kept and len(record.read_text().splitlines())==1
+    else:
+        assert not record.exists()
+    check(fe.read_bytes()==(builds[target] if success or (upgrade and fault=='transport') else initial),
+          f'placement {version} {fault}')
+
+def funded(content, want):
+    (inst/'pins.env').write_text(content)
+    script = local('install_ff/install_ff.sh')
+    # Stop directly after the real predecessor gate, before any staging or desktop work.
+    block = script[script.index('[ -r "$B/install_fe/pins.env"'):script.index('[[ "${NEW:-}"')]
+    (work/'pred').write_text('set -u\nB=$PWD\nstop(){ exit 9; }\n'+block+'echo "$FE_ALLOW"\n')
+    p = invoke('pred')
+    if want is None:
+        check(p.returncode==9,'funded refusal')
+    else:
+        check(p.returncode==0 and p.stdout.strip()==', '.join("'"+hashlib.sha256(builds[v]).hexdigest()+"'" for v in want),
+              'funded predecessor list')
+
+def funded_place():
+    # Use the supplied funded placement emulator, with only V44 in the Eval pin file.
+    script = (BOT/'impl_toolsff/offline_tests.py').read_text()
+    (work/'ps.py').write_text(script.split('ps_eval = r"""',1)[1].split('"""',1)[0])
+    (inst/'pins.env').write_text('V44='+new+'\n')
+    (work/'src').mkdir()
+    src = work/'src/FastFunded50K.cs'
+    src.write_bytes(b'// offline funded fixture')
+    (work/'FastEval50K.cs').write_bytes(builds[44])
+    (work/'FastPass50K.cs').write_bytes(fp)
+    ff = work/'install_ff'
+    ff.mkdir()
+    (ff/'target.env').write_text(f"BUILD=v4\nTAG=1217\nNEW={sha(src)}\nCHECK='FastFunded50K v4, module '\n")
+    (work/'put.sh').write_text('cp "$1" "$HOME/${2##*/}"\n')
+    (work/'run.sh').write_text('python3 -IB "$HOME/ps.py" "$1" "$HOME" "$HOME"\n')
+    (ff/'install_ff.sh').write_text(local('install_ff/install_ff.sh').split('if step 5 ')[0])
+    p = invoke(ff/'install_ff.sh','4')
+    assert sha(work/'FastEval50K.cs')==new and (work/'FastPass50K.cs').read_bytes()==fp
+    if old:
+        check(p.returncode==9 and not (work/'FastFunded50K.cs').exists(),'old funded refusal')
+    else:
+        check(p.returncode==0 and sha(work/'FastFunded50K.cs')==sha(src)
+              and (ff/'04_fe_sha256.txt').read_text()==new+'\n','funded v44 step 4')
+
+def cases():
+    for v in reviews:
+        for fault in (None,'review','impl','backup'):
+            yield stage,(v,fault)
+    for fault in ('empty','missing','short','uppercase'):
+        yield stage,(44,fault)
+    for version in (None,44,43,41,40,39):
+        yield place,(version,)
+    for fault in ('missing','legacy','upload','transport','guard'):
+        yield place,(43,fault)
+    yield place,(43,None,41)
+    yield place,(40,None,43)
+    if not old:
+        yield place,(43,'invalid')
+    prior = [43,41,40]
+    yield funded,(pins,prior)
+    yield funded,(pins+'V44=\n',prior)
+    yield funded,(pins+'V44='+new+'\n',prior if old else [44]+prior)
+    yield funded,('V44='+new+'\n',None if old else [44])
+    for pin in (new[:-1],new.upper(),'invalid',"'"+new+"\nextra'"):
+        yield funded,(pins+'V44='+pin+'\n',prior if old else None)
+    yield funded_place,()
+
+if __name__ == '__main__':
+    assert os.environ.get('TOOLS44_OFFLINE') == '1', 'Run through tests/offline.py'
+    for root in (BOT,HERE):
+        old = root == BOT
+        count = 0
+        for fn,args in cases():
+            with tempfile.TemporaryDirectory() as tmp:
+                work = Path(tmp)
+                inst = work/'install_fe'
+                inst.mkdir()
+                (work/'guard').write_text('exit 1\n')
+                fn(*args)
+        print('PASS','approved' if old else 'updated','installer cases',count)
--- /dev/null
+++ b/tests/offline.py
@@ -0,0 +1,48 @@
+"""Run the local test drivers in a fresh directory with no access to desktop helpers."""
+import ctypes
+import os
+import site
+from pathlib import Path
+import subprocess
+import sys
+import tempfile
+
+HERE = Path(__file__).resolve().parent.parent
+BOT = HERE.parent
+LIB = site.getusersitepackages()
+KITS = ('rehearsal_fe', 'cal_fe', 'ord_fe', 'ord_ff', 'drills', 'install_fe', 'install_ff',
+        'impl_toolsfe', 'impl_toolsff', 'review_ffpred', 'impl_v40', 'impl_v41', 'impl_v43',
+        'review_live37', 'review_live38', 'review_live40')
+
+def restrict():
+    # Landlock on Linux x86_64, inherited by every test subprocess, including Bash.
+    libc = ctypes.CDLL(None, use_errno=True)
+    def checked(rc):
+        if rc < 0:
+            raise OSError(ctypes.get_errno(), 'offline sandbox unavailable')
+        return rc
+    read = 1 | 4 | 8   # execute, read file, read directory
+    fd = checked(libc.syscall(444, ctypes.byref(ctypes.c_uint64(read)), 8, 0))
+    for path in [HERE, *(BOT / k for k in KITS), LIB, '/usr', '/etc', '/dev', '/proc', '/sys']:
+        parent = os.open(path, os.O_PATH)
+        rule = (ctypes.c_uint64 * 2)(read, parent)
+        checked(libc.syscall(445, fd, 1, ctypes.byref(rule), 0))
+        os.close(parent)
+    checked(libc.prctl(38, 1, 0, 0, 0))
+    checked(libc.syscall(446, fd, 0))
+    os.close(fd)
+    for helper in ('job.sh', 'run.sh', 'put.sh'):
+        # access(2) need not consult Landlock. Test open without reading or executing.
+        try:
+            with open('/mnt/data/orderflox-research/box/a7/' + helper, 'rb'):
+                raise SystemExit('desktop helpers accessible')
+        except (PermissionError, FileNotFoundError):
+            pass
+
+if __name__ == '__main__':
+    restrict()
+    with tempfile.TemporaryDirectory(dir=HERE) as scratch:
+        env = dict(PATH='/usr/bin:/bin', TMPDIR=scratch, HOME=scratch,
+                   PYTHONDONTWRITEBYTECODE='1', LANG='C.UTF-8', TZ='America/Chicago', PYTHONPATH=LIB,
+                   TOOLS44_OFFLINE='1')
+        sys.exit(subprocess.call(sys.argv[1:], cwd=HERE, env=env))
--- /dev/null
+++ b/tests/placement.py
@@ -0,0 +1,55 @@
+"""Offline stand-in for the two versions of step 4. Read predicates from the emitted PowerShell."""
+import hashlib
+import os
+from pathlib import Path
+import re
+import shutil
+import sys
+
+def sha(path):
+    return hashlib.sha256(path.read_bytes()).hexdigest()
+
+def place(ps):
+    text = Path(ps).read_text()
+    home = Path(os.environ['HOME'])
+    fp = home/'FastPass50K.cs'
+    fe = home/'FastEval50K.cs'
+    src = home/'upload'
+    assert "Join-Path $dir 'FastPass50K.cs'" in text and "$dst = Join-Path $dir 'FastEval50K.cs'" in text
+    assert 'if (Test-Path -LiteralPath $dst) {' in text and 'Copy-Item' not in text
+    assert ', $dst, $false)' in text
+    old = sha(fp)
+    print('installed before:', old)
+    allow, error = re.search(r"if \(\$old -notin (.+?)\) { throw '([^']+)' }", text).groups()
+    if old not in re.findall(r"'([0-9a-f]{64})'", allow):
+        sys.exit(error)
+    if fe.exists():
+        before = sha(fe)
+        if '$current -notin' in text:
+            assert "$current = (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant()" in text
+            new = re.search(r"if \(\$current -ne '([a-f0-9]{64})'\) {", text)[1]
+            allowed, error = re.search(r"if \(\$current -notin @\((.*?)\)\) { throw '([^']+)' }", text).groups()
+            assert text.index('$current -ne') < text.index('$current -notin') < text.index('Get-FileHash -LiteralPath $src') < text.index('[IO.File]::Copy($src, $dst, $true)')
+            assert text.count('::Copy(') == 2 and '} else {\n    [IO.File]::Copy($src, $dst, $false)' in text
+            if before != new:
+                if before not in re.findall(r"'([a-f0-9]{64})'", allowed):
+                    sys.exit(error)
+                assert "Get-FileHash -LiteralPath $src -Algorithm SHA256).Hash.ToLowerInvariant() -ne '" + new + "'" in text
+                if sha(src) != new:
+                    sys.exit('upload is not NEW')
+                shutil.copyfile(src, fe)
+                assert '"replaced FastEval50K: $current"' in text
+                print('replaced FastEval50K:', before)
+        else:
+            new, error = re.search(r"Get-FileHash -LiteralPath \$dst -Algorithm SHA256\).Hash.ToLowerInvariant\(\) -ne '([a-f0-9]{64})'\) { throw '([^']+)' }", text).groups()
+            if before != new:
+                sys.exit(error)
+    else:
+        shutil.copyfile(src, fe)
+    assert '"placed: " + (Get-FileHash -LiteralPath $dst -Algorithm SHA256).Hash.ToLowerInvariant()' in text
+    print('placed:', sha(fe))
+    if os.getenv('BAD_RC'):
+        sys.exit(1)
+
+if __name__ == '__main__':
+    place(sys.argv[1])
--- /dev/null
+++ b/tests/suites.py
@@ -0,0 +1,94 @@
+"""Run with python3 -IB tests/offline.py python3 -B tests/suites.py. Only display suite totals."""
+from pathlib import Path
+import os
+import re
+import shutil
+import subprocess
+import sys
+import tempfile
+from offline import BOT, HERE
+
+def tree(name):
+    dst = work / name
+    shutil.copytree(BOT / name, dst, ignore=shutil.ignore_patterns('__pycache__', '*.log', '12*.txt', '??_*.txt', '??_*.csv', '??_*.json', '??_*.ps1', '08_fwd', 'FastEval50K_*.cs', 'target.env', '*.before_*', '*.v1_*'))
+    if (HERE / name).is_dir():
+        shutil.copytree(HERE / name, dst, dirs_exist_ok=True)
+    return dst
+
+def run(label, *cmd, expect=None):
+    p = subprocess.run(cmd, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
+    if p.returncode or (expect and expect not in p.stdout):
+        print('FAIL', label, p.returncode, flush=True)
+        for l in p.stdout.splitlines():
+            if re.match(r'^(?:FAIL|ERROR|--- FAIL|Traceback|  File |AssertionError|\[FAIL\]|RuntimeError|PermissionError|FileNotFoundError|BAD )', l):
+                print(re.sub(r'[^a-zA-Z0-9_ /.:-]', '', l.split(' (')[0].split(': ',1)[0])[:95])
+        sys.exit(1)
+    print('PASS', label, *re.findall(r'(?:Ran \d+ tests|TOTAL: \d+/\d+ passed|TOTAL pass=\d+ fail=0|(?:\w+ )?cases \d+, as intended \d+|ALL 8 TEST SUITES PASSED|A3 synthetic notices \d+|(?:stage|switch|i2\w*) \d+ of \d+)',p.stdout), flush=True)
+
+def ordinary(name):
+    root = tree(name)
+    run(name, 'python3', '-B', root/'tests/test_ord.py', expect='\nOK')
+
+def drill():
+    root = tree('drills')
+    tree('rehearsal_fe')
+    run('drills', 'bash', root/'tests/run_all.sh', expect='ALL 8 TEST SUITES PASSED')
+
+def eval_kit():
+    root = work/'impl_toolsfe'
+    for name in ('tests','src','approved'):
+        shutil.copytree(BOT/'impl_toolsfe'/name,root/name)
+    shutil.copy(BOT/'impl_toolsfe/offline_tests.py',root)
+    for name in ('rehearsal_fe', 'install_fe'):
+        shutil.copytree(tree(name),root/name)
+    # The two old v39 fixture expectations that C4 reverses. Keep the data and all other verdicts.
+    p = root/'tests/tests_1216/se_conn_run.py'
+    s, n = re.subn(r'^(case\("B[35] .*the documented deferral and clearance".*), "FAIL"\)$',r'\1, "PASS")',p.read_text(),flags=re.M)
+    assert n == 2
+    p.write_text(s)
+    return root
+
+def approved():
+    eval_kit()
+    tree('cal_fe')
+    for name in ('ord_fe','ord_ff'):
+        root = tree(name)
+        run(name + ' approved replay and calibration','bash',root/'tests/approved.sh',work,expect='e2e cases 5, as intended 5')
+
+def install_fe():
+    root = eval_kit()
+    # Keep all original switch assertions. Replace only the parser for the old single-Copy PS template.
+    p = root/'offline_tests.py'
+    s = p.read_text()
+    shutil.copy(HERE/'tests/placement.py', root)
+    p.write_text(s[:s.index('def placement_mock(')] + 'from placement import place as placement_mock\n' + s[s.index('def switch('):])
+    run('install_fe', 'python3', '-B', p, expect='switch 6 of 6')
+
+def install_ff():
+    root = work/'impl_toolsff'
+    for name in ('src','approved','funded'):
+        shutil.copytree(BOT/'impl_toolsff'/name,root/name)
+    shutil.copy(BOT/'impl_toolsff/offline_tests.py', root)
+    shutil.copytree(tree('install_ff'),root/'install_ff')
+    # The first test requires an empty V3, as supplied in the original test kit.
+    shutil.copy(BOT/'impl_toolsff/install_ff/pins_ff.env', root/'install_ff')
+    run('install_ff', 'python3', '-B', root/'offline_tests.py', expect='TOTAL: 97/97 passed')
+    for f in ('install_ff.sh.approved_r145','install_ff.sh.proposed','test_pred.sh'):
+        shutil.copy(BOT/'review_ffpred'/f, work)
+    run('approved predecessor tests','bash',work/'test_pred.sh',expect='fail=0')
+    shutil.copy(HERE/'install_ff/install_ff.sh', work/'install_ff.sh.proposed')
+    p = work/'test_pred.sh'
+    p.write_text(p.read_text().replace('V43, V41 or V40','V44, V43, V41 or V40').replace(str(BOT/'install_fe/pins.env'), str(HERE/'install_fe/pins.env')))
+    run('updated predecessor tests','bash',p,expect='fail=0')
+
+if __name__ == '__main__':
+    assert os.environ.get('TOOLS44_OFFLINE') == '1', 'Run through tests/offline.py'
+    for name in sys.argv[1:] or ('ord_fe','ord_ff','drills','approved','install_fe','install_ff'):
+        with tempfile.TemporaryDirectory() as td:
+            work = Path(td)
+            if name in ('ord_fe','ord_ff'): ordinary(name)
+            elif name == 'drills': drill()
+            elif name == 'approved': approved()
+            elif name == 'install_fe': install_fe()
+            elif name == 'install_ff': install_ff()
+            else: raise ValueError(name)
```
