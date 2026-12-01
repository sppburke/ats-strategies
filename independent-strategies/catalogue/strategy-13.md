# Strategy 13: the author's open-source classes

Written 2026-12-01 10:18 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-13.md`](../../strategies/strategy-13.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 13 | NQ | Core | live | 49 | 993 | 35.2 | 0.89 | -$52,065 | -$1,063 | -$72,580 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 245). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy13`

*Version:* the author's release.

Strategy13 trades crossings of the MACD line and its smoothed average on primary-bar closes. An opposite crossover can reverse the position, and NinjaTrader’s session-close handling can flatten it.

- **Entry rule:** With Calculate=Calculate.OnBarClose, compare the Default plot of MACD(Close, 12, 26, 9) with the Avg plot of MACD(Close, 12, 26, Convert.ToInt32(Period)). CrossAbove within one bar submits an EnterLong market order. A separate CrossBelow test over the same bar submits EnterShort. The line must cross to strictly above or strictly below the average. A touch alone or another close on the same side does not trigger a fresh order.
- **Exits:** An opposite-direction managed entry reverses a held position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class defines no stop, profit target or other exit order.
- **Filters and limits:** BarsInProgress must equal 0, and CurrentBars[0] must be at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The code has no entry-hour, weekday or direction restriction. Period=32 is the only user parameter and accepts integers from 1 through int.MaxValue.
- **Size:** Both market entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. The source does not assign a contract count or change quantity with position size or P&L.
- **Documented set-up:** The May 2021 release specified NQ, MACD lengths 12/26 and smoothing lengths 9/32. It directed readers to the latest performance chart for bars. A July 2021 study compared 36-Renko and 36-range bars for strategies 1 through 15. The March 2021–March 2022 sheet lists NQ 36-range bars in both directions. The December 2021–December 2022 sheet lists NQ 48-minute bars and ES/MES 60-minute bars with Period=32, and gives 17:00 Eastern (16:00 Central) autoclose. The linking post calls for CME US Index Futures ETH. The September 2022 master list also lists NQ at 57 minutes, ES at 4 and SI at 66, all with Period=32. A November 2022 report gives CL at 30 minutes. The April 2022–April 2023 sheet gives FDAX at 59 minutes with Period=32 and a 17:00 Eastern (16:00 Central) autoclose. The Q2 2025 incubator gives ES at 26 minutes and GC at 88 minutes, both with Period=32.
- **Needs:** Two built-in NinjaTrader MACD instances use the primary Close series. Default is the fast EMA minus the slow EMA. Avg applies the smoothing period to that difference. Strategy13 adds no series and evaluates at bar close. The master sheet specifies one-tick data for historical fills. The author describes selecting that series through High order fill resolution in the Analyzer for a single-series strategy.
- **Limits:** The 2026 forward-test list identifies the strategy number, market and stage. It does not identify the class file, bar period, intraday window or Period value for that deployment.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Strategies/Strategy13.cs:26-31`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Strategies/Strategy13.cs:35-65`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Strategies/Strategy13.cs:69-96`, `strategies/strategy-13.md:18-31`, `strategies/strategy-13.md:33-39`, `content/strategy-descriptions/2021-05-31-automated-trading-strategy-13/index.md:43-59`, `content/strategy-descriptions/2021-05-31-automated-trading-strategy-13/index.md:65-67`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:23-23`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:32-34`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-141`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:2-2`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:90-90`, `content/the-mudder-report/2022-11-21-the-mudder-report-20-111322-111822/index.md:79-81`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:24-24`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:46-47`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/ats-research/2021-07-05-research-question-what-if-we-use/index.md:41-51`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Indicators/@MACD.cs:62-68`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Indicators/@MACD.cs:77-100`, `downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Indicators/@MACD.cs:104-117`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:143-145`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:116-116`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:25-25`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`.

**Files.** [`Strategy13.cs`](../../downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Strategies/Strategy13.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-13-nt8__1FONF38KVPzbao7ULriuKpYOHEK49P-Ry/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

32 rows of the author's own result sheets and posts name this class (21 optimization, 7 backtest, 4 forward test), in 8 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 59 minute | 2022-04-01 to 2023-04-01 | $63,050 | 1.54 | -$16,125 | 177 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:24`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 25 |
| backtest | NQ | 48 minute | 2021-12-01 to 2022-12-01 | $78,540 | 1.20 | -$54,580 | 310 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:34` |
| backtest | ES | 60 minute | 2021-12-01 to 2022-12-01 | $42,387 | 1.25 | -$22,337 | 230 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:33` |
| backtest | MES | 60 minute | 2021-12-01 to 2022-12-01 | $4,551 | 1.31 | -$2,238 | 193 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:32` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $130,215 | 1.06 | -$32,110 | 10,599 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:23` |
| optimization | ES | 4 Minute | 2021-09-01 to 2022-09-02 | $98,600 | 1.12 | -$17,850 | 4,375 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 2 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 27).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 9,427 | -$126,915 | -4.13 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 48-minute bars; `Period=32`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastPeriod=12`, `SlowPeriod=26`, `LineSmoothPeriod=9`, `CrossLookback=1`.
- **Comparison with the author's class:** 2,763 identical trades on NQ, 48-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.75 against 0.54 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.86 against 0.63). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy13Optimized.cs`](../optimized-originals/Strategy13Optimized.cs), labeled `Strategy13Optimized`; its defaults are the settings for NQ and MNQ on 53-minute bars. ES and MES: 53-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2922 trades), ES (2940 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FastPeriod` 12 → 13, `Period` 32 → 22, `SlowPeriod` 26 → 22, bar period (minutes) 48 → 53.
- **Changed from the reference set-up, ES and MES:** `FastPeriod` 12 → 13, `Period` 32 → 22, `SlowPeriod` 26 → 22, bar period (minutes) 48 → 53.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,734 | $172 | 0.76 | 1.00 | 1.18 | $92,988 |
| Optimized (delivered) | NQ | 2,900 | $170 | 0.72 | 0.91 | 1.16 | $112,763 |
| Reference set-up | MNQ | 2,600 | $16 | 0.70 | 0.98 | 1.16 | $9,382 |
| Optimized (delivered) | MNQ | 2,773 | $15 | 0.62 | 0.89 | 1.14 | $11,397 |
| Reference set-up | ES | 2,816 | $14 | 0.12 | 0.49 | 1.02 | $53,312 |
| Optimized (delivered) | ES | 2,908 | $47 | 0.36 | 1.01 | 1.08 | $72,942 |
| Reference set-up | MES | 1,792 | −$3 | −0.20 | 0.31 | 0.96 | $7,322 |
| Optimized (delivered) | MES | 1,845 | $2 | 0.11 | 0.82 | 1.02 | $7,620 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $172 → $170 (Sharpe 0.76 → 0.72, since 2024 1.00 → 0.91); MNQ $16 → $15 (Sharpe 0.70 → 0.62, since 2024 0.98 → 0.89); ES $14 → $47 (Sharpe 0.12 → 0.36, since 2024 0.49 → 1.01); MES −$3 → $2 (Sharpe −0.20 → 0.11, since 2024 0.31 → 0.82). **On NQ, MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ, MNQ.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $170 → $122; MNQ $15 → $9; ES $47 → $5; MES $2 → −$5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 365%; MNQ 422%; ES 701%; MES 2273%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $17,623, 2020 $23,848, 2021 $36,228, 2022 $59,944, 2023 $1,030, 2024 $118,274, 2025 $60,339, 2026 $29,441; ES 2019 $23,561, 2020 −$8,686, 2021 $20,345, 2022 −$46,122, 2023 −$5,160, 2024 $44,717, 2025 $27,146, 2026 $38,951.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 49: 0.78, 51: 0.66, **53: 0.90**, 55: 0.94, 57: 0.93 (mean 0.84; the five side by side 0.88, mean correlation of their daily results 0.87; 2% of their entries and 60% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 49: 0.26, 51: 0.26, **53: 0.82**, 55: 0.39, 57: 0.23 (mean 0.39; the five side by side 0.41, mean correlation of their daily results 0.87; 1% of their entries and 59% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $749,326, $170 a day); two thirds up to 5 ($3,766,309, $598 a day); most net result a day at 12 contracts ($9,087,775, $828 a day); participation limit: not met even by one contract (59.8% of the entries and 58.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $76,276, $15 a day); two thirds up to 5 ($383,040, $52 a day); most net result a day at 12 contracts ($923,374, $73 a day); participation limit: not met even by one contract (46.0% of the entries and 53.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $414,413, $47 a day); two thirds up to 4 ($1,662,807, $129 a day); most net result a day at 8 contracts ($3,334,281, $164 a day); participation limit: not met even by one contract (28.1% of the entries and 8.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $45,452, $2 a day); two thirds up to 1 ($45,452, $2 a day); most net result a day at 1 contract ($45,452, $2 a day); participation limit: not met even by one contract (46.0% of the entries and 19.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.2% late there; 87% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($841 a day, Sharpe 0.63), two thirds up to 6 ($841 a day, Sharpe 0.63); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.4% late there; 82% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($257 a day, Sharpe 0.33), two thirds up to 50 ($1,414 a day, Sharpe 0.24).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.75 against 0.54 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.86 and 0.63): on NQ 0.81 over the whole history and 0.98 for 2024-26 (reference set-up: 0.76 and 1.07), on ES 0.53 and 1.12 (0.20 and 0.47), on MNQ 0.63 and 0.95 (0.67 and 1.06), on MES 0.12 and 0.86 (−0.23 and 0.28). **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$10,902 together and 2023 to 2026 net $105,654. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$6,976 together and 2024 to 2026 net $9,040. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.59 on NQ and 0.28 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.80 and 0.53 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.64. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.64. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.75. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.44 (the study's final choice, `s2`, on the same days 0.80, the reference set-up 0.79); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.59 (the study's final choice, `s2`, on the same days 0.80, the reference set-up 0.79); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.31 (the study's final choice, `s2`, on the same days 0.53, the reference set-up 0.13); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.28 (the study's final choice, `s2`, on the same days 0.53, the reference set-up 0.13). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.54) | **$172 (0.76 / 1.00; $92,988; 0.92)** | **$16 (0.70 / 0.98; $9,382; 0.87)** | $14 (0.12 / 0.49; $53,312; 0.34) | −$3 (−0.20 / 0.31; $7,322; 0.02) |
| `s1` (0.64) | $159 (0.67 / 0.99; $102,981; 0.91) | $14 (0.58 / 0.93; $10,467; 0.82) | $47 (0.37 / 0.64; $38,662; 0.57) | $2 (0.12 / 0.45; $4,352; 0.26) |
| `s1b` (0.64) | $153 (0.65 / 0.94; $106,741; 0.89) | $14 (0.60 / 0.92; $10,959; 0.85) | $44 (0.34 / 0.61; $45,995; 0.54) | $2 (0.13 / 0.47; $3,925; 0.28) |
| `s2` (0.75), delivered | $170 (0.72 / 0.91; $112,763; 0.90) | $15 (0.62 / 0.89; $11,397; 0.79) | $47 (0.36 / 1.01; $72,942; 0.82) | $2 (0.11 / 0.82; $7,620; 0.49) |

- Candidate `s1`, what differs from the delivered settings: `FastPeriod` 13 → 12, `SlowPeriod` 22 → 20, bar period (minutes) 53 → 57 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `Period` 22 → 20, `SlowPeriod` 22 → 20, bar period (minutes) 53 → 57 (on every market).
- **On NQ, MNQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5760 sets per market.

First-grid choice: FastPeriod=12, Period=22, SlowPeriod=20, BarMinutes=57 (NQ); FastPeriod=12, Period=22, SlowPeriod=20, BarMinutes=57 (ES).
Bars: [30, 39, 48, 57, 66] -> [48, 52, 53, 57, 61, 62, 66] (refined: half-gaps (neighbours and midpoints)).

- FastPeriod: NQ [11, 12, 13], ES [11, 12, 13] (refined: half-gaps)
- Period: NQ [21, 22, 23], ES [21, 22, 23] (refined: half-gaps)
- SlowPeriod: NQ [18, 20, 22], ES [18, 20, 22] (refined: half-gaps)

Sets per market per bar period: 27; per market: 189.

</details>

- **Independent review** ([b22](../optimized-originals/reviews/b22.md), 2026-12-01 10:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 5; corrected or answered since: 3, 5. The reviewer on the weight of the evidence (figures as they were on that day): The 5,760/189-set grids gave the second winner a 0.780 neighborhood and annual selection 0.59/0.28. Positive years were 8/5, concentration 365/701%, doubled costs $122/$5. ES's delivered 53 minutes scored 0.82 against a five-length mean of 0.39. MES lost about $5/day at doubled costs.
