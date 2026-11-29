# Strategy 10: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-10.md`](../../strategies/strategy-10.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 10 | NQ | Core | live | 50 | 1,518 | 34.8 | 0.79 | -$67,160 | -$1,343 | -$72,550 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 249). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy10`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy10.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Strategies/Strategy10.cs).

**The author's published back-tests and sheets.**

26 rows of the author's own result sheets and posts name this class (21 optimization, 3 backtest, 2 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $229,865 | 1.18 | -$7,980 | 17,082 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:20` |
| backtest | GC | 9 range | 2021-03-01 to 2022-03-01 | $93,620 | 1.23 | -$4,970 | 10,129 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:19` |
| optimization | FDAX | 70 Minute | 2021-09-01 to 2022-09-02 | $110,275 | 2.24 | -$10,600 | 179 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 151 |
| optimization | NQ | 104 Minute | 2021-09-01 to 2022-09-02 | $52,085 | 1.32 | -$23,365 | 244 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 113 |
| optimization | ES | 95 Minute | 2021-09-01 to 2022-09-02 | $45,575 | 1.51 | -$10,338 | 251 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 107 |
| optimization | HG | 113 Minute | 2021-09-01 to 2022-09-02 | $33,788 | 1.59 | -$6,363 | 222 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 128 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 23).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 14,713 | -$84,330 | -5.79 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
