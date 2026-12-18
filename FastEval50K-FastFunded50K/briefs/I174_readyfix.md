Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO
account only. Work in your current folder (`bot/impl_readyfix`): `impl_readiness/` is a copy to edit; every other folder there is a
reference copy of the deployed kits (do not edit); `prev/impl_readiness/` holds the unchanged copy (do not edit; use it for the before-run).
You MAY and SHOULD run read-only local commands to read any file and run `python3 -IB impl_readiness/checks/test_review.py` (and the
kits' suites if you need them). Do not contact the box or any other machine; no network; no other agents.

The readiness review (`impl_readiness/checks/review.py`, `RUN.md`, `READINESS.md`) runs Monday 21 Dec night after the session's drills,
on the calibration, the one-micro ordinary session and the drill evidence; it never authorizes anything (the owner gives the go for the
first live trade). The kits it reads were changed tonight (ord_fe: Sunday/Monday blocks, `startup_pin.py`, `sunday.py`, `monitor.py`;
session_off: run binding and `history.py`; drills: D1 completion receipt, `bracket/` protected-wait evidence, HOLD reservation and
acknowledgment, extra-HOLD decision sidecar, 19:15 gate; the drill record installer `bot/impl_drillrec/drillrec/` and its
`RUNBOOK_section.md`). Apply these findings of the read-only preflight
`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/I169_sunmon_preflight.md` §6-7 (owner's rule: fixes confirmed by regression
tests that fail on `prev/` and pass on yours; no re-review):
- R1: credit HAND only with independent evidence of exposure at the actual authorization time, the required acknowledgment or stopped
  control, and a later verified original-bracket exit; keep valid flat recovery evidence separately.
- R2: require the new completion receipts for the automated claims they support (Sunday's `startup.state` + P3 diagnostic, the
  `bracket/` evidence through `BRACKET CLOSED`, HOLD reservation/acknowledgment, the extra-HOLD sidecar when used, release, row removal,
  chart/timer restoration, the drill record installation receipts, the D1 completion receipt before D2), or mark those claims pending
  manual verification; list them in `READINESS.md`'s Monday checklist.
- R3: the ordinary model cost must equal the signed B8 cost and the drills' 2.00; a positive round turn everywhere.
- R4: the review states that its exit 0 still leaves manual duties and grants no authorization; it requires the exact current-run
  verdicts and matching fresh receipts, not just return codes.
- Cosmetic: `RUN.md`/`READINESS.md` say the session completes the drills and performs the verified session-off inspection.
Tests for each change (failing on `prev/`, passing on yours) with synthetic evidence in the formats the deployed kits now write; all 31
existing checks still pass. Record exact commands and totals in `TEST_RESULTS.txt`, diffs in `CHANGES.md`. End your final message with
"IMPLEMENTED" or "NOT COMPLETE".
