# FastPass50K v33 historical replay

**All five evaluation configurations matched v32 byte for byte.** Each comparison covered 3,853 trades and all 53,942 data fields. Funded version 10 matched the local reference across 3,163 trades and 45 payouts in the diagnostic run. The full strict run withheld settlement at the same missing session boundary as v32.

[Source](FastPass50K.cs) · [Changes](CHANGES.md) · [Scenarios](SCENARIOS.md) · [Harness and CSV receipts](v33_harness.zip) · [R122 §4](R122_twenty-ninth_review.md)

## Evaluation

The offline driver ran both compiler inputs with `BacktestChain=true`, `Funded=false`, `State.Historical`, OnBarClose, ChainStart 2019-11-25, ProfitTarget 3000, MaxMicros 40 and CostPerMicro 2. Each covered 2,670,437 primary bars and 1,965 trading dates from May 6, 2019 through December 8, 2026.

| Configuration | CSV | Trades | Accounts | Passes | Session-end cancellations | Changed rows / fields vs v32 |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Baseline | eval.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Documented extreme | extreme.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Archived queue | equeue.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Maximum cash-only | ecash.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |
| Installation queue | einstall.csv | 3,853 | 2,368 | 958 | 10 | 0 / 0 |

`replay.sh` compared each complete CSV with a fresh replay of [the untouched source](FastPass50K_v32_original.cs), the corresponding [v32 receipt](v32_harness.zip) and the other v33 settings. This includes header, row order and final newline. `compare.py` also verified all 14 columns and compared with the installed-v3 archive at `../install_1214/nt_chain_2.csv` after line-ending normalization. The common LF SHA-256 is `43e68cf7bf40c582506365d6296b4b2e083e0c76399cc727beb5fbdde9fcc937`.

The December 15 installed v31 exports provided two more controls. `installed_v31.py` checked their recorded module, settings and metadata. Baseline matched `10_eval_base.csv` and the installation queue matched `10_eval_extreme.csv`, each with zero differing fields. See `receipts/installed_v31.log`.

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

The evaluation driver verified one DataLoaded message against each executing assembly and checked it again after termination. The replay module IDs were `30171f9f-e193-4f1a-bf3d-1ac1ac5f8166` for v32 and `b3fc6647-ff2a-40d7-988f-5cb37e63bbab` for v33. The settings and summaries matched after removing only the validated build suffix. See `receipts/v32-identity.log`, `identity.log`, `v32-full.log`, `full.log`, `ecash.log`, `einstall.log` and `replay.log`.

The [historical decision](FastPass50K.cs#L784) returns before the live connection gate. Live submission, account inventory, timer settlement and live callbacks stay outside the chain engines. Shutdown changes are guarded by `!BacktestChain`. The historical signal, sizing, fill, exit, payout and CSV logic are unchanged. The [DataLoaded Print](FastPass50K.cs#L663) carries the new label.

## Funded v10

With `BacktestChain=true`, `Funded=true`, `FundedVersion=10`, all six v33 trade and payout files from the three runs below matched fresh v32 byte for byte. See `receipts/v32-funded.log` and `full.log`.

| Run | Requested through | Trades / payouts | Result |
| --- | --- | ---: | --- |
| Strict prefix, p10 | 2020-09-09 | 431 / 0 | Complete. Exact reference prefix. |
| Strict full, s10 | 2026-12-08 | Incomplete | Stopped at the incomplete 2020-09-10 session after 466,963 bars. Final settlement withheld. Payout file has only the header. |
| Diagnostic full, d10 | 2026-12-08 | 3,163 / 45 | Complete with the four documented historical data exceptions. Zero differences in shared fields. |

The diagnostic run permits flat rollover for missing session-end bars on 2020-09-10, 2020-09-11, 2020-10-23 and 2025-08-29. The harness separately checked the four exception records and rollover dates. The full match depends on these explicit diagnostic allowances.

The comparison used [funded_chain_v10.csv](funded_chain_v10.csv) and [funded_payouts_v10.csv](funded_payouts_v10.csv) in this folder. It compared every row in sequence with exact timestamp strings and numeric equality after parsing. The 12 shared trade fields are entry and exit times, side, quantity, entry and exit prices, strategy, account, balance after, exit reason, stop ticks and floor. This covers 37,956 values. Payout date, account, amount and balance after add 180 values. The strategy-only target ticks and yardstick and the reference-only payout day index have no counterpart.

| Additional funded preset | Strict prefix trades / payouts | Diagnostic trades / payouts | Shared-field differences |
| --- | ---: | ---: | ---: |
| 0 | 315 / 0 | 3,109 / 31 | 0 |
| 1 | 315 / 0 | 3,109 / 31 | 0 |
| 5 | 318 / 0 | 1,972 / 38 | 0 |

These presets used the v32 harness references under `../install_1214`. Preset 1 shares preset 0's reference. Each full strict run also stopped at the September 10 gap.

The inherited six R91 §4.2 probes reproduced the existing funded retry limitation. Reusing a cancelled FPX ID on a silent retry allowed a $500 payout. A distinct ID withheld it. Synchronous execution before managed return was refused. See `receipts/limits.log`. These results remain relevant to a funded successor.

## Method and limits

`bars.py` reads the local `../../ctx/rawV_MNQ.npz` archive and retains observed minutes. The driver builds 59-minute bars from 17:00 Chicago, emits a missed boundary on the next observation and models next-open fills, gaps, intrabar ordering, one-tick-through limits and session liquidation or cancellation. Recognized session endpoints are 16:00, 08:15, 08:30, 12:00 and 12:15. Intraday gaps can remain.

All nine seed-42 CSVs also matched fresh v32 across 1,200 synthetic dates. Evaluation produced 2,521 trades. Funded presets 0 and 1 each produced 1,720 trades and nine payouts, preset 5 produced 1,406 and 17, and preset 10 produced 2,024 and 13.

**Installed qualification remains open.** These runs used Roslyn with offline service substitutes. The [NinjaTrader 8.1.9.1 receipt](v32_compile_receipt.txt) identifies v32. For v33, verify the installed compile, source and DLL hashes, loaded module and `FastPass50K v33, module <GUID>, Calculate=OnBarClose` in each fresh Analyzer run and immediately before live startup. The offline module IDs belong only to their own builds.

Repeat the installed baseline and installation queue with distinct run IDs and output paths, MNQ 12-26, one-minute Last, instrument hours, May 5, 2019 through December 8, 2026, Backtest, OnBarClose, Standard fills, zero slippage, limit-on-touch off and Tick Replay off. Verify applied and effective settings including both fees, class, instrument, dates, fresh timestamps, successful status, empty missing-parameter list and relevant strategy errors. Preserve metadata, Output, logs and both complete CSVs. Compare all fields as in [R105 §§7.3–7.4](R105_twenty-fifth_review.md) and complete the [flat qualification procedure](RECOVERY.md).
