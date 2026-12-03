# Strategy 24: the author's open-source classes

Written 2026-12-02 20:52 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-24.md`](../../strategies/strategy-24.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 24 | NQ | Observe | live | 5 | 5 | 20 | 0.04 | -$22,855 | -$4,571 | -$22,855 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 220). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy24`

*Version:* the author's release.

Strategy 24 trades volume-weighted moving average crossovers. It evaluates long signals on 5-minute NQ closes and short signals on 15-minute NQ closes when the primary bar closes.

- **Entry rule:** Calculate=Calculate.OnBarClose. On a primary-series update, CrossBelow(VWMA1, VWMA2, 1) submits EnterShort at market. VWMA1 uses 40 closes and VWMA2 uses 90 closes from Closes[2], the 15-minute series. A separate, subsequent CrossAbove(VWMA3, VWMA4, 1) submits EnterLong at market. VWMA3 uses 45 closes and VWMA4 uses 90 closes from Closes[1], the 5-minute series. Each test requires a directional cross within a one-bar lookback. Both tests can execute on the same primary update.
- **Exits:** An opposite managed entry can reverse an open position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session-close handling by default. The strategy has no explicit exit order, price stop, trailing stop or profit target.
- **Filters and limits:** BarsInProgress != 0 returns immediately. The strategy also returns if any of CurrentBars[0], CurrentBars[1] or CurrentBars[2] is below 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no coded intraday window or weekday filter.
- **Size:** Both market entries use Convert.ToInt32(DefaultQuantity) and an empty signal name. The class has no custom quantity input and does not assign DefaultQuantity.
- **Documented set-up:** The July 2021 release gives a 5-minute NQ primary and recommends holding through the 17:00 Eastern (16:00 Central) close. The post also gives 30 minutes for crypto and recommends continuous trading from Tuesday through Friday. The March 2022 sheet specifies 5 minutes for both legs and no exit on close. The released class fixes its two added series at 5 and 15 minutes. The December 2022 sheet gives NQ and ES 44 minutes with 45/180 and autoclose at 17:00 Eastern (16:00 Central). The author recommended the CME US Index Futures ETH session template for reproducing those tests. The April 2022–April 2023 ranked row gives NQ 44 minutes with 45/180, and its worksheet specifies autoclose at 17:00 Eastern (16:00 Central). The August 2, 2023 portfolio update lists NQ, ES and RTY at 36 minutes and HG at 60 minutes. The published 45/180 values correspond to VMA1period=45 and VMA2period=180 in the class defaults.
- **Needs:** The download includes the built-in VWMA. Its four instances weight 5- and 15-minute NQ Last closing prices by bar volume. The archived source adds 5-minute NQ 06-23 first and 15-minute NQ 06-23 second. It adds no tick series and calls no custom indicator.
- **Limits:** VMA1period and VMA2period are declared and assigned but the four VWMA calls use fixed lengths. The release asks users to hold through the close and the source description says the same. The executable default enables the native close exit. The later 44-minute worksheet specifies autoclose and describes a secondary one-tick series. The released code registers only the 5- and 15-minute series. The source also initializes OrderFillResolution=OrderFillResolution.High, even though it adds two series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-24.md:16-31`, `strategies/strategy-24.md:33-39`, `content/strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md:2-5`, `content/strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md:45-73`, `content/strategy-descriptions/2021-07-27-automated-trading-strategy-24/index.md:93-107`, `downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Strategies/Strategy24.cs:13-34`, `downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Strategies/Strategy24.cs:36-76`, `downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Strategies/Strategy24.cs:79-118`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:2-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:29-29`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:43-44`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:26-26`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:27-27`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-159`, `downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Indicators/@VWMA.cs:28-36`.

**Files.** [`Strategy24.cs`](../../downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Strategies/Strategy24.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-24__1WmQDY6adJnxLWi4_5-iQMxpa5jfG8JDB/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

10 rows of the author's own result sheets and posts name this class (10 backtest), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 minute | 2022-07-01 to 2023-07-01 | $60,045 | 1.68 | -$15,960 | 110 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 36 minute | 2022-07-01 to 2023-07-01 | $32,475 | 1.64 | -$9,087 | 108 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | RTY | 36 minute | 2022-07-01 to 2023-07-01 | $16,155 | 1.51 | -$4,675 | 108 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | HG | 60 minute | 2022-07-01 to 2023-07-01 | $10,188 | 1.51 | -$4,500 | 67 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 44 minute | 2022-04-01 to 2023-04-01 | $54,410 | 1.50 | -$14,410 | 106 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:26`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 27 |
| backtest | NQ | 44 minute | 2021-12-01 to 2022-12-01 | $83,885 | 1.79 | -$14,860 | 103 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:43` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 9).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 1,181 | $78,155 | 0.22 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 44-minute bars; `VMA1period=45`, `VMA2period=180`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ShortFastPeriod=40`, `ShortSlowPeriod=90`, `LongFastPeriod=45`, `LongSlowPeriod=90`, `ShortCrossLookback=1`, `LongCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Use Standard fill for both classes. The source initializes OrderFillResolution.High and adds two secondary series. The published VMA1period and VMA2period inputs are unused by the compiled signal code. Use NQ 12-26 as the primary for trade-list parity so both classes read the same instrument on the 5- and 15-minute series.
- **Comparison with the author's class:** 898 identical trades on NQ, 44-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.76 against 0.12 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.91 against 0.11). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy24Optimized.cs`](../optimized-originals/Strategy24Optimized.cs), labeled `Strategy24Optimized`; its defaults are the settings for NQ and MNQ on 36-minute bars. ES and MES: 36-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (964 trades), ES (953 trades).
- **Changed from the reference set-up, NQ and MNQ:** `LongSlowPeriod` 90 → 144, `ShortFastPeriod` 40 → 24, bar period (minutes) 44 → 36.
- **Changed from the reference set-up, ES and MES:** `LongSlowPeriod` 90 → 144, `ShortFastPeriod` 40 → 24, bar period (minutes) 44 → 36.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 889 | $129 | 0.81 | 0.38 | 1.30 | $72,265 |
| Optimized (delivered) | NQ | 953 | $112 | 0.70 | 0.83 | 1.25 | $55,685 |
| Reference set-up | MNQ | 827 | $14 | 0.90 | 0.82 | 1.35 | $4,709 |
| Optimized (delivered) | MNQ | 886 | $7 | 0.43 | 0.50 | 1.15 | $4,575 |
| Reference set-up | ES | 914 | −$3 | −0.04 | −0.51 | 0.99 | $64,554 |
| Optimized (delivered) | ES | 941 | $58 | 0.76 | 1.27 | 1.26 | $23,293 |
| Reference set-up | MES | 566 | −$2 | −0.25 | −0.60 | 0.92 | $8,852 |
| Optimized (delivered) | MES | 585 | $8 | 0.99 | 0.98 | 1.33 | $2,403 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $129 → $112 (Sharpe 0.81 → 0.70, since 2024 0.38 → 0.83); MNQ $14 → $7 (Sharpe 0.90 → 0.43, since 2024 0.82 → 0.50); ES −$3 → $58 (Sharpe −0.04 → 0.76, since 2024 −0.51 → 1.27); MES −$2 → $8 (Sharpe −0.25 → 0.99, since 2024 −0.60 → 0.98). **On NQ, MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ, MNQ.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $112 → $98; MNQ $7 → $5; ES $58 → $45; MES $8 → $6.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 191%; MNQ 322%; ES 189%; MES 153%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $13,903, 2020 $14,831, 2021 $52,856, 2022 $28,970, 2023 −$16,485, 2024 $30,371, 2025 $34,125, 2026 $69,848; ES 2019 $10,215, 2020 $25,399, 2021 −$12,807, 2022 $10,418, 2023 −$999, 2024 $11,254, 2025 $18,807, 2026 $56,132.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 34: −0.21, 35: 0.05, **36: 0.75**, 37: −0.23, 38: −0.16 (mean 0.04; the five side by side 0.08, mean correlation of their daily results 0.24; 13% of their entries and 70% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 34: −0.55, 35: 0.43, **36: 1.07**, 37: 0.04, 38: 0.22 (mean 0.24; the five side by side 0.41, mean correlation of their daily results 0.24; 13% of their entries and 71% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,527,956, $311 a day); two thirds up to 17 ($8,663,503, $1,276 a day); most net result a day at 48 contracts ($24,489,489, $2,001 a day); participation limit: not met even by one contract (48.6% of the entries and 68.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $97,596, $12 a day); two thirds up to 9 ($439,304, $41 a day); most net result a day at 24 contracts ($1,172,078, $60 a day); participation limit: not met even by one contract (39.5% of the entries and 61.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $1,223,048, $266 a day); two thirds up to 33 ($8,076,016, $1,281 a day); most net result a day at 103 contracts ($25,236,775, $2,146 a day); participation limit: not met even by one contract (25.0% of the entries and 4.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $134,312, $38 a day); two thirds up to 30 ($806,184, $169 a day); most net result a day at 95 contracts ($2,556,609, $285 a day); participation limit: not met even by one contract (37.3% of the entries and 14.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 2.3% late there; 91% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($176 a day, Sharpe 0.58), two thirds up to 3 ($247 a day, Sharpe 0.54); ES: at least nine tenths of the executed exits on time up to 3 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 0.1% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($169 a day, Sharpe 0.74), two thirds up to 3 ($169 a day, Sharpe 0.74).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.76 against 0.12 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.91 and 0.11): on NQ 0.69 over the whole history and 0.82 for 2024-26 (reference set-up: 0.96 and 0.16), on ES 0.78 and 1.37 (−0.08 and −0.61), on MNQ 0.32 and 0.46 (0.83 and 0.76), on MES 0.83 and 0.86 (−0.37 and −0.71). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.27 on NQ and −0.86 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.80 and 0.61 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.77. In 77% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `LongSlowPeriod` 144 (the largest value tested); `ShortFastPeriod` 24 (the smallest value tested); `BarMinutes` 36 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.76. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.42. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.58. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.12 (the study's final choice, `s1`, on the same days 0.80, the reference set-up 1.03); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.27 (the study's final choice, `s1`, on the same days 0.80, the reference set-up 1.03); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.29 (the study's final choice, `s1`, on the same days 0.61, the reference set-up −0.33); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.86 (the study's final choice, `s1`, on the same days 0.61, the reference set-up −0.33). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.12) | $129 (0.81 / 0.38; $72,265; 0.56) | **$14 (0.90 / 0.82; $4,709; 0.79)** | −$3 (−0.04 / −0.51; $64,554; −0.34) | −$2 (−0.25 / −0.60; $8,852; −0.54) |
| `s1` (0.76), delivered | $112 (0.70 / 0.83; $55,685; 0.75) | $7 (0.43 / 0.50; $4,575; 0.39) | $58 (0.76 / 1.27; $23,293; 1.07) | $8 (0.99 / 0.98; $2,403; 0.85) |
| `s1b` (0.42) | $117 (0.74 / 0.65; $66,659; 0.78) | **$9 (0.52 / 0.87; $7,911; 0.66)** | $63 (0.72 / 1.22; $33,156; 0.79) | −$2 (−0.21 / −0.73; $8,780; −0.55) |
| `s2` (0.58) | **$176 (0.89 / 1.05; $42,528; 0.95)** | $5 (0.26 / −0.07; $10,349; 0.02) | $48 (0.47 / 0.79; $39,422; 0.81) | $7 (0.65 / 0.45; $4,139; 0.54) |

- Candidate `s1b`, what differs from the delivered settings: `LongCrossLookback` 1 → 2, `ShortSlowPeriod` 90 → 108 (on every market).
- Candidate `s2`, what differs from the delivered settings: bar period (minutes) 36 → 18 (on every market).
- **On MNQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 6000 sets per market.

First-grid choice: LongCrossLookback=1, LongFastPeriod=45, LongSlowPeriod=144, ShortCrossLookback=1, ShortFastPeriod=24, ShortSlowPeriod=90, BarMinutes=36 (NQ); LongCrossLookback=1, LongFastPeriod=45, LongSlowPeriod=144, ShortCrossLookback=1, ShortFastPeriod=24, ShortSlowPeriod=90, BarMinutes=36 (ES).
Bars: [36, 44, 52, 60] -> [18, 27, 36, 44] (lower edge, beyond it).

- LongCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- LongFastPeriod: NQ [36, 45, 54], ES [36, 45, 54] (refined: half-gaps)
- LongSlowPeriod: NQ [144, 180, 216], ES [144, 180, 216] (upper edge, beyond it)
- ShortCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- ShortFastPeriod: NQ [12, 18, 24], ES [12, 18, 24] (lower edge, beyond it)
- ShortSlowPeriod: NQ [81, 90, 99], ES [81, 90, 99] (refined: half-gaps)

Sets per market per bar period: 81; per market: 324.

Extension (2026-11-30 11:05 Central, after the study of the runs above and before any run of the extension): the choice sits on the shortest bar period of both grids (18 minutes), so the bar periods [9, 13, 15] are added with the same sets; the study and the choice are made again on the whole second grid (7 bar periods, 567 sets per market).

</details>

- **Independent review** ([b01](../optimized-originals/reviews/b01.md), 2026-11-30 14:24; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 7, 8, 9, 10; corrected or answered since: 3, 7, 8. The reviewer on the weight of the evidence (figures as they were on that day): Across 6,000/567 settings, walk-forward scored 0.27/−0.86 and first-grid overfitting was 77%. The delivered bar scores of 0.76/1.07 fall to five-length means of **0.05/0.25**, with lows of **−0.22/−0.55**. The top 5% supplied 190%/189%. Double costs leave $99/$45. Those results describe the chart-feed implementation.


### Strategy 24 with the author's NQ feed

[`Strategy24OptimizedNQFeed.cs`](../optimized-originals/Strategy24OptimizedNQFeed.cs) uses the VWMA signals on NQ's 5- and 15-minute series for the chart's contract month and sends orders to the chart instrument. [Review b01, finding 3](../optimized-originals/reviews/b01.md)

The reference uses the study's saved set-up. Exact settings for each market and feed are in `S/opt/review/f2445/queue_nq_feed.json`, in the rows keyed by the run IDs cited below.

**Defaults of the class.** The author's settings (the study's reference set-up): with the NQ feed they score F 0.52 against 0.51 for the delivered settings (`s1`), and the owner chose on 2026-12-02 that the higher-scoring preset is this class's default; the chart-feed class `Strategy24Optimized` keeps its own. Run at these defaults on the test machine on 2026-12-02 on NQ and ES (runs `chk_nqf_Strategy24_NQ` and `chk_nqf_Strategy24_ES`, no setting applied), the class gave every trade of the reference set-up's author's-NQ-feed runs below (`afin1_oStrategy24_f2445_nqfeed_reference_NQ` and `_ES`), row for row (`S/opt/orig/identity_2026-12-02_nqfeed_defaults.json`).

F on NQ, MNQ, ES, MES. Both feeds and both presets use the same scoring markets. The first line in each market cell shows full / recent range-normalized Sharpe and their mean (market score). The second line gives trades priced, net dollars per session at one contract, plain Sharpe (full, then recent), daily profit factor and largest daily-closing drawdown in dollars. The recent window starts in 2024. F averages the mini and micro scores within each eligible index, then averages the indices. Sources are the fresh Analyzer rows in the study scratchpad (S). Calculations use `S/opt/lib/finals.py` lines 65–96, `S/opt/lib/mkreport.py` lines 86–110 and `S/opt/deliver/build_ats.py` lines 170–198.

**Delivered settings (`s1`).** F on NQ, MNQ, ES, MES, chart feed **0.76**, author’s NQ feed **0.51**.

NQ identity · Identical (964 ordered trades). `S/results/afin1_oStrategy24_f2445_chart_s1_NQ/trades.csv` rows 1–964 and `S/results/afin1_oStrategy24_f2445_nqfeed_s1_NQ/trades.csv` rows 1–964

| Traded market | Chart feed | Author’s NQ feed | Chart and NQ feed sources |
|---|---|---|---|
| NQ | 0.69 / 0.82 · 0.75<br>953 · $112 · 0.70 · 0.83 · 1.25 · $55,685 | 0.69 / 0.82 · 0.75<br>953 · $112 · 0.70 · 0.83 · 1.25 · $55,685 | `S/results/afin1_oStrategy24_f2445_chart_s1_NQ/trades.csv` rows 1–964; `S/results/afin1_oStrategy24_f2445_nqfeed_s1_NQ/trades.csv` rows 1–964 |
| MNQ | 0.32 / 0.46 · 0.39<br>886 · $7 · 0.43 · 0.50 · 1.15 · $4,575 | 0.75 / 0.79 · 0.77<br>909 · $11 · 0.68 · 0.80 · 1.24 · $5,787 | `S/results/afin1_oStrategy24_f2445_chart_s1_MNQ/trades.csv` rows 1–900; `S/results/afin1_oStrategy24_f2445_nqfeed_s1_MNQ/trades.csv` rows 1–924 |
| ES | 0.78 / 1.37 · 1.07<br>941 · $58 · 0.76 · 1.27 · 1.26 · $23,293 | 0.40 / 0.31 · 0.35<br>953 · $35 · 0.40 · 0.43 · 1.13 · $50,302 | `S/results/afin1_oStrategy24_f2445_chart_s1_ES/trades.csv` rows 1–953; `S/results/afin1_oStrategy24_f2445_nqfeed_s1_ES/trades.csv` rows 1–964 |
| MES | 0.83 / 0.86 · 0.85<br>585 · $8 · 0.99 · 0.98 · 1.33 · $2,403 | 0.09 / 0.24 · 0.17<br>592 · $2 · 0.19 · 0.37 · 1.06 · $5,715 | `S/results/afin1_oStrategy24_f2445_chart_s1_MES/trades.csv` rows 1–595; `S/results/afin1_oStrategy24_f2445_nqfeed_s1_MES/trades.csv` rows 1–598 |

**Reference set-up.** F on NQ, MNQ, ES, MES, chart feed **0.12**, author’s NQ feed **0.52**.

NQ identity · Identical (898 ordered trades). `S/results/afin1_oStrategy24_f2445_chart_reference_NQ/trades.csv` rows 1–898 and `S/results/afin1_oStrategy24_f2445_nqfeed_reference_NQ/trades.csv` rows 1–898

| Traded market | Chart feed | Author’s NQ feed | Chart and NQ feed sources |
|---|---|---|---|
| NQ | 0.96 / 0.16 · 0.56<br>889 · $129 · 0.81 · 0.38 · 1.30 · $72,265 | 0.96 / 0.16 · 0.56<br>889 · $129 · 0.81 · 0.38 · 1.30 · $72,265 | `S/results/afin1_oStrategy24_f2445_chart_reference_NQ/trades.csv` rows 1–898; `S/results/afin1_oStrategy24_f2445_nqfeed_reference_NQ/trades.csv` rows 1–898 |
| MNQ | 0.83 / 0.76 · 0.79<br>827 · $14 · 0.90 · 0.82 · 1.35 · $4,709 | 0.89 / 0.14 · 0.51<br>849 · $12 · 0.75 · 0.36 · 1.28 · $7,308 | `S/results/afin1_oStrategy24_f2445_chart_reference_MNQ/trades.csv` rows 1–834; `S/results/afin1_oStrategy24_f2445_nqfeed_reference_MNQ/trades.csv` rows 1–860 |
| ES | −0.08 / −0.61 · −0.34<br>914 · −$3 · −0.04 · −0.51 · 0.99 · $64,554 | 0.80 / 0.36 · 0.58<br>889 · $60 · 0.70 · 0.45 · 1.26 · $34,570 | `S/results/afin1_oStrategy24_f2445_chart_reference_ES/trades.csv` rows 1–922; `S/results/afin1_oStrategy24_f2445_nqfeed_reference_ES/trades.csv` rows 1–898 |
| MES | −0.37 / −0.71 · −0.54<br>566 · −$2 · −0.25 · −0.60 · 0.92 · $8,852 | 0.53 / 0.30 · 0.41<br>555 · $5 · 0.52 · 0.39 · 1.18 · $3,570 | `S/results/afin1_oStrategy24_f2445_chart_reference_MES/trades.csv` rows 1–574; `S/results/afin1_oStrategy24_f2445_nqfeed_reference_MES/trades.csv` rows 1–564 |
