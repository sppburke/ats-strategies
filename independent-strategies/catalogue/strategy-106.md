# Strategy 106: the author's open-source classes

Written 2026-11-29 12:38 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-106.md`](../../strategies/strategy-106.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 106 B | MHG | Core | live | 114 | 859 | 38 | 0.94 | -$1,564 | -$14 | -$3,369 |
| Strategy 106 A | MGC | Core | live | 114 | 995 | 42.3 | 0.85 | -$12,629 | -$111 | -$13,231 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 150, 203). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy106_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy106_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy106_A_Enhanced.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | MGC | 33 minute | 2026-07-19 to 2026-07-24 | -$400 | 0.78 | $1,372 | 29 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Minute 32 | 2019-01-01 to 2026-11-13 | 5,040 | -$174,420 | -0.40 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy106_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy106_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy106_B_Enhanced.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | MHG | 33 minute | 2026-07-19 to 2026-07-24 | -$75 | 0.90 | $291 | 36 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| HG | Minute 32 | 2019-01-01 to 2026-11-13 | 3,920 | -$155,918 | -1.00 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy106`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy106.cs`](../../downloads/gdrive/strategy106__1oRxoowgdxT1F00aW5Kby4nL-uPZRpHo9/src/Strategies/Strategy106.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Optimized version.**

- **State:** waiting for its set-up to be written.
