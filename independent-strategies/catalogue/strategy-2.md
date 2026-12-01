# Strategy 2: the author's open-source classes

Written 2026-11-30 22:32 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-2.md`](../../strategies/strategy-2.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 2 Enhanced | NQ | Core | live | 88 | 1,820 | 38.5 | 1.05 | $26,605 | $302 | -$49,990 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 24). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy2`

*Version:* the author's release.

Strategy 2 uses the relationship between MACD and its signal line to select a direction when ADX crosses ADXR. An opposite entry can reverse the position, and the platform closes positions at the session boundary.

- **Entry rule:** With Calculate=Calculate.OnBarClose, both conditions read the primary series. EnterLong submits a market order when the current MACD line is greater than or equal to its current signal average and CrossAbove(ADX1, ADXR1, 1) is true. A separate EnterShort condition submits a market order when the MACD line is less than or equal to its signal average and CrossBelow(ADX1, ADXR1, 1) is true. Each cross has a one-bar lookback.
- **Exits:** A managed market entry in the opposite direction reverses an open position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class defines no price stop, profit target or separate signal-based exit.
- **Filters and limits:** The bar handler returns unless BarsInProgress is zero and CurrentBars[0] is at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. The source has no entry time window, weekday test or selectable direction.
- **Size:** Both entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. The source does not override DefaultQuantity or calculate size from profit, price or equity.
- **Documented set-up:** For March 1, 2021 through March 1, 2022 the author lists NQ 36-range bars in both directions. For December 1, 2021 through December 1, 2022 the equity-futures sheet lists EMD 49-minute, RTY 57-minute and NQ 35-minute bars with no strategy parameters. Both sheets give a 5 p.m. Eastern autoclose (4 p.m. Central) and a secondary one-tick series. The December 2022 instructions specify the CME US Index Futures ETH trading-hours template. The July 2022 update lists NQ 5-minute bars. The 2022 portfolio master list includes NQ 35-minute, RTY 72-minute, YM 111-minute and ES 113-minute rows. November 2022 reports list MES 106-minute and MGC 118-minute bars and compare CL 30-minute live trading with a 60-minute backtest. The April 1, 2022 through April 1, 2023 sheet lists ES 29-minute, NQ 32-minute, EMD and RTY 57-minute, M2K 31-minute and FDAX 41-minute bars. For September 2022 through September 2023, the Q3 chart lists EMD 56, NKD 52, KC 44, ZS 46, NG 58, MGC 45, BKNG 49 and MELI 32 minutes, with 100 shares on the two stocks. The Q2 2025 incubator lists ZB 88, RTY 78, NQ 84, GC 81 and CL 64 minutes. In April 2026 the Wave 2 experiment switched the original strategy on CL, NG and 6E from 29-minute to 33-minute charts. Wave 3 lists the plain strategy on NG 33-minute bars in May 2026. The source fixes MACD at fast 12, slow 26 and signal 9, ADX at 14 and ADXR at interval 10 and period 14.
- **Needs:** The class passes Close to the built-in MACD, ADX and ADXR indicators. It uses only the primary series and evaluates on bar close. The signal has no custom indicator or secondary tick-series dependency.
- **Limits:** MACD equality qualifies for either side when the corresponding ADX cross occurs. The source does not require a fresh MACD crossover. The sheet reports a secondary one-tick series. The author describes that series as a Strategy Analyzer High order fill setting in his testing instructions. Strategy2 reads only the primary series for signals.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-2/index.md:56-79`, `downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs:26-57`, `downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs:59-94`, `downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs:624-646`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:11-13`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-2`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:9-15`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:11-11`, `strategies/strategy-2.md:37-37`, `strategies/strategy-2.md:50-56`, `content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md:47-53`, `content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md:63-65`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:139-139`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:109-111`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:110-110`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:198-198`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:244-249`, `content/the-mudder-report/2022-11-14-the-mudder-report-20-110622-111122/index.md:36-38`, `content/the-mudder-report/2022-11-21-the-mudder-report-20-111322-111822/index.md:81-81`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:8-15`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:5-5`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:39-42`, `content/ats-research/2026-04-04-wave-2-apm-experiment-update-reset/index.md:83-86`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:38-38`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:46-53`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:161-165`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-9`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:245-245`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:276-278`.

**Files.** [`Strategy2.cs`](../../downloads/gdrive/copy-of-strategy-2-nt8__1pO2V4-fQY31E1UoEHkstJ76LuC7X_JoO/src/Strategies/Strategy2.cs).

**The author's published back-tests and sheets.**

180 rows of the author's own result sheets and posts name this class (110 forward test, 37 backtest, 33 optimization), in 22 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | EMD | 56 minute | 2022-09-08 to 2023-09-08 | $71,650 | 1.70 | -$17,410 | 162 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | BKNG | 49 minute | 2022-09-08 to 2023-09-08 | $39,800 | 2.86 | -$3,741 | 59 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NG | 58 minute | 2022-09-08 to 2023-09-08 | $38,750 | 1.58 | -$6,810 | 169 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MELI | 32 minute | 2022-09-08 to 2023-09-08 | $29,800 | 1.75 | -$7,097 | 97 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | KC | 44 minute | 2022-09-08 to 2023-09-08 | $18,732 | 2.31 | -$3,581 | 96 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ZS | 46 minute | 2022-09-08 to 2023-09-08 | $18,125 | 1.62 | -$4,662 | 179 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 111).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 36 | 2019-01-01 to 2026-11-13 | 2,159 | -$55,235 | -0.14 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): EMD 49-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `AdxPeriod=14`, `AdxrInterval=10`, `AdxrPeriod=14`, `CrossLookbackBars=1`.
- **To know before running it:** Documented on EMD. Needs tick data: reproducing the published one-tick High order fills requires historical ticks. The entry signals use only the primary minute bars.
- **Comparison with the author's class:** 1,624 identical trades on NQ, 49-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.93 against 0.07 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 1.00 against 0.18). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy2Optimized.cs`](../optimized-originals/Strategy2Optimized.cs), labeled `Strategy2Optimized`; its defaults are the settings for NQ and MNQ on 49-minute bars. ES and MES: 49-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (870 trades), ES (889 trades).
- **Changed from the reference set-up, NQ and MNQ:** `AdxrPeriod` 14 → 10, `MacdFastPeriod` 12 → 8, `MacdSignalPeriod` 9 → 5, `MacdSlowPeriod` 26 → 18.
- **Changed from the reference set-up, ES and MES:** `AdxrPeriod` 14 → 10, `MacdFastPeriod` 12 → 8, `MacdSignalPeriod` 9 → 5, `MacdSlowPeriod` 26 → 18.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,608 | $55 | 0.31 | 0.35 | 1.08 | $83,095 |
| Optimized (delivered) | NQ | 858 | $110 | 0.93 | 1.97 | 1.35 | $45,185 |
| Reference set-up | MNQ | 1,545 | $2 | 0.12 | 0.15 | 1.03 | $10,268 |
| Optimized (delivered) | MNQ | 828 | $10 | 0.78 | 1.63 | 1.28 | $4,976 |
| Reference set-up | ES | 1,647 | −$11 | −0.12 | 0.51 | 0.97 | $72,812 |
| Optimized (delivered) | ES | 877 | $9 | 0.12 | 0.94 | 1.04 | $53,928 |
| Reference set-up | MES | 986 | −$1 | −0.13 | 0.14 | 0.97 | $7,169 |
| Optimized (delivered) | MES | 557 | $3 | 0.37 | 1.04 | 1.12 | $5,375 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $55 → $110 (Sharpe 0.31 → 0.93, since 2024 0.35 → 1.97); MNQ $2 → $10 (Sharpe 0.12 → 0.78, since 2024 0.15 → 1.63); ES −$11 → $9 (Sharpe −0.12 → 0.12, since 2024 0.51 → 0.94); MES −$1 → $3 (Sharpe −0.13 → 0.37, since 2024 0.14 → 1.04).
- **With the costs doubled** (net result a day at one contract): NQ $110 → $97; MNQ $10 → $8; ES $9 → −$4; MES $3 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 162%; MNQ 195%; ES 1106%; MES 394%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$2,865, 2020 −$7,865, 2021 −$8,550, 2022 −$290, 2023 $17,720, 2024 $71,885, 2025 $95,155, 2026 $58,360; ES 2019 −$9,547, 2020 −$27,067, 2021 $5,787, 2022 $12,017, 2023 −$22,679, 2024 $17,386, 2025 $23,575, 2026 $18,014.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 47: 0.32, 48: 0.41, **49: 1.39**, 50: 0.59, 51: 1.23 (mean 0.79; the five side by side 0.96, mean correlation of their daily results 0.53; 1% of their entries and 71% of their exits fall on the same time and side as one on another of the five charts); ES 47: 0.05, 48: −0.19, **49: 0.61**, 50: −0.21, 51: 0.07 (mean 0.07; the five side by side 0.09, mean correlation of their daily results 0.51; 1% of their entries and 69% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,506,554, $400 a day); two thirds up to 21 ($7,915,176, $1,557 a day); most net result a day at 64 contracts ($24,168,327, $2,566 a day); participation limit: not met even by one contract (64.3% of the entries and 66.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $155,493, $34 a day); two thirds up to 20 ($778,742, $128 a day); most net result a day at 60 contracts ($2,342,862, $209 a day); participation limit: not met even by one contract (49.4% of the entries and 59.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $230,368, $9 a day); two thirds up to 3 ($691,231, $18 a day); most net result a day at 5 contracts ($1,152,210, $21 a day); participation limit: not met even by one contract (35.2% of the entries and 5.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $49,363, $5 a day); two thirds up to 7 ($172,804, $14 a day); most net result a day at 17 contracts ($419,810, $19 a day); participation limit: not met even by one contract (51.3% of the entries and 17.4% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 7.5% late there); 90% of the one-contract Sharpe ratio up to 4 ($352 a day, Sharpe 0.80), two thirds up to 5 ($436 a day, Sharpe 0.80); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 7.0% late there); 90% of the one-contract Sharpe ratio up to 1 ($7 a day, Sharpe 0.09), two thirds up to 4 ($18 a day, Sharpe 0.06).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.93 against 0.07 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.00 and 0.18): on NQ 0.75 over the whole history and 2.03 for 2024-26 (reference set-up: 0.19 and 0.23), on ES 0.14 and 1.09 (−0.19 and 0.51), on MNQ 0.59 and 1.73 (−0.03 and 0.07), on MES 0.20 and 0.89 (−0.25 and 0.05). **On MNQ the gain comes from the later years:** 2019 to 2022 net −$3,424 together and 2023 to 2026 net $21,938. **On ES the gain comes from the later years:** 2019 to 2022 net −$18,810 together and 2023 to 2026 net $36,295. **On MES the gain comes from the later years:** 2021 to 2023 net −$2,662 together and 2024 to 2026 net $6,284. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.98 on NQ and −0.45 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.30 and 0.60 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.63. In 63% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `MacdFastPeriod` 8 (the smallest value tested); `MacdSignalPeriod` 5 (the smallest value tested); `MacdSlowPeriod` 18 (the smallest value tested).
- Candidate `s1` scored 0.81. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.93. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.90. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: −0.14 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.30, the reference set-up 0.23); NQ, chosen from both instruments' earlier years: −0.98 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.30, the reference set-up 0.23); ES, chosen from the instrument's own earlier years: −0.66 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.60, the reference set-up −0.22); ES, chosen from both instruments' earlier years: −0.45 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.60, the reference set-up −0.22). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.07) | $55 (0.31 / 0.35; $83,095; 0.21) | $2 (0.12 / 0.15; $10,268; 0.02) | −$11 (−0.12 / 0.51; $72,812; 0.16) | −$1 (−0.13 / 0.14; $7,169; −0.10) |
| `s1` (0.81) | $65 (0.49 / 1.62; $102,890; 0.92) | $6 (0.40 / 1.31; $10,190; 0.76) | **$37 (0.49 / 1.10; $33,905; 0.83)** | **$5 (0.60 / 1.18; $4,157; 0.74)** |
| `s1b` (0.93), delivered | $110 (0.93 / 1.97; $45,185; 1.39) | $10 (0.78 / 1.63; $4,976; 1.16) | $9 (0.12 / 0.94; $53,928; 0.61) | $3 (0.37 / 1.04; $5,375; 0.55) |
| `s2` (0.90) | $78 (0.57 / 1.73; $101,795; 1.09) | $7 (0.48 / 1.39; $10,002; 0.96) | **$36 (0.48 / 1.15; $35,267; 0.84)** | **$5 (0.59 / 1.18; $3,732; 0.72)** |

- Candidate `s1`, what differs from the delivered settings: `CrossLookbackBars` 1 → 2, `MacdSlowPeriod` 18 → 22 (on every market).
- Candidate `s2`, what differs from the delivered settings: `CrossLookbackBars` 1 → 2, `MacdFastPeriod` 8 → 6, `MacdSignalPeriod` 5 → 4, `MacdSlowPeriod` 18 → 22 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5400 sets per market.

First-grid choice: AdxPeriod=14, AdxrInterval=10, AdxrPeriod=10, CrossLookbackBars=2, MacdFastPeriod=8, MacdSignalPeriod=5, MacdSlowPeriod=22, BarMinutes=49 (NQ); AdxPeriod=14, AdxrInterval=10, AdxrPeriod=10, CrossLookbackBars=2, MacdFastPeriod=8, MacdSignalPeriod=5, MacdSlowPeriod=22, BarMinutes=49 (ES).
Bars: [33, 41, 49, 57, 65] -> [41, 45, 49, 53, 57] (refined: half-gaps (neighbours and midpoints)).

- AdxPeriod: NQ [14], ES [14] (refined: half-gaps (dropped: grid cap))
- AdxrInterval: NQ [6, 8, 10], ES [6, 8, 10] (lower edge, beyond it)
- AdxrPeriod: NQ [6, 8, 10], ES [6, 8, 10] (lower edge, beyond it)
- CrossLookbackBars: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- MacdFastPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- MacdSignalPeriod: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)
- MacdSlowPeriod: NQ [22], ES [22] (refined: half-gaps (dropped: grid cap))

Sets per market per bar period: 243; per market: 1215.

</details>

- **Independent review** ([b02](../optimized-originals/reviews/b02.md), 2026-11-30; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 7, 8, 9, 10, 11; corrected or answered since: 11. The reviewer on the weight of the evidence (figures as they were on that day): The grids tried 5,400/1,215 settings. Delivered s1b scored 0.969 on the first optimizer grid, versus 0.511 with its ten neighbors. First-grid lower-half frequency was 160/252. Annual joint selection scored −0.98/−0.45. Four early NQ years lost money and the last three earned $225,400. The top 5% supplied 162%/1,106% on NQ/ES. Doubled costs leave +$97/−$4 per day. The ES bar-length sensitivity reinforces that weakness.
