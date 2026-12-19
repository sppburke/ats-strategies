Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO account
only. Work in your current folder (`bot/impl_instflat2`). `bot/` is an EXACT mirror of the deployed kits with round I180a applied
(install_fe, rehearsal_fe, cal_fe changes; read `I180a_CHANGES.md`, `I180a_TEST_RESULTS.txt`, `I180a_instflat.md` and `I179_v45_plan.md`
here). `prev/bot/` is the exact pre-I180a deployed state. Unlike I180a's workspace, this mirror contains everything the deployed kits
hold: `install_fe/08_fwd/` (Thursday step-8 receipts), `install_fe/outclear/` (CODE used by install step 10: output_clear.py,
output_read.py), both Thursday Analyzer CSVs, the dated rehearsal_fe receipts and `cal_fe/run_20261217/` (private masked evidence:
read it, never quote raw lines). Edit ONLY `bot/install_fe/`, `bot/rehearsal_fe/`, `bot/cal_fe/diag_conn.py` and test files, plus
`bot/impl_archive/` if its interface must follow. You MAY and SHOULD run read-only local commands and the offline suites. Do not
contact the box or any other machine; no network; no other agents.

## What failed (the session's full combined run of all 24 suites in the deployed layout, after I180a was deployed; I180a is ROLLED BACK)

1. `install_fe/tests/test_flat_env.py` (9 failures, 1 error) and the Sunday tests inside `rehearsal_fe/tests/test_thursday.py` (7):
   `STOP: missing or invalid 08_fwd` and `IsADirectoryError: <mirror>/install_fe/08_fwd`: the v44 freeze (`identity.py`, `v44.sha256`)
   never met the real `08_fwd/` and `outclear/` directories. Decide correctly per item: `08_fwd/` is Thursday install evidence (freeze it
   recursively with per-file hashes); `outclear/` is installer code (not evidence; keep it in place and in use; pin it like other code if
   the identity check covers code).
2. `impl_archive` suite (3 failures: "STOP: files moved but step 12 did not confirm zero"): I180a changed `install_fe/12_state_check.py`;
   `impl_archive/archive/archive_state_fe.sh` and its tests rely on the old strict behaviour/output. Keep the existing callers working
   (preferred: the strict empty-DEMO mode stays the default with identical output; the retained mode is explicit), or update the archive
   kit consistently. I179 says impl_archive must not be used for this upgrade, but its suite must pass.

## Task

Fix both in `bot/` so that the whole I180a design (I179 sections 2.1/2.2, items 1, 3, 4, 6; owner decisions 28-31) holds in the REAL
deployed layout. Keep every I180a behaviour and test that is not part of these failures. Then run, from `bot/`, every suite that can be
affected, before (`prev/bot`) and after: `python3 -IB install_fe/tests/test_flat_env.py`, `python3 -IB rehearsal_fe/tests/test_thursday.py`,
`python3 -B cal_fe/tests/test_thursday.py`, `bash cal_fe/tests/test_reconcile.sh`, `python3 -B cal_fe/tests/test_cal_eval.py`,
`bash cal_fe/tests/test_morning.sh`, `bash cal_fe/tests/test_watch_e2e.sh`, `python3 -IB impl_readiness/checks/test_review.py`,
`(cd impl_recrec && python3 -IB test_verify_record_recovery.py)`, and with PowerShell (`mkdir -p /tmp/h/.local && ln -sfn
/home/<user>/.local/pwsh /tmp/h/.local/pwsh && ln -sfn /home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk`; `HOME=/tmp/h
DOTNET_ROOT=/home/<user>/.dotnet-sdk PATH=/tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:$PATH`) `(cd impl_archive && python3 -B
archive/test_archive.py)` and `(cd impl_recswap && python3 -IB recswap/test_record_swap.py)`. All must pass (say exactly which could not
run in your sandbox and why). Never reuse a variable name that an enclosing function already uses. Put `CHANGES.md` (delta to I180a
with diffs) and `TEST_RESULTS.txt` in THIS folder (not inside a kit). End your final message with "IMPLEMENTED" or "NOT COMPLETE".
