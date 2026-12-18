Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine; simulated DEMO
account only. You edit files in your current folder (`bot/impl_ordfix`: copies of the ordinary kit `ord_fe/`, the readiness tools
`impl_readiness/` and `rehearsal_fe/FLAT_fe_checklist.md`) only and run offline tests there. Do not start other agents. Do not use the
network. Run nothing on any machine.

Plan (owner decisions): Thu 17 Dec v44 install, flat tests, one-micro calibration; Sun 20 Dec 17:02 the one-micro ordinary session
(Monday's trading date) with `ord_fe`; Mon 21 Dec the owner switches it off after the 14:35 check, both drills that evening, then the
readiness review (`impl_readiness/checks/review.py`); the first live trade may follow Tue 22 with the owner's go. Build v44 throughout
with ONE loaded module identity (the FastFunded install moves to Wed 23 Dec, so nothing recompiles Thursday to Wednesday). Read-only
preflights found these (`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/I157_monday_preflight.md` §§1.2, 1.4, 2.1,
2.2, 2.3, 4.1, 4.3 and `.../I156_fri_sun_preflight.md` S2, S3, S4 and its "Monday drill and review handoff" row on the readiness
evidence locations). Apply exactly these, nothing else (owner's rule: no review churn; regression tests are the confirmation; each must
fail on the unchanged copy and pass on yours; show both runs):
1. `ord_fe/RUNBOOK_ord_fe.md`: the Sunday calendar (seven consecutive dates from Sat 19 Dec: 19, 20 and 25 closed, 21 first open, the
   24 Dec early close verified against the installed template), complete disabled-row setup and scheduling before 17:02; right after
   the successful Sunday startup save a complete masked state read as `$ONE/startup.state` with the drill wrapper and check its full
   `hb2.run` against the ordinary pin with the existing `digest()` (it is D1's P3 input); the Monday shutdown independent of any size
   change, including a zero-trade day (I157 §2.1 steps 1-5: all four checks OK with `reconciled=true`, the owner verifies exposure and
   orders and switches off, verify the stopped run and heartbeat, disable the exact printed ordinary `.timer`, the owner removes the
   row; P6 270 rows before drill setup).
2. I157 §2.3: from the successfully reconciled final ORD database reads, export a private masked `history.before.json` for D1 with
   `order_terms`, `exec_terms` and the independently verified `manual_ids`, in exactly the serialization of
   `../drills/drill_reconcile.py:391-406` (read it there; do not edit the drill kit); never derived from the PRE being checked.
3. `rehearsal_fe/FLAT_fe_checklist.md` (I157 §1.2): Thursday's six step receipts saved one file per step with the actual exit status
   (`1217_a5_reconcile_<HHMMSS>.txt`, `1217_a6_manual_on_...`, `1217_a9_reconcile_...`, `1217_a10_release_...`,
   `1217_a12b_reconcile_...`, `1217_a13_remove_...`), keeping A13's `[exit 0]` and A6's complete request time.
4. `impl_readiness/checks/`: I157 §4.1 sort and compare `(EVENING, DRILL)` and allow same-evening progression only D1 -> D2 with the
   exact predecessor run, `post_drill` route, matching history and cash and completed prior shutdown, plus the same-evening
   regression; §4.3 the `< 0.000001` tolerance for the five numeric PRE record fields and cents rounding of expected POST model and
   daily results as `../drills/drill_reconcile.py:542-544` (exact identity, history and fee checks kept); I156: the calibration detail
   now lives in the calibration run folder (`cal_fe/cal_morning.sh` passes `CAL_EVIDENCE_DIR`), so `receipts.py:141` reads
   `full = receipt(root / ref, "RECONCILED")` and `RUN.md` says so; the review takes one v44 identity for all evidence.
Keep every existing check. Run the kits' suites (`python3 -B ord_fe/tests/test_ord.py`, `python3 -IB impl_readiness/checks/test_review.py`)
and record exact commands and totals in `TEST_RESULTS.txt`; write `FIXES_MONDAY.md` (one unified diff per file).
End your final message with "IMPLEMENTED" or "NOT COMPLETE".

Note (16 Dec ~20:50): an earlier attempt of this same task stopped because the machine's sandbox could not start (a stale removable-drive mount); that is fixed now. Your folder may already hold that attempt's files: check them, continue from them where they are right, and verify everything with the tests.
