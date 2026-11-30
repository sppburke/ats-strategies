# Strategy 41: the author's open-source classes

Written 2026-11-30 16:24 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-41.md`](../../strategies/strategy-41.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 41 | ES | Observe | armed | 113 | 5 | 0 | 0 | -$1,562 | -$14 | -$1,562 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 149). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy41a`

*Version:* the author's release.

Strategy 41a buys a downward MACD crossover when the signal line is above its upper threshold and sells short an upward crossover when the signal line is below its lower threshold. It skips Friday and Sunday entries and can exit through a MACD-level cross, a tick stop or a tick target.

- **Entry rule:** On a primary bar close, compute MACD(Close, 12, 26, 9). Submit a short market entry when the current signal line MACD1.Avg[0] is strictly below MACDMinimum=-18 and the MACD line crosses above its signal line within one bar. Submit a long market entry when that signal line is strictly above MACDMaximum=12 and the MACD line crosses below it within one bar. Both entries check the current bar timestamp’s calendar weekday.
- **Exits:** At each eligible primary bar close, a one-bar cross of the MACD line below ShortMACDexit=-2 submits a short market exit. A one-bar cross above LongMACDexit=2 submits a long market exit. Neither exit has a weekday restriction. The checks execute independently in the order short entry, short exit, long entry and long exit. On data load, the strategy configures a stop-market order at SL=25 ticks and a limit target at TP=100000 ticks from each entry. It uses StopTargetHandling=StopTargetHandling.PerEntryExecution and IsExitOnSessionCloseStrategy=false.
- **Filters and limits:** Entries exclude Friday and Sunday in the original Eastern clock. On a Central platform the equivalent exclusions start at 23:00 Thursday and Saturday, respectively, and end at 23:00 Friday and Sunday, respectively. The class has no intraday entry window. Calculate=Calculate.OnBarClose, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and BarsRequiredToTrade=20. The explicit update guards require BarsInProgress == 0 and CurrentBars[0] >= 1.
- **Size:** All four market order calls pass Convert.ToInt32(DefaultQuantity). NinjaTrader supplies the order quantity. The strategy has no configurable position-sizing rule.
- **Documented set-up:** The January 2022 source specifies NQ 36-range bars, MACDMaximum=12, MACDMinimum=-18, SL=25, TP=100000, LongMACDexit=2 and ShortMACDexit=-2, with High fills and the session-close exit off. The author also tested 45- and 9-tick stops as variants D and E. The table for the year ending March 1, 2022 lists variation F on NQ 36-range bars with no exit on close. The 2022 Strategy 54 master sheet lists the six source defaults on 45-minute NQ, 39-minute ES, 24-minute FDAX and 90-minute YM bars. The equity-futures sheet ending December 1, 2022 lists NQ 44 minutes with a 1,000,000-tick target. The sheet ending April 1, 2023 lists 19-minute NQ, 23-minute FDAX and 13-minute YM bars with those same six settings. Both sheets specify a 17:00 Eastern autoclose, or 16:00 Central. The sheet covering July 2022 through July 2023 also lists an ES 14-minute run. The Q3 sheet, published September 26, 2023 and covering the year ending September 8, lists Strategy 41a (f) on ES 14-minute bars with a stop and target of 1,000,000 ticks each and the source thresholds MACDMaximum=12, MACDMinimum=-18, LongMACDexit=2 and ShortMACDexit=-2. That row specifies no clock window or session-close override.
- **Needs:** The download includes NinjaTrader’s standard MACD indicator, which the strategy calls on primary Close. The strategy adds no data series. High historical fill resolution uses OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 and requires tick history.
- **Limits:** The source Description says Friday and Saturday. Its two entry conditions and the release post specify Friday and Sunday. The Description calls the target unlimited, while the order method submits the finite TP tick distance.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:2-5`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:153-185`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:189-195`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:273-279`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs:26-63`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs:65-76`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs:80-118`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs:120-156`, `downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Indicators/@MACD.cs:27-59`, `strategies/strategy-41.md:23-37`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:2-5`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:22-24`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:134-134`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:158-158`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:182-182`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:269-269`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:74-74`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:1-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:55-57`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-5`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:20-24`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:74-76`, `content/the-mudder-report/2023-11-28-the-mudder-report-40-forward-test-1ec/index.md:86-94`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:20-20`, `independent-strategies/WORKFLOW.md:68-71`, `independent-strategies/catalogue/strategy-41.md:96-98`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:57-57`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`.

**Files.** [`Strategy41a.cs`](../../downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Strategies/Strategy41a.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-41a__1uKiRy6EW4p5JkxmU-6rvbDZ77HETw29J/src/Indicators/@MACD.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

83 rows of the author's own result sheets and posts name this class (58 forward test, 21 backtest, 4 optimization), in 20 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | ES | 14 minute | 2022-09-08 to 2023-09-08 | $26,650 | 11.40 | -$2,362 | 24 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 14 minute | 2022-07-01 to 2023-07-01 | $28,000 | 8.35 | -$2,912 | 25 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | FDAX | 23 minute | 2022-04-01 to 2023-04-01 | $58,825 | 1.59 | -$18,475 | 180 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:54`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 55 |
| backtest | NQ | 19 minute | 2022-04-01 to 2023-04-01 | $44,990 | 2.08 | -$10,215 | 351 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:55`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 56 |
| backtest | YM | 13 minute | 2022-04-01 to 2023-04-01 | $22,695 | 1.42 | -$4,285 | 477 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:56`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 57 |
| backtest | NQ | 44 minute | 2021-12-01 to 2022-12-01 | $31,595 | 2.20 | -$8,000 | 218 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:74` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 38).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 514 | $380 | 0.05 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 14-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `SL=1000000`, `TP=1000000`, `LongMACDexit=2`, `ShortMACDexit=-2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MACDFastPeriod=12`, `MACDSlowPeriod=26`, `MACDSmoothPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests). Needs tick data: High historical order fills use one-tick resolution. The original Description says Friday and Saturday. The code and release post exclude Friday and Sunday for entries.
- **Comparison with the author's class:** 1,960 identical trades on NQ, 14-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.72 against -0.05 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.74 against -0.04). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy41aOptimized.cs`](../optimized-originals/Strategy41aOptimized.cs), labeled `Strategy41aOptimized`; its defaults are the settings for NQ and MNQ on 19-minute bars. ES and MES: 19-minute bars, and set `MACDMaximum=12`, `MACDMinimum=-18`, `SL=1000000`, `TP=1000000`, `LongMACDexit=1`, `ShortMACDexit=-2`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults, gives exactly the trades of the study's final runs: NQ (188 trades), ES (220 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MACDMaximum` 12 → 60, `MACDMinimum` -18 → -90, `LongMACDexit` 2 → 5, `SL` 1000000 → 5000000, `ShortMACDexit` -2 → -10, `TP` 1000000 → 5000000, bar period (minutes) 14 → 19.
- **Changed from the reference set-up, ES and MES:** `LongMACDexit` 2 → 1, bar period (minutes) 14 → 19.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,952 | −$65 | −0.28 | −0.93 | 0.94 | $295,760 |
| Optimized (delivered) | NQ | 188 | $70 | 0.66 | 1.13 | 1.42 | $48,335 |
| Reference set-up | MNQ | 1,929 | −$8 | −0.33 | −0.93 | 0.93 | $29,843 |
| Optimized (delivered) | MNQ | 187 | $7 | 0.65 | 1.11 | 1.40 | $4,862 |
| Reference set-up | ES | 203 | $21 | 0.33 | 0.58 | 1.20 | $30,877 |
| Optimized (delivered) | ES | 220 | $25 | 0.37 | 0.46 | 1.21 | $42,251 |
| Reference set-up | MES | 160 | $3 | 0.42 | 0.51 | 1.23 | $2,473 |
| Optimized (delivered) | MES | 174 | $2 | 0.27 | 0.36 | 1.14 | $3,437 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$65 → $70 (Sharpe −0.28 → 0.66, since 2024 −0.93 → 1.13); MNQ −$8 → $7 (Sharpe −0.33 → 0.65, since 2024 −0.93 → 1.11); ES $21 → $25 (Sharpe 0.33 → 0.37, since 2024 0.58 → 0.46); MES $3 → $2 (Sharpe 0.42 → 0.27, since 2024 0.51 → 0.36). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MES.
- **With the costs doubled** (net result a day at one contract): NQ $70 → $68; MNQ $7 → $6; ES $25 → $23; MES $2 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 106%; MNQ 114%; ES 197%; MES 313%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $12,015, 2021 −$10,100, 2022 $9,685, 2023 $7,175, 2024 $52,120, 2025 $22,910, 2026 $49,470; ES 2019 −$2,680, 2020 $30,555, 2021 −$9,936, 2022 −$384, 2023 $5,609, 2024 $26,650, 2025 $13,197, 2026 −$11,336.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 17: 0.40, 18: 0.44, **19: 0.90**, 20: 0.69, 21: 0.69 (mean 0.62; the five side by side 0.69, mean correlation of their daily results 0.83); ES 17: 0.58, 18: 0.72, **19: 0.57**, 20: 0.28, 21: 0.31 (mean 0.49; the five side by side 0.51, mean correlation of their daily results 0.87). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length. It is not a way to trade with less market impact: the five charts often enter together, and all leave at the session's close together.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 8 contracts (capital about $2,697,656, $512 a day); two thirds up to 57 ($19,280,543, $2,695 a day); the net result a day still grows at 150 contracts, the largest size searched ($50,955,245, $4,604 a day); participation limit: not met even by one contract (46.8% of the entries and 43.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $466,296, $86 a day); two thirds up to 106 ($3,540,687, $485 a day); the net result a day still grows at 150 contracts, the largest size searched ($5,015,685, $615 a day); participation limit: not met even by one contract (29.9% of the entries and 14.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $1,530,237, $161 a day); two thirds up to 45 ($9,849,755, $764 a day); most net result a day at 148 contracts ($32,467,133, $1,325 a day); participation limit: not met even by one contract (23.2% of the entries and 13.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $75,416, $6 a day); two thirds up to 16 ($402,967, $23 a day); most net result a day at 47 contracts ($1,186,720, $38 a day); participation limit: not met even by one contract (31.0% of the entries and 20.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 4.9% late there); 90% of the one-contract Sharpe ratio up to 5 ($311 a day, Sharpe 0.63), two thirds up to 5 ($311 a day, Sharpe 0.63); ES: at least nine tenths of the executed exits on time up to 25 contracts (the largest size of the tested ladder that still does; 4.6% late there); 90% of the one-contract Sharpe ratio up to 15 ($346 a day, Sharpe 0.35), two thirds up to 15 ($346 a day, Sharpe 0.35).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.72 against −0.05 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.74 and −0.04): on NQ 0.62 over the whole history and 1.18 for 2024-26 (reference set-up: −0.22 and −0.91), on ES 0.39 and 0.75 (0.33 and 0.62), on MNQ 0.61 and 1.17 (−0.26 and −0.91), on MES 0.42 and 0.64 (0.39 and 0.52). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.56 on NQ and −0.28 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.69 and 0.26 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Where candidate `s1`'s settings sit in the two grids: In the first grid the bar period 19 was the largest value tested. The second grid tested 14, 19, 24 and 29 and its choice has 19 again. No setting of it is on the same edge of both grids.
- Candidate `s1` (delivered) scored 0.72. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` scored 0.71. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the first grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.05 (the study's final choice, `s1`, on the same days 0.69); NQ, chosen from both instruments' earlier years: −0.56 (the study's final choice, `s1`, on the same days 0.69); ES, chosen from the instrument's own earlier years: −0.08 (the study's final choice, `s1`, on the same days 0.26); ES, chosen from both instruments' earlier years: −0.28 (the study's final choice, `s1`, on the same days 0.26). The reference set-up is not a set of this grid, so it has no figure here.
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.47 (the study's final choice, `s1`, on the same days 1.02); NQ, chosen from both instruments' earlier years: 0.42 (the study's final choice, `s1`, on the same days 1.02); ES, chosen from the instrument's own earlier years: 0.24 (the study's final choice, `s1`, on the same days 0.26); ES, chosen from both instruments' earlier years: 0.27 (the study's final choice, `s1`, on the same days 0.67). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.05) | −$65 (−0.28 / −0.93; $295,760; −0.57) | −$8 (−0.33 / −0.93; $29,843; −0.58) | $21 (0.33 / 0.58; $30,877; 0.48) | **$3 (0.42 / 0.51; $2,473; 0.45)** |
| `s1` (0.72), delivered | $70 (0.66 / 1.13; $48,335; 0.90) | $7 (0.65 / 1.11; $4,862; 0.89) | $25 (0.37 / 0.46; $42,251; 0.57) | $2 (0.27 / 0.36; $3,437; 0.53) |
| `s1b` (0.71) | $44 (1.41 / 1.78; $10,578; 1.27) | $4 (1.39 / 1.71; $1,064; 1.22) | $1 (0.05 / −0.23; $19,454; 0.05) | $1 (0.27 / −0.08; $1,588; 0.29) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `LongMACDexit` 5 → 10, `MACDSmoothPeriod` 9 → 6, `ShortMACDexit` -10 → -15, `TP` 5000000 → 150, bar period (minutes) 19 → 14; ES and MES: `LongMACDexit` 1 → 2, `MACDSmoothPeriod` 9 → 6, `ShortMACDexit` -2 → -3, `TP` 1000000 → 30, bar period (minutes) 19 → 14.
- **On MES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 576 sets per market.

First-grid choice: LongMACDexit=5, MACDFastPeriod=12, MACDSmoothPeriod=9, SL=5000000, ShortMACDexit=-10, TP=5000000, BarMinutes=19 (NQ); LongMACDexit=1, MACDFastPeriod=12, MACDSmoothPeriod=9, SL=1000000, ShortMACDexit=-2, TP=1000000, BarMinutes=19 (ES).
Bars: [9, 14, 19] -> [14, 19, 24, 29] (upper edge, beyond it).

- LongMACDexit: NQ [5], ES [1] (kept: the two markets' lists came out of different length)
- MACDFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- MACDSmoothPeriod: NQ [9, 11, 13], ES [9, 11, 13] (upper edge, beyond it)
- SL: NQ [5000000], ES [1000000] (upper edge is an 'off' value: kept)
- ShortMACDexit: NQ [-12, -10, -8], ES [-3, -2, -1] (refined: half-gaps)
- TP: NQ [5000000], ES [1000000] (upper edge is an 'off' value: kept)

Sets per market per bar period: 27; per market: 108.

</details>


### `Strategy41`

*Version:* the author's release.

Strategy 41 buys a downward MACD crossover when the signal line is above its upper threshold and sells short an upward crossover when the signal line is below its lower threshold. A tick stop, a tick target or a MACD level crossing can close a position, including on days excluded from entry.

- **Entry rule:** At a primary bar close, read MACD(Close, 12, 26, 9).Avg[0]. If it is strictly below MACDMinimum=-18 and the MACD line crosses above its average with a one-bar lookback, submit a short market entry. If the average is strictly above MACDMaximum=12 and the line crosses below its average with a one-bar lookback, submit a long market entry. Both entries require the date of the current primary bar to fall outside Friday.
- **Exits:** A cross below ShortMACDexit=-2 on the MACD line submits a short market exit. A cross above LongMACDexit=2 submits a long market exit. Both use a one-bar lookback and are checked on Friday too. Independent tests run in order of short entry, short exit, long entry and long exit. Managed orders attach a stop-market at SL=25 ticks and a limit target at TP=100000 ticks relative to the entry, with StopTargetHandling=StopTargetHandling.PerEntryExecution. IsExitOnSessionCloseStrategy=false lets positions carry across the close.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The strategy returns if BarsInProgress is nonzero or CurrentBars[0] is below 1. Its only calendar filter is the Friday entry exclusion. There is no intraday window or P&L limit.
- **Size:** All four market-order calls pass Convert.ToInt32(DefaultQuantity), so entries and MACD exits use the platform quantity. The class defines no position-sizing parameter.
- **Documented set-up:** The January 2022 source describes NQ 36-range bars with MACDMaximum=12, MACDMinimum=-18, SL=25, TP=100000, LongMACDexit=2 and ShortMACDexit=-2, High one-tick fills, Slippage=0 and session-close exit disabled. The 2022 optimization workbook lists 45-minute NQ, 106-minute ES, 24-minute FDAX, 90-minute YM and 103-minute RTY bars at the same six parameter values. The August 2, 2023 report lists 30-minute NQ and 13-minute YM bars for July. The September 2023 chart lists 36-minute NQ and 40-minute MNQ bars with a target of 1,000,000 ticks and the other five parameters at their original values. The Q2 2025 incubator lists ES 22-minute and NQ 59-minute bars at the six original defaults. Neither of those rows states an intraday window.
- **Needs:** Both the strategy and NinjaTrader’s standard MACD source are included in the download. The strategy calls MACD on primary-series closes. The strategy adds no secondary signal series or custom indicator. OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 request one-tick data for historical fills.
- **Limits:** The source describes TP=100000 as unlimited and submits that finite tick distance to SetProfitTarget. The Friday restriction applies to entries only.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:2-5`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:99-109`, `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:121-153`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs:25-63`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs:68-76`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs:80-114`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs:118-153`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:118-118`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:159-159`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:170-170`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:270-270`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:304-304`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:85-85`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:2-4`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:168-168`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:74-75`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:7-7`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:34-34`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`, `independent-strategies/catalogue/strategy-41.md:17-31`, `independent-strategies/catalogue/strategy-41.md:47-53`, `strategies/strategy-41.md:30-34`, `downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Indicators/@MACD.cs:27-59`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:20-20`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:21-27`.

**Files.** [`Strategy41.cs`](../../downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Strategies/Strategy41.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-41__1VU0zQgD_RFq7dUo4zJq3jN9HdHsZWYL0/src/Indicators/@MACD.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

43 rows of the author's own result sheets and posts name this class (30 forward test, 8 backtest, 5 optimization), in 14 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 minute | 2022-09-08 to 2023-09-08 | $38,620 | 2.33 | -$6,670 | 234 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MNQ | 40 minute | 2022-09-08 to 2023-09-08 | $2,958 | 2.16 | -$1,094 | 213 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NQ | 30 minute | 2022-07-01 to 2023-07-01 | $31,235 | 1.95 | -$6,480 | 268 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | YM | 13 minute | 2022-07-01 to 2023-07-01 | $14,565 | 1.28 | -$6,520 | 470 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $25,615 | 1.42 | -$9,930 | 538 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:53` |
| optimization | FDAX | 24 Minute | 2021-09-01 to 2022-09-02 | $62,625 | 1.66 | -$19,475 | 164 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 159 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 28).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 549 | $6,085 | 0.63 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 22-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `SL=25`, `TP=100000`, `LongMACDexit=2`, `ShortMACDexit=-2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MACDFastPeriod=12`, `MACDSlowPeriod=26`, `MACDSmoothPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests). Needs tick data: High order fill resolution uses one-tick history.
- **Comparison with the author's class:** 2,442 identical trades on NQ, 22-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.59 against -0.11 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.60 against -0.07). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy41Optimized.cs`](../optimized-originals/Strategy41Optimized.cs), labeled `Strategy41Optimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, and set `MACDMaximum=12`, `MACDMinimum=-18`, `SL=44`, `TP=50`, `LongMACDexit=2`, `ShortMACDexit=-2`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults, gives exactly the trades of the study's final runs: NQ (329 trades), ES (359 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MACDMaximum` 12 → 60, `MACDMinimum` -18 → -90, `ShortMACDexit` -2 → -10, `LongMACDexit` 2 → 10, `SL` 25 → 219, `TP` 100000 → 250, bar period (minutes) 22 → 30.
- **Changed from the reference set-up, ES and MES:** `SL` 25 → 44, `TP` 100000 → 50, bar period (minutes) 22 → 30.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,434 | −$45 | −0.71 | −0.85 | 0.80 | $94,454 |
| Optimized (delivered) | NQ | 329 | $6 | 0.18 | 0.42 | 1.07 | $19,332 |
| Reference set-up | MNQ | 2,408 | −$5 | −0.84 | −1.12 | 0.78 | $11,221 |
| Optimized (delivered) | MNQ | 328 | $1 | 0.18 | 0.23 | 1.07 | $1,989 |
| Reference set-up | ES | 288 | $6 | 0.13 | 0.45 | 1.10 | $21,299 |
| Optimized (delivered) | ES | 358 | $7 | 0.40 | 1.17 | 1.16 | $13,776 |
| Reference set-up | MES | 228 | $1 | 0.19 | 0.37 | 1.12 | $1,224 |
| Optimized (delivered) | MES | 282 | $1 | 0.70 | 0.94 | 1.26 | $543 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$45 → $6 (Sharpe −0.71 → 0.18, since 2024 −0.85 → 0.42); MNQ −$5 → $1 (Sharpe −0.84 → 0.18, since 2024 −1.12 → 0.23); ES $6 → $7 (Sharpe 0.13 → 0.40, since 2024 0.45 → 1.17); MES $1 → $1 (Sharpe 0.19 → 0.70, since 2024 0.37 → 0.94).
- **With the costs doubled** (net result a day at one contract): NQ $6 → $2; MNQ $1 → $0.01; ES $7 → $4; MES $1 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 214%; MNQ 216%; ES 107%; MES 67%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 −$15,166, 2021 $10,113, 2022 −$736, 2023 $4,130, 2024 −$3,798, 2025 $25,943, 2026 −$9,062; ES 2019 −$1,165, 2020 −$4,736, 2021 −$2,096, 2022 −$118, 2023 $4,777, 2024 $7,548, 2025 $8,216, 2026 $1,794.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 28: 0.12, 29: −0.06, **30: 0.38**, 31: 0.02, 32: 0.23 (mean 0.14; the five side by side 0.15, mean correlation of their daily results 0.72); ES 28: 0.49, 29: 0.93, **30: 0.82**, 31: 0.79, 32: 0.90 (mean 0.79; the five side by side 0.90, mean correlation of their daily results 0.68). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length. It is not a way to trade with less market impact: the five charts often enter together, and all leave at the session's close together.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $99,340, $6 a day); two thirds up to 1 ($99,340, $6 a day); most net result a day at 2 contracts ($199,522, $6 a day); participation limit: not met even by one contract (66.0% of the entries and 61.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $9,973, $1 a day); two thirds up to 2 ($19,990, $1 a day); most net result a day at 3 contracts ($30,046, $1 a day); participation limit: not met even by one contract (26.8% of the entries and 24.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $54,854, $7 a day); two thirds up to 4 ($220,508, $20 a day); most net result a day at 9 contracts ($498,361, $24 a day); participation limit: not met even by one contract (19.6% of the entries and 19.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $11,884, $2 a day); two thirds up to 5 ($29,884, $4 a day); most net result a day at 15 contracts ($91,873, $7 a day); participation limit: not met even by one contract (33.0% of the entries and 35.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 1 contract (the largest size of the tested ladder that still does; 4.4% late there); 90% of the one-contract Sharpe ratio up to 1 ($12 a day, Sharpe 0.38), two thirds up to 1 ($12 a day, Sharpe 0.38); ES: at least nine tenths of the executed exits on time up to 3 contracts (the largest size of the tested ladder that still does; 5.4% late there); 90% of the one-contract Sharpe ratio up to 3 ($20 a day, Sharpe 0.42), two thirds up to 3 ($20 a day, Sharpe 0.42).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.59 against −0.11 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.60 and −0.07): on NQ 0.26 over the whole history and 0.49 for 2024-26 (reference set-up: −0.47 and −0.35), on ES 0.35 and 1.30 (0.09 and 0.44), on MNQ 0.28 and 0.30 (−0.50 and −0.56), on MES 0.71 and 1.06 (0.11 and 0.35). **On NQ the gain comes from the later years:** 2019 to 2022 net −$5,789 together and 2023 to 2026 net $17,214. **On ES the gain comes from the later years:** 2019 to 2022 net −$8,116 together and 2023 to 2026 net $22,336. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.15 on NQ and 0.03 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.67 and 0.64 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.75. In 75% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `TP` 250 (the smallest value tested).
- Candidate `s1` scored 0.52. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.52. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.59. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.58 (the study's final choice, `s2`, on the same days 0.67); NQ, chosen from both instruments' earlier years: −0.15 (the study's final choice, `s2`, on the same days 0.67); ES, chosen from the instrument's own earlier years: 0.43 (the study's final choice, `s2`, on the same days 0.64); ES, chosen from both instruments' earlier years: 0.03 (the study's final choice, `s2`, on the same days 0.64). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.11) | −$45 (−0.71 / −0.85; $94,454; −0.41) | −$5 (−0.84 / −1.12; $11,221; −0.53) | $6 (0.13 / 0.45; $21,299; 0.27) | $1 (0.19 / 0.37; $1,224; 0.23) |
| `s1` (0.52) | **$16 (0.40 / 0.61; $17,492; 0.54)** | **$2 (0.37 / 0.41; $1,479; 0.43)** | $3 (0.16 / 0.93; $22,212; 0.51) | $1 (0.60 / 0.64; $559; 0.61) |
| `s1b` (0.52) | **$17 (0.42 / 0.65; $17,492; 0.59)** | **$2 (0.39 / 0.44; $1,479; 0.46)** | $3 (0.14 / 0.90; $21,048; 0.47) | $1 (0.58 / 0.60; $525; 0.56) |
| `s2` (0.59), delivered | $6 (0.18 / 0.42; $19,332; 0.38) | $1 (0.18 / 0.23; $1,989; 0.29) | $7 (0.40 / 1.17; $13,776; 0.82) | $1 (0.70 / 0.94; $543; 0.89) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `SL` 219 → 175, `TP` 250 → 500; ES and MES: `SL` 44 → 35, `TP` 50 → 100.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `ShortMACDexit` -10 → -5, `LongMACDexit` 10 → 15, `SL` 219 → 175, `TP` 250 → 500; ES and MES: `ShortMACDexit` -2 → -1, `LongMACDexit` 2 → 3, `SL` 44 → 35, `TP` 50 → 100.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 576 sets per market.

First-grid choice: LongMACDexit=10, MACDFastPeriod=12, SL=175, ShortMACDexit=-10, TP=500, BarMinutes=30 (NQ); LongMACDexit=2, MACDFastPeriod=12, SL=35, ShortMACDexit=-2, TP=100, BarMinutes=30 (ES).
Bars: [14, 22, 30] -> [22, 30, 38, 46] (upper edge, beyond it).

- LongMACDexit: NQ [8, 10, 12], ES [1, 2, 3] (refined: half-gaps)
- MACDFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- SL: NQ [175, 219, 263], ES [35, 44, 53] (upper edge, beyond it)
- ShortMACDexit: NQ [-10], ES [-2] (kept: the two markets' lists came out of different length)
- TP: NQ [250, 375, 500], ES [50, 75, 100] (lower edge, beyond it)

Sets per market per bar period: 81; per market: 324.

</details>


### `Strategy41_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 41 sells upward MACD crosses when the signal line is below its lower threshold and buys downward crosses when the signal line is above its upper threshold. The forward-test version applies a Central evening window, sets order size and direction, and can flatten a position when the window ends.

- **Entry rule:** On a primary bar close inside the time window, the first entry test submits a short market order when MACD(Close, 12, 26, 9).Avg[0] is strictly below MACDMinimum=-18 and the MACD line crosses above its average within one bar. The long test submits a market order when that average is strictly above MACDMaximum=12 and the line crosses below its average within one bar. Both entries require the primary bar timestamp to fall on a day other than Friday. A long-only selection blocks shorts and a short-only selection blocks longs.
- **Exits:** Inside the window, a one-bar cross of the MACD line below ShortMACDexit=-2 submits a market exit for a short. A one-bar cross above LongMACDexit=2 submits a market exit for a long. The four tests are independent and run in short entry, short exit, long entry, long exit order. At DataLoaded the strategy configures a non-simulated stop-market order SL=25 ticks from entry and a limit profit target TP=100000 ticks from entry. StopTargetHandling=StopTargetHandling.PerEntryExecution. With FlattenAtWindowEnd=true an outside-window close submits a market exit for an open position and returns. Outside-window closes always skip the MACD tests. IsExitOnSessionCloseStrategy=false.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The update guard requires BarsInProgress equal to zero and CurrentBars[0] at least 1, and BarsRequiredToTrade=20. With EnableTimeFilter=true the time gate compares the current bar timestamp to StartTime=171500 inclusive and EndTime=183000 exclusive on the Central clock. A start later than the end wraps through midnight. Disabling the time filter bypasses its flatten branch. Direction=TradeDir.Both allows entries on both sides. Friday blocks entries while leaving exits active.
- **Size:** Quantity=1 is passed to each entry and each explicit exit. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Documented set-up:** The July 2026 Q3/Q4 table specifies the Core Strategy 41 deployment on 22-minute ES bars, long and short, from 17:15 inclusive to 18:30 exclusive in US Central time. The live book for July 19–24 records the same bars and window. The enhanced source sets EnableTimeFilter=true, StartTime=171500, EndTime=183000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. Its signal and exit defaults are MACDMaximum=12, MACDMinimum=-18, SL=25, TP=100000, LongMACDexit=2 and ShortMACDexit=-2.
- **Needs:** Uses NinjaTrader’s built-in MACD of the primary Close and its CrossAbove and CrossBelow functions. The strategy adds no data series and requires no custom indicator file. Historical order fills use tick data with OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1.
- **Limits:** The author uses “unlimited” to describe the finite TP=100000 tick target submitted by the source. Window-end flattening waits for an outside-window primary bar close, which can occur after 18:30. If flattening is disabled, working protective orders can still fill outside the window. Applying the class to an instrument other than ES prints a warning and continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-01-12-automated-trading-strategy-41-and/index.md:2-5`, `strategies/strategy-41.md:23-27`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:4-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-41.md:38-38`, `strategies/strategy-41.md:57-57`, `strategies/strategy-41.md:76-82`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:20-20`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:4-4`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:23-23`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:87-87`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:96-96`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174-174`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:14-29`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:31-56`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:57-86`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:89-115`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:117-146`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs:149-197`.

**Files.** [`Strategy41_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy41_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES | 22 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 22 | 2019-01-01 to 2026-11-13 | 60 | $462 | 0.06 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 22-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `SL=25`, `TP=100000`, `LongMACDexit=2`, `ShortMACDexit=-2`, `EnableTimeFilter=true`, `StartTime=171500`, `EndTime=183000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MACDFastPeriod=12`, `MACDSlowPeriod=26`, `MACDSmoothPeriod=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Needs tick data: the reference uses High historical fill resolution with a one-tick fill series. Non-ES instruments print the intended-market warning and continue processing the primary bars.
- **Comparison with the author's class:** 278 identical trades on NQ, 22-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
