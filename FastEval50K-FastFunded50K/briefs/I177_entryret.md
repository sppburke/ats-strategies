Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K (build v44) on the owner's own test machine; simulated
DEMO account only. Work in your current folder (`bot/impl_entryret`): `bot/` holds copies of the deployed kits (edit ONLY the files named
below and their tests/fixtures; the rest are reference copies), `prev/bot/` is the unchanged copy (do not edit; use it for the before-runs),
`ref/FastEval50K_v44.cs` is the installed v44 source (read-only reference). You MAY and SHOULD run read-only local commands to read any
file and run the kits' offline suites (commands below). Do not contact the box or any other machine; no network; no other agents.

## The finding (17 Dec 2026 DEMO calibration, verified by the session)

The calibration trade itself was normal, but the B7 check `cal_fe/tools/demo_reconcile2.py` failed exactly one of 206 checks:
"one entry return line: the pending signal and the entry order ID" (line ~458). The real bot log had this shape (values here are synthetic):

```
2026-12-17 18:30:01.017 entry return FPL1_1111aaaa2222bbbb3333cccc4444dddd 9f00e1d2c3b4a5968778695a4b3c2d1e
2026-12-17 18:30:01.020 retaining account evidence FPL1_1111aaaa2222bbbb3333cccc4444dddd 9f00e1d2c3b4a5968778695a4b3c2d1e Initialized filled 0
2026-12-17 18:30:01.120 order 700000000100 FPL1_1111aaaa2222bbbb3333cccc4444dddd () Buy Submitted qty 1 filled 0 ...
2026-12-17 18:30:01.121 order 700000000100 FPL1_1111aaaa2222bbbb3333cccc4444dddd () Buy Accepted qty 1 filled 0 ...
```

followed by the fill, execution lines and the bracket, all naming the numeric Simulation order ID. (Take the exact layout of the order,
execution and evidence lines from the source and from the kits' existing parsers and fixtures, not from this sketch.) Cause:
`ref/FastEval50K_v44.cs:3064` logs `entry return <name> <returned.Id>` right after submission, and `OrderObservation` takes
`Id = o.OrderId` (line ~1693) while the order is still `Initialized`. At that moment NinjaTrader 8.1.9.1 (Simulation connection) reports a
temporary 32-character lowercase hex order ID. About 0.1 s later the same, uniquely named order carries its final numeric ID (700000000100
above). The NinjaTrader database (Orders: Id = integer row id, OrderId = the final numeric ID; Executions.OrderId = the same) never stores
the temporary ID. The bot itself handles the change (`entryIds`, aliases); the checkers assume the return line already carries the final ID.
`ref/FastEval50K_v44.cs:6518` logs `<FPX name> returned order <placed.OrderId>` the same way, right after submission (no real FPX
evidence exists yet; treat it identically).

## The rule to implement (owner decision 26, 17 Dec ~19:35, verbatim)

"accept the submission-time ID only if it is that order's single return line and the same uniquely named order then appears with its final ID".
Concretely, a return line (entry return, FPX `returned order`) is accepted when its ID equals the order's final ID (as today), OR when ALL hold:
1. the ID is 32 lowercase hex characters (a submission-time ID), and it is the only return line for that order name in the run;
2. the order name is unique to that order (pending signal for the entry, the attempt name for FPX), and later order observations of that
   same name show exactly one final ID, which is the ID every other check already uses (database/tab order, executions, bracket OCO ...);
3. the temporary ID is never used for any other name, never equals any final, database or execution ID, and never appears again after
   the final ID (a "retaining account evidence" line for the same name and ID, state Initialized, is allowed and must agree if present).
Anything else still fails with a clear reason (other name, two return lines, reused temporary ID, numeric ID different from the final ID,
temporary ID never followed by the final ID, etc.). `null` returns keep their current handling. Do not weaken any other check; the CAL
arithmetic must still wait until every identity check passes.

## Files to change (each has the same assumption)

- `bot/cal_fe/tools/demo_reconcile2.py` (CAL and FLAT; entry return ~389/458, FPX strict pattern ~371)
- `bot/rehearsal_fe/demo_reconcile2.py` (same code, ~366/435, FPX ~348-360)
- `bot/drills/drill_reconcile.py` (~675/744 and its FPX pattern)
- `bot/ord_fe/state_eval.py` (~375 `entry return` equality; FPX return handling) and `bot/ord_fe/tests/fixture.py`
- `bot/ord_ff/state_eval.py` (~407 and ~414) and `bot/ord_ff/tests/fixture.py`
- `bot/impl_livewatch/live_watch/live_eval.py` (~1260 `returns`, and wherever returns are compared with orders; FPX return lines)
Share nothing across kits at runtime (each kit stays self-contained, as now). Keep the masked-output and read-only behaviour unchanged.

## Tests (owner's rule: regression tests that fail on `prev/` and pass on yours; no re-review)

In each kit's existing suite add: (a) the 17 Dec shape above with synthetic values: PASS; (b) negatives: temporary ID on another name,
two return lines, temporary ID equal to another order's ID or reused later, numeric return ID different from the final ID, temporary ID
never followed by the named order's final ID: FAIL with the reason; (c) the same positive/negative pair for an FPX return where that
kit checks FPX returns. Every existing case must still pass. Run each suite on `prev/bot` (before) and `bot` (after), from the `bot` folder:

```
python3 -B cal_fe/tests/test_cal_eval.py ; python3 -B cal_fe/tests/test_thursday.py ; bash cal_fe/tests/test_morning.sh
bash cal_fe/tests/test_watch_e2e.sh ; bash cal_fe/tests/test_reconcile.sh ; python3 -IB rehearsal_fe/tests/test_thursday.py
env TMPDIR=/tmp bash drills/tests/run_all.sh ; python3 -B ord_fe/tests/test_ord.py ; python3 -B ord_fe/tests/test_sunmon.py
env TMPDIR=/tmp python3 -B ord_ff/tests/test_ord.py ; python3 -IB impl_readiness/checks/test_review.py
(cd impl_livewatch && python3 -B live_watch/tests/test_live_watch.py)
```

The livewatch suite needs PowerShell: `mkdir -p /tmp/h/.local && ln -sfn /home/<user>/.local/pwsh /tmp/h/.local/pwsh && ln -sfn
/home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk`, then run it with `HOME=/tmp/h DOTNET_ROOT=/home/<user>/.dotnet-sdk
PATH=/tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:$PATH`. If a suite cannot run in your sandbox, say which and why (the session reruns all 24).

Record the exact commands and totals (before and after) in `TEST_RESULTS.txt` and a per-file summary with the diffs in `CHANGES.md`
(both in this folder). End your final message with "IMPLEMENTED" or "NOT COMPLETE".
