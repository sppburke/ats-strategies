# Strategy 65: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-65.md`](../../strategies/strategy-65.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 65 | NQ | Observe | live | 4 | 14 | 100 | 999 | $1,405 | $351 | $0 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 90). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy65`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy65.cs`](../../downloads/gdrive/strategy-65__1MJcjIVWymGp39cDuMTX_NXey440ktuL9/src/Strategies/Strategy65.cs).

**The author's published back-tests and sheets.**

50 rows of the author's own result sheets and posts name this class (25 forward test, 25 backtest), in 8 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-09-08 to 2023-09-08 | $81,750 | 2.12 | -$35,010 | 119 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf` |
| backtest | NQ | 53 minute | 2022-09-08 to 2023-09-08 | $81,750 | 2.12 | -$35,010 | 119 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 43 minute | 2022-09-08 to 2023-09-08 | $59,775 | 1.98 | -$10,437 | 148 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | HG | 44 minute | 2022-09-08 to 2023-09-08 | $13,925 | 3.12 | -$1,937 | 102 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NQ | 49 minute | 2022-09-08 to 2023-09-08 | $12,545 | 8.01 | -$950 | 146 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NKD | 56 minute | 2022-09-08 to 2023-09-08 | $7,000 | 7.67 | -$500 | 24 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 28).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 57 | 2019-01-01 to 2026-11-13 | 120 | -$5,865 | -0.33 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy65rev`

*Version:* reversed version.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy65rev.cs`](../../downloads/gdrive/65rev__1bycGqC5WdJzCxDw76E8UwoWV4sbfzmuY/src/Strategies/Strategy65rev.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 forward test), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 57 | 2019-01-01 to 2026-11-13 | 119 | -$2,290 | -0.14 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
