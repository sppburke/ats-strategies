# Strategy 5: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-5.md`](../../strategies/strategy-5.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 5 Enhanced | NQ | Core | armed | 113 | 123 | 39 | 1.56 | $8,590 | $76 | -$2,240 |
| Strategy 5 A | NQ | Core | armed | 113 | 85 | 32.9 | 0.76 | -$32,220 | -$285 | -$39,150 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 50, 232). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy5`

*Version:* the author's release.

Strategy 5 trades MACD crossovers in either direction when double stochastics of Relative Spread Strength confirms the move. It exits on an opposite MACD crossover or through the native session-close rule.

- **Entry rule:** At each primary bar close, the strategy compares the MACD(Close, 12, 26, 9) default line with its Avg signal line. A CrossAbove within the two-bar lookback submits a long market entry if the current DoubleStochasticsinput(RSS(Close, 10, 40, 5), 10) value is at least DStop=90. A CrossBelow within the same lookback submits a short market entry if the current value is at most Dsbottom=10. The entry conditions run in that order and have no explicit flat-position check.
- **Exits:** After checking the entries, the strategy submits a long market exit on CrossBelow or a short market exit on CrossAbove of the same MACD lines, each with a one-bar lookback. The oscillator applies only to entries. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no price stop, trailing stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The update returns immediately for a nonprimary series or when the primary bar index is below 2. The strategy defines no clock window, weekday rule or profit or loss limit.
- **Size:** Each market entry and exit passes Convert.ToInt32(DefaultQuantity) as its quantity. The class defines no separate sizing input or position-size adjustment.
- **Documented set-up:** The release gives MACD fast 12, slow 26 and smoothing 9, and RSS EMA1 10, EMA2 40 and length 5. The 2021–22 sheet uses NQ 36-range bars in both directions and specifies a 17:00 Eastern autoclose (16:00 Central). The December 2021–December 2022 sheet gives YM 23, RTY 27 and EMD 25 minutes with 90/10/14. The April 2022–April 2023 PDF lists FDAX 51-minute bars with no parameter override. Its header specifies a one-tick secondary series. The workbook with the same FDAX row gives a 17:00 Eastern autoclose (16:00 Central). The author's instructions call for High tick fills on single-series strategies. The July 2022–July 2023 portfolio chart also lists RTY 59-minute bars. The source defaults are DStop=90, Dsbottom=10 and Period=14. The Q2 2025 incubator lists those same settings on YM 71, NQ 44, GC 88 and ES 34 minutes. In June 2026 the author also reported testing the original on NQ from April 26 through June 8. The post discusses minute bars without stating a specific period for this run in the text. The July 2026 forward-test table lists Strategy 5 on NQ 44-minute bars with a 21:30 to 01:00 Central window.
- **Needs:** The strategy calls NinjaTrader MACD and RSS on primary closes and passes RSS into the bundled DoubleStochasticsinput indicator. Its custom indicator applies rolling extrema to that input and smooths its two stochastic stages with three-bar EMAs. The strategy adds no secondary series and reads no ticks directly on minute bars.
- **Limits:** The release prose uses strict threshold comparisons. The source includes equality at both thresholds. Period=14 appears among the strategy inputs, but only the literal 10 is passed as the double-stochastics period. The class ties its native exit to the trading-hours session close. Its properties cannot set a fixed 16:00 Central exit or select the 2026 overnight entry window.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:59-77`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:83-87`, `strategies/strategy-5.md:34-43`, `strategies/strategy-5.md:84-91`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs:25-70`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs:73-107`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs:109-130`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/DoubleStochasticsinput.cs:45-69`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/DoubleStochasticsinput.cs:72-95`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:14-14`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:19-21`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:17-17`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:10-13`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:14-14`, `content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:68-86`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:18-18`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`, `content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:100-102`.

**Files.** [`Strategy5.cs`](../../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Strategies/Strategy5.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

12 rows of the author's own result sheets and posts name this class (8 backtest, 4 forward test), in 7 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | RTY | 59 minute | 2022-07-01 to 2023-07-01 | $21,855 | 1.41 | -$6,650 | 168 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | FDAX | 51 minute | 2022-04-01 to 2023-04-01 | $38,175 | 1.44 | -$26,300 | 132 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:17`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 18 |
| backtest | EMD | 25 minute | 2021-12-01 to 2022-12-01 | $69,430 | 1.30 | -$25,720 | 389 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:21` |
| backtest | YM | 23 minute | 2021-12-01 to 2022-12-01 | $50,875 | 1.40 | -$14,295 | 416 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:19` |
| backtest | RTY | 27 minute | 2021-12-01 to 2022-12-01 | $34,290 | 1.34 | -$8,830 | 390 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:20` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | -$18,215 | 0.98 | -$67,920 | 6,304 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:14` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 7).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 5,378 | -$81,990 | -3.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): FDAX 51-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `RssFastEmaPeriod=10`, `RssSlowEmaPeriod=40`, `RssLength=5`, `DoubleStochasticsPeriod=10`, `EntryCrossLookback=2`, `ExitCrossLookback=1`.
- **To know before running it:** The author's recipe is for FDAX; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Uses the author's indicator DoubleStochasticsinput. Author used one-tick fills. The study uses High resolution with one-minute fills.
- **Comparison with the author's class:** 1,692 identical trades on NQ, 51-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.80 against -0.01 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.83 against 0.05). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy5Optimized.cs`](../optimized-originals/Strategy5Optimized.cs), labeled `Strategy5Optimized`; its defaults are the settings for NQ and MNQ on 71-minute bars. ES and MES: 71-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (329 trades), ES (363 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 6, `EntryCrossLookback` 2 → 1, `ExitCrossLookback` 1 → 2, `MacdFastPeriod` 12 → 8, `MacdSignalPeriod` 9 → 6, `MacdSlowPeriod` 26 → 18, bar period (minutes) 51 → 71.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 6, `EntryCrossLookback` 2 → 1, `ExitCrossLookback` 1 → 2, `MacdFastPeriod` 12 → 8, `MacdSignalPeriod` 9 → 6, `MacdSlowPeriod` 26 → 18, bar period (minutes) 51 → 71.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,679 | $26 | 0.14 | 0.14 | 1.03 | $90,648 |
| Optimized (delivered) | NQ | 328 | $44 | 0.67 | 0.65 | 1.41 | $32,240 |
| Reference set-up | MNQ | 1,617 | $2 | 0.09 | 0.01 | 1.02 | $9,459 |
| Optimized (delivered) | MNQ | 332 | $5 | 0.74 | 0.79 | 1.44 | $2,265 |
| Reference set-up | ES | 1,705 | −$30 | −0.30 | 0.29 | 0.93 | $112,583 |
| Optimized (delivered) | ES | 360 | $28 | 0.69 | 0.24 | 1.41 | $28,269 |
| Reference set-up | MES | 1,051 | −$5 | −0.40 | 0.13 | 0.91 | $9,169 |
| Optimized (delivered) | MES | 232 | $3 | 0.62 | 0.04 | 1.35 | $2,855 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $26 → $44 (Sharpe 0.14 → 0.67, since 2024 0.14 → 0.65); MNQ $2 → $5 (Sharpe 0.09 → 0.74, since 2024 0.01 → 0.79); ES −$30 → $28 (Sharpe −0.30 → 0.69, since 2024 0.29 → 0.24); MES −$5 → $3 (Sharpe −0.40 → 0.62, since 2024 0.13 → 0.04).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $44 → $39; MNQ $5 → $4; ES $28 → $23; MES $3 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 140%; MNQ 130%; ES 150%; MES 172%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $4,215, 2020 $5,095, 2021 $13,895, 2022 $21,135, 2023 $4,470, 2024 $26,655, 2025 $11,585, 2026 $2,530; ES 2019 $1,145, 2020 $9,023, 2021 $8,746, 2022 $31,728, 2023 −$1,769, 2024 $20,133, 2025 −$6,637, 2026 −$4,915.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 67: 0.64, 69: −0.05, **71: 0.93**, 73: 0.01, 75: 0.29 (mean 0.36; the five side by side 0.53, mean correlation of their daily results 0.36; 1% of their entries and 36% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 67: 0.18, 69: 0.65, **71: 0.73**, 73: 0.20, 75: 0.36 (mean 0.42; the five side by side 0.53, mean correlation of their daily results 0.48; 1% of their entries and 36% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $832,151, $160 a day); two thirds up to 21 ($4,377,927, $622 a day); most net result a day at 63 contracts ($13,186,692, $1,015 a day); participation limit: not met even by one contract (50.0% of the entries and 53.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $109,901, $23 a day); two thirds up to 33 ($725,951, $114 a day); most net result a day at 106 contracts ($2,337,849, $193 a day); participation limit: not met even by one contract (34.0% of the entries and 43.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $911,231, $180 a day); two thirds up to 49 ($6,379,342, $923 a day); the net result a day still grows at 150 contracts, the largest size searched ($19,555,779, $1,591 a day); participation limit: not met even by one contract (15.6% of the entries and 3.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $58,450, $10 a day); two thirds up to 24 ($350,293, $46 a day); most net result a day at 73 contracts ($1,064,933, $75 a day); participation limit: not met even by one contract (29.3% of the entries and 16.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.2% late there; 92% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($101 a day, Sharpe 0.52), two thirds up to 8 ($248 a day, Sharpe 0.48); ES: not even one contract (1 not priced).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.80 against −0.01 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.83 and 0.05): on NQ 0.92 over the whole history and 0.93 for 2024-26 (reference set-up: 0.24 and 0.04), on ES 0.84 and 0.62 (−0.25 and 0.16), on MNQ 0.90 and 1.01 (0.22 and −0.07), on MES 0.77 and 0.45 (−0.47 and 0.01). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.66 on NQ and 0.45 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.90 and 0.86 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `DoubleStochasticsPeriod` 6 (the smallest value tested); `MacdFastPeriod` 8 (the smallest value tested); `MacdSignalPeriod` 6 (the smallest value tested); `MacdSlowPeriod` 18 (the smallest value tested); `BarMinutes` 71 (the largest value tested).
- Candidate `s1` (delivered) scored 0.80. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.75. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.71. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.33 (the study's final choice, `s1`, on the same days 0.90, the reference set-up 0.06); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.66 (the study's final choice, `s1`, on the same days 0.90, the reference set-up 0.06); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.37 (the study's final choice, `s1`, on the same days 0.86, the reference set-up −0.05); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.45 (the study's final choice, `s1`, on the same days 0.86, the reference set-up −0.05). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.01) | $26 (0.14 / 0.14; $90,648; 0.14) | $2 (0.09 / 0.01; $9,459; 0.08) | −$30 (−0.30 / 0.29; $112,583; −0.04) | −$5 (−0.40 / 0.13; $9,169; −0.23) |
| `s1` (0.80), delivered | $44 (0.67 / 0.65; $32,240; 0.93) | $5 (0.74 / 0.79; $2,265; 0.95) | $28 (0.69 / 0.24; $28,269; 0.73) | $3 (0.62 / 0.04; $2,855; 0.61) |
| `s1b` (0.75) | $45 (0.60 / 0.95; $26,065; 0.96) | $6 (0.74 / 1.10; $2,775; 1.05) | $19 (0.43 / 0.18; $34,578; 0.66) | $1 (0.22 / −0.27; $3,500; 0.35) |
| `s2` (0.71) | $31 (0.58 / 0.49; $31,095; 0.91) | $4 (0.65 / 0.71; $2,040; 0.98) | $18 (0.55 / 0.05; $17,124; 0.53) | $1 (0.39 / −0.01; $1,740; 0.44) |

- Candidate `s1b`, what differs from the delivered settings: `EntryCrossLookback` 1 → 2, `ExitCrossLookback` 2 → 1 (on every market).
- Candidate `s2`, what differs from the delivered settings: `ExitCrossLookback` 2 → 3 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: DoubleStochasticsPeriod=6, EntryCrossLookback=1, ExitCrossLookback=2, MacdFastPeriod=8, MacdSignalPeriod=6, MacdSlowPeriod=18, BarMinutes=71 (NQ); DoubleStochasticsPeriod=6, EntryCrossLookback=1, ExitCrossLookback=2, MacdFastPeriod=8, MacdSignalPeriod=6, MacdSlowPeriod=18, BarMinutes=71 (ES).
Bars: [34, 44, 51, 71] -> [51, 71, 89, 107] (upper edge, beyond it).

- DoubleStochasticsPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- EntryCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- ExitCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- MacdFastPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- MacdSignalPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- MacdSlowPeriod: NQ [10, 14, 18], ES [10, 14, 18] (lower edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b08](../optimized-originals/reviews/b08.md), 2026-12-01 01:36; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 13; corrected or answered since: 13. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,944 settings the winning neighborhood scored 0.54, walk-forward 0.66/0.45. NQ was profitable in all eight calendar years, ES in five. The best 5% supplied 140%/150%, and doubled costs leave +$39/+$23. No market passed one-contract participation. The documented FDAX 51-minute recipe used one-tick fills. The index tests used one-minute fills.


### `Strategy5_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 5 A trades MACD crosses during an overnight window when the double stochastic of Relative Spread Strength confirms the direction. Opposing MACD crosses, the window-end rule and the native session exit can close a position.

- **Entry rule:** At each eligible primary bar close inside the window, CrossAbove(MACD1.Default, MACD1.Avg, 2) tests for an upward cross in the last two bars. If the current DoubleStochasticsinput1[0] is at or above DStop=90 and Direction permits longs, EnterLong submits a market order. CrossBelow with the same two-bar lookback, a current stochastic at or below Dsbottom=10, and a direction permitting shorts submits an EnterShort market order. Both calls use Quantity and an empty signal name. The entry checks run independently in that order and may submit an opposite-side entry while holding.
- **Exits:** Inside the window, after both entry checks, a MACD cross below its average on the current bar calls ExitLong, and a cross above calls ExitShort. These market exits each use a one-bar cross lookback and Quantity, independently of Direction and the stochastic reading. Outside the window, FlattenAtWindowEnd=true submits a market exit for Quantity on each primary close while a position remains, then the method returns. With the switch off, it returns immediately and skips the MACD exits as well. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session exit. The strategy sets no stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The callback returns on nonprimary updates or when CurrentBars[0] < 2. EnableTimeFilter=true tests ToTime(Time[0]) on the platform clock. A start at or before the end admits timestamps at or above the start and strictly below the end. An overnight window admits timestamps at or above the start or strictly below the end. Equal endpoints admit no bar. Disabling the filter admits every time and bypasses the window exit. Direction=TradeDir.Both enables both entry sides. The other choices are Long and Short.
- **Size:** Quantity=1 supplies each entry and each explicit exit. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply to the entry calls.
- **Documented set-up:** The July 2026 Q3/Q4 table specifies long and short on NQ 44-minute bars from 21:30 to 01:00 US Central. The A source sets DStop=90, Dsbottom=10, Period=14, EnableTimeFilter=true, StartTime=213000, EndTime=10000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The code creates MACD(Close, 12, 26, 9), RSS(Close, 10, 40, 5) and DoubleStochasticsinput(RSS1, 10). The January 2021 release also documents the MACD and RSS lengths and refers readers to the latest performance chart for bars.
- **Needs:** MACD and RSS take the primary close as input. The A header lists RSS and DoubleStochasticsinput as dependencies. NinjaTrader supplies RSS, also present in the original Strategy 5 download as @RSS.cs. The Wave 4 package supplies DoubleStochasticsinput.cs, which takes the RSS output. The strategy adds no data series and evaluates on bar close.
- **Limits:** The January 2021 post describes strict stochastic thresholds. The A implementation includes equality at 90 and 10. The original Period=14 property is assigned and exposed but never read. A window end that falls between bar closes is first evaluated on the next bar close. Applying the strategy outside NQ prints an intended-instrument warning and trading continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:61-77`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-5/index.md:83-87`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-5.md:35-42`, `strategies/strategy-5.md:46-48`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/@RSS.cs:1-3`, `downloads/gdrive/copy-of-strategy-5-nt8__1xDzPqJqZ2y1h91weOUlu9sAd-niWJeUB/src/Indicators/@RSS.cs:28-33`, `strategies/strategy-5.md:75-75`, `forwardtest/book.csv:232-232`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:14-14`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:13-26`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:28-60`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:62-87`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:89-106`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:108-135`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs:138-175`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:48-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:72-107`.

**Files.** [`Strategy5_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy5_A_Enhanced.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 44 minute | 2026-07-19 to 2026-07-24 | -$35 | 0.96 | $800 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 44 | 2019-01-01 to 2026-11-13 | 411 | -$21,045 | -0.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 44-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`, `EnableTimeFilter=true`, `StartTime=213000`, `EndTime=10000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `RssFastEmaPeriod=10`, `RssSlowEmaPeriod=40`, `RssLength=5`, `StochasticPeriod=10`, `EntryCrossLookbackBars=2`, `ExitCrossLookbackBars=1`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput. ES, MES and MNQ produce the intended-instrument warning at data load and continue trading. Use a trading-hours template with overnight data and a US Central platform clock. The time filter compares the primary bar timestamp directly.
- **Comparison with the author's class:** 411 identical trades on NQ, 44-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2h`): score 0.84 against -0.79 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.84 against -0.64). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy5_A_EnhancedOptimized.cs`](../optimized-originals/Strategy5_A_EnhancedOptimized.cs), labeled `Strategy5_A_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 97-minute bars. ES and MES: 97-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (163 trades), ES (164 trades).
- **First search:** 2 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 2,592 of the 2,592 parameter sets of the 4 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 10000 → 30000, `ExitCrossLookbackBars` 1 → 3, `MacdFastPeriod` 12 → 24, `RssLength` 5 → 1, `StochasticPeriod` 10 → 18, bar period (minutes) 44 → 97.
- **Changed from the reference set-up, ES and MES:** `EndTime` 10000 → 30000, `ExitCrossLookbackBars` 1 → 3, `MacdFastPeriod` 12 → 24, `RssLength` 5 → 1, `StochasticPeriod` 10 → 18, bar period (minutes) 44 → 97.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 408 | −$15 | −0.85 | −0.70 | 0.69 | $34,310 |
| Optimized (delivered) | NQ | 160 | $9 | 0.39 | 0.89 | 1.29 | $17,250 |
| Reference set-up | MNQ | 387 | −$2 | −0.93 | −0.77 | 0.67 | $3,712 |
| Optimized (delivered) | MNQ | 157 | $1 | 0.29 | 0.89 | 1.20 | $1,841 |
| Reference set-up | ES | 362 | −$7 | −0.74 | −0.77 | 0.72 | $14,420 |
| Optimized (delivered) | ES | 161 | $7 | 0.62 | 1.85 | 1.49 | $7,945 |
| Reference set-up | MES | 236 | −$1 | −1.17 | −1.18 | 0.62 | $1,448 |
| Optimized (delivered) | MES | 88 | $1 | 0.83 | 1.80 | 1.78 | $501 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$15 → $9 (Sharpe −0.85 → 0.39, since 2024 −0.70 → 0.89); MNQ −$2 → $1 (Sharpe −0.93 → 0.29, since 2024 −0.77 → 0.89); ES −$7 → $7 (Sharpe −0.74 → 0.62, since 2024 −0.77 → 1.85); MES −$1 → $1 (Sharpe −1.17 → 0.83, since 2024 −1.18 → 1.80).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $9 → $6; MNQ $1 → $0.3; ES $7 → $5; MES $1 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 128%; MNQ 174%; ES 90%; MES 57%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $3,240, 2020 $4,950, 2021 $4,900, 2022 −$11,195, 2023 −$490, 2024 −$2,335, 2025 $12,465, 2026 $6,490; ES 2019 $2,032, 2020 −$1,365, 2021 −$915, 2022 −$1,473, 2023 $775, 2024 $3,480, 2025 $5,347, 2026 $6,587.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 91: 0.39, 94: 0.12, **97: 0.55**, 100: 0.67, 103: 0.97 (mean 0.54; the five side by side 0.62, mean correlation of their daily results 0.62; 0% of their entries and 0% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 91: 0.43, 94: 1.02, **97: 1.13**, 100: 0.44, 103: 0.77 (mean 0.76; the five side by side 0.97, mean correlation of their daily results 0.59; 0% of their entries and 0% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $145,218, $16 a day); two thirds up to 5 ($362,704, $31 a day); most net result a day at 12 contracts ($869,804, $43 a day); participation limit: not met even by one contract (98.1% of the entries and 98.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $7,564, $1 a day); two thirds up to 5 ($37,797, $2 a day); most net result a day at 11 contracts ($83,145, $3 a day); participation limit: not met even by one contract (68.2% of the entries and 67.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $109,633, $19 a day); two thirds up to 14 ($510,987, $66 a day); most net result a day at 38 contracts ($1,387,196, $100 a day); participation limit: not met even by one contract (50.9% of the entries and 15.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $11,474, $3 a day); two thirds up to 17 ($64,793, $11 a day); most net result a day at 49 contracts ($186,608, $18 a day); participation limit: not met even by one contract (76.1% of the entries and 73.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.2% late there; 68% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($11 a day, Sharpe 0.48), two thirds up to 2 ($16 a day, Sharpe 0.37); ES: at least nine tenths of the executed exits on time up to 30 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.4% late there; 81% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($25 a day, Sharpe 0.54), two thirds up to 30 ($119 a day, Sharpe 0.40).

**Delivered: optimized settings (candidate `s2h`).** On the final comparison it scores 0.84 against −0.79 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.84 and −0.64): on NQ 0.46 over the whole history and 0.63 for 2024-26 (reference set-up: −0.83 and −0.78), on ES 0.51 and 1.75 (−0.55 and −0.41), on MNQ 0.27 and 0.62 (−0.93 and −0.89), on MES 0.77 and 1.69 (−1.07 and −0.88). **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$220 together and 2023 to 2026 net $1,548. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$1,720 together and 2023 to 2026 net $16,190. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$207 together and 2024 to 2026 net $1,479. In the walk-forward check of its study (the second grid inside the holding family), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.29 on NQ and −0.37 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s2h`), made with the whole history in view, scored 0.24 and 0.65 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2h`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `MacdFastPeriod` 24 (the largest value tested).
- Candidate `s1` scored 0.42. It is the study's choice over the whole grid. It carries trades overnight where the reference set-up does not: 87% of its NQ trades and 88% of its ES trades are held more than ten hours (reference set-up: none and none), 730 of those 1,180 trades into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1b` scored 0.42. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It carries trades overnight where the reference set-up does not: 93% of its NQ trades and 92% of its ES trades are held more than ten hours (reference set-up: none and none), 807 of those 1,074 trades into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1h` scored 0.36. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` scored 0.77. It is the choice of a second grid (the note written before its runs is under "Second grid" below). It carries trades overnight where the reference set-up does not: 85% of its NQ trades and 82% of its ES trades are held more than ten hours (reference set-up: none and none), 496 of those 1,122 trades into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s2h` (delivered) scored 0.84. It is the choice of a second grid inside the holding family (2026-12-01): the second grid's rule around the first grid's best set that keeps the holding rule, with `FlattenAtWindowEnd` on as in the reference set-up, chosen among the sets with a trading window of at most ten hours. The second grid before it had been laid out around the study's own choice, which carries trades overnight and cannot be the default.
- Walk-forward inside the second grid inside the holding family against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.31 (the grid's own choice, candidate `s1`, not `s2h`, on the same days 0.24, the reference set-up −0.82); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.29 (the grid's own choice, candidate `s1`, not `s2h`, on the same days 0.24, the reference set-up −0.82); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.43 (the grid's own choice, candidate `s1`, not `s2h`, on the same days 0.65, the reference set-up −0.49); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.37 (the grid's own choice, candidate `s1`, not `s2h`, on the same days 0.65, the reference set-up −0.49). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.79) | −$15 (−0.85 / −0.70; $34,310; −0.80) | −$2 (−0.93 / −0.77; $3,712; −0.91) | −$7 (−0.74 / −0.77; $14,420; −0.48) | −$1 (−1.17 / −1.18; $1,448; −0.97) |
| `s1` (0.42) | $99 (0.70 / 0.70; $43,000; 0.67) | $10 (0.71 / 0.79; $4,198; 0.68) | $13 (0.17 / 0.22; $53,980; 0.19) | $2 (0.24 / 0.13; $3,001; 0.15) |
| `s1b` (0.42) | $83 (0.59 / 0.81; $49,200; 0.66) | $9 (0.64 / 0.83; $4,946; 0.69) | $15 (0.20 / 0.27; $39,893; 0.15) | $3 (0.30 / 0.32; $3,920; 0.18) |
| `s1h` (0.36) | $3 (0.13 / 0.70; $10,980; 0.41) | $0.2 (0.07 / 0.67; $1,362; 0.35) | −$0.1 (−0.01 / 0.62; $8,555; 0.49) | −$0.4 (−0.35 / 0.44; $966; 0.19) |
| `s2` (0.77) | **$129 (0.87 / 1.25; $62,090; 1.11)** | **$12 (0.82 / 1.13; $6,282; 1.06)** | $23 (0.26 / 0.63; $41,395; 0.45) | $2 (0.21 / 0.73; $3,904; 0.45) |
| `s2h` (0.84), delivered | $9 (0.39 / 0.89; $17,250; 0.55) | $1 (0.29 / 0.89; $1,841; 0.45) | $7 (0.62 / 1.85; $7,945; 1.13) | $1 (0.83 / 1.80; $501; 1.23) |

- Candidate `s1`, what differs from the delivered settings: `FlattenAtWindowEnd` true → false, `EndTime` 30000 → 20000, `ExitCrossLookbackBars` 3 → 1, `MacdFastPeriod` 24 → 12, `RssLength` 1 → 5, `StochasticPeriod` 18 → 6, bar period (minutes) 97 → 30 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `FlattenAtWindowEnd` true → false, `EndTime` 30000 → 10000, `ExitCrossLookbackBars` 3 → 1, `MacdFastPeriod` 24 → 12, `RssLength` 1 → 3, `StochasticPeriod` 18 → 6, bar period (minutes) 97 → 30 (on every market).
- Candidate `s1h`, what differs from the delivered settings: `EndTime` 30000 → 20000, `ExitCrossLookbackBars` 3 → 2, `MacdFastPeriod` 24 → 16, `RssLength` 1 → 3, `StochasticPeriod` 18 → 14, bar period (minutes) 97 → 65 (on every market).
- Candidate `s2`, what differs from the delivered settings: `FlattenAtWindowEnd` true → false, `EndTime` 30000 → 40000, `ExitCrossLookbackBars` 3 → 1, `MacdFastPeriod` 24 → 10, `RssLength` 1 → 5, `StochasticPeriod` 18 → 6, bar period (minutes) 97 → 44 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: EndTime=20000, ExitCrossLookbackBars=1, FlattenAtWindowEnd=False, MacdFastPeriod=12, RssLength=5, StartTime=213000, StochasticPeriod=6, BarMinutes=30 (NQ); EndTime=20000, ExitCrossLookbackBars=1, FlattenAtWindowEnd=False, MacdFastPeriod=12, RssLength=5, StartTime=213000, StochasticPeriod=6, BarMinutes=30 (ES).
Bars: [30, 44, 65] -> [14, 22, 30, 44] (lower edge, beyond it).

- EndTime: NQ [20000, 30000, 40000], ES [20000, 30000, 40000] (upper edge, beyond it, by the list's step)
- ExitCrossLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- MacdFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- RssLength: NQ [5, 6, 7], ES [5, 6, 7] (upper edge, beyond it)
- StartTime: NQ [193000, 213000, 233000], ES [193000, 213000, 233000] (clock time, the list's step)
- StochasticPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

**Second grid inside the holding family.** The note written before its runs:

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first and the second grid's 2916 sets per market.

First grid's best set that keeps the holding rule: EndTime=20000, ExitCrossLookbackBars=2, MacdFastPeriod=16, RssLength=3, StartTime=213000, StochasticPeriod=14, BarMinutes=65 (NQ); EndTime=20000, ExitCrossLookbackBars=2, MacdFastPeriod=16, RssLength=3, StartTime=213000, StochasticPeriod=14, BarMinutes=65 (ES).
Bars: [30, 44, 65] -> [44, 65, 81, 97] (upper edge, beyond it).

- EndTime: NQ [20000, 30000, 40000], ES [20000, 30000, 40000] (upper edge, beyond it, by the list's step)
- ExitCrossLookbackBars: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- MacdFastPeriod: NQ [16, 20, 24], ES [16, 20, 24] (upper edge, beyond it)
- RssLength: NQ [1, 2, 3], ES [1, 2, 3] (lower edge, beyond it)
- StartTime: NQ [213000], ES [213000] (clock time, the list's step (dropped: grid cap))
- StochasticPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

Extension (2026-12-01 15:30 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (97 minutes), so the bar periods [112, 131, 155, 194] are added with the same sets; the study and the choice are made again on the whole second grid (8 bar periods, 1944 sets per market).

</details>

- **Independent review** ([b10](../optimized-originals/reviews/b10.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 11; corrected or answered since: 2, 11. The reviewer on the weight of the evidence (figures as they were on that day): Of 1,944 sets, 972 were in the holding family. Neighborhood 0.15, walk-forward −0.29/−0.68. NQ lost $8,210 through 2023, and its best 5% supplied 547% of full-period net. Doubled costs leave −$1/−$4. Every market loses under this stress. The window ends at 02:00 Central. With 65-minute bars, 226 of 246 NQ exits occurred at 02:46.
