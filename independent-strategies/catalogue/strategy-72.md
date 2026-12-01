# Strategy 72: the author's open-source classes

Written 2026-12-01 03:07 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-72.md`](../../strategies/strategy-72.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 72 Equities | ES | Incubator | armed | 111 | 10 | 30 | 0.4 | -$1,838 | -$17 | -$2,475 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 154). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy72Equities`

*Version:* the author's release.

The strategy trades the primary market long when two signals agree on NQ, a recent upward MACD crossover on tick bars and a bullish engulfing pattern on minute bars. The same crossover can close the long independently of the candlestick pattern.

- **Entry rule:** With Calculate=Calculate.OnBarClose, OnBarUpdate evaluates the entry and crossover exit only on a primary bar close. CrossAbove tests whether the MACD line on Closes[1], calculated with periods 12, 26 and 9, crossed above its average within the last 10 bars. The strategy also requires CandlestickPattern1[0] == 1 on the latest NQ 15-minute bar. In a downtrend, the indicator requires the previous bar to close below its open, the current bar to close above its own open, the current close to exceed the previous open, and the current open to be below the previous close. It suppresses a new match if it found one on either of the preceding two bars. When both signals agree, EnterLong requests a market entry on the primary instrument.
- **Exits:** After testing the entry, the strategy independently tests the identical 10-bar upward crossover and calls ExitLong at market for DefaultQuantity. That call can occur on the same update as EnterLong. IsExitOnSessionCloseStrategy=true with ExitOnSessionCloseSeconds=30. The class defines no stop loss, profit target or short order.
- **Filters and limits:** BarsInProgress must equal 0. The code returns if CurrentBars[0] < 1, CurrentBars[1] < 10 or CurrentBars[2] < 0. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The sole strategy input is Trendstregnth=4, with a minimum of 1. The class contains no separate intraday window or P&L gate.
- **Size:** Both order calls convert NinjaTrader's DefaultQuantity to an integer. The release reports a one-contract NQ test. The September 29 follow-up used 100 shares for tests on NASDAQ-100 stocks.
- **Documented set-up:** The September 16, 2023 release shows NQ 51-minute and ES 46-minute primary bars for its September 13, 2022 through September 12, 2023 test. The Analyzer used Last prices, instrument trading hours, Standard fills and Trendstregnth=20. The author used NQ for both signal series across equities. The September 26 Q3 chart covers September 8, 2022 through September 8, 2023 and lists ES 58-minute and NQ 46-minute primary bars, both with trend strength 20 and no stop or target. The November 2026 ES deployment listing gives neither a primary period nor an intraday window.
- **Needs:** The built-in MACD reads closes from the added NQ 5,000-tick Last series and CandlestickPattern reads the NQ 15-minute Last series. Historical tick data is needed to form the 5,000-tick bars.
- **Limits:** The author explicitly describes the cross-up exit. The entry and exit conditions can be true on the same primary close, and the source does not say how overlapping order submissions fill in live trading.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs:25-32`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs:36-59`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs:60-69`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs:72-103`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Indicators/@CandlestickPattern.cs:86-90`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Indicators/@CandlestickPattern.cs:476-487`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Indicators/@CandlestickPattern.cs:519-521`, `content/strategy-descriptions/2023-09-16-automated-trading-strategy-72/index.md:29-33`, `content/strategy-descriptions/2023-09-16-automated-trading-strategy-72/index.md:70-76`, `content/strategy-descriptions/2023-09-16-automated-trading-strategy-72/index.md:105-122`, `content/strategy-descriptions/2023-09-16-automated-trading-strategy-72/index.md:138-144`, `data/ocr/7de80338e9b3315c84f97cb5d4070b62ef2cd9622aad700abdae4891feea7563.txt:6-7`, `data/ocr/39bea226a29f42767f6ef2a339f6659c1d304c800fe311cecbb75c76dd33a30c.txt:4-24`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-5`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:39-45`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:135-137`, `content/newsletter/2023-09-29-strategy-72-follow-up-nasdaq-100/index.md:37-47`, `strategies/strategy-72.md:31-39`, `strategies/strategy-72.md:41-47`, `forwardtest/book.csv:154-154`.

**Files.** [`Strategy72Equities.cs`](../../downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs).

**The author's published back-tests and sheets.**

1066 rows of the author's own result sheets and posts name this class (1040 optimization, 14 backtest, 11 forward test, 1 other), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 46 minute | 2022-09-08 to 2023-09-08 | $16,050 | 4.21 | -$1,386 | 49 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 58 minute | 2022-09-08 to 2023-09-08 | $10,600 | 4.39 | -$737 | 49 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | EMD | 60 minute | 2022-09-08 to 2023-09-08 | $7,970 | 3.90 | -$910 | 35 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | YM | 46 minute | 2022-09-08 to 2023-09-08 | $7,020 | 4.42 | -$395 | 49 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | RTY | 60 minute | 2022-09-08 to 2023-09-08 | $4,200 | 4.23 | -$380 | 37 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NKD | 58 minute | 2022-09-08 to 2023-09-08 | $2,325 | 8.15 | -$200 | 11 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 1056).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 44 | 2019-01-01 to 2026-11-13 | 69 | $3,730 | 0.19 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 12-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 58-minute bars; `Trendstregnth=20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `CrossLookbackBars=10`.
- **To know before running it:** Adds another instrument: NQ 12-26. Needs tick data: every primary market requires NQ Last tick history to build the 5,000-tick MACD bars. The earlier test machine’s tick history began in late November 2025, so verify coverage for the requested study period.
- **Comparison with the author's class:** 41 identical trades on NQ, 58-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.
