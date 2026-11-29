# Strategy 60: the author's open-source classes

Written 2026-11-29 12:38 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-60.md`](../../strategies/strategy-60.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy60`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy60.cs`](../../downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs). Calls the author's indicator `SmoothedRsiInverseFisherTransform`.

**The author's published back-tests and sheets.**

20 rows of the author's own result sheets and posts name this class (14 backtest, 6 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | EMD | 31 minute | 2022-04-01 to 2023-04-01 | $99,140 | 1.49 | -$16,720 | 535 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:88` |
| backtest | EMD | 31 minute | 2022-04-01 to 2023-04-01 | $99,140 | 1.49 | -$16,720 | 535 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 90 |
| backtest | FDAX | 55 minute | 2022-04-01 to 2023-04-01 | $76,625 | 1.52 | -$12,825 | 252 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:90` |
| backtest | FDAX | 55 minute | 2022-04-01 to 2023-04-01 | $76,625 | 1.52 | -$12,825 | 252 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 92 |
| backtest | NQ | 23 minute | 2022-04-01 to 2023-04-01 | $73,795 | 1.40 | -$22,430 | 309 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:92` |
| backtest | NQ | 23 minute | 2022-04-01 to 2023-04-01 | $73,795 | 1.40 | -$22,430 | 309 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 94 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 14).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| EMD | Minute 14 | 2019-01-01 to 2026-11-13 | 5,014 | $55,090 | 0.22 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy60a`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy60a.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Strategies/Strategy60a.cs). Calls the author's indicator `SmoothedRsiInverseFisherTransform`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| EMD | Minute 14 | 2019-01-01 to 2026-11-13 | 5,340 | -$31,710 | -0.14 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
