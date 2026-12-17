# FastEval50K v43 and v44 supervised Simulation drills

Run D1 and D2 on separate eligible evenings after calibration and ordinary simulated sessions reconcile. Use only the owner's DEMO account on Simulation. One MNQ micro, DrillOnly, MaxMicros 1, evaluation mode, Strategy quantity and PerEntryExecution brackets. Every chart reference to Live means the capture indicator mode. Never select a live trading connection.

## Paths, controls and evidence

Set these local shell variables in the operator session.

~~~bash
D=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/drills
H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
C=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe
umask 077
~~~

Use the drill wrappers. Every UI job goes through job.sh with a positive first-line # timeout=N. Every rendered PowerShell payload must be under 8,100 UTF-16LE base64 characters. Apply mask.py and `sed -E 's/DEMO[0-9]+/DEMO/g'` before storage. Keep full masked strategy reads and account details private to the evaluators. Report only approved counts, times, flags and verdicts. Suppress even malformed-line excerpts from runs_check.py. Never print account identities, window contents or NinjaTrader log lines. Never access keys, upload credentials, send desktop notifications or force-kill processes.

Require box/guard.sh exit 1 immediately before each dispatch. Exit 0 blocks work. An error, or a runtime reaching the protected period, also blocks dispatch. The current CT windows are weekdays 06:25–06:45, 07:25–07:45 and 08:10–08:30, and Saturday 09:55–10:20. Recheck that schedule before use. Active timer management is separate from ATS_UPKEEP_QUIET=1.

## Preconditions on each evening

| Step | Required evidence |
|---|---|
| P1 | Verify the installed v43 or v44 build (set `BUILD` to match) and loaded MVID, prior reconciliation and complete shutdown. Use the approved strategy state reader through the drill PowerShell wrapper. Require the complete runs check, a single same-stem 17-key format-9 evaluation record, FundedVersion 10, empty status and pending fields, recoveryRequired 0, no manual switch, flat account and no working orders. Preserve the start balance and the prior history archive. |
| P2 | Confirm the owner decisions and access. Obtain separate D2 consent that evening and use D2-0 only. |
| P3 | Use the saved complete startup read from the relevant prior run, captured before any planned fault. Run `python3 -I "$C/diag_conn.py" "$PRIOR_STARTUP" "$PREV_RUN"` with the run prefix and require exit 0. For v43 also require `CONNECTING AT START: no`. On v44 a `yes` with exit 0 identifies the deferred startup pair with both live services Connected and one clearance. A full later history includes the planned reconnect. |
| P4 | Use a Sun–Thu evening, DAY equal to the following trading date, outside holidays. Confirm guard clear, no competing box work, BOXCTL_OFF present, ats-boxctl.timer inactive, controller service idle, runner count zero, runner stop flag present and active desktop. Reserve enough time for recovery. The drill never stops or resumes the controller timer. |
| P5 | Save workspace changes before closing anything. Confirm preservation with the owner and record it below before permitting the unsaved-workspace warning. Verify the 5-minute ES MAR27 AtsRangeForecastLabel(0815 CT) and exactly one 1-minute ES and one NQ MAR27 AtsOwnResultCapture in Live mode with the correct roots. |
| P6 | Require `bash "$D/check_rows.sh" "$R"` to confirm 270 rows off and no prior drill class or row. Only the expected VORB Open row may remain on DEMO, disabled. |
| P7 | Require all eight offline suites to pass. Owner present throughout, with a tested independent route to inspect and control orders and exposure during disconnection or downtime, plus local login capability. Defer if unavailable. |

## D1-0 or D2-0 · Fresh evening and consent

At about 17:45 CT choose KIND=D1 or KIND=D2. Create the directory once. Stop on any error or collision.

~~~bash
EVENING="$(TZ=America/Chicago date +%F)"
R="$D/run_${KIND}_$(TZ=America/Chicago date +%Y%m%d)"
mkdir "$R" || exit 3
~~~

Only after explicit owner consent **for this evening's NinjaTrader restart**, record D2-0 with the following exclusive creation. Skip this block entirely on D1. Both D2 entry points require this precise timestamp, the correct kind and evening, and a regular non-symlink marker. A future timestamp is invalid.

~~~bash
(set -C; printf 'consented_ct=%s\n' "$(TZ=America/Chicago date '+%F %T')" > "$R/owner_restart_consent.ok") || exit 3
~~~

After the workspace is saved and the owner confirms independent supervision through recovery, record the two confirmations.

~~~bash
(set -C; printf 'preserved_ct=%s\n' "$EVENING" > "$R/workspace_saved.ok") || exit 3
(set -C; printf 'supervised_ct=%s\n' "$EVENING" > "$R/owner_recovery.ok") || exit 3
~~~

Write `$R/drill.env` using one unquoted assignment per line. Substitute the actual dates, run, module, verified fees and balances. The sample amounts illustrate a roll. Use DRILL_KIND=D2 and FAULT_MAX_SEC=600 for D2. Choose PREV_ROUTE=post_drill after a reconciled prior drill or ordinary after an ordinary session. The two date examples are illustrative. Respect the winter UTC−6 and MAR27 limits in DELTA.

~~~text
DRILL_KIND=D1
EVENING=2026-12-20
DAY=2026-12-21
PREV_RUN=<prior-run-id>
PREV_ROUTE=ordinary
MVID=<verified-module-guid>
BUILD=v43
H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
DH=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/drills
START_BALANCE=50565.08
PRE_FLOOR=-1874.50
PRE_CONFIRMED_PROFIT=125.50
PRE_MODEL_PROFIT=125.50
PRE_DAY_PNL=0.00
PRE_CASH=50690.58
BASE_EXEC=7
DRILL=18:30
DRILL_SIDE=1
HOLD_MIN=10
VERIFIED_RT=1.88
CASH_ONLY=0.94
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

For a different entry time shift every dependent deadline and preparation step by the same offset as Q2 specifies. Base EXIT_LATEST on the authorized hold plus five minutes. Preserve signed side, verified posting model and entry debit. Use CASH_ONLY=-1 for execution-reported fees. Unverified posting cannot qualify.

For history beyond the fixed five executions and nine orders, supply the preceding independently reconciled archive as `history.before.json`. Match the order_terms and exec_terms maps in the approved archive to the database on every term including quantities, dates, prices, averages and charges. Include manual_ids as a map from independently recorded manual closing order IDs to their execution IDs. For a prior drill use its verified history.json. For ordinary sessions prepare these maps from the archived reconciliation evidence, never from the new PRE being tested. Missing or changed history blocks qualification.

~~~bash
bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$R/prior.state" || exit 3
python3 -I "$H/runs_check.py" "$R/prior.state" >/dev/null 2>&1 || exit 3
bash "$D/drill_reconcile.sh" PRE "$R/drill.env" - || exit 3
bash "$D/check_rows.sh" "$R" || exit 3
~~~

Keep pre_first.json immutable. Use its cash and execution count and the reported startup values in drill.env before proceeding. If lastEod is earlier than DAY, set floor to max(old floor, min(old confirmed profit − 2000, 100)), confirmed and model profit to cash minus fixed start, and daily P&L to zero. On the same date retain floor, model and daily P&L. Reject a later date. The second PRE must match this rolled expectation and the entire first account snapshot.

## Common steps D1-1 through D1-5 and D2-1 through D2-5

1. Around 17:55 run `bash "$D/charts_drill.sh" close "$R"`. It records timers.before, stops only active paper and forward timers, verifies services idle, saves contracts.before and the write-once paper_labels_before.sha256, checks the three indicators, closes only verified windows and independently inventories zero. Require CHARTS CLOSED OK. Never repeat close over saved evidence.
2. Set shell arguments from the completed drill.env. Use tag d1 or d2. At 18:00 create the disabled row with `bash "$D/row_setup_drill.sh" "$tag" "$START_BALANCE" "$DRILL" "$DRILL_SIDE" "$HOLD_MIN" "$VERIFIED_RT" "$CASH_ONLY" "$R"`. Require ROW READY and the expected one-micro settings.
3. At 18:06–18:12 start `systemd-run --user --unit=ats-drill-watch --collect bash "$D/drill_watch.sh" "$R/drill.env"`. Wait for the current START finding and active watch. On NOSTART do not enable. Run `bash "$D/enable_drill.sh" "$tag" "$R"` once. Publish enable.ok in R only after ROW ON and inspection of all 271 rows. Otherwise publish enable.failed and inspect independently. Only the exact documented notice may be acknowledged in that interruption branch. No rollback click is allowed.
4. Before START_BY require clean_restart PASS with a new run, loaded build, healthy advancing audits, the scheduled settings and clean connection history. Save the complete accepted startup read. Require second PRE in pre_baseline.json and the same complete flat account IDs, terms and cash. Check ARMED.
5. Observe the entry. Require one open micro of the chosen side, an identified entry execution, matching marked pendingSignal and trading date, healthy advancing heartbeat and zero competing requests. The stop is Stop Market ten points adverse, target Limit twenty points favorable. Both must be Working for one, unfilled, opposite action, same OCO equal to entry execution ID. The first qualified IDs must persist. Wait 90 seconds of continuous qualification and the current ready_for_fault.txt. A bad read or interrupted qualification withdraws READY. Authorization ends at the strategy deadline. Before injection the wrapper waits for the watch to finish the account job and acknowledge the pause, then rechecks kind, date, run, READY and deadline.

GTC is configured. Observe independently whether NinjaTrader or Simulation preserves, fills or cancels either leg. v43 State.Terminated sends no close or cancellation instruction. If a bracket fills before actual disconnection or shutdown, skip further injection, record PRE_FAULT_CLOSED and use the interrupted procedure below.

## D1 · Supervised connection cut

**D1-6.** While the owner supervises the independent recovery route run `bash "$D/drill_conn.sh" cut "$R"`. The command confirms Simulation connected, arms cleanup, records dispatch, verifies disconnection, sleeps CUT_DURATION_SEC from confirmation and verifies the duration. The watch pauses account UI and continues private state reads. Require at least one complete advancing heartbeat pair acquired inside the verified outage, held, validated, state healthy, recovery required and manual hold false.

**D1-7.** The same command polls and reconnects only confirmed disconnected Simulation, including after an interruption. Keep the independent route staffed through late-click risk. Require fresh verification, cut_start.txt, cut_verified.txt, cut_end.txt and fault_ended.txt, no fault_failed.txt and elapsed time within FAULT_MAX_SEC. Standalone `bash "$D/drill_conn.sh" connect "$R"` is recovery only.

Require d1_check PASS. The two primary HOLD reasons are “connection lost, orders <status>, prices <status>” and “order or price connection unavailable”. Both require the full reconciliation and no-new-entries suffix. The evaluator checks the exact v43 wording privately. The adverse order or price event and primary HOLD must follow entry during the fault. Accept the connection-loss or timer-first unavailable HOLD. Require final reported and live order and price states all Connected, deferred false and a corresponding later AuditReconnect diagnostic. Generation may exceed one. Require the 15-second protection fault when exposure persists, and the scheduled exit intent and waiting-for-ownership decision when open past the recorded drill deadline. Check the 60-second cash fault against actual booking and elapsed time. A server execution may have no callback replay. Reject unauthorized cancellations and all FPX submissions including null and uncertain returns.

**D1-8.** For D1_FLAT verify the original fill and sibling. For D1_OPEN_HELD or D1_OPEN_UNHELD require a fresh account view started at or after EXIT_LATEST, intact original pair and exclusive handoff under the procedure below.

**D1-9.** Complete stopped reconciliation and release below. **D1-10.** Restore charts and timers.

## D2 · Consented platform restart

**D2-6.** After checking D2-0 and READY run `bash "$D/nt_restart_drill.sh" restart "$R/drill.env"` once. The shared recovery lock covers shutdown through recovery. Require one original process, active desktop, idle controller, runner zero, stop flag and a 64-hex DLL digest. Only one new exact allowlisted exit dialog and unique enabled Yes may be answered. Leave any other prompt untouched and report a fixed refusal. Any owner-directed departure is exceptional. Never force an exit.

**D2-7.** The wrapper probes for verified zero, captures a complete offline stopped snapshot, waits RESTART_DOWN_SEC and recovers Simulation with the runner stopped. The owner completes any login locally. On an ambiguous exit, even a timeout or failed offline read, recovery continues if zero is verified. Unknown process count requires immediate owner intervention and no duplicate launch. Standalone `bash "$D/nt_recover_drill.sh" "$R"` is consented recovery only.

**D2-8.** Require a later process start, identical valid digest, runner still stopped, Simulation connected, disabled row and successful d2_check. Compare the same marked reservation, graceful stop and completed validated frozen heartbeat with the offline snapshot. No unexpected HOLD, safety fault, FPX or subsequent startup is acceptable. A refused or observation-only startup needs its own run, marker, shutdown and authority evidence.

**D2-9.** For D2_FLAT_BRACKET verify original bracket fill and sibling. For D2_OPEN_PROTECTED establish exclusive control below. A stopped instance cannot acknowledge a new switch.

**D2-10.** Complete stopped reconciliation and release below. **D2-11.** Restore charts and timers, including the verified start timestamp.

## Handoff and emergency procedure for both evenings

1. Follow RECOVERY.md §§2–4. Establish one operator with exclusive authority. Inspect all orders, executions and signed positions across instruments independently. Keep direct access during any lost connection or platform downtime. For D1 verify the running instance acknowledged the single switch request with handoff_ack --marked --drill-fault d1 and its request UTC. For D2 require a disabled row, verified shutdown, ALL RUNS STOPPED, matching frozen heartbeat and switch present. A frozen heartbeat alone proves no shutdown. If automatic handoff is disabled, the owner independently performs and verifies the appropriate handoff. Check for a previous request first. Only on express request, use the approved manual_on.ps1 once through the drill PowerShell wrapper with private output, and keep the request UTC and verification with the handoff record. Never retry an uncertain request.
2. Resolve outstanding entry remainders, platform liquidation, FPX and protective requests first. Verify terminal results, cumulative and late fills and both OCO siblings. A pending cancellation remains live. Recompute signed positions and recheck every view after each event.
3. Only on a genuine §4 need and a specific owner request, record an emergency marker in R. Substitute the independently verified order ID into the `__ORDER_ID__` placeholder in a private staged copy of order_cancel_any.py. Check the account, terms and state again. Invoke once through the guarded and masked UI transport, verify transport and final job status, then verify that same ID's terminal disposition, fills, executions and sibling. Keep any ambiguity under independent supervision.
4. Recompute the residual. Only with exclusive authority and no competing orders may the designated operator run pos_close_dryrun.py and, on a separate explicit request, pos_close_close.py once. Use the same transport and checks. Require the exact account, instrument, side and quantity and one recognized confirmation. Exit 3, a pending confirmation or any uncertainty requires independent inspection. Never automatically retry.
5. **Only the owner switches the row off.** Verify inspection off, stopped evidence, explicit flatness, all signed positions and absence of surviving orders again after switch-off. Keep the switch and recovery marker through stopped reconciliation.

For an independent handoff or manual closer keep `handoff.json` in R. Record run, route (owner or emergency), authorized_ct as a full CT ISO timestamp, exclusive and verified as JSON true only after independent verification. Record order_id and execution_id strings from the independently observed manual Market close when present. Retain the supporting authority and terminal evidence privately. No unused fourth order is accepted.

## Stopped reconciliation and release

Run `bash "$D/drill_post.sh" "$R/drill.env"`. Require exit 0, ALL CHECKS PASSED and a qualifying watch outcome. Require stopped verdict, all runs stopped, disabled row, complete flat views, independent execution and SQLite identity, prices, averages, chronology, fees and matching final cash in two views 15 seconds apart. No emergency, unexpected HOLD, failed acknowledgment, missing fault, early closure or unresolved shutdown can pass.

Review the arithmetic and history.json with the owner. Preserve start and rolled floor. Confirmed profit is settled cash minus start. Add signed gross less 2.00 to pre-model profit and to pre-day P&L separately. Apply NextStatus(profit, false) including PASSED at the evaluation threshold and FAILED at or below floor. Use the correct trading dates. Prepare the complete 17-key format-9 replacement with recoveryRequired zero and pending fields empty. Keep the original account identity locally. Only while verified stopped may the owner install the independently reconciled replacement. Reread and compare every installed field before release.

~~~bash
bash "$D/box_ps.sh" "$H/state_read.ps1" 90 "" > "$R/installed.state" || exit 3
python3 -I "$D/baseline.py" "$R" verify "$R/installed.state" || exit 3
~~~

If a switch is present, use only the successful summary's A10 argument and the owner-directed RECOVERY.md §6 release procedure through the drill PowerShell wrapper. Only on the owner’s express request after successful verification, set REL to that argument and run `bash "$D/box_ps.sh" "$H/manual_release.ps1" 90 "$REL" > "$R/release.private"`. Require successful transport and release, then verify the matching lock, retained gate, stop, stationary heartbeat over 20 seconds, unchanged digest and removal of only the verified switch under the exclusive lock. Never delete .manual by hand. Missing stop evidence, another unresolved run or failed verification means keep the switch and marker, leave the row disabled and withhold restart or further record replacement. Preserve the archived original. The owner removes the disabled row by hand. Run `bash "$D/check_rows.sh" "$R"` for read-only fp_5_remove_old_check.py confirmation.

## Restore and abort

After every completion run `bash "$D/charts_drill.sh" restore "$R"`. On any abort after chart closure use `bash "$D/charts_drill.sh" abort "$R"` once independent control is established. A failed close resumes timers on exit. If a close was partial, use abort to recover the workspace too. After controller loss the owner must independently ensure the originally active timers in timers.before are restarted and verified. Never start originally inactive units.

Require both independent chart restorations using saved contracts, exact inventory, paper INDICATOR=1 and still open false, unchanged label digest, no rollover warning, a successful live heartbeat command and fresh post-restore ES and NQ bars. D2 requires the atomic verified_nt_start.txt write and readback. Verify all originally active timers before considering restoration complete.

If interrupted or unexercised, preserve every read, marker and attempted result. Establish independent control, resolve exposure and reconcile the actual fills, orders, postings and record while stopped under RECOVERY.md §§4–6. An exception needs its own stopped review. No inferred success or automatic release. Restore the workspace and repeat on another eligible evening.

## HOLD table

The watch requests at most one manual switch per evening. A failed or uncertain request or exhausted acknowledgment is unresolved. Report fixed verdicts and maintain direct owner supervision.

| Condition | Trigger |
|---|---|
| START, PRE_STATE | Failed enable attempt, qualification timeout or baseline discrepancy. |
| BLIND, STALE, RUN | Three unusable observations including D1 outage state reads, two stalled exposed audits or a changed run. |
| EXPOSURE, ORDER, EXECUTIONS, FPX_AFTER_FAULT | Unexpected position, identity, terms, competing order or new FPX including terminal orders. |
| ENTRY_TIME, ENTRY_STUCK, MISSED | Early, late, pending or missing entry. |
| NO_STOP, ORPHAN, LATE_EXIT | Unprotected position, closing requests without exposure, or open views at least 20 seconds apart after EXIT_LATEST without injection. |
| FAULT_TIMEOUT, END_BY | Fault exceeds the limit or observation does not finish by the watch deadline. |
| D1_OPEN_HANDOFF, D2_OPEN_HANDOFF | Optional handoff only for verified open outcomes. Require D1 acknowledgment or D2 shutdown and verified installation. |
| Evaluator error | Only after an enable attempt and with no previous request, issue one fallback HOLD. Record unresolved authority without retry. Before an attempt make no request. |
