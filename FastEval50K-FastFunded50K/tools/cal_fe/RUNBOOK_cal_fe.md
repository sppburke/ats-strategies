# FastEval50K first one-micro calibration on DEMO (simulated): runbook cal_fe v2 (16 Dec 2026)

All times US Central (CT). DEMO is NinjaTrader's simulated account; nothing here touches a live account or real money.
C = `bot/cal_fe`, H = `bot/rehearsal_fe` (the next-install tools: R127-approved tools with the rename and the class switch,
review R138), CH = `bot/cal_fe/tools` (calibration copies of state_eval.py, demo_reconcile2.py, reconcile.sh with R139 E2's
overnight-timeout predicate and detailed reconciliation evidence in the run folder), I = `bot/install_fe`, J = `bash /mnt/data/orderflox-research/box/a7/job.sh
<script> <timeout>` through the key mask and `sed -E 's/DEMO[0-9]+/DEMO/g'`; SR/SE as in RUNBOOK_fe.md. Box output is never shown
unmasked; NinjaTrader log lines are never printed (counts, times and verdicts only).

v2 = v1 (reviewed by R139: READY AFTER FIXES) with R139's required fixes S1-S8, E1, E2 and notes 1-7 applied by the session and
confirmed by the offline tests (owner, 16 Dec: "Make sure to avoid review churn": no further review round). v1 files are kept as
`*.v1_reviewed_r139`.

## The owner's decisions this runbook follows (verbatim, AskUserQuestion)

- 15 Dec ~21:50: "Yes, first ready evening (Recommended)": run the calibration on the first evening when everything it needs is
  approved and that build's flat tests have passed, without asking again; report; the purchase still waits.
- 16 Dec ~07:27, "Auto watch, you switch off (Recommended)". The watch monitors the trade and can request an emergency HOLD.
- 16 Dec ~21:00, "Yes, session switches DEMO off (Recommended)" supersedes the switch-off assignment for DEMO only.
  The session switches off the calibration row on Thu 17 Dec around 18:50 after END, the one-micro row on Mon 21 Dec
  and the multi-micro row on Wed 23 Dec after their respective 14:35 checks. Each requires a fresh flat account view
  with zero working orders. Live and VPS actions remain the owner's.
- 16 Dec ~21:00, "i wnat you to do everything; i don't care when, whenever you want to do it". The session also removes
  the disabled calibration row at M4 and the disabled one-micro row on Monday before the drills.
- Report in the session only. No desktop or push notifications.
- 16 Dec ~07:27: "One more round, then calibrate (Recommended)": build v40 (R135's items), then run the DEMO calibration on the
  newest build even if its review lists new rare-case items; reviews continue; full approval before any real money.
- Configuration (R124 section 4, R135/R137 section 4.3): 18:30 bar, long, MaxMicros 1, DrillOnly, stop 40 / target 80 ticks, hold
  10 minutes, CostPerMicro 2, VerifiedRoundTurn -1, CashOnlyEntryPerMicro -1, starting balance 50,565.08 (`row_setup.sh cal`).

## What may and may not happen automatically

- Watchers observe and report. They never switch off, remove rows, cancel, close, submit orders, release switches or
  answer dialogs. Keep the existing calibration watch rule for ONE emergency manual HOLD request on a listed condition
  (`manual_on.ps1`, RECOVERY.md section 2). State reads, complete account views, state_eval verdicts and the pre-drill
  flat reconciliation may run automatically. The Friday fallback only checks and reconciles.
- R139 S8: a manual HOLD blocks subsequent strategy-authored order actions, including timed and emergency exits. Earlier requests,
  attached orders, OCO handling and platform actions can still affect exposure. Protection, flatness and exclusive authority remain
  unverified until independently established. Keep the switch installed.
- The session deliberately runs B6 and M4 under supervision. Never schedule either tool or invoke it from a watcher,
  poll or the B8 chain. Require exit 0 and the exact success line at each step. Keep all masked receipts, including
  failures. A guard window, error, missing evidence or any doubt means STOP and Emergency. Never retry a click blindly.
- B2 still uses `C/enable_cal.sh`. Its job `C/fp_3_enable_cal.py` refuses rollback switch-off (R139 note 5).
  At switch-on only the documented Order Confirmation notice may be acknowledged with `conf_ok.py` (R139 note 6).
  Only the reviewed M4 removal job may confirm its own removal prompt. Never use `dialog_confirm.py`.
- No automatic cancellation, closing or switch release. On Thursday the session must never cancel or close without
  the owner's answer. Follow RECOVERY.md sections 3-5 only on that answer. Preserve the section 6 release rules.

## Preconditions (all; each written into LOG.md with its evidence before B1; otherwise no calibration this evening)

Use Thursday's flat-test shell with `B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot`,
`C="$B/cal_fe"`, `H="$B/rehearsal_fe"`, `I="$B/install_fe"` and `CH="$C/tools"`.

| # | Precondition |
|---|---|
| P1 | Thursday's calibration build v44 is installed with `"$I/install_fe.sh"` (steps 1-12 passed, the evaluation regressions identical). |
| P2 | That build's flat tests A2-A13 (RUNBOOK_fe.md) passed this evening or an earlier one, with no A-abort and no other start since. The A11 verdict gives PREV_RUN (its run) and PREV_ROUTE r2 (A12 stopped it). |
| P3 | For A4 and A11, set `SR_FILE` to each complete startup read in turn. Require no startup HOLD and exit 0 from `python3 -I "$C/diag_conn.py" "$SR_FILE"` for each. On v44, `CONNECTING AT START: yes` with exit 0 is acceptable under C4 below. Unknown (exit 2) or a connection problem (exit 3) fails P3. B3 checks the scheduled start. |
| P4 | Reviews: R138 accepted the next-install tools; R139's required fixes are applied (v2) and the offline tests pass (`python3 "$C/tests/test_cal_eval.py"`, `bash "$C/tests/test_watch_e2e.sh"`, `bash "$C/tests/test_morning.sh"`); the build's code review is complete. Under the owner's rule, new rare-case items in that code review do not stop the calibration; an item likely on the calibration's normal path goes to the owner first (R137: triaged 16 Dec 08:35, none). |
| P5 | No guard window; `results/BOXCTL_OFF` present (the back-test runner stays off); no other box job planned 18:00-19:00; the agent session present from B1 until the watch has the switch-on result. |

### Thursday recovery qualification (v44)

For the Thursday 17 Dec 2026 reopen at 17:00 CT, use trading date **2026-12-18** for all four record dates and reconciliation.
These instructions supersede the older date, build, module comparison and scheduled-start qualification in RECOVERY.md.
Match `FastEval50K v44, module <GUID>, Calculate=OnBarClose` in Analyzer and live Output and once immediately before each
`startup` in the account log. Use the loaded Analyzer MVID seeded by Thursday's first pinned A1 attempt in
`"$I/10_loaded_mvid.txt"`. The on-disk DLL ID in `05_mvid.txt` cannot establish the loaded module.

**C4 applies to every v44 start, including the scheduled drill.** Require fully connected reports except for a
`Connecting/Connecting` pair with `deferred=True` before the first timer sample begins. The original account and connection
must remain bound, both live services must be `Connected` and there must be no prior loss. Repeated qualifying reports share
one deferral. If deferred, require exactly one `connection confirmed, deferred update cleared` from the successful first timer
check before order activity or stop. A healthy callback alone cannot clear it. Reject a clearance without a deferral, extra
or late clearance, renewed deferral, any adverse update during or after sampling, unavailable services or startup HOLD.

## Steps

Prepare B0 for 18:00 CT. Complete B0 and B1 by 18:05. Start B2 at 18:06 and qualify B3 by 18:24:30.

| # | When | Who | Command | Pass |
|---|---|---|---|---|
| B0 | before B1, by 18:05 | session | Set `R="$C/run_$(TZ=America/Chicago date +%Y%m%d)"` and run `umask 077` and `mkdir "$R"`. Write `"$R/cal.env"` using the template below. Run `python3 -IB "$C/check_env.py" "$R/cal.env"` and the identity checks below. | Require a new folder and exit 0 on every check. On any failure STOP before the chain or B1. |
| After B0 | before B1 | session | Start the chain with the run directory using `systemd-run --user --unit=ats-chain-b8 --collect bash "$C/chain_b8.sh" "$R"` | Chain waits for B7 |
| B1 | by 18:05 | session | `bash "$H/row_setup.sh" cal 50565.08 18:30 1` | `ROW READY (disabled): cal` |
| B2 | 18:06 | session | Start the watch and schedule Friday's fallback, wait for START, then enable and signal the result in the order below. | `ROW ON: cal` and `"$R/enable.ok"`. A failed or missing result by START_BY triggers HOLD START. No automatic switch-off. |
| B3 | by 18:24:30 | watch | State read and `"$CH/state_eval.py"` clean_restart with the full A11 run, route r2, drill 18:30, loaded MVID and v44. Then `"$CH/reconcile.sh" FLAT 2026-12-18` (one retry) and complete account views. | Clean start PASS (run R3), RECONCILED, every view flat, no working order, 5 executions, cash 50,565.08. Otherwise HOLD START or PRE_STATE. |
| B4 | 18:27-18:55 | watch | state read and complete account view alternately (one cycle about 30 s), each command bounded by the next deadline | no HOLD condition (table below) |
| B5 | after the exit, before 18:55:00 | watch | `"$CH/state_eval.py"` cal_done on a fresh state read for R3, only while the latest complete view is flat with one entry and one exit | Normal end before END_BY |
| B5a | at `FINDING_cal_*_END` on Thursday | session | Report immediately in the session with outcome, code, counts and times only. Expect `<date> <time> CT calibration watch: NORMAL: ...` or `<date> <time> CT calibration watch: HELD ...`. Match the payload with `state.json` end and check the HOLD status. Act when END arrives, even before 18:50. Follow Emergency immediately for HELD or any HOLD, ERROR or TIMEOUT finding. | Outcome reported in the session |
| B6 | Thu 17 Dec ~18:50, only after END and B5a | session | With no outstanding uncertainty, run `bash "$B/session_off/session_off_fe.sh" "$R" cal_b6`. Require a fresh complete DEMO view with zero positions and zero non-terminal orders before switching off. | `SESSION OFF OK: cal_b6` requires `ROW OFF: cal_b6`, a fresh full state read with `ALL RUNS STOPPED` and a second complete flat view with no working orders. On STOP follow Emergency. |
| B7 | Thursday evening after B6 passes | session | Require exit 0. Run `bash "$C/cal_morning.sh" "$R/cal.env"` and read `tail -n 1 "$R/morning_summary.txt"`. Require row off, stopped checks, a flat account with no working orders and CAL reconciliation as detailed below. | Final summary line must be `RESULT: ALL CHECKS PASSED`. A missing summary, any other verdict or a script exit alone cannot authorize B8. |
| B8 | after B7 passes | chain and session | Check the independent evidence review verdict before using any calibration figure. Review observations, verdicts and the full masked execution and order rows in `"$R"`, checking commissions and cash by hand against the database (BACKLOG item 4). | Require an affirmative B8 evidence verdict. The runner's exit status alone is insufficient. |
| M4 | only after an affirmative B8 verdict | session | Run `bash "$B/session_off/session_remove_fe.sh" "$R" cal_m4`. Verify the row is off, every run stopped and DEMO flat with no working orders before removal. Preserve strategy state. | Require `ROW REMOVED OK: cal_m4`. The independent `fp_5_remove_old_check.py` must show 270 rows, zero FastEval50K rows, `enabled accounts: []`, only the expected disabled VORB Open / MNQ MAR27 DEMO row and final `[exit 0]`. |

**Only after M4 passes**, follow `bot/impl_recswap/recswap/RUNBOOK_record_swap.md` for the separately authorized
calibration record swap. Leave the tool in place. Run `bash recswap/record_swap_fe.sh cal_recovery_20261218`
from `bot/impl_recswap` after meeting the swap runbook's prerequisites. If unavailable or uncertain, stop and report in the session.

### Session receipts and attempts

Use the sibling `session_off`, `cal_fe`, `ord_fe` and `rehearsal_fe` directories together. B6 and M4 require
a silent guard exit 1 and enough time outside the protected windows for each bounded step.
For all calibration attempts require the normal END for R3 in `$R/state.json` with no watch HOLD.
B6 takes a guarded pre-disable state read (`<tag>_off_prestate.txt`). Both heartbeat samples must
name R3 before disable and again in the frozen read. M4 checks R3 in the stopped read before
removal. It also requires the accepted B7 summary for R3 and the single affirmative final
`RESULT: FEE MODEL VERIFIED:` line with all three values in `W/reports/R149_cal_evidence.md`.
B6 checks
`DEMO final observed state: False`, no enabled accounts, the full 271-row inspection verdict and
`ROW OFF: <tag>`. It then requires both box times at least seven seconds apart, identical complete heartbeat
samples, all runs stopped and the fresh second flat view. Only then does it save `$R/<tag>_off_result.txt`
ending in `SESSION OFF OK: <tag>`. Keep all receipts private.

For B6 or M4, only after a confirmed STOP **before any dispatch** of the change and after the owner has
resolved the cause, repeat all prerequisites and fresh checks with a new attempt tag in the same directory.
Use `<tag>_r2`, then `<tag>_r3`, in increasing order. For example, run
`bash "$B/session_off/session_off_fe.sh" "$R" cal_b6_r2` and require `SESSION OFF OK: cal_b6_r2`.
For M4 use `cal_m4_r2` and require `ROW REMOVED OK: cal_m4_r2`. Preserve every attempt, never reuse or overwrite
receipts and make no blind retries. If disable or removal could have started, follow Emergency and establish
the actual state with the owner. Never issue another change to obtain a receipt.

### B0 environment

Write `"$R/cal.env"` with one unquoted `KEY=value` per line. On Thursday replace both placeholders, including the angle
brackets, with the full run ID from A11's passing verdict and the loaded Analyzer GUID from `"$I/10_loaded_mvid.txt"`.
The watch requires the production H and CH folders, today's evening date, the next trading date and a fresh run folder.

```
EVENING=2026-12-17
DAY=2026-12-18
PREV_RUN=<FULL_A11_RUN_ID>
PREV_ROUTE=r2
MVID=<LOADED_ANALYZER_MVID>
BUILD=v44
H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
CH=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe/tools
START_CASH=50565.08
BASE_EXEC=5
DRILL=18:30
WINDOW_OPEN=18:29:30
ENTRY_LATEST=18:33:00
EXIT_LATEST=18:45:00
START_BY=18:24:30
END_BY=18:55:00
PACE_UNTIL=18:27
```

Run these checks in the flat-test shell with `R2` set from the passing A11 verdict.
The validator enforces the 17 exact Thursday settings and formats. Compare the two identifiers
against the source receipts as well. Stop on failure, including a missing file or an unset R2.

```bash
python3 -IB "$C/check_env.py" "$R/cal.env" || exit 1
grep -Fxq "PREV_RUN=${R2:?missing A11 run}" "$R/cal.env" || exit 1
loaded=$(cat "$I/10_loaded_mvid.txt") || exit 1
grep -Fxq "MVID=$loaded" "$R/cal.env" || exit 1
```

### B2 watch and switch-on

Start the watch at 18:06. Schedule the fallback for Friday 08:40-17:50 CT only.

```bash
systemd-run --user --unit=ats-cal-watch --collect bash "$C/cal_watch.sh" "$R/cal.env"
systemd-run --user --unit=ats-cal-morning --collect \
  --on-calendar='2026-12-18 08:40,50:00 America/Chicago' \
  --on-calendar='2026-12-18 09..17:00/10:00 America/Chicago' \
  bash "$C/cal_morning.sh" "$R/cal.env" poll
```

Wait for this evening's `FINDING_cal_*_START`. On NOSTART or unclear watch status do not enable.
After START run `bash "$C/enable_cal.sh" cal "$R/cal.env"` once. Require exit 0 and `ROW ON: cal`
before touching `"$R/enable.ok"`. For any other result touch `"$R/enable.failed"`, report
immediately in the session and follow Emergency. Never signal a late success. An interrupted
job may still be in flight. Keep the receipts and `enable.started`. Never retry a possible click.

B2 ends before 18:21:30 CT. This reserves 180 seconds for B3 ahead of START_BY, without
guaranteeing qualification. Each dispatch must still fit its entire timeout and margin.
The desktop job checks again at launch in case it was queued. A slow enable can leave the
row on without time for inspection. Treat that as uncertain and stop.

### B7 evidence and Friday fallback

After successful B6 run `bash "$C/cal_morning.sh" "$R/cal.env"`. Check its status immediately.

- Exit 0 requires the accepted `$R/morning_summary.txt` ending in `RESULT: ALL CHECKS PASSED`.
- Exit 2 means deferred, including lock contention, a guard, a pending stop or a finished run.
  A prior failure also blocks automatic reruns. Check the existing evidence.
- Exit 1 means failure. Read the finding and `$R/morning_failed` for the affected attempt.
  Missing or invalid watch state or R3 is terminal. Report in session and stop the chain.

The Friday poll first waits for ALL RUNS STOPPED and a frozen heartbeat. Every remote operation
requires a fresh silent guard exit 1 and enough clear time for the full operation. An overlapping
operation defers the attempt. No automatic switch-off or removal is authorized.

B7 checks the latest B6 attempt, including both complete flat Simulation views, the exact disable
and inspection results, the R3 reads and the stopped verdict replayed from the frozen state.
Keep the emergency evidence rule below. A new incomplete attempt supersedes an old success.
B7 independently inspects the row, runs `state_eval.py stopped` for R3 (route r3 or emergency
after a HOLD), checks every run stopped and checks another complete flat view with no working orders.
For an entry, reconcile CAL with the first post-entry, pre-exit cash or `-` if unavailable.
A held run, missing entry, manual switch or failed check requires `RESULT: OWNER DECIDES`.

**CAL rejects nonzero execution commissions or fees by design.** On 15 Dec DEMO charged through
cash with zero execution commissions and fees. The cash difference was 16.92 over nine micros,
or 1.88 per micro round turn (`bot/install_1215/12_reconcile.txt:4,36-37`). A nonzero execution
fee means stopped review by the owner. Do not retry CAL or advance to B8, M4 or the swap.

Each B7 attempt keeps its own receipts under `$R/b7_attempts/`. Failed summaries stay there.
The first complete pass publishes one final state and verdicts, inspection, account view, short
and full CAL receipts, summary and done marker together at the run root. An atomic directory
exchange retains the previous tree in a hidden sibling `.run_20261217.b7-*`. Use the absolute
`$R` path and reopen it after B7. Keep evidence private and leave published files in place.

### B8 and supervised chain restart

The chain waits up to 25 hours for B7 and stops on a terminal failure. It builds
`$B/review_calev` from the accepted run, verifies the source against `install_fe/pins.env`,
includes the matching END and five setup and enable receipts, and runs the local final prompt
with `lib/agent_run_one_bw.sh`. Inspect the final report even after a successful launch.

Never repeat B6 to recreate evidence. After the owner resolves a recoverable failure, confirm the
old chain has exited and no review is running. Preserve every attempt. For a failed B7 only,
supervise one fresh manual B7 and require exit 0 and the accepted verdict before restarting the chain.
If B7 already passed, use that set. Resolve any existing review directory or report with the owner
and preserve them separately before restarting. Never overwrite them or the shared prompt.

```bash
systemd-run --user --unit=ats-chain-b8 --collect bash "$C/chain_b8.sh" "$R"
```

## HOLD conditions of the watch (`C/cal_eval.py` v2; one request at most; codes appear in the findings)

The v40 live trade (R139 §2): entry `FPL1_<32 hex>` Buy 1 Market; `Stop loss` Sell 1 Stop Market at entry - 10.00; `Profit
target` Sell 1 Limit at entry + 20.00 (both with the entry execution's ID as OCO); timed exit `FPX1_<entry>` (or `FPX2_`) Sell 1
Market. Sequences below count from their first observation and reset when the condition clears (R139 S5).

| Code | Condition |
|---|---|
| START | the switch-on result failed or missing, or by START_BY: no clean scheduled start (clean_restart PASS), no RECONCILED flat reconciliation (two attempts), or no account baseline after both |
| PRE_STATE | before the window: any complete view with a position, a working order, a new execution, an execution count other than BASE_EXEC or cash other than START_CASH |
| BLIND | after B3: three unusable account views or three unusable state reads in a row (a read without both complete heartbeat samples, or a view missing an already established execution, is unusable) |
| EXPOSURE | any position other than one long micro of MNQ 03-27 (shown as `MNQ MAR27` or `MNQ 03-27`) at once, or a position without a new entry execution for 20 s |
| ORDER | any working order outside the four roles (entry, stop loss, profit target, timed exit; each one micro with its action and type), two of one role, a working buy after the entry was observed, a timed exit of another signal, or a profit target not at entry + 20.00 |
| EXECUTIONS | more than two new executions, an execution outside the entry (Buy, Entry) and one exit (Sell, Exit: stop loss, profit target or the entry's timed exit), two entries or exits, an exit without or before its entry, a recorded entry or exit replaced, or a reservation signal different from the entry's |
| ENTRY_TIME | an entry execution outside WINDOW_OPEN-ENTRY_LATEST (or unreadable), or a working entry order before WINDOW_OPEN (by the order's own time when a scan straddles it) |
| MISSED / ENTRY_STUCK | no entry by ENTRY_LATEST (with no position) / an entry order still working then |
| NO_STOP | an open position without a working (Accepted/Working, unfilled) one-micro stop loss at entry - 10.00 with the entry's OCO for 20 s, starting 30 s after the entry was first seen |
| LATE_EXIT | the position still open at EXIT_LATEST for 20 s |
| ORPHAN | working sell orders without a position for 20 s |
| STALE | the heartbeat's dispatch or completed audit not advancing (or not completed) in two state reads while a position or working order exists |
| RUN | a different run in either heartbeat sample |
| END_UNHELD | flat after the calibration but the strategy is not held, in two state reads |
| END_BY | no accepted normal end (cal_done PASS on current flat evidence) by END_BY |
| (evaluator failure) | the watch requests the HOLD once and ends |

After a HOLD request the watch checks the acknowledgment with `handoff_ack` (`--marked` during a marked trade, `--drill 18:30`
otherwise); only its PASS counts (R139 note 1). It keeps observing until a complete flat view or END_BY and never acts again. A
failed or unacknowledged request is reported as unresolved authority (R139 note 7).

## Emergency (immediately on HOLD, ERROR, TIMEOUT, HELD or any observed problem)

1. Report immediately in the session with code, time, position and working-order counts and HOLD acknowledgment.
   Report unknowns explicitly. Use counts, times and verdicts only.
2. On exposure, a working order or any doubt, **do not switch off or remove**. Stop, keep everything as it is and ask
   the owner in the session with options to keep observing, intervene personally or authorize a specific applicable
   RECOVERY.md sections 3-5 action. Wait for the answer before any such action, including cancellation or closing.
   The owner can intervene at any time and should report any action in the session. Disabling alone cannot prove
   protection or flatness.
3. R139 S8: the manual HOLD blocks subsequent strategy-authored order actions, including timed and emergency exits. Earlier
   requests, attached orders, OCO handling and platform actions can still affect exposure. Protection, flatness and exclusive
   authority remain unverified until independently established. Keep the switch installed.
4. If the problem is resolved before switch-off, require END and follow the fresh attempt rule above.
   After possible dispatch, leave the row as found. If B6 lacks a success receipt, obtain independent fresh evidence
   of the row off, stopped runs with a stationary heartbeat, flat DEMO and zero working orders. Resolve any exposure
   or other doubt under the owner's answer. Only after the owner confirms resolution, record the decision and
   evidence privately and create `$R/cal_b6_emergency.txt` once, mode 0600, with exactly one newline-terminated line
   `B6 EMERGENCY RESOLVED: <run>` using the full calibration run ID from this folder's `state.json`. Never create
   the file for an unresolved failure. Run B7 that evening. A held run still goes to the owner.
   Keep every switch, record and evidence file until the stopped reconciliation is complete (RECOVERY.md section 6).
