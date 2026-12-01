# Strategy 26: the author's open-source classes

Written 2026-12-01 09:48 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-26.md`](../../strategies/strategy-26.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 26 | NQ | Observe | live | 4 | 6 | 33.3 | 0.48 | -$8,780 | -$2,195 | -$9,470 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 190). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy26`

*Version:* the author's release.

The strategy trades crossovers of 36- and 72-bar volume-weighted moving averages. It uses the primary chart for long entries and short exits, 15-minute NQ for short entries and 5-minute NQ for long exits.

- **Entry rule:** Calculate=Calculate.OnBarClose. On a primary-series update, CrossBelow on the 15-minute NQ fast and slow VWMAs over one bar submits EnterShort at market. A separate CrossAbove on the primary fast and slow VWMAs over one bar submits EnterLong at market. The averages use their respective close series and the short-entry test runs first.
- **Exits:** After both entry tests, a one-bar CrossBelow of the fast VWMA through the slow VWMA on 5-minute NQ calls ExitLong at market. The same one-bar upward cross on the primary series used for long entry also calls ExitShort at market. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class submits neither a protective stop nor a profit target.
- **Filters and limits:** The source processes BarsInProgress equal to zero and returns if any of CurrentBars[0], CurrentBars[1] or CurrentBars[2] is strictly below 1. BarsRequiredToTrade=20 and EntriesPerDirection=1. The strategy has no clock or weekday entry filter.
- **Size:** Both entry orders and both exit orders pass Convert.ToInt32(DefaultQuantity). The source does not assign DefaultQuantity.
- **Documented set-up:** The August 2021 release describes NQ on 30-minute primary bars with 36/72 VWMAs and instructs readers to disable the 5 p.m. Eastern (4 p.m. Central) session-close exit. The March 2021–March 2022 sheet describes the bars as “30 min (both legs)” and disables exit on close. The December 2021–December 2022 master sheet specifies autoclose at 5 p.m. Eastern (4 p.m. Central) and lists MNQ, NQ, ES and RTY at 43 minutes and EMD at 47. The April 2022–April 2023 sheet lists YM 49, NQ 38, ES 41, EMD 47, FDAX 36 and RTY 41 minutes. The companion April spreadsheet repeats those rows and specifies the same 5 p.m. Eastern (4 p.m. Central) autoclose. The Q2 table linked in July 2023 lists ES 53, HG 38 and YM 52 with the same three parameter values. The August 2, 2023 forward-test update replaced RTY with ES at 53 minutes and retained HG. The September 2023 sheet lists MYM and YM at 49 minutes. The master, April and September sheets list the inputs 45/180/40, matching VMA1period=45, VMA2period=180 and SL=40. The November 2026 forward-test listing names NQ and gives no bar period or entry window.
- **Needs:** The download includes the built-in VWMA source. The strategy uses six VWMA instances. It adds NQ 06-23 Last data at 5 and 15 minutes in that order. The April sheet mentions a one-tick secondary series in its general test header. The archived class adds the two minute series and specifies High order fill resolution with a one-minute interval. The author’s fill instructions require Standard for a strategy with embedded secondary series.
- **Limits:** VMA1period, VMA2period and SL appear as public settings, but the executable indicator and order calls use none of them. The release text puts long entry on 15 minutes and long exit on the primary chart. The downloaded code puts long entry on the primary chart and long exit on 5 minutes. The release also describes end-of-day liquidation later in the same article despite its earlier instruction to disable it.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs:38-66`, `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs:68-81`, `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs:84-118`, `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs:120-138`, `content/strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md:27-31`, `content/strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md:45-73`, `content/strategy-descriptions/2021-08-06-automated-trading-strategy-26/index.md:95-97`, `strategies/strategy-26.md:20-31`, `strategies/strategy-26.md:33-39`, `forwardtest/book.csv:190-190`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:2-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:31-31`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:47-51`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:27-32`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:28-33`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:118-125`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:55-56`, `downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Indicators/@VWMA.cs:30-53`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`.

**Files.** [`Strategy26.cs`](../../downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Strategies/Strategy26.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-26-nt8__1HRO82i5zy7zbGFAbDjRkTXbgZQwDO-Gs/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

81 rows of the author's own result sheets and posts name this class (55 forward test, 26 backtest), in 18 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | YM | 49 minute | 2022-09-08 to 2023-09-08 | $25,050 | 1.74 | -$8,615 | 114 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | MYM | 49 minute | 2022-09-08 to 2023-09-08 | $3,079 | 1.96 | -$647 | 112 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 53 minute | 2022-07-01 to 2023-07-01 | $33,563 | 1.87 | -$7,362 | 107 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | YM | 52 minute | 2022-07-01 to 2023-07-01 | $22,265 | 1.88 | -$6,520 | 52 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | HG | 38 minute | 2022-07-01 to 2023-07-01 | $17,300 | 1.52 | -$8,375 | 132 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 38 minute | 2022-04-01 to 2023-04-01 | $79,525 | 1.48 | -$22,910 | 171 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:28`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 29 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 51).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 1,637 | -$38,815 | -0.11 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): YM 49-minute bars; `VMA1period=45`, `VMA2period=180`, `SL=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastVwmaPeriod=36`, `SlowVwmaPeriod=72`, `ShortEntryCrossLookback=1`, `LongExitCrossLookback=1`, `PrimaryCrossLookback=1`.
- **To know before running it:** The author's recipe is for YM; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Adds another instrument: NQ 12-26. All orders are on the primary instrument. The 5- and 15-minute NQ series supply signals. The published VMA1period, VMA2period and SL inputs are unused by the executable class.
- **Comparison with the author's class:** 987 identical trades on NQ, 49-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.89 against 0.08 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.80 against -0.01). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy26Optimized.cs`](../optimized-originals/Strategy26Optimized.cs), labeled `Strategy26Optimized`; its defaults are the settings for NQ and MNQ on 45-minute bars. ES and MES: 45-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (757 trades), ES (772 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FastVwmaPeriod` 36 → 50, `LongExitCrossLookback` 1 → 2, `PrimaryCrossLookback` 1 → 3, `SlowVwmaPeriod` 72 → 112, bar period (minutes) 49 → 45.
- **Changed from the reference set-up, ES and MES:** `FastVwmaPeriod` 36 → 50, `LongExitCrossLookback` 1 → 2, `PrimaryCrossLookback` 1 → 3, `SlowVwmaPeriod` 72 → 112, bar period (minutes) 49 → 45.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 977 | −$27 | −0.19 | −0.49 | 0.95 | $141,154 |
| Optimized (delivered) | NQ | 750 | $102 | 0.78 | 0.57 | 1.29 | $56,701 |
| Reference set-up | MNQ | 915 | −$1 | −0.04 | −0.24 | 0.99 | $12,735 |
| Optimized (delivered) | MNQ | 702 | $12 | 0.90 | 0.97 | 1.35 | $4,280 |
| Reference set-up | ES | 978 | −$7 | −0.09 | −0.03 | 0.97 | $56,866 |
| Optimized (delivered) | ES | 764 | $50 | 0.67 | 0.57 | 1.25 | $31,145 |
| Reference set-up | MES | 597 | $1 | 0.16 | −0.14 | 1.05 | $5,804 |
| Optimized (delivered) | MES | 495 | $8 | 0.98 | 1.06 | 1.36 | $2,127 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$27 → $102 (Sharpe −0.19 → 0.78, since 2024 −0.49 → 0.57); MNQ −$1 → $12 (Sharpe −0.04 → 0.90, since 2024 −0.24 → 0.97); ES −$7 → $50 (Sharpe −0.09 → 0.67, since 2024 −0.03 → 0.57); MES $1 → $8 (Sharpe 0.16 → 0.98, since 2024 −0.14 → 1.06).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $102 → $90; MNQ $12 → $11; ES $50 → $39; MES $8 → $6.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 150%; MNQ 139%; ES 176%; MES 125%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $2,386, 2020 $42,298, 2021 $16,193, 2022 $59,921, 2023 $13,579, 2024 $19,074, 2025 $25,094, 2026 $29,139; ES 2019 −$476, 2020 $16,997, 2021 −$33, 2022 $33,789, 2023 $10,557, 2024 $15,216, 2025 −$3,393, 2026 $28,344.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 43: 0.00, 44: 0.16, **45: 0.85**, 46: −0.31, 47: −0.67 (mean 0.01; the five side by side 0.00, mean correlation of their daily results 0.45; 3% of their entries and 76% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 43: 0.47, 44: 0.36, **45: 0.76**, 46: 0.33, 47: −0.41 (mean 0.30; the five side by side 0.43, mean correlation of their daily results 0.43; 3% of their entries and 76% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,666,993, $368 a day); two thirds up to 19 ($7,926,184, $1,303 a day); most net result a day at 56 contracts ($23,413,463, $2,094 a day); participation limit: not met even by one contract (55.9% of the entries and 65.2% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $213,060, $55 a day); two thirds up to 32 ($1,366,028, $260 a day); most net result a day at 102 contracts ($4,370,589, $441 a day); participation limit: not met even by one contract (37.2% of the entries and 56.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $1,182,465, $227 a day); two thirds up to 33 ($7,818,710, $1,095 a day); most net result a day at 104 contracts ($24,711,882, $1,847 a day); participation limit: not met even by one contract (23.0% of the entries and 2.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $156,795, $44 a day); two thirds up to 35 ($915,005, $189 a day); most net result a day at 110 contracts ($2,880,722, $318 a day); participation limit: not met even by one contract (36.4% of the entries and 12.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.1% late there; 87% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($243 a day, Sharpe 0.64), two thirds up to 6 ($404 a day, Sharpe 0.54); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.0% late there; 82% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($340 a day, Sharpe 0.58), two thirds up to 50 ($1,524 a day, Sharpe 0.49).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.89 against 0.08 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.80 and −0.01): on NQ 0.88 over the whole history and 0.81 for 2024-26 (reference set-up: −0.11 and −0.10), on ES 0.74 and 0.77 (−0.12 and 0.32), on MNQ 0.79 and 0.94 (0.10 and 0.15), on MES 1.07 and 1.09 (0.25 and 0.14). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.17 on NQ and 0.11 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.00 and 0.37 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.56. In 56% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `FastVwmaPeriod` 50 (the largest value tested); `PrimaryCrossLookback` 3 (the largest value tested); `SlowVwmaPeriod` 112 (the largest value tested).
- Candidate `s1` scored 0.22. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.89. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.69. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.23 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.00, the reference set-up 0.05); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.17 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.00, the reference set-up 0.05); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.12 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.37, the reference set-up 0.34); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.11 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.37, the reference set-up 0.34). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.08) | −$27 (−0.19 / −0.49; $141,154; −0.11) | −$1 (−0.04 / −0.24; $12,735; 0.13) | −$7 (−0.09 / −0.03; $56,866; 0.10) | $1 (0.16 / −0.14; $5,804; 0.19) |
| `s1` (0.22) | −$29 (−0.17 / 0.22; $129,805; 0.17) | −$4 (−0.21 / 0.14; $11,915; 0.13) | −$7 (−0.07 / 0.51; $78,075; 0.37) | $1 (0.11 / 0.12; $3,513; 0.22) |
| `s1b` (0.89), delivered | $102 (0.78 / 0.57; $56,701; 0.85) | $12 (0.90 / 0.97; $4,280; 0.86) | $50 (0.67 / 0.57; $31,145; 0.76) | $8 (0.98 / 1.06; $2,127; 1.08) |
| `s2` (0.69) | $53 (0.37 / 0.32; $54,251; 0.46) | $6 (0.39 / 0.33; $5,468; 0.52) | **$51 (0.68 / 0.97; $35,763; 0.78)** | **$10 (1.17 / 1.10; $2,430; 1.02)** |

- Candidate `s1`, what differs from the delivered settings: `LongExitCrossLookback` 2 → 1, `PrimaryCrossLookback` 3 → 1, `SlowVwmaPeriod` 112 → 72 (on every market).
- Candidate `s2`, what differs from the delivered settings: `LongExitCrossLookback` 2 → 1, `PrimaryCrossLookback` 3 → 1, `SlowVwmaPeriod` 112 → 72, bar period (minutes) 45 → 49 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1620 sets per market.

First-grid choice: FastVwmaPeriod=50, LongExitCrossLookback=1, PrimaryCrossLookback=1, ShortEntryCrossLookback=1, SlowVwmaPeriod=72, BarMinutes=45 (NQ); FastVwmaPeriod=50, LongExitCrossLookback=1, PrimaryCrossLookback=1, ShortEntryCrossLookback=1, SlowVwmaPeriod=72, BarMinutes=45 (ES).
Bars: [37, 41, 45, 49, 53] -> [41, 43, 45, 47, 49] (refined: half-gaps (neighbours and midpoints)).

- FastVwmaPeriod: NQ [50, 57, 64], ES [50, 57, 64] (upper edge, beyond it)
- LongExitCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- PrimaryCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- ShortEntryCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- SlowVwmaPeriod: NQ [62, 72, 82], ES [62, 72, 82] (refined: half-gaps)

Sets per market per bar period: 9; per market: 45.

</details>

- **Independent review** ([b03](../optimized-originals/reviews/b03.md), 2026-11-30 20:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 10, 11, 12. The reviewer on the weight of the evidence (figures as they were on that day): 1,620/45 settings. The delivered point scored 0.83 but its neighbourhood averaged 0.39 and reached −0.10. NQ had eight profitable years and ES five. The best 5% supplied 150%/175%. Doubled costs leave $91/$39, although the five bar lengths average just 0.01/0.30.
