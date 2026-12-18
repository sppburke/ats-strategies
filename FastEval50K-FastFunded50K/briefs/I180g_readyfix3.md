Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO account
only. Work in your current folder (`bot/impl_readyfix3`): `bot/` is an EXACT mirror of the deployed kits (incl. dated receipts and
`cal_fe/run_20261217/`, private masked evidence: never quote raw lines); edit ONLY `bot/impl_readiness/` (tests, samples and, only if a
real readiness bug shows up, its checks) and, if strictly needed for a test hook, `bot/drills/tests/`. `prev/bot/` is the same mirror for
before-runs. `I179_v45_plan.md` and `R149_cal_evidence.md` lie beside `bot/`. You MAY and SHOULD run read-only local commands and the
offline suites. Do not contact the box or any other machine; no network; no other agents.

## What failed (the session's full combined run of all 24 suites after deploying rounds I181 and I180e)

Only `impl_readiness/checks/test_review.py` (117 checks, 11 failed: test_r1_equal_authorization_time, test_r1_no_independent_intact_view,
test_v45_burst_totals_bounds_and_corrections, test_v45_later_independent_history, test_v45_mixed_install_and_archives,
test_v45_transition_proof_and_predecessors, test_r1_acknowledgment_race_preserves_recovery, test_r2_defer_d2_veto,
test_combined_zero_trade_day, test_d2_only_handoff, test_monday). Cause (session): round I180e (owner decisions 27-35: Monday 21 Dec drills
run on v45) made `drills/baseline.py` `validate_identity` require `approved_v45(env)` for EVENING 2026-12-21: BUILD v45, the MVID, and the
Friday install receipts in `install_fe/` (target.env NEW = pins.env V45, TAG 1218, CHECK, `FastEval50K_v45_1218.cs` hash = pin,
`10_loaded_mvid.txt`, `10_seed_attempt.txt` = fasteval_eval_base_1218_20261218..., three `10_*_output_verified.txt` banners). The readiness
samples still build Monday drill evidence as v44 (`checks/drill_samples.py:12` `CURRENT = "v44", ID[1]`, `dual_samples.py`) and never
provide those receipts, so the drill identity check refuses them (`ValueError: inconsistent evidence`, mixed runs end rc 2 instead of 1,
`test_monday` ATTENTION instead of RESOLVED). The drills suite itself patches `baseline.INSTALL` to a synthetic install mirror
(`drills/tests/monday_cases.py` ~258).

## Task

Align the readiness samples and tests with the real v45 chain (I179 section 2.6, owner decisions 28-30): Monday drills carry BUILD v45 and
the v45 loaded MVID bound to a SYNTHETIC Friday install mirror (patch `baseline.INSTALL` the same way the drills tests do; never read the
deployed `install_fe` receipts in a test), while the archived v44 calibration chain keeps v44. Keep every check's meaning; do not loosen
`approved_v45` or any readiness rule. Every existing case must pass again, and the dual-chain negatives must still fail for the right
reason. Run from `bot/` before (`prev/bot`) and after: `python3 -IB impl_readiness/checks/test_review.py`, `env TMPDIR=/tmp bash
drills/tests/run_all.sh`, `python3 -IB install_fe/tests/test_flat_env.py`, `python3 -B ord_fe/tests/test_ord.py`. Put `CHANGES.md` and
`TEST_RESULTS.txt` in THIS folder (not inside a kit). Never reuse a variable name an enclosing scope already uses. End your final message
with "IMPLEMENTED" or "NOT COMPLETE".
