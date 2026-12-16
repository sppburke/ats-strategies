# FastFunded50K v4 offline scenarios

[Source changes and scope](CHANGES.md) · [Historical replay](ANALYZER.md) · [Harness](harness_ff4.zip) · [Recovery](RECOVERY.md)

The offline driver executes the delivered C# 7.3 strategy against simulated NinjaTrader services with warnings treated as errors. Every historical case passes only if final status, failure latch, internal balance and payout CSV rows agree; every live case passes only if all assertions succeed with zero failures. See `receipts/` in [harness_ff4.zip](harness_ff4.zip).

## Summary

| Suite | Cases / Groups | Assertions | Result | Receipt |
| --- | ---: | ---: | --- | --- |
| R124 §3.3 FPX histories (v4 preset 11 + v43 preset 10 control) | 20 | — | PASS (all 20 v11 CSVs byte-identical to ff3) | `cases11.log`, `cases10.log` |
| RFF1b §§5.2–5.6 histories (`RFF1b.cs`) | 42 | — | PASS | `cases11.log`, `review/` |
| R133 + R135 / RFF2 §3.1 target histories (`Limits.cs`) | 38 | — | PASS (34 disputes withheld, 4 clean settled, 0 gaps) | `cases11.log`, `review/` |
| RFF2 §§3.2–3.5, R137 §3.3 and R142 histories (`RFF2.cs`) | 66 | — | PASS (54 refusals, 2 floor blocks, 10 clean controls) | `cases11.log`, `review/` |
| Sizing, selectors, isolation, C8 prefixes & `C8Chart` | 1 + 27 props + 6 prefixes | — | PASS | `cases11.log`, `c8chart.log` |
| Explicit `TradeLogPath` export checks (`Startup.cs`) | 66 | — | PASS (64 refused before either writer, 2 `.CsV` accepted) | `cases11.log` |
| Live startup simulations (`Startup.cs`) | 15 | — | PASS | `cases11.log` |
| Carried-over v42 ordinary multi-micro (`Multi42.cs`, funded) | 520 | 2,356 | PASS (`failures=0`) | `multi42.log` |
| Carried-over v42 live boundaries (`Boundary42.cs`, funded) | 136 | 584 | PASS (`failures=0`) | `boundary42.log` |
| Carried-over v43 R143 §3.1–3.7 + C2/C3/C5 (`Round43.cs`, funded) | 364 | 2,026 | PASS (`failures=0`) | `round43.log` |
| `tools/install_ff/` lockstep suite (`test_tools.py`) | 4 groups (28+ checks) | — | PASS | `tools.log` |

## Preserved v3 historical cases + R142 regression

All v3 historical cases in `R124.cs`, `RFF1b.cs`, `Limits.cs` and `RFF2.cs` run unchanged on v4 (both long and short, 19 synthetic days to $4,370 then day 20 to $4,600 -> $500 payable on `2026-12-08`):

- **R124 §3.3 (10 v11 cases + 10 v43 preset 10 controls):** `reused` (`Reused funded FPX`, FAILED, $0), `silent` (FAILED, $0), `filled` (COMPLETE, $500), `working-first` (COMPLETE, $500), `execution-first` (retained §3.6 conservative `Unbound funded FPX`, FAILED, $0). Both `FastFunded50K v4` and the `FastEval50K v43` preset 10 control reject `reused`.
- **RFF1b §§5.2–5.6 (42 histories):** `split-payout` ($500), `split-cap` ($570), `different-cancel`, `different-fill`, `sync-conflict`, `sync-match` ($500), `null-entry`, `bad-name`, `bad-instrument`, `bad-action`, `bad-quantity`, `throw-entry`, `cancel-average`, `part-zero`, `cancel-all`, `part-all`, `reject-all`, `return-filled`, `clean-alias` ($500), `throw-fpx`, and retained §3.6 `partial-entry` (`Ambiguous historical partial fill`).
- **R133 + R135 / RFF2 §3.1 (38 histories):** All 20 R133 disputes and all 14 R135 disputes withhold settlement ($0); all 4 clean controls (`clean`, `late-match`, both sides) settle for $500.
- **RFF2 §§3.2–3.5 & R137 §3.3 (62 histories):** All 31 v3 pairs (`disappear-*`, `working-fpx-*`, `split-*-mid`, `target-*`, `stop-*`, `entry-*`, `multi-entry-clean`, `off-grid-*`, `exit-before-entry`, `early-secondary`, `nonref-floor-*`, `r137-*`) pass identically to v3.
- **R142 regression (4 new histories in `RFF2.cs`):**
  - `r142-obj-mid-bad` (long and short): 3-micro split target where `Target.Filled = 2` and a wrong intermediate average (`first + side * 10`) appear only on the retained order object during `OnPositionUpdate` (no `PartFilled` callback) before correcting on `Filled 3` -> `FAILED, final settlement withheld`, $0. Independently verified as a negative control: removing R142's patch causes this test to fail immediately.
  - `r142-obj-mid-clean` (long and short): identical split target where the retained order object displays the exact intermediate average `first` during `OnPositionUpdate` -> `COMPLETE`, $500.

## Sizing, isolation, startup and C8 identity checks

- **Sizing (`Checks.cs`):** Both sides at `FloorLock` 100 and 250 (below lock 6 micros vs v43 preset 10 control 8; at/above lock 8; $300 day cap refusal; $127 vs $126 room; 40-micro ceiling; night Strategy 6 disabled; open and midday stop/target bounds).
- **Isolation & startup (`Checks.cs`, `Startup.cs`):** Private read-only `Funded => true` and `FundedVersion => 11`; `DEMO-1` isolation preserves six sentinel files per sibling folder (`FastEval50K`, `FastPass50K`), writes `FastFunded50K/DEMO_1.*` (format 9, `mode=funded`, `FundedVersion=11`), logs `FastFunded50K v4, module <id>, Calculate=OnBarClose` in DataLoaded and before `startup`, verifies empty-`DrillOnly` deferral/clearance, manual switch gate latch and scheduled drill refusal. All 66 explicit `TradeLogPath` checks (64 refused before either writer, 2 mixed-case `.CsV` accepted) and all 15 v3 startup simulations pass.
- **C8 identity, property reflection and prefixes (`Checks.cs`, `C8Chart.cs`):**
  - Reflection against `FastEval50K v43` confirms all 27 `[NinjaScriptProperty]` names, types, `SetDefaults` values, `Display.Name`, `Display.GroupName`, `Display.Order` and `[Range]` bounds are identical; only `Description` changes on `TradeLogPath`, `AccountStartBalance` and the exact 13 evaluation-only properties (`ProfitTarget`, `AbandonBelowRoom`, `DeadRoom`, `NewAccountDelayMinutes`, `ShareNight`, `ShareOpen`, `ShareMidday`, `DrillTimes`, `DrillSide`, `DrillStopTicks`, `DrillTargetTicks`, `DrillHoldMinutes`, `DrillAccount`), while `DrillOnly` retains `"Suppress ordinary live entries."`.
  - Runtime checks confirm all six C8 prefixes emit `FastFunded50K` (and zero `FastEval50K`): non-MNQ `DataLoaded`, realtime `BacktestChain` refusal, `Terminated` funded-range line, `Note(...)` Output prefix, `Note(...)` log-write-failure Output prefix and `ShowStatus()` chart text (`Draw.TextFixed(this, "fpstatus", "FastFunded50K  ...", ...)`).

## Carried-over v42/v43 ordinary live protection & multi-micro suites (1,020 groups)

All ordinary live protection and multi-micro cases from `base_v43/v43_harness.zip` that apply to the funded path run directly on `FastFunded50K v4` (fixed `Funded => true`, `FundedVersion => 11`, state root `FastFunded50K`, active funded slots type 2 open VORB and type 3 midday VBreak2 in both directions):

| Suite | Groups | Assertions | Coverage on `FastFunded50K v4` |
| --- | ---: | ---: | --- |
| `Multi42.cs` | 520 | 2,356 | `fill`, `cancel`, `pair`, `lots`, `authority`, `account` (including funded `first-stuck` with `TrailingDrawdown=350`, prior-activity refusal, rollover, reconnect), `final` and `threads` (lock contention and concurrent callbacks) across types 2 & 3, both sides. |
| `Boundary42.cs` | 136 | 584 | Pre-entry and pre-commit lock/stale/publication boundaries, historical inventory/reappearance/prior-OCO checks and per-lot multi-fill settlement across types 2 & 3, both sides. |
| `Round43.cs` — R143 §3.1–3.7 | 276 | 1,572 | Surviving OCO sibling vetoes (24), callback-only cancellation & early stop touches (32), retained previously visible terminal IDs (20), increasing entry-fill prefixes (40), repeated protective reductions (32), first ID/OCO binding (44), proven partial-close cash release & entry-remainder cancellation (84). |
| `Round43.cs` — GOLIVE C2 (funded) | 68 | 392 | Calibrated cash-only ordinary fees (`0`, `0.94`, `1.88` entry debits with zero reported commission), standard reported commissions, unverified `-1`, nonzero commission veto, overlap ambiguity, split/early/cache-only cash and invalid fee settings across funded types 2 & 3, both sides. |
| `Round43.cs` — GOLIVE C3 (funded) | 6 | 15 | Plain ASCII digit account names (`0`, `01234567`, `12345678901234567890`) refused with `HOLD: plain numeric account refused (no new entries until restart)` before storage or trading; `DEMO1`, `123X` and full-width `１２３` allowed. |
| `Round43.cs` — GOLIVE C5 (funded) | 14 | 47 | Fresh and saved funded starts with zero or `NaN` cash wait up to 60 s (`waiting for account cash`), release on valid cash at 59 s, latch timeout at 61 s via timer or `Reconcile`, and hold immediately on finite cash discrepancies. |
| **Total** | **1,020** | **4,966** | **1,020 passed, 0 failures.** |

## `tools/install_ff/` lockstep tests (`test_tools.py`)

- **Diff scope & syntax:** Verifies `tools/install_ff/` differs from `tools/install_ff_orig/` in the exact 7 files (`RUNBOOK_ff.md`, `check_funded.py`, `install_ff.sh`, `outclear/output_clear.py`, `outclear/output_read.py`, `pins_ff.env`, `stage_ff.sh`), `pins_ff.env` has the preserved `V3=` hash and empty `V4=`, `stage_ff.sh` preserves the `v2)` and `v3)` lines byte-for-byte, `install_ff.sh` passes `--build "$BUILD"` to `check_funded.py`, and all shell/Python files pass syntax checks.
- **Staging (`stage_ff.sh`):** Tested in an isolated scratch tree: usage errors print `usage: stage_ff.sh v4|v3|v2` (exit 2); `v4` refuses empty `V4=`, non-hex `V4=`, missing `review_ff4/FastFunded50K_v4.cs`, mismatched `review_ff4` copy and mismatched `impl_ff4` copy; `v4` succeeds when both copies match `V4` and writes `target.env` (`NEW`, `CHECK='FastFunded50K v4, module '`, `BUILD=v4`, `TAG`); `v3` staging succeeds with shipped `V3=` and refuses mismatches; `v2` refuses mismatched source.
- **Output & CSV verification (`check_funded.py`):** 14-case matrix run against the real replayed `d11.csv` and `d11_payouts.csv`: absent `--build`, `--build v2` and `--build v3` accept v3-style `FastEval50K:` Output and reject v4-style `FastFunded50K:` Output; `--build v4` and `--build v5` accept v4-style `FastFunded50K:` Output (ignoring the `FastFunded50K v4, module ...` build line) and reject v3-style Output, mixed verified lines, stray `FastFunded50K:` captured lines, forbidden error lines and invalid `--build` (`v0`, `bad`).
- **Verified Output capture (`outclear/output_read.py`, `outclear/output_clear.py`):** Verifies `PATTERN = "FastFunded50K v"` and `FUNDED_PREFIX = ("FastEval50K:", "FastFunded50K:")` cleanly separate build lines from completion lines on both v3 and v4 Output.

Offline test doubles cannot establish installed NinjaTrader 8.1.9.1 compilation, loaded module identity, real Tradovate/CQG callback delivery or Windows file-sharing semantics.
