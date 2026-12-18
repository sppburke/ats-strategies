# FastEval50K v45 supervised Simulation drills

**Monday 2026-12-21 is a same-evening exception.** After calibration and the ordinary one-micro simulated session reconcile and the ordinary row is stopped and removed, run D1 (Simulation connection cut) first. D2 (NinjaTrader restart) may follow only after a clean D1. Otherwise use separate eligible evenings. Keep the same approved v45 loaded module for the Sunday flats, ordinary session and both drills. The accepted 17 Dec calibration stays on its historical build. Decisions 27, 28 and 30 retain its type-4 DrillOnly path and format-9 record. Defer recompilation and the FastFunded install until Wednesday 2026-12-23.

Use only the owner's DEMO account on Simulation. One long MNQ micro, DrillOnly, MaxMicros 1, evaluation mode, Strategy quantity and PerEntryExecution brackets. Use a ten-minute hold, 90 seconds of continuous qualification, a 60-second cut, 30 seconds down, the evening HOLD limit below and no observation-only startup. Every chart reference to Live means the capture indicator mode. Never select a live trading connection.

## Monday schedule (Chicago time)

The session runs Monday's DEMO drills alone and supervises continuously from about **17:45** through recovery and restoration. The 16 Dec decisions here supersede earlier operator duties in DELTA for Monday. Report in the session only. No desktop or push notifications.

Begin D2 preparation **before 19:15:00 CT** only after D1 settlement, verified record installation, release where applicable, disabled-row removal and successful chart and timer restoration. At 19:15:00 CT defer D2 for the evening if D1 is still open, any D1 step through D1-10 is incomplete or D2-0 has not started. Continue supervising D1. Recheck P1–P7, the evening HOLD allowance and workspace preservation. Defer D2 if D1 is unclean, any step runs late, the allowance is unavailable or the D2-0 conditions are unmet. Never prepare confirmations in advance.

**STOP on anything unexpected.** Take no further action. Keep everything, including the switch, recovery marker and evidence. Report in the session and ask the owner. This takes precedence over continuing, releasing, restoring or retrying.

| Setting | D1 | D2 |
|---|---|---|
| EVENING | 2026-12-21 | 2026-12-21 |
| DAY | 2026-12-22 | 2026-12-22 |
| BUILD | v45 | v45 |
| PREV_ROUTE | ordinary | post_drill |
| DRILL | 18:30 | 20:00 |
| START_BY | 18:24:30 | 19:54:30 |
| PACE_UNTIL | 18:27 | 19:57 |
| WINDOW_OPEN | 18:29:30 | 19:59:30 |
| ENTRY_LATEST | 18:33:00 | 20:03:00 |
| EXIT_LATEST | 18:45:00 | 20:15:00 |
| END_BY | 19:00:00 | 20:30:00 |
| FAULT_MAX_SEC | 180 | 600 |

DRILL is the entry bar. Inject a fault only after at least 90 seconds of continuous qualification and current READY evidence.

## Paths, controls and evidence

Set these local shell variables in the operator session.

~~~bash
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
D=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/drills
H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
C=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe
umask 077
~~~

Use the drill wrappers. Every UI job goes through job.sh with a positive first-line # timeout=N. Every rendered PowerShell payload must be under 8,100 UTF-16LE base64 characters. Apply mask.py and `sed -E 's/DEMO[0-9]+/DEMO/g'` before storage. Keep full masked strategy reads and account details private to the evaluators. Report only approved counts, times, flags and verdicts. Suppress even malformed-line excerpts from runs_check.py. Never print account identities, window contents or NinjaTrader log lines. Never access keys, inspect or record login details, send desktop notifications or force-kill processes. Only the D2 recovery wrapper may log in, as described in D2-7.

Require box/guard.sh exit 1 with empty output on both streams immediately before each dispatch. Exit 0 blocks work. An error, or a runtime reaching the protected period, also blocks dispatch. The current CT windows are weekdays 06:25–06:45, 07:25–07:45 and 08:10–08:30, and Saturday 09:55–10:20. Recheck that schedule before use. Active timer management is separate from ATS_UPKEEP_QUIET=1.

## Preconditions before each drill

Check P1–P5 and P7 first. Perform P6 inside step 0 after the one-time archive copy and before first PRE.

| Step | Required evidence |
|---|---|
| P1 | Verify the reviewed Friday v45 install (TAG 1218), prior reconciliation and complete shutdown. Match the tagged source hash and target to V45 in install_fe/pins.env. Use install_fe/10_loaded_mvid.txt from the pinned first baseline attempt and verify its v45 banner against both Analyzer outputs. Never use the disk MVID or reseed after restart. Use the approved strategy state reader through the drill PowerShell wrapper. Require the complete runs check, a single same-stem 17-key format-9 evaluation record, FundedVersion 10, empty status and pending fields, recoveryRequired 0, no manual switch, flat account and no working orders. Preserve the start balance and the prior history archive. |
| P2 | Verify access and continuous supervision under P7, including its dated exception. The 16 Dec decision “Run them without me (Recommended)” gives standing consent for Monday's DEMO NinjaTrader restart only. The session records it at D2-0. |
| P3 | For D1 use the saved complete masked ordinary `$ONE/startup.state` and its full `hb2.run` verified against the ordinary pin. For D2 use the same `D1` directory from D1-0 and D1’s successful pre-fault `sr_*.txt` whose matching `.clean_restart.txt` sidecar records `VERDICT clean_restart: PASS` for D1’s full run ID. A later read includes the planned disconnect and fails this diagnostic. Set `PRIOR_STARTUP` to the selected read and `PREV_RUN` to that full ID. Run `python3 -I "$C/diag_conn.py" "$PRIOR_STARTUP" "$PREV_RUN"` and require exit 0. Require the same v45 loaded MVID in this predecessor and exactly one matching OnBarClose banner immediately before the new startup. On v45 accept `CONNECTING AT START: no` or a cleared deferred startup pair (`yes` with both live services Connected and one clearance). |
| P4 | Use a Sun–Thu evening, DAY equal to the following trading date, outside holidays. Confirm guard clear, no competing box work, BOXCTL_OFF present, ats-boxctl.timer inactive, controller service idle, runner count zero, runner stop flag present and active desktop. Reserve enough time for recovery. The drill never stops or resumes the controller timer. |
| P5 | Save workspace changes before closing anything. The session confirms restoration is possible and records preservation below before permitting the unsaved-workspace warning. Verify the 5-minute ES MAR27 AtsRangeForecastLabel(0815 CT) and exactly one 1-minute ES and one NQ MAR27 AtsOwnResultCapture in Live mode with the correct roots. |
| P6 | Require `bash "$D/check_rows.sh" "$R"` to confirm 270 rows off and no prior drill class or row. Only the expected VORB Open row may remain on DEMO, disabled. |
| P7 | Require all eight offline suites to pass. Normally the session must have a tested independent route to inspect and control orders and exposure during disconnection or downtime and through recovery. Decision 25 “Waive P7 for DEMO (Recommended)” waives only this tested independent route for the 2026-12-21 DEMO drills. Keep continuous supervision and all other controls. Outside this exception defer if unavailable. |

## D1-0 or D2-0 · Fresh folder and consent

Finish ordinary switch-off, stopped verification, timer retirement and row removal with tag `ord_one`. Preserve the verified ORD archive in place. Defer the ordinary handoff’s P6 and archive copy to this block. Never create the directory, copy the file or perform the initial P6 twice.

At about 17:45 CT set `KIND=D1`. Create `run_D1_20261221` once. Retain `D1` for P3 and every D2 predecessor check. For D2 set `KIND=D2` only after a clean, fully settled D1 and the session’s dated completion receipt below. Record the actual start of D2-0 **before 19:15:00 CT**. The admission command verifies that receipt, the same run and settlement, and absence of `bracket/defer_d2`. A late start, any veto or collision defers D2. Never backdate a receipt or shorten a wait.

~~~bash
EVENING="$(TZ=America/Chicago date +%F)"
[[ "$EVENING" = 2026-12-21 && "$KIND" =~ ^D[12]$ ]] || exit 3
R="$D/run_${KIND}_20261221"
mkdir "$R" || exit 3
if [[ "$KIND" = D1 ]]; then
  D1="$R"
  ONE="$B/ord_fe/run_20261220_one"
else
  [[ "$D1" = "$D/run_D1_20261221" ]] || exit 3
  python3 -IB "$D/monday.py" "$R" start || exit 3
fi
~~~

The exclusive `d2_start.json` records when D2-0 began. Setup and watch startup recheck that start and D1 settlement even after 19:15. D2 still must meet START_BY.

Check the [HOLD table](#hold-table) now. At D2-0, if D1 used its request, apply the settlement checks and record the conditional allowance by hand before continuing. Restart consent alone gives no extra HOLD.

**D2-0 only.** Under the standing consent “Run them without me (Recommended)”, the session writes `owner_restart_consent.ok` only after saving the workspace and confirming restoration is possible. Use exclusive creation at D2-0 with the current CT timestamp, one line `consented_ct=YYYY-MM-DD HH:MM:SS` ending in a newline. Skip this block entirely on D1. Both D2 entry points require this precise timestamp, the correct kind and evening, and a regular non-symlink marker. A future timestamp is invalid.

~~~bash
(set -C; printf 'consented_ct=%s\n' "$(TZ=America/Chicago date '+%F %T')" > "$R/owner_restart_consent.ok") || exit 3
~~~

At **D1-0 and D2-0** document decision 25 “Waive P7 for DEMO (Recommended)” in the session record for each drill. Only the tested independent route is waived for 2026-12-21 DEMO. Require `ALL 8 TEST SUITES PASSED` from `env TMPDIR=/tmp bash drills/tests/run_all.sh` in bot/. After saving the workspace and confirming continuous supervision through recovery, keep both confirmations unchanged. Use exactly `supervised_ct=<evening>` in `owner_recovery.ok`.

~~~bash
(set -C; printf 'preserved_ct=%s\n' "$EVENING" > "$R/workspace_saved.ok") || exit 3
(set -C; printf 'supervised_ct=%s\n' "$EVENING" > "$R/owner_recovery.ok") || exit 3
~~~

Write `$R/drill.env` using one unquoted assignment per line. The template is for Monday D1. For D2 change DRILL_KIND to D2 and use **every** D2 setting in the table. Replace all placeholders for each run. Use the full predecessor ID from P3 and the verified loaded MVID. Respect the winter UTC−6 and MAR27 limits in DELTA.

Use the actual signed B8 values from an affirmative calibration review. Enter RT as VERIFIED_RT, ENTRY as CASH_ONLY and the selected CostPerMicro as COST. Require a positive verified round turn and a model cost equal to the drills’ fixed 2.00 before setup. Refuse missing or mismatched values. Use CASH_ONLY=-1 only for execution-reported charges. For cash-only posting use the measured entry debit between zero and RT inclusive. Unverified posting cannot qualify.

~~~text
DRILL_KIND=D1
EVENING=2026-12-21
DAY=2026-12-22
PREV_RUN=<prior-run-id>
PREV_ROUTE=ordinary
MVID=<verified-module-guid>
BUILD=v45
H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
DH=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/drills
START_BALANCE=<verified-original-start>
PRE_FLOOR=<startup-floor>
PRE_CONFIRMED_PROFIT=<startup-confirmed-profit>
PRE_MODEL_PROFIT=<startup-model-profit>
PRE_DAY_PNL=<startup-day-pnl>
PRE_CASH=<current-cash>
BASE_EXEC=<current-execution-count>
DRILL=18:30
DRILL_SIDE=1
HOLD_MIN=10
VERIFIED_RT=<signed-B8-RT>
CASH_ONLY=<signed-B8-ENTRY>
COST=<signed-B8-COST>
WINDOW_OPEN=18:29:30
ENTRY_LATEST=18:33:00
EXIT_LATEST=18:45:00
START_BY=18:24:30
END_BY=19:00:00
PACE_UNTIL=18:27
FAULT_AFTER_SEC=90
CUT_DURATION_SEC=60
RESTART_DOWN_SEC=30
FAULT_MAX_SEC=180
AUTO_HANDOFF_OPEN=yes
~~~

For a separately approved different entry time shift every dependent deadline and preparation step by the same offset as Q2 specifies. Base EXIT_LATEST on the authorized hold plus five minutes. Preserve signed side, verified posting model and entry debit.

After preparing drill.env, supply the preceding independently reconciled archive as `$R/history.before.json` for history beyond the fixed five executions and nine orders. Monday requires it for both runs, even with zero ordinary fills. For D1 use the private masked archive from the final reconciled ordinary database reads. For D2 copy D1’s verified `history.json` unchanged as D2’s `history.before.json`. Before rolling, compare cash, start, floor, confirmed profit, model profit and daily P&L within 0.000001 and require exact lastEod, IDs and manual_ids. Match the order_terms and exec_terms maps to the database on every term including quantities, dates, prices, averages and charges. Include manual_ids as a map from independently recorded manual closing order IDs to their execution IDs. Never derive this archive from the new PRE being tested. Missing or changed history blocks qualification.

~~~bash
if [[ "$KIND" = D1 ]]; then
  (set -C; cat "$ONE/2026-12-21_midday/history.before.json" > "$R/history.before.json") || exit 3
else
  (set -C; cat "$D1/history.json" > "$R/history.before.json") || exit 3
fi
bash "$D/check_rows.sh" "$R" || exit 3
bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$R/prior.state" || exit 3
python3 -I "$H/runs_check.py" "$R/prior.state" >/dev/null 2>&1 || exit 3
bash "$D/drill_reconcile.sh" PRE "$R/drill.env" - || exit 3
~~~

Keep each pre_first.json immutable. Refresh PRE_CASH, BASE_EXEC and PREV_RUN for each run, using that snapshot’s cash and execution count and the full P3 predecessor ID. Verify it against the stopped prior.state. Enter the reported startup values in drill.env before proceeding. D1 rolls the ordinary record to 2026-12-22. When lastEod is earlier than DAY, set floor to max(old floor, min(old confirmed profit − 2000, 100)), confirmed and model profit to cash minus fixed start, and daily P&L to zero. D2 stays on 2026-12-22 and retains D1’s settled floor, confirmed profit, model profit and daily P&L without a second roll. Reject a later date. The second PRE must match this expectation and the entire first account snapshot.

## Common steps D1-1 through D1-5 and D2-1 through D2-5

1. Around 17:55 for D1 or 19:25 for D2 run `bash "$D/charts_drill.sh" close "$R"`. It records timers.before, stops only active paper and forward timers, verifies services idle, saves contracts.before and the write-once paper_labels_before.sha256, checks the three indicators, closes only verified windows and independently inventories zero. Require CHARTS CLOSED OK. Never repeat close over saved evidence.
2. Set shell arguments from the completed drill.env. Use tag d1 or d2. At 18:00 for D1 or 19:30 for D2 create the disabled row with `bash "$D/row_setup_drill.sh" "$tag" "$START_BALANCE" "$DRILL" "$DRILL_SIDE" "$HOLD_MIN" "$VERIFIED_RT" "$CASH_ONLY" "$R"`. Check all six row arguments against drill.env. Require exit 0, the actual `ROW READY (disabled): <tag>` verdict, the matching row.ready digest and expected one-micro settings.
3. Only after ROW READY and with enough time left to qualify before START_BY, start `systemd-run --user --unit=ats-drill-watch --collect bash "$D/drill_watch.sh" "$R/drill.env"`. Wait for the current START finding and active watch. On NOSTART do not enable. Run `bash "$D/enable_drill.sh" "$tag" "$R"` once. Publish enable.ok in R only after ROW ON and inspection of all 271 rows. On failure publish enable.failed and inspect independently. A confirmed failure before enable.attempt ends with ENABLE_NOT_DISPATCHED and preserves the evening HOLD. Once an attempt is possible retain containment, even for an uncertain result. Never retry. Only the exact documented notice may be acknowledged in that interruption branch. No rollback click is allowed.
4. Before START_BY require clean_restart PASS with a new run, loaded build, healthy advancing audits, the scheduled settings and clean connection history. Save the complete accepted startup read. Require second PRE in pre_baseline.json and the same complete flat account IDs, terms and cash. Check ARMED.
5. Observe the entry. Require one open micro of the chosen side, an identified entry execution, matching marked pendingSignal and trading date, healthy advancing heartbeat and zero competing requests. The stop is Stop Market ten points adverse, target Limit twenty points favorable. Both must be Working for one, unfilled, opposite action, same OCO equal to entry execution ID. The first qualified IDs must persist. Check every historical term available against PRE and the filled entry order, execution time, price, commission and original pair on each qualifying and handoff view. A changed or missing qualified leg ends authority immediately. For cash-only posting require the latest account cash to equal PRE_CASH minus CASH_ONLY at READY and at authorization. Any unexplained change withdraws qualification. Retain the full debit and all observations for POST. The measured 0.35, 0.19, 0.01 and 0.39 debits form a bounded burst on each side (5 ms from its first change). Gross posts separately. Check sampled balances independently. An unexplained intermediate balance blocks qualification even if cash later agrees. Under decision 32 only an unfilled temporary protective ID with a unique, matching provider callback may resolve to a leg. Keep the provider IDs for all execution, OCO and database comparisons. Wait 90 seconds of continuous qualification and the current ready_for_fault.txt. A bad read or interrupted qualification withdraws READY. Authorization ends at the strategy deadline. Before injection the wrapper waits for the watch to finish the account job and acknowledge the pause, then rechecks kind, date, run, READY and deadline.

GTC is configured. Observe independently whether NinjaTrader or Simulation preserves, fills or cancels either leg. v45 State.Terminated sends no close or cancellation instruction. If a bracket fills before actual disconnection or shutdown, skip further injection, record PRE_FAULT_CLOSED and use the interrupted procedure below.

Each wrapper measures one elapsed fault budget from dispatch through final verification, including reconnect, login if needed and row inspection. Recovery keeps control until the wrapper finishes. Continue independent supervision, with no conflicting watch action. At the limit the result is unresolved even if recovery succeeds later. Require exit 0, the exact current-run success verdict and fault_ended.txt without fault_failed.txt or unresolved. Every nonqualifying watch END exits nonzero. Inspect the actual END and evidence even after exit 0.

## D1 · Supervised connection cut

**D1-6.** The session supervises recovery under P7 while running `bash "$D/drill_conn.sh" cut "$R"`. The command confirms Simulation connected, arms cleanup, records dispatch, verifies disconnection, starts the CUT_DURATION_SEC timer from confirmation and verifies the duration. Only the cut wrapper dispatches during this interval. It takes one private state read after confirmation and before the next status job. The watch processes sr_d1_cut.txt locally and resumes box reads only after recovery. D2 keeps the watch fully paused. Require at least one complete advancing heartbeat pair acquired inside the verified outage, held, validated, state healthy, recovery required and manual hold false.

**D1-7.** The same command polls and reconnects only confirmed disconnected Simulation, including after an interruption. The session continues supervision through late-click risk under P7. Require fresh verification, cut_start.txt, cut_verified.txt, cut_end.txt and fault_ended.txt, no fault_failed.txt and elapsed time within FAULT_MAX_SEC. Standalone `bash "$D/drill_conn.sh" connect "$R"` is recovery only.

Require d1_check PASS. The two primary HOLD reasons are “connection lost, orders <status>, prices <status>” and “order or price connection unavailable”. Both require the full reconciliation and no-new-entries suffix. The evaluator checks the exact v45 wording privately. The adverse order or price event and primary HOLD must follow entry during the fault. Accept the connection-loss or timer-first unavailable HOLD. Require final reported and live order and price states all Connected, deferred false and a corresponding later AuditReconnect diagnostic. Generation may exceed one. Require the 15-second protection fault when exposure persists, and the scheduled exit intent and waiting-for-ownership decision when open past the recorded drill deadline. Check the 60-second cash fault against actual booking and elapsed time. A server execution may have no callback replay. Reject unauthorized cancellations and all FPX submissions including null and uncertain returns.

**D1-8.** For D1_FLAT verify the original fill and sibling. For D1_OPEN_HELD or D1_OPEN_UNHELD require a fresh account view started at or after EXIT_LATEST, intact original pair and exclusive handoff under the procedure below. Continue read-only observation through the bracket exit.

**D1-9.** Complete stopped reconciliation and release below. **D1-10.** Restore charts and timers.

## D2 · Consented platform restart

**D2-6.** On Monday proceed only after successful D1-10 and timely D2-0 admission, both dated supervision confirmations and Monday restart consent. After checking D2-0 and READY run `bash "$D/nt_restart_drill.sh" restart "$R/drill.env"` once. The shared recovery lock covers shutdown through recovery. Require one original process, active desktop, idle controller, runner zero, stop flag and a 64-hex DLL digest. Only one new exact allowlisted exit dialog and unique enabled Yes may be answered. Leave any other prompt untouched, report a fixed refusal and STOP. Never force an exit.

**D2-7.** The wrapper probes for verified zero, captures a complete offline stopped snapshot, waits RESTART_DOWN_SEC and recovers Simulation with the runner stopped. Under the 2026-12-16 decision “Auto-login like installs (Recommended)”, the wrapper logs in as the 16:00 installs do, once if the login window appears. It then checks for Simulation mode or the Control Center. If the login file is missing, the hand-over fails, the job fails or the login window returns after submission, STOP. An overlay (`OVERLAY=1`) always takes precedence and means STOP, even at the login window. Leave the window untouched, keep everything, report in the session and ask the owner. There is no retry, including through standalone recovery.

On a `Login job failed` STOP, the owner later checks that the box's temporary login file was cleared. A transfer may have succeeded before the job could start. Missing or duplicate OVERLAY or STAGE also means STOP. Only an explicit `STAGE=none` allows waiting without an identified window.

The wrapper records `recover_login.attempt` before hand-over to prevent a second attempt in the same D2 folder. On an ambiguous exit, even a timeout or failed offline read, the wrapper continues recovery only if zero is verified. Unknown process count means STOP. Never launch a duplicate. Standalone `bash "$D/nt_recover_drill.sh" "$R"` is consented recovery only.

**D2-8.** Require a later process start, identical valid digest, runner still stopped, Simulation connected, disabled row and successful d2_check. Compare the same marked reservation, graceful stop and completed validated frozen heartbeat with the offline snapshot. No unexpected HOLD, safety fault, FPX or subsequent startup is acceptable. Skip observation-only startup. A refused or observation-only startup needs its own run, marker, shutdown and authority evidence.

**D2-9.** For D2_FLAT_BRACKET verify original bracket fill and sibling. For D2_OPEN_PROTECTED establish exclusive control below and watch the bracket read-only through its exit. A stopped instance cannot acknowledge a new switch.

**D2-10.** Complete stopped reconciliation and release below. **D2-11.** Restore charts and timers, including the verified start timestamp.

## Handoff and emergency procedure for both drills

The session is the designated operator with exclusive authority for the drill DEMO account. Maintain supervision throughout under P7 and its dated exception. The watch and post scripts cannot switch off, remove rows, cancel, close or release. Never schedule a change or chain it to a watch, poll or post result.

**STOP on anything unexpected.** This includes an unprotected position, a second position or instrument, another instrument or account, more than one residual, an unknown or changed order, a failed or ambiguous tool result, or a second attempt. A pending cancellation remains live. Take no further action. Keep everything, including the switch, recovery marker and all evidence, report in the session and ask the owner.

### Normal delegated handoff

1. Inspect every order, execution and signed position independently across instruments. Require the qualified fault and END evidence. For D1_FLAT or D2_FLAT_BRACKET verify the original bracket fill, cancelled sibling and flat account as in step 4, then go to step 5. For D1_OPEN_HELD, D1_OPEN_UNHELD or D2_OPEN_PROTECTED continue only with one DEMO micro of MNQ 03-27 / MNQ MAR27 on the authorized side and the intact, independently verified original bracket. The session **never cancels the bracket and never closes the position**. Keep both legs and the manual switch. If the bracket fills during handoff, finish verifying authority and require the same terminal proof in step 4 before switch-off. No time limit, including END_BY, authorizes a change.
2. Establish exclusive control per RECOVERY.md §§2–3. For D1 require the running instance's successful `handoff_ack --marked --drill-fault d1` on the full run and request UTC. D1_OPEN_HANDOFF is the HOLD code. D1_OPEN_HELD is the acknowledged END. Wait for the completed, acknowledged handoff and END. A pending request gives no authority. For D2 require verified shutdown, disabled row, ALL RUNS STOPPED, matching frozen heartbeat and verified switch installation. A frozen heartbeat alone proves no shutdown. For D1_OPEN_UNHELD or another independently authorized handoff without a request, check first that none was made. Within the evening allowance reserve immediately before dispatch with `python3 -I "$D/hold_request.py" "$R" "$KIND" "$EVENING" "$(date -u +%FT%TZ)"`. Only after success use the approved manual_on.ps1 once through the drill PowerShell wrapper with private output. Verify the switch and applicable acknowledgment as above. Never retry. A missing or uncertain switch, dispatch or acknowledgment means STOP.
3. After independent verification record `$R/handoff.json` privately, once, with the full `run`, `"route": "owner"`, `authorized_ct` equal to the actual CT authorization time after recovery (`YYYY-MM-DDTHH:MM:SS`, local time without offset), and `exclusive` and `verified` both JSON true. Retain the request UTC and evidence. Omit manual order and execution IDs. For this normal delegated watch **never create `$R/emergency`** or select the emergency route.
4. Run `bash "$D/bracket_watch.sh" "$R"` in the foreground under continuous supervision. The read-only loop checks the switch and run, then obtains a fresh complete account view through the drill transport. It saves private state and account reads in `$R/bracket/`. Check the entire DEMO history against PRE and the original entry. Require exactly the two original Working legs for one, unfilled, opposite action, unchanged stop and target terms and common OCO equal to the entry execution ID. Check every new event and signed balance. On `BRACKET INTACT` the loop waits 15 seconds before repeating. If D1 is still open at **19:15 CT**, defer D2 for the evening and keep watching D1. A late reconciliation also precludes D2. Check for `$R/bracket/defer_d2` in D1 before D2-0. Its presence blocks D2 setup and watch startup. Only accept exit 0 with final `BRACKET CLOSED` and independent verification of flat DEMO, zero working orders across instruments, one original leg Filled for one with its matching exit execution, and the original sibling Cancelled with zero fills. No competing entry, FPX, liquidation, manual closer or other new order is allowed. An incomplete read, inconsistent view, lost coverage, guard block or other doubt means STOP. Keep everything, report in the session and ask the owner.
5. Under “Yes, session switches DEMO off (Recommended)” independently verify **no open position and no working order** in a fresh complete DEMO view before every switch-off, including an already disabled D2 row. Recheck all fills, signed balances and non-terminal orders. With tag `d1` or `d2`, deliberately run `bash "$B/session_off/session_off_fe.sh" "$R" "$tag"`. Require a silent guard exit 1 and clear runtime projection before each dispatch, including the separate inspection. The tool checks flatness before disable, `DEMO final observed state: False`, `enabled accounts: []` and `INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off`. Its local `confirm_off.sh` must report `ROW OFF: <tag>`. Require the same run, two matching frozen heartbeat samples at least seven seconds apart, `ALL RUNS STOPPED` and a second complete flat view with zero working orders. Require exit 0 and exactly `SESSION OFF OK: <tag>` with the matching final line in `$R/${tag}_off_result.txt`. Keep the switch and recovery marker through stopped reconciliation. Proceed to normal post checks and settlement below.

Use the sibling session_off, rehearsal_fe, cal_fe and ord_fe tools together. For both row operations preserve every private masked receipt. Any guard block, failure or uncertainty means STOP. Keep everything, report in the session and ask the owner. Never repeat a possible dispatch or use a different tag to bypass a failure. Only after confirmed non-dispatch and resolution under the B6/M4 attempt rules in `$B/cal_fe/RUNBOOK_cal_fe.md` may a fresh, specifically authorized attempt use the next unused suffix (`_r2`, then `_r3`) with all prerequisites rechecked and exact verdicts for that tag.

### Exceptional tools

Only an unexpected or faulted RECOVERY.md §4 emergency permits these tools, and only on a **specific owner request for each action**. Record `$R/emergency` as a private regular file only for that emergency and use `"route": "emergency"` for any emergency handoff. Both withhold PASS and release. Keep the evidence and reconcile actual events independently while stopped. These tools have no role in the normal protected wait. Never strip an intact protective bracket. No blanket consent, restart, HOLD or switch-off decision authorizes them.

- For a specifically requested cancellation, establish exclusive authority, identify the single leftover DEMO order and recheck the independently verified order ID, exact MNQ contract, terms, state and all exposure immediately before dispatch. Set `tool=order_cancel_any.py` and set `order_id` to that decimal ID privately. Use the block below once. Require `RESULT: TERMINAL` and verify that ID's terminal disposition, cumulative and late fills, executions, database totals and sibling independently.
- Recompute the residual. Skip if flat. Only with exclusive authority, one verified MNQ micro and no competing orders may the session run `pos_close_dryrun.py` once on a specific owner request. Set `tool=pos_close_dryrun.py` and `order_id=`. Require `RESULT: DRYRUN, nothing pressed (no open DEMO order)`. Recheck account, instrument, side, quantity, unchanged executions, matching signed balance and zero open orders. Only on a **separate explicit request** may the session run `pos_close_close.py` once with `tool=pos_close_close.py` and `order_id=`. R104 7.10 forbids automatic confirmation. A press cannot yield success. Exit 3 means pending confirmation, exit 2 means unresolved. Leave any dialog untouched. Never retry. Even a no-press flat result needs independent verification. On any press, timeout, failure or doubt STOP. Keep everything, report in the session and ask the owner.

Run this Bash block separately for just the requested job. The drill renderer reads the unchanged rehearsal source, substitutes the verified `__ORDER_ID__` for cancellation, checks the contract before cancellation, and injects validated manual IDs from `$R/history.before.json` into all three private copies as needed. Never edit or dispatch the originals. The sourced `guard_clear` requires exit 1 with empty output and projects the declared runtime plus 90 seconds of transport and 5 seconds of grace. Preserve full masked output without `job_result.py`. Inspect the private receipt even on failure. Require transport and mask success and a single final `[exit 0]` for any successful job. A missing or contradictory verdict means STOP.

~~~bash
# One requested emergency job
(
  set -uo pipefail
  set -C
  umask 077
  . "$D/transport.sh" || exit 78
  case "$tool" in
    order_cancel_any.py) cap=300 ;;
    pos_close_dryrun.py|pos_close_close.py) cap=240 ;;
    *) exit 3 ;;
  esac
  python3 -IB "$D/stage_exposure.py" "$R" "$tool" "$order_id" || exit 3
  job="$R/$tool"
  receipt="$R/${tool%.py}.private"
  job_header_ok "$job" "$cap" || exit 3
  exec 3> "$receipt" || exit 3
  guard_clear "$((cap+95))" || exit 7
  timeout -k 5 "$((cap+90))" bash "$T/job.sh" "$job" "$cap" 2>&1 |
    tr -d '\r' | python3 -I "$MASK" 2>/dev/null | sed -E 's/DEMO[0-9]+/DEMO/g' >&3 || exit 3
  exec 3>&-
  job_ok "$receipt" && [[ "$(grep -c '^\[exit ' "$receipt")" = 1 ]] || exit 3
  [[ "$(grep -c '^RESULT:' "$receipt")" = 1 ]] || exit 3
  case "$tool" in
    order_cancel_any.py) grep -q '^RESULT: TERMINAL (' "$receipt" ;;
    pos_close_dryrun.py) grep -qxF 'RESULT: DRYRUN, nothing pressed (no open DEMO order)' "$receipt" ;;
    pos_close_close.py) grep -qxE 'RESULT: FLAT *' "$receipt" && grep -qxF 'already flat, nothing pressed; final checks follow' "$receipt" ;;
  esac
) || { echo 'STOP. Keep everything, report in the session and ask the owner.'; exit 3; }
~~~

If a manual Market close actually occurred, retain its independently verified `order_id` and `execution_id` strings with the run, route, authorization timestamp and verified exclusive authority in the private emergency handoff record. Reconcile the account, orders, executions and both siblings again. No unused fourth order is accepted. Emergency evidence cannot qualify the drill or authorize D2.

## Stopped reconciliation and release

After the session switch-off passes, run `bash "$D/drill_post.sh" "$R/drill.env"`. A busy POST lock exits nonzero. Require exit 0, a qualifying watch outcome and final `RESULT: ALL CHECKS PASSED` in `$R/post_summary.txt`. Require the saved `reconcile_POST.*` to contain `fee_check_ok=True` and final `[exit 0]`. Require stopped verdict, all runs stopped, disabled row, complete flat views, independent execution and SQLite identity, prices, averages, chronology, fees, an uninterrupted cash-only debit through the open interval and matching final cash in two views 15 seconds apart. No emergency, unexpected HOLD, failed acknowledgment, missing fault, early closure or unresolved shutdown can pass.

The session reviews the arithmetic and history.json. Preserve start and rolled floor. Confirmed profit is settled cash minus start. Add signed gross less 2.00 to pre-model profit and to pre-day P&L separately. Apply NextStatus(profit, false) including PASSED at the evaluation threshold and FAILED at or below floor. Use the correct trading dates. Prepare the complete 17-key format-9 replacement with recoveryRequired zero and pending fields empty. Keep the original account identity locally. Only while verified stopped may the session install the independently reconciled replacement. Reread and compare every installed field before release.

<!-- D8: drill record installer, bot/impl_drillrec/drillrec (I175, review R160 READY), inserted 17 Dec -->
### Install the stopped D1 or D2 record

After the successful POST and independent review above, keep NinjaTrader open on Simulation, the exact DEMO row disabled and all other rows off. Reconfirm flatness and zero working orders. Keep exclusive supervision and the machine idle through verification. Stop on any intervening change. Run the following once in the foreground for this drill. Use the original `$R` under `$D`, with shell tracing off. Never chain this command to a watch, poll or POST.

~~~bash
bash "$B/impl_drillrec/drillrec/record_install_drill.sh" "$R" || exit $?
~~~

**Require exit 0 and exactly `DRILL INSTALL VERIFIED`.** Check the same sole line in `$R/record_install/result.txt`. This confirms the stopped run, the verified archive copy, atomic replacement, matching readback SHA-256 and a second full state read checked against POST. The installer also ran `baseline.py verify` on the record fields from that read. Keep the existing independent `installed.state` read and verification immediately below. Both commands must succeed before any release. A terminal `PASSED` or `FAILED` record requires review and blocks further drill setup.

- For `D1_FLAT` and `D2_FLAT_BRACKET` the switch must be absent. For `D1_OPEN_HELD`, `D1_OPEN_HANDOFF`, `D1_OPEN_UNHELD` and `D2_OPEN_PROTECTED` require the verified normal handoff, bracket exit and same-stem switch still present. D1 requires the acknowledged transition. D2 installs the switch after shutdown. Leave the switch in place for the separate A10 procedure below.
- Allow at least ten minutes clear of guards. The wrapper requires a silent guard exit 1 and projects the runtime before each call. It reserves 600 seconds at the first call and 350 seconds before the write. The writer rechecks the box clock, proof age and NinjaTrader at the commit point.
- Keep `$R/record_install/` private. `before.txt` binds the full run and pending signal to the fresh sample time and marked, expected, log and heartbeat hashes. Its presence alone leaves the outcome unknown. `readback.state` contains the checked record fields and digest. Report only the fixed verdict or STOP reason in the session. Never share names, paths, IDs, hashes, logs or the transport argument.
- The original bytes remain under `Documents\NinjaTrader 8\FastEval50K_archive\drill_<D1|D2>_<EVENING>_<run8>\` as the single same-stem copy with suffix `.txt.marked`. Use the hyphenated CT evening from `drill.env` and the first eight characters of the stopped run. The replacement keeps the original account line on the box, uses UTF-8 without BOM and ends each of the 17 lines with LF. The log and frozen heartbeat still describe the marked stop.

**On any STOP, interruption, extra output, missing receipt or failed independent read or comparison**, keep the row disabled and preserve the switch, active record, archive and all evidence. Withhold release, removal, restart and D2. Report in the session and ask the owner. Never rerun to find out what happened. Wait for any outstanding operation to finish. When dispatch is possible, privately identify the active bytes by comparison with both reference hashes before deciding on any recovery. Exit 2 indicates usage, 7 a guard refusal and 9 another refusal or unconfirmed result.

| Reason after `STOP:` | Action under the stop rule |
|---|---|
| `folder`, `setup` | Check the exact invocation, original run directory, sibling tools, local permissions, idle POST and watch locks and any prior attempt. Preserve any existing receipts. |
| `run`, `route` | Review the environment, dates, full run, fault stamps, qualification, end code, request and handoff. Resolve conflicting authority independently. |
| `stopped` | Reconcile the final state, stopped verdict, predecessor, build, schedule, reservation, signal, frozen heartbeat and all runs. |
| `settlement`, `post` | Review the switch-off receipt, inspection, flat view, successful summary, A10 digest, unique reconciliation, fees, arithmetic, history and replacement. Never edit evidence to pass. |
| `guard` | Check both clocks, protected windows and the 0–120 second proof age. A commit refusal can leave a verified archive with the marker still active. A later read can also be blocked after replacement. Preserve both locations. |
| `nt`, `paths`, `inventory`, `lock` | Check for exactly one running NinjaTrader, redirected Documents, links, extra or missing files, incorrect switch presence and active holders. Never force locks or move a switch. |
| `plan`, `state`, `evidence` | Check transport and masking, the two reference digests, fresh sample times, all POST fields, the full log and unchanged local inputs. Preserve any partial receipt. |
| `proof`, `changed`, `replacement` | Compare the proof inputs, current bytes, heartbeat, log and prospective record against POST. Never construct a proof by hand. |
| `write`, `archive` | Check space, leftover staging files, archive collisions, original and staged hashes and any late file change. Never reuse, rename away or overwrite an archive. |
| `replace`, `install unconfirmed` | Either version may be active. Check the active and archived hashes privately. An unknown digest needs separate stopped reconciliation. |
| `readback`, `verify` | The writer reported success. Treat settlement as unverified. Check the fresh read, record comparison, history, switch and receipt integrity before any further decision. |

**An undo follows only an unexpected STOP: keep everything, report in the session and ask the owner.** Undo before any later run or change to orders, fills, cash or history. Undo restores RECOVERY and blocks startup. It never releases a switch.

1. Outside guards, reconfirm the same disabled row, flat account, zero working orders, exact run, all runs stopped, unchanged log and frozen heartbeat, original switch state and unique unlinked inventory. Check the archive against `marked.sha256` in `before.txt` and the active record against `replacement.sha256`. If the marker is already active, leave it alone. Stop on any other discrepancy.
2. In a reviewed private operation on the box, keep NinjaTrader open and take both existing same-stem `.lock` and `.manual.gate` handles exclusively. Recheck all evidence and hashes under both handles. Save and verify a separate, non-overwriting copy of the current clean record outside the active folder.
3. Copy the untouched archived bytes to a unique create-new temporary file beside the active record. Flush to disk and compare its SHA-256 to the marked digest. Recheck the guard and active digest immediately before `File.Replace`. Verify the restored hash before releasing either handle. Keep the archive, switch, gate, lock, log and heartbeat intact.
4. Obtain a fresh full masked read and verify all 17 original fields, the exact pending signal, unchanged stopped run, log and heartbeat and `ALL RUNS STOPPED`. Leave the row disabled and report the result privately.

**After a successful installation only**, run the independent installed-record check below now.

**Then read and verify the installed record (D1 and D2).** Continue only after `DRILL INSTALL VERIFIED` above. Preserve the original and every installation receipt.

~~~bash
bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$R/installed.state" || exit 3
python3 -I "$D/baseline.py" "$R" verify "$R/installed.state" || exit 3
~~~

If a switch is present, use only the successful summary's A10 argument and the RECOVERY.md §6 release procedure through the drill PowerShell wrapper. Only after successful installation verification does the session set REL to that argument and run `bash "$D/box_ps.sh" "$H/manual_release.ps1" 90 "$REL" > "$R/release.private"`. Require successful transport and release, then verify the matching lock, retained gate, stop, stationary heartbeat over 20 seconds, unchanged digest and removal of only the verified switch under the exclusive lock. Never delete .manual by hand. Missing stop evidence, another unresolved run or failed verification means STOP. Keep the switch and marker, leave the row disabled and withhold restart or further record replacement. Preserve the archived original.

Only after the checks, verified settlement and any required release, the session runs `bash "$B/session_off/session_remove_fe.sh" "$R" "$tag"` for the disabled drill row. Require a silent guard exit 1 with runtime projection before every dispatch, independent 271-row off inspection, frozen heartbeat, `ALL RUNS STOPPED` and a fresh complete flat DEMO view with zero working orders before removal. Only the approved removal job may handle its own removal prompt. Preserve strategy state. Require exit 0 and exactly `ROW REMOVED OK: <tag>`. Check the independent final inventory for 270 rows, zero FastEval50K rows, `enabled accounts: []`, only the disabled VORB Open / MNQ MAR27 DEMO row and final `[exit 0]`. Then run `bash "$D/check_rows.sh" "$R"` and require exit 0 and `No drill rows. All 270 rows off.` Any failure means STOP. Keep everything, report in the session and ask the owner.

## Restore and abort

After every completion run `bash "$D/charts_drill.sh" restore "$R"`. On an abort after chart closure use `bash "$D/charts_drill.sh" abort "$R"` once independent control is established and no STOP is outstanding. A failed close resumes timers on exit. If a close was partial, use abort to recover the workspace too. After controller loss verify the prerequisites below before resuming and checking the originally active timers in timers.before. Never start originally inactive units.

Require both independent chart restorations using saved contracts, exact inventory, paper INDICATOR=1 and still open false, unchanged label digest, no rollover warning, a successful live heartbeat command and fresh post-restore ES and NQ bars. D2 requires the verified process start to match recovery, with the atomic verified_nt_start.txt write and readback completed before any timer resumes. Verify all originally active timers. Require exit 0, CHARTS RESTORED OK and `charts.restored`. A failed restore leaves `charts.failed` and skips automatic cleanup starts. Check for partially resumed units and report in the session. Abort recovery cannot qualify a drill.

### Session receipt after D1-10

Only after verifying **every** D1 verdict, the session records completion once. Verify D1-0 archive, P6 and first PRE, D1-1 charts closed, D1-2 ROW READY, D1-3 enable, D1-4 ARMED, D1-5 qualified trade, D1-6 verified cut, D1-7 recovery, D1-8 qualifying END and original bracket exit, D1-9 session off, POST, flat settlement, installed record, release if applicable, disabled-row removal and P6, and D1-10 restored charts and timers. Keep the private off, removal, POST, installation, release and restoration receipts. The following session command writes `d1_complete.json` with the actual CT time, D1 identity, request if any and all eleven verdicts. Missing evidence or completion at or after 19:15:00 CT precludes admission. A clean late D1 still needs full settlement and restoration.

~~~bash
[[ "$KIND" = D1 && "$D1" = "$R" ]] || exit 3
python3 -IB "$D/monday.py" "$D1" complete D1-0=PASS D1-1=PASS D1-2=PASS D1-3=PASS D1-4=PASS D1-5=PASS D1-6=PASS D1-7=PASS D1-8=PASS D1-9=PASS D1-10=PASS || exit 3
~~~

If interrupted or unexercised, preserve every read, marker and attempted result. Keep any protection and manual switch. Unexpected exposure means STOP. Keep everything, report in the session and ask the owner. Once resolved, reconcile actual fills, orders, postings and record while stopped under RECOVERY.md §§4–6. An exception needs its own stopped review. No inferred success or automatic release. Restore the workspace and repeat on another eligible evening.

## HOLD table

D1 and D2 share one manual HOLD request per CT evening, including the evaluator fallback. Count any `hold.request`, even if dispatch failed or was uncertain. Preserve both run folders and all receipts. Release does not reset the allowance. A failed or uncertain request or exhausted acknowledgment is unresolved. STOP and report the fixed verdict in the session.

**Monday only.** Apply the 2026-12-16 decision “Pre-authorize one more” at D2-0. Only if D1 used its one HOLD request and then fully settled may the session record **one extra HOLD for D2** by hand. Require all of the following before writing either file.

- D1’s `drill_post.sh` exited 0 with `RESULT: ALL CHECKS PASSED` in `post_summary.txt`.
- The DEMO account is flat with no working order. The session has reconciled D1 and verified the installed record.
- The session has released the switch under the stopped reconciliation and release procedure above and removed the disabled row.
- The session has restored the charts and verified all originally active timers per D1-10.

Record at most one allowance and never otherwise. If D1 did not request HOLD, create neither file and keep the shared allowance. If D1 used it and any condition is unmet, defer D2. This decision never permits a retry. No tool or script creates either file.

In the fresh D2 folder the session records `$R/owner_extra_hold.decision.txt` with the decision date and verbatim label beside `$R/owner_extra_hold.ok`. Use regular non-symlink files. The allowance must have one newline-terminated line `authorize_extra_hold=D2 <EVENING> <D1-request-UTC>` using the CT evening `YYYY-MM-DD` and the exact UTC timestamp `YYYY-MM-DDTHH:MM:SSZ` from D1’s `hold.request`. Enter these commands by hand only after verifying every condition above. Stop on any error or collision and preserve both folders.

~~~bash
[[ "$D1" = "$D/run_D1_${EVENING//-/}" ]] || exit 3
[[ "$KIND" = D2 && "$EVENING" = 2026-12-21 && "$R" = "$D/run_D2_${EVENING//-/}" ]] || exit 3
[[ -f "$D1/hold.request" && ! -L "$D1/hold.request" ]] || exit 3
grep -qxF 'RESULT: ALL CHECKS PASSED' "$D1/post_summary.txt" || exit 3
request="$(cat "$D1/hold.request")" || exit 3
[[ "$request" =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$ ]] || exit 3
[[ "$(TZ=America/Chicago date -d "$request" +%F)" = "$EVENING" ]] || exit 3
(set -C; printf '%s\n' '2026-12-16 Pre-authorize one more' > "$R/owner_extra_hold.decision.txt") || exit 3
(set -C; printf 'authorize_extra_hold=D2 %s %s\n' "$EVENING" "$request" > "$R/owner_extra_hold.ok") || exit 3
~~~

Before chart closure check `python3 -I "$D/hold_request.py" "$R" "$KIND" "$EVENING"` and require exit 0. Setup and watch startup recheck availability. Both watch dispatch paths check and reserve under the same lock. If blocked after enable, authority is unresolved. STOP and maintain independent supervision.

| Condition | Trigger |
|---|---|
| START, PRE_STATE | Failed enable attempt, qualification timeout or baseline discrepancy. |
| BLIND, STALE, RUN | Three unusable observations including D1 outage state reads, two stalled exposed audits or a changed run. |
| EXPOSURE, ORDER, EXECUTIONS, FPX_AFTER_FAULT | Unexpected position, identity, terms, competing order or new FPX including terminal orders. |
| ENTRY_TIME, ENTRY_STUCK, MISSED | Early, late, pending or missing entry. |
| NO_STOP, ORPHAN, LATE_EXIT | Unprotected position, closing requests without exposure, or open views at least 20 seconds apart after EXIT_LATEST without injection. |
| FAULT_TIMEOUT, END_BY | Fault exceeds the limit or observation misses the deadline. While recovery owns the operation, report unresolved without dispatching HOLD. |
| D1_OPEN_HANDOFF, D2_OPEN_HANDOFF | Optional handoff only for verified open outcomes. Require D1 acknowledgment or D2 shutdown and verified installation. |
| Evaluator error | Only after an enable attempt, with an available evening allowance and no request in this run, issue one fallback HOLD. Record unresolved authority without retry. Before an attempt make no request. |
