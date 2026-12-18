Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO account
only. Work in your current folder (`bot/impl_readyfix2`): `bot/` holds copies of the deployed kits; edit ONLY `bot/impl_readiness/`;
everything else is reference. `prev/bot/` holds the unchanged copy for before-runs. `private/` holds PRIVATE masked evidence:
`run_20261217/` (accepted 17 Dec calibration run), `rehearsal_fe_1217/`, `R149_cal_evidence.md` and `I179_v45_plan.md` (the read-only
plan you implement). You MAY and SHOULD run read-only local commands and the kits' offline suites. Do not contact the box or any other
machine; no network; no other agents.

## Owner decisions in force (verbatim labels)

27 "Fix in v45 first" (v45 = v44 + ordinary cash-burst handling; calibration path and record format unchanged); 28 "Install Fri, swap
after (Recommended)"; 29 "Keep it if R161 confirms (Recommended)": the 17 Dec v44 calibration (R149: VerifiedRoundTurn 1.88,
CashOnlyEntryPerMicro 0.94, CostPerMicro 2) stays the fee measurement for v45 if the v45 review confirms the calibration path and record
format are unchanged; 30 Sunday: v45 flat tests A2-A13 then the ordinary one-micro session (delayed start); Monday: drills D1/D2 on v45,
then this readiness review (it never authorizes trading; the owner gives the go).

## Implement exactly I179 section 2.6 and section 5 item 9 (dual-chain readiness)

The evidence chain is: v44 install 1217 -> v44 flat R1 -> v44 flat R2 -> v44 calibration R3 -> verified stopped record swap; v45 install
1218 -> v45 flat R1 -> v45 flat R2 -> v45 ordinary -> D1 -> D2. Make `review.py` validate the archived v44 calibration chain (its own
BUILD/MVID, R2 predecessor, five baseline executions, sampled cash endpoints, raw component evidence kept separately) and the current v45
installed chain (main inputs: the v45 install and recovered flat set with their own TAG 1218, MVID, Dec 21 date and step-12 retained-state
proof) independently, joined only by the expressly approved transition (explicit archived v44 `--cal-install` / `--cal-flat` inputs).
`kits.py`: the approved v45 hash (a placeholder the SESSION fills after the review) and inherited C4 behaviour with exact single-banner
checks. `ordinary.py`: v45 startup and the two-flat-run transition; the complete bounded fee bursts (full entry debit before the exit,
final settlement, no unexplained corrections) with double-serialization tolerance only on representation, never on accounting.
`recovery.py`: feed the v45 identity to the drill chain. Note the later-history source needed before a Tuesday multi-micro evaluation.
Update `RUN.md` and `READINESS.md` (historical v44 calibration vs current v45 qualification, the approved transition, Monday's P7
limitation). Keep exit 0 meaning "no blocking finding", never an authorization.

## Tests (owner's rule: regression tests that fail on `prev/` and pass on yours; no re-review)

Extend `impl_readiness/checks/test_review.py` and its samples: a positive mixed-build chain (v44 calibration + v45 install/flats/ordinary/
drills with the approved transition), negatives for an arbitrary build mismatch, a v45 receipt passed as v44 evidence and vice versa,
a missing transition proof, a wrong R2 predecessor, split postings that do not sum, an unexplained correction; keep the legacy
self-contained fixtures passing. Run from `bot/` before (`prev/bot`) and after: `python3 -IB impl_readiness/checks/test_review.py` and
`python3 -IB install_fe/tests/test_flat_env.py`. Record commands and totals in `TEST_RESULTS.txt`, per-file summaries and diffs in
`CHANGES.md`. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
