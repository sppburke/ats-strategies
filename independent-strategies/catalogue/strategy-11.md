# Strategy 11: the author's open-source classes

Written 2026-12-01 09:48 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-11.md`](../../strategies/strategy-11.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 11 | NQ | Core | live | 49 | 797 | 34.6 | 0.83 | -$72,110 | -$1,472 | -$82,755 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 250). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy11`

*Version:* the author's release.

Strategy 11 trades crossings of a shared level by a Fisher transform calculated on a variable moving average of closing prices. It can trade both directions and flatten at session close.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy evaluates the primary series after the bar closes. It uses VMA(Close, 9, 9) as the input to FisherTransform(VMA1, 10). CrossBelow(FisherTransform1, Variable0, 1) submits a short market entry and CrossAbove(FisherTransform1, Variable0, 1) submits a long market entry. The one-bar lookback tests a new cross on the closing bar. A close of the oscillator exactly at Variable0=0 does not itself trigger either entry. The short test runs first and the long test is a separate if statement.
- **Exits:** An opposite managed market entry reverses an existing position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform session exit. The class places no protective stop or profit target.
- **Filters and limits:** Updates return when BarsInProgress != 0 or CurrentBars[0] < 1. BarsRequiredToTrade=20. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit same-direction entries. The sole user setting, Variable0=0, is an integer from -10 through int.MaxValue. There is no clock, weekday or direction filter in the entry code.
- **Size:** Both entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. The class has no sizing schedule or quantity override.
- **Documented set-up:** The May 2021 release names NQ, the zero threshold and periods 9, 9 and 10, and directs readers to the current performance chart for bars. In July 2021 the author compared NQ Range 36 and NQ Renko 36 for strategies 1 to 15. The March 2021 to March 2022 sheet lists NQ Range 36 in both directions. The 2022 multi-market sheet includes ES 36, NQ 45 and FDAX 112 minutes with Variable0=0. The December 2021 to December 2022 equity-futures sheet lists NQ 47 minutes. The April 2022 to April 2023 row lists FDAX 37 minutes with “na” in the parameters column. Its workbook header and the two NQ backtest headers specify autoclose at 17:00 Eastern (16:00 Central). The Q2 2025 incubator lists GC 62 minutes and 6B 86 minutes at Variable0=0. The 2026 NQ deployment listing gives neither bars nor a trading window.
- **Needs:** The strategy computes its signal from the primary Close series with NinjaTrader’s VMA and FisherTransform on bar close. It adds no secondary instrument or tick series. The published backtest headers describe a secondary one-tick series for fills. The author specifies High order fill resolution with tick data in Strategy Analyzer.
- **Limits:** The source delegates session-close timing and order quantity to NinjaTrader. The strategy number in the forward-test listing does not establish the exact source build or settings used for that deployment.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-11.md:7-13`, `strategies/strategy-11.md:18-29`, `strategies/strategy-11.md:36-44`, `content/strategy-descriptions/2021-05-20-automated-trading-strategy-11/index.md:45-69`, `downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Strategies/Strategy11.cs:25-57`, `downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Strategies/Strategy11.cs:59-96`, `content/ats-research/2021-07-05-research-question-what-if-we-use/index.md:41-53`, `data/ocr/7558ac185a2ea7c25dec0c873d3221b81f2a2bbd51209d1adecd2f6bb24298ce.txt:5-5`, `data/ocr/df91cce7cc8f69eac10f7e5634d251efbbda2ad9e42bfe36be4ac6a3a3c1d3ff.txt:4-4`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:21-21`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:70-70`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:98-98`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:246-246`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:30-30`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:22-22`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:23-23`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:49-50`, `strategies/strategy-11.md:29-36`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:79-79`, `content/the-mudder-report/2022-08-08-the-mudder-report-20/index.md:38-38`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `forwardtest/README.md:6-11`, `forwardtest/README.md:308-308`.

**Files.** [`Strategy11.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Strategies/Strategy11.cs), [`@CMO.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@CMO.cs), [`@FisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@FisherTransform.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@MIN.cs), [`@SUM.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@SUM.cs), [`@VMA.cs`](../../downloads/gdrive/copy-of-strategy-11-nt8__1n6iYC0gzEBxr1o2k62M6XdTAw7_jeALH/src/Indicators/@VMA.cs).

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (22 optimization, 5 backtest, 2 forward test), in 7 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 37 minute | 2022-04-01 to 2023-04-01 | $82,325 | 1.58 | -$11,175 | 224 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:22`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 23 |
| backtest | NQ | 47 minute | 2021-12-01 to 2022-12-01 | $99,725 | 1.41 | -$24,480 | 241 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:30` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | -$34,130 | 0.98 | -$67,055 | 7,923 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:21` |
| optimization | NQ | 45 Minute | 2021-09-01 to 2022-09-02 | $75,710 | 1.28 | -$27,490 | 273 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 98 |
| optimization | ES | 36 Minute | 2021-09-01 to 2022-09-02 | $63,062 | 1.36 | -$11,612 | 347 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 70 |
| optimization | CL | 80 Minute | 2021-09-01 to 2022-09-02 | $58,570 | 1.73 | -$14,300 | 169 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 156 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 24).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 6,842 | -$49,430 | -1.27 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): FDAX 37-minute bars; `Variable0=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `VmaPeriod=9`, `VmaVolatilityPeriod=9`, `FisherPeriod=10`, `CrossLookbackBars=1`.
- **To know before running it:** The author's recipe is for FDAX; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Reproducing the published High one-tick order fills requires historical tick data. The strategy evaluates signals on primary bar closes and adds no data series.
- **Comparison with the author's class:** 2,812 identical trades on NQ, 37-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.53 against 0.14 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.59 against 0.18). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy11Optimized.cs`](../optimized-originals/Strategy11Optimized.cs), labeled `Strategy11Optimized`; its defaults are the settings for NQ and MNQ on 45-minute bars. ES and MES: 45-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2446 trades), ES (2503 trades).
- **Changed from the reference set-up, NQ and MNQ:** `VmaPeriod` 9 → 5, `VmaVolatilityPeriod` 9 → 13, bar period (minutes) 37 → 45.
- **Changed from the reference set-up, ES and MES:** `VmaPeriod` 9 → 5, `VmaVolatilityPeriod` 9 → 13, bar period (minutes) 37 → 45.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,780 | $121 | 0.54 | 0.55 | 1.13 | $90,352 |
| Optimized (delivered) | NQ | 2,426 | $179 | 0.81 | 0.84 | 1.20 | $69,685 |
| Reference set-up | MNQ | 2,663 | $12 | 0.53 | 0.54 | 1.12 | $8,474 |
| Optimized (delivered) | MNQ | 2,306 | $18 | 0.82 | 0.82 | 1.20 | $7,194 |
| Reference set-up | ES | 2,794 | −$22 | −0.19 | −0.70 | 0.96 | $101,596 |
| Optimized (delivered) | ES | 2,480 | $40 | 0.35 | 0.18 | 1.08 | $44,006 |
| Reference set-up | MES | 1,702 | −$5 | −0.36 | −0.84 | 0.92 | $12,558 |
| Optimized (delivered) | MES | 1,545 | $2 | 0.17 | 0.02 | 1.04 | $5,014 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $121 → $179 (Sharpe 0.54 → 0.81, since 2024 0.55 → 0.84); MNQ $12 → $18 (Sharpe 0.53 → 0.82, since 2024 0.54 → 0.82); ES −$22 → $40 (Sharpe −0.19 → 0.35, since 2024 −0.70 → 0.18); MES −$5 → $2 (Sharpe −0.36 → 0.17, since 2024 −0.84 → 0.02).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $179 → $139; MNQ $18 → $13; ES $40 → $5; MES $2 → −$3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 289%; MNQ 282%; ES 669%; MES 1344%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $7,076, 2020 $38,478, 2021 −$29,751, 2022 $131,048, 2023 $28,979, 2024 $51,655, 2025 $114,909, 2026 $21,261; ES 2019 $17,047, 2020 $24,170, 2021 −$5,609, 2022 $47,524, 2023 −$20,283, 2024 −$13,382, 2025 $32,927, 2026 −$426.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 43: 0.77, 44: 0.55, **45: 0.84**, 46: 0.88, 47: 0.71 (mean 0.75; the five side by side 0.79, mean correlation of their daily results 0.86; 1% of their entries and 63% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 43: 0.02, 44: −0.15, **45: 0.34**, 46: −0.19, 47: 0.39 (mean 0.08; the five side by side 0.07, mean correlation of their daily results 0.85; 1% of their entries and 61% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,407,775, $329 a day); two thirds up to 7 ($4,945,727, $849 a day); most net result a day at 17 contracts ($12,067,787, $1,186 a day); participation limit: not met even by one contract (53.0% of the entries and 59.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $142,421, $34 a day); two thirds up to 9 ($643,368, $111 a day); most net result a day at 22 contracts ($1,579,480, $160 a day); participation limit: not met even by one contract (39.2% of the entries and 54.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $365,407, $40 a day); two thirds up to 4 ($1,464,444, $112 a day); most net result a day at 8 contracts ($2,933,669, $143 a day); participation limit: not met even by one contract (21.2% of the entries and 6.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $40,791, $2 a day); two thirds up to 1 ($40,791, $2 a day); most net result a day at 2 contracts ($81,663, $3 a day); participation limit: not met even by one contract (35.1% of the entries and 17.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.2% late there; 87% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($848 a day, Sharpe 0.67), two thirds up to 6 ($848 a day, Sharpe 0.67); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.4% late there; 81% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($36 a day, Sharpe 0.32), two thirds up to 50 ($1,214 a day, Sharpe 0.24).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.53 against 0.14 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.59 and 0.18): on NQ 0.81 over the whole history and 0.88 for 2024-26 (reference set-up: 0.60 and 0.82), on ES 0.47 and 0.20 (−0.12 and −0.56), on MNQ 0.86 and 0.86 (0.61 and 0.82), on MES 0.15 and 0.03 (−0.35 and −0.73). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.06 on NQ and −0.41 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.81 and 0.23 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.58. In 58% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `VmaPeriod` 5 (the smallest value tested); `VmaVolatilityPeriod` 13 (the largest value tested).
- Candidate `s1` (delivered) scored 0.53. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.35. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.49. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.03 (the study's final choice, `s1`, on the same days 0.81, the reference set-up 0.61); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.06 (the study's final choice, `s1`, on the same days 0.81, the reference set-up 0.61); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.41 (the study's final choice, `s1`, on the same days 0.23, the reference set-up −0.13); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.41 (the study's final choice, `s1`, on the same days 0.23, the reference set-up −0.13). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.14) | $121 (0.54 / 0.55; $90,352; 0.71) | $12 (0.53 / 0.54; $8,474; 0.71) | −$22 (−0.19 / −0.70; $101,596; −0.34) | −$5 (−0.36 / −0.84; $12,558; −0.54) |
| `s1` (0.53), delivered | $179 (0.81 / 0.84; $69,685; 0.84) | $18 (0.82 / 0.82; $7,194; 0.86) | $40 (0.35 / 0.18; $44,006; 0.34) | $2 (0.17 / 0.02; $5,014; 0.09) |
| `s1b` (0.35) | $122 (0.57 / 0.92; $68,593; 0.75) | $12 (0.57 / 0.87; $6,993; 0.74) | $1 (0.01 / −0.10; $63,131; 0.06) | −$3 (−0.24 / −0.25; $7,826; −0.17) |
| `s2` (0.49) | $138 (0.60 / 0.87; $81,722; 0.87) | $13 (0.56 / 0.87; $8,076; 0.84) | $20 (0.16 / 0.11; $83,846; 0.15) | **$3 (0.19 / 0.06; $5,086; 0.08)** |

- Candidate `s1b`, what differs from the delivered settings: `CrossLookbackBars` 1 → 2, `FisherPeriod` 10 → 14, `Variable0` 0 → 2, `VmaPeriod` 5 → 7, bar period (minutes) 45 → 37 (on every market).
- Candidate `s2`, what differs from the delivered settings: `FisherPeriod` 10 → 12, `VmaPeriod` 5 → 3 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5625 sets per market.

First-grid choice: CrossLookbackBars=1, FisherPeriod=10, Variable0=0, VmaPeriod=5, VmaVolatilityPeriod=13, BarMinutes=45 (NQ); CrossLookbackBars=1, FisherPeriod=10, Variable0=0, VmaPeriod=5, VmaVolatilityPeriod=13, BarMinutes=45 (ES).
Bars: [29, 37, 45, 53, 61] -> [37, 41, 45, 49, 53] (refined: half-gaps (neighbours and midpoints)).

- CrossLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- FisherPeriod: NQ [8, 10, 12], ES [8, 10, 12] (refined: half-gaps)
- Variable0: NQ [-1, 0, 1], ES [-1, 0, 1] (refined: half-gaps)
- VmaPeriod: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)
- VmaVolatilityPeriod: NQ [13, 16, 19], ES [13, 16, 19] (upper edge, beyond it)

Sets per market per bar period: 81; per market: 405.

</details>

- **Independent review** ([b02](../optimized-originals/reviews/b02.md), 2026-11-30; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 7, 10, 11; corrected or answered since: 11. The reviewer on the weight of the evidence (figures as they were on that day): The 5,625/405 settings included nine first-grid neighbors spanning 0.272–0.602, with a neighborhood mean of 0.457. Lower-half frequency was 147/252 and annual joint selection scored 0.08/−0.39. On NQ, 2022 and 2025 supplied $248,805 of $373,020. Best-5% shares were 282%/644%. Doubled costs leave $148/$9 per day on the minis and a loss on MES.
