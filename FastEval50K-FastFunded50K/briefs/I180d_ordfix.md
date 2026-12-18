Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO account
only. Work in your current folder (`bot/impl_ordfix`): `bot/` holds copies of the deployed kits; edit ONLY `bot/ord_fe/`, `bot/ord_ff/`
and, if a binding must change, `bot/session_off/`; everything else is reference. `prev/bot/` holds the unchanged copies for before-runs.
`private/` holds PRIVATE masked evidence: `run_20261217/` (accepted 17 Dec calibration run), `rehearsal_fe_1217/` (Thursday flat
receipts), `R149_cal_evidence.md` and `I179_v45_plan.md` (the read-only plan you implement). You MAY and SHOULD run read-only local
commands and the kits' offline suites. Do not contact the box or any other machine; no network; no other agents.

## Owner decisions in force (verbatim labels)

27 "Fix in v45 first" (v45 = v44 + ordinary cash-burst handling; calibration path and record format unchanged); 28 "Install Fri, swap
after (Recommended)" (v45 installed Fri 18 Dec 16:00 over the preserved v44 calibration state, record swap right after); 30 "Delayed start
after flats (Recommended)": on Sunday 20 Dec the full v45 flat tests A2-A13 run from 17:00 on the recovered record (two empty-schedule
flat runs R1, R2; the first performs the Dec 18 -> Dec 21 rollover), then the ordinary one-micro row is set up and switched on ONCE
with a last admission target of ~17:40 CT, before the first eligible Strategy 6 signal (~17:59 bar; verify against the installed
trading-hours logic); if that timing cannot be guaranteed the ordinary session moves to Monday evening; 31 if Friday's gate is missed,
v45 installs Monday and the schedule shifts.

## Implement exactly I179 section 2.4 and section 5 item 7 (FastEval) plus the FastFunded rows of section 2.7 for `ord_ff`

- `ord_fe/state_eval.py`: the predecessor chain is the original marked R3 at its original offset, then exactly two accepted v45 flat
  runs, clean R2 as the immediate predecessor and exactly one current v45 banner; verify A4's completed rollover instead of requiring the
  ordinary startup to perform it; retain timestamps and order of CashValue observations and validate the reviewed v45 fee-burst path
  (per side: consecutive debit components within the bound the v45 source uses, summing to the verified per-side fee for the filled
  quantity, entry burst after the entry fill and before the exit, exit burst after the exit fill, then the gross posting to the settled
  cash) with execution phases and quantity, preserving every existing unexplained-movement failure. Keep all other checks.
- `ord_fe/startup_pin.py` (v45 banner, bind saved startup, attempt, settings, evidence pin and approved install identity),
  `ord_fe/sunday.py` (keep the Dec 18 plan binding, add the verified post-flat predecessor binding), `ord_fe/controller.py` (enforce the
  reviewed transition before scheduling and again before enable; a first-signal time admission check; keep one enable attempt),
  `ord_fe/RUNBOOK_ord_fe.md` (delayed Sunday start after A13, exact two-flat transition, v45 identity, rollover explanation, Monday times
  and shutdown unchanged; the Monday-evening fallback). Respect the outer timeout budgets of enable/confirmation/inspection/START so the
  admission target is honest (I179 "Sunday timing limitation").
- `ord_ff/state_eval.py`: the equivalent component-path fix for FastFunded's evaluator (its own v5 identity and MVID stay); its runbook's
  calendar refresh. Do NOT change any strategy source.

## Tests (owner's rule: regression tests that fail on `prev/` and pass on yours; no re-review)

Extend `ord_fe/tests/test_ord.py`, `ord_fe/tests/test_sunmon.py` (+ fixtures) and `ord_ff/tests/test_ord.py`: the exact 17 Dec component
sequence on ordinary trades (stop, target, timed exit, slot-end FPX), several micros, partial fills, duplicate observations; adverse:
fee excess, separated bursts, credits, restored balances, off-path values, wrong predecessor, missing/extra flat run, build/module
mismatch, repeated banner, early/late admission, prior trading activity. Every existing case still passes. Run from `bot/` before
(`prev/bot`) and after: `python3 -B ord_fe/tests/test_ord.py`, `python3 -B ord_fe/tests/test_sunmon.py`,
`env TMPDIR=/tmp python3 -B ord_ff/tests/test_ord.py`, `python3 -B session_off/tests/test_sunmon.py`,
`python3 -IB impl_readiness/checks/test_review.py`. Record commands and totals in `TEST_RESULTS.txt`, per-file summaries and diffs in
`CHANGES.md`. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
