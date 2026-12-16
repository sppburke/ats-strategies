# FastEval50K v41 historical replay

**All five evaluation runs matched v40 across 3,853 trades and 53,942 fields each.** Funded v10 matched the reference files across 3,163 trades and 45 simulated payouts with four documented data exceptions. Without those exceptions the full-range run stopped at the first missing session end and withheld final settlement.

[Strategy](FastEval50K.cs) · [R137 §3](R137_thirty-seventh_review.md) · [Source audit](CHANGES.md) · [Scenarios](SCENARIOS.md) · [Harness and receipts](v41_harness.zip)

## Evaluation

The driver replayed [v40](FastEval50K_v40_original.cs) and v41 with `BacktestChain=true`, `Funded=false`, `State.Historical`, OnBarClose, ChainStart 2019-11-25, ProfitTarget 3000, MaxMicros 40 and CostPerMicro 2. Each run processed 2,670,437 primary bars over 1,965 trading dates from May 6, 2019 through December 8, 2026.

| Settings | Receipt | Trades | Accounts | Passes | Session-end cancellations | Changed rows / fields |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | `eval.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Documented extreme | `extreme.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Archived queue | `equeue.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Maximum cash-only | `ecash.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Installation queue | `einstall.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |

Each CSV matched the fresh v40 replay, its [archived v40 counterpart](v40_harness.zip) and the v41 baseline byte for byte. This includes header, order, all 14 fields and final newline. All five matched the LF-normalized installed-v3 file `../install_1214/nt_chain_2.csv`. Their common LF SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`.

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

The replay driver verified the effective Calculate setting and module in each DataLoaded message. After removing just the validated identifiers, settings and summaries agreed. The fresh offline replay modules were `943cdaf9-e467-4b69-b93e-e11b32292757` for v40 and `ba8256f0-fcd5-4230-9cf3-5602cad20184` for v41. See `receipts/identity.log`, `v40-identity.log`, `full.log`, `v40-full.log`, `ecash.log`, `einstall.log`, `replay.log` and `installed_v31.log`.

[TradingAllowed](FastEval50K.cs#L1350) handles historical chains before the live checks. R137’s reconciliation, inventory and retirement changes do not participate in evaluation trading. The [DataLoaded message](FastEval50K.cs#L1232) applies to all modes. The new alias, limit and tick checks apply to funded historical processing. [BacktestExecution](FastEval50K.cs#L3302) remains byte-identical to v40.

## Funded v10

With `BacktestChain=true`, `Funded=true` and `FundedVersion=10`, **all six trade and payout files matched both fresh and archived v40 files byte for byte**. The archive includes each pair with and without the `v40-` prefix, plus `v40-funded.log` and `full.log`.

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

### R137 §3.3 simulated settlement

Both ordinary and instrumented builds passed 20 groups and 102 assertions each. Each direction replayed 19 profitable trades, then opened one micro at 20,000. Before the last target, recorded profit was 4,370, reserve 2,000 and payout count zero. The normal target was 20,116 long or 19,884 short. That fill added 230. A clean settlement wrote a single 500.00 payout and left 4,100.00. Each disputed settlement in v41 returned FAILED, held the payout count at zero and left only the payout header.

| Final evidence, both directions | v40 | v41 |
| --- | --- | --- |
| Correct target | 2 paid | 2 paid |
| Correct full-fill average before terminal report | 2 paid | 2 paid |
| Working alias temporarily reports full quantity at the wrong average | 2 paid | 2 withheld |
| Nonterminal callback supplies a wrong finite full-fill average | 2 paid | 2 withheld |
| Nonterminal callback supplies NaN | 2 paid | 2 withheld |
| Temporary nonempty OCO returns to empty | 2 paid | 2 withheld |
| Temporary OCO followed by a different final group | 2 paid | 2 withheld |
| Temporary Market alias before the first positive limit | 2 paid | 2 withheld |
| Original stub Market target without a limit | 2 paid | 2 withheld |
| Execution off the quarter-point grid | 2 paid | 2 withheld |

The off-grid case improves the price by 0.125 in either direction. Pre-settlement profit was 4,600.25 and the v40 payment was 500.25. All other v40 payments were 500.00. The harness checks status, payout count, file contents and the balance for each completed payment. See `receipts/r137.log`, `v40-r137.log`, `v41-r137.log` and `hooked-r137.log`.

[FundedFillView](FastEval50K.cs#L1518) retains reported quantity and average evidence from callbacks and aliases. [Alias inspection](FastEval50K.cs#L1544) preserves first IDs and groups and checks target type. [Settlement](FastEval50K.cs#L1672) checks peak quantity, final identity and positive limits on executed targets. [The execution check](FastEval50K.cs#L2746) tests each price against TickSize. Earlier terminal, worst-price and late-limit checks remain in place.

R137's [fixture adjustment](CHANGES.md#harness-adaptations) supplied the intended limit before reporting or copying the target in eleven inherited clean cases. The R135 suite still withheld 22 disputed payments and preserved six clean outcomes. R133 and R131 each withheld 20 and completed two. R130 withheld 22 and completed two. **R137 §3.4 remains unchanged.** The limitations suite reproduced the conservative refusal in both directions when a synchronous simulated historical exit execution preceded binding of the managed return.

### Additional controls

| Funded preset | Strict prefix trades / payouts | Diagnostic trades / payouts | Shared-field differences |
| --- | ---: | ---: | ---: |
| 0 | 315 / 0 | 3,109 / 31 | 0 |
| 1 | 315 / 0 | 3,109 / 31 | 0 |
| 5 | 318 / 0 | 1,972 / 38 | 0 |

These presets used `../install_1214` references. Preset 1 shares preset 0's reference. All strict full runs stopped at the September 10 gap. All nine seed-42 CSVs over 1,200 synthetic dates matched v40. Evaluation produced 2,521 trades. Presets 0 and 1 each produced 1,720 trades and nine payouts, preset 5 produced 1,406 and 17, and preset 10 produced 2,024 and 13.

## Method and limits

The harness regenerated observed minutes from `../../ctx/rawV_MNQ.npz`. The driver builds 59-minute bars from 17:00 Chicago, emits missed boundaries at the next observation and models next-open fills, gaps, intrabar ordering, one-tick-through limits and liquidation or cancellation at session end. Recognized endpoints are 16:00, 08:15, 08:30, 12:00 and 12:15. Intraday gaps can remain.

The evaluation routine still assumes one delivery per historical execution. R126 §3.1 separately repeated a one-micro entry execution, then supplied a single closing fill. In both directions v40 and both v41 builds recorded ledger quantity two and suppressed the trade row. Single delivery produced one correct row. See `delivery.log` and `*-delivery.log`. The reference replays contained no such duplicate.

These builds used offline NinjaTrader substitutes. The [8.1.9.1 compiler receipt](v40_compile_receipt.txt) covers v40. Verify v41 compilation, source and DLL hashes, the loaded module and `FastEval50K v41, module <id>, Calculate=OnBarClose` independently on the installation.

For installed repetition use distinct run IDs and paths for baseline and installation queue, MNQ 12-26, one-minute Last, instrument hours, May 5, 2019 through December 8, 2026, Backtest, OnBarClose, Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Verify both effective fees, class, instrument, dates, fresh timestamps, status, missing-parameter list and strategy errors. Preserve metadata, Output, logs and CSVs for field comparisons under [R105 §§7.3–7.4](R105_twenty-fifth_review.md). Follow the [flat qualification procedure](RECOVERY.md).
