Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO account
only. Work in your current folder (`bot/impl_instflat`): `bot/` holds copies of the deployed kits; edit ONLY `bot/install_fe/` and
`bot/rehearsal_fe/` (and `bot/cal_fe/diag_conn.py` documentation/argument handling); every other folder is reference. `prev/bot/` holds
the unchanged copies for before-runs. `private/` holds PRIVATE masked evidence: `run_20261217/` (the accepted 17 Dec calibration run
folder) and `I179_v45_plan.md` (the read-only plan you implement). You MAY and SHOULD run read-only local commands and the kits' offline
suites. Do not contact the box or any other machine; no network; no other agents.

## Owner decisions in force (verbatim labels)

27 "Fix in v45 first"; 28 "Install Fri, swap after (Recommended)": install v45 in Friday 18 Dec's 16:00-16:50 CT break OVER THE PRESERVED,
STOPPED v44 CALIBRATION STATE (retained-state installer), the record swap right after (~17:10; Sat 10:45 fallback; separate round I180b);
29 keep the 17 Dec calibration (R149) if the v45 review confirms equivalence; 30 "Delayed start after flats (Recommended)": full v45 flat
tests A2-A13 on Sunday 20 Dec after 17:00 on the RECOVERED record (trading date 2026-12-21), then the ordinary session (separate round);
31 if Friday's gate is missed, keep v44 installed and off and install v45 in Monday's break.

## Implement exactly I179 section 2.1, section 2.2 and section 5 items 1, 3, 4 and 6

- Item 1, freeze the v44 evidence: archive Thursday's complete install evidence (install_run_160022.log, target.env, pins, every 0x/1x
  receipt and JSON, both CSVs, comparisons, step-12 results; manifest with sha256) into a dated, read-only archive folder before any v45
  staging, and retire the three v44 seed files (`10_loaded_mvid.txt`, `10_seed_attempt.txt`, `10_seed_output_verified.txt`) exactly once
  (like `seed_v43_1216/`); staging must refuse to run while unarchived v44 evidence or a stale seed is present, and v45 receipts must
  never satisfy v44 checks or vice versa. Keep the Thursday flat helper `flat_env_1217.sh` and its receipts untouched.
- Item 3, staging and placement: add v45 to `stage_fe.sh` (review location `bot/review_v45`, implementation `bot/impl_v45`) and V44 to
  the predecessor allowlist in `install_fe.sh` step 4; `pins.env` gets a `V45=` line whose value the SESSION inserts after the review
  (use a clearly invalid placeholder in your copy and test with a synthetic pin); TAG 1218 on Friday; correct NEW retry, downgrade and
  unknown-source refusals; first-attempt seeding for v45 (never reseed on retry).
- Item 4, retained-state A1: an explicit retained-calibration mode (fresh mode stays strict) that, before and after installation,
  verifies the exact R3 account state (orders 12 / executions 7 with their identities and terms, no position, no working order, cash
  50542.70) and the exact five-file single-stem FastEval50K DEMO inventory (marked RECOVERY record, R3 log ending in R3's stop, frozen
  heartbeat, lock, gate; no manual switch; no extra file), and refuses any changed cash, substituted order, changed fill terms,
  extra/missing file, manual switch, changed heartbeat, modified log or changed marker. `launch_fe.sh`: dated, unambiguous log name and a
  break-deadline check before committing installation operations.
- Item 6, recovered flat qualification for Sunday: a separate helper `install_fe/flat_env_1220.sh` (BUILD v45, TAG 1218, DAY 2026-12-21,
  the v45 loaded MVID, verified recovery inputs from the swap receipt); `rehearsal_fe` RUNBOOK_fe.md, FLAT_fe_checklist (a Sunday
  checklist; keep Thursday's as history), `state_eval.py` (recovered-start route: the accepted stopped prefix through R3, then exactly one
  new start; recovered balances for A4/A7/A8/A11/A12 after the Dec 18 -> Dec 21 rollover; never present marked R3 as a clean restart),
  `demo_reconcile2.py` + `reconcile.sh` (retained ACCOUNT and recovered FLAT profiles: sealed post-calibration reference = original
  9/5 baseline + R3's verified 3 orders / 2 executions, cash 50542.70, no new activity), the CT-date receipt naming (Sunday `1220`
  receipts vs the Friday `1218` install tag, linked by a manifest), and `cal_fe/diag_conn.py` taking the full run ID. Expected record
  values: after the swap: start 50565.08, floor -2000, four dates 2026-12-18, confirmedProfit -22.38, modelProfit -22.50, dayPnl -22.50,
  status empty, recoveryRequired 0; after Sunday's first flat startup: four dates 2026-12-21, confirmedProfit -22.38, modelProfit -22.38,
  dayPnl 0; no second rollover on the second flat start. Account for the strategy's double round-trip serialization (I179 end of 2.1).

## Tests (owner's rule: regression tests that fail on `prev/` and pass on yours; no re-review)

Extend `install_fe/tests/test_flat_env.py`, `rehearsal_fe/tests/test_thursday.py` (or a new Sunday test file in the same suite) and
`cal_fe/tests/test_thursday.py` where affected, covering every refusal listed above plus the complete Sunday chain (marked R3 -> swap ->
rolled A4 -> handoff -> stopped R1 -> locked release -> clean R2 -> A13) with fixtures in the formats the kits write, built from the
private evidence's shapes (synthetic IDs). All existing cases must still pass. Run from `bot/` before (`prev/bot`) and after:
`python3 -IB install_fe/tests/test_flat_env.py`, `python3 -IB rehearsal_fe/tests/test_thursday.py`, `python3 -B cal_fe/tests/test_thursday.py`,
`bash cal_fe/tests/test_reconcile.sh`, `python3 -IB impl_readiness/checks/test_review.py`. Record commands and totals in
`TEST_RESULTS.txt`, per-file summaries and diffs in `CHANGES.md`. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
