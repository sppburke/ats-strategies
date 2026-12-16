# FastFunded50K v4

[Strategy](FastFunded50K.cs) · [Scenarios](SCENARIOS.md) · [Analyzer](ANALYZER.md) · [Recovery](RECOVERY.md) · [Harness](harness_ff4.zip) · [Queue](queue_fastfunded50k_v4.json) · [Tools](tools/install_ff)

**Offline diagnostic replay matched all 3,173 trades and 45 payouts ($110,612.00) with zero differences.** FastFunded50K v4 rebases the funded bot onto [FastEval50K v43](base_v43/FastEval50K.cs), inheriting all v42/v43 ordinary live protection, multi-micro handling (RFF2 §§4–5, [R143](reviews/R143_code_review_v42.md) §3.1–3.7) and go-live C2, C3 and C5, while preserving the funded transformation, preset 11, RFF1b §§4.2/5.2–5.5/5.7, RFF2 §§3.1–3.5 and [R142](reviews/R142_review_ff3.md)'s intermediate-average fix, and applying go-live item C8 identity text in lockstep with [tools/install_ff/](tools/install_ff). Installed NinjaTrader 8.1.9.1 compilation, loaded-module verification, the installed Analyzer run, supervised provider observation and fee calibration (`VerifiedRoundTurn = -1`) remain separate qualification steps.

## Source boundary

The base is [FastEval50K v43](base_v43/FastEval50K.cs). Applying the seven anchored preset-11 edits from [apply_two_level.py](ref/apply_two_level.py) and then `fork.diff` in [harness_ff4.zip](harness_ff4.zip) reproduces [FastFunded50K.cs](FastFunded50K.cs) byte for byte, verified by `source.py`. A 3-way merge of `(v41 -> ff3)` and `(v41 -> v43)` produces only four conflict sites (the header comment, the two build-identity strings and the RFF1b §5.7 first-startup guard), and resolving those four sites plus C8 reproduces [FastFunded50K.cs](FastFunded50K.cs) byte for byte.

| Source | SHA-256 |
| --- | --- |
| [FastEval50K v41](base_v41/FastEval50K.cs) | `0cee994c9f458e2039ab58d3623876f91ad937e9eecec034aab1ec68478499e5` |
| [FastEval50K v43](base_v43/FastEval50K.cs) | `77744951f71c1ec1b475ea1eecf03e2496b48354c84a5a8497fac9ee8bd2d0f4` |
| [FastFunded50K v3 (patched)](ff3/FastFunded50K.cs) | `d26e1c52fb624b498a9b3279fdf1fb7c89be3f6d6b54401ea02151c6cd08716c` |
| [FastFunded50K v4](FastFunded50K.cs) | `72e96a855ea8043bcfc8038cf0110accc512b8217621f830b93cea38b3b65633` |

## Complete differences from FastEval50K v43

Line numbers refer to [FastFunded50K.cs](FastFunded50K.cs). Every difference traces to the funded transformation (including the seven anchored preset-11 edits in [apply_two_level.py](ref/apply_two_level.py)), RFF1b, [RFF2 §3](reviews/RFF2_review_ff2.md), [R142](reviews/R142_review_ff3.md)'s required patch or [GOLIVE_1216.md](GOLIVE_1216.md) C8. No other executable line differs from v43.

| V4 lines | Source | Change and reason |
| --- | --- | --- |
| [1–32](FastFunded50K.cs#L1-L32) | Transformation | Replace the v43 evaluation header with the v4 funded difference summary, remove the 8-line evaluation comment block, and declare `NinjaTrader.NinjaScript.Strategies.FastFunded.FastFunded50K`. |
| [1724](FastFunded50K.cs#L1724) | RFF2 §3.5 | Add `secondaryClose` (`DateTime`) to retain the final secondary bar's Chicago timestamp. |
| [1730–1733](FastFunded50K.cs#L1730-L1733) | RFF2 §3.3 | Add `Claimed` and `Actual` (`Dictionary<int, double>`) to `FundedOrder` to retain intermediate cumulative average claims and actual execution averages by fill count. |
| [1741](FastFunded50K.cs#L1741) | RFF2 §3.4 | Add `Planned` (`double`) to `FundedOrder` to retain the instructed target price for single-fill entries. |
| [1753](FastFunded50K.cs#L1753) | RFF2 §3.4 | Add `fundedEntryFills` (`int`) so `Planned` is assigned only when a single complete entry execution establishes the basis. |
| [1757](FastFunded50K.cs#L1757) | Preset edit 1 | Add `fRiskFrac2` for the locked-floor risk fraction. |
| [1842](FastFunded50K.cs#L1842) | Transformation | Set `Name = "FastFunded50K"`. |
| [1843](FastFunded50K.cs#L1843) | C8 | Replace evaluation `Description` with funded preset-11 wording (VORB + VBreak2, 7.5% below `FloorLock`, 10% at or above it). |
| [1878](FastFunded50K.cs#L1878) | Transformation | Remove `Funded = false;` and `FundedVersion = 10;` defaults in `SetDefaults`. |
| [1898–1900](FastFunded50K.cs#L1898-L1900) | Transformation | `DataLoaded` prints `FastFunded50K v4, module <id>, Calculate=OnBarClose` using `typeof(FastFunded50K)`. |
| [1906–1907](FastFunded50K.cs#L1906-L1907) | Preset edits 2–3 | Admit preset 11 in the preset validator and update the unreachable unsupported-preset exception text. |
| [1924](FastFunded50K.cs#L1924) | C8 | Change non-MNQ/1-minute `Print` prefix from `FastEval50K:` to `FastFunded50K:`. |
| [1930](FastFunded50K.cs#L1930) | Transformation | Move the default Analyzer export directory to `FastFunded50K`. |
| [1934–1945](FastFunded50K.cs#L1934-L1945) | RFF1b §4.2 | Reject explicit `TradeLogPath` values not ending in `.csv` (case-insensitive) or resolving inside `FastEval50K` or legacy `FastPass50K` before opening either writer. Keeps `new[] { "FastEval50K", "FastPass50K" }`. |
| [1959](FastFunded50K.cs#L1959) | C8 | Change realtime `BacktestChain` refusal `Print` prefix from `FastEval50K:` to `FastFunded50K:`. |
| [1997](FastFunded50K.cs#L1997) | RFF2 §3.5 | Require `secondaryClose == sessionEnd` in `State.Terminated` so an early final-day secondary bar withholds settlement. |
| [1999](FastFunded50K.cs#L1999) | C8 | Change `State.Terminated` funded-range completion `Print` prefix from `FastEval50K:` to `FastFunded50K:` (in lockstep with `tools/install_ff/`). |
| [2050](FastFunded50K.cs#L2050) | RFF2 §3.5 | Record `secondaryClose = ToChicago(Times[1][0])` on secondary historical bars. |
| [2176–2177](FastFunded50K.cs#L2176-L2177) | RFF1b §5.3 | In `FundedOrderFor`, reject an independent second order identity for `entryName` (`Conflicting funded entry`). |
| [2210–2217](FastFunded50K.cs#L2210-L2217) | R142 patch | In `FundedFillView`, record and verify partial-quantity (`n > 0 && n < o.Quantity`) cumulative averages in `o.Claimed[n]` so contradictory intermediate averages on retained order objects during `OnPositionUpdate` cannot escape settlement. |
| [2235–2242](FastFunded50K.cs#L2235-L2242) | RFF2 §3.2 | In `RememberFundedConflicts`, retain `o.SawFill` on nonterminal aliases (`Filled > 0`, `AverageFillPrice != 0` or `OrderState.Filled`) and flag `a.Filled == 0 && a.AverageFillPrice != 0` or terminal zero-fill contradiction (`o.TerminalState.HasValue && o.Reported == 0 && o.SawFill`). |
| [2262–2268](FastFunded50K.cs#L2262-L2268) | RFF2 §3.4 | Extend the `OrderType` conflict check in `RememberFundedConflicts` from `"Profit target"` alone to also require `StopMarket` for `"Stop loss"` and `Market` for `"FP*"` orders (null-guarded on `o.Name`). |
| [2318–2320](FastFunded50K.cs#L2318-L2320) | RFF2 §3.4 | In `RememberFundedConflicts`, flag `o.Planned > 0 && o.Limit > 0 && o.Limit != o.Planned`. |
| [2322–2326](FastFunded50K.cs#L2322-L2326) | RFF2 §3.3 | In `RememberFundedConflicts`, verify every `o.Claimed` fill-count average against `o.Actual` within `1e-6` once `o.Settled`. |
| [2395](FastFunded50K.cs#L2395) | RFF2 §3.4 | In `TrySettleFundedDay`, reject `string.IsNullOrWhiteSpace(o.Id)`. |
| [2399–2401](FastFunded50K.cs#L2399-L2401) | RFF2 §3.4 | In `TrySettleFundedDay`, strengthen `o.Limit <= 0` to `!(o.Limit > 0)` for executed `"Profit target"` orders and reject `o.Planned > 0 && o.Limit != o.Planned`. |
| [2412–2418](FastFunded50K.cs#L2412-L2418) | RFF2 §3.4 | In `TrySettleFundedDay`, require `OrderType.Limit` for `"Profit target"`, `OrderType.StopMarket` for `"Stop loss"` and `OrderType.Market` for `"FP*"` aliases. |
| [2449](FastFunded50K.cs#L2449) | RFF2 §3.5 | In `FundedDayEnd`, require `amt >= PayoutMin && x - amt > floorRel` so nonreference drawdown/lock settings cannot pay out below or onto the floor. |
| [2465](FastFunded50K.cs#L2465) | Preset edit 4 | Set preset 11 initial risk fraction below lock to `0.075`. |
| [2468–2469](FastFunded50K.cs#L2468-L2469) | Preset edit 5 | Set preset 11 locked-floor risk fraction `fRiskFrac2` to `0.10`. |
| [2492](FastFunded50K.cs#L2492) | Preset edit 6 | Select `fRiskFrac2` when `floorRel >= FloorLock`, else `fRiskFrac`. |
| [2565–2588](FastFunded50K.cs#L2565-L2588) | RFF1b §5.3, RFF2 §§3.2, 3.4 | Reset `fundedEntryFills = 0` in `TryEnter`, latch and rethrow historical entry submission exceptions, validate the returned entry order (`Unconfirmed funded entry`), bind via `FundedOrderFor`, and immediately call `RememberFundedConflicts()`. |
| [2598–2619](FastFunded50K.cs#L2598-L2619) | RFF1b §5.5, RFF2 §3.2 | Latch and rethrow historical FPX submission exceptions, keep the pre-call count, return validation, binding, R124 reused-row check and `CheckFundedSettlement(fundedFpx)`, and immediately call `RememberFundedConflicts()`. |
| [3196–3203](FastFunded50K.cs#L3196-L3203) | RFF1b §5.4 | In historical `OnOrderUpdateCore`, immediately fail zero count with nonzero average or `PartFilled`, or full count with `PartFilled`, `Cancelled` or `Rejected` (`Conflicting funded fill count`). |
| [3212–3220](FastFunded50K.cs#L3212-L3220) | RFF2 §3.3 | In historical `OnOrderUpdateCore`, record `item.Claimed[filled]` for every `filled > 0 && averageFillPrice != 0`, flagging nonfinite, negative or inconsistent repeated claims. |
| [3619–3620](FastFunded50K.cs#L3619-L3620) | RFF2 §3.4 | In historical `OnExecutionUpdateCore`, set `item.Planned = epx + pSide * pTg * TickSize` on `"Profit target"` executions when `fundedEntryFills == 1 && filledQty == pN && pTg > 0`. |
| [3628](FastFunded50K.cs#L3628) | RFF2 §3.3 | Record `item.Actual[item.Executed] = item.Value / item.Executed` on every funded execution. |
| [3648](FastFunded50K.cs#L3648) | RFF2 §3.4 | Increment `fundedEntryFills` on historical funded entry executions. |
| [4247–4248](FastFunded50K.cs#L4247-L4248) | RFF1b §5.2 | Compute historical net P&L from `pos * (exitValue - fundedEntryValue) * pv - filledQty * CostPerMicro` while keeping average prices for CSV display. |
| [4480](FastFunded50K.cs#L4480) | Transformation | Move the live state root in `PreparePaths` to `FastFunded50K`. |
| [4602–4604](FastFunded50K.cs#L4602-L4604) | Transformation | Live startup `Note` logs `FastFunded50K v4, module <id>, Calculate=OnBarClose` using `typeof(FastFunded50K)`. |
| [5435–5440](FastFunded50K.cs#L5435-L5440) | RFF1b §5.7 | Hold an uninitialized live instance on `Math.Abs(real) > 0.005 || FloorOverride > 0 || AccountStartBalance == 0` with reason `funded startup requires reconciled balance, floor and daily history` (see overlap note below). |
| [7100](FastFunded50K.cs#L7100) | C8 | Change `Note` Output `Print` prefix from `"FastEval50K "` to `"FastFunded50K "`. |
| [7109](FastFunded50K.cs#L7109) | C8 | Change `Note` write-failure `Print` prefix from `"FastEval50K live log unavailable: "` to `"FastFunded50K live log unavailable: "`. |
| [7128](FastFunded50K.cs#L7128) | C8 | Change `ShowStatus` chart-text prefix from `"FastEval50K  ..."` to `"FastFunded50K  ..."` (retaining internal tag `"fpstatus"`). |
| [7143](FastFunded50K.cs#L7143) | Transformation | Update `TradeLogPath` property description default path to `FastFunded50K`. |
| [7148](FastFunded50K.cs#L7148) | C8 | Update `AccountStartBalance` help text to funded wording (`"The funded account's starting balance; 0 uses the saved record's baseline (first start requires a positive balance)."`). |
| [7158, 7173, 7178, 7183, 7202, 7207, 7212, 7216, 7221, 7226, 7231, 7236, 7240](FastFunded50K.cs#L7158) | C8 | Set `Description = "Evaluation only; not used by FastFunded50K."` on the 13 evaluation-only properties (see property audit below). |
| [7186–7188](FastFunded50K.cs#L7186-L7188) | Transformation | Remove public `Funded` and `FundedVersion` NinjaScript properties (subsuming preset edit 7) and replace with private read-only getters `Funded => true` and `FundedVersion => 11`. |

### Overlaps between v42/v43 and v3 corrections (both intents preserved)

1. **`ReconcileCore` first-start guard ([lines 5395–5440](FastFunded50K.cs#L5395-L5440)):** In v42/v43, `ReconcileCore` tightened `first && Math.Abs(real) > 0.005 && FloorOverride == 0` to `first && Math.Abs(real) > 0.005 && (!authorizedOnly || FloorOverride == 0)` and added an earlier check (`!authorizedOnly && first && (initialOrders.Count != 0 || initialExec.Count != 0)` -> `Hold("prior activity requires reconciliation")`). V4 inherits the earlier prior-activity check and keeps RFF1b §5.7's stricter funded condition `first && (Math.Abs(real) > 0.005 || FloorOverride > 0 || AccountStartBalance == 0)` (`funded startup requires reconciled balance, floor and daily history`), which strictly subsumes v42/v43's `Math.Abs(real) > 0.005 && (!authorizedOnly || FloorOverride == 0)` while continuing to reject `FloorOverride > 0` and `AccountStartBalance == 0` on first funded startup (both ordinary and `DrillOnly=true`).
2. **`OnOrderUpdate` / `OnExecutionUpdate` wrappers ([lines 3180–3225](FastFunded50K.cs#L3180-L3225), [3610–3655](FastFunded50K.cs#L3610-L3655)):** v42 wrapped live callbacks with `EnterLedger()`/`LeaveLedger()` into `OnOrderUpdateCore` and `OnExecutionUpdateCore`, leaving the `BacktestChain` branches structurally intact inside the `*Core` methods (`guarded = !BacktestChain && liveStarted && !authorizedOnly` is false in Analyzer runs). All v3 historical checks (RFF1b §5.4, RFF2 §§3.3–3.4) sit inside the historical branches of `*Core`, preserving both v42's live concurrency guards and v3's historical checks.
3. **Header and build identity ([lines 1–13](FastFunded50K.cs#L1-L13), [1898–1900](FastFunded50K.cs#L1898-L1900), [4602–4604](FastFunded50K.cs#L4602-L4604)):** Updated from both v43 and v3 to `FastFunded50K v4, module <id>, Calculate=OnBarClose` with `typeof(FastFunded50K)` and a v4 difference header against v43.
4. **C2 (`Validate` and `CashOnly`, [lines 4650–4654](FastFunded50K.cs#L4650-L4654), [5083–5087](FastFunded50K.cs#L5083-L5087)):** Inherited verbatim from v43. On `FastFunded50K`, ordinary funded trades (`DrillOnly=false`, `DrillTimes=""`) can opt into calibrated cash-only fees (`VerifiedRoundTurn > 0 && 0 <= CashOnlyEntryPerMicro <= VerifiedRoundTurn`), while `CashOnlyEntryPerMicro = 0` with default `VerifiedRoundTurn = -1` (as in v3's `Startup.cs` `cash-only` case) or any non-empty `DrillTimes` continues to HOLD with `invalid cash-only calibration`.
5. **Inherited RFF2 §3 vs v40/v41 overlaps:** All five historical overlaps documented in [ff3/CHANGES.md](ff3/CHANGES.md#overlaps-between-rff2-3-and-v40v41-both-intents-preserved) plus [R142](reviews/R142_review_ff3.md)'s intermediate-average check in `FundedFillView` remain intact.

### Evaluation-only property audit (C8)

All 27 remaining `[NinjaScriptProperty]` properties keep the exact name, type, default value, `GroupName`, `Order` and `[Range]` attribute of [FastEval50K v43](base_v43/FastEval50K.cs) (verified via reflection in `C8Chart.cs`).

- **13 evaluation-only properties marked `Description = "Evaluation only; not used by FastFunded50K."`:**
  - `ProfitTarget`, `AbandonBelowRoom`, `DeadRoom`, `NewAccountDelayMinutes` (evaluation target/abandon/dead-room/delay logic gated by `!Funded`)
  - `ShareNight`, `ShareOpen`, `ShareMidday` (evaluation slot sizing; funded preset 11 disables Strategy 6 and uses hardcoded `fShareOpen = 0.30`, `fShareMid = 0.20`)
  - `DrillTimes`, `DrillSide`, `DrillStopTicks`, `DrillTargetTicks`, `DrillHoldMinutes`, `DrillAccount` (scheduled type-4 drills are permanently unreachable because `DrillSettingsValid()` requires `!Funded`; keep `DrillTimes` empty)
- **Not marked evaluation-only (actively used by `FastFunded50K`):**
  - `DrillOnly` keeps `Description = "Suppress ordinary live entries."` because empty-schedule `DrillOnly = true` is used by `FastFunded50K` for flat observation starts, entry suppression, startup `Connecting / Connecting` deferral and reconciliation gates.
  - `BacktestChain`, `ChainStart`, `TradeLogPath` (default path updated to `FastFunded50K`), `AccountStartBalance` (updated to funded wording), `FloorOverride`, `TrailingDrawdown`, `FloorLock`, `MaxMicros`, `CostPerMicro`, `VerifiedRoundTurn`, `FundedEndDate`, `FundedDataExceptions`, `CashOnlyEntryPerMicro` (enabled for ordinary funded trades via v43 C2; property description retained unchanged from v43).

## Exact string literal audit (v43 vs v4)

Roslyn C# 7.3 (`Literals.cs` in [harness_ff4.zip](harness_ff4.zip), receipt `receipts/literals.log`) parsed **795** string literal tokens in [FastEval50K v43](base_v43/FastEval50K.cs) and **812** in [FastFunded50K v4](FastFunded50K.cs). All **770** unaffected literal tokens match in exact order (`795 - 19 replaced - 6 removed = 770`; `770 + 19 replaced + 23 added = 812`). Every delimiter, escape sequence and trailing space is shown verbatim below.

### Replaced literals (19)

| v43 line | Exact v43 literal | v4 line | Exact v4 literal | Attribution / use |
| ---: | --- | ---: | --- | --- |
| 1838 | `"FastEval50K"` | [1842](FastFunded50K.cs#L1842) | `"FastFunded50K"` | Transformation — Strategy `Name` |
| 1839 | `"One strategy for a $50K evaluation on MNQ: Strategy 6 at night, VORB at the open, VBreak2 at midday; size from the room left, target at the missing amount."` | [1843](FastFunded50K.cs#L1843) | `"One strategy for a $50K funded account on MNQ (preset 11): VORB at the open, VBreak2 at midday; risk 7.5% of room below FloorLock, 10% at or above it."` | C8 — Strategy `Description` |
| 1896 | `"FastEval50K v43, module "` | [1898](FastFunded50K.cs#L1898) | `"FastFunded50K v4, module "` | Transformation — `DataLoaded` build identity |
| 1905 | `"Unsupported funded preset. Use 0, 1, 5 or 10."` | [1907](FastFunded50K.cs#L1907) | `"Unsupported funded preset. Use 0, 1, 5, 10 or 11."` | Preset edit 3 — unreachable preset validator |
| 1922 | `"FastEval50K: runs only on MNQ 1-minute bars; nothing will be traded here."` | [1924](FastFunded50K.cs#L1924) | `"FastFunded50K: runs only on MNQ 1-minute bars; nothing will be traded here."` | C8 — `DataLoaded` non-MNQ/1-minute `Print` |
| 1928 | `"FastEval50K"` | [1930](FastFunded50K.cs#L1930) | `"FastFunded50K"` | Transformation — default Analyzer export folder |
| 1945 | `"FastEval50K: chain mode refused in realtime. No live orders or drills."` | [1959](FastFunded50K.cs#L1959) | `"FastFunded50K: chain mode refused in realtime. No live orders or drills."` | C8 — `State.Realtime` chain-mode refusal `Print` |
| 1984 | `"FastEval50K: funded range {0}, requested {1:yyyy-MM-dd}, primary {2:yyyy-MM-dd}, secondary {3:yyyy-MM-dd}, historical data exceptions={4}"` | [1999](FastFunded50K.cs#L1999) | `"FastFunded50K: funded range {0}, requested {1:yyyy-MM-dd}, primary {2:yyyy-MM-dd}, secondary {3:yyyy-MM-dd}, historical data exceptions={4}"` | C8 — `State.Terminated` funded-range `Print` |
| 4366 | `"FastEval50K"` | [4480](FastFunded50K.cs#L4480) | `"FastFunded50K"` | Transformation — live state root (`PreparePaths`) |
| 4488 | `"FastEval50K v43, module "` | [4602](FastFunded50K.cs#L4602) | `"FastFunded50K v4, module "` | Transformation — live startup build identity |
| 5323 | `"no saved balance history for a used account, verify baseline and floor"` | [5439](FastFunded50K.cs#L5439) | `"funded startup requires reconciled balance, floor and daily history"` | RFF1b §5.7 — first-start HOLD reason |
| 6984 | `"FastEval50K "` | [7100](FastFunded50K.cs#L7100) | `"FastFunded50K "` | C8 — `Note` Output `Print` prefix |
| 6993 | `"FastEval50K live log unavailable: "` | [7109](FastFunded50K.cs#L7109) | `"FastFunded50K live log unavailable: "` | C8 — `Note` write-failure `Print` prefix |
| 7012 | `"FastEval50K  {0}  profit {1:F0}  floor {2:F0}  room {3:F0}  yardstick {4:F1}"` | [7128](FastFunded50K.cs#L7128) | `"FastFunded50K  {0}  profit {1:F0}  floor {2:F0}  room {3:F0}  yardstick {4:F1}"` | C8 — `ShowStatus` chart text prefix |
| 7027 | `"Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastEval50K\\chain_<time>.csv)."` | [7143](FastFunded50K.cs#L7143) | `"Strategy Analyzer only: file for the list of trades (empty: Documents\\NinjaTrader 8\\FastFunded50K\\chain_<time>.csv)."` | Transformation — `TradeLogPath` help text |
| 7032 | `"The evaluation's starting balance; 0: the account's balance when the strategy is first started (kept)."` | [7148](FastFunded50K.cs#L7148) | `"The funded account's starting balance; 0 uses the saved record's baseline (first start requires a positive balance)."` | C8 — `AccountStartBalance` help text |
| 7105 | `"Chicago HH:mm times separated by commas. Empty disables drills."` | [7216](FastFunded50K.cs#L7216) | `"Evaluation only; not used by FastFunded50K."` | C8 — `DrillTimes` evaluation-only help text |
| 7110 | `"1 long, -1 short. Scheduled drills require an explicit side."` | [7221](FastFunded50K.cs#L7221) | `"Evaluation only; not used by FastFunded50K."` | C8 — `DrillSide` evaluation-only help text |
| 7129 | `"Exact DEMO account name on Simulation. Empty disables drill authorization."` | [7240](FastFunded50K.cs#L7240) | `"Evaluation only; not used by FastFunded50K."` | C8 — `DrillAccount` evaluation-only help text |

### Added literals (23)

| v4 line | Exact v4 literal | Attribution / use |
| ---: | --- | --- |
| [1936](FastFunded50K.cs#L1936) | `".csv"` | RFF1b §4.2 — explicit export extension comparison |
| [1937](FastFunded50K.cs#L1937) | `"TradeLogPath must be a CSV file"` | RFF1b §4.2 — explicit export `ArgumentException` |
| [1939](FastFunded50K.cs#L1939) | `"FastEval50K"` | RFF1b §4.2 — functional excluded sibling strategy directory (retained per C8) |
| [1939](FastFunded50K.cs#L1939) | `"FastPass50K"` | RFF1b §4.2 — functional excluded legacy sibling directory (retained per C8) |
| [1943](FastFunded50K.cs#L1943) | `"TradeLogPath cannot be in an evaluation strategy directory"` | RFF1b §4.2 — sibling directory `ArgumentException` |
| [2177](FastFunded50K.cs#L2177) | `"Conflicting funded entry"` | RFF1b §5.3 — `FailFundedRun` reason for second entry identity |
| [2264](FastFunded50K.cs#L2264) | `"Stop loss"` | RFF2 §3.4 — order-type comparison in `RememberFundedConflicts` |
| [2267](FastFunded50K.cs#L2267) | `"FP"` | RFF2 §3.4 — prefix comparison in `RememberFundedConflicts` |
| [2412](FastFunded50K.cs#L2412) | `"Profit target"` | RFF2 §3.4 — alias order-type comparison in `TrySettleFundedDay` |
| [2414](FastFunded50K.cs#L2414) | `"Stop loss"` | RFF2 §3.4 — alias order-type comparison in `TrySettleFundedDay` |
| [2417](FastFunded50K.cs#L2417) | `"FP"` | RFF2 §3.4 — alias prefix comparison in `TrySettleFundedDay` |
| [2584](FastFunded50K.cs#L2584) | `"Unconfirmed funded entry"` | RFF1b §5.3 — `FailFundedRun` reason for invalid entry return |
| [3203](FastFunded50K.cs#L3203) | `"Conflicting funded fill count"` | RFF1b §5.4 — `FailFundedRun` reason for contradictory fill count |
| [7158](FastFunded50K.cs#L7158) | `"Evaluation only; not used by FastFunded50K."` | C8 — `ProfitTarget` help text |
| [7173](FastFunded50K.cs#L7173) | `"Evaluation only; not used by FastFunded50K."` | C8 — `AbandonBelowRoom` help text |
| [7178](FastFunded50K.cs#L7178) | `"Evaluation only; not used by FastFunded50K."` | C8 — `DeadRoom` help text |
| [7183](FastFunded50K.cs#L7183) | `"Evaluation only; not used by FastFunded50K."` | C8 — `NewAccountDelayMinutes` help text |
| [7202](FastFunded50K.cs#L7202) | `"Evaluation only; not used by FastFunded50K."` | C8 — `ShareNight` help text |
| [7207](FastFunded50K.cs#L7207) | `"Evaluation only; not used by FastFunded50K."` | C8 — `ShareOpen` help text |
| [7212](FastFunded50K.cs#L7212) | `"Evaluation only; not used by FastFunded50K."` | C8 — `ShareMidday` help text |
| [7226](FastFunded50K.cs#L7226) | `"Evaluation only; not used by FastFunded50K."` | C8 — `DrillStopTicks` help text |
| [7231](FastFunded50K.cs#L7231) | `"Evaluation only; not used by FastFunded50K."` | C8 — `DrillTargetTicks` help text |
| [7236](FastFunded50K.cs#L7236) | `"Evaluation only; not used by FastFunded50K."` | C8 — `DrillHoldMinutes` help text |

### Removed literals (6)

All six removed tokens belong exclusively to the removed public `Funded` and `FundedVersion` `[Display(...)]` attributes (v43 lines 7071 and 7076):

- `v43:7071` `"Funded"`, `"On: funded-account mode (no target at the missing amount, presets below). Off: evaluation mode."`, `"Funded"`
- `v43:7076` `"FundedVersion"`, `"Supported funded presets: 10, 5, 1 or 0."`, `"Funded"`

### Log-grammar note

Both build identity sites render `FastFunded50K v4, module <id>, Calculate=OnBarClose`. Checked against v43's `log_grammar.py` in `source.py`, the v4 build line, RFF1b §5.7 HOLD/additional-fault forms, C3 `plain numeric account refused` and C5 `waiting for account cash` / `account cash unavailable for 60 seconds` pass all predicates (`ts_ok=True`, `malformed=False`, `trading=False`, zero unintended event candidates).

## Out-of-scope items unchanged

- **C4 (`OnConnectionStatusUpdate`):** Startup `Connecting / Connecting` deferral remains restricted to empty-schedule `DrillOnly=true` starts (`DrillOnly && string.IsNullOrEmpty(DrillTimes)`).
- **Fees:** `VerifiedRoundTurn` stays `-1` and `CashOnlyEntryPerMicro` stays `-1` by default.
- **R143 "Later list before real money"** and **RFF2 §3.6 conservative historical failures** (partial-entry cancellation `Ambiguous historical partial fill` and synchronous historical FPX `Unbound funded FPX`) remain unchanged.

## Unified diff of `tools/install_ff/` against `tools/install_ff_orig/`

Seven files changed in lockstep for v4 and C8; all other files in `tools/install_ff/` are byte-identical to `tools/install_ff_orig/`.

### Reason for each hunk

1. **`check_funded.py` (4 hunks):** Accept optional `--build vN` (validated as `v[1-9]\d*`); expect the completion line and filter captured Output with `FastFunded50K:` for `v4` and later, and `FastEval50K:` for `v2`, `v3` and when `--build` is absent. Keeps `COMPLETION` defined for compatibility.
2. **`install_ff.sh` (1 hunk):** Pass `--build "$BUILD"` to `check_funded.py` in step 10 so v4 checks `FastFunded50K:` while v3 and v2 continue checking `FastEval50K:`.
3. **`outclear/output_clear.py` and `outclear/output_read.py` (1 hunk each):** Change `FUNDED_PREFIX` from `"FastEval50K:"` to the tuple `("FastEval50K:", "FastFunded50K:")`. Necessary in lockstep with `check_funded.py` and `install_ff.sh` step 10: `install_ff.sh` extracts `10_funded_status_verified.txt` from `output_read.py`'s `FUNDED ` lines before calling `check_funded.py --build "$BUILD"`, so keeping `"FastEval50K:"` alone would emit an empty `10_funded_status_verified.txt` for v4 and fail step 10, and `output_clear.py` would fail to detect stale `FastFunded50K:` lines before a v4 attempt. Because `"FastFunded50K v..."` does not start with `"FastFunded50K:"`, v2 and v3 runs produce identical output while strictly catching any stray line of either prefix.
4. **`pins_ff.env` (1 hunk):** Add empty `V4=` line below the existing `V3=` pin so staging v4 refuses until the session fills the approved hash after review.
5. **`RUNBOOK_ff.md` (3 hunks):** Mention `v4` and `V4=` alongside `v3` and `V3=` in A0 and What stops, and document `--build "$BUILD"` with the build-dependent completion prefix in step 10.
6. **`stage_ff.sh` (1 hunk):** Update usage text to `v4|v3|v2` and add the `v4)` branch reading `V4` from `pins_ff.env` and requiring both `review_ff4/FastFunded50K_v4.cs` and `impl_ff4/FastFunded50K.cs` to match it. The `v3)` and `v2)` branches are byte-identical to `tools/install_ff_orig/stage_ff.sh`.

```diff
diff -ru tools/install_ff_orig/check_funded.py tools/install_ff/check_funded.py
--- tools/install_ff_orig/check_funded.py	2026-12-16 10:13:13.628121429 -0600
+++ tools/install_ff/check_funded.py	2026-12-16 11:32:39.768091488 -0600
@@ -1,4 +1,4 @@
-"""check_funded.py <chain.csv> <payouts.csv> <output.txt> <status_verified.txt> <meta.json> [--ref-dir DIR] [--compare-funded PATH]:
+"""check_funded.py <chain.csv> <payouts.csv> <output.txt> <status_verified.txt> <meta.json> [--build vN] [--ref-dir DIR] [--compare-funded PATH]:
 RFF2 section 6 box acceptance checks for FastFunded50K: Output completion line and absence of forbidden failures/exceptions,
 compare_funded.py summary, and exact Decimal comparison of both CSVs against the v11 reference with the four documented exceptions."""
 import argparse
@@ -14,10 +14,11 @@
 DEFAULT_REF = Path('/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_1214')
 DEFAULT_COMPARE = Path('/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/compare_funded.py')
 
-COMPLETION = (
-    'FastEval50K: funded range COMPLETE, requested 2026-12-08, '
+COMPLETION_BODY = (
+    ' funded range COMPLETE, requested 2026-12-08, '
     'primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True'
 )
+COMPLETION = 'FastEval50K:' + COMPLETION_BODY
 FORBIDDEN_RE = re.compile(
     r'FAILED|Unbound funded FPX|Reused funded FPX|unconfirmed|'
     r'Error on calling|callback exception|\b\w*Exception\b',
@@ -38,14 +39,24 @@
         raise ValueError(message)
 
 
-def check_output(output_path, status_path, meta_path):
+def expected_prefix(build):
+    if build is None:
+        return 'FastEval50K:'
+    m = re.fullmatch(r'v([1-9]\d*)', build)
+    require(m is not None, f'invalid --build: {build!r}')
+    return 'FastFunded50K:' if int(m.group(1)) >= 4 else 'FastEval50K:'
+
+
+def check_output(output_path, status_path, meta_path, build=None):
+    prefix = expected_prefix(build)
+    completion = prefix + COMPLETION_BODY
     for label, path, exact_all in (('verified output', status_path, True), ('captured output', output_path, False)):
         lines = [line.strip() for line in path.read_text(encoding='utf-8-sig').splitlines() if line.strip()]
         bad = [line for line in lines if FORBIDDEN_RE.search(line)]
         if bad:
             raise ValueError(f'{label} contains forbidden line: {bad[0][:160]}')
-        fl = lines if exact_all else [line for line in lines if line.startswith('FastEval50K:')]
-        require(fl == [COMPLETION], f'{label} missing or unexpected completion line: {fl[:3]}')
+        fl = lines if exact_all else [line for line in lines if line.startswith(prefix)]
+        require(fl == [completion], f'{label} missing or unexpected completion line: {fl[:3]}')
     meta = json.loads(meta_path.read_text(encoding='utf-8-sig'))
     require(meta.get('status') == 'ok' and not meta.get('error'),
             f'meta error: {(meta.get("status"), meta.get("error"))}')
@@ -120,11 +131,12 @@
     ap.add_argument('output', type=Path)
     ap.add_argument('status_verified', type=Path)
     ap.add_argument('meta', type=Path)
+    ap.add_argument('--build', default=None)
     ap.add_argument('--ref-dir', type=Path, default=DEFAULT_REF)
     ap.add_argument('--compare-funded', type=Path, default=DEFAULT_COMPARE)
     args = ap.parse_args()
     try:
-        check_output(args.output, args.status_verified, args.meta)
+        check_output(args.output, args.status_verified, args.meta, args.build)
         check_csvs(args.chain, args.payouts, args.ref_dir, args.compare_funded)
     except Exception as exc:
         print('FAIL:', exc)
diff -ru tools/install_ff_orig/install_ff.sh tools/install_ff/install_ff.sh
--- tools/install_ff_orig/install_ff.sh	2026-12-16 10:10:44.402688243 -0600
+++ tools/install_ff/install_ff.sh	2026-12-16 11:32:24.281169892 -0600
@@ -288,7 +288,7 @@
   grep -E "^output windows:" $I/10_open_output.txt | cut -c1-120
   job_ok $I/10_open_output.txt && grep -qE "^output windows: \[.+\]" $I/10_open_output.txt || stop "NinjaScript Output window not open"
   run_queue $I/queue_fastfunded_funded.json fastfunded_funded_${TAG} "C:/ats/results/ff_funded_${TAG}.csv" $I/10_funded.csv seed
-  rm -f $I/10_compare_funded.txt; python3 $I/check_funded.py $I/10_funded.csv $I/10_funded_payouts.csv $I/10_funded_output.txt $I/10_funded_status_verified.txt $I/10_funded_meta.json > $I/10_compare_funded.txt 2>&1; crc=$?; cut -c1-260 $I/10_compare_funded.txt | tail -20
+  rm -f $I/10_compare_funded.txt; python3 $I/check_funded.py $I/10_funded.csv $I/10_funded_payouts.csv $I/10_funded_output.txt $I/10_funded_status_verified.txt $I/10_funded_meta.json --build "$BUILD" > $I/10_compare_funded.txt 2>&1; crc=$?; cut -c1-260 $I/10_compare_funded.txt | tail -20
   [ $crc -eq 0 ] && grep -qx "RESULT: IDENTICAL" $I/10_compare_funded.txt || stop "funded check or v11 comparison failed (exit $crc)"
 fi
 
diff -ru tools/install_ff_orig/outclear/output_clear.py tools/install_ff/outclear/output_clear.py
--- tools/install_ff_orig/outclear/output_clear.py	2026-12-16 10:07:54.014133706 -0600
+++ tools/install_ff/outclear/output_clear.py	2026-12-16 11:32:24.317169709 -0600
@@ -4,7 +4,7 @@
 # Output 1 selected; every copy is proven by a fresh sentinel that the copy must replace; the cleared text holds no line starting
 # with PATTERN. Prints "OUTPUT CLEARED" only then. Box session only; account-neutral.
 PATTERN = "FastFunded50K v"
-FUNDED_PREFIX = "FastEval50K:"
+FUNDED_PREFIX = ("FastEval50K:", "FastFunded50K:")
 import re, sys, time, uuid
 BAD_RE = re.compile(r"FAILED|Unbound funded FPX|Reused funded FPX|unconfirmed|Error on calling|callback exception|\b\w*Exception\b", re.I)
 sys.path.insert(0, r"C:\ats")
diff -ru tools/install_ff_orig/outclear/output_read.py tools/install_ff/outclear/output_read.py
--- tools/install_ff_orig/outclear/output_read.py	2026-12-16 10:07:54.025574169 -0600
+++ tools/install_ff/outclear/output_read.py	2026-12-16 11:32:24.295169821 -0600
@@ -5,7 +5,7 @@
 # Output 1 selected; every copy is proven by a fresh sentinel that the copy must replace; the cleared text holds no line starting
 # with PATTERN. Prints "OUTPUT CLEARED" only then. Box session only; account-neutral.
 PATTERN = "FastFunded50K v"
-FUNDED_PREFIX = "FastEval50K:"
+FUNDED_PREFIX = ("FastEval50K:", "FastFunded50K:")
 import re, sys, time, uuid
 BAD_RE = re.compile(r"FAILED|Unbound funded FPX|Reused funded FPX|unconfirmed|Error on calling|callback exception|\b\w*Exception\b", re.I)
 sys.path.insert(0, r"C:\ats")
diff -ru tools/install_ff_orig/pins_ff.env tools/install_ff/pins_ff.env
--- tools/install_ff_orig/pins_ff.env	2026-12-16 10:43:06.552654762 -0600
+++ tools/install_ff/pins_ff.env	2026-12-16 11:32:24.235170124 -0600
@@ -1 +1,2 @@
 V3=d26e1c52fb624b498a9b3279fdf1fb7c89be3f6d6b54401ea02151c6cd08716c
+V4=
diff -ru tools/install_ff_orig/RUNBOOK_ff.md tools/install_ff/RUNBOOK_ff.md
--- tools/install_ff_orig/RUNBOOK_ff.md	2026-12-16 10:09:44.359538371 -0600
+++ tools/install_ff/RUNBOOK_ff.md	2026-12-16 11:32:24.335169619 -0600
@@ -11,7 +11,7 @@
 
 | # | Step | Command | Pass when |
 |---|---|---|---|
-| A0 | Stage the reviewed build before 16:00 (after logging the build choice). | `bash $I/stage_ff.sh v3` or `bash $I/stage_ff.sh v2`. For `v3`, fill `V3=<sha256>` in `$I/pins_ff.env` after its review (empty refuses). | `src = <BUILD>` and the installer header test ends `INSTALL <TAG> DONE ...` with no `STOP`. `$I/target.env` holds `NEW` equal to the reviewed SHA-256 (`v2` = `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4`, or `v3` from `$I/pins_ff.env`), `CHECK='FastFunded50K <BUILD>, module '`, `BUILD`, and `TAG`. `$B/install_fe/pins.env` has at least one pinned `V41`/`V40` hash. |
+| A0 | Stage the reviewed build before 16:00 (after logging the build choice). | `bash $I/stage_ff.sh v4`, `bash $I/stage_ff.sh v3`, or `bash $I/stage_ff.sh v2`. For `v4` or `v3`, fill `V4=<sha256>` or `V3=<sha256>` in `$I/pins_ff.env` after its review (empty refuses). | `src = <BUILD>` and the installer header test ends `INSTALL <TAG> DONE ...` with no `STOP`. `$I/target.env` holds `NEW` equal to the reviewed SHA-256 (`v2` = `30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4`, or `v4`/`v3` from `$I/pins_ff.env`), `CHECK='FastFunded50K <BUILD>, module '`, `BUILD`, and `TAG`. `$B/install_fe/pins.env` has at least one pinned `V41`/`V40` hash. |
 | A1 | Launch before 16:00 CT (runs `$I/install_ff.sh` once at 16:00:15 CT; refuses after 16:50 or on weekends). | `bash $I/launch_ff.sh` | Launcher prints `installer exit 0` and the log ends `INSTALL <TAG> DONE ...` with every step passing (below). |
 
 ## What passes (steps 1–12)
@@ -30,13 +30,13 @@
   - Both CSVs (`ff_funded_<TAG>_<sfx>.csv` and `..._payouts.csv`), `meta.json`, and `output.txt` downloaded; Output 1 re-read in the same window handle (`OUTPUT READ`).
   - Loaded module ID seeded once (`10_loaded_mvid.txt`) from the single verified build line `FastFunded50K <BUILD>, module <id>, Calculate=OnBarClose`.
   - `check_meta.py` prints `META: OK`: fresh timestamps, `status=ok`, `FastFunded50K`, `MNQ 12-26`, `05/05/2019`–`12/08/2026`, Minute 1, Last data, Backtest, Standard fills, Tick Replay off, Slippage 0, Limit-on-touch off, `OnBarClose`, all queued settings (`BacktestChain=True`, `FundedEndDate=2026-12-08`, the four `FundedDataExceptions`, explicit `TradeLogPath`), and reference economic defaults (`ChainStart=2019-11-25`, `MaxMicros=40`, `CostPerMicro=2`, `TrailingDrawdown=2000`, `FloorLock=100`).
-  - `check_funded.py` prints `OUTPUT CHECK: OK` and `RESULT: IDENTICAL`: exact single completion line `FastEval50K: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True` in both verified Output 1 and captured `output.txt`; zero callback exceptions, `FAILED`, unconfirmed submissions, `Unbound funded FPX`, or `Reused funded FPX`; `compare_funded.py` + exact Decimal comparison against `funded_chain_v11.csv` and `funded_payouts_v11.csv` (3,173 trades, 1 account, 45 payouts, $110,612.00, 0 differences, exact four documented exception markers).
+  - `check_funded.py --build "$BUILD"` prints `OUTPUT CHECK: OK` and `RESULT: IDENTICAL`: exact single completion line `<prefix>: funded range COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True` (`FastFunded50K:` for `v4` and later, `FastEval50K:` for `v3` and `v2`) in both verified Output 1 and captured `output.txt`; zero callback exceptions, `FAILED`, unconfirmed submissions, `Unbound funded FPX`, or `Reused funded FPX`; `compare_funded.py` + exact Decimal comparison against `funded_chain_v11.csv` and `funded_payouts_v11.csv` (3,173 trades, 1 account, 45 payouts, $110,612.00, 0 differences, exact four documented exception markers).
 - **Step 11:** Skipped (single funded queue already ran in step 10).
 - **Step 12 (no DEMO state):** `12_state_check.py` reports predecessor DEMO files read-only and confirms `DEMO files now: 0` in `Documents\NinjaTrader 8\FastFunded50K`.
 
 ## What stops (exit 9, or exit 2 from stage/launch)
 
-- Empty `V3=` in `$I/pins_ff.env` (when staging `v3`), mismatched source hash, weekend or time past 16:50 CT, or active guard window.
+- Empty `V4=` or `V3=` in `$I/pins_ff.env` (when staging `v4` or `v3`), mismatched source hash, weekend or time past 16:50 CT, or active guard window.
 - Any enabled strategy row on any account, any DEMO `FastFunded50K` row, any DEMO `FastPass50K` row, more than one disabled `FastEval50K` row, or an incomplete scan.
 - Unknown `FastEval50K.cs` (not V41/V40 in `$B/install_fe/pins.env`), unknown `FastPass50K.cs` (not v31/v32/v33), or an existing `FastFunded50K.cs` whose SHA-256 differs from `NEW`.
 - Missing build text or `NinjaTrader.NinjaScript.Strategies.FastFunded` namespace in `NinjaTrader.Custom.dll`, snapshot mismatch on any of the three source files or DLL, or `FastFunded50K` missing from the Analyzer picker.
diff -ru tools/install_ff_orig/stage_ff.sh tools/install_ff/stage_ff.sh
--- tools/install_ff_orig/stage_ff.sh	2026-12-16 10:06:47.565152856 -0600
+++ tools/install_ff/stage_ff.sh	2026-12-16 11:32:24.249170053 -0600
@@ -2,13 +2,15 @@
 # Stage the reviewed FastFunded50K build for the 16:00 CT install.
 set -euo pipefail
 B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot; I=$B/install_ff
-[ "$#" = 1 ] || { echo "usage: stage_ff.sh v3|v2"; exit 2; }
+[ "$#" = 1 ] || { echo "usage: stage_ff.sh v4|v3|v2"; exit 2; }
 BUILD=$1
 case "$BUILD" in
+  v4) V4=""; . "$I/pins_ff.env"; V=$V4; review=review_ff4; impl=impl_ff4; req_review=1
+      [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v4 has no reviewed sha256 in pins_ff.env"; exit 2; } ;;
   v3) V3=""; . "$I/pins_ff.env"; V=$V3; review=review_ff3; impl=impl_ff3; req_review=1
       [[ "$V" =~ ^[0-9a-f]{64}$ ]] || { echo "v3 has no reviewed sha256 in pins_ff.env"; exit 2; } ;;
   v2) V=30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4; review=review_ff2; impl=impl_ff2; req_review=0 ;;
-  *) echo "usage: stage_ff.sh v3|v2"; exit 2 ;;
+  *) echo "usage: stage_ff.sh v4|v3|v2"; exit 2 ;;
 esac
 TAG=$(TZ=America/Chicago date +%m%d)
 keep=$I/FastFunded50K_${BUILD}_${TAG}.cs
```
