# FastEval50K v42 historical replay

Five fresh evaluation runs each matched all **3,853 rows and 53,942 trade fields** in the corresponding fresh and archived v41 runs. The funded v10 comparison matched **3,163 trades and 45 simulated payouts** with the four approved data exceptions. Strict full-range settlement remains unavailable.

[Source](FastEval50K.cs) · [Changes](CHANGES.md) · [Test matrix](SCENARIOS.md) · [Replay and receipts](v42_harness.zip)

## Evaluation

The offline driver rebuilt v41 from [the untouched copy](FastEval50K_v41_original.cs) and v42 from the edited source. It used `BacktestChain=true`, `State.Historical`, `Funded=false`, OnBarClose, ChainStart 2019-11-25, ProfitTarget 3000, MaxMicros 40 and CostPerMicro 2. Each run processed 2,670,437 primary bars and 1,965 trading dates from May 6, 2019 through December 8, 2026.

| Settings | Receipt | Trades | Accounts | Passes | Session-end cancellations | Changed rows / fields |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | `eval.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Documented extreme | `extreme.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Archived queue | `equeue.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Maximum cash-only | `ecash.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Installation queue | `einstall.csv` | 3,853 | 2,368 | 958 | 10 | 0 / 0 |

All five CSVs matched the v42 baseline byte for byte, including the header, row order and final newline. The LF-normalized installed v3 export also matched. The common LF SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`. The December 15 v31 base and extreme installation exports matched `eval.csv` and `einstall.csv` after verification of the module, applied inputs and metadata.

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

The driver checked each DataLoaded message and the effective settings. Summaries matched after removing the verified build text. Offline replay module IDs were `ba8256f0-fcd5-4230-9cf3-5602cad20184` for v41 and `c8d35549-e4df-4b3c-a472-c79820aa9749` for v42. See `receipts/identity.log`, `v41-identity.log`, `full.log`, `v41-full.log`, `ecash.log`, `einstall.log`, `replay.log` and `installed_v31.log`.

[TradingAllowed](FastEval50K.cs#L1928) handles historical chains before the live checks. [BacktestExecution](FastEval50K.cs#L4028) retains the v41 historical accounting. The DataLoaded identifier changed in both modes.

## Funded v10

With `BacktestChain=true`, `State.Historical`, `Funded=true` and `FundedVersion=10`, each of the six CSVs matched the corresponding fresh and archived v41 file byte for byte. The harness includes the fresh v41 files with a `v41-` prefix and the candidate files without a prefix.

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

## Controls and limits

Both R137 builds preserved all four clean simulated settlements and withheld the 16 disputed settlements. The diagnostic runs for presets 0 and 1 each matched 3,109 trades and 31 payouts. Preset 5 matched 1,972 trades and 38 payouts. The nine synthetic seed-42 CSVs also matched fresh v41.

The harness regenerated observed minutes from `../../ctx/rawV_MNQ.npz`. The driver builds 59-minute bars from 17:00 Chicago, emits missed boundaries at the next observation and models next-open fills, gaps, intrabar ordering, one-tick-through limits and liquidation or cancellation at session end. Recognized endpoints are 16:00, 08:15, 08:30, 12:00 and 12:15. Intraday gaps can remain.

The historical limitations in [R140](R140_thirty-eighth_review.md) remain outside the ordinary live work. Duplicate historical evaluation execution delivery can suppress a trade row. The funded synchronous pre-binding refusal remains reproducible. The funded historical target-limit observations about off-grid or incorrect reserved distances remain open. The new live target checks do not participate in these replays.

The driver uses offline services and recorded observations. The [installed compiler receipt](v41_compile_receipt.txt) covers v41 only. Installed v42 verification still requires the NinjaTrader assemblies, fresh DLL and source hashes and confirmation of `FastEval50K v42, module <id>, Calculate=OnBarClose` against the loaded module. No platform runs or installation changes were made.
