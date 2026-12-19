Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine; simulated DEMO account
only. Work in your current folder (`bot/impl_brackids`): `bot/` holds copies of the deployed kits; edit ONLY `bot/ord_fe/`, `bot/ord_ff/`
and `bot/impl_livewatch/`; everything else is reference. `prev/bot/` is the same EXACT mirror of the deployed kits for before-runs. The mirror includes the private masked evidence where the
deployed kits keep it: `bot/cal_fe/run_20261217/` (accepted 17 Dec calibration run) and the dated `bot/rehearsal_fe/1217_*` receipts (read
them, never quote raw lines); `I179_v45_plan.md` and `R149_cal_evidence.md` lie beside `bot/`. Tests must run unchanged in the deployed
layout: find evidence in the kits, never in a workspace-only folder.
You MAY and SHOULD run read-only local commands and the kits' offline suites. Do not contact the box or any other machine; no network;
no other agents.

## The finding (scoped review R161 §1.1, verified by the session in the real log)

Like the entry, NinjaTrader 8.1.9.1 (Simulation) creates the stop and target with a TEMPORARY 32-character lowercase hex order ID: the
strategy log of 17 Dec shows `18:30:01.235 retaining account evidence Stop loss <32-hex> Initialized filled 0` and the same for
`Profit target`; the stop's numeric provider ID appears in `order <id> Stop loss (<entry signal>) ...` callbacks from .284, the target's
from .358 (`bot/cal_fe/run_20261217/morning_sr_201827_final.txt`, CashValue/order/retaining lines; the masked database rows are in
`1217_reconcile_CAL_201953_*.txt`). The deployed ordinary evaluators only build ID aliases from return lines (`entry return`, FPX
`returned order`), so a bracket's temporary-ID evidence line fails as "unpaired order" (`ord_fe/state_eval.py` ~618-624; check the
equivalents in `ord_ff/state_eval.py` and `impl_livewatch/live_watch/live_eval.py`). Every ordinary trade would fail its evidence check.

## The rule (owner decision 32, 17 Dec ~21:48, applied to the strategy in round I178b; mirror it in the evaluators)

"accept an unfilled bracket's switch from its temporary ID to its provider ID only with proven identity: same order, unchanged terms,
matching parent and quantity, compatible OCO, zero fills, no competing observation. Every unexplained alias is still refused."
Concretely: a bracket evidence line with a 32-hex temporary ID is accepted only when it is unfilled (filled 0, state Initialized or
Submitted), and exactly one bracket order of the same name, parent signal (the entry signal in parentheses), action, quantity, stop/limit
terms and compatible OCO then appears with one final numeric provider ID that is the database/tab order every other check uses; the
temporary ID is never used for another order, never equals a final/database/execution ID and never reappears after the final ID; with
several micros (PerEntryExecution: several same-named brackets) the mapping must be unique by terms, OCO and parent, else fail. Keep the
existing return-line aliases (I177) and every other check unchanged; numeric IDs keep their exact comparison.

## Tests (owner's rule: regression tests that fail on `prev/` and pass on yours; no re-review)

In each kit's suite: the exact 17 Dec bracket sequence (synthetic IDs, real shape) passes; staggered transitions (stop final first,
target still temporary at the stop callback) pass; adverse: changed terms, other parent, quantity, OCO, a fill under the temporary ID,
a reused temporary ID, two candidate brackets with identical terms (ambiguous), a temporary ID equal to a database ID: each fails with
its reason. Every existing case still passes. Run from `bot/` before (`prev/bot`) and after: `python3 -B ord_fe/tests/test_ord.py`,
`python3 -B ord_fe/tests/test_sunmon.py`, `env TMPDIR=/tmp python3 -B ord_ff/tests/test_ord.py`, and the livewatch suite
`(cd impl_livewatch && python3 -B live_watch/tests/test_live_watch.py)` with PowerShell (`mkdir -p /tmp/h/.local && ln -sfn
/home/<user>/.local/pwsh /tmp/h/.local/pwsh && ln -sfn /home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk`; `HOME=/tmp/h DOTNET_ROOT=/home/<user>/.dotnet-sdk
PATH=/tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:$PATH`; if its wrapper cannot run in your sandbox, run the evaluator cases directly and
say so; the session reruns all suites). Never reuse a variable name that an enclosing function already uses for something else (a
previous round broke live_eval that way). Put `CHANGES.md` and `TEST_RESULTS.txt` in THIS folder (not inside a kit). End your final
message with "IMPLEMENTED" or "NOT COMPLETE".
