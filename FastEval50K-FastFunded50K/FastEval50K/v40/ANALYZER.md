# FastEval50K v40 historical replay

**All five evaluation runs matched v39 across 3,853 trades and 53,942 fields each.** Funded v10 matched the reference files across 3,163 trades and 45 simulated payouts with four documented data exceptions. Without those exceptions the full-range run stopped at the first missing session end and withheld final settlement.

[Strategy](FastEval50K.cs) · [R135 §3](R135_thirty-sixth_review.md) · [Source audit](CHANGES.md) · [Scenarios](SCENARIOS.md) · [Harness and receipts](v40_harness.zip)

## Evaluation

The driver replayed [v39](FastEval50K_v39_original.cs) and v40 with `BacktestChain=true`, `Funded=false`, `State.Historical`, OnBarClose, ChainStart 2019-11-25, ProfitTarget 3000, MaxMicros 40 and CostPerMicro 2. Each run processed 2,670,437 primary bars over 1,965 trading dates from May 6, 2019 through December 8, 2026.

| Settings | Receipt | Trades | Accounts | Passes | Session-end cancellations | Changed rows / fields |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | `eval.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Documented extreme | `extreme.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Archived queue | `equeue.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Maximum cash-only | `ecash.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Installation queue | `einstall.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |

Each CSV matched the fresh v39 replay, its [archived v39 counterpart](v39_harness.zip) and the v40 baseline byte for byte. This includes header, order, all 14 fields and final newline. All five matched the LF-normalized installed-v3 file `../install_1214/nt_chain_2.csv`. Their common LF SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`.

The two installed v31 exports from December 15 supplied additional controls. After checking the recorded module, settings and metadata, `installed_v31.py` found zero differences for `10_eval_base.csv` versus `eval.csv` and `10_eval_extreme.csv` versus `einstall.csv`.

### Effective settings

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

The replay driver verified the effective Calculate setting and module in each DataLoaded message. After removing just the validated identifiers, settings and summaries agreed. The fresh offline replay modules were `838e36f7-cf60-45ad-8829-0e61e068a130` for v39 and `943cdaf9-e467-4b69-b93e-e11b32292757` for v40. See `receipts/identity.log`, `v39-identity.log`, `full.log`, `v39-full.log`, `ecash.log`, `einstall.log`, `replay.log` and `installed_v31.log`.

[TradingAllowed](FastEval50K.cs#L1275) handles historical chains before the live checks. R135’s inventory, duplicate and retirement changes do not participate in evaluation trading. The [DataLoaded message](FastEval50K.cs#L1157) applies to all modes. The new alias and limit checks are in funded historical processing.

## Funded v10

With `BacktestChain=true`, `Funded=true` and `FundedVersion=10`, **all six trade and payout files matched both fresh and archived v39 files byte for byte**. The archive includes each pair with and without the `v39-` prefix, plus `v39-funded.log` and `full.log`.

| Mode | Requested end | Bars | Trades | Payouts | Result |
| --- | --- | ---: | ---: | ---: | --- |
| Strict prefix `p10` | 2020-09-09 | 465,835 | 431 | 0 | COMPLETE, exact reference prefix |
| Strict full `s10` | 2026-12-08 | 466,963 | 432 | 0 | FAILED on 2020-09-10, partial trades and payout header only |
| Diagnostic full `d10` | 2026-12-08 | 2,670,437 | 3,163 | 45 | COMPLETE with four exceptions |

Only the diagnostic run allowed flat rollover on the four missing session-end bars. The comparator verified every exception line and next trading date in order.

| Missing session end | Flat rollover |
| --- | --- |
| 2020-09-10 | 2020-09-11 |
| 2020-09-11 | 2020-09-14 |
| 2020-10-23 | 2020-10-26 |
| 2025-08-29 | 2025-09-01 |

The [trade reference](funded_chain_v10.csv) matched all 37,956 shared values. The checks use exact timestamp strings and numeric equality for side, quantity, entry and exit prices, type, account, balance after, exit reason, stop ticks and floor. The [payout reference](funded_payouts_v10.csv) matched all 180 shared values across date, account, amount and balance after. Target ticks and yardstick occur only in the strategy output. The payout day index occurs only in the reference. The strict full run remains incomplete.

### R135 §3.3 funded simulation

The long and short tests each simulated 19 completed trades with profit 4,370, reserve 2,000 and zero payouts. A final target at 20,116 long or 19,884 short added 230, bringing profit to 4,600. The disputed late limit was one tick stricter. Each transient alias contradiction was restored before the terminal report. The two final mutations were made after the last position callback. Every case checked the final status, counter and payout file.

| Evidence | v39 | v40 ordinary and instrumented |
| --- | --- | --- |
| Clean target | COMPLETE | COMPLETE |
| Matching first positive limit after execution | COMPLETE | COMPLETE |
| Stricter first positive limit after execution | COMPLETE | FAILED |
| Working alias temporarily reports quantity two | COMPLETE | FAILED |
| Working alias temporarily changes ID | COMPLETE | FAILED |
| Working alias temporarily changes signal | COMPLETE | FAILED |
| Working alias temporarily changes action | COMPLETE | FAILED |
| Target limit changes after the final position callback | COMPLETE | FAILED |
| Target type changes after the final position callback | COMPLETE | FAILED |

Each COMPLETE case wrote one simulated $500 payout and left $4,100. Each FAILED case withheld the payment and left a header-only file. Both builds withheld all **14** disputed payments and preserved all **four** clean ones. A further ten cases exercised the remaining preterminal comparisons in the same block. Both directions withheld for a changed name, instrument, nonempty OCO or nonfinite average. Both matching OCO controls completed. See `receipts/r135.log`, `v39-r135.log`, `v40-r135.log` and `hooked-r135.log`.

The [alias inspection](FastEval50K.cs#L1451) now precedes the terminal guard. The [target execution branch](FastEval50K.cs#L2598) retains the least favorable execution price and side for the [late limit comparison](FastEval50K.cs#L1494). [Day settlement](FastEval50K.cs#L1557) repeats inspection before evaluating the original conditions.

The R133 and R131 matrices each retained 20 withheld payments and two successful controls. R130 retained 22 withheld and two successful controls. **R135 §3.4 MEDIUM remains unchanged.** A synchronous historical execution inside the managed exit can precede return binding. The limitations suite reproduced that conservative refusal in both directions.

### Additional controls

| Funded preset | Strict prefix trades / payouts | Diagnostic trades / payouts | Shared-field differences |
| --- | ---: | ---: | ---: |
| 0 | 315 / 0 | 3,109 / 31 | 0 |
| 1 | 315 / 0 | 3,109 / 31 | 0 |
| 5 | 318 / 0 | 1,972 / 38 | 0 |

These presets used `../install_1214` references. Preset 1 shares preset 0's reference. All strict full runs stopped at the September 10 gap. All nine seed-42 CSVs over 1,200 synthetic dates matched v39. Evaluation produced 2,521 trades. Presets 0 and 1 each produced 1,720 trades and nine payouts, preset 5 produced 1,406 and 17, and preset 10 produced 2,024 and 13.

## Method and limits

The harness regenerated observed minutes from `../../ctx/rawV_MNQ.npz`. The driver builds 59-minute bars from 17:00 Chicago, emits missed boundaries at the next observation and models next-open fills, gaps, intrabar ordering, one-tick-through limits and liquidation or cancellation at session end. Recognized endpoints are 16:00, 08:15, 08:30, 12:00 and 12:15. Intraday gaps can remain.

The evaluation routine still assumes one delivery per historical execution. R126 §3.1 separately repeated a one-micro entry execution, then supplied a single closing fill. In both directions v39 and both v40 builds recorded ledger quantity two and suppressed the trade row. Single delivery produced one correct row. See `delivery.log` and `*-delivery.log`. The reference replays contained no such duplicate.

These builds used offline NinjaTrader substitutes. The [8.1.9.1 compiler receipt](v39_compile_receipt.txt) covers v39. Verify v40 compilation, source and DLL hashes, the loaded module and `FastEval50K v40, module <id>, Calculate=OnBarClose` independently on the installation.

For installed repetition use distinct run IDs and paths for baseline and installation queue, MNQ 12-26, one-minute Last, instrument hours, May 5, 2019 through December 8, 2026, Backtest, OnBarClose, Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Verify both effective fees, class, instrument, dates, fresh timestamps, status, missing-parameter list and strategy errors. Preserve metadata, Output, logs and CSVs for field comparisons under [R105 §§7.3–7.4](R105_twenty-fifth_review.md). Follow the [flat qualification procedure](RECOVERY.md).
