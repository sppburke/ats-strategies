# Strategy 30: the author's open-source classes

Written 2026-11-30 18:12 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-30.md`](../../strategies/strategy-30.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 30 | NQ | Observe | armed | 4 | 1 | 0 | 0 | -$1,740 | -$435 | -$1,740 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 153). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy30`

*Version:* the author's release.

Strategy30 uses fast and slow volume-weighted moving average crosses for orders and two exponential moving averages to select the direction. An upward cross on primary bars can enter long or exit short, while a downward cross on the added 15-minute bars can enter short or exit long.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the method evaluates orders only on a primary bar close. It calls EnterLong with a market order when the current primary EMA(Close,365) is strictly below EMA(Close,180) and CrossAbove(VWMA(Close,45), VWMA(Close,90), 1) is true. It calls EnterShort with a market order when the latest added-series EMA(365) is strictly above its EMA(180) and the added-series VWMA(40) crosses below its VWMA(90) with a one-bar lookback. The downward-cross test uses the added series available at that primary close.
- **Exits:** On the same primary updates, a secondary VWMA(40) cross below VWMA(90) with lookback 1 calls ExitLong at market if the secondary EMA(365) is strictly below EMA(180). A primary VWMA(45) cross above VWMA(90) with lookback 1 calls ExitShort at market if the primary EMA(365) is strictly above EMA(180). The four independent order conditions run in long-entry, long-exit, short-entry and short-exit order. EMA equality satisfies neither comparison on that series. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. It places no price stop or target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBars[0] and CurrentBars[1] must each reach at least 1. The strategy sets BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. The code has no custom clock, weekday or profit-and-loss filter.
- **Size:** Every market entry and exit passes Convert.ToInt32(DefaultQuantity) and an empty order signal name. Exits also pass an empty entry signal name. Sizing follows the platform quantity. The strategy has no sizing formula or separate quantity parameter.
- **Documented set-up:** The August 27, 2021 release specifies a primary 5-minute chart, a 15-minute NQ secondary and no automatic exit at 17:00 Eastern (16:00 Central). The March 2021 to March 2022 sheet labels the setup “5 min (both legs), no exit on close”. The equity futures sheet through December 1, 2022 lists NQ 28, ES 44 and YM 44 minutes with a 17:00 Eastern (16:00 Central) autoclose. The accompanying post specifies the CME US Index Futures ETH trading-hours template. The July 2023 portfolio table lists NQ 45 and ES 48 minutes. On August 2, the author announced both periods and YM 30 for the portfolio. The report through September 8, 2023 lists NQ 46, ES 50, YM 38 and NKD 20 minutes. The Q1 2024 subscriber sheet, released December 30, 2023, lists NQ 77, 78 and 49 minutes for December 22, 2022 through December 22, 2023. The master sheet, September report and Q1 sheet give VMA1period=45, VMA2period=180, EMA365=365 and EMA180=180. The Q1 sheet does not state a session window or close override for these rows.
- **Needs:** The code uses NinjaTrader EMA and VWMA on closes and adds 15-minute Last bars on NQ 06-23. The primary chart drives every order check. The added bars supply both EMAs and both VWMAs for short entries and long exits. The source uses bar-close updates and adds no tick series. The download includes the EMA and VWMA sources.
- **Limits:** The release assigns the downward VWMA cross to the primary series. The code constructs both of its VWMAs from Closes[1]. The 2022 sheet leaves “both legs” undefined. The downloaded class explicitly adds a 15-minute secondary. The source description calls for no session-close exit and the executable default enables it. VMA1period and VMA2period are unused in executable calculations. EMA365 and EMA180 configure plotted EMAs and chart background color. All four order conditions use separate hard-coded indicator lengths. The source sets OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Minute and OrderFillResolutionValue=1. The author's backtesting instructions specify Standard fill for strategies with an embedded additional series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Strategies/Strategy30.cs:25-40`, `downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Strategies/Strategy30.cs:42-75`, `downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Strategies/Strategy30.cs:77-97`, `downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Strategies/Strategy30.cs:100-135`, `downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Strategies/Strategy30.cs:137-175`, `strategies/strategy-30.md:2-14`, `strategies/strategy-30.md:25-43`, `content/strategy-descriptions/2021-08-27-automated-trading-strategy-30-subscribers/index.md:53-79`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:34-34`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:61-63`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-3`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:57-60`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:28-38`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:225-225`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:25-27`, `forwardtest/README.md:5-11`, `forwardtest/book.csv:153-153`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:4-4`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-162`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`.

**Files.** [`Strategy30.cs`](../../downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Strategies/Strategy30.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Indicators/@EMA.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-30-nt8__16-_R1_v9oGIz7GEfpcwlyh4nQVnnxksW/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

51 rows of the author's own result sheets and posts name this class (28 forward test, 23 backtest), in 15 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 49 minute | 2022-12-22 to 2023-12-22 | $33,675 | 2.67 | -$6,690 | 48 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 27; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 27 |
| backtest | NQ | 77 minute | 2022-12-22 to 2023-12-22 | $26,820 | 3.84 | -$4,915 | 26 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 25 |
| backtest | NQ | 78 minute | 2022-12-22 to 2023-12-22 | $25,025 | 3.00 | -$3,120 | 30 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 26 |
| backtest | NQ | 46 minute | 2022-09-08 to 2023-09-08 | $37,145 | 5.69 | -$2,345 | 30 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 50 minute | 2022-09-08 to 2023-09-08 | $19,050 | 5.98 | -$2,150 | 27 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | YM | 38 minute | 2022-09-08 to 2023-09-08 | $12,430 | 6.44 | -$845 | 22 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 37).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 1,852 | $155,320 | 0.48 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 77-minute bars; `VMA1period=45`, `VMA2period=180`, `EMA365=365`, `EMA180=180`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PrimarySlowEmaPeriod=365`, `PrimaryFastEmaPeriod=180`, `PrimaryFastVwmaPeriod=45`, `PrimarySlowVwmaPeriod=90`, `SecondarySlowEmaPeriod=365`, `SecondaryFastEmaPeriod=180`, `SecondaryFastVwmaPeriod=40`, `SecondarySlowVwmaPeriod=90`, `PrimaryCrossLookback=1`, `SecondaryCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Multi-series strategy. Select Standard fill resolution even though the source defaults to High. The Q1 2024 sheet omits a close override. The source enables session-close exits by default, and the original 5-minute instructions disable them. For trade-list parity, use the NQ 12-26 primary with the same historical data and trading hours as the reference's named secondary. On ES, MNQ and MES the optimized secondary uses the primary market while the reference still reads NQ 12-26.
- **Comparison with the author's class:** 214 identical trades on NQ, 77-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.92 against 0.04 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.97 against 0.13). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy30Optimized.cs`](../optimized-originals/Strategy30Optimized.cs), labeled `Strategy30Optimized`; its defaults are the settings for NQ and MNQ on 77-minute bars. ES and MES: 77-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults, gives exactly the trades of the study's final runs: NQ (645 trades), ES (702 trades).
- **Changed from the reference set-up, NQ and MNQ:** `PrimaryFastVwmaPeriod` 45 → 30, `PrimarySlowVwmaPeriod` 90 → 33.
- **Changed from the reference set-up, ES and MES:** `PrimaryFastVwmaPeriod` 45 → 30, `PrimarySlowVwmaPeriod` 90 → 33.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 213 | $58 | 0.73 | 0.81 | 1.62 | $18,595 |
| Optimized (delivered) | NQ | 638 | $82 | 0.70 | 1.44 | 1.27 | $91,590 |
| Reference set-up | MNQ | 191 | $1 | 0.24 | 0.10 | 1.15 | $2,616 |
| Optimized (delivered) | MNQ | 610 | $4 | 0.38 | 1.22 | 1.13 | $10,834 |
| Reference set-up | ES | 220 | −$17 | −0.38 | −0.65 | 0.79 | $47,004 |
| Optimized (delivered) | ES | 695 | $31 | 0.49 | 1.12 | 1.17 | $39,421 |
| Reference set-up | MES | 136 | −$1 | −0.24 | −0.54 | 0.87 | $2,826 |
| Optimized (delivered) | MES | 402 | $4 | 0.64 | 0.87 | 1.22 | $2,205 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $58 → $82 (Sharpe 0.73 → 0.70, since 2024 0.81 → 1.44); MNQ $1 → $4 (Sharpe 0.24 → 0.38, since 2024 0.10 → 1.22); ES −$17 → $31 (Sharpe −0.38 → 0.49, since 2024 −0.65 → 1.12); MES −$1 → $4 (Sharpe −0.24 → 0.64, since 2024 −0.54 → 0.87).
- **With the costs doubled** (net result a day at one contract): NQ $82 → $72; MNQ $4 → $3; ES $31 → $21; MES $4 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 158%; MNQ 280%; ES 217%; MES 157%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$4,740, 2020 $580, 2021 −$43,445, 2022 −$700, 2023 $45,250, 2024 $54,035, 2025 $35,220, 2026 $81,265; ES 2019 −$1,538, 2020 $12,798, 2021 −$17,810, 2022 −$3,945, 2023 $7,780, 2024 $30,204, 2025 $23,997, 2026 $11,091.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 73: 0.47, 75: 0.46, **77: 1.13**, 79: 0.87, 81: 0.69 (mean 0.72; the five side by side 0.84, mean correlation of their daily results 0.67); ES 73: 0.51, 75: 0.01, **77: 0.81**, 79: 0.52, 81: 0.22 (mean 0.41; the five side by side 0.47, mean correlation of their daily results 0.71). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length. It is not a way to trade with less market impact: the five charts often enter together, and all leave at the session's close together.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,497,383, $300 a day); two thirds up to 22 ($8,225,074, $1,218 a day); most net result a day at 67 contracts ($25,023,521, $1,998 a day); participation limit: not met even by one contract (67.4% of the entries and 65.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $70,830, $8 a day); two thirds up to 9 ($318,769, $26 a day); most net result a day at 23 contracts ($814,893, $37 a day); participation limit: not met even by one contract (51.3% of the entries and 59.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $792,742, $112 a day); two thirds up to 21 ($4,161,172, $436 a day); most net result a day at 64 contracts ($12,681,898, $718 a day); participation limit: not met even by one contract (28.8% of the entries and 1.3% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $83,109, $15 a day); two thirds up to 22 ($456,797, $62 a day); most net result a day at 67 contracts ($1,390,553, $102 a day); participation limit: not met even by one contract (50.0% of the entries and 12.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 8.6% late there); 90% of the one-contract Sharpe ratio up to 5 ($378 a day, Sharpe 0.67), two thirds up to 5 ($378 a day, Sharpe 0.67); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 7.0% late there); 90% of the one-contract Sharpe ratio up to 20 ($488 a day, Sharpe 0.41), two thirds up to 40 ($707 a day, Sharpe 0.33).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.92 against 0.04 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.97 and 0.13): on NQ 0.72 over the whole history and 1.55 for 2024-26 (reference set-up: 0.85 and 0.83), on ES 0.42 and 1.19 (−0.46 and −0.68), on MNQ 0.42 and 1.43 (0.45 and 0.30), on MES 0.73 and 0.93 (−0.31 and −0.62). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$48,305 together and 2023 to 2026 net $215,770. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$7,325 together and 2023 to 2026 net $15,527. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$10,494 together and 2023 to 2026 net $73,072. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.76 on NQ and 0.01 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.89 and 0.45 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PrimarySlowVwmaPeriod` 33 (the smallest value tested).
- Candidate `s1` scored 0.82. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.83. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.92. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.18 (the study's final choice, `s2`, on the same days 0.89, the reference set-up 1.00); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.76 (the study's final choice, `s2`, on the same days 0.89, the reference set-up 1.00); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.00 (the study's final choice, `s2`, on the same days 0.45, the reference set-up −0.55); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.01 (the study's final choice, `s2`, on the same days 0.45, the reference set-up −0.55). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.04) | $58 (0.73 / 0.81; $18,595; 0.84) | $1 (0.24 / 0.10; $2,616; 0.37) | −$17 (−0.38 / −0.65; $47,004; −0.57) | −$1 (−0.24 / −0.54; $2,826; −0.47) |
| `s1` (0.82) | $55 (0.77 / 1.23; $27,440; 0.98) | $4 (0.62 / 1.03; $2,834; 0.91) | $21 (0.49 / 0.75; $24,962; 0.64) | $2 (0.50 / 0.97; $1,724; 0.75) |
| `s1b` (0.83) | $22 (0.33 / 0.85; $46,855; 0.75) | $5 (0.57 / 0.79; $3,143; 0.82) | $20 (0.48 / 1.09; $19,823; 0.69) | $3 (0.74 / 1.19; $1,589; 1.07) |
| `s2` (0.92), delivered | $82 (0.70 / 1.44; $91,590; 1.13) | $4 (0.38 / 1.22; $10,834; 0.93) | $31 (0.49 / 1.12; $39,421; 0.81) | $4 (0.64 / 0.87; $2,205; 0.83) |

- Candidate `s1`, what differs from the delivered settings: `PrimarySlowVwmaPeriod` 33 → 65 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `PrimarySlowVwmaPeriod` 33 → 65, `SecondaryFastEmaPeriod` 180 → 120, `SecondarySlowVwmaPeriod` 90 → 120 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: PrimaryFastVwmaPeriod=30, PrimarySlowVwmaPeriod=65, SecondaryFastEmaPeriod=180, SecondaryFastVwmaPeriod=40, SecondarySlowVwmaPeriod=90, BarMinutes=77 (NQ); PrimaryFastVwmaPeriod=30, PrimarySlowVwmaPeriod=65, SecondaryFastEmaPeriod=180, SecondaryFastVwmaPeriod=40, SecondarySlowVwmaPeriod=90, BarMinutes=77 (ES).
Bars: [5, 41, 77] -> [41, 77, 96, 115] (upper edge, beyond it).

- PrimaryFastVwmaPeriod: NQ [14, 22, 30], ES [14, 22, 30] (lower edge, beyond it)
- PrimarySlowVwmaPeriod: NQ [33, 49, 65], ES [33, 49, 65] (lower edge, beyond it)
- SecondaryFastEmaPeriod: NQ [180, 225, 270], ES [180, 225, 270] (upper edge, beyond it)
- SecondaryFastVwmaPeriod: NQ [32, 40, 48], ES [32, 40, 48] (refined: half-gaps)
- SecondarySlowVwmaPeriod: NQ [75, 90, 105], ES [75, 90, 105] (refined: half-gaps)

Sets per market per bar period: 243; per market: 972.

</details>
