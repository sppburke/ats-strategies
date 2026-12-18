Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO
account only. Work in your current folder (`bot/impl_sunmon_a`): `ord_fe/`, `session_off/` and `cal_fe/diag_conn.py` (inside `cal_fe/`) are
copies to edit; everything else there is a reference copy (do not edit); `prev/` holds the unchanged copies (do not edit; use them for
the before-run). You MAY and SHOULD run read-only local commands to read any file and run the offline suites (`python3 -B ord_fe/tests/test_ord.py`,
`python3 -B session_off/tests/test_session.py`, `cal_fe/tests/*`; the session tests read the real
`/mnt/data/orderflox-research/box/a7/job.sh` read-only). Do not contact the box or any other machine; no network; no other agents.

Apply these findings of the read-only preflight `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/I169_sunmon_preflight.md`
(owner's rule: fixes confirmed by regression tests that fail on `prev/` and pass on yours; no re-review). Sunday 20 Dec 17:02 one-micro
ordinary session (`ord_fe/run_20261220_one`, trading date 2026-12-21) and Monday's 14:35 check and shutdown use them; the session does the
switch-off and row removal with `session_off/` (owner decisions 20-21):
- S1: `ord_fe/RUNBOOK_ord_fe.md` gets a Sunday re-verification block that selects the successful swap receipt directory
  (`bot/impl_recswap/recswap/receipt-*/` whose run printed `VERDICT RECORD_RECOVERY: PASS`), uses its `expected_replacement.json`, takes fresh
  SR, TF and full row-check receipts (not the drill-filtered output) in a separate private folder and passes their real file names to
  `bot/impl_recrec/verify_record_recovery.py verify`.
- S2: cash-only posting is the supported normal fee path (the DEMO account charged fees through cash on 15 Dec); setup refuses a
  positive execution-reported fee route (`ENTRY=-1` with reported charges) with a clear STOP; runbook text.
- S4: Sunday START is bound to that swap plan: exact predecessor run, expected inventory, settled cash, rolled floor, confirmed/model
  profit, zero daily P&L and trading status compared with `expected_replacement.json` before the pin is accepted.
- S5: `manual_ids.json` is required before scheduling and again before the final ORD; `ORD OK midday` only after the D1 history archive
  is written; `{}` only after independently confirming no manual fills.
- S6: `cal_fe/diag_conn.py`: a full run id is matched exactly and must select one startup; short ids only for display.
- S7: the ordinary guard (`ord_fe/controller.py`, `ord_fe/box.sh`) accepts only exit 1 with completely empty output.
- M1: the morning and night checks are budgeted against their admission windows and their completion is monitored; a missed claim is
  never replaced by a late sample; the 14:40 wake waits for the final ORD receipts.
- M2: a Monday initialization block: `ONE=.../ord_fe/run_20261220_one`, the loaded MVID reloaded, the exact timer name reconstructed and
  verified, the offline startup-pin comparison repeated against the saved `startup.state`; never recapture startup on Monday.
- M3 (ordinary part): the ordinary shutdown no longer touches `$D1`: it ends with switch-off, stop verification, timer retirement, row
  removal (session_off) and the verified final ORD archive; the drill runbook's D1-0 does the rest (another round edits the drill kit).
- M4: `session_off/session_fe.py` requires an existing run folder and an expected full run id for every tag (calibration, ordinary,
  drill), compares it before any dispatch, and writes a separate private, account-masked history comparison with order/execution ids
  intact (the receipts' number redaction stays for everything else).
Tests for each change (failing on `prev/`, passing on yours); all existing suites still pass. Record exact commands and totals in
`TEST_RESULTS.txt`, diffs in `CHANGES.md`. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
