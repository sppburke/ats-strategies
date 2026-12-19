Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO account
only. Work in your current folder (`bot/impl_recfix`): `bot/impl_recrec/` and `bot/impl_recswap/` are copies to edit; `bot/session_off/`,
`bot/cal_fe/`, `bot/rehearsal_fe/` are reference copies of the deployed kits (do not edit); `prev/bot/` holds the unchanged copies of the
two kits for before-runs; `private/run_20261217/` is a PRIVATE copy of the actual accepted 17 Dec calibration run folder (masked receipts;
read it, never quote raw log lines or IDs into your report beyond what a test needs), `private/R149_cal_evidence.md` is its accepted B8
report and `private/I179_v45_plan.md` the read-only plan whose section 2.3 and section 5 item 5 you implement. You MAY and SHOULD run
read-only local commands and the kits' offline suites. Do not contact the box or any other machine; no network; no other agents.

## The problem (I179 section 2.3, verified by the session)

The record swap (`impl_recswap/recswap/record_swap_fe.sh cal_recovery_20261218`, checker `impl_recrec/verify_record_recovery.py`) has
every operational prerequisite met (B6 SESSION OFF OK, B7 ALL CHECKS PASSED, B8 `RESULT: FEE MODEL VERIFIED: VerifiedRoundTurn=1.88
CashOnlyEntryPerMicro=0.94 CostPerMicro=2`, M4 ROW REMOVED OK), but its consumers reject the real evidence:
1. Receipt schema: the deployed session tool (`session_off/session_fe.py`) now also writes `cal_b6_off_history.json`,
   `cal_b6_off_prestate.txt`, `cal_b6_off_guard_prestate.txt` and `cal_m4_remove_history.json`; the checker requires `.txt` names for
   every B6 receipt (`verify_record_recovery.py` ~485-549) and the wrapper's B6/M4 globs and allowed-step list omit them
   (`record_swap_fe.sh` ~215-302). M4's standalone `_remove_result.txt` is optional (absent in the real run): never require or manufacture it.
2. Cash path: R3 has NINE raw CashValue events: before entry 50565.08; four entry fee components within ~1 ms (to 50564.73, 50564.54,
   50564.53, 50564.14); after the stop-loss exit four exit fee components (50563.79, 50563.60, 50563.59, 50563.20); then the gross posting
   to 50542.70 (gross -20.50; components 0.35 + 0.19 + 0.01 + 0.39 = 0.94 per side; reported commission and fee zero everywhere). The
   checker's allowlist (~903-1029) accepts only start cash, one complete entry debit and final cash, so it rejects events 1-3 and 5-8.

## The change (exact, minimal)

- Accept the actual receipt set: recognize and VALIDATE the history JSON files (matching run R3, matched account views, the latest
  attempt) and the prestate receipts (guarded, before disable); keep every existing latest-attempt, guard, shutdown, removal and emergency
  check; reject altered JSON, wrong run, incomplete prestate, emergency B6, malformed retry names, stale or extra receipts.
- Accept the exact reviewed component path: ordered entry burst summing to the B8 entry debit (0.94 per micro) after the entry fill and
  before the exit, ordered exit burst summing to the remaining fee (0.94 per micro) after the exit fill, then the gross posting to the
  settled cash; every amount, order and chronology tied to the fills, the B8 values, zero reported charges and the final settlement.
  Reject extra, reordered, delayed (beyond the accepted burst timing evidence), restored, credited or unexplained values. Keep the
  independent sampled `state.json` cash-series check as is.
- Documentation: `RUNBOOK_record_swap.md` and `PROCEDURE_record_recovery.md` get the new timing (owner decision 27 / I179 section 4:
  the swap runs after Friday's successful v45 install, preferred Fri 18 Dec ~17:10-17:50 CT, fallback Sat 10:45-11:25; never concurrently
  with an install) and state that the wrapper does not require v44 to be the installed source (v45 keeps the record format; the next
  startup, Sunday's v45 flat A4, performs the Dec 18 -> Dec 21 rollover). Do not change the fixed tag, R3 binding, Path B, both locks,
  marked archive, fresh account views or STOP handling.

## Tests (owner's rule: regression tests that fail on `prev/` and pass on yours; no re-review)

Add to `impl_recrec/test_verify_record_recovery.py` and `impl_recswap/recswap/test_record_swap.py`: (a) a REPLAY of the complete private
evidence copy with stub transports (no box): the checker and the wrapper's offline plan step accept it (expected plan values: start
50565.08, floor -2000, four dates 2026-12-18, confirmedProfit -22.38, modelProfit -22.50, dayPnl -22.50, status empty, recoveryRequired 0);
(b) adverse mutations of that copy: each refused with its reason (altered history JSON, wrong run, missing prestate, emergency B6 file,
malformed retry, each cash-component mutation: value, order, extra posting, timing, credit, restored balance; stale proof; ambiguous
replacement). Every existing case still passes. The recswap suite needs PowerShell: `mkdir -p /tmp/h/.local && ln -sfn
/home/<user>/.local/pwsh /tmp/h/.local/pwsh && ln -sfn /home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk`, then run with `HOME=/tmp/h
DOTNET_ROOT=/home/<user>/.dotnet-sdk PATH=/tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:$PATH` from `bot/impl_recswap`:
`python3 -IB recswap/test_record_swap.py`; recrec from `bot/impl_recrec`: `python3 -IB test_verify_record_recovery.py`. Record exact
commands and totals before/after in `TEST_RESULTS.txt`, a per-file summary with diffs in `CHANGES.md`. End your final message with
"IMPLEMENTED" or "NOT COMPLETE".
