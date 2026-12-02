# Strategy 59: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-59.md`](../../strategies/strategy-59.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 59 | NQ | Observe | live | 2 | 1 | 100 | 999 | $15,170 | $7,585 | $0 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 43). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy59`

*Version:* the author's release.

Strategy 59 combines the entry conditions of Strategies 2, 3 and 6 across three bar series. It enters long or short when the primary stochastic signals, the 120-minute PFE slope and the 35-minute MACD and directional-strength signals agree.

- **Entry rule:** On each primary bar close, enter long at market when DoubleStochasticsinput(PFE(Close,14,10),10)[0] is at or above DStop, primary DoubleStochastics(Close,10).K and 120-minute PFE(14,10) are both strictly rising, the current 35-minute MACD(12,26,9) is at or above its signal line, and ADX(14) crosses above ADXR(interval 10, period 14) with lookback 1. Enter short at market when the first oscillator is at or below Dsbottom, both rising tests are false, MACD is at or below its signal line and ADX crosses below ADXR with lookback 1. Both entries use the primary series.
- **Exits:** An opposite managed market entry can reverse the position. The native session exit is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class submits no other exits, stops or targets.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The strategy returns unless BarsInProgress is zero and all three series have a current bar index of at least 1. DStop=90 and Dsbottom=10 are inclusive oscillator thresholds. There is no intraday entry window.
- **Size:** EnterLong and EnterShort use DefaultQuantity converted to an integer. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The author illustrates one contract.
- **Documented set-up:** The December 2022 release illustrates NQ on 45-minute bars with one contract. Its results chart also gives 52-minute bars for ES, M2K and YM, 58-minute bars for EMD and MYM, and 11-minute bars for MES. The master sheet lists NQ 45-minute and RTY 29-minute bars, both with DStop=90, Dsbottom=10 and Period=14. Its table header specifies a 5 p.m. Eastern autoclose (4 p.m. Central). On August 2, 2023 the author announced NQ 52-minute and ES 56-minute charts. The September 2023 Q3 sheet lists NQ 56-minute and YM 52-minute charts with the same 90/10/14 inputs. The Q3 sheet gives no intraday entry window.
- **Needs:** The source adds two NQ 06-23 Last series, 120-minute for PFE and 35-minute for MACD, ADX and ADXR. It uses NinjaTrader PFE, DoubleStochastics, MACD, ADX and ADXR plus the bundled DoubleStochasticsinput, which accepts the primary PFE as its input. The strategy adds no tick series.
- **Limits:** The release describes strict thresholds and falling indicators on shorts. In the source, equality qualifies at both oscillator and MACD thresholds, and a flat slope satisfies each short-side IsRising test. Period=14 is declared and assigned but never read by the trading logic. The master sheet describes a secondary one-tick series for its backtests. The released class configures only the two added minute series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-59.md:19-31`, `strategies/strategy-59.md:32-41`, `strategies/strategy-59.md:39-49`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:79-93`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:95-97`, `data/ocr/f5f1fd3aa7314590be4e7fb09265f428a63a1c7ff55d781ae44e8be8fe81d709.txt:4-7`, `data/ocr/f5f1fd3aa7314590be4e7fb09265f428a63a1c7ff55d781ae44e8be8fe81d709.txt:9-12`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:97-107`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:119-135`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:141-167`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:189-193`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs:39-80`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs:84-114`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs:116-137`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/DoubleStochasticsinput.cs:45-69`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/DoubleStochasticsinput.cs:72-95`, `downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@ADXR.cs:84-95`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:113-114`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:144-145`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:92-93`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-5`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:43-45`.

**Files.** [`Strategy59.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Strategies/Strategy59.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/DoubleStochasticsinput.cs), [`@ADX.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@ADX.cs), [`@ADXR.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@ADXR.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@EMA.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@MACD.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@MIN.cs), [`@PFE.cs`](../../downloads/gdrive/copy-of-strategy-59__1XcV-OTd5UH3AyB7dAsIV9sf_8HRfB94P/src/Indicators/@PFE.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

68 rows of the author's own result sheets and posts name this class (60 forward test, 8 backtest), in 16 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 56 minute | 2022-09-08 to 2023-09-08 | $25,135 | 2.44 | -$8,124 | 25 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | YM | 52 minute | 2022-09-08 to 2023-09-08 | $10,345 | 2.31 | -$3,540 | 22 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NQ | 52 minute | 2022-07-01 to 2023-07-01 | $37,465 | 7.16 | -$3,260 | 24 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 56 minute | 2022-07-01 to 2023-07-01 | $18,262 | 5.57 | -$2,275 | 21 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 45 minute | 2021-12-01 to 2022-12-01 | $64,905 | 3.90 | -$10,045 | 35 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:113` |
| backtest | RTY | 29 minute | 2021-12-01 to 2022-12-01 | $22,040 | 4.18 | -$2,680 | 36 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:114` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 34).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 45 | 2019-01-01 to 2026-11-13 | 286 | $79,925 | 0.59 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 172 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 45-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PrimaryPfePeriod=14`, `PrimaryPfeSmooth=10`, `PfeStochPeriod=10`, `PriceStochPeriod=10`, `TrendPfePeriod=14`, `TrendPfeSmooth=10`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `AdxPeriod=14`, `AdxrInterval=10`, `AdxrPeriod=14`, `AdxCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Uses the author's indicator DoubleStochasticsinput. For trade-list parity, use NQ 12-26 as the primary with matching Last history and trading hours for the two added series.
- **Comparison with the author's class:** 286 identical trades on NQ, 45-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.53 against -0.11 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.58 against 0.06). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy59Optimized.cs`](../optimized-originals/Strategy59Optimized.cs), labeled `Strategy59Optimized`; its defaults are the settings for NQ and MNQ on 45-minute bars. ES and MES: 45-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (490 trades), ES (486 trades).
- **Changed from the reference set-up, NQ and MNQ:** `AdxCrossLookback` 1 → 3, `DStop` 90 → 75, `Dsbottom` 10 → 8, `PfeStochPeriod` 10 → 22, `TrendPfePeriod` 14 → 20.
- **Changed from the reference set-up, ES and MES:** `AdxCrossLookback` 1 → 3, `DStop` 90 → 75, `Dsbottom` 10 → 8, `PfeStochPeriod` 10 → 22, `TrendPfePeriod` 14 → 20.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 283 | $36 | 0.54 | 0.16 | 1.30 | $43,180 |
| Optimized (delivered) | NQ | 487 | $78 | 0.84 | 1.16 | 1.40 | $37,429 |
| Reference set-up | MNQ | 262 | $3 | 0.47 | −0.05 | 1.27 | $5,257 |
| Optimized (delivered) | MNQ | 464 | $8 | 0.84 | 1.03 | 1.39 | $3,842 |
| Reference set-up | ES | 288 | −$0.1 | −0.00 | 0.36 | 1.00 | $28,731 |
| Optimized (delivered) | ES | 483 | $10 | 0.20 | 0.58 | 1.08 | $27,629 |
| Reference set-up | MES | 188 | −$3 | −0.60 | −0.37 | 0.75 | $5,154 |
| Optimized (delivered) | MES | 303 | $2 | 0.36 | 0.18 | 1.15 | $1,655 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $36 → $78 (Sharpe 0.54 → 0.84, since 2024 0.16 → 1.16); MNQ $3 → $8 (Sharpe 0.47 → 0.84, since 2024 −0.05 → 1.03); ES −$0.1 → $10 (Sharpe −0.00 → 0.20, since 2024 0.36 → 0.58); MES −$3 → $2 (Sharpe −0.60 → 0.36, since 2024 −0.37 → 0.18).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $78 → $70; MNQ $8 → $7; ES $10 → $3; MES $2 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 116%; MNQ 118%; ES 448%; MES 263%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$850, 2020 $18,620, 2021 −$21,486, 2022 $68,548, 2023 −$10,322, 2024 $46,946, 2025 $38,935, 2026 $18,141; ES 2019 $801, 2020 −$20,588, 2021 $9,875, 2022 $12,727, 2023 −$6,403, 2024 $10,466, 2025 $3,490, 2026 $10,221.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 43: 0.41, 44: 0.66, **45: 0.76**, 46: 0.46, 47: 0.57 (mean 0.57; the five side by side 0.63, mean correlation of their daily results 0.73; 3% of their entries and 89% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 43: 0.02, 44: 0.29, **45: 0.39**, 46: 0.07, 47: −0.10 (mean 0.14; the five side by side 0.14, mean correlation of their daily results 0.76; 5% of their entries and 90% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $1,462,929, $355 a day); two thirds up to 31 ($9,060,422, $1,613 a day); most net result a day at 97 contracts ($28,346,416, $2,695 a day); participation limit: not met even by one contract (47.6% of the entries and 68.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $180,063, $43 a day); two thirds up to 39 ($1,169,757, $207 a day); most net result a day at 126 contracts ($3,780,979, $355 a day); participation limit: not met even by one contract (29.1% of the entries and 59.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $315,370, $19 a day); two thirds up to 7 ($1,104,236, $49 a day); most net result a day at 18 contracts ($2,841,113, $70 a day); participation limit: not met even by one contract (15.7% of the entries and 2.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $37,896, $4 a day); two thirds up to 11 ($208,411, $16 a day); most net result a day at 30 contracts ($568,438, $24 a day); participation limit: not met even by one contract (28.7% of the entries and 12.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.5% late there; 90% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($444 a day, Sharpe 0.86), two thirds up to 6 ($444 a day, Sharpe 0.86); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 5.0% late there; 87% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($23 a day, Sharpe 0.16), two thirds up to 25 ($146 a day, Sharpe 0.12).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.53 against −0.11 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.58 and 0.06): on NQ 0.39 over the whole history and 1.13 for 2024-26 (reference set-up: 0.44 and −0.06), on ES 0.14 and 0.64 (−0.20 and 0.04), on MNQ 0.44 and 0.81 (0.41 and −0.26), on MES 0.40 and 0.27 (−0.68 and −0.61). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.60 on NQ and 0.16 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.50 and 0.63 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DStop` 75 (the smallest value tested); `PfeStochPeriod` 22 (the largest value tested).
- Candidate `s1` scored 0.51. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.51. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.53. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.43 (the study's final choice, `s2`, on the same days 0.50, the reference set-up 0.48); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.60 (the study's final choice, `s2`, on the same days 0.50, the reference set-up 0.48); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.25 (the study's final choice, `s2`, on the same days 0.63, the reference set-up 0.09); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.16 (the study's final choice, `s2`, on the same days 0.63, the reference set-up 0.09). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.11) | $36 (0.54 / 0.16; $43,180; 0.19) | $3 (0.47 / −0.05; $5,257; 0.07) | −$0.1 (−0.00 / 0.36; $28,731; −0.08) | −$3 (−0.60 / −0.37; $5,154; −0.64) |
| `s1` (0.51) | $20 (0.22 / 0.75; $71,224; 0.63) | $2 (0.22 / 0.55; $7,374; 0.46) | −$12 (−0.21 / 0.36; $62,684; 0.41) | **$3 (0.47 / 0.50; $2,856; 0.54)** |
| `s1b` (0.51) | $22 (0.25 / 0.67; $73,189; 0.66) | $3 (0.30 / 0.49; $7,362; 0.54) | −$16 (−0.30 / 0.39; $77,560; 0.35) | $2 (0.37 / 0.51; $2,813; 0.49) |
| `s2` (0.53), delivered | $78 (0.84 / 1.16; $37,429; 0.76) | $8 (0.84 / 1.03; $3,842; 0.63) | $10 (0.20 / 0.58; $27,629; 0.39) | $2 (0.36 / 0.18; $1,655; 0.33) |

- Candidate `s1`, what differs from the delivered settings: `AdxCrossLookback` 3 → 2, `DStop` 75 → 85, `Dsbottom` 8 → 10, `PfeStochPeriod` 22 → 14, bar period (minutes) 45 → 34 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `MacdFastPeriod` 12 → 16, `AdxCrossLookback` 3 → 2, `DStop` 75 → 85, `Dsbottom` 8 → 5, `PfeStochPeriod` 22 → 14, bar period (minutes) 45 → 34 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: AdxCrossLookback=2, DStop=85, Dsbottom=10, MacdFastPeriod=12, PfeStochPeriod=14, TrendPfePeriod=20, BarMinutes=34 (NQ); AdxCrossLookback=2, DStop=85, Dsbottom=10, MacdFastPeriod=12, PfeStochPeriod=14, TrendPfePeriod=20, BarMinutes=34 (ES).
Bars: [34, 45, 56, 67] -> [18, 26, 34, 45] (lower edge, beyond it).

- AdxCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- DStop: NQ [75, 80, 85], ES [75, 80, 85] (lower edge, beyond it (a level between 0 and 100))
- Dsbottom: NQ [8, 10, 12], ES [8, 10, 12] (refined: half-gaps)
- MacdFastPeriod: NQ [12], ES [12] (refined: half-gaps (dropped: grid cap))
- PfeStochPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- TrendPfePeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b07](../optimized-originals/reviews/b07.md), 2026-12-01 01:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 6, 11. The reviewer on the weight of the evidence (figures as they were on that day): Of 1,944 sets, 1,928 qualified. The delivered neighborhood averaged 0.347, overfitting was 177/252, and walk-forward was 0.13/−0.37. Final s1b beats s1 by just **0.00091**. Omitting one calendar year at a time reverses that order five times in eight. NQ lost $66,285 in 2020, the top 5% supplied 349% of NQ net, and doubled costs leave $15/−$23 per day.
