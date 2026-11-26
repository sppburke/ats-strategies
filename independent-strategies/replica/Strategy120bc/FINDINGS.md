# June 2026 Strategy 120b and 120c window probes

> **Native results (2026-11-25 and 2026-11-26).** NinjaTrader 8.1.9.1 ran both classes on all 188 windows. In 187 the class's trades before the keyed stop bar equal the keyed rows in every exported field and its next fill is stamped on the stop bar (a timing match: the keyed log does not show that position's side); NinjaTrader's own daily bars also settle the three windows the local approximation below missed. The 188th (120c, July 2019) showed no keyed stop or trade on its first run; repeated on 2026-11-26 with the same settings, the keyed build stopped at the July 18 10:00 bar after one completed row, which the class matches. See *Native verification* in [Strategy120bcIndep.md](../../Strategy120bcIndep.md).

**Verdict: partial.** The data favor a classifier based on whether DoubleStochastics K is rising on the last completed daily price bar. The best intraday proxy matches **65/66 exported trades** on entry/exit time, direction, price and exit name, **185/187 logged stop bars**, and **184/187 prefixes** on both. Three logged windows have a residual and one 120c window has an empty error log. The independent sources use NinjaTrader's provider daily bars.

## What the keyed runs establish

| Observation | 120b | 120c |
|---|---:|---:|
| Monthly windows | 94 | 94 |
| Windows with exported rows | 17 | 29 |
| Completed rows | 25 long | 19 long, 22 short |
| Rows filled and exited on the same bar, all by profit target | 25 | 41 |
| Windows with the overload error | 94 | 93 |
| Logged bar range | 270–505 | 270–360 |
| Logged stops at 10:00 CT | 72 | 72 |
| Logged stops at Sunday 19:00 CT | 22 | 21 |

The Analyzer summary says zero trades for every probe. The exported CSV rows are the record of completed trades. All 44 longs match the full native 120a audit row field for field when the local trade number is disregarded. The archive's native 120a clone export has the same SHA-256 as that audit export. Nineteen of the 22 shorts occur at a timestamp when the full 120a audit was long. The other three appear while the two strategies have different histories. Neither keyed variant's first completed entry is the first 120a fill when the same start is used, because the independent 120a starts trading immediately. The per-window ledger contains the local 120a first trade, its fills through the keyed cutoff, the observed keyed rows and inferred b skips. The audit lookup is a cross-check from a long window, so its position history can differ from the freshly started local baseline. [All 188 windows](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/windows.csv) · [Full comparison data](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/RESULT.json)

The keyed exception names the parameterless `BarsSinceEntryExecution()` call in a multi-series context. The logs agree with failure in the holding-period path on the **first entry fill bar whose position remains open** at `OnBarUpdate`. Same-bar target fills leave the strategy flat when that path would run. Under the known side, every 120b logged stop bar would leave a long open under the local bracket. Every 120c stop has at least one side that remains open. The local bar range rules out one side on 23 of 93 c stops. On the other 70, a stop alone supplies no direction label. Delaying the simulated error to the next bar matches zero logged stops. [Mechanics scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/followup_scores.csv)

In the January 2019 probe and full-window November 17 audit, both variants export the January 18 long. The short and long ATR brackets reproduce the entry and target prices of every observed row when fed its observed side. These are direct tests of fills and sizing, independent of the classifier. The full per-window rows in `RESULT.json` are the native parity targets. The Python scores compare times, side, prices and exit reason. Every row reports quantity one, zero commission, zero MAE and MFE equal to profit. The native Analyzer export bytes and excursion calculations remain unverified for b/c.

## Classifier and schedule

- **Output and input.** The strongest reading uses the final K plot of the open indicator on OHLC price input, period 10. It compares the two most recent completed daily values. A falling K is bad for a planned long. Strict and inclusive falling comparisons tie in the replay. The implementation uses non-rising K, following the open Strategy 6 precedent for `IsRising(K) == false`. Primary-bar K, scalar close stochastic, component stages, level tests and forming daily bars score lower. [Classifier scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/classifier_scores.csv)
- **Warmup.** With period 10 the first 12 ETH sessions complete without a fill. Reserving the warmup closing calendar date yields the correct first 120c fill bar in all 93 runs with a recorded stop. Letting the strategy start immediately on session 13 without reserving that date yields 14/93. A guard that begins on the last primary bar of session 12 and spends its calendar date is observationally equivalent on these probes. [Warmup scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/warmup_scores.csv) · [First-fill scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/warmup_first_entry.csv)
- **Suppression and reversal.** 120b consumes the candidate calendar date when it suppresses an entry. Permitting later retries yields 53/94 joint matches on the basic ETH K proxy, versus 84/94 with date consumption. 120c flips the candidate side even though the panel's starting `EnableShort` is false. Both variants use the 120a time gate. A narrower cash-open check that also allows evening entries ties on the censored evidence. The candidate retains the 120a gate on later bars.
- **Daily price source.** The archive's NT8 notes say provider daily bars use ETH and can carry settlement prices as closes. ETH aggregation from intraday data gets 174/187 joint matches. Keeping ETH highs/lows and replacing the 16:00 CT close with the 15:00 CT last trade increases this to 183/187. Using the high/low midpoint or typical price of the five-minute bar ending at 15:00 gives 184/187. Both constructions estimate settlement from intraday prices. The archive contains no matching provider Day(1) dump or exchange settlement time series. The slope interpretation also reproduces 408 of 411 directional decisions constrained by the exported rows, inferred b skips and stops with only one viable direction. [Follow-up scores](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/followup_scores.csv) · [Daily-bar notes](../../../../ats-strategies-backtests/2026-11-17/data/diagnosis/ntdocs.md) · [Archived settlement-clock source](../../../../ats-strategies-backtests/2026-11-17/tools/analysis/capacity_liquidity.py#L169)

A window is indexed by ETH trading date. For example, the February window may include the first evening bar stamped January 31. Mapping the logged index from a calendar-midnight start usually misaligns the entry fills. The full-span five-minute dump and stitched one-minute dumps give the same score on the daily slope and both settlement proxy constructions they share. [Bar inputs and settings](analysis/inputs.py)

## Differences using the settlement proxy

| Probe | Keyed observation | Replay difference |
|---|---|---|
| `120b_w202112` | Long targets on December 22 and 23 before bar 392. | The proxy slope falls 0.477 K points before December 22, suppressing that trade. The second trade and stop agree. |
| `120b_w202209` | No rows. A Sunday evening fill on September 25 remains open at bar 388. | The proxy K falls from 0.647 to 0.323 and skips that date. It first fills September 28 at bar 449. |
| `120b_w202510` | No rows. First fill stays open October 17 at bar 292. | The proxy slope falls 0.796 K points, suppressing October 17. It first fills October 19 at bar 300. |
| `120c_w201907` | No rows and no logged stop in either the metadata or probe log. | The proxy predicts a July 17 short target before a July 18 failure at bar 308. The available record leaves the cutoff unknown. |

Using the native Day(1) series tests these differences without date exceptions. A native comparison must also resolve exact daily visibility, K ties, and full behavior after the first surviving fill. The independent code continues with ATR, session close and a repaired five-bar exit. The five-bar exit and alternate panel settings cannot be inferred from these censored prefixes.

## Reproduce

From this directory, run Python 3.10 or later with standard-library modules only. The inputs are read from the local archive and only the outputs in this working directory are regenerated.

```sh
python3 -B analysis/score.py
python3 -B analysis/followup.py
python3 -B analysis/census.py
python3 -B analysis/result.py
```

`RESULT.json` gives each native prefix target in the 16-column order of the source export, the local proxy's actual pre-cutoff forecast, and the full-window proxy trade counts including the five-bar time exit. The full-window counts project the uncensored candidate. The local replay has coarser fills than the native engine and uses the last available intraday minute on November 13, 2026 for the final partial input bar.

## Score ledger

**813 readings scored** across the three score tables.

The [fixed readings](analysis/READINGS.md) cover the classifier battery, price-source and mechanics follow-ups, and warmup guards. Each reading is scored over 94 windows per variant. In the ledger below, **joint** means exact normalized completed rows and the logged stopping bar, **stops** means the bar index alone and **rows** is the number of observed trades matched. There are 94 known b stop bars and 93 known c stop bars. The missing c stop receives no joint or stop credit. The CSVs also give entry and count scores, extra projected rows, and empty-window matches.

<details>
<summary>Classifier readings (770)</summary>

[Full CSV](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/classifier_scores.csv)

| Reading | 120b joint / stops / rows | 120c joint / stops / rows |
|---|---:|---:|
| `daily-prev.ohlc.K<=prev` | 84 / 85 / 23 | 90 / 90 / 39 |
| `daily-prev.ohlc.K<prev` | 84 / 85 / 23 | 90 / 90 / 39 |
| `daily-prev.close.K<=prev` | 65 / 70 / 22 | 84 / 84 / 33 |
| `daily-prev.close.K<prev` | 65 / 70 / 22 | 84 / 84 / 33 |
| `daily-prev.ohlc.p2<=prev` | 56 / 60 / 21 | 86 / 86 / 36 |
| `daily-prev.ohlc.p2<prev` | 56 / 60 / 21 | 86 / 86 / 36 |
| `daily-prev.close.p2<=prev` | 55 / 59 / 20 | 86 / 86 / 35 |
| `daily-prev.close.p2<prev` | 55 / 59 / 20 | 86 / 86 / 35 |
| `daily-prev.ohlc.p3<10` | 57 / 59 / 20 | 82 / 83 / 33 |
| `daily-prev.ohlc.p3<=10` | 57 / 59 / 20 | 82 / 83 / 33 |
| `daily-prev.ohlc.p3<=prev` | 50 / 56 / 18 | 84 / 84 / 33 |
| `daily-partial.close.p3<10` | 53 / 55 / 22 | 81 / 81 / 34 |
| `daily-partial.close.p3<=10` | 53 / 55 / 22 | 81 / 81 / 34 |
| `daily-partial.ohlc.p3<10` | 51 / 54 / 21 | 82 / 83 / 33 |
| `daily-partial.ohlc.p3<=10` | 51 / 54 / 21 | 82 / 83 / 33 |
| `daily-partial.close.p3<50` | 44 / 47 / 19 | 87 / 87 / 36 |
| `daily-partial.close.p3<=50` | 44 / 47 / 19 | 87 / 87 / 36 |
| `daily-prev.close.p1<10` | 54 / 55 / 23 | 77 / 78 / 24 |
| `daily-prev.close.p1<=10` | 54 / 55 / 23 | 77 / 78 / 24 |
| `daily-current-diagnostic.close.p3<10` | 48 / 51 / 21 | 82 / 82 / 35 |
| `daily-current-diagnostic.close.p3<=10` | 48 / 51 / 21 | 82 / 82 / 35 |
| `daily-current-diagnostic.close.p3<50` | 44 / 44 / 22 | 86 / 86 / 38 |
| `daily-current-diagnostic.close.p3<=50` | 44 / 44 / 22 | 86 / 86 / 38 |
| `daily-current-diagnostic.ohlc.p3<10` | 46 / 51 / 20 | 83 / 84 / 35 |
| `daily-current-diagnostic.ohlc.p3<=10` | 46 / 51 / 20 | 83 / 84 / 35 |
| `daily-prev.close.p3<10` | 52 / 56 / 21 | 77 / 78 / 27 |
| `daily-prev.close.p3<=10` | 52 / 56 / 21 | 77 / 78 / 27 |
| `daily-partial.ohlc.K<=prev` | 46 / 52 / 18 | 82 / 82 / 33 |
| `daily-partial.ohlc.K<prev` | 46 / 52 / 18 | 82 / 82 / 33 |
| `daily-prev.close.p3<=prev` | 45 / 50 / 17 | 83 / 83 / 32 |
| `daily-current-diagnostic.ohlc.p3<50` | 41 / 42 / 21 | 86 / 86 / 39 |
| `daily-current-diagnostic.ohlc.p3<=50` | 41 / 42 / 21 | 86 / 86 / 39 |
| `daily-current-diagnostic.close.K<10` | 49 / 50 / 20 | 77 / 78 / 27 |
| `daily-current-diagnostic.close.K<=10` | 49 / 50 / 20 | 77 / 78 / 27 |
| `daily-partial.close.p1<50` | 42 / 42 / 21 | 84 / 84 / 36 |
| `daily-partial.close.p1<=50` | 42 / 42 / 21 | 84 / 84 / 36 |
| `daily-partial.ohlc.p3<50` | 41 / 46 / 18 | 84 / 84 / 36 |
| `daily-partial.ohlc.p3<=50` | 41 / 46 / 18 | 84 / 84 / 36 |
| `daily-partial.ohlc.K<10` | 48 / 49 / 20 | 77 / 78 / 26 |
| `daily-partial.ohlc.K<=10` | 48 / 49 / 20 | 77 / 78 / 26 |
| `daily-partial.close.K<=prev` | 40 / 43 / 20 | 84 / 84 / 37 |
| `daily-partial.close.K<prev` | 40 / 43 / 20 | 84 / 84 / 37 |
| `daily-partial.close.p1<10` | 46 / 48 / 22 | 78 / 78 / 29 |
| `daily-partial.close.p1<=10` | 46 / 48 / 22 | 78 / 78 / 29 |
| `daily-current-diagnostic.close.p2<10` | 49 / 50 / 21 | 75 / 76 / 24 |
| `daily-current-diagnostic.close.p2<=10` | 49 / 50 / 21 | 75 / 76 / 24 |
| `daily-current-diagnostic.ohlc.K<10` | 46 / 48 / 20 | 77 / 78 / 26 |
| `daily-current-diagnostic.ohlc.K<=10` | 46 / 48 / 20 | 77 / 78 / 26 |
| `daily-prev.ohlc.p1<50` | 42 / 44 / 19 | 81 / 81 / 30 |
| `daily-prev.ohlc.p1<=50` | 42 / 44 / 19 | 81 / 81 / 30 |
| `daily-partial.close.K<10` | 48 / 49 / 19 | 75 / 76 / 25 |
| `daily-partial.close.K<=10` | 48 / 49 / 19 | 75 / 76 / 25 |
| `daily-prev.ohlc.p1<10` | 49 / 50 / 20 | 74 / 75 / 22 |
| `daily-prev.ohlc.p1<=10` | 49 / 50 / 20 | 74 / 75 / 22 |
| `daily-prev.ohlc.p3<prev` | 43 / 50 / 19 | 79 / 79 / 29 |
| `daily-partial.close.K<50` | 38 / 43 / 18 | 84 / 84 / 33 |
| `daily-partial.close.K<=50` | 38 / 43 / 18 | 84 / 84 / 33 |
| `daily-current-diagnostic.close.K<50` | 38 / 41 / 20 | 84 / 84 / 35 |
| `daily-current-diagnostic.close.K<=50` | 38 / 41 / 20 | 84 / 84 / 35 |
| `daily-partial.ohlc.p1<50` | 41 / 42 / 19 | 81 / 81 / 30 |
| `daily-partial.ohlc.p1<=50` | 41 / 42 / 19 | 81 / 81 / 30 |
| `daily-partial.close.p2<10` | 47 / 48 / 21 | 74 / 75 / 23 |
| `daily-partial.close.p2<=10` | 47 / 48 / 21 | 74 / 75 / 23 |
| `daily-current-diagnostic.close.K<=prev` | 36 / 42 / 18 | 84 / 84 / 37 |
| `daily-current-diagnostic.close.K<prev` | 36 / 42 / 18 | 84 / 84 / 37 |
| `daily-prev.ohlc.K<10` | 46 / 47 / 19 | 74 / 75 / 24 |
| `daily-prev.ohlc.K<=10` | 46 / 47 / 19 | 74 / 75 / 24 |
| `daily-prev.close.p2<10` | 46 / 47 / 19 | 74 / 75 / 22 |
| `daily-prev.close.p2<=10` | 46 / 47 / 19 | 74 / 75 / 22 |
| `daily-prev2.close.p2<=prev` | 39 / 46 / 17 | 80 / 82 / 29 |
| `daily-prev2.close.p2<prev` | 39 / 46 / 17 | 80 / 82 / 29 |
| `daily-current-diagnostic.close.p1<50` | 37 / 37 / 20 | 82 / 82 / 36 |
| `daily-current-diagnostic.close.p1<=50` | 37 / 37 / 20 | 82 / 82 / 36 |
| `daily-current-diagnostic.ohlc.K<=prev` | 33 / 42 / 19 | 85 / 85 / 38 |
| `daily-current-diagnostic.ohlc.K<prev` | 33 / 42 / 19 | 85 / 85 / 38 |
| `daily-current-diagnostic.ohlc.K<50` | 35 / 39 / 18 | 83 / 83 / 33 |
| `daily-current-diagnostic.ohlc.K<=50` | 35 / 39 / 18 | 83 / 83 / 33 |
| `daily-current-diagnostic.close.p1<10` | 41 / 44 / 19 | 77 / 77 / 30 |
| `daily-current-diagnostic.close.p1<=10` | 41 / 44 / 19 | 77 / 77 / 30 |
| `daily-prev2.ohlc.p3<10` | 42 / 43 / 19 | 76 / 77 / 27 |
| `daily-prev2.ohlc.p3<=10` | 42 / 43 / 19 | 76 / 77 / 27 |
| `daily-current-diagnostic.ohlc.p2<10` | 46 / 47 / 19 | 72 / 73 / 20 |
| `daily-current-diagnostic.ohlc.p2<=10` | 46 / 47 / 19 | 72 / 73 / 20 |
| `daily-prev.close.K<10` | 46 / 47 / 19 | 72 / 73 / 20 |
| `daily-prev.close.K<=10` | 46 / 47 / 19 | 72 / 73 / 20 |
| `daily-partial.ohlc.p1<10` | 46 / 46 / 19 | 72 / 73 / 22 |
| `daily-partial.ohlc.p1<=10` | 46 / 46 / 19 | 72 / 73 / 22 |
| `daily-prev2.close.p2<10` | 44 / 44 / 19 | 74 / 75 / 22 |
| `daily-prev2.close.p2<=10` | 44 / 44 / 19 | 74 / 75 / 22 |
| `daily-partial.ohlc.p2<10` | 46 / 46 / 19 | 72 / 73 / 20 |
| `daily-partial.ohlc.p2<=10` | 46 / 46 / 19 | 72 / 73 / 20 |
| `daily-prev2.ohlc.p2<=prev` | 40 / 47 / 16 | 77 / 79 / 28 |
| `daily-prev2.ohlc.p2<prev` | 40 / 47 / 16 | 77 / 79 / 28 |
| `daily-current-diagnostic.ohlc.p1<10` | 44 / 47 / 19 | 73 / 74 / 24 |
| `daily-current-diagnostic.ohlc.p1<=10` | 44 / 47 / 19 | 73 / 74 / 24 |
| `daily-prev.close.p1<50` | 38 / 41 / 18 | 79 / 79 / 28 |
| `daily-prev.close.p1<=50` | 38 / 41 / 18 | 79 / 79 / 28 |
| `daily-prev2.close.p1<10` | 42 / 44 / 19 | 75 / 76 / 24 |
| `daily-prev2.close.p1<=10` | 42 / 44 / 19 | 75 / 76 / 24 |
| `daily-partial.ohlc.p2<50` | 38 / 40 / 18 | 79 / 79 / 29 |
| `daily-partial.ohlc.p2<=50` | 38 / 40 / 18 | 79 / 79 / 29 |
| `primary-prior.ohlc.p2>90` | 44 / 45 / 18 | 73 / 74 / 19 |
| `primary-prior.ohlc.p2>=90` | 44 / 45 / 18 | 73 / 74 / 19 |
| `daily-current-diagnostic.ohlc.p1<50` | 35 / 36 / 20 | 82 / 82 / 34 |
| `daily-current-diagnostic.ohlc.p1<=50` | 35 / 36 / 20 | 82 / 82 / 34 |
| `daily-prev.ohlc.p2<10` | 45 / 45 / 19 | 72 / 73 / 20 |
| `daily-prev.ohlc.p2<=10` | 45 / 45 / 19 | 72 / 73 / 20 |
| `daily-partial.ohlc.K<50` | 33 / 38 / 17 | 83 / 83 / 33 |
| `daily-partial.ohlc.K<=50` | 33 / 38 / 17 | 83 / 83 / 33 |
| `daily-prev.close.p3<50` | 37 / 42 / 17 | 79 / 79 / 27 |
| `daily-prev.close.p3<=50` | 37 / 42 / 17 | 79 / 79 / 27 |
| `daily-prev.close.p3<prev` | 36 / 41 / 15 | 80 / 80 / 28 |
| `daily-partial.close.p2<50` | 38 / 42 / 17 | 78 / 78 / 27 |
| `daily-partial.close.p2<=50` | 38 / 42 / 17 | 78 / 78 / 27 |
| `daily-prev2.close.K<10` | 44 / 44 / 19 | 72 / 73 / 20 |
| `daily-prev2.close.K<=10` | 44 / 44 / 19 | 72 / 73 / 20 |
| `control.-.good` | 45 / 45 / 19 | 71 / 72 / 19 |
| `daily-prev2.ohlc.p2<10` | 45 / 45 / 19 | 71 / 72 / 19 |
| `daily-prev2.ohlc.p2<=10` | 45 / 45 / 19 | 71 / 72 / 19 |
| `daily-partial.close.p2<=prev` | 34 / 39 / 18 | 81 / 81 / 34 |
| `daily-partial.close.p2<prev` | 34 / 39 / 18 | 81 / 81 / 34 |
| `daily-prev2.ohlc.p1<10` | 44 / 45 / 19 | 71 / 72 / 22 |
| `daily-prev2.ohlc.p1<=10` | 44 / 45 / 19 | 71 / 72 / 22 |
| `primary.ohlc.p2>90` | 44 / 45 / 18 | 71 / 72 / 18 |
| `primary.ohlc.p2>=90` | 44 / 45 / 18 | 71 / 72 / 18 |
| `primary.ohlc.p2<10` | 44 / 44 / 19 | 71 / 72 / 20 |
| `primary.ohlc.p2<=10` | 44 / 44 / 19 | 71 / 72 / 20 |
| `daily-prev2.close.K<=prev` | 35 / 40 / 17 | 79 / 81 / 28 |
| `daily-prev2.close.K<prev` | 35 / 40 / 17 | 79 / 81 / 28 |
| `daily-prev.ohlc.p3<50` | 35 / 40 / 17 | 79 / 80 / 28 |
| `daily-prev.ohlc.p3<=50` | 35 / 40 / 17 | 79 / 80 / 28 |
| `daily-current-diagnostic.ohlc.p2<50` | 36 / 37 / 19 | 78 / 78 / 29 |
| `daily-current-diagnostic.ohlc.p2<=50` | 36 / 37 / 19 | 78 / 78 / 29 |
| `daily-prev2.ohlc.p3<=prev` | 37 / 44 / 15 | 76 / 78 / 28 |
| `daily-prev2.ohlc.K<=prev` | 36 / 43 / 15 | 77 / 78 / 27 |
| `daily-prev2.ohlc.K<prev` | 36 / 43 / 15 | 77 / 78 / 27 |
| `daily-prev.ohlc.p1<=prev` | 35 / 40 / 14 | 78 / 78 / 25 |
| `daily-prev.ohlc.p1<prev` | 35 / 40 / 14 | 78 / 78 / 25 |
| `daily-current-diagnostic.close.p2<50` | 35 / 36 / 18 | 78 / 78 / 30 |
| `daily-current-diagnostic.close.p2<=50` | 35 / 36 / 18 | 78 / 78 / 30 |
| `daily-prev2.ohlc.K<10` | 41 / 41 / 19 | 72 / 73 / 20 |
| `daily-prev2.ohlc.K<=10` | 41 / 41 / 19 | 72 / 73 / 20 |
| `daily-prev2.close.p3<prev` | 37 / 46 / 17 | 75 / 77 / 22 |
| `daily-prev2.close.p1<prev` | 39 / 44 / 17 | 73 / 75 / 23 |
| `daily-partial.ohlc.p3<90` | 29 / 33 / 13 | 83 / 83 / 34 |
| `daily-partial.ohlc.p3<=90` | 29 / 33 / 13 | 83 / 83 / 34 |
| `daily-prev2.close.p3<10` | 39 / 40 / 18 | 73 / 74 / 22 |
| `daily-prev2.close.p3<=10` | 39 / 40 / 18 | 73 / 74 / 22 |
| `daily-prev.close.p1<=prev` | 32 / 37 / 12 | 79 / 79 / 26 |
| `primary.ohlc.p1<10` | 41 / 44 / 17 | 70 / 71 / 18 |
| `primary.ohlc.p1<=10` | 41 / 44 / 17 | 70 / 71 / 18 |
| `primary-prior.ohlc.p2<10` | 41 / 41 / 19 | 70 / 71 / 20 |
| `primary-prior.ohlc.p2<=10` | 41 / 41 / 19 | 70 / 71 / 20 |
| `daily-prev.close.p1<prev` | 32 / 41 / 14 | 78 / 78 / 28 |
| `daily-prev2.ohlc.p3<prev` | 38 / 45 / 17 | 72 / 74 / 22 |
| `daily-prev.ohlc.p2<50` | 34 / 35 / 18 | 76 / 77 / 25 |
| `daily-prev.ohlc.p2<=50` | 34 / 35 / 18 | 76 / 77 / 25 |
| `primary.ohlc.K>90` | 38 / 39 / 18 | 72 / 73 / 18 |
| `primary.ohlc.K>=90` | 38 / 39 / 18 | 72 / 73 / 18 |
| `daily-partial.ohlc.p2<=prev` | 31 / 38 / 15 | 78 / 78 / 30 |
| `daily-partial.ohlc.p2<prev` | 31 / 38 / 15 | 78 / 78 / 30 |
| `primary.close.p2<10` | 40 / 43 / 17 | 69 / 70 / 19 |
| `primary.close.p2<=10` | 40 / 43 / 17 | 69 / 70 / 19 |
| `primary-prior.ohlc.p1>90` | 40 / 43 / 14 | 69 / 70 / 14 |
| `primary-prior.ohlc.p1>=90` | 40 / 43 / 14 | 69 / 70 / 14 |
| `primary-prior.close.p2>90` | 40 / 42 / 16 | 69 / 70 / 18 |
| `primary-prior.close.p2>=90` | 40 / 42 / 16 | 69 / 70 / 18 |
| `primary.ohlc.p1>90` | 39 / 41 / 17 | 70 / 71 / 17 |
| `primary.ohlc.p1>=90` | 39 / 41 / 17 | 70 / 71 / 17 |
| `primary.close.p2>90` | 39 / 41 / 17 | 69 / 70 / 16 |
| `primary.close.p2>=90` | 39 / 41 / 17 | 69 / 70 / 16 |
| `daily-prev.close.p2<50` | 34 / 36 / 16 | 74 / 74 / 23 |
| `daily-prev.close.p2<=50` | 34 / 36 / 16 | 74 / 74 / 23 |
| `primary-prior.ohlc.K>90` | 35 / 36 / 17 | 73 / 74 / 19 |
| `primary-prior.ohlc.K>=90` | 35 / 36 / 17 | 73 / 74 / 19 |
| `daily-current-diagnostic.close.p2<=prev` | 28 / 35 / 16 | 79 / 79 / 34 |
| `daily-current-diagnostic.close.p2<prev` | 28 / 35 / 16 | 79 / 79 / 34 |
| `primary-prior.ohlc.p1<10` | 37 / 37 / 19 | 70 / 71 / 22 |
| `primary-prior.ohlc.p1<=10` | 37 / 37 / 19 | 70 / 71 / 22 |
| `daily-prev2.close.p3<=prev` | 29 / 36 / 15 | 77 / 79 / 28 |
| `daily-current-diagnostic.ohlc.p3<90` | 25 / 30 / 12 | 81 / 81 / 32 |
| `daily-current-diagnostic.ohlc.p3<=90` | 25 / 30 / 12 | 81 / 81 / 32 |
| `daily-prev2.ohlc.p1<50` | 32 / 34 / 17 | 74 / 75 / 24 |
| `daily-prev2.ohlc.p1<=50` | 32 / 34 / 17 | 74 / 75 / 24 |
| `primary.close.K>90` | 35 / 38 / 16 | 70 / 71 / 14 |
| `primary.close.K>=90` | 35 / 38 / 16 | 70 / 71 / 14 |
| `primary-prior.ohlc.p3>90` | 34 / 36 / 14 | 71 / 72 / 15 |
| `primary-prior.ohlc.p3>=90` | 34 / 36 / 14 | 71 / 72 / 15 |
| `daily-prev2.ohlc.K>90` | 35 / 36 / 15 | 70 / 71 / 18 |
| `daily-prev2.ohlc.K>=90` | 35 / 36 / 15 | 70 / 71 / 18 |
| `daily-prev2.close.p1<=prev` | 31 / 37 / 12 | 73 / 75 / 23 |
| `daily-prev.ohlc.K<50` | 27 / 33 / 12 | 77 / 78 / 27 |
| `daily-prev.ohlc.K<=50` | 27 / 33 / 12 | 77 / 78 / 27 |
| `daily-partial.close.p3<90` | 25 / 31 / 12 | 79 / 79 / 31 |
| `daily-partial.close.p3<=90` | 25 / 31 / 12 | 79 / 79 / 31 |
| `daily-current-diagnostic.close.p1<90` | 26 / 30 / 14 | 78 / 78 / 30 |
| `daily-current-diagnostic.close.p1<=90` | 26 / 30 / 14 | 78 / 78 / 30 |
| `daily-current-diagnostic.ohlc.p2>90` | 36 / 37 / 13 | 68 / 69 / 13 |
| `daily-current-diagnostic.ohlc.p2>=90` | 36 / 37 / 13 | 68 / 69 / 13 |
| `daily-prev2.ohlc.p2>90` | 33 / 33 / 16 | 71 / 72 / 21 |
| `daily-prev2.ohlc.p2>=90` | 33 / 33 / 16 | 71 / 72 / 21 |
| `daily-partial.close.p1<90` | 26 / 32 / 9 | 77 / 77 / 27 |
| `daily-partial.close.p1<=90` | 26 / 32 / 9 | 77 / 77 / 27 |
| `daily-prev.ohlc.p3<90` | 21 / 24 / 11 | 82 / 82 / 32 |
| `daily-prev.ohlc.p3<=90` | 21 / 24 / 11 | 82 / 82 / 32 |
| `daily-prev2.ohlc.p1<=prev` | 32 / 42 / 12 | 70 / 72 / 22 |
| `daily-prev2.ohlc.p1<prev` | 32 / 42 / 12 | 70 / 72 / 22 |
| `daily-prev.close.p1<90` | 23 / 29 / 10 | 79 / 79 / 27 |
| `daily-prev.close.p1<=90` | 23 / 29 / 10 | 79 / 79 / 27 |
| `primary-prior.close.K>50` | 31 / 35 / 9 | 71 / 72 / 17 |
| `primary-prior.close.K>=50` | 31 / 35 / 9 | 71 / 72 / 17 |
| `primary-prior.close.K>90` | 30 / 33 / 16 | 72 / 73 / 17 |
| `primary-prior.close.K>=90` | 30 / 33 / 16 | 72 / 73 / 17 |
| `primary-prior.close.p3>90` | 32 / 35 / 14 | 70 / 71 / 14 |
| `primary-prior.close.p3>=90` | 32 / 35 / 14 | 70 / 71 / 14 |
| `primary.close.p1<10` | 33 / 41 / 13 | 68 / 69 / 21 |
| `primary.close.p1<=10` | 33 / 41 / 13 | 68 / 69 / 21 |
| `daily-prev.close.K<50` | 27 / 33 / 13 | 74 / 74 / 23 |
| `daily-prev.close.K<=50` | 27 / 33 / 13 | 74 / 74 / 23 |
| `primary-prior.ohlc.p3>50` | 30 / 34 / 13 | 71 / 72 / 15 |
| `primary-prior.ohlc.p3>=50` | 30 / 34 / 13 | 71 / 72 / 15 |
| `primary-prior.ohlc.K>50` | 30 / 32 / 11 | 71 / 72 / 19 |
| `primary-prior.ohlc.K>=50` | 30 / 32 / 11 | 71 / 72 / 19 |
| `daily-current-diagnostic.close.p3<prev` | 28 / 30 / 16 | 73 / 73 / 25 |
| `daily-partial.close.p3<prev` | 27 / 29 / 16 | 74 / 74 / 25 |
| `daily-prev2.close.p2>90` | 30 / 30 / 14 | 71 / 72 / 19 |
| `daily-prev2.close.p2>=90` | 30 / 30 / 14 | 71 / 72 / 19 |
| `primary-prior.close.p3>50` | 30 / 33 / 12 | 70 / 71 / 15 |
| `primary-prior.close.p3>=50` | 30 / 33 / 12 | 70 / 71 / 15 |
| `primary-prior.close.p1>90` | 34 / 37 / 13 | 66 / 67 / 13 |
| `primary-prior.close.p1>=90` | 34 / 37 / 13 | 66 / 67 / 13 |
| `daily-partial.ohlc.p3<prev` | 28 / 30 / 14 | 72 / 72 / 20 |
| `daily-current-diagnostic.ohlc.p2<=prev` | 23 / 33 / 13 | 76 / 76 / 31 |
| `daily-current-diagnostic.ohlc.p2<prev` | 23 / 33 / 13 | 76 / 76 / 31 |
| `daily-current-diagnostic.close.p3<90` | 21 / 28 / 13 | 78 / 78 / 29 |
| `daily-current-diagnostic.close.p3<=90` | 21 / 28 / 13 | 78 / 78 / 29 |
| `daily-partial.close.p3<=prev` | 23 / 29 / 14 | 76 / 76 / 30 |
| `primary-prior.close.K<10` | 33 / 37 / 17 | 66 / 68 / 19 |
| `primary-prior.close.K<=10` | 33 / 37 / 17 | 66 / 68 / 19 |
| `daily-prev.ohlc.p1<90` | 21 / 25 / 9 | 78 / 78 / 28 |
| `daily-prev.ohlc.p1<=90` | 21 / 25 / 9 | 78 / 78 / 28 |
| `primary.close.p1<=prev` | 26 / 28 / 8 | 73 / 74 / 21 |
| `daily-prev2.ohlc.p2<50` | 28 / 29 / 16 | 71 / 72 / 22 |
| `daily-prev2.ohlc.p2<=50` | 28 / 29 / 16 | 71 / 72 / 22 |
| `daily-prev.close.p2>90` | 30 / 31 / 12 | 69 / 70 / 16 |
| `daily-prev.close.p2>=90` | 30 / 31 / 12 | 69 / 70 / 16 |
| `daily-prev2.ohlc.p3<50` | 26 / 31 / 11 | 72 / 73 / 22 |
| `daily-prev2.ohlc.p3<=50` | 26 / 31 / 11 | 72 / 73 / 22 |
| `primary.ohlc.p3>90` | 29 / 34 / 16 | 69 / 70 / 16 |
| `primary.ohlc.p3>=90` | 29 / 34 / 16 | 69 / 70 / 16 |
| `primary-prior.close.p2<10` | 32 / 36 / 16 | 66 / 67 / 16 |
| `primary-prior.close.p2<=10` | 32 / 36 / 16 | 66 / 67 / 16 |
| `primary.ohlc.p3<prev` | 30 / 33 / 11 | 68 / 69 / 17 |
| `daily-prev2.close.p2<50` | 27 / 29 / 14 | 71 / 72 / 20 |
| `daily-prev2.close.p2<=50` | 27 / 29 / 14 | 71 / 72 / 20 |
| `primary.close.p3<prev` | 30 / 32 / 13 | 68 / 69 / 20 |
| `daily-current-diagnostic.close.K>90` | 30 / 32 / 11 | 68 / 69 / 14 |
| `daily-current-diagnostic.close.K>=90` | 30 / 32 / 11 | 68 / 69 / 14 |
| `primary.ohlc.K>50` | 25 / 27 / 12 | 73 / 73 / 16 |
| `primary.ohlc.K>=50` | 25 / 27 / 12 | 73 / 73 / 16 |
| `daily-prev.ohlc.K>90` | 30 / 30 / 14 | 68 / 69 / 16 |
| `daily-prev.ohlc.K>=90` | 30 / 30 / 14 | 68 / 69 / 16 |
| `daily-partial.ohlc.p2>90` | 32 / 32 / 14 | 66 / 67 / 14 |
| `daily-partial.ohlc.p2>=90` | 32 / 32 / 14 | 66 / 67 / 14 |
| `primary-prior.close.p3>prev` | 30 / 31 / 11 | 68 / 68 / 17 |
| `primary.close.K<10` | 34 / 39 / 14 | 63 / 65 / 15 |
| `primary.close.K<=10` | 34 / 39 / 14 | 63 / 65 / 15 |
| `primary.ohlc.K<10` | 33 / 37 / 15 | 64 / 66 / 18 |
| `primary.ohlc.K<=10` | 33 / 37 / 15 | 64 / 66 / 18 |
| `daily-partial.ohlc.p3<=prev` | 21 / 26 / 13 | 76 / 76 / 30 |
| `daily-prev.close.p3<90` | 19 / 23 / 10 | 78 / 78 / 29 |
| `daily-prev.close.p3<=90` | 19 / 23 / 10 | 78 / 78 / 29 |
| `primary.close.p1<prev` | 29 / 31 / 12 | 68 / 69 / 19 |
| `primary-prior.ohlc.p2>=prev` | 28 / 31 / 11 | 69 / 69 / 15 |
| `primary-prior.ohlc.p2>prev` | 28 / 31 / 11 | 69 / 69 / 15 |
| `daily-prev.ohlc.p2>90` | 32 / 33 / 13 | 65 / 66 / 14 |
| `daily-prev.ohlc.p2>=90` | 32 / 33 / 13 | 65 / 66 / 14 |
| `primary.ohlc.p3>50` | 26 / 28 / 13 | 71 / 71 / 14 |
| `primary.ohlc.p3>=50` | 26 / 28 / 13 | 71 / 71 / 14 |
| `primary-prior.close.p2>=prev` | 28 / 30 / 10 | 69 / 69 / 16 |
| `primary-prior.close.p2>prev` | 28 / 30 / 10 | 69 / 69 / 16 |
| `daily-prev2.close.K>90` | 27 / 27 / 14 | 70 / 71 / 20 |
| `daily-prev2.close.K>=90` | 27 / 27 / 14 | 70 / 71 / 20 |
| `primary-prior.close.p1>prev` | 28 / 29 / 13 | 69 / 69 / 19 |
| `daily-partial.close.K>90` | 28 / 28 / 12 | 69 / 70 / 15 |
| `daily-partial.close.K>=90` | 28 / 28 / 12 | 69 / 70 / 15 |
| `daily-prev2.close.p1<50` | 26 / 31 / 14 | 70 / 72 / 19 |
| `daily-prev2.close.p1<=50` | 26 / 31 / 14 | 70 / 72 / 19 |
| `primary.close.p3>90` | 27 / 31 / 13 | 69 / 70 / 13 |
| `primary.close.p3>=90` | 27 / 31 / 13 | 69 / 70 / 13 |
| `primary-prior.ohlc.p3>prev` | 28 / 31 / 12 | 68 / 69 / 18 |
| `primary.close.K>50` | 25 / 27 / 11 | 71 / 72 / 14 |
| `primary.close.K>=50` | 25 / 27 / 11 | 71 / 72 / 14 |
| `daily-current-diagnostic.ohlc.p1>90` | 32 / 34 / 11 | 64 / 65 / 9 |
| `daily-current-diagnostic.ohlc.p1>=90` | 32 / 34 / 11 | 64 / 65 / 9 |
| `daily-prev2.ohlc.K<50` | 24 / 25 / 11 | 72 / 73 / 22 |
| `daily-prev2.ohlc.K<=50` | 24 / 25 / 11 | 72 / 73 / 22 |
| `primary-prior.close.K>=prev` | 27 / 28 / 13 | 69 / 69 / 16 |
| `primary-prior.close.K>prev` | 27 / 28 / 13 | 69 / 69 / 16 |
| `daily-prev2.close.p3<50` | 25 / 30 / 12 | 70 / 71 / 22 |
| `daily-prev2.close.p3<=50` | 25 / 30 / 12 | 70 / 71 / 22 |
| `primary.close.p1>90` | 29 / 33 / 13 | 66 / 67 / 13 |
| `primary.close.p1>=90` | 29 / 33 / 13 | 66 / 67 / 13 |
| `primary.ohlc.p1<=prev` | 27 / 30 / 10 | 68 / 69 / 17 |
| `primary.ohlc.p1<prev` | 27 / 30 / 10 | 68 / 69 / 17 |
| `daily-current-diagnostic.close.p2>90` | 27 / 27 / 13 | 68 / 69 / 16 |
| `daily-current-diagnostic.close.p2>=90` | 27 / 27 / 13 | 68 / 69 / 16 |
| `daily-prev.close.K>90` | 27 / 27 / 12 | 68 / 69 / 16 |
| `daily-prev.close.K>=90` | 27 / 27 / 12 | 68 / 69 / 16 |
| `daily-prev2.close.p3>90` | 26 / 26 / 11 | 69 / 70 / 16 |
| `daily-prev2.close.p3>=90` | 26 / 26 / 11 | 69 / 70 / 16 |
| `primary-prior.ohlc.K<10` | 31 / 36 / 15 | 63 / 65 / 18 |
| `primary-prior.ohlc.K<=10` | 31 / 36 / 15 | 63 / 65 / 18 |
| `daily-current-diagnostic.close.p3<=prev` | 20 / 26 / 12 | 74 / 74 / 31 |
| `primary-prior.close.p3<10` | 29 / 33 / 13 | 65 / 67 / 18 |
| `primary-prior.close.p3<=10` | 29 / 33 / 13 | 65 / 67 / 18 |
| `daily-current-diagnostic.ohlc.p3>prev` | 30 / 34 / 8 | 64 / 65 / 10 |
| `daily-partial.ohlc.p1<90` | 18 / 22 / 7 | 76 / 76 / 27 |
| `daily-partial.ohlc.p1<=90` | 18 / 22 / 7 | 76 / 76 / 27 |
| `primary-prior.ohlc.p1>50` | 25 / 27 / 9 | 69 / 70 / 13 |
| `primary-prior.ohlc.p1>=50` | 25 / 27 / 9 | 69 / 70 / 13 |
| `daily-prev2.ohlc.p1>90` | 28 / 29 / 13 | 66 / 67 / 17 |
| `primary-prior.close.p1>10` | 20 / 22 / 7 | 74 / 74 / 19 |
| `primary-prior.close.p1>=10` | 20 / 22 / 7 | 74 / 74 / 19 |
| `primary-prior.close.p1<prev` | 24 / 31 / 12 | 69 / 70 / 19 |
| `primary.close.K<=prev` | 24 / 29 / 11 | 69 / 70 / 20 |
| `primary.close.K<prev` | 24 / 29 / 11 | 69 / 70 / 20 |
| `primary-prior.ohlc.K>=prev` | 25 / 28 / 12 | 68 / 69 / 15 |
| `primary-prior.ohlc.K>prev` | 25 / 28 / 12 | 68 / 69 / 15 |
| `daily-prev2.close.K<50` | 24 / 26 / 11 | 69 / 70 / 22 |
| `daily-prev2.close.K<=50` | 24 / 26 / 11 | 69 / 70 / 22 |
| `daily-current-diagnostic.ohlc.K>90` | 28 / 30 / 12 | 65 / 66 / 12 |
| `daily-current-diagnostic.ohlc.K>=90` | 28 / 30 / 12 | 65 / 66 / 12 |
| `daily-partial.ohlc.K<90` | 17 / 19 / 7 | 76 / 76 / 28 |
| `daily-partial.ohlc.K<=90` | 17 / 19 / 7 | 76 / 76 / 28 |
| `primary-prior.ohlc.p3>10` | 22 / 24 / 8 | 71 / 71 / 18 |
| `primary-prior.ohlc.p3>=10` | 22 / 24 / 8 | 71 / 71 / 18 |
| `primary-prior.close.p1>50` | 25 / 26 / 9 | 68 / 69 / 12 |
| `primary-prior.close.p1>=50` | 25 / 26 / 9 | 68 / 69 / 12 |
| `daily-partial.ohlc.K>90` | 28 / 28 / 12 | 65 / 66 / 12 |
| `daily-partial.ohlc.K>=90` | 28 / 28 / 12 | 65 / 66 / 12 |
| `daily-current-diagnostic.close.p1>prev` | 27 / 33 / 12 | 65 / 66 / 11 |
| `primary.close.p2<=prev` | 23 / 28 / 10 | 69 / 70 / 20 |
| `primary.close.p2<prev` | 23 / 28 / 10 | 69 / 70 / 20 |
| `primary.ohlc.p3>prev` | 25 / 30 / 11 | 67 / 68 / 18 |
| `daily-current-diagnostic.ohlc.p1>=prev` | 25 / 30 / 11 | 67 / 68 / 13 |
| `daily-current-diagnostic.ohlc.p1>prev` | 25 / 30 / 11 | 67 / 68 / 13 |
| `primary-prior.ohlc.p3<prev` | 23 / 28 / 12 | 69 / 69 / 17 |
| `primary-prior.close.p2>50` | 24 / 27 / 9 | 68 / 69 / 13 |
| `primary-prior.close.p2>=50` | 24 / 27 / 9 | 68 / 69 / 13 |
| `daily-prev2.close.K>50` | 20 / 23 / 8 | 72 / 72 / 19 |
| `daily-prev2.close.K>=50` | 20 / 23 / 8 | 72 / 72 / 19 |
| `daily-prev2.ohlc.p1>=90` | 27 / 29 / 12 | 65 / 66 / 15 |
| `primary-prior.ohlc.p1>prev` | 25 / 28 / 10 | 67 / 67 / 16 |
| `daily-current-diagnostic.ohlc.p3<prev` | 22 / 24 / 14 | 70 / 70 / 21 |
| `daily-prev2.close.p1>90` | 24 / 25 / 11 | 68 / 69 / 15 |
| `daily-prev2.close.p1>=90` | 24 / 25 / 11 | 68 / 69 / 15 |
| `daily-prev.close.K<90` | 17 / 18 / 7 | 75 / 75 / 25 |
| `daily-prev.close.K<=90` | 17 / 18 / 7 | 75 / 75 / 25 |
| `daily-partial.close.p2>90` | 26 / 26 / 13 | 66 / 67 / 16 |
| `daily-partial.close.p2>=90` | 26 / 26 / 13 | 66 / 67 / 16 |
| `daily-prev2.ohlc.p3>90` | 26 / 26 / 12 | 66 / 67 / 16 |
| `daily-prev2.ohlc.p3>=90` | 26 / 26 / 12 | 66 / 67 / 16 |
| `primary.ohlc.K<=prev` | 22 / 29 / 9 | 69 / 70 / 19 |
| `primary.ohlc.K<prev` | 22 / 29 / 9 | 69 / 70 / 19 |
| `primary-prior.ohlc.p2>50` | 22 / 27 / 8 | 69 / 70 / 13 |
| `primary-prior.ohlc.p2>=50` | 22 / 27 / 8 | 69 / 70 / 13 |
| `daily-partial.close.p2<90` | 17 / 21 / 6 | 74 / 74 / 25 |
| `daily-partial.close.p2<=90` | 17 / 21 / 6 | 74 / 74 / 25 |
| `daily-partial.ohlc.p3>prev` | 28 / 31 / 8 | 63 / 64 / 10 |
| `primary-prior.ohlc.p1>=prev` | 24 / 27 / 10 | 67 / 67 / 16 |
| `primary.close.p3>50` | 23 / 26 / 11 | 68 / 68 / 14 |
| `primary.close.p3>=50` | 23 / 26 / 11 | 68 / 68 / 14 |
| `daily-prev2.close.p3<90` | 19 / 21 / 8 | 72 / 72 / 23 |
| `daily-prev2.close.p3<=90` | 19 / 21 / 8 | 72 / 72 / 23 |
| `primary-prior.close.p3>10` | 21 / 23 / 7 | 70 / 70 / 18 |
| `primary-prior.close.p3>=10` | 21 / 23 / 7 | 70 / 70 / 18 |
| `daily-partial.ohlc.p1>90` | 29 / 29 / 12 | 62 / 63 / 11 |
| `daily-partial.ohlc.p1>=90` | 29 / 29 / 12 | 62 / 63 / 11 |
| `primary.ohlc.p2<50` | 22 / 32 / 10 | 68 / 69 / 20 |
| `primary.ohlc.p2<=50` | 22 / 32 / 10 | 68 / 69 / 20 |
| `primary-prior.ohlc.p3<10` | 26 / 32 / 12 | 64 / 66 / 16 |
| `primary-prior.ohlc.p3<=10` | 26 / 32 / 12 | 64 / 66 / 16 |
| `daily-partial.close.p1<prev` | 22 / 28 / 12 | 68 / 69 / 23 |
| `primary-prior.close.p3<prev` | 22 / 27 / 11 | 68 / 69 / 16 |
| `daily-partial.close.p1>prev` | 26 / 31 / 12 | 64 / 65 / 12 |
| `primary.close.p3<=prev` | 20 / 24 / 8 | 70 / 71 / 18 |
| `daily-current-diagnostic.ohlc.p1<90` | 14 / 18 / 9 | 76 / 76 / 30 |
| `daily-current-diagnostic.ohlc.p1<=90` | 14 / 18 / 9 | 76 / 76 / 30 |
| `daily-current-diagnostic.ohlc.K<90` | 14 / 17 / 7 | 76 / 76 / 28 |
| `daily-current-diagnostic.ohlc.K<=90` | 14 / 17 / 7 | 76 / 76 / 28 |
| `daily-prev2.close.p1<90` | 19 / 22 / 8 | 71 / 71 / 24 |
| `daily-prev2.close.p1<=90` | 19 / 22 / 8 | 71 / 71 / 24 |
| `primary.close.p3>10` | 21 / 23 / 6 | 69 / 69 / 19 |
| `primary.close.p3>=10` | 21 / 23 / 6 | 69 / 69 / 19 |
| `daily-partial.ohlc.p1>=prev` | 22 / 28 / 12 | 67 / 68 / 15 |
| `daily-partial.ohlc.p1>prev` | 22 / 28 / 12 | 67 / 68 / 15 |
| `primary-prior.close.p1<50` | 23 / 28 / 10 | 66 / 67 / 22 |
| `primary-prior.close.p1<=50` | 23 / 28 / 10 | 66 / 67 / 22 |
| `primary.ohlc.p2<=prev` | 21 / 26 / 9 | 68 / 69 / 17 |
| `primary.ohlc.p2<prev` | 21 / 26 / 9 | 68 / 69 / 17 |
| `primary-prior.close.p1<10` | 26 / 30 / 14 | 63 / 64 / 17 |
| `primary-prior.close.p1<=10` | 26 / 30 / 14 | 63 / 64 / 17 |
| `primary-prior.ohlc.p1<50` | 23 / 27 / 10 | 66 / 67 / 21 |
| `primary-prior.ohlc.p1<=50` | 23 / 27 / 10 | 66 / 67 / 21 |
| `daily-prev2.ohlc.p3<90` | 16 / 20 / 7 | 73 / 73 / 23 |
| `daily-prev2.ohlc.p3<=90` | 16 / 20 / 7 | 73 / 73 / 23 |
| `primary.ohlc.p2>=prev` | 21 / 25 / 10 | 68 / 68 / 19 |
| `primary.ohlc.p2>prev` | 21 / 25 / 10 | 68 / 68 / 19 |
| `daily-current-diagnostic.close.p1<prev` | 22 / 24 / 13 | 67 / 67 / 24 |
| `daily-prev.ohlc.p2<90` | 13 / 15 / 6 | 76 / 76 / 26 |
| `daily-prev.ohlc.p2<=90` | 13 / 15 / 6 | 76 / 76 / 26 |
| `primary.ohlc.p3>10` | 18 / 20 / 8 | 71 / 71 / 18 |
| `primary.ohlc.p3>=10` | 18 / 20 / 8 | 71 / 71 / 18 |
| `daily-prev2.ohlc.K>50` | 22 / 23 / 8 | 67 / 67 / 17 |
| `daily-prev2.ohlc.K>=50` | 22 / 23 / 8 | 67 / 67 / 17 |
| `daily-prev.close.p2<90` | 15 / 15 / 7 | 74 / 74 / 25 |
| `daily-prev.close.p2<=90` | 15 / 15 / 7 | 74 / 74 / 25 |
| `primary.close.p1<50` | 22 / 32 / 11 | 66 / 68 / 22 |
| `primary.close.p1<=50` | 22 / 32 / 11 | 66 / 68 / 22 |
| `primary.close.p3<10` | 26 / 33 / 13 | 62 / 63 / 14 |
| `primary.close.p3<=10` | 26 / 33 / 13 | 62 / 63 / 14 |
| `primary.ohlc.p3<10` | 26 / 33 / 11 | 62 / 63 / 15 |
| `primary.ohlc.p3<=10` | 26 / 33 / 11 | 62 / 63 / 15 |
| `daily-partial.close.K<90` | 15 / 18 / 7 | 73 / 73 / 25 |
| `daily-partial.close.K<=90` | 15 / 18 / 7 | 73 / 73 / 25 |
| `primary-prior.close.p3>=prev` | 21 / 24 / 8 | 67 / 67 / 18 |
| `daily-prev.ohlc.p1>90` | 26 / 28 / 11 | 62 / 63 / 10 |
| `daily-prev.ohlc.p1>=90` | 26 / 28 / 11 | 62 / 63 / 10 |
| `daily-prev2.close.p2>50` | 19 / 21 / 5 | 69 / 69 / 19 |
| `daily-prev2.close.p2>=50` | 19 / 21 / 5 | 69 / 69 / 19 |
| `primary.close.p1>50` | 23 / 25 / 9 | 65 / 65 / 12 |
| `primary.close.p1>=50` | 23 / 25 / 9 | 65 / 65 / 12 |
| `primary-prior.ohlc.K>10` | 15 / 16 / 5 | 73 / 73 / 17 |
| `primary-prior.ohlc.K>=10` | 15 / 16 / 5 | 73 / 73 / 17 |
| `primary.ohlc.p1<50` | 22 / 34 / 10 | 65 / 67 / 20 |
| `primary.ohlc.p1<=50` | 22 / 34 / 10 | 65 / 67 / 20 |
| `primary.close.p2<50` | 21 / 32 / 10 | 66 / 67 / 22 |
| `primary.close.p2<=50` | 21 / 32 / 10 | 66 / 67 / 22 |
| `daily-current-diagnostic.ohlc.p3<=prev` | 14 / 22 / 11 | 73 / 73 / 29 |
| `primary.close.p3>prev` | 22 / 27 / 11 | 65 / 66 / 16 |
| `primary.ohlc.p3<=prev` | 18 / 23 / 10 | 69 / 70 / 17 |
| `daily-current-diagnostic.close.p1>=prev` | 21 / 26 / 6 | 66 / 67 / 10 |
| `primary.ohlc.K>=prev` | 21 / 25 / 10 | 66 / 66 / 16 |
| `primary.ohlc.K>prev` | 21 / 25 / 10 | 66 / 66 / 16 |
| `daily-current-diagnostic.close.K<90` | 13 / 15 / 8 | 74 / 74 / 26 |
| `daily-current-diagnostic.close.K<=90` | 13 / 15 / 8 | 74 / 74 / 26 |
| `daily-prev2.ohlc.p1<90` | 14 / 16 / 7 | 73 / 73 / 24 |
| `daily-prev2.ohlc.p1<=90` | 14 / 16 / 6 | 73 / 73 / 23 |
| `daily-prev.ohlc.K<90` | 14 / 16 / 5 | 73 / 73 / 23 |
| `daily-prev.ohlc.K<=90` | 14 / 16 / 5 | 73 / 73 / 23 |
| `daily-prev2.close.K<90` | 17 / 19 / 5 | 70 / 70 / 18 |
| `daily-prev2.close.K<=90` | 17 / 19 / 5 | 70 / 70 / 18 |
| `daily-prev.close.p3>90` | 23 / 24 / 9 | 64 / 65 / 12 |
| `daily-prev.close.p3>=90` | 23 / 24 / 9 | 64 / 65 / 12 |
| `primary.close.p3<50` | 21 / 31 / 9 | 65 / 67 / 19 |
| `primary.close.p3<=50` | 21 / 31 / 9 | 65 / 67 / 19 |
| `daily-current-diagnostic.ohlc.p1<=prev` | 18 / 25 / 8 | 68 / 69 / 23 |
| `daily-current-diagnostic.ohlc.p1<prev` | 18 / 25 / 8 | 68 / 69 / 23 |
| `daily-current-diagnostic.ohlc.p3>=prev` | 19 / 25 / 5 | 67 / 68 / 14 |
| `daily-current-diagnostic.close.p2<90` | 14 / 19 / 6 | 72 / 72 / 25 |
| `daily-current-diagnostic.close.p2<=90` | 14 / 19 / 6 | 72 / 72 / 25 |
| `daily-prev2.ohlc.p2>50` | 16 / 21 / 4 | 70 / 70 / 17 |
| `daily-prev2.ohlc.p2>=50` | 16 / 21 / 4 | 70 / 70 / 17 |
| `daily-partial.ohlc.p3>=prev` | 19 / 22 / 5 | 67 / 68 / 18 |
| `daily-partial.close.p3>prev` | 24 / 27 / 7 | 62 / 63 / 8 |
| `daily-partial.ohlc.p2<90` | 13 / 16 / 5 | 73 / 73 / 26 |
| `daily-partial.ohlc.p2<=90` | 13 / 16 / 5 | 73 / 73 / 26 |
| `primary.close.p2>50` | 21 / 23 / 9 | 65 / 66 / 12 |
| `primary.close.p2>=50` | 21 / 23 / 9 | 65 / 66 / 12 |
| `daily-current-diagnostic.close.p1>90` | 22 / 24 / 7 | 64 / 65 / 10 |
| `daily-current-diagnostic.close.p1>=90` | 22 / 24 / 7 | 64 / 65 / 10 |
| `primary.ohlc.K>10` | 15 / 17 / 4 | 71 / 71 / 17 |
| `primary.ohlc.K>=10` | 15 / 17 / 4 | 71 / 71 / 17 |
| `daily-partial.close.p1>90` | 22 / 22 / 10 | 64 / 65 / 13 |
| `daily-partial.close.p1>=90` | 22 / 22 / 10 | 64 / 65 / 13 |
| `primary-prior.close.K>10` | 16 / 17 / 4 | 70 / 70 / 17 |
| `primary-prior.close.K>=10` | 16 / 17 / 4 | 70 / 70 / 17 |
| `primary.close.p1<90` | 16 / 26 / 7 | 69 / 69 / 23 |
| `primary.close.p1<=90` | 16 / 26 / 7 | 69 / 69 / 23 |
| `daily-partial.ohlc.p1<=prev` | 19 / 25 / 10 | 66 / 67 / 18 |
| `daily-partial.ohlc.p1<prev` | 19 / 25 / 10 | 66 / 67 / 18 |
| `daily-partial.close.p1<=prev` | 15 / 21 / 10 | 70 / 70 / 22 |
| `primary-prior.ohlc.p1<prev` | 18 / 23 / 9 | 67 / 68 / 18 |
| `primary.ohlc.p3<90` | 15 / 21 / 5 | 70 / 70 / 22 |
| `primary.ohlc.p3<=90` | 15 / 21 / 5 | 70 / 70 / 22 |
| `primary-prior.ohlc.p2<50` | 21 / 24 / 11 | 64 / 65 / 19 |
| `primary-prior.ohlc.p2<=50` | 21 / 24 / 11 | 64 / 65 / 19 |
| `primary.close.p2>=prev` | 19 / 23 / 9 | 66 / 66 / 14 |
| `primary.close.p2>prev` | 19 / 23 / 9 | 66 / 66 / 14 |
| `daily-prev2.close.p2<90` | 15 / 17 / 5 | 70 / 70 / 19 |
| `daily-prev2.close.p2<=90` | 15 / 17 / 5 | 70 / 70 / 19 |
| `primary-prior.close.p1>=prev` | 21 / 23 / 7 | 64 / 64 / 15 |
| `daily-current-diagnostic.ohlc.p2<90` | 10 / 11 / 7 | 75 / 75 / 28 |
| `daily-current-diagnostic.ohlc.p2<=90` | 10 / 11 / 7 | 75 / 75 / 28 |
| `primary-prior.ohlc.p1<=prev` | 17 / 22 / 9 | 67 / 68 / 18 |
| `primary-prior.ohlc.p3>=prev` | 18 / 23 / 9 | 66 / 67 / 17 |
| `daily-current-diagnostic.close.p3>prev` | 21 / 26 / 7 | 63 / 64 / 7 |
| `primary.ohlc.p1>=prev` | 17 / 21 / 9 | 67 / 68 / 19 |
| `primary.ohlc.p1>prev` | 17 / 21 / 9 | 67 / 68 / 19 |
| `primary-prior.close.p3<=prev` | 16 / 20 / 9 | 68 / 69 / 18 |
| `primary.close.K>10` | 12 / 15 / 6 | 72 / 72 / 20 |
| `primary.close.K>=10` | 12 / 15 / 6 | 72 / 72 / 20 |
| `primary-prior.close.p2>10` | 14 / 17 / 5 | 70 / 70 / 20 |
| `primary-prior.close.p2>=10` | 14 / 17 / 5 | 70 / 70 / 20 |
| `primary.ohlc.p1>50` | 19 / 22 / 10 | 65 / 65 / 12 |
| `primary.ohlc.p1>=50` | 19 / 22 / 10 | 65 / 65 / 12 |
| `primary-prior.close.p2<50` | 19 / 25 / 10 | 64 / 65 / 19 |
| `primary-prior.close.p2<=50` | 19 / 25 / 10 | 64 / 65 / 19 |
| `daily-current-diagnostic.close.p1<=prev` | 13 / 18 / 7 | 70 / 70 / 25 |
| `primary-prior.close.K<50` | 18 / 22 / 10 | 65 / 66 / 21 |
| `primary-prior.close.K<=50` | 18 / 22 / 10 | 65 / 66 / 21 |
| `primary.close.p3<90` | 15 / 20 / 7 | 68 / 68 / 23 |
| `primary.close.p3<=90` | 15 / 20 / 7 | 68 / 68 / 23 |
| `primary.close.K>=prev` | 19 / 23 / 8 | 64 / 64 / 13 |
| `primary.close.K>prev` | 19 / 23 / 8 | 64 / 64 / 13 |
| `primary.ohlc.p2>50` | 19 / 21 / 9 | 64 / 65 / 13 |
| `primary.ohlc.p2>=50` | 19 / 21 / 9 | 64 / 65 / 13 |
| `daily-prev2.ohlc.p3>50` | 17 / 19 / 8 | 66 / 66 / 17 |
| `daily-prev2.ohlc.p3>=50` | 17 / 19 / 8 | 66 / 66 / 17 |
| `daily-prev2.close.p3>50` | 16 / 17 / 7 | 67 / 67 / 18 |
| `daily-prev2.close.p3>=50` | 16 / 17 / 7 | 67 / 67 / 18 |
| `daily-prev2.close.p1>50` | 15 / 16 / 5 | 68 / 68 / 17 |
| `daily-prev2.close.p1>=50` | 15 / 16 / 5 | 68 / 68 / 17 |
| `primary.close.p1>prev` | 19 / 23 / 11 | 63 / 64 / 16 |
| `primary-prior.ohlc.K<=prev` | 17 / 22 / 8 | 65 / 65 / 17 |
| `primary-prior.ohlc.K<prev` | 17 / 22 / 8 | 65 / 65 / 17 |
| `daily-partial.close.p1>=prev` | 19 / 23 / 8 | 63 / 64 / 10 |
| `daily-prev.ohlc.p3>90` | 22 / 24 / 8 | 60 / 61 / 8 |
| `daily-prev.ohlc.p3>=90` | 22 / 24 / 8 | 60 / 61 / 8 |
| `primary-prior.ohlc.K<50` | 18 / 25 / 9 | 63 / 64 / 17 |
| `primary-prior.ohlc.K<=50` | 18 / 25 / 9 | 63 / 64 / 17 |
| `primary-prior.close.K<=prev` | 18 / 22 / 7 | 63 / 65 / 16 |
| `primary-prior.close.K<prev` | 18 / 22 / 7 | 63 / 65 / 16 |
| `primary.close.p3>=prev` | 15 / 20 / 6 | 66 / 66 / 16 |
| `daily-prev2.close.K>10` | 11 / 15 / 0 | 70 / 70 / 20 |
| `daily-prev2.close.K>=10` | 11 / 15 / 0 | 70 / 70 / 20 |
| `daily-prev2.ohlc.K>10` | 11 / 15 / 0 | 70 / 70 / 19 |
| `daily-prev2.ohlc.K>=10` | 11 / 15 / 0 | 70 / 70 / 19 |
| `daily-current-diagnostic.close.p3>90` | 20 / 23 / 7 | 61 / 62 / 10 |
| `daily-current-diagnostic.close.p3>=90` | 20 / 23 / 7 | 61 / 62 / 10 |
| `primary.close.p1>=prev` | 16 / 19 / 7 | 65 / 65 / 17 |
| `daily-partial.close.p3>=prev` | 18 / 20 / 3 | 63 / 64 / 12 |
| `daily-prev2.close.p3>prev` | 18 / 21 / 5 | 63 / 63 / 9 |
| `daily-prev2.ohlc.K<90` | 10 / 11 / 4 | 71 / 71 / 21 |
| `daily-prev2.ohlc.K<=90` | 10 / 11 / 4 | 71 / 71 / 21 |
| `primary-prior.close.p1<=prev` | 17 / 24 / 6 | 63 / 64 / 14 |
| `primary-prior.ohlc.p2<=prev` | 15 / 21 / 10 | 65 / 66 / 18 |
| `primary-prior.ohlc.p2<prev` | 15 / 21 / 10 | 65 / 66 / 18 |
| `daily-prev.close.p1>prev` | 21 / 25 / 10 | 59 / 61 / 12 |
| `primary.ohlc.p3>=prev` | 14 / 19 / 8 | 66 / 66 / 19 |
| `daily-prev.close.p1>90` | 19 / 21 / 9 | 61 / 62 / 12 |
| `daily-prev.close.p1>=90` | 19 / 21 / 9 | 61 / 62 / 12 |
| `primary-prior.close.p2<90` | 11 / 12 / 3 | 69 / 69 / 20 |
| `primary-prior.close.p2<=90` | 11 / 12 / 3 | 69 / 69 / 20 |
| `primary.close.p1>10` | 15 / 16 / 6 | 65 / 65 / 13 |
| `primary.close.p1>=10` | 15 / 16 / 6 | 65 / 65 / 13 |
| `primary.ohlc.p3<50` | 18 / 28 / 7 | 61 / 63 / 18 |
| `primary.ohlc.p3<=50` | 18 / 28 / 7 | 61 / 63 / 18 |
| `primary-prior.close.p2<=prev` | 15 / 21 / 9 | 64 / 65 / 17 |
| `primary-prior.close.p2<prev` | 15 / 21 / 9 | 64 / 65 / 17 |
| `primary-prior.ohlc.p3<=prev` | 13 / 18 / 7 | 66 / 66 / 17 |
| `daily-prev2.close.p1>prev` | 16 / 20 / 8 | 63 / 63 / 12 |
| `daily-prev2.ohlc.p2<90` | 9 / 12 / 3 | 70 / 70 / 17 |
| `daily-prev2.ohlc.p2<=90` | 9 / 12 / 3 | 70 / 70 / 17 |
| `daily-prev2.ohlc.p1>50` | 12 / 14 / 2 | 67 / 67 / 15 |
| `daily-prev2.ohlc.p1>=50` | 12 / 14 / 2 | 67 / 67 / 15 |
| `primary-prior.ohlc.p1>10` | 10 / 12 / 0 | 69 / 69 / 15 |
| `primary-prior.ohlc.p1>=10` | 10 / 12 / 0 | 69 / 69 / 15 |
| `daily-partial.close.p3>90` | 20 / 20 / 7 | 59 / 60 / 8 |
| `daily-partial.close.p3>=90` | 20 / 20 / 7 | 59 / 60 / 8 |
| `primary.close.K<50` | 17 / 26 / 9 | 61 / 62 / 19 |
| `primary.close.K<=50` | 17 / 26 / 9 | 61 / 62 / 19 |
| `primary.ohlc.K<50` | 19 / 26 / 8 | 59 / 61 / 17 |
| `primary.ohlc.K<=50` | 19 / 26 / 8 | 59 / 61 / 17 |
| `primary-prior.close.p3<50` | 16 / 23 / 9 | 62 / 63 / 16 |
| `primary-prior.close.p3<=50` | 16 / 23 / 9 | 62 / 63 / 16 |
| `primary.close.p2<90` | 9 / 13 / 3 | 69 / 69 / 23 |
| `primary.close.p2<=90` | 9 / 13 / 3 | 69 / 69 / 23 |
| `daily-current-diagnostic.ohlc.p2>=prev` | 18 / 21 / 6 | 60 / 61 / 5 |
| `daily-current-diagnostic.ohlc.p2>prev` | 18 / 21 / 6 | 60 / 61 / 5 |
| `daily-prev.close.p2>50` | 12 / 12 / 4 | 66 / 67 / 15 |
| `daily-prev.close.p2>=50` | 12 / 12 / 4 | 66 / 67 / 15 |
| `daily-partial.ohlc.p3>90` | 20 / 20 / 6 | 58 / 59 / 6 |
| `daily-partial.ohlc.p3>=90` | 20 / 20 / 6 | 58 / 59 / 6 |
| `daily-prev.ohlc.K>50` | 14 / 14 / 7 | 64 / 64 / 13 |
| `daily-prev.ohlc.K>=50` | 14 / 14 / 7 | 64 / 64 / 13 |
| `primary.ohlc.p1<90` | 7 / 12 / 3 | 70 / 70 / 22 |
| `daily-current-diagnostic.ohlc.p3>90` | 19 / 22 / 8 | 58 / 59 / 7 |
| `daily-current-diagnostic.ohlc.p3>=90` | 19 / 22 / 8 | 58 / 59 / 7 |
| `daily-prev2.close.p2>10` | 8 / 10 / 0 | 69 / 69 / 19 |
| `daily-prev2.close.p2>=10` | 8 / 10 / 0 | 69 / 69 / 19 |
| `daily-prev.ohlc.p2>50` | 12 / 13 / 2 | 65 / 65 / 14 |
| `daily-prev.ohlc.p2>=50` | 12 / 13 / 2 | 65 / 65 / 14 |
| `daily-current-diagnostic.ohlc.p2>50` | 13 / 13 / 2 | 64 / 65 / 11 |
| `daily-current-diagnostic.ohlc.p2>=50` | 13 / 13 / 2 | 64 / 65 / 11 |
| `primary-prior.ohlc.p2>10` | 6 / 6 / 0 | 71 / 71 / 19 |
| `primary-prior.ohlc.p2>=10` | 6 / 6 / 0 | 71 / 71 / 19 |
| `daily-current-diagnostic.close.p3>=prev` | 13 / 18 / 3 | 63 / 64 / 10 |
| `primary.ohlc.p1<=90` | 6 / 11 / 3 | 70 / 70 / 22 |
| `primary.close.K<90` | 9 / 11 / 4 | 67 / 67 / 22 |
| `primary.close.K<=90` | 9 / 11 / 4 | 67 / 67 / 22 |
| `primary.ohlc.K<90` | 7 / 9 / 2 | 69 / 69 / 21 |
| `primary.ohlc.K<=90` | 7 / 9 / 2 | 69 / 69 / 21 |
| `primary-prior.ohlc.p3<50` | 15 / 22 / 8 | 60 / 61 / 16 |
| `primary-prior.ohlc.p3<=50` | 15 / 22 / 8 | 60 / 61 / 16 |
| `primary-prior.close.p1<90` | 10 / 14 / 6 | 65 / 66 / 18 |
| `primary-prior.close.p1<=90` | 10 / 14 / 6 | 65 / 66 / 18 |
| `primary-prior.close.p3<90` | 11 / 14 / 5 | 64 / 65 / 20 |
| `primary-prior.close.p3<=90` | 11 / 14 / 5 | 64 / 65 / 20 |
| `primary-prior.close.K<90` | 12 / 16 / 3 | 63 / 63 / 19 |
| `primary-prior.close.K<=90` | 12 / 16 / 3 | 63 / 63 / 19 |
| `daily-prev.close.p3>prev` | 19 / 21 / 6 | 56 / 57 / 4 |
| `daily-partial.ohlc.p2>=prev` | 16 / 17 / 6 | 59 / 60 / 7 |
| `daily-partial.ohlc.p2>prev` | 16 / 17 / 6 | 59 / 60 / 7 |
| `daily-prev.close.K>50` | 13 / 13 / 6 | 62 / 63 / 14 |
| `daily-prev.close.K>=50` | 13 / 13 / 6 | 62 / 63 / 14 |
| `primary.close.p2>10` | 7 / 8 / 2 | 68 / 68 / 18 |
| `primary.close.p2>=10` | 7 / 8 / 2 | 68 / 68 / 18 |
| `daily-current-diagnostic.close.p2>50` | 13 / 13 / 3 | 62 / 63 / 9 |
| `daily-current-diagnostic.close.p2>=50` | 13 / 13 / 3 | 62 / 63 / 9 |
| `daily-prev2.ohlc.p1>=prev` | 11 / 14 / 10 | 63 / 63 / 11 |
| `daily-prev2.ohlc.p1>prev` | 11 / 14 / 10 | 63 / 63 / 11 |
| `daily-partial.close.p2>=prev` | 15 / 17 / 3 | 59 / 60 / 6 |
| `daily-partial.close.p2>prev` | 15 / 17 / 3 | 59 / 60 / 6 |
| `primary-prior.ohlc.p1<90` | 6 / 8 / 5 | 68 / 68 / 22 |
| `primary-prior.ohlc.p1<=90` | 6 / 8 / 5 | 68 / 68 / 22 |
| `daily-prev2.close.p3>10` | 8 / 10 / 1 | 66 / 66 / 18 |
| `daily-prev2.close.p3>=10` | 8 / 10 / 1 | 66 / 66 / 18 |
| `daily-prev2.ohlc.p1>10` | 6 / 6 / 1 | 68 / 68 / 17 |
| `daily-prev2.ohlc.p1>=10` | 6 / 6 / 1 | 68 / 68 / 17 |
| `daily-prev.ohlc.p1>=prev` | 15 / 20 / 8 | 58 / 60 / 12 |
| `daily-prev.ohlc.p1>prev` | 15 / 20 / 8 | 58 / 60 / 12 |
| `daily-current-diagnostic.close.p2>=prev` | 14 / 19 / 3 | 59 / 60 / 4 |
| `daily-current-diagnostic.close.p2>prev` | 14 / 19 / 3 | 59 / 60 / 4 |
| `primary-prior.ohlc.p3<90` | 9 / 13 / 5 | 64 / 65 / 19 |
| `primary-prior.ohlc.p3<=90` | 9 / 13 / 5 | 64 / 65 / 19 |
| `primary-prior.ohlc.K<90` | 9 / 12 / 2 | 64 / 65 / 18 |
| `primary-prior.ohlc.K<=90` | 9 / 12 / 2 | 64 / 65 / 18 |
| `daily-prev2.ohlc.p3>prev` | 10 / 13 / 6 | 63 / 63 / 9 |
| `primary-prior.ohlc.p2<90` | 5 / 6 / 1 | 68 / 68 / 20 |
| `primary-prior.ohlc.p2<=90` | 5 / 6 / 1 | 68 / 68 / 20 |
| `primary.ohlc.p1>10` | 5 / 6 / 2 | 68 / 68 / 17 |
| `primary.ohlc.p1>=10` | 5 / 6 / 2 | 68 / 68 / 17 |
| `daily-partial.ohlc.p2>50` | 11 / 11 / 2 | 62 / 63 / 10 |
| `daily-partial.ohlc.p2>=50` | 11 / 11 / 2 | 62 / 63 / 10 |
| `primary.ohlc.p2<90` | 2 / 2 / 1 | 71 / 71 / 22 |
| `primary.ohlc.p2<=90` | 2 / 2 / 1 | 71 / 71 / 22 |
| `daily-prev2.ohlc.p2>10` | 1 / 1 / 0 | 72 / 72 / 22 |
| `daily-prev2.ohlc.p2>=10` | 1 / 1 / 0 | 72 / 72 / 22 |
| `daily-prev.ohlc.p3>prev` | 17 / 20 / 6 | 55 / 56 / 4 |
| `daily-prev2.close.p1>=prev` | 10 / 13 / 4 | 62 / 62 / 12 |
| `daily-current-diagnostic.close.p1>50` | 12 / 13 / 1 | 60 / 61 / 5 |
| `daily-current-diagnostic.close.p1>=50` | 12 / 13 / 1 | 60 / 61 / 5 |
| `primary.ohlc.p2>10` | 2 / 3 / 0 | 70 / 70 / 19 |
| `primary.ohlc.p2>=10` | 2 / 3 / 0 | 70 / 70 / 19 |
| `control.-.bad` | 0 / 0 / 0 | 72 / 72 / 22 |
| `daily-prev2.close.p1>10` | 5 / 9 / 0 | 66 / 66 / 15 |
| `daily-prev2.close.p1>=10` | 5 / 9 / 0 | 66 / 66 / 15 |
| `daily-current-diagnostic.ohlc.p1>50` | 12 / 14 / 1 | 59 / 60 / 6 |
| `daily-current-diagnostic.ohlc.p1>=50` | 12 / 14 / 1 | 59 / 60 / 6 |
| `daily-prev2.ohlc.p3>=prev` | 6 / 8 / 4 | 65 / 65 / 16 |
| `daily-prev2.ohlc.K>=prev` | 8 / 9 / 4 | 63 / 63 / 12 |
| `daily-prev2.ohlc.K>prev` | 8 / 9 / 4 | 63 / 63 / 12 |
| `daily-partial.close.p2>50` | 10 / 10 / 3 | 61 / 62 / 11 |
| `daily-partial.close.p2>=50` | 10 / 10 / 3 | 61 / 62 / 11 |
| `daily-prev.ohlc.p2>10` | 0 / 0 / 0 | 71 / 71 / 21 |
| `daily-prev.ohlc.p2>=10` | 0 / 0 / 0 | 71 / 71 / 21 |
| `daily-partial.close.K>=prev` | 12 / 14 / 1 | 58 / 59 / 4 |
| `daily-partial.close.K>prev` | 12 / 14 / 1 | 58 / 59 / 4 |
| `daily-partial.ohlc.p1>50` | 10 / 11 / 2 | 60 / 61 / 9 |
| `daily-partial.ohlc.p1>=50` | 10 / 11 / 2 | 60 / 61 / 9 |
| `daily-prev2.close.K>=prev` | 9 / 10 / 3 | 61 / 61 / 10 |
| `daily-prev2.close.K>prev` | 9 / 10 / 3 | 61 / 61 / 10 |
| `daily-current-diagnostic.close.p1>10` | 6 / 6 / 0 | 64 / 65 / 10 |
| `daily-current-diagnostic.close.p1>=10` | 6 / 6 / 0 | 64 / 65 / 10 |
| `daily-current-diagnostic.ohlc.K>50` | 13 / 13 / 3 | 57 / 58 / 6 |
| `daily-current-diagnostic.ohlc.K>=50` | 13 / 13 / 3 | 57 / 58 / 6 |
| `daily-prev.ohlc.p3>50` | 10 / 10 / 4 | 60 / 60 / 10 |
| `daily-prev.ohlc.p3>=50` | 10 / 10 / 4 | 60 / 60 / 10 |
| `daily-prev.close.p1>=prev` | 10 / 13 / 5 | 59 / 60 / 8 |
| `daily-prev2.ohlc.p3>10` | 5 / 8 / 1 | 64 / 64 / 13 |
| `daily-prev2.ohlc.p3>=10` | 5 / 8 / 1 | 64 / 64 / 13 |
| `daily-prev2.close.p3>=prev` | 7 / 9 / 4 | 62 / 62 / 12 |
| `daily-prev.close.p1>50` | 9 / 10 / 2 | 60 / 61 / 10 |
| `daily-prev.close.p1>=50` | 9 / 10 / 2 | 60 / 61 / 10 |
| `daily-current-diagnostic.close.K>50` | 11 / 12 / 1 | 58 / 59 / 5 |
| `daily-current-diagnostic.close.K>=50` | 11 / 12 / 1 | 58 / 59 / 5 |
| `daily-current-diagnostic.ohlc.p2>10` | 0 / 1 / 0 | 69 / 69 / 21 |
| `daily-current-diagnostic.ohlc.p2>=10` | 0 / 1 / 0 | 69 / 69 / 21 |
| `daily-current-diagnostic.ohlc.p3>50` | 12 / 12 / 0 | 57 / 58 / 2 |
| `daily-current-diagnostic.ohlc.p3>=50` | 12 / 12 / 0 | 57 / 58 / 2 |
| `daily-partial.ohlc.p2>10` | 0 / 0 / 0 | 69 / 69 / 21 |
| `daily-partial.ohlc.p2>=10` | 0 / 0 / 0 | 69 / 69 / 21 |
| `daily-current-diagnostic.ohlc.p1>10` | 2 / 2 / 0 | 67 / 67 / 14 |
| `daily-current-diagnostic.ohlc.p1>=10` | 2 / 2 / 0 | 67 / 67 / 14 |
| `daily-partial.close.p1>50` | 9 / 11 / 1 | 59 / 60 / 5 |
| `daily-partial.close.p1>=50` | 9 / 11 / 1 | 59 / 60 / 5 |
| `daily-prev.close.K>10` | 0 / 2 / 0 | 68 / 68 / 19 |
| `daily-prev.close.K>=10` | 0 / 2 / 0 | 68 / 68 / 19 |
| `daily-prev.ohlc.p1>50` | 8 / 9 / 1 | 60 / 61 / 10 |
| `daily-prev.ohlc.p1>=50` | 8 / 9 / 1 | 60 / 61 / 10 |
| `daily-prev.ohlc.K>10` | 2 / 3 / 0 | 66 / 66 / 17 |
| `daily-prev.ohlc.K>=10` | 2 / 3 / 0 | 66 / 66 / 17 |
| `daily-prev.close.p3>50` | 8 / 8 / 3 | 60 / 61 / 10 |
| `daily-prev.close.p3>=50` | 8 / 8 / 3 | 60 / 61 / 10 |
| `daily-partial.ohlc.K>50` | 11 / 11 / 3 | 57 / 58 / 6 |
| `daily-partial.ohlc.K>=50` | 11 / 11 / 3 | 57 / 58 / 6 |
| `daily-partial.ohlc.p1>10` | 1 / 1 / 0 | 67 / 67 / 15 |
| `daily-partial.ohlc.p1>=10` | 1 / 1 / 0 | 67 / 67 / 15 |
| `daily-partial.ohlc.K>=prev` | 10 / 11 / 4 | 57 / 58 / 5 |
| `daily-partial.ohlc.K>prev` | 10 / 11 / 4 | 57 / 58 / 5 |
| `daily-current-diagnostic.close.K>=prev` | 9 / 13 / 1 | 57 / 58 / 2 |
| `daily-current-diagnostic.close.K>prev` | 9 / 13 / 1 | 57 / 58 / 2 |
| `daily-current-diagnostic.ohlc.K>=prev` | 10 / 14 / 2 | 56 / 57 / 1 |
| `daily-current-diagnostic.ohlc.K>prev` | 10 / 14 / 2 | 56 / 57 / 1 |
| `daily-prev2.ohlc.p2>=prev` | 5 / 7 / 5 | 61 / 61 / 10 |
| `daily-prev2.ohlc.p2>prev` | 5 / 7 / 5 | 61 / 61 / 10 |
| `daily-prev2.close.p2>=prev` | 7 / 9 / 3 | 59 / 59 / 9 |
| `daily-prev2.close.p2>prev` | 7 / 9 / 3 | 59 / 59 / 9 |
| `daily-partial.close.K>50` | 9 / 10 / 2 | 57 / 58 / 6 |
| `daily-partial.close.K>=50` | 9 / 10 / 2 | 57 / 58 / 6 |
| `daily-current-diagnostic.close.p3>50` | 9 / 10 / 0 | 57 / 58 / 3 |
| `daily-current-diagnostic.close.p3>=50` | 9 / 10 / 0 | 57 / 58 / 3 |
| `daily-prev.close.p2>10` | 0 / 1 / 0 | 66 / 66 / 19 |
| `daily-prev.close.p2>=10` | 0 / 1 / 0 | 66 / 66 / 19 |
| `daily-partial.close.p2>10` | 0 / 0 / 0 | 66 / 66 / 17 |
| `daily-partial.close.p2>=10` | 0 / 0 / 0 | 66 / 66 / 17 |
| `daily-partial.close.K>10` | 1 / 1 / 1 | 65 / 65 / 15 |
| `daily-partial.close.K>=10` | 1 / 1 / 1 | 65 / 65 / 15 |
| `daily-current-diagnostic.close.p2>10` | 1 / 1 / 0 | 65 / 65 / 15 |
| `daily-current-diagnostic.close.p2>=10` | 1 / 1 / 0 | 65 / 65 / 15 |
| `daily-partial.ohlc.K>10` | 2 / 2 / 0 | 64 / 64 / 15 |
| `daily-partial.ohlc.K>=10` | 2 / 2 / 0 | 64 / 64 / 15 |
| `daily-prev.close.p3>=prev` | 8 / 9 / 4 | 57 / 58 / 9 |
| `daily-partial.close.p1>10` | 3 / 3 / 0 | 62 / 63 / 10 |
| `daily-partial.close.p1>=10` | 3 / 3 / 0 | 62 / 63 / 10 |
| `daily-partial.ohlc.p3>50` | 9 / 9 / 2 | 56 / 57 / 4 |
| `daily-partial.ohlc.p3>=50` | 9 / 9 / 2 | 56 / 57 / 4 |
| `daily-prev.ohlc.p1>10` | 0 / 0 / 0 | 65 / 65 / 17 |
| `daily-prev.ohlc.p1>=10` | 0 / 0 / 0 | 65 / 65 / 17 |
| `daily-current-diagnostic.ohlc.K>10` | 1 / 1 / 0 | 64 / 64 / 14 |
| `daily-current-diagnostic.ohlc.K>=10` | 1 / 1 / 0 | 64 / 64 / 14 |
| `daily-current-diagnostic.ohlc.p3>10` | 5 / 5 / 0 | 60 / 60 / 6 |
| `daily-current-diagnostic.ohlc.p3>=10` | 5 / 5 / 0 | 60 / 60 / 6 |
| `daily-prev.ohlc.p3>=prev` | 7 / 10 / 3 | 57 / 58 / 7 |
| `daily-partial.close.p3>10` | 2 / 2 / 0 | 61 / 62 / 7 |
| `daily-partial.close.p3>=10` | 2 / 2 / 0 | 61 / 62 / 7 |
| `daily-prev.close.p1>10` | 0 / 0 / 0 | 63 / 63 / 14 |
| `daily-prev.close.p1>=10` | 0 / 0 / 0 | 63 / 63 / 14 |
| `daily-current-diagnostic.close.K>10` | 0 / 0 / 0 | 63 / 63 / 13 |
| `daily-current-diagnostic.close.K>=10` | 0 / 0 / 0 | 63 / 63 / 13 |
| `daily-prev.close.p3>10` | 1 / 1 / 0 | 62 / 62 / 11 |
| `daily-prev.close.p3>=10` | 1 / 1 / 0 | 62 / 62 / 11 |
| `daily-current-diagnostic.close.p3>10` | 2 / 3 / 0 | 60 / 61 / 6 |
| `daily-current-diagnostic.close.p3>=10` | 2 / 3 / 0 | 60 / 61 / 6 |
| `daily-partial.close.p3>50` | 7 / 8 / 1 | 55 / 56 / 4 |
| `daily-partial.close.p3>=50` | 7 / 8 / 1 | 55 / 56 / 4 |
| `daily-prev.ohlc.p2>=prev` | 8 / 12 / 3 | 53 / 54 / 1 |
| `daily-prev.ohlc.p2>prev` | 8 / 12 / 3 | 53 / 54 / 1 |
| `daily-partial.ohlc.p3>10` | 2 / 2 / 0 | 59 / 59 / 7 |
| `daily-partial.ohlc.p3>=10` | 2 / 2 / 0 | 59 / 59 / 7 |
| `daily-prev.ohlc.p3>10` | 1 / 1 / 0 | 60 / 60 / 7 |
| `daily-prev.ohlc.p3>=10` | 1 / 1 / 0 | 60 / 60 / 7 |
| `daily-prev.close.p2>=prev` | 6 / 7 / 3 | 54 / 55 / 3 |
| `daily-prev.close.p2>prev` | 6 / 7 / 3 | 54 / 55 / 3 |
| `daily-prev.close.K>=prev` | 4 / 4 / 3 | 56 / 57 / 6 |
| `daily-prev.close.K>prev` | 4 / 4 / 3 | 56 / 57 / 6 |
| `daily-prev.ohlc.K>=prev` | 2 / 3 / 1 | 52 / 53 / 1 |
| `daily-prev.ohlc.K>prev` | 2 / 3 / 1 | 52 / 53 / 1 |

</details>

<details>
<summary>Price sources and entry/exit mechanics (29)</summary>

[Full CSV](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/followup_scores.csv)

| Reading | 120b joint / stops / rows | 120c joint / stops / rows |
|---|---:|---:|
| `one.eth-settlement-5min-hl2` | 91 / 92 / 24 | 93 / 93 / 41 |
| `one.eth-settlement-5min-hlc3` | 91 / 92 / 24 | 93 / 93 / 41 |
| `five.eth-settlement-proxy` | 91 / 92 / 24 | 92 / 92 / 40 |
| `one.eth-settlement-proxy` | 91 / 92 / 24 | 92 / 92 / 40 |
| `one.eth-settlement-1min-hl2` | 90 / 91 / 24 | 92 / 92 / 40 |
| `one.eth-settlement-1min-hlc3` | 90 / 91 / 24 | 92 / 92 / 40 |
| `five.eth-clipped` | 89 / 91 / 23 | 91 / 91 / 39 |
| `one.eth-clipped` | 89 / 91 / 23 | 91 / 91 / 39 |
| `five.eth` | 84 / 85 / 23 | 90 / 90 / 39 |
| `five.eth-close-visible` | 84 / 85 / 23 | 90 / 90 / 39 |
| `five.eth-limit-touch` | 84 / 85 / 23 | 90 / 90 / 39 |
| `five.eth-ready-at-close` | 84 / 85 / 23 | 90 / 90 / 39 |
| `five.eth-time-cross` | 84 / 85 / 23 | 90 / 90 / 39 |
| `one.eth` | 84 / 85 / 23 | 90 / 90 / 39 |
| `one.eth-close-visible` | 84 / 85 / 23 | 90 / 90 / 39 |
| `one.eth-limit-touch` | 84 / 85 / 23 | 90 / 90 / 39 |
| `one.eth-ready-at-close` | 84 / 85 / 23 | 90 / 90 / 39 |
| `one.eth-time-cross` | 84 / 85 / 23 | 90 / 90 / 39 |
| `one.cash-session-ohlc` | 83 / 87 / 22 | 89 / 89 / 37 |
| `five.eth-full-history` | 73 / 75 / 23 | 91 / 91 / 40 |
| `one.eth-full-history` | 73 / 75 / 23 | 91 / 91 / 40 |
| `five.eth-retry-skip` | 53 / 54 / 18 | 90 / 90 / 39 |
| `one.eth-retry-skip` | 53 / 54 / 18 | 90 / 90 / 39 |
| `five.calendar-prior` | 53 / 59 / 18 | 84 / 84 / 33 |
| `one.calendar-prior` | 53 / 59 / 18 | 84 / 84 / 33 |
| `five.eth-fill-base` | 70 / 85 / 1 | 65 / 91 / 3 |
| `one.eth-fill-base` | 70 / 85 / 1 | 65 / 91 / 3 |
| `five.eth-late-exception` | 0 / 0 / 23 | 0 / 0 / 39 |
| `one.eth-late-exception` | 0 / 0 / 23 | 0 / 0 / 39 |

</details>

<details>
<summary>Warmup readings (14)</summary>

[Full CSV](../../../../ats-strategies-backtests/2026-11-24-replication/round4/R1_120bc/analysis/warmup_scores.csv)

| Reading | 120b joint / stops / rows | 120c joint / stops / rows |
|---|---:|---:|
| `daily-12-include-session-close` | 91 / 92 / 24 | 93 / 93 / 41 |
| `daily-12-last-date-used` | 91 / 92 / 24 | 93 / 93 / 41 |
| `daily-12-next-session` | 52 / 53 / 5 | 14 / 14 / 0 |
| `daily-14-include-session-close` | 39 / 48 / 5 | 0 / 10 / 2 |
| `daily-14-last-date-used` | 39 / 48 / 5 | 0 / 10 / 2 |
| `daily-11-include-session-close` | 37 / 51 / 10 | 0 / 23 / 11 |
| `daily-11-last-date-used` | 37 / 51 / 10 | 0 / 23 / 11 |
| `daily-11-next-session` | 37 / 37 / 7 | 0 / 1 / 1 |
| `daily-14-next-session` | 34 / 36 / 4 | 0 / 0 / 0 |
| `daily-10-include-session-close` | 27 / 37 / 9 | 0 / 5 / 1 |
| `daily-10-last-date-used` | 27 / 37 / 9 | 0 / 5 / 1 |
| `daily-10-next-session` | 27 / 32 / 9 | 0 / 0 / 0 |
| `off` | 0 / 0 / 0 | 0 / 0 / 0 |
| `primary-period` | 0 / 0 / 0 | 0 / 0 / 0 |

</details>
