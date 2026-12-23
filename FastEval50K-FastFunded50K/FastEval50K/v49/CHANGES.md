# FastEval50K v49

`impl_v47/FastEval50K.cs` SHA-256
`19f303254050d648421d947725f1afb75aa24c0152e5c4f69fdf7fc02cd1e557`

The directory keeps its v47 name so existing scripts still work. The last v47 source was `3eb0c124ec87094c70c498f0c8f7880328b6250d18a4f63c7ffaec595919ab64`.

## 2026-12-23 · v49 live account evidence and missing bars

- **SPD-072.** The 26 account reads retry up to three times in 5 ms waits, starting each retry within a 15 ms monotonic budget. A late acquisition keeps the lock. Entry, cancellation and FPX paths recheck their dispatch windows after waits. If a final read waits, cancellation and FPX checks refresh the quote, bracket protection and account evidence once. A second wait defers dispatch to the next tick. Ledger acquisition and the emergency HOLD attempt stay zero-wait. An exhausted evidence read produces one `EvidenceContention` HOLD, including at startup. The optional drill order scan still skips a busy collection.
- **SPD-074.** A single structured `signal_blocked` observation reports the first missing VORB minute per session and each affected VBreak2 bucket close in Chicago time. Minute zero denotes an invalid VBreak2 session start. The wire format requires a side, so `LONG` is a placeholder for these directionless events. Current-session gaps found during historical preload publish at live startup. A failed telemetry write cannot trigger a HOLD.
- The strategy name, sizing, stops, targets, account record format 9 and Fleet protocol are unchanged.

The offline callback suite passed 189 groups and 4,183 assertions. The shared `impl_v47/tests/run_tests.sh` runner compares v48 from `backup_before_v49_1223` with v49 on 18 synthetic one-minute scenarios using the NT8 stub. All 25 round trips matched, including sides, bracket values, quantities and orders. The runner also exercises 36 live and preload cases, a failed log write, 125 forced holds, all three dispatch deadlines and 100 cash-versus-fill races per CPU configuration.

## v48: combined-net cache-only evidence check (SPD-021, 2026-12-22)

Hardened `OnTrail`, `NetEndsTrail`, and `CashPathAgrees` (from `b3f763eaaa3a66ecb0d6ca45b2ea32a744a763987f39d04c128268b7ca98f4c9`) so an unexplained cache-only balance (`cacheDebits` or non-trail `observedCash`) cannot bypass fail-closed rejection when the broker settles in a single combined final net update, and guarded `OnTrail` against trail overflow. 189 groups and 4,179 assertions passed (`R176` delta-reviewed).

## v48: multi-fill cash settlement (2026-12-22)

On 22 December v47 closed a 5-micro short with exactly the expected cash and still latched `HOLD: state write failed: recovery changed during final commit`. Both sides had filled in two parts. Tradovate posts each closing fill's fee and then one gross amount per entry price, so the fees and lots of several fills interleave. The strategy expected every exit fee first and then a single gross posting.

The replay uses a synthetic starting balance of $39,799.00 and preserves each cash change.

| Synthetic cash | Change | Explained by |
| ---: | ---: | --- |
| 39,798.50 | −0.50 | Entry fee, 1 micro |
| 39,796.50 | −2.00 | Entry fee, 4 micros |
| 39,794.50 | −2.00 | Exit fee, 4 micros |
| 40,298.50 | +504.00 | 3 micros, 27,729.75 to 27,645.75 |
| 40,467.00 | +168.50 | 1 micro, 27,730.00 to 27,645.75 |
| 40,466.50 | −0.50 | Exit fee, 1 micro |
| 40,634.00 | +167.50 | 1 micro, 27,729.75 to 27,646.00 |

This round shares the v48 label. The previous round's source was `34942d2adbc8a83c8fe30d86040aafb17347edf70c7dc49c1597be060fd93d44`. FastFunded50K v9 and both MFFU v2 builds have the same fix.

- **Ordered trail.** Every cash event since the entry is kept in order with its monotonic time, up to 512 of them. Each new entry clears it.
- **Proof at settlement.** The single-fill path is unchanged. If it does not apply, `CashProven` must explain every event on a cash-only account. The whole entry debit comes first. After that an event is either exit fees, in whole micros or components within 5 ms, or the exact gross of closed lots. Lots can pair with the entries in any order, and one event can close several. Every fee and every closed micro is used once.
- **Proof before FPX.** The same fault blocked FPX. After a target closed part of a position with two entry prices, the second lot's posting vetoed the scheduled exit of the rest. `MatchedPartial` now also accepts a close that the trail proves.
- **Stricter fallback.** The older check compared balances without their order, so a balance that came back after the net passed. On cash-only accounts one update can still carry the last fees and lots together, but only after the whole entry debit or closes already proven, and no balance can return.

### Still on HOLD

- Any event the fills cannot explain, a missing or extra fee, half a fee that takes longer than 5 ms, or a balance that only the cache has shown.
- An entry fee that posts after exit cash has started to move.
- **Accounts with execution fees** (`CashOnlyEntryPerMicro = -1`). They keep the old check, and the fills above still latch HOLD there.
- A trade whose search runs out of its fixed budget. None of 200,000 simulated trades of up to 40 micros and four fills per side did. About 1 in 3,000 did with up to eight fills per side across nine price levels.
- A HOLD that is already latched. This build does not release it.

A second FPX after a partly filled one across two entry prices is still withheld by the separate bracket coverage check.

**The Fleet replay still expects one fill per side.** `cash_components` in `impl_fleet/windows/fleet_replay.py` reports `cash fill ambiguity` and `unexplained cash change` for a trade that filled in parts, even though the strategy settled it. This round only updates the Fleet pins.

### Verification

189 groups and 4,158 assertions passed. The 14 new groups in [CashTrailTests.cs](tests/CashTrailTests.cs) run in all four suites. On the previous round 10 of them fail, 5 with the live HOLD message. All 480 Analyzer comparisons and all 5 CSVs still match v46.

- The four compiled strategies agreed with an independent exhaustive check on all 1,169,980 random small trades, valid and tampered.
- The largest order, 40 micros in eight fills on each side, is proven in about 0.005 ms. The longest search took 0.28 ms on .NET 8.
- Of 20 deliberate defects per family, the suites caught every one that changes a verdict. The one survivor drops an early exit that the final fee count repeats.

## v48: execution latency (2026-12-22)

On the live entries of 21 and 22 December, 120 ms and 213 ms passed between the `submitting` stamp and the `EnterShort()` return. Two rounds of latency changes share the v48 label. Neither was deployed on its own. The first round's source was `7d7e8d6a7243b83be18576b2dc5e572cca0870df2c11e071c86e5400ce0e5534`.

Signals, sizing, bracket prices, `Calculate.OnBarClose` and the format 9 record are unchanged.

### Round 2: compile early, write once, exit sooner

This round removes no check before an order or an exit.

- **Compiled at startup.** `StartLive` first runs `RuntimeHelpers.PrepareMethod` on every method of the strategy, once per process. Nothing is invoked and a failure is ignored. The Output window shows `live path prepared, methods=563, ms=...`. The log file does not. The Analyzer never gets there.
- **Retained clean record.** Before each entry, `ReconcileCore` saved the clean record and `SubmitLiveCore` replaced it with the recovery marker moments later. The first write is now skipped if the record is identical to the last clean one this run installed and the file still has the same length, write time and text. All of the account checks around that write still run, up to the same locks. Markers, settlements, drills, startup and any changed record or file still take the full flush and replacement.
- **Scheduled exits dispatch first.** `exit wanted` and `checking FPX...` wait in the same queue as the pre-submit lines and are written once `ExitLong` or `ExitShort` returns, or when the exit is refused. This covers the live path, `TrySubmitExit`. `ExitPosition` is Analyzer only and unchanged. Coverage text is formatted only if its numbers changed.
- **Less work per bar.** `HistoryComplete` no longer builds a temporary set. The dispatch return path no longer builds temporary arrays. The chart label is drawn only if its text changed.

### Round 1: disk writes out of the dispatch window

- **Deferred lines.** `recovery marker installed` and `submitting` are captured in memory with their pre-submit clock and written just before `entry return`. Every `Note` drains that queue first, so an abort, a HOLD or a callback inside the order call still logs after them in time order. A `finally` writes them when a refusal returns without logging.
- **One bracket gate.** `SetStopLoss` and `SetProfitTarget` share one `OrderGate()`. The `.manual` probe and the state checks between the two calls remain. The dispatch gate stays separate because `manual_on_fleet.ps1` opens the gate once, without a retry. It must find the gate free during the cash read.
- **Two fewer execution rescans.** Ordinary entries skip the `CheckCommissions()` before the dispatch gate and the one after the first cash and clock reads. Both passes before the order repeat it. Drills keep every check. The second `CashAt(preCash)` also stays. Without it, cash moved by the connection getter gets through.
- **Submission clock.** `TelSent` now takes the trade type. Drills keep `drillSent`, and ordinary trades read the session clock. Recorded times were already correct in v47, where the last entry check stored that clock in `drillSent`.

### Timing lines

Both use `Stopwatch.GetTimestamp()`. Each millisecond from the bar callback to the return of the order call falls into one field.

`waiting: dispatch timing ms barToSub=0.6 watch=0.2 recon=0.4 total=20.9 save=15.3 brackets=1.0 check=4.0 enter=0.5 barLag=0.0`

| Field | Milliseconds |
| --- | --- |
| `barToSub` | First instruction of `OnBarUpdate` to the start of `SubmitLiveCore` |
| `watch` | The part of `barToSub` up to the end of the bar's `SafeWatch` |
| `recon` | The part of `barToSub` from the signal to the `session` line |
| `total` | Start of `SubmitLiveCore` to the return of the order call. The next four fields add up to it |
| `save` | Account history snapshot and durable recovery record |
| `brackets` | Check of the prior history, bracket gate and both bracket calls |
| `check` | Cash read, reservation, dispatch gate and every check up to the order call |
| `enter` | The NinjaTrader order call |
| `barLag` | Bar close to the return of the order call, on the strategy clock. Omitted outside −2 to 120 seconds |

`barToSub` less `watch` and `recon` is the signal and sizing arithmetic.

`waiting: exit timing ms barToExit=0.2 prep=0.4 exitCall=0.3 barLag=0.0`

| Field | Milliseconds |
| --- | --- |
| `barToExit` | First instruction of `OnBarUpdate` to the start of `TrySubmitExit` |
| `prep` | Every exit check, up to the order call |
| `exitCall` | The NinjaTrader order call |

The watchdog and the callbacks have no bar to measure from. Their lines omit `barToExit`, or `barToSub` and `watch`.

### Behavior to know

- **The skipped write helps the first entry after a startup or a rollover.** A settlement clears the retained record on purpose, so later entries that day still write twice.
- Startup takes longer while the methods compile, about half a second in the offline stub.
- A log that is already unwritable still blocks an entry, because the `session` line is written right before submission. If the log fails after that line, the entry goes out and then HOLD latches. A failing log never stopped a scheduled exit. HOLD now latches after the exit instead of before it.
- A disk that fails behind a retained record is found when the recovery marker is written, still before any bracket or order.
- If the process dies inside an order call, the deferred lines are lost. The durable record is flushed before the brackets and still names the pending signal.
- `session` does not mean the session opened. `LiveReady` reconciles cash before every live entry, then writes this line. It stays synchronous because it proves the log is writable before an order.
- If someone deletes the chart label by hand, it returns when its text next changes.

### Verification

Run `bash impl_v47/tests/run_tests.sh` from `bot/`. See [combined results](tests/results.txt). 175 groups and 3,481 assertions passed, including 65 groups in [DispatchTests.cs](tests/DispatchTests.cs) and [SpeedTests.cs](tests/SpeedTests.cs) that all four suites share. All 480 Analyzer comparisons and all 5 CSVs still match v46. Both frozen readers, `live_eval.py` and `fleet_replay.py`, accept both timing lines inside trades closed by the strategy, and `impl_telemetry/schema.py` ignores them.

Offline stub on .NET 8 with full compilation, medians. NinjaTrader runs on .NET Framework, so the first live lines are the real measurement.

| Measurement | Before | After | Runs |
| --- | ---: | ---: | --- |
| First entry of a process, bar to order call | 153.8 ms | 12.3 ms | 11 processes each |
| Compiling during that entry | 190.5 ms | 1.5 ms | same |
| First scheduled exit, bar to order call | 17.1 ms | 0.9 ms | same |
| Reconciliation with an identical record | 4.1–5.4 ms, p90 21 ms | 0.05 ms | 200 calls, twice |

The first three rows compare one DLL with and without the startup compilation. What remains of the first entry is mostly the flush of the recovery marker.

Against the first round's source:

- Every cash, connection, clock, quote and fee read of the entry and exit passes was hit with every applicable fault: 7,339 cases over the four strategies. Orders, holds, hold reasons and the durable record were the same in all of them.
- The v45 harness gave the same verdict in all 31,846 cases over 26 sets. The 22,220 cases quoted for round 1 are three of those sets. With the two injection points moved to where v48 still has them, 22,202 pass and 18 fail. The same 18 fail on v46.
- Eleven deliberate defects, such as trusting the file blindly or skipping the account checks, were each caught by the new tests.

`DISPATCH_MATRIX=full` replays every read instead of the first and last one.

# v47 notes

The 21 December primary-series fix raised v47 to 110 groups and 1,373 assertions after the counts below were written.

## TELEMETRY_V1

Realtime logging starts after the three settings/build lines, startup and extra settings. Each event uses one invariant JSON object through `Note`. The Output window keeps the bare marker after the timestamp. On disk, look for `TELEMETRY_V1 ` after Fleet's diagnostic prefix. Ordinary diagnostics use `waiting: `. During initial reconciliation the file uses `signal skipped, ` for blocked signals and `no entry: CT session awaiting validation, ` for startup settings and other pre-validation diagnostics. The frozen reader flags bare markers and bare extra settings as incomplete.

- `trade_complete` uses accepted entry executions and the first and last execution times. Entry signals omit the GUID. Positive slippage is adverse. Stop and target fills use order prices, FPX uses the sampled bid or ask, and mixed exits use quantity-weighted expected prices with the last exit reason. MFE and MAE sample primary bars, existing protection quotes and closing executions. Unknown benchmarks and derived values are null. Unverified fees fall back to positive reported fees, then −1 with null actual net and drift.
- `signal_blocked` records a rejection or quantity reduction once per trading date, slot, bar time and reason. The estimated unconstrained quantity is for reporting only. Quantity reductions are logged after submission returns.
- `session_eod` captures the completed day before the floor and model roll. Drift is confirmed profit less modeled profit. Session counts cover the current strategy instance. A restored prior day can lack opening room and yardstick.
- `safety_event` uses fixed codes for faults, lost ownership, connection changes and manual switch transitions. No account names, paths, exception strings or provider identifiers enter the JSON.

Telemetry failures are discarded. Ordinary log failures retain their existing HOLD behavior. No changes to order decisions, cash reconciliation or the durable record. Analyzer mode emits no telemetry.

## R170

- **B1.1** With confirmed fills and no exits, FPX waits for the full positive cash-only entry debit. Tests cover two fills at $0.50 and $0.95 per micro, delayed posting and a zero debit at unchanged cash.
- **B1.2** A partial close can post whole exit fees before gross P&L. The strategy checks the fee count against the closed quantity and retains those balances for settlement only after the realized net matches. Unexplained movements still block FPX. The target regression follows $50,000.00 → $49,998.10 → $49,997.15 → $50,037.15, then closes the remaining micro by FPX for $10 gross and confirms $50,046.20.
- **B5** Only live sizing reserves a higher verified fee. At $2.90, 10 micros with a 394-tick stop and 606-tick target use $1,999 of $2,000. Analyzer sizing and modeled P&L keep `CostPerMicro`. The same Analyzer signal retains v46’s 396-tick stop and 604-tick target.

## Earlier changes

- **B1** Reconcile monotonic entry debits across fills. Pending quantity only bounds early cash. Dispatch checks actual entry commissions or the complete cash-only debit. Each completed debit ends its 5 ms component window. Cache lag blocks dispatch until balances agree. Partial exits and final settlement retain intermediate entry balances.
- **B2** After 60 seconds a flat, clean calibration logs one reconciliation note. The original HOLD and recovery marker remain. Working orders or exposure still raise the cleanup fault.
- **I1** The extra settings follow startup because the frozen parser requires exactly three preceding lines.

## Offline verification

Run `bash impl_v47/tests/run_tests.sh` from `bot/`. See [combined results](tests/results.txt). Roslyn C# 7.3 with warnings as errors and offline NT8 stubs returned 0 standalone and 0 jointly with Funded v8 and both MFFU v1 strategies. No warnings, errors or symbol collisions.

107 groups and 1,344 assertions passed with zero failures. Coverage includes 20/200/1,500 ms gaps, pre-fill and split cash, stale caches, partial exits, 11:15 and 14:30 CT deadlines, a delayed 15:05 CT watchdog, vetoes, sizing, 65-second calibration checks and startup. All 480 synthetic Analyzer comparisons against v46 matched at rates −1, 0, 1.88, 2.00 and 2.90, with 480 completed round trips.

All 5 Analyzer CSVs matched byte for byte. Python checked 168 emitted lines for strict JSON, field types and privacy. Synthetic NT8 callbacks covered exact values, delayed cash, duplicate fills, partial closes, canceled entries, consecutive trades, missing prices, write failures and a throwing Print callback.

Both frozen readers passed. The `live_eval.py` open-slot startup check included all four event types. Direct `fleet_replay.py` checks included a synthetic trade, normal startup and delayed initial cash. Both Fleet runs returned empty issue lists. No replay filters or parser modifications were used. All verification used offline stubs and synthetic evidence. No live deployment was performed.

The separate live evaluator evidence mode still targets Eval v45/v46. Its cash-component checker assumes one fill per side.

## Separate importer

The local `impl_telemetry/schema.py` inspected during verification requires `alias` on trades and `orWidthPts` at session close. It also restricts nulls and reason codes. These strategies keep the requested four-event schema and omit account aliases. The importer rejected the trade and end-of-day samples. Neither frozen log reader depends on this importer.
