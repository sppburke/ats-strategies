# Strategy 29: the author's open-source classes

Written 2026-11-30 22:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-29.md`](../../strategies/strategy-29.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 29 | NQ | Observe | live | 5 | 6 | 50 | 1.29 | $4,700 | $940 | -$16,210 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 66). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy29`

*Version:* the author's release.

Strategy 29 buys upward crosses and sells downward crosses between two pairs of volume-weighted moving averages. The averages all use 15-minute NQ closes, while the primary chart sets the instrument traded and the timing of the four order checks.

- **Entry rule:** On a primary bar close, test four independent conditions in source order with a one-bar lookback. Enter short when the 36-period VWMA crosses below the 72, enter long when the 36 crosses above the 72, enter short when the 18 crosses below the 36, and enter long when the 18 crosses above the 36. Each qualifying condition calls EnterShort or EnterLong with the integer DefaultQuantity and an empty signal name. An average remaining above or below the other does not by itself trigger an order.
- **Exits:** An opposite market entry can reverse the existing position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit by default. The order logic has no separate exit signal, stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The code processes BarsInProgress 0 only and requires the current bar index to be at least 1 on both series. It sets BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no clock or weekday entry filter.
- **Size:** Every market entry passes Convert.ToInt32(DefaultQuantity). The class does not assign DefaultQuantity or vary order size with performance. The August 2, 2023 update lists two contracts for its HG setup.
- **Documented set-up:** The August 2021 release used NQ on 30-minute bars and instructed readers to disable the 17:00 Eastern (16:00 Central) close. The table through March 1, 2022 listed NQ at 30 minutes for “both legs” with no exit on close. The table through December 1, 2022 listed NQ 50-minute and ES 43-minute, with 45/180/40 and a 17:00 Eastern autoclose in the header. The April 9, 2023 report linked the table through April 1, which listed both NQ and ES at 52 minutes with VMA1period=45, VMA2period=180 and SL=40. Its spreadsheet header specified autoclose at 17:00 Eastern (16:00 Central) and gave no entry window. On August 2, 2023 the author proposed adding HG at 50 minutes. The November 2026 NQ deployment page gives no bars or parameters.
- **Needs:** The executable source adds an NQ 06-23 Last series at 15-minute resolution. The download includes NinjaTrader’s VWMA indicator source. Three instances read Closes[1] with periods 36, 72 and 18. All four market entries use the primary series. The class has no tick callback or custom indicator dependency.
- **Limits:** VMA1period, VMA2period and SL appear on the settings panel but do not feed the compiled order logic. The release describes the 18/36 tests as using the default series, whereas the shipped code uses the same NQ secondary for all three VWMAs. Its SetDefaults enables session-close exits despite the original 30-minute description. The April sheet mentions a secondary one-tick feed in its general header. This class explicitly adds only the 15-minute NQ series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-29.md:20-31`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-29/index.md:2-5`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-29/index.md:45-75`, `content/strategy-descriptions/2021-08-10-automated-trading-strategy-29/index.md:111-115`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-5`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:56-59`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:41-44`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:1-4`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:42-43`, `forwardtest/strategy/strategy-29.md:12-22`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:24-33`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:35-64`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:65-75`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:77-110`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs:112-132`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:33-33`, `content/the-mudder-report/2023-04-09-the-mudder-report-30-40223-040723/index.md:3-3`, `content/the-mudder-report/2023-04-09-the-mudder-report-30-40223-040723/index.md:34-38`, `content/the-mudder-report/2023-01-23-the-mudder-report-30-11523-12023/index.md:50-50`, `content/the-mudder-report/2023-02-12-the-mudder-report-30-2523-021023/index.md:40-40`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-161`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Indicators/@VWMA.cs:2-2`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Indicators/@VWMA.cs:27-36`, `downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Indicators/@VWMA.cs:94-103`.

**Files.** [`Strategy29.cs`](../../downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Strategies/Strategy29.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-29-nt8__166qKSHwBaGvIwhSbh2F0xV_z5Q5cE0sb/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

22 rows of the author's own result sheets and posts name this class (22 backtest), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | HG | 50 minute | 2022-07-01 to 2023-07-01 | $33,937 | 1.49 | -$6,987 | 272 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 52 minute | 2022-04-01 to 2023-04-01 | $111,100 | 1.39 | -$30,650 | 301 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:42`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 43 |
| backtest | FDAX | 43 minute | 2022-04-01 to 2023-04-01 | $85,950 | 1.44 | -$15,075 | 257 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:39`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 40 |
| backtest | EMD | 52 minute | 2022-04-01 to 2023-04-01 | $75,960 | 1.34 | -$37,310 | 270 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:40`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 41 |
| backtest | ES | 52 minute | 2022-04-01 to 2023-04-01 | $75,875 | 1.43 | -$22,887 | 301 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:41`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 42 |
| backtest | YM | 52 minute | 2022-04-01 to 2023-04-01 | $44,795 | 1.36 | -$16,510 | 301 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:44`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 45 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 21).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 3,565 | $26,805 | 0.05 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 50-minute bars; `VMA1period=45`, `VMA2period=180`, `SL=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastVwmaPeriod=18`, `MiddleVwmaPeriod=36`, `SlowVwmaPeriod=72`, `CrossLookbackBars=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). For a like-for-like trade-list comparison, use NQ 12-26 as primary with the same history and trading-hours settings on both sides. The replica always uses NQ 12-26 as its 15-minute input. Use Standard fill for both classes. Their native source default requests High. The ranked sheet header mentions an added one-tick series. The archived class adds only 15-minute NQ bars.
- **Comparison with the author's class:** 2,419 identical trades on NQ, 50-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.61 against 0.02 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.71 against 0.02). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy29Optimized.cs`](../optimized-originals/Strategy29Optimized.cs), labeled `Strategy29Optimized`; its defaults are the settings for NQ and MNQ on 45-minute bars. ES and MES: 45-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1880 trades), ES (1848 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FastVwmaPeriod` 18 → 14, `MiddleVwmaPeriod` 36 → 66, `SlowVwmaPeriod` 72 → 146, bar period (minutes) 50 → 45.
- **Changed from the reference set-up, ES and MES:** `FastVwmaPeriod` 18 → 14, `MiddleVwmaPeriod` 36 → 66, `SlowVwmaPeriod` 72 → 146, bar period (minutes) 50 → 45.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,391 | $134 | 0.59 | 0.50 | 1.14 | $98,015 |
| Optimized (delivered) | NQ | 1,863 | $131 | 0.66 | 1.24 | 1.17 | $92,630 |
| Reference set-up | MNQ | 2,343 | $7 | 0.33 | −0.19 | 1.07 | $14,714 |
| Optimized (delivered) | MNQ | 1,749 | $5 | 0.26 | 0.58 | 1.06 | $11,651 |
| Reference set-up | ES | 2,448 | −$40 | −0.33 | 0.12 | 0.93 | $138,503 |
| Optimized (delivered) | ES | 1,825 | $35 | 0.34 | 0.24 | 1.09 | $44,482 |
| Reference set-up | MES | 1,529 | $0.4 | 0.03 | 0.08 | 1.01 | $10,945 |
| Optimized (delivered) | MES | 1,139 | $3 | 0.28 | 0.81 | 1.07 | $7,586 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $134 → $131 (Sharpe 0.59 → 0.66, since 2024 0.50 → 1.24); MNQ $7 → $5 (Sharpe 0.33 → 0.26, since 2024 −0.19 → 0.58); ES −$40 → $35 (Sharpe −0.33 → 0.34, since 2024 0.12 → 0.24); MES $0.4 → $3 (Sharpe 0.03 → 0.28, since 2024 0.08 → 0.81). **On NQ, MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MNQ.
- **With the costs doubled** (net result a day at one contract): NQ $131 → $105; MNQ $5 → $2; ES $35 → $11; MES $3 → −$0.4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 297%; MNQ 718%; ES 579%; MES 667%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $18,940, 2020 $17,620, 2021 $5,430, 2022 −$25,720, 2023 $13,405, 2024 $89,210, 2025 −$1,435, 2026 $149,390; ES 2019 $8,508, 2020 $20,947, 2021 $20,926, 2022 $7,268, 2023 −$8,909, 2024 −$3,983, 2025 $20,042, 2026 $6,058.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 43: 0.32, 44: −0.35, **45: 0.97**, 46: −0.43, 47: −0.49 (mean 0.00; the five side by side 0.04, mean correlation of their daily results 0.04; 4% of their entries and 65% of their exits fall on the same time and side as one on another of the five charts); ES 43: 0.24, 44: −1.13, **45: 0.46**, 46: −0.22, 47: −0.43 (mean −0.22; the five side by side −0.42, mean correlation of their daily results 0.08; 4% of their entries and 63% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,258,873, $243 a day); two thirds up to 8 ($5,041,819, $714 a day); most net result a day at 20 contracts ($12,625,455, $1,031 a day); participation limit: not met even by one contract (42.1% of the entries and 59.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $63,254, $5 a day); two thirds up to 3 ($189,871, $11 a day); most net result a day at 6 contracts ($379,965, $14 a day); participation limit: not met even by one contract (27.8% of the entries and 52.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $644,410, $63 a day); two thirds up to 6 ($1,934,155, $142 a day); most net result a day at 14 contracts ($4,515,945, $194 a day); participation limit: not met even by one contract (12.5% of the entries and 2.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $38,547, $3 a day); two thirds up to 4 ($154,290, $9 a day); most net result a day at 7 contracts ($270,128, $11 a day); participation limit: not met even by one contract (23.4% of the entries and 12.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 9.2% late there); 90% of the one-contract Sharpe ratio up to 4 ($437 a day, Sharpe 0.57), two thirds up to 6 ($617 a day, Sharpe 0.54); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 7.4% late there); 90% of the one-contract Sharpe ratio up to 20 ($563 a day, Sharpe 0.29), two thirds up to 50 ($1,182 a day, Sharpe 0.25).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.61 against 0.02 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.71 and 0.02): on NQ 0.65 over the whole history and 1.29 for 2024-26 (reference set-up: 0.44 and 0.39), on ES 0.54 and 0.38 (−0.61 and −0.12), on MNQ 0.20 and 0.75 (0.39 and −0.34), on MES 0.27 and 0.83 (−0.08 and 0.07). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$3,601 together and 2024 to 2026 net $7,967. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.15 on NQ and −0.02 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.60 and 0.43 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MiddleVwmaPeriod` 66 (the largest value tested); `SlowVwmaPeriod` 146 (the largest value tested).
- Candidate `s1` scored 0.41. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.27. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.61. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.13 (the study's final choice, `s2`, on the same days 0.60, the reference set-up 0.38); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.15 (the study's final choice, `s2`, on the same days 0.60, the reference set-up 0.38); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.10 (the study's final choice, `s2`, on the same days 0.43, the reference set-up −0.60); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.02 (the study's final choice, `s2`, on the same days 0.43, the reference set-up −0.60). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.02) | $134 (0.59 / 0.50; $98,015; 0.42) | $7 (0.33 / −0.19; $14,714; 0.03) | −$40 (−0.33 / 0.12; $138,503; −0.37) | $0.4 (0.03 / 0.08; $10,945; −0.00) |
| `s1` (0.41) | $122 (0.57 / 1.24; $69,725; 0.87) | **$14 (0.68 / 0.74; $8,007; 0.71)** | $30 (0.26 / 0.73; $96,904; 0.37) | −$2 (−0.17 / −0.23; $6,863; −0.30) |
| `s1b` (0.27) | $98 (0.41 / 0.61; $123,755; 0.47) | **$8 (0.33 / 0.67; $10,775; 0.49)** | −$22 (−0.17 / 0.50; $127,578; −0.01) | −$1 (−0.06 / 0.58; $9,073; 0.13) |
| `s2` (0.61), delivered | $131 (0.66 / 1.24; $92,630; 0.97) | $5 (0.26 / 0.58; $11,651; 0.48) | $35 (0.34 / 0.24; $44,482; 0.46) | $3 (0.28 / 0.81; $7,586; 0.55) |

- Candidate `s1`, what differs from the delivered settings: `MiddleVwmaPeriod` 66 → 44, `SlowVwmaPeriod` 146 → 98, bar period (minutes) 45 → 50 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `CrossLookbackBars` 1 → 3, `FastVwmaPeriod` 14 → 22, `MiddleVwmaPeriod` 66 → 44, `SlowVwmaPeriod` 146 → 98, bar period (minutes) 45 → 70 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1875 sets per market.

First-grid choice: CrossLookbackBars=1, FastVwmaPeriod=14, MiddleVwmaPeriod=44, SlowVwmaPeriod=98, BarMinutes=50 (NQ); CrossLookbackBars=1, FastVwmaPeriod=14, MiddleVwmaPeriod=44, SlowVwmaPeriod=98, BarMinutes=50 (ES).
Bars: [30, 40, 50, 60, 70] -> [40, 45, 50, 55, 60] (refined: half-gaps (neighbours and midpoints)).

- CrossLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- FastVwmaPeriod: NQ [12, 14, 16], ES [12, 14, 16] (refined: half-gaps)
- MiddleVwmaPeriod: NQ [44, 55, 66], ES [44, 55, 66] (upper edge, beyond it)
- SlowVwmaPeriod: NQ [98, 122, 146], ES [98, 122, 146] (upper edge, beyond it)

Sets per market per bar period: 27; per market: 135.

</details>

- **Independent review** ([b03](../optimized-originals/reviews/b03.md), 2026-11-30 20:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 6, 7, 12, 13. The reviewer on the weight of the evidence (figures as they were on that day): 1,875/135 settings. The point scored 0.73 and its neighbourhood 0.32. Joint walk-forward was −0.15/−0.02. NQ’s 2024 and 2026 supplied $238,600 of $266,840. The five-length means are 0.00/−0.22, top shares 297%/579%, and doubled costs leave $105/$11 with MES negative.
