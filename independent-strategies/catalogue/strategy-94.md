# Strategy 94: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-94.md`](../../strategies/strategy-94.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 94 | NQ | Core | live | 114 | 1,648 | 90.1 | 0.9 | -$22,995 | -$202 | -$38,255 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 221). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy94_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy94_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy94_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 1000 tick | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1000 | 2026-08-13 to 2026-11-13 | 21 | $4,730 | 2.69 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy94`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy94.cs`](../../downloads/gdrive/strategy-94__1WjpvGnw7NXQDmNywpUTklvSdnZzvmVXv/src/Strategies/Strategy94.cs).

**The author's published back-tests and sheets.**

60 rows of the author's own result sheets and posts name this class (60 optimization), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | NQ | 62 Minute |  | $76,835 | 3.31 | -$10,760 | 177 | `downloads/gdrive/strategy94-optimization-30-to-90-min-strength__1ijoIiozQqyyjaDvNiDjNIH6imBGSvRnt/Strategy94_Optimization_30 to 90 min_Strength.csv:30` |
| optimization | NQ | 69 Minute |  | $64,725 | 8.21 | -$8,975 | 105 | `downloads/gdrive/strategy94-optimization-30-to-90-min-strength__1ijoIiozQqyyjaDvNiDjNIH6imBGSvRnt/Strategy94_Optimization_30 to 90 min_Strength.csv:18` |
| optimization | NQ | 62 Minute |  | $63,775 | 78.30 | -$825 | 93 | `downloads/gdrive/strategy94-optimization-30-to-90-min__1ybgLlbfXUMBwnQiCTQ-sNqNWtkm3Brf9/Strategy94_Optimization_30 to 90 min.csv:8` |
| optimization | NQ | 85 Minute |  | $59,025 | 7.30 | -$7,025 | 101 | `downloads/gdrive/strategy94-optimization-30-to-90-min-strength__1ijoIiozQqyyjaDvNiDjNIH6imBGSvRnt/Strategy94_Optimization_30 to 90 min_Strength.csv:28` |
| optimization | NQ | 89 Minute |  | $50,170 | 8.24 | -$6,300 | 89 | `downloads/gdrive/strategy94-optimization-30-to-90-min-strength__1ijoIiozQqyyjaDvNiDjNIH6imBGSvRnt/Strategy94_Optimization_30 to 90 min_Strength.csv:22` |
| optimization | NQ | 85 Minute |  | $37,700 | 54.86 | -$700 | 56 | `downloads/gdrive/strategy94-optimization-30-to-90-min__1ybgLlbfXUMBwnQiCTQ-sNqNWtkm3Brf9/Strategy94_Optimization_30 to 90 min.csv:18` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 8).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 62 | 2019-01-01 to 2026-11-13 | 990 | -$95,670 | -0.67 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy94v2`

*Version:* version 2.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy94v2.cs`](../../downloads/gdrive/strategy94v2__1zv0qusDoQlF3eVx243m7YuHJMTrEbBUH/src/Strategies/Strategy94v2.cs).

**The author's published back-tests and sheets.**

102 rows of the author's own result sheets and posts name this class (102 forward test), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test |  | 18 minute | 2025-03-23 to 2025-06-19 | $8,305 |  |  |  | `downloads/gsheet/q2-2025-forward-test-portfolio-subscribers-week-3__1RlHWLj-uJw5WAM7eZtIS21MU69rjXwM3OsXXKVHQnaw/Q2 2025 Forward Test Portfolio (Subscribers) _ Week 3.xlsx`, sheet "Sheet2", row 12 |
| forward test | NQ | 18 minute | 2025-03-23 to 2025-06-19 | $8,305 | 8,305.00 |  | 83 | `downloads/gsheet/q2-2025-forward-test-portfolio-week-3__1o5j7aZKD2Zg0W-3PxjwLVSIvXo4_PEA7OdDE54FMzSM/Q2 2025 Forward Test Portfolio _ Week 3.xlsx`, sheet "Q2 2025 Forward Test", row 30 |
| forward test |  | 18 minute | 2025-03-23 to 2025-06-19 | $8,305 |  |  |  | `downloads/gsheet/q2-2025-forward-test-portfolio-week-3__1o5j7aZKD2Zg0W-3PxjwLVSIvXo4_PEA7OdDE54FMzSM/Q2 2025 Forward Test Portfolio _ Week 3.xlsx`, sheet "Sheet2", row 12 |
| forward test | NQ | 18 minute | 2025-03-23 to 2025-06-19 | $8,305 | ♾️ |  | 83 | `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/Q2 2025 Forward Test Portfolio _ Week 7.xlsx`, sheet "Q2 2025 Forward Test", row 30 |
| forward test |  | 18 minute | 2025-03-23 to 2025-06-19 | $8,305 |  |  | 83 | `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/Q2 2025 Forward Test Portfolio _ Week 7.xlsx`, sheet "Sheet2", row 7 |
| forward test |  | 62 minute | 2025-03-23 to 2025-06-19 | $2,100 |  |  |  | `downloads/gsheet/q2-2025-forward-test-portfolio-subscribers-week-3__1RlHWLj-uJw5WAM7eZtIS21MU69rjXwM3OsXXKVHQnaw/Q2 2025 Forward Test Portfolio (Subscribers) _ Week 3.xlsx`, sheet "Sheet2", row 7 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 25).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 62 | 2019-01-01 to 2026-11-13 | 629 | -$34,595 | -0.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy94v3`

*Version:* version 3.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy94v3.cs`](../../downloads/gdrive/strategy-94v3__1tgX9nrgsA0HYkOc--W4YxzYkAsDjcJxC/src/Strategies/Strategy94v3.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 62 | 2019-01-01 to 2026-11-13 | 648 | -$14,475 | -0.08 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
