# FastFunded50K v3

[Strategy](FastFunded50K.cs) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](harness_ff3.zip) · [Queue](queue_fastfunded50k_v3.json)

**Offline diagnostic replay matched all 3,173 trades and 45 payouts ($110,612.00) with zero differences.** All historical funded corrections from FastEval50K v40/v41 (R135 §3.3, R137 §3.3) and RFF2 §§3.1–3.5 are implemented and verified offline. Installed NinjaTrader 8.1.9.1 compilation, loaded-module verification and the installed Analyzer run remain open. Ordinary funded live protection (RFF2 §§4–5) is out of scope for this round; **live funded use remains withheld.**

## Source boundary

The base is [FastEval50K v41](base_v41/FastEval50K.cs), which incorporates all v40 (R135) and v41 (R137) changes onto v39. Applying the seven anchored preset-11 edits from [apply_two_level.py](ref/apply_two_level.py) and then `fork.diff` in [harness_ff3.zip](harness_ff3.zip) reproduces [FastFunded50K.cs](FastFunded50K.cs) byte for byte, verified by `source.py`. Applying the `v39 -> v40 -> v41` diffs to [v2](ff2/FastFunded50K.cs) plus RFF2 §§3.2–3.5 and the v3 header/build labels produces the same source.

| Source | SHA-256 |
| --- | --- |
| [FastEval50K v41](base_v41/FastEval50K.cs) | `0cee994c9f458e2039ab58d3623876f91ad937e9eecec034aab1ec68478499e5` |
| [FastFunded50K v2](ff2/FastFunded50K.cs) | `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4` |
| [FastFunded50K v3](FastFunded50K.cs) | `489aca7ff0cb6edda389ee06708b5d6d34591dbbbd02f769608d1d49d1e9f45c` |

## Complete differences from FastEval50K v41

Line numbers refer to [FastFunded50K.cs](FastFunded50K.cs). Every difference traces to the funded transformation (including the seven anchored preset-11 edits in [apply_two_level.py](ref/apply_two_level.py)), [RFF1b](reviews/RFF1b_review_ff1.md) or [RFF2 §3](reviews/RFF2_review_ff2.md#3-remaining-historical-funded-defects). No other executable line differs from v41.

| V3 lines | Source | Change and reason |
| --- | --- | --- |
| [1–30](FastFunded50K.cs#L1-L30) | Transformation | Replace the v41 evaluation header with the v3 funded difference summary, remove the evaluation comment block, and declare `NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K`. |
| [1057](FastFunded50K.cs#L1057) | RFF2 §3.5 | Add `secondaryClose` (`DateTime`) to retain the final secondary bar's Chicago timestamp. |
| [1063–1066](FastFunded50K.cs#L1063-L1066) | RFF2 §3.3 | Add `Claimed` and `Actual` (`Dictionary<int, double>`) to `FundedOrder` to retain intermediate cumulative average claims and actual execution averages by fill count. |
| [1074](FastFunded50K.cs#L1074) | RFF2 §3.4 | Add `Planned` (`double`) to `FundedOrder` to retain the instructed target price for single-fill entries. |
| [1086](FastFunded50K.cs#L1086) | RFF2 §3.4 | Add `fundedEntryFills` (`int`) so `Planned` is assigned only when a single complete entry execution establishes the basis. |
| [1090](FastFunded50K.cs#L1090) | Preset edit 1 | Add `fRiskFrac2` for the locked-floor risk fraction. |
| [1175](FastFunded50K.cs#L1175) | Transformation | Set `Name = "FastFunded50K"`. |
| [1211–1212](FastFunded50K.cs#L1211-L1212) | Transformation | Remove `Funded = false;` and `FundedVersion = 10;` defaults in `SetDefaults`. |
| [1231–1233](FastFunded50K.cs#L1231-L1233) | Transformation | DataLoaded prints `FastFunded50K v3, module <id>, Calculate=OnBarClose` using `typeof(FastFunded50K)`. |
| [1239–1240](FastFunded50K.cs#L1239-L1240) | Preset edits 2–3 | Admit preset 11 in the preset validator and update the unreachable unsupported-preset exception text. |
| [1263](FastFunded50K.cs#L1263) | Transformation | Move the default Analyzer export directory to `FastFunded50K`. |
| [1267–1278](FastFunded50K.cs#L1267-L1278) | RFF1b §4.2 | Reject explicit `TradeLogPath` values not ending in `.csv` (case-insensitive) or resolving inside `FastEval50K` or legacy `FastPass50K` before opening either writer. |
| [1330](FastFunded50K.cs#L1330) | RFF2 §3.5 | Require `secondaryClose == sessionEnd` in `State.Terminated` so an early final-day secondary bar withholds settlement. |
| [1383](FastFunded50K.cs#L1383) | RFF2 §3.5 | Record `secondaryClose = ToChicago(Times[1][0])` on secondary historical bars. |
| [1509–1510](FastFunded50K.cs#L1509-L1510) | RFF1b §5.3 | In `FundedOrderFor`, reject an independent second order identity for `entryName` (`Conflicting funded entry`). |
| [1559–1566](FastFunded50K.cs#L1559-L1566) | RFF2 §3.2 | In `RememberFundedConflicts`, retain `o.SawFill` on nonterminal aliases (`Filled > 0`, `AverageFillPrice != 0` or `OrderState.Filled`) and flag `a.Filled == 0 && a.AverageFillPrice != 0` or terminal zero-fill contradiction (`o.TerminalState.HasValue && o.Reported == 0 && o.SawFill`). |
| [1586–1592](FastFunded50K.cs#L1586-L1592) | RFF2 §3.4 | Extend v41's `OrderType` conflict check in `RememberFundedConflicts` from `"Profit target"` alone to also require `StopMarket` for `"Stop loss"` and `Market` for `"FP*"` orders (null-guarded on `o.Name`). |
| [1642–1644](FastFunded50K.cs#L1642-L1644) | RFF2 §3.4 | In `RememberFundedConflicts`, flag `o.Planned > 0 && o.Limit > 0 && o.Limit != o.Planned`. |
| [1646–1650](FastFunded50K.cs#L1646-L1650) | RFF2 §3.3 | In `RememberFundedConflicts`, verify every `o.Claimed` fill-count average against `o.Actual` within `1e-6` once `o.Settled`. |
| [1719](FastFunded50K.cs#L1719) | RFF2 §3.4 | In `TrySettleFundedDay`, reject `string.IsNullOrWhiteSpace(o.Id)`. |
| [1723–1725](FastFunded50K.cs#L1723-L1725) | RFF2 §3.4 | In `TrySettleFundedDay`, strengthen v41's `o.Limit <= 0` check to `!(o.Limit > 0)` for executed `"Profit target"` orders and reject `o.Planned > 0 && o.Limit != o.Planned`. |
| [1736–1742](FastFunded50K.cs#L1736-L1742) | RFF2 §3.4 | In `TrySettleFundedDay`, require `OrderType.Limit` for `"Profit target"`, `OrderType.StopMarket` for `"Stop loss"` and `OrderType.Market` for `"FP*"` aliases. |
| [1773](FastFunded50K.cs#L1773) | RFF2 §3.5 | In `FundedDayEnd`, require `amt >= PayoutMin && x - amt > floorRel` so nonreference drawdown/lock settings cannot pay out below or onto the floor. |
| [1789](FastFunded50K.cs#L1789) | Preset edit 4 | Set preset 11 initial risk fraction below lock to `0.075`. |
| [1792–1793](FastFunded50K.cs#L1792-L1793) | Preset edit 5 | Set preset 11 locked-floor risk fraction `fRiskFrac2` to `0.10`. |
| [1816](FastFunded50K.cs#L1816) | Preset edit 6 | Select `fRiskFrac2` when `floorRel >= FloorLock`, else `fRiskFrac`. |
| [1889–1911](FastFunded50K.cs#L1889-L1911) | RFF1b §5.3, RFF2 §§3.2, 3.4 | Reset `fundedEntryFills = 0` in `TryEnter`, latch and rethrow historical entry submission exceptions, validate the returned entry order (`Unconfirmed funded entry`), bind via `FundedOrderFor`, and immediately call `RememberFundedConflicts()` (RFF2 §3.2). |
| [1921–1942](FastFunded50K.cs#L1921-L1942) | RFF1b §5.5, RFF2 §3.2 | Latch and rethrow historical FPX submission exceptions, keep the pre-call count, return validation, binding, R124 reused-row check and `CheckFundedSettlement(fundedFpx)`, and immediately call `RememberFundedConflicts()` (RFF2 §3.2). |
| [2471–2478](FastFunded50K.cs#L2471-L2478) | RFF1b §5.4 | In historical `OnOrderUpdate`, immediately fail zero count with nonzero average or `PartFilled`, or full count with `PartFilled`, `Cancelled` or `Rejected` (`Conflicting funded fill count`). |
| [2487–2495](FastFunded50K.cs#L2487-L2495) | RFF2 §3.3 | In historical `OnOrderUpdate`, record `item.Claimed[filled]` for every `filled > 0 && averageFillPrice != 0`, flagging nonfinite, negative or inconsistent repeated claims. |
| [2840–2841](FastFunded50K.cs#L2840-L2841) | RFF2 §3.4 | In historical `OnExecutionUpdate`, set `item.Planned = epx + pSide * pTg * TickSize` on `"Profit target"` executions when `fundedEntryFills == 1 && filledQty == pN && pTg > 0`. |
| [2849](FastFunded50K.cs#L2849) | RFF2 §3.3 | Record `item.Actual[item.Executed] = item.Value / item.Executed` on every funded execution. |
| [2869](FastFunded50K.cs#L2869) | RFF2 §3.4 | Increment `fundedEntryFills` on historical funded entry executions. |
| [3422–3423](FastFunded50K.cs#L3422-L3423) | RFF1b §5.2 | Compute historical net P&L from `pos * (exitValue - fundedEntryValue) * pv - filledQty * CostPerMicro` while keeping average prices for CSV display. |
| [3655](FastFunded50K.cs#L3655) | Transformation | Move the live state root in `PreparePaths` to `FastFunded50K`. |
| [3772–3774](FastFunded50K.cs#L3772-L3774) | Transformation | Live startup `Note` logs `FastFunded50K v3, module <id>, Calculate=OnBarClose` using `typeof(FastFunded50K)`. |
| [4531–4536](FastFunded50K.cs#L4531-L4536) | RFF1b §5.7 | Hold an uninitialized live instance on `Math.Abs(real) > 0.005 || FloorOverride > 0 || AccountStartBalance == 0` with reason `funded startup requires reconciled balance, floor and daily history`. |
| [6177](FastFunded50K.cs#L6177) | Transformation | Update `TradeLogPath` property description default path to `FastFunded50K`. |
| [6220–6222](FastFunded50K.cs#L6220-L6222) | Transformation | Remove public `Funded` and `FundedVersion` NinjaScript properties (subsuming preset edit 7) and replace with private read-only getters `Funded => true` and `FundedVersion => 11`. |

### Overlaps between RFF2 §3 and v40/v41 (both intents preserved)

1. **RFF2 §3.1 vs v40 (R135 §3.3):** All five R135 §3.3 blocks are already present in [base_v41/FastEval50K.cs](base_v41/FastEval50K.cs) (`Worst`/`Side` tracking, early alias identity checks, worst-vs-limit check and `RememberFundedConflicts()` at the start of `TrySettleFundedDay`). They are inherited directly into v3; all 14 previously open R135 disputed payments are now withheld.
2. **RFF2 §3.2 vs v41 (R137 §3.3 A):** v41's `FundedFillView` tracks peak `HighFill` and full-fill `FirstAverage` on callbacks and aliases. RFF2 §3.2 additionally calls `RememberFundedConflicts()` immediately upon managed entry/FPX binding and tracks nonterminal `o.SawFill` (including `Filled == 0 && AverageFillPrice != 0` and terminal zero-fill contradictions). Both run in `RememberFundedConflicts()`, so both disappearing managed returns and transient nonterminal fill evidence are caught.
3. **RFF2 §3.3 vs v41 (R137 §3.3 A):** v41's `FundedFillView` validates full-quantity (`n == o.Quantity`) preterminal averages across aliases and callbacks, intentionally skipping partial counts so legitimate partial averages do not conflict with the final average. RFF2 §3.3's `Claimed`/`Actual` dictionaries complement it by recording every `filled > 0` callback claim and comparing each fill count against the corresponding cumulative execution average in `RememberFundedConflicts()`.
4. **RFF2 §3.4 vs v41 (R137 §3.3 A–B):** v41 already rejects `Profit target` aliases with `OrderType != OrderType.Limit` in `RememberFundedConflicts()` and `o.Name == "Profit target" && o.Executed > 0 && o.Limit <= 0` in `TrySettleFundedDay()`. V3 preserves v41's transient detection and extends it with RFF2 §3.4's `string.IsNullOrWhiteSpace(o.Id)`, `!(o.Limit > 0)` (which subsumes `<= 0` and catches `NaN`), `"Stop loss"` (`StopMarket`) and `"FP*"` (`Market`) order-type checks in both `RememberFundedConflicts()` and `TrySettleFundedDay()`, and single-complete-entry-execution `item.Planned = epx + pSide * pTg * TickSize` equality against `o.Limit`. Multi-fill entries (`fundedEntryFills != 1`) leave `Planned == 0` so distinct entry prices are not falsely constrained.
5. **RFF2 §3.5 vs v41 (R137 §3.3 B) and v39:** v41 already sets `item.EvidenceConflict = true` on `price % TickSize != 0` in `OnExecutionUpdate` ([line 2845](FastFunded50K.cs#L2845)), withholding settlement on any off-grid entry or exit execution without discarding subsequent callbacks—matching the pattern of v39's retained `time < entryTime` check ([line 2852](FastFunded50K.cs#L2852)) that RFF2 §3.5 explicitly accepted. V3 retains both inherited checks and adds RFF2 §3.5's `secondaryClose != sessionEnd` termination guard and `FundedDayEnd()`'s `x - amt > floorRel` floor guard.

## Exact string literal audit (v41 vs v3)

Roslyn C# 7.3 (`Literals.cs` in [harness_ff3.zip](harness_ff3.zip), receipt `receipts/literals.log`) parsed **763** string literal tokens in [FastEval50K v41](base_v41/FastEval50K.cs) and **770** in [FastFunded50K v3](FastFunded50K.cs). All **749** unaffected literal tokens match in exact order (`763 - 8 replaced - 6 removed = 749`; `749 + 8 replaced + 13 added = 770`). Every delimiter, escape sequence and trailing space is shown verbatim below.

### Replaced literals (8)

| v41 line | Exact v41 literal | v3 line | Exact v3 literal | Attribution / use |
| ---: | --- | ---: | --- | --- |
| 1174 | `"FastEval50K"` | [1175](FastFunded50K.cs#L1175) | `"FastFunded50K"` | Transformation — Strategy `Name` |
| 1232 | `"FastEval50K v41, module "` | [1231](FastFunded50K.cs#L1231) | `"FastFunded50K v3, module "` | Transformation — DataLoaded build identity |
| 1241 | `"Unsupported funded preset. Use 0, 1, 5 or 10."` | [1240](FastFunded50K.cs#L1240) | `"Unsupported funded preset. Use 0, 1, 5, 10 or 11."` | Preset edit 3 — unreachable preset validator |
| 1264 | `"FastEval50K"` | [1263](FastFunded50K.cs#L1263) | `"FastFunded50K"` | Transformation — default Analyzer export folder |
| 3553 | `"FastEval50K"` | [3655](FastFunded50K.cs#L3655) | `"FastFunded50K"` | Transformation — live state root (`PreparePaths`) |
| 3670 | `"FastEval50K v41, module "` | [3772](FastFunded50K.cs#L3772) | `"FastFunded50K v3, module "` | Transformation — live startup build identity |
| 4431 | `"no saved balance history for a used account, verify baseline and floor"` | [4535](FastFunded50K.cs#L4535) | `"funded startup requires reconciled balance, floor and daily history"` | RFF1b §5.7 — first-start HOLD reason |
| 6073 | `"Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastEval50K\\chain_<time>.csv)."` | [6177](FastFunded50K.cs#L6177) | `"Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastFunded50K\\chain_<time>.csv)."` | Transformation — `TradeLogPath` property description |

### Added literals (13)

| v3 line | Exact v3 literal | Attribution / use |
| ---: | --- | --- |
| [1269](FastFunded50K.cs#L1269) | `".csv"` | RFF1b §4.2 — explicit export extension comparison |
| [1270](FastFunded50K.cs#L1270) | `"TradeLogPath must be a CSV file"` | RFF1b §4.2 — explicit export `ArgumentException` |
| [1272](FastFunded50K.cs#L1272) | `"FastEval50K"` | RFF1b §4.2 — excluded sibling strategy directory |
| [1272](FastFunded50K.cs#L1272) | `"FastPass50K"` | RFF1b §4.2 — excluded legacy sibling directory |
| [1276](FastFunded50K.cs#L1276) | `"TradeLogPath cannot be in an evaluation strategy directory"` | RFF1b §4.2 — sibling directory `ArgumentException` |
| [1510](FastFunded50K.cs#L1510) | `"Conflicting funded entry"` | RFF1b §5.3 — `FailFundedRun` reason for second entry identity |
| [1588](FastFunded50K.cs#L1588) | `"Stop loss"` | RFF2 §3.4 — order-type comparison in `RememberFundedConflicts` |
| [1591](FastFunded50K.cs#L1591) | `"FP"` | RFF2 §3.4 — prefix comparison in `RememberFundedConflicts` |
| [1736](FastFunded50K.cs#L1736) | `"Profit target"` | RFF2 §3.4 — alias order-type comparison in `TrySettleFundedDay` |
| [1738](FastFunded50K.cs#L1738) | `"Stop loss"` | RFF2 §3.4 — alias order-type comparison in `TrySettleFundedDay` |
| [1741](FastFunded50K.cs#L1741) | `"FP"` | RFF2 §3.4 — alias prefix comparison in `TrySettleFundedDay` |
| [1908](FastFunded50K.cs#L1908) | `"Unconfirmed funded entry"` | RFF1b §5.3 — `FailFundedRun` reason for invalid entry return |
| [2478](FastFunded50K.cs#L2478) | `"Conflicting funded fill count"` | RFF1b §5.4 — `FailFundedRun` reason for contradictory fill count |

### Removed literals (6)

All six removed tokens belong exclusively to the removed public `Funded` and `FundedVersion` NinjaScript property `[Display(...)]` attributes (v41 lines 6117 and 6122):

- `v41:6117` `"Funded"`, `"On: funded-account mode (no target at the missing amount, presets below). Off: evaluation mode."`, `"Funded"`
- `v41:6122` `"FundedVersion"`, `"Supported funded presets: 10, 5, 1 or 0."`, `"Funded"`

### Log-grammar note

The five literals added for RFF2 §3 (`"Profit target"`, `"Stop loss"`, `"FP"`) are pure order-type comparison constants and introduce no new logging path. Both build identity sites render `FastFunded50K v3, module <id>, Calculate=OnBarClose`. Checked against v41's `log_grammar.py`, the v3 build line and RFF1b §5.7 HOLD/additional-fault forms pass all predicates (`malformed=False`, `trading=False`, `ts_ok=True`, no unintended event candidate).

## Fixed settings, file separation and inherited prefixes

The 27 remaining NinjaScript properties and defaults are unchanged from v41 (`BacktestChain` defaults to `false`). Preset 11 uses open VORB (30% share) and midday VBreak2 (20% share), disables Strategy 6, caps targets at 2R / native target, risks 7.5% of room below `FloorLock` and 10% at or above `FloorLock` (`floorRel >= FloorLock`), sizes at least one affordable micro up to `MaxMicros` (default 40) with $100 margin, $300 daily profit entry cutoff, no daily loss cutoff, $400 rollover threshold, $2,100 buffer and $2,000 reserve.

V1, v2 and v3 share the `Documents\NinjaTrader 8\FastFunded50K\` state directory and format-9 records (`<stem>.txt`, `.log`, `.txt.heartbeat`, `.lock`, `.manual`, `.manual.gate`, temporary `.tmp` and `.v8` backups, and default `chain_<yyyyMMdd_HHmmss>.csv` / `_payouts.csv` exports). Explicit `TradeLogPath` protection is lexical (canonical `Path.GetFullPath`); avoid filesystem aliases such as junctions or symbolic links.

Inherited misleading evaluation wording remains unchanged as in v2: `Description` ([line 1176](FastFunded50K.cs#L1176)), `AccountStartBalance` help ([line 6182](FastFunded50K.cs#L6182)), and ordinary `FastEval50K` Output/chart prefixes ([lines 1257, 1292, 1332, 6134, 6143, 6162](FastFunded50K.cs#L1257)).

## Out-of-scope live handling (RFF2 §§4–5)

V3 inherits all v40 and v41 live changes verbatim (including the [two-request FPX ceiling](FastFunded50K.cs#L5578), 30-second refusal interval, [exhaustion notice](FastFunded50K.cs#L2702), and the v40/v41 `DrillOnly` reconciliation, `IdleHistory`, `SeedTotals`, `HistoryMatch`, `RetiredIntact` and idle position-update inventory checks). Active funded signals remain types **2 and 3**, while [DrillSettingsValid](FastFunded50K.cs#L1961) still requires `!Funded` so scheduled type 4 drills remain unreachable; only an empty `DrillOnly=true` schedule exercises the inherited flat-observation checks.

Per the v3 scope boundary, **RFF2 §§4–5 (ordinary funded live protection and generalizing type-4 guards to multi-micro types 2–3) are intentionally left untouched** for a later shared round across both bots. No live order handling was modified beyond carrying v40/v41 and RFF1b §5.7. **Live funded use remains withheld.**

## Conservative failures left unchanged (RFF2 §3.6)

- **RFF1b §5.6 ([lines 2528–2529](FastFunded50K.cs#L2528-L2529), [2824–2826](FastFunded50K.cs#L2824-L2826), [3412](FastFunded50K.cs#L3412)):** A partially filled entry cancelled with positive cumulative fills leaves `pen` set; closing the position raises `Ambiguous historical partial fill` and withholds settlement. Left unchanged as specified.
- **Inherited funded MEDIUM ([lines 1919–1942](FastFunded50K.cs#L1919-L1942), [2828](FastFunded50K.cs#L2828)):** A synchronous historical FPX execution arriving inside `ExitLong`/`ExitShort` before `fundedFpx` binds raises `Unbound funded FPX` and withholds settlement. Left unchanged as specified.
