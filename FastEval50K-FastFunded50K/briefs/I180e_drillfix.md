Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO account
only. Work in your current folder (`bot/impl_drillfix`): `bot/` holds copies of the deployed kits; edit ONLY `bot/drills/` and
`bot/impl_drillrec/`; everything else is reference. `prev/bot/` is the same EXACT mirror of the deployed kits for before-runs. The mirror includes the private masked evidence where the
deployed kits keep it: `bot/cal_fe/run_20261217/` (accepted 17 Dec calibration run) and the dated `bot/rehearsal_fe/1217_*` receipts (read
them, never quote raw lines); `I179_v45_plan.md` and `R149_cal_evidence.md` lie beside `bot/`. Tests must run unchanged in the deployed
layout: find evidence in the kits, never in a workspace-only folder. You MAY and SHOULD run read-only local commands and the kits' offline suites. Do not contact the box or any
other machine; no network; no other agents.

## Owner decisions in force (verbatim labels)

22 "Run them without me (Recommended)" (the session runs Monday's drills alone, standing consent for the D2 DEMO NinjaTrader restart);
23 "Auto-login like installs (Recommended)"; 24 "Pre-authorize one more" (one extra D2 HOLD allowance only if D1 used its HOLD but
ended fully settled); 25 "Waive P7 for DEMO (Recommended)" (Monday 21 Dec's DEMO drills only: only the tested-independent-route part of
P7 is waived; all eight offline suites must pass; `owner_recovery.ok` keeps `supervised_ct=<evening>`); 27 "Fix in v45 first"
(v45 = v44 + ordinary cash-burst handling, calibration/DrillOnly path and record format unchanged); 28 v45 installed Friday 18 Dec;
30 Sunday's ordinary one-micro session on v45 after the v45 flat tests; Monday 21 Dec drills D1 (18:30 entry, 60 s connection cut) and
D2 (20:00 entry, NinjaTrader restart) on v45.

## Implement exactly I179 section 2.5 and section 5 item 8

- Bind the reviewed v45 identity and its loaded MVID for both drills: `drills/baseline.py` (require approved v45 for the current Monday
  route; keep history, fees, date, size and predecessor checks), `drills/RUNBOOK_drills_fe.md` and `QUESTIONS_drills.md` (v45, the
  decision-25 annotation at P7 and D1-0/D2-0, unchanged eight-suite requirement), and `impl_drillrec/drillrec/record_install_drill.sh`
  (require v45 and its bound current-run banner/MVID instead of `BUILD == "v44"`, so a settled drill record can be installed).
- Replay the measured 17 Dec cash component pattern through the drill adapters (`drill_eval.py`, `drill_state_eval.py`,
  `drill_reconcile.py`): preserve the type-4 rules, accept the authentic bounded bursts, reject an unexplained sampled intermediate value.
- Serialize box transports during D1: reserve the required heartbeat sample inside the confirmed cut without overlapping the
  disconnect/status/reconnect jobs (`drill_watch.sh`, `drill_conn.sh`, `transport.sh`); D2 keeps its full watch pause.
- Keep the drills' suite count at EIGHT (`drills/tests/run_all.sh` prints `ALL 8 TEST SUITES PASSED`; the submission-ID cases already
  run inside the drill_reconcile suite): add new cases inside existing suites, never a ninth suite.

- Bracket temporary IDs (owner decision 32, scoped review R161 §1.1): like the entry, the stop and target start with a temporary
  32-hex order ID (`retaining account evidence Stop loss <32-hex> Initialized filled 0`, then `order <numeric> Stop loss (<signal>) ...`
  callbacks 50-120 ms later). Wherever the drill evaluators pair evidence lines with orders, accept that switch only with proven
  identity: unfilled, same name, parent signal, action, quantity, stop/limit terms and compatible OCO, exactly one final provider ID
  equal to the database/tab order, the temporary ID never reused and never equal to a database or execution ID; ambiguity fails.
  Every unexplained alias is still refused.

## Tests (owner's rule: regression tests that fail on `prev/` and pass on yours; no re-review)

Cover: D1/D2 with retained ordinary history, the matching record and module, wrong predecessor, overdue admission, the conditional
HOLD allowance, failed login, duplicate restart, non-overlapping D1 observation, the 17 Dec component replay and an unexplained
intermediate value. Every existing case still passes. Run from `bot/` before (`prev/bot`) and after: `env TMPDIR=/tmp bash
drills/tests/run_all.sh` and, with PowerShell (`mkdir -p /tmp/h/.local && ln -sfn /home/<user>/.local/pwsh /tmp/h/.local/pwsh && ln -sfn
/home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk`; `HOME=/tmp/h DOTNET_ROOT=/home/<user>/.dotnet-sdk PATH=/tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:$PATH`),
`(cd impl_drillrec && python3 -IB drillrec/test_record_install_drill.py)`. Record commands and totals in `TEST_RESULTS.txt`, per-file
summaries and diffs in `CHANGES.md`, both in THIS folder (not inside a kit). Never reuse a variable name that an enclosing function already
uses for something else (a previous round broke live_eval that way). End your final message with "IMPLEMENTED" or "NOT COMPLETE".
