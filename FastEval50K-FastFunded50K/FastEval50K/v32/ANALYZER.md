# FastPass50K v32 evaluation comparison

**All five offline replays matched v31 exactly.** Each produced 3,853 trades, with zero changed fields out of 53,942. This includes the baseline, the documented extreme and the installation queue with both fee settings at 1,000,000.

[Changes](CHANGES.md) · [Scenarios](SCENARIOS.md) · [Harness and receipts](v32_harness.zip) · [R111 evaluation regression](R111_twenty-eighth_review.md)

## Historical evaluation

The driver ran `BacktestChain=true`, `Funded=false`, `State.Historical` on 2,670,437 observed primary bars across 1,965 trading dates from 6 May 2019 through 8 December 2026. ChainStart was 2019-11-25, ProfitTarget 3000, MaxMicros 40 and CostPerMicro 2.

| Run | CSV receipt | Trades | Accounts | Passes | Session-end cancellations | Differing fields vs fresh v31 / archived v31 / installed-v3 archive |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | eval.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 / 0 |
| Documented extreme | extreme.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 / 0 |
| Archived queue | equeue.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 / 0 |
| Maximum cash-only | ecash.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 / 0 |
| Installation queue | einstall.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 / 0 |

Each v32 CSV matched its corresponding fresh v31 output, its corresponding [archived receipt](v31_harness.zip) and the other four v32 CSVs byte for byte, including the header, row order and final newline. Each also matched the installed-v3 archive at `../install_1214/nt_chain_2.csv` after normalizing line endings. All 3,853 data rows in every file have 14 fields. The harness archive includes all five v32 CSVs and both versions of the settings and identity logs. The five corresponding v31 CSVs are in [the prior harness](v31_harness.zip).

The [December 15 installed v31 exports](../install_1215/) provided two further comparisons. `installed_v31.py` checked the recorded module `86c158b4-3d68-4999-ad23-4f13cb25cee2` and the saved metadata checks. After line-ending normalization, `10_eval_base.csv` matched `eval.csv` and `10_eval_extreme.csv` matched `einstall.csv`. Each had zero changed rows and zero changed fields. The installed extreme uses 1,000,000 for both fees. The separately documented extreme uses double.MaxValue for VerifiedRoundTurn and −1 for CashOnlyEntryPerMicro. See `receipts/installed_v31.log`.

The common LF-normalized SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`. The final trade in every run was

```csv
2026-12-08 09:48:00,2026-12-08 11:16:00,1,3,26538.25,26602.75,2,2368,-618.00,3,400,1200,-2000.00,508.6250
```

## Effective settings

| Property | Baseline | Documented extreme | Archived queue | Maximum cash-only | Installation queue |
| --- | --- | --- | --- | --- | --- |
| DrillOnly | false | true | true | true | true |
| DrillAccount | empty | DEMO1 | DEMO1 | DEMO1 | DEMO1 |
| DrillTimes | empty | `bad` | `99:99,abc` | `bad` | `99:99,abc` |
| DrillSide | 0 | −1 | −1 | −1 | −1 |
| DrillStopTicks / DrillTargetTicks / DrillHoldMinutes | 40 / 80 / 10 | int.MaxValue each | int.MaxValue each | int.MaxValue each | int.MaxValue each |
| VerifiedRoundTurn | −1 | double.MaxValue | 1000000 | double.MaxValue | 1000000 |
| CashOnlyEntryPerMicro | −1 | −1 | −1 | double.MaxValue | 1000000 |
| FundedVersion | 10 | 2 | 2 | 2 | 2 |
| FundedEndDate | empty | `bad` | `not-a-date` | `bad` | `not-a-date` |
| FundedDataExceptions | empty | `bad` | `x,y` | `bad` | `x,y` |

`replay.sh` compiles the two strategies separately using C# 7.3 with warnings treated as errors against offline simulated services. The driver verifies historical state, OnBarClose and the cash-only property. It requires exactly one evaluation message at DataLoaded and checks again after termination against the expected version, actual strategy assembly module ID and Calculate value. `compare.py` verifies the identity receipts and removes only the validated message suffix from summary lines. It also checks all settings and summaries against the v31 archive. No trade data are removed.

See `receipts/v31-identity.log`, `identity.log`, `v31-full.log`, `full.log`, `ecash.log`, `einstall.log` and `replay.log`. The recorded offline module IDs were `6c040566-347d-486c-952f-0ab1cbc35993` for v31 and `c7f6c179-6aa9-4334-855b-2b204b181f71` for v32. Each compilation is checked against its own executing assembly.

## Why the evaluation path stays unchanged

[TradingAllowed](FastPass50K.cs#L755) returns the historical chain decision before consulting the connection flag. [TryEnter](FastPass50K.cs#L1066) calls SubmitLive only outside chain mode. The historical execution inventory is captured [inside live submission](FastPass50K.cs#L1302) for drills. Chain callbacks return before live processing at [order](FastPass50K.cs#L1525), [position](FastPass50K.cs#L1688) and [execution](FastPass50K.cs#L1780). [SafeWatch](FastPass50K.cs#L4444) and [connection updates](FastPass50K.cs#L4541) exclude chain mode. The historical signal, sizing, fill, exit, account replacement and CSV code matches v31. The [DataLoaded Print](FastPass50K.cs#L642) identifies v32. The corresponding [live Note](FastPass50K.cs#L2639) stays immediately before startup.

## Other regression checks

In a separate synthetic check, all nine seed-42 files matched fresh v31 byte for byte across 1,200 synthetic dates. Evaluation produced 2,521 trades. Funded presets 0 and 1 each produced 1,720 trades and nine payouts, preset 5 produced 1,406 and 17, and preset 10 produced 2,024 and 13.

The historical driver reads `../../ctx/rawV_MNQ.npz`, keeps observed minutes and builds 59-minute bars from 17:00 Chicago. It emits a missed boundary on the next observation. It models next-open fills, gaps, intrabar ordering, one-tick-through limits and session liquidation or cancellation. Recognized endpoints are 16:00, 08:15, 08:30, 12:00 and 12:15. Missing intraday data remain possible.

| Funded preset | Strict prefix trades / payouts | Diagnostic trades / payouts | Diagnostic exceptions | Differing shared fields |
| --- | ---: | ---: | ---: | ---: |
| 0 | 315 / 0 | 3,109 / 31 | 4 | 0 |
| 1 | 315 / 0 | 3,109 / 31 | 4 | 0 |
| 5 | 318 / 0 | 1,972 / 38 | 4 | 0 |
| 10 | 431 / 0 | 3,163 / 45 | 4 | 0 |

The strict prefixes ended 9 September 2020. Diagnostics reached 8 December 2026 with exceptions for 10 and 11 September 2020, 23 October 2020 and 29 August 2025. The funded archive comparisons exclude target ticks, yardstick and payout model day index. Preset 1 uses the preset 0 archive.

**All four full strict funded runs withheld settlement** at the incomplete 10 September 2020 session after 466,963 bars. Each produced a header-only payout file. The six inherited [R91 §4.2](R91_eleventh_review.md) probes still show the historical funded retry limitation. Reusing a cancelled FPX ID in a silent retry allowed a $500 payout. A distinct ID withheld it. Synchronous execution before a managed exit return was refused. These limitations are outside the evaluation comparison.

## Installed qualification remains open

The offline comparison does not establish what the installed Analyzer loads. The [NinjaTrader 8.1.9.1 receipt](v31_compile_receipt.txt) covers v31. Compile the [v32 source](CHANGES.md) against the installed assemblies, verify the source and DLL snapshots and obtain the installed module version ID. For **each** fresh Analyzer run require `FastPass50K v32, module <GUID>, Calculate=OnBarClose` from DataLoaded, matching the installed module. Verify the corresponding live Note immediately before startup. Identical trades alone cannot identify a loaded build.

Run the baseline and installation queue with distinct run IDs and output paths. Use MNQ 12-26, one-minute Last, instrument hours, 5 May 2019 through 8 December 2026, Backtest, OnBarClose, Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Verify actual instrument, dates, class, base settings, ordered fresh timestamps, successful status, empty `params_missing`, applied settings and effective property-grid values, including both fee properties. Require equivalent effective readback if a property lacks a grid field. Reject relevant strategy errors in `ntlog_errors`. Preserve metadata, Output, logs and both complete CSVs. Compare every field in order as specified in [R105 §§7.3–7.4](R105_twenty-fifth_review.md).
