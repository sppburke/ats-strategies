You are reviewing the procedure and tools for the first one-micro calibration trade of a NinjaTrader 8 strategy on a simulated
account. Your current folder is a copy prepared for you; read anything in it. Do not modify anything, do not start other agents,
do not use the network.

Context: everything runs on the owner's own Windows machine (a7-max) against NinjaTrader's simulated DEMO account (no real money,
no broker, no third-party system). The tools are the owner's own: PowerShell over ssh and desktop-UI automation jobs that read
NinjaTrader's own windows. "Account", "order", "position", "cash" and "execution" refer to that simulated account.

## The owner's decisions (verbatim, 16 Dec 2026; not to be re-opened)

- "Auto watch, you switch off (Recommended)": automated monitoring and the emergency HOLD during the trade; nothing switches the
  strategy off automatically; the owner switches it off by hand the next morning (about 2 minutes, before 18:30), then the tools
  reconcile. The owner need not be present 18:15-18:45. (This replaced an automated-OFF design that four reviews, R129, R132,
  R134 and R136, rejected; their findings about automated OFF and its authorization no longer apply.)
- "One more round, then calibrate (Recommended)": the calibration runs on the newest build even if its code review lists new
  rare-case items; full approval is still required before any real money.

## What you are given

- `cal_fe/`: `RUNBOOK_cal_fe.md` (the procedure), `cal_watch.sh` (the watch loop, a systemd unit for the evening), `cal_eval.py`
  (its decisions), `cal_morning.sh` (the morning checks after the owner's switch-off), `tests/` (28 decision cases, 2 end-to-end
  runs against a stubbed box, 3 morning cases; run them: `python3 tests/test_cal_eval.py`, `bash tests/test_watch_e2e.sh`,
  `bash tests/test_morning.sh`).
- `tools/`: the approved evening tools the watch calls (R127: state_read.ps1, state_eval.py, tabs_full.py, reconcile.sh,
  demo_reconcile2.py, manual_on.ps1, box_ps.sh, runs_check.py, log_grammar.py, fp_3_inspect_off.py, row_setup.sh, enable_row.sh, ...).
  For the new build they are used under the strategy's new name FastEval50K (a separate rename, reviewed separately); the logic
  is the same.
- `strategy/`: the build to be calibrated (`FastEval50K_v40.cs`), its operator procedure `RECOVERY.md` (sections 2-3: the manual
  HOLD switch and its acknowledgment), and `R135_thirty-sixth_review.md` sections 4.2-4.3 (startup and calibration configuration).
- `reviews/`: R134 and R136 (the rejected automated-OFF tools; read their monitoring findings, e.g. R134 3.4 and 3.5, for what
  applies to a watch that only observes and may request the HOLD), R127 (the approved tools).

## What to decide

1. Containment: can the watch, the morning checks or the runbook ever add exposure, remove protection, or act on the account
   other than through the one HOLD request? Check every command they can run.
2. The HOLD conditions: do they catch the dangerous cases of a one-micro long drill (more or other exposure, an unexpected order
   or execution, missing stop protection, an entry outside its window, a runaway or stuck exit, a stalled strategy, a replaced run,
   loss of observation), and are they robust on the normal path (normal asynchrony between grids, between the account view and the
   heartbeat, order acknowledgment delays) so that a normal calibration is not held? Use the strategy's real order names and
   timing from the source.
3. Does `cal_eval.py` implement the runbook's table exactly, and does `cal_watch.sh` act on every decision correctly (one HOLD
   request at most, acknowledgment check, END, the evaluator-failure path, the hard stop)?
4. The morning: detection of the owner's switch-off, the stopped verdict route, the flatness check and the CAL reconciliation as
   evidence (the reconciliation tool's own known limits are out of scope; say whether the procedure treats its result as evidence
   for a later independent review, as it should).
5. The preconditions and steps of the runbook: complete and consistent with the tools and the owner's decisions?

For each defect give its effect in one of two classes: (S) it can lead to exposure or loss of protection beyond what the strategy
itself opened on the normal path, or a missed HOLD in a dangerous case; (E) it affects evidence, an unnecessary HOLD or the
report only. Give the smallest fix.

## One round only (the owner, 16 Dec: "Make sure to avoid review churn")

This is the only review of the watch before the calibration; there will be no second round to catch what this one leaves out, and
no round for anything that is not necessary. Therefore:

- Report as required fixes only (S) defects, and (E) defects that would make a NORMAL calibration fail or be held without cause.
  Cases that need two or more independent faults beyond the one the HOLD already contains, wording, style, refactoring and
  pre-existing behaviour of the approved tools go to the notes, at most ten lines in all.
- State every required fix exactly (the code or runbook text to change), small and local (a condition, a threshold, a line), so the
  session can apply it and confirm it with the offline tests without another review.
- Do not propose an automated OFF, Close, cancellation or dialog answer, a supervised operator, or a change to the strategy: those
  are decided by the owner.
- `RESULT: NOT READY` only for an (S) defect that cannot be fixed locally; otherwise `READY AFTER FIXES` or `CALIBRATION WATCH READY`.

## Report

Sections: 1 Containment, 2 HOLD conditions, 3 Implementation, 4 Morning, 5 Runbook, 6 Required fixes (S first), 7 Notes. End
with exactly one line: `RESULT: CALIBRATION WATCH READY` (no required fix), `RESULT: READY AFTER FIXES` (small, local fixes
that need no new review) or `RESULT: NOT READY`.
