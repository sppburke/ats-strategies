# FastFunded50K v8

`impl_ff8/FastFunded50K.cs` SHA-256  
`ee8399a557eaedd948b349486a6b2bf945cd085e1c249db3332fda8429e48990`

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
- **B5** Only live sizing reserves a higher verified fee. At $2.90, preset 11 uses one micro at 396 ticks for $200.90 plus the $100 margin. With $122.50 of room, live sizing rejects a 40-tick stop. Analyzer sizing and modeled P&L keep `CostPerMicro`, so v7 and v8 both allow that stop at $2 modeled cost.

## Earlier changes

- **B1** Reconcile monotonic entry debits across fills. Pending quantity only bounds early cash. Dispatch checks actual entry commissions or the complete cash-only debit. Each completed debit ends its 5 ms component window. Cache lag blocks dispatch until balances agree. Partial exits and final settlement retain intermediate entry balances.
- **B2** A clean, flat calibration logs one reconciliation note after 60 seconds and stays on HOLD. A working order or open position still triggers the cleanup fault.
- **I1** Log extra settings after startup to preserve the three-line parser prefix. EnableNight reports preset 11's Strategy 6 flag. The line includes the funded preset and margin.

## Offline verification

Run `bash impl_v47/tests/run_tests.sh` from `bot/`. The shared driver builds [funded cases](tests/FundedTests.cs) against the standalone DLL. See [combined results](../impl_v47/tests/results.txt). Roslyn C# 7.3 with warnings as errors and offline NT8 stubs returned 0 standalone and 0 jointly with Eval v47 and both MFFU v1 strategies. No warnings, errors or symbol collisions.

112 groups and 1,346 assertions passed with zero failures. Coverage includes 20/200/1,500 ms gaps, pre-fill and split cash, stale caches, partial exits, 11:15 and 14:30 CT deadlines, a delayed 15:05 CT watchdog, vetoes, sizing, 65-second calibration checks and startup. All 480 synthetic Analyzer comparisons against v7 matched at rates −1, 0, 1.88, 2.00 and 2.90, with 460 completed round trips.

All 10 Analyzer CSVs matched byte for byte. Python checked 170 emitted lines for strict JSON, field types and privacy. Synthetic NT8 callbacks covered exact values, delayed cash, duplicate fills, partial closes, canceled entries, consecutive trades, missing prices, write failures and a throwing Print callback.

Both frozen readers passed. The `live_eval.py` open-slot startup check included all four event types. Direct `fleet_replay.py` checks included a synthetic trade, normal startup and delayed initial cash. Both Fleet runs returned empty issue lists. No replay filters or parser modifications were used. All verification used offline stubs and synthetic evidence. No live deployment was performed.

The separate live evaluator cash-component checker still assumes one fill per side.

## Separate importer

The local `impl_telemetry/schema.py` inspected during verification requires `alias` on trades and `orWidthPts` at session close. It also restricts nulls and reason codes. These strategies keep the requested four-event schema and omit account aliases. The importer rejected the trade and end-of-day samples. Neither frozen log reader depends on this importer.
