# FastEval50K first one-micro calibration on DEMO (simulated): runbook cal_fe v2 (16 Dec 2026)

All times US Central (CT). DEMO is NinjaTrader's simulated account; nothing here touches a live account or real money.
C = `bot/cal_fe`, H = `bot/rehearsal_fe` (the next-install tools: R127-approved tools with the rename and the class switch,
review R138), CH = `bot/cal_fe/tools` (calibration copies of state_eval.py, demo_reconcile2.py, reconcile.sh with R139 E2's
overnight-timeout predicate; nothing else differs), I = `bot/install_fe`, J = `bash /mnt/data/orderflox-research/box/a7/job.sh
<script> <timeout>` through the key mask and `sed -E 's/DEMO[0-9]+/DEMO/g'`; SR/SE as in RUNBOOK_fe.md. Box output is never shown
unmasked; NinjaTrader log lines are never printed (counts, times and verdicts only).

v2 = v1 (reviewed by R139: READY AFTER FIXES) with R139's required fixes S1-S8, E1, E2 and notes 1-7 applied by the session and
confirmed by the offline tests (owner, 16 Dec: "Make sure to avoid review churn": no further review round). v1 files are kept as
`*.v1_reviewed_r139`.

## The owner's decisions this runbook follows (verbatim, AskUserQuestion)

- 15 Dec ~21:50: "Yes, first ready evening (Recommended)": run the calibration on the first evening when everything it needs is
  approved and that build's flat tests have passed, without asking again; report; the purchase still waits.
- 16 Dec ~07:27: "Auto watch, you switch off (Recommended)": automated monitoring and the emergency HOLD during the trade; nothing
  switches the bot off automatically; the owner switches it off by hand the next morning (about 2 minutes, before 18:30), then the
  tools reconcile. The owner need not be present 18:15-18:45.
- 16 Dec ~07:27: "One more round, then calibrate (Recommended)": build v40 (R135's items), then run the DEMO calibration on the
  newest build even if its review lists new rare-case items; reviews continue; full approval before any real money.
- Configuration (R124 section 4, R135/R137 section 4.3): 18:30 bar, long, MaxMicros 1, DrillOnly, stop 40 / target 80 ticks, hold
  10 minutes, CostPerMicro 2, VerifiedRoundTurn -1, CashOnlyEntryPerMicro -1, starting balance 50,565.08 (`row_setup.sh cal`).

## What may and may not happen automatically

- Automatic: observing (state reads, complete account views, state_eval verdicts, the flat reconciliation before the drill) and,
  on a listed condition, ONE request of the strategy's own manual HOLD (`manual_on.ps1`, RECOVERY.md section 2).
- R139 S8: a manual HOLD blocks subsequent strategy-authored order actions, including timed and emergency exits. Earlier requests,
  attached orders, OCO handling and platform actions can still affect exposure. Protection, flatness and exclusive authority remain
  unverified until independently established. Keep the switch installed.
- Never automatic on the calibration evening and the morning after: switching any row off (`disable_row.sh`; the calibration
  switch-on uses `C/enable_cal.sh`, whose job `C/fp_3_enable_cal.py` refuses the approved job's rollback switch-off: R139 note 5),
  cancelling (`order_cancel*.py`), closing (`pos_close*.py`), releasing a switch (`manual_release.ps1`) or removing a row.
  Dialogs: the only one answered is the documented Order Confirmation notice at switch-on, which the enable wrapper acknowledges with
  `conf_ok.py` (owner 15 Dec: "Tool: OK + disable"; R139 note 6); `dialog_confirm.py` is never used. The owner may do any of these
  by hand at any time; the agent never does.

## Preconditions (all; each written into LOG.md with its evidence before B1; otherwise no calibration this evening)

| # | Precondition |
|---|---|
| P1 | The calibration build (v40, or the newest build under "One more round, then calibrate") is installed with `I/install_fe.sh` (steps 1-12 passed, the evaluation regressions identical). |
| P2 | That build's flat tests A2-A13 (RUNBOOK_fe.md) passed this evening or an earlier one, with no A-abort and no other start since. The A11 verdict gives PREV_RUN (its run) and PREV_ROUTE r2 (A12 stopped it). |
| P3 | Startup: every start of that build so far (A4, A11; the v33 starts were not run, owner 16 Dec ~09:30) showed no startup HOLD and no Connecting notice: `python3 -I C/diag_conn.py <the step's SR file>` prints `CONNECTING AT START: no` (exit 0) for each; `unknown` (exit 2, no complete read with the startup line, R139 note 4) does not count. R135/R137 4.2: "No scheduled-start exemption is justified by the supplied evidence"; the watch's B3 enforces the scheduled clean start. |
| P4 | Reviews: R138 accepted the next-install tools; R139's required fixes are applied (v2) and the offline tests pass (`python3 C/tests/test_cal_eval.py`, `bash C/tests/test_watch_e2e.sh`, `bash C/tests/test_morning.sh`); the build's code review is complete. Under the owner's rule, new rare-case items in that code review do not stop the calibration; an item likely on the calibration's normal path goes to the owner first (R137: triaged 16 Dec 08:35, none). |
| P5 | No guard window; `results/BOXCTL_OFF` present (the back-test runner stays off); no other box job planned 18:00-19:00; the agent session present from B1 until the watch has the switch-on result. |

## Steps

| # | When | Who | Command | Pass |
|---|---|---|---|---|
| B0 | before B1 | agent | `R=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe/run_$(TZ=America/Chicago date +%Y%m%d); mkdir R` (a new, empty folder); write `R/cal.env` (below) | file complete |
| B1 | by 18:05 | agent | `bash H/row_setup.sh cal 50565.08 18:30 1` | `ROW READY (disabled): cal` |
| B2 | 18:06-18:12 | agent | R139 S1, in this order: (1) start the watch and the morning poll with absolute paths: `systemd-run --user --unit=ats-cal-watch --collect bash /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe/cal_watch.sh R/cal.env` and `systemd-run --user --unit=ats-cal-morning --collect --on-calendar='<DAY> *:00/10:00' bash /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe/cal_morning.sh R/cal.env poll`; (2) wait for the watch's START finding (`FINDING_cal_*_START`); a NOSTART finding means no switch-on this evening; (3) `bash C/enable_cal.sh cal`; (4) only after `ROW ON: cal`: `touch R/enable.ok`; on any other result: `touch R/enable.failed` | `ROW ON: cal` and `enable.ok`. Otherwise the watch requests the HOLD (code START), as it does without a result by START_BY; no OFF |
| B3 | by 18:24:30 | watch | state read + `CH/state_eval.py clean_restart --prev-run PREV_RUN --prev-route r2 --drill 18:30 --mvid MVID --build BUILD`; then `CH/reconcile.sh FLAT DAY` (one retry); complete account views | clean start PASS (run R3), RECONCILED, every view flat, no working order, 5 executions, cash 50,565.08; otherwise HOLD START or PRE_STATE |
| B4 | 18:27-18:55 | watch | state read and complete account view alternately (one cycle about 30 s), each command bounded by the next deadline | no HOLD condition (table below) |
| B5 | after the exit | watch | `CH/state_eval.py cal_done --run R3` on a fresh state read, only while the latest complete view is flat with one entry and one exit | END NORMAL |
| B5a | at the END finding | agent | report to the owner (PushNotification): outcome, code, counts and times only | sent |
| B6 | next trading weekday, before 18:30 | OWNER | First check the current DEMO positions and working orders (Control Center: Positions and Orders tabs). If exposure, working orders or uncertainty remain, follow RECOVERY.md sections 3-5 for that condition; do not assume that disabling preserves protection or resolves exposure (R139 S8). Then: Strategies tab -> the row DEMO / FastEval50K / MNQ 03-27 -> clear its Enabled box (if NinjaTrader asks to confirm, confirm). | the morning poll detects the stop (ALL RUNS STOPPED, frozen heartbeat) |
| B7 | after B6 | morning poll | `C/cal_morning.sh`: row inspection, `CH/state_eval.py stopped` (route r3 after END NORMAL, emergency after a watch HOLD), complete account view, `CH/reconcile.sh CAL DAY <entry cash> R3` (entry cash = the first cash after the entry fill and before the exit, R139 note 2; `-` if none). A manual rerun is allowed: `bash C/cal_morning.sh R/cal.env` | `RESULT: ALL CHECKS PASSED` in `R/morning_summary.txt`; otherwise the owner decides |
| B8 | after B7 | agent | an independent review of the evidence in R (observations, verdicts, reconciliation; commissions and cash checked by hand against the database: BACKLOG item 4) before any figure from the calibration is used; then, before the next start only: the release of a manual switch (if any; `manual_release.ps1` with the REL argument of B7's stopped verdict) and the removal of the calibration row | review done |

`R/cal.env` (one `KEY=value` per line; the watch refuses to start unless H and CH are the production folders, EVENING is today, DAY
is the next day's date, the evening is Sunday to Thursday and R is new):

```
EVENING=<today, YYYY-MM-DD>        DAY=<the trading date of this evening's session = the next day, YYYY-MM-DD>
PREV_RUN=<A11's run>               PREV_ROUTE=r2
MVID=<I/10_loaded_mvid.txt>        BUILD=<BUILD in I/target.env>
H=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/rehearsal_fe
CH=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/cal_fe/tools
START_CASH=50565.08                BASE_EXEC=5
DRILL=18:30   WINDOW_OPEN=18:29:30   ENTRY_LATEST=18:33:00   EXIT_LATEST=18:45:00
START_BY=18:24:30   END_BY=18:55:00   PACE_UNTIL=18:27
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

## Emergency (any HOLD finding, or anything the agent sees)

1. The agent tells the owner at once (PushNotification): code, time, exposure (positions, working orders) and whether the HOLD was
   acknowledged. Counts and verdicts only.
2. The owner may act by hand in NinjaTrader at any time (close the position, cancel orders, switch the row off). Afterwards they tell
   the agent; the morning checks then run on request (`bash C/cal_morning.sh R/cal.env`).
3. R139 S8: the manual HOLD blocks subsequent strategy-authored order actions, including timed and emergency exits. Earlier
   requests, attached orders, OCO handling and platform actions can still affect exposure. Protection, flatness and exclusive
   authority remain unverified until independently established. Keep the switch installed. Without the owner's action everything
   waits for B6.
4. After B6: residual exposure or working orders are resolved by the owner by hand (RECOVERY.md section 4), then B7 runs again.
   Keep every switch, record and evidence file until the stopped reconciliation is complete (RECOVERY.md section 6).
