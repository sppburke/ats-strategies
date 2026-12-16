# FastEval50K v36 historical replay

**Evaluation matched v35 across all five configurations.** Each produced 3,853 trades and zero changed fields. **Funded v10 matched 3,163 trades and 45 payouts with the four documented historical data exceptions.** The strict full run stopped on September 10, 2020 and withheld settlement.

[Strategy](FastEval50K.cs) · [R128 §3](R128_thirty-second_review.md) · [Changes](CHANGES.md) · [Scenarios](SCENARIOS.md) · [Harness and CSV receipts](v36_harness.zip)

## Evaluation

The offline driver replayed the [v35 compiler input](FastEval50K_v35_original.cs) and [v36](FastEval50K.cs) with `BacktestChain=true`, `Funded=false`, `State.Historical`, OnBarClose, ChainStart 2019-11-25, ProfitTarget 3000, MaxMicros 40 and CostPerMicro 2. Each replay covered 2,670,437 primary bars and 1,965 trading dates from May 6, 2019 through December 8, 2026.

| Configuration | Receipt | Trades | Accounts | Passes | Session-end cancellations | Changed rows / fields vs v35 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | eval.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Documented extreme | extreme.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Archived queue | equeue.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Maximum cash-only | ecash.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Installation queue | einstall.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |

Each CSV matched the corresponding fresh v35 file, the archived [v35 receipt](v35_harness.zip) and all other v36 settings byte for byte. This covers header, row order, 14 fields per trade, all 53,942 data fields and final newline. All five matched the installed-v3 reference at `../install_1214/nt_chain_2.csv` after line-ending normalization. Their common LF SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`.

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

For each evaluation run the driver checked the DataLoaded message against the executing module and effective Calculate setting, then checked it again after termination. The offline module IDs were `bf17a456-b95b-41d6-b3ae-091b162c2c1e` for v35 and `56c5a26f-b962-4b02-92c8-281f64b48dde` for v36. Effective settings and summaries agreed after removing only the validated build message. See `receipts/v35-identity.log`, `identity.log`, `v35-full.log`, `full.log`, `ecash.log`, `einstall.log`, `installed_v31.log` and `replay.log`.

[TradingAllowed](FastEval50K.cs#L879) returns for historical chains before the live gates. The new idle, reservation, position, retirement and fee checks do not participate in evaluation trading. The [terminal callback](FastEval50K.cs#L1689) and [day settlement predicate](FastEval50K.cs#L1060) apply to funded runs. The [identifier](FastEval50K.cs#L761) is visible in both modes. The strategy type is `NinjaTrader.NinjaScript.Strategies.FastEval.FastEval50K`.

## Funded version 10

With `BacktestChain=true`, `Funded=true` and `FundedVersion=10`, all six trade and payout files matched the fresh v35 outputs and archived v35 receipts byte for byte. See `v35-funded.log`, `full.log`, `replay.log` and the paired CSVs with and without the `v35-` prefix.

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

R128 §3.3 uses the strategy's historical simulation. Nineteen $230 trades gave $4,370 prior profit with the v10 reserve at $2,000. A Cancelled 0 FPX was followed by a distinct retry. A protective target closed the last trade for $230, taking simulated profit to $4,600 before settlement. The harness checked final status, payout count and the actual payout CSV. The two clean variants ended COMPLETE with one $500 row and $4,100 remaining. Withheld cases ended FAILED with zero payments and a header-only payout file.

| Terminal or later evidence | Cases per build, both directions | v35 | v36 |
| --- | ---: | --- | --- |
| Clean Cancelled 0 retry | 2 | Paid | Paid |
| Persistent Filled 1 alias on Cancelled 0 retry | 2 | Withheld | Withheld |
| Filled 1 at callback, then restored | 2 | Paid | Withheld |
| Only count, state or average contradicts zero at callback, then restored | 6 | Paid | Withheld |
| Alias returns to Working or changes to Rejected | 4 | Paid | Withheld |
| Alias changes ID, name, quantity, signal, action or instrument | 12 | Paid | Withheld |
| Cancelled 0 protective callback with persistent or restored Filled 1 alias | 4 | Paid | Withheld |
| Clean protective cancellation | 2 | Paid | Paid |

All 30 disputed variants withheld payment on both v36 builds. Of those, 28 paid on v35. The terminal flag retains contradictory fill evidence even when the mutable alias later looks correct. Settlement checks every zero-execution order, including protective legs. See `v35-r128.log`, `v36-r128.log` and `hooked-r128.log`.

The inherited R126 cases also blocked the nonzero terminal average, isolated alias contradictions and silent retry. R124 withheld for reused and silent retry identities, and paid for a distinct filled retry. **R128 §3.4 MEDIUM remains unchanged.** A synchronous execution before managed return binding still raises `Unbound funded FPX` and withholds payment in both directions. See `v36-r126.log`, `v36-r124.log`, the corresponding instrumented logs and `limits.log`. Actual Analyzer alias stability and callback ordering still require installed checks.

### Other controls

| Funded preset | Strict prefix trades / payouts | Diagnostic trades / payouts | Shared-field differences |
| --- | ---: | ---: | ---: |
| 0 | 315 / 0 | 3,109 / 31 | 0 |
| 1 | 315 / 0 | 3,109 / 31 | 0 |
| 5 | 318 / 0 | 1,972 / 38 | 0 |

These used references in `../install_1214`. Preset 1 shares preset 0's reference. Each full strict run also stopped at the September 10 gap. All nine seed-42 CSVs over 1,200 synthetic dates matched v35. Evaluation produced 2,521 trades. Presets 0 and 1 each produced 1,720 trades and nine payouts, preset 5 produced 1,406 and 17, and preset 10 produced 2,024 and 13.

## Method and installation limits

The harness regenerated observed minutes from the local `../../ctx/rawV_MNQ.npz` archive. It builds 59-minute bars from 17:00 Chicago and emits a missed boundary on the next observation. The driver models next-open fills, gaps, intrabar ordering, one-tick-through limits, and liquidation or cancellation at session end. Recognized endpoints are 16:00, 08:15, 08:30, 12:00 and 12:15. Intraday gaps can remain. The unchanged evaluation routine assumes each historical execution arrives once.

A separate R126 §3.1 probe repeated the very same one-micro entry execution, then supplied one closing fill. In both directions v35 and both v36 builds recorded a ledger quantity of two and wrote no trade row. With single delivery each wrote one correct one-micro row. See `delivery.log` and `*-delivery.log`. These four controls per build ran separately from the five reference replays.

The supplied [NinjaTrader 8.1.9.1 receipt](v35_compile_receipt.txt) identifies v35. These v36 tests used local Roslyn C# 7.3 builds with offline substitutes. Installed qualification still requires source and DLL hashes, successful compilation, loaded-module verification and the `FastEval50K v36, module <GUID>, Calculate=OnBarClose` message. Each offline ID belongs to its own build.

For installed repetition use distinct run IDs and paths for baseline and installation queue, MNQ 12-26, one-minute Last, instrument hours, May 5, 2019 through December 8, 2026, Backtest, OnBarClose, Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Verify applied and effective settings including both fees, class, instrument, dates, fresh timestamps, status, empty missing-parameter list and relevant strategy errors. Preserve metadata, Output, logs and complete CSVs. Compare every field as in [R105 §§7.3–7.4](R105_twenty-fifth_review.md) and follow the [flat qualification procedure](RECOVERY.md).
