You are conducting a strict, read-only independent review (R172) of a surgical fix just applied to our four next-gen NinjaTrader 8 strategies to remediate a live-only NinjaTrader 8.1.9.3 bug caught on Stage 2 Calibration Trade #1 (`LucidPro $50K`, Mon Dec 21 09:00-09:49 CT).

## Background & What Was Changed
On live Trade #1 (`FastEval50K v46`, 1 micro MNQ 03-27), `ReadExposure()` logged `signed strategy -1, PositionAccount 0, account row -1, ledger -1: discrepancy` inside `WatchTick` 25s after entry, latching `HOLD` + `ownershipLost` — while logging `PositionAccount -1: agree` on 49/49 consecutive 1-minute bar closes (`OnBarUpdate(BIP=0)`).
Root cause (proven via IL reflection on `NinjaTrader.Core.dll` + NT8 docs):
- `Position` = `Positions[BarsInProgress]`, `PositionAccount` = `PositionsAccount[BarsInProgress]`, `Instrument` = `Instruments[BarsInProgress]`.
- With `AddDataSeries(BarsPeriodType.Minute, 59)`, `PositionsAccount[1]` is always `Flat (0)` on secondary series of the same instrument.
- `WatchTick` called 2-arg `TriggerCustomEvent(action, null)` instead of 3-arg `TriggerCustomEvent(action, 0, null)`, leaving `BarsInProgress == 1` ~90% of the time between 1-min bar closes; async callbacks (`OnOrderUpdate`, `OnExecutionUpdate`, `OnPositionUpdate`, `OnAccountItemUpdate`) can also run with `BarsInProgress == 1`.

Changed files (10 total):
- `2026-12-14-fast-pass/bot/impl_v47/FastEval50K.cs`
- `2026-12-14-fast-pass/bot/impl_ff8/FastFunded50K.cs`
- `2026-12-14-fast-pass/bot/impl_mffu_eval_v1/FastEval50K_MFFU.cs`
- `2026-12-14-fast-pass/bot/impl_mffu_funded_v1/FastFunded50K_MFFU.cs`
- `2026-12-14-fast-pass/bot/impl_v47/tests/StrategyTests.cs`
- `2026-12-14-fast-pass/bot/impl_v47/tests/SHA256SUMS`
- `2026-12-14-fast-pass/bot/impl_mffu_eval_v1/tests/Stub.cs`
- `2026-12-14-fast-pass/bot/impl_mffu_eval_v1/tests/MffuEvalTests.cs`
- `2026-12-14-fast-pass/bot/impl_mffu_funded_v1/tests/Stub.cs`
- `2026-12-14-fast-pass/bot/impl_mffu_funded_v1/tests/MffuFundedTests.cs`

## Review Focus (Strict Realistic-Impact Calibration)
Inspect the actual diff (`git diff` if in git, or compare against `impl_v46`/`impl_ff7` and read the changed sections in all 10 files) and evaluate ONLY realistic, concrete live NT8.1.9.3 failure modes:
1. **NT8.1.9.3 Compilation & Runtime Safety:**
   - Do `Positions`, `PositionsAccount`, `Instruments`, `TriggerCustomEvent(Action<object>, int, object)`, `Closes[0][0]`, `Highs[0][0]`, `Lows[0][0]` compile cleanly under NinjaTrader 8.1.9.3 (`StrategyBase` / C# 7.3) with zero ambiguity, null-dereference, or IndexOutOfRange risk (including during `State.Historical`, `State.Transition`, `State.Realtime`, `State.Terminated`, or before bar 0 loads)?
2. **Completeness of `BarsInProgress` Safety Across All Async Callbacks:**
   - Are there ANY remaining `BarsInProgress`-dependent property reads (`Position`, `PositionAccount`, `Instrument`, `Time[0]`, `Close[0]`, `High[0]`, `Low[0]`, `Bars`, `CurrentBar`, `GetCurrentBid()`, `GetCurrentAsk()`) reachable from `WatchTick`, `OnOrderUpdate`, `OnExecutionUpdate`, `OnPositionUpdate`, `OnAccountItemUpdate`, `OnConnectionStatusUpdate`, or `OnBarUpdate(BIP=1)` that could realistically misbehave, throw, or corrupt state when `BarsInProgress == 1` on real NinjaTrader 8.1.9.3?
   - Check specifically:
     - `TrySubmitExit`, `DispatchSafe`, `ProtectionSafe`, `BookTrade`, `ConfirmTrade`, `AccountFlat`, `ObserveUnbound`, `OnOrderUpdateCore`, `OnExecutionUpdateCore`, `OnPositionUpdateCore`, `OnAccountItemUpdateCore`, `TelStartTrade`, `TelFill`, `TelComplete`, `TelBar`!
3. **Safety Invariants Preserved (No Fail-Open Weakening):**
   - Does `ReadExposure` still fail closed on ANY genuine `Positions[0]`, `PositionsAccount[0]`, `Account.Positions`, or foreign-instrument mismatch?
   - Are the new unit tests & negative controls genuinely testing the fix (not tautological)?
4. **Frozen Files & Parity:**
   - Confirm zero edits to `impl_v46`, `impl_ff7`, `impl_livewatch`, `impl_vpskit/vps_bundle_v46`.

Output a concise review with explicit `VERDICT: GO` or `VERDICT: NO-GO`, listing ONLY realistic Blocking findings (with exact file:line and failure mechanism) and separating any non-blocking notes.
