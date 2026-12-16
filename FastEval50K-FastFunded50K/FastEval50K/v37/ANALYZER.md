# FastEval50K v37 historical replay

**Evaluation matched v36 across all five configurations.** Each produced 3,853 trades and zero changed fields. **Funded v10 matched 3,163 trades and 45 payouts with the four documented historical data exceptions.** The strict full run stopped on September 10, 2020 and withheld settlement.

[Strategy](FastEval50K.cs) · [R130 §3](R130_thirty-third_review.md) · [Changes](CHANGES.md) · [Scenarios](SCENARIOS.md) · [Harness and CSV receipts](v37_harness.zip)

## Evaluation

The offline driver replayed the [v36 compiler input](FastEval50K_v36_original.cs) and [v37](FastEval50K.cs) with `BacktestChain=true`, `Funded=false`, `State.Historical`, OnBarClose, ChainStart 2019-11-25, ProfitTarget 3000, MaxMicros 40 and CostPerMicro 2. Each replay covered 2,670,437 primary bars and 1,965 trading dates from May 6, 2019 through December 8, 2026.

| Configuration | Receipt | Trades | Accounts | Passes | Session-end cancellations | Changed rows / fields vs v36 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | eval.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Documented extreme | extreme.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Archived queue | equeue.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Maximum cash-only | ecash.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Installation queue | einstall.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |

Each CSV matched the corresponding fresh v36 file, the archived [v36 receipt](v36_harness.zip) and all other v37 settings byte for byte. This covers header, row order, 14 fields per trade, all 53,942 data fields and final newline. All five matched the installed-v3 reference at `../install_1214/nt_chain_2.csv` after line-ending normalization. Their common LF SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`.

The December 15 installed v31 exports were additional controls. After validating their module, settings and metadata, `installed_v31.py` found zero differing fields between `10_eval_base.csv` and `eval.csv`, and between `10_eval_extreme.csv` and `einstall.csv`.

### Effective overrides

| Setting | Baseline | Documented extreme | Archived queue | Maximum cash-only | Installation queue |
| --- | --- | --- | --- | --- | --- |
| DrillOnly | false | true | true | true | true |
| DrillAccount | empty | DEMO1 | DEMO1 | DEMO1 | DEMO1 |
| DrillTimes | empty | `bad` | `99:99,abc` | `bad` | `99:99,abc` |
| DrillSide | 0 | −1 | −1 | −1 | −1 |
| Stop / target / hold | 40 / 80 / 10 | int.MaxValue each | int.MaxValue each | int.MaxValue each | int.MaxValue each |
| VerifiedRoundTurn | −1 | double.MaxValue | 1000000 | double.MaxValue | 1000000 |
| CashOnlyEntryPerMicro | −1 | −1 | −1 | double.MaxValue | 1000000 |
| FundedVersion | 10 | 2 | 2 | 2 | 2 |
| FundedEndDate | empty | `bad` | `not-a-date` | `bad` | `not-a-date` |
| FundedDataExceptions | empty | `bad` | `x,y` | `bad` | `x,y` |

For each evaluation run the driver checked the DataLoaded message against the executing module and effective Calculate setting, then checked it again after termination. The offline module IDs were `56c5a26f-b962-4b02-92c8-281f64b48dde` for v36 and `c5f83866-0026-4642-adf9-1bd29bffbe5d` for v37. Effective settings and summaries agreed after removing only the validated build message. See `receipts/v36-identity.log`, `identity.log`, `v36-full.log`, `full.log`, `ecash.log`, `einstall.log`, `installed_v31.log` and `replay.log`.

[TradingAllowed](FastEval50K.cs#L933) returns for historical chains before the live gates. The new inventory, cash, position, retirement and authorization checks do not participate in evaluation trading. The [terminal callback](FastEval50K.cs#L1787) and [day settlement predicate](FastEval50K.cs#L1114) apply to funded runs. The [identifier](FastEval50K.cs#L815) is visible in both modes. The strategy type is `NinjaTrader.NinjaScript.Strategies.FastEval.FastEval50K`.

## Funded version 10

With `BacktestChain=true`, `Funded=true` and `FundedVersion=10`, all six trade and payout files matched the fresh v36 outputs and archived v36 receipts byte for byte. See `v36-funded.log`, `full.log`, `replay.log` and the paired CSVs with and without the `v36-` prefix.

| Run | Requested end | Bars | Trades / payouts | Outcome |
| --- | --- | ---: | ---: | --- |
| Strict prefix, p10 | 2020-09-09 | 465,835 | 431 / 0 | COMPLETE, exact reference prefix |
| Strict full, s10 | 2026-12-08 | 466,963 | 432 / 0 | FAILED at incomplete 2020-09-10 session, partial trade file, payout header only |
| Diagnostic full, d10 | 2026-12-08 | 2,670,437 | 3,163 / 45 | COMPLETE, four exception records, zero shared-field differences |

The diagnostic run allowed flat rollover for four missing session-end bars. The driver checked the exception records and the next dates in order.

| Missing date | Flat rollover |
| --- | --- |
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

The comparison with [funded_chain_v10.csv](funded_chain_v10.csv) used exact timestamps and numeric equality for side, quantity, entry and exit prices, strategy, account, balance after, exit reason, stop ticks and floor. That covers 37,956 shared trade values. [funded_payouts_v10.csv](funded_payouts_v10.csv) supplied 180 values across date, account, amount and balance after. Strategy-only target ticks and yardstick and the reference-only payout day index have no shared counterpart. The diagnostic match depends on the four allowances. The strict full run remains incomplete.

### Funded alias cases

R130 §3.3 tests historical simulation variables at the v10 settlement boundary. Nineteen $230 trades left $4,370 prior profit with a $2,000 reserve. A Cancelled 0 FPX was followed by a distinct retry. A protective target then closed the final trade for $230, taking profit to $4,600. Each test checked this pre-settlement value, the final run status, payout count and payout file. Both clean controls completed with one $500 row and $4,100 remaining. All 22 disputed cases ended FAILED on v37 with zero payments and a header-only payout file.

| Evidence at the boundary | Cases per build, both directions | v36 | v37 |
| --- | ---: | --- | --- |
| Clean zero-fill retry and executed target with matching aliases | 2 | Paid | Paid |
| Zero-fill alias changes OCO | 2 | Paid | Withheld |
| Cancelled callback object temporarily shows Rejected | 2 | Paid | Withheld |
| Earlier callback object displays Filled 1 and is restored before cancellation | 2 | Paid | Withheld |
| A separate retained alias displays Filled 1 during cancellation and is restored | 2 | Paid | Withheld |
| Executed target alias changes cumulative fill count or terminal state | 4 | Paid | Withheld |
| Executed target alias changes ID, action or average | 6 | Paid | Withheld |
| Full cumulative fill reported as Cancelled | 2 | Paid | Withheld |
| Filled callback temporarily shows Cancelled 0 on the order object | 2 | Paid | Withheld |

The harness tested each conflict in both directions. The strategy retains contradictory callback evidence and checks every retained alias at settlement. A zero average is allowed as unspecified. A supplied nonzero average must be finite and match the executed value per unit within 1e-6. See `receipts/v36-r130.log`, `v37-r130.log`, `hooked-r130.log` and `r130.log`.

The inherited R128 cases still withheld all 30 disputed payments and preserved four clean payments per build. R126 retained its nonzero terminal average, alias and silent retry checks. R124 retained reused-ID and distinct-retry controls. **R130 §3.4 MEDIUM remains unchanged.** A synchronous execution before the managed exit return is bound still raises `Unbound funded FPX` and withholds payment in both directions. See `v37-r128.log`, `v37-r126.log`, `v37-r124.log`, the matching instrumented logs and `limits.log`. Actual Analyzer alias convergence and callback ordering still need installed verification.

### Other controls

| Funded preset | Strict prefix trades / payouts | Diagnostic trades / payouts | Shared-field differences |
| --- | ---: | ---: | ---: |
| 0 | 315 / 0 | 3,109 / 31 | 0 |
| 1 | 315 / 0 | 3,109 / 31 | 0 |
| 5 | 318 / 0 | 1,972 / 38 | 0 |

These used references in `../install_1214`. Preset 1 shares preset 0's reference. Each full strict run also stopped at the September 10 gap. All nine seed-42 CSVs over 1,200 synthetic dates matched v36. Evaluation produced 2,521 trades. Presets 0 and 1 each produced 1,720 trades and nine payouts, preset 5 produced 1,406 and 17, and preset 10 produced 2,024 and 13.

## Method and installation limits

The harness regenerated observed minutes from the local `../../ctx/rawV_MNQ.npz` archive. It builds 59-minute bars from 17:00 Chicago and emits a missed boundary on the next observation. The driver models next-open fills, gaps, intrabar ordering, one-tick-through limits, and liquidation or cancellation at session end. Recognized endpoints are 16:00, 08:15, 08:30, 12:00 and 12:15. Intraday gaps can remain. The unchanged evaluation routine assumes each historical execution arrives once.

A separate R126 §3.1 probe repeated the very same one-micro entry execution, then supplied one closing fill. In both directions v36 and both v37 builds recorded a ledger quantity of two and wrote no trade row. With single delivery each wrote one correct one-micro row. See `delivery.log` and `*-delivery.log`. These four controls per build ran separately from the five reference replays.

The supplied [NinjaTrader 8.1.9.1 receipt](v36_compile_receipt.txt) identifies v36. These v37 tests used local Roslyn C# 7.3 builds with offline substitutes. Installed qualification still requires source and DLL hashes, successful compilation, loaded-module verification and the `FastEval50K v37, module <GUID>, Calculate=OnBarClose` message. Each offline ID belongs to its own build.

For installed repetition use distinct run IDs and paths for baseline and installation queue, MNQ 12-26, one-minute Last, instrument hours, May 5, 2019 through December 8, 2026, Backtest, OnBarClose, Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Verify applied and effective settings including both fees, class, instrument, dates, fresh timestamps, status, empty missing-parameter list and relevant strategy errors. Preserve metadata, Output, logs and complete CSVs. Compare every field as in [R105 §§7.3–7.4](R105_twenty-fifth_review.md) and follow the [flat qualification procedure](RECOVERY.md).
