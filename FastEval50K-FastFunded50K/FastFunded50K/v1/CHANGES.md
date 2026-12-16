# FastFunded50K v1

**FastFunded50K v1 is not for live use until it has absorbed the v34 live corrections in [R124 §2](reviews/R124_code_review_v33.md#2-remaining-live-defects).** Those changes are outside this fork. The offline results cover historical behavior and selected simulated callbacks. An installed NinjaTrader 8.1.9.1 compile and Analyzer check remain open.

[Strategy](FastFunded50K.cs) · [Base](FastPass50K.cs) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Offline harness](harness_ff1.zip)

## Differences from FastPass50K v33

The base matches [BASE.txt](BASE.txt). The fork applies [the seven anchored edits](ref/apply_two_level.py) before removing the two selectors. The harness replays that patch and checks the remaining changes against `fork.diff`.

| Location in v1 | Difference | Reason |
| --- | --- | --- |
| [Header](FastFunded50K.cs#L1) | Replaced the v33 and evaluation summaries with the v1 differences and live restriction. | Identify the fork and its scope. |
| [Class](FastFunded50K.cs#L25) | `FastFunded50K` in the original `NinjaTrader.NinjaScript.Strategies.FastPass` namespace. | Both strategies can compile together. |
| [SetDefaults](FastFunded50K.cs#L596) | `Name = "FastFunded50K"`. | Select the funded bot independently. |
| [DataLoaded](FastFunded50K.cs#L652) | Print uses `FastFunded50K v1, module ` and `typeof(FastFunded50K)`. | Identify the loaded module and retain the Calculate suffix. |
| [StartLive](FastFunded50K.cs#L2665) | Same change in the Note immediately before `startup`. | Match the account log to the loaded build. |
| [PreparePaths](FastFunded50K.cs#L2548) | Use the `FastFunded50K` subdirectory. | Isolate all account files, including recovery and interlock files. |
| [Analyzer default](FastFunded50K.cs#L684) | Use the same new subdirectory when `TradeLogPath` is empty. | Separate both default exports. |
| [TradeLogPath](FastFunded50K.cs#L4845) | Corrected the folder in the displayed example. | Show the actual default path. |
| [Funded](FastFunded50K.cs#L4889) | Removed the grid property and its default assignment. The private getter always returns `true`. | Prevent the evaluation target and all evaluation branches from being selected. |
| [FundedVersion](FastFunded50K.cs#L4890) | Removed the grid property, its 0–10 range and default assignment. The private getter always returns `11`. | Prevent legacy presets. Removing the selector also removes the description added by patch edit 7. |
| [Funded fields](FastFunded50K.cs#L511) | Patch 1 adds `fRiskFrac2`. | Store the risk share at the lock. |
| [Preset validation](FastFunded50K.cs#L660) | Patch 2 accepts 11. | Allow the fixed selection through DataLoaded. |
| [Validation message](FastFunded50K.cs#L661) | Patch 3 includes 11 in the unsupported-preset exception. | Retain the patch verbatim. This exception is unreachable with the fixed getter. |
| [SetFundedPreset](FastFunded50K.cs#L991) | Patch 4 sets `fRiskFrac` to 0.075 for 11. | Risk 7.5% of room below the floor lock. |
| [SetFundedPreset](FastFunded50K.cs#L994) | Patch 5 sets `fRiskFrac2` to 0.10 for 11. | Use 10% once locked. |
| [FundedSize](FastFunded50K.cs#L1018) | Patch 6 selects the second share when `floorRel >= FloorLock`. | Include equality and respect the configured lock, which defaults to +$100. |
| [Historical ExitPosition](FastFunded50K.cs#L1105) | Capture `int countBefore = fundedOrders.Count;` immediately before the managed FPX call. | R124 §3.3 distinguishes earlier identities from rows created during this call. |
| [Historical binding](FastFunded50K.cs#L1111) | Immediately after assigning `fundedFpx`, test `fundedOrders.IndexOf(fundedFpx) < countBefore` and call `FailFundedRun("Reused funded FPX")` if true. | Reject an alias of a cancelled FPX before its settlement can authorize a payout. |
| [Analyzer job](queue_fastfunded50k_v1.json) | New run ID and strategy. Removed both selectors from all parameter lists. Required the end date and four dated exceptions alongside `BacktestChain`. | The inherited engine withholds final settlement with an empty end date. Four missing session closes prevent a full strict replay of the supplied history. |
| [Operator procedure](RECOVERY.md) | Updated strategy, folder, build, comparison and preset identifiers. | Point recovery at the funded instance while preserving the gate and handoff procedure. |

### Fixed selection and unchanged behavior

Private expression-bodied getters have no setter or backing field. Neither a template nor an optimization can change them. This keeps all call sites intact and avoids compile-time unreachable-code warnings. The existing format-9 loader rejects an evaluation record or a different funded preset. The 27 remaining NinjaScript properties keep their defaults, including `BacktestChain=false`.

The only enabled slots are VORB at the open and VBreak2 at midday. The target is 2R capped by the strategy's own target. The minimum is one micro when affordable. The $300 day cap blocks further entries, the daily loss cutoff is disabled and the reserve remains $2,000. Payouts are simulated only in the Analyzer.

The live order, connection, startup deferral, manual switch, recovery and drill code is unchanged, including the [two-request FPX limit](FastFunded50K.cs#L4284) and [exhaustion notice](FastFunded50K.cs#L1690). Scheduled drills and cash-only calibration still require `Funded=false`, so they remain unavailable. The inherited DEMO examples in RECOVERY.md are historical operator context. They do not authorize calibration or live use.

The original strategy `Description` still describes the evaluation. The chart and ordinary Output prefixes, including `FastPass50K: funded range` and the outer `FastPass50K ` prefix added by `Note`, are also unchanged. Use the class, Name and the two build lines to identify v1.

## Exact file changes

For each row below, replace the old root `Documents\NinjaTrader 8\FastPass50K\` with `Documents\NinjaTrader 8\FastFunded50K\`. The code uses NinjaTrader's `Globals.UserDataDir`. The suffixes are identical under both roots. `<stem>` is the account name with each non-letter and non-digit replaced by an underscore.

| File | Path relative to either root |
| --- | --- |
| Account record | `<stem>.txt` |
| Account log | `<stem>.log` |
| Heartbeat | `<stem>.txt.heartbeat` |
| Instance lock | `<stem>.lock` |
| Manual switch | `<stem>.manual` |
| Exclusive gate | `<stem>.manual.gate` |
| Temporary record | `<stem>.txt.<guid>.tmp` |
| Pending format-8 backup | `<stem>.txt.<guid>.v8` |
| Default Analyzer trade export | `chain_<yyyyMMdd_HHmmss>.csv` |
| Default Analyzer payout export | `chain_<yyyyMMdd_HHmmss>_payouts.csv` |

There is no lookup, copy or migration from FastPass50K's directory. The two locks and switches are independent. An explicitly supplied `TradeLogPath` continues to control only the Analyzer exports. Use a fresh CSV path outside either account's state files when overriding it.

## R124 §3.3 remaining MEDIUM issue

[OnExecutionUpdate](FastFunded50K.cs#L1779) still rejects a historical FPX execution delivered inside `ExitLong` or `ExitShort` before the returned order is bound to `fundedFpx`. Both offline directions raised `Unbound funded FPX on 2026-12-08` and withheld payment. No provisional binding was added.

On the box, inspect NinjaScript Output and the Control Center log for `Unbound funded FPX on <yyyy-MM-dd>` in a strategy callback. Look for `FastPass50K: funded range FAILED, final settlement withheld` on termination, an absent COMPLETE line, or truncated exports. Preserve the exception, timestamps, module and raw CSVs. Reject the run even if earlier rows match. A shorter trade list alone does not identify this defect. See [the installed check](ANALYZER.md#installed-check).

## Source hashes

| File | SHA-256 |
| --- | --- |
| `FastPass50K.cs` | `f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd` |
| `FastFunded50K.cs` | `3c613183867a1892c216c3e8fec55555da8ccc5991fd52f3b841e96726b25b27` |
