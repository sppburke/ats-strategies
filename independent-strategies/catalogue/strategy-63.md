# Strategy 63: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-63.md`](../../strategies/strategy-63.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy63e`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy63e.cs`](../../downloads/gdrive/copy-of-strategy-63e__1jH1I5Wkrl_tG4sGCA9tbIzyHith0FMUH/src/Strategies/Strategy63e.cs).

**The author's published back-tests and sheets.**

9 rows of the author's own result sheets and posts name this class (9 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | BTC | 48 | 2022-03-01 to 2023-03-01 | $5,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 36 |
| optimization | ES | 21 | 2022-03-01 to 2023-03-01 | $3,812 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 35 |
| optimization | NQ | 7 | 2022-03-01 to 2023-03-01 | $3,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 37 |
| optimization | GC | 16 | 2022-03-01 to 2023-03-01 | $3,400 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 33 |
| optimization | EMD | 19 | 2022-03-01 to 2023-03-01 | $3,400 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 34 |
| optimization | NQ | 11 | 2022-03-01 to 2023-03-01 | $3,000 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 32 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 7).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 48 | 2019-01-01 to 2026-11-13 | 72 | $13,140 | 0.43 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy63b`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy63b.cs`](../../downloads/gdrive/copy-of-strategy-63b__1Zl0PGflMRyVgXgIkiPFxiGOxReXQD9pL/src/Strategies/Strategy63b.cs).

**The author's published back-tests and sheets.**

3 rows of the author's own result sheets and posts name this class (3 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | ES | 50 | 2022-03-01 to 2023-03-01 | $4,250 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 15 |
| optimization | ES | 13 | 2022-03-01 to 2023-03-01 | $3,362 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 13 |
| optimization | ES | 31 | 2022-03-01 to 2023-03-01 | $3,000 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 14 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 48 | 2019-01-01 to 2026-11-13 | 109 | $12,692 | 0.43 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy63d`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy63d.cs`](../../downloads/gdrive/copy-of-strategy-63d__1Rbd4-0yDqqIWbxDJylWouczWIPq9o3-9/src/Strategies/Strategy63d.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | ES | 46 | 2022-03-01 to 2023-03-01 | $5,525 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 30 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 48 | 2019-01-01 to 2026-11-13 | 137 | $4,365 | 0.12 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy63f`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy63f.cs`](../../downloads/gdrive/copy-of-strategy-63f__1_zDGGU1jbMEyMaOnpU6gGQZ_OBwNP845/src/Strategies/Strategy63f.cs).

**The author's published back-tests and sheets.**

12 rows of the author's own result sheets and posts name this class (12 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | BTC | 40 | 2022-03-01 to 2023-03-01 | $5,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 47 |
| optimization | ES | 23 | 2022-03-01 to 2023-03-01 | $4,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 44 |
| optimization | ES | 16 | 2022-03-01 to 2023-03-01 | $4,250 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 41 |
| optimization | ES | 21 | 2022-03-01 to 2023-03-01 | $4,250 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 43 |
| optimization | EMD | 17 | 2022-03-01 to 2023-03-01 | $3,600 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 42 |
| optimization | NQ | 10 | 2022-03-01 to 2023-03-01 | $3,400 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 40 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 10).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 48 | 2019-01-01 to 2026-11-13 | 70 | $1,975 | 0.06 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy63g`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy63g.cs`](../../downloads/gdrive/copy-of-strategy-63g__1qgkhBanaSI-fF8EhV9dvIWDcrpR3Ru4h/src/Strategies/Strategy63g.cs).

**The author's published back-tests and sheets.**

8 rows of the author's own result sheets and posts name this class (8 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | FDAX | 9 | 2022-03-01 to 2023-03-01 | $11,000 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 57 |
| optimization | FDAX | 18 | 2022-03-01 to 2023-03-01 | $8,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 51 |
| optimization | FDAX | 21 | 2022-03-01 to 2023-03-01 | $8,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 52 |
| optimization | FDAX | 27 | 2022-03-01 to 2023-03-01 | $7,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 53 |
| optimization | FDAX | 54 | 2022-03-01 to 2023-03-01 | $5,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 56 |
| optimization | NQ | 12 | 2022-03-01 to 2023-03-01 | $3,300 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 50 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 8).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 48 | 2019-01-01 to 2026-11-13 | 67 | -$4,360 | -0.10 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy63h`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy63h.cs`](../../downloads/gdrive/copy-of-strategy-63h__1rNNky6syQ6_5O0hT_Z2V7YPz7ChpZ1u9/src/Strategies/Strategy63h.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | ES | 25 | 2022-03-01 to 2023-03-01 | $3,750 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 59 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 48 | 2019-01-01 to 2026-11-13 | 68 | -$3,515 | -0.10 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy63a`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy63a.cs`](../../downloads/gdrive/copy-of-strategy-63a__15ESykhCU9zMtHQ-a1wk70bcrsnwaS-pK/src/Strategies/Strategy63a.cs).

**The author's published back-tests and sheets.**

12 rows of the author's own result sheets and posts name this class (12 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | BTC | 48 | 2022-03-01 to 2023-03-01 | $7,000 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 9 |
| optimization | ES | 44 | 2022-03-01 to 2023-03-01 | $4,000 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 8 |
| optimization | NQ | 19 | 2022-03-01 to 2023-03-01 | $3,800 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 4 |
| optimization | NQ | 26 | 2022-03-01 to 2023-03-01 | $3,800 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 6 |
| optimization | EMD | 50 | 2022-03-01 to 2023-03-01 | $3,800 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 10 |
| optimization | ES | 48 | 2022-03-01 to 2023-03-01 | $3,750 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 9 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 10).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 48 | 2019-01-01 to 2026-11-13 | 146 | -$5,880 | -0.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy63c`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy63c.cs`](../../downloads/gdrive/copy-of-strategy-63c__1i0Aa99D9qA5VbYVjur0DhL9MG4xM6yj2/src/Strategies/Strategy63c.cs).

**The author's published back-tests and sheets.**

18 rows of the author's own result sheets and posts name this class (18 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | ES | 32 | 2022-03-01 to 2023-03-01 | $5,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 20 |
| optimization | NQ | 10 | 2022-03-01 to 2023-03-01 | $4,300 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 17 |
| optimization | NQ | 17 | 2022-03-01 to 2023-03-01 | $3,600 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 18 |
| optimization | EMD | 48 | 2022-03-01 to 2023-03-01 | $3,600 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 25 |
| optimization | NQ | 29 | 2022-03-01 to 2023-03-01 | $3,500 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 19 |
| optimization | EMD | 52 | 2022-03-01 to 2023-03-01 | $3,400 |  |  |  | `downloads/gsheet/63subs__1-aanvloAQQ9X37LlVLZ9KSfxcFn2qEuIuirW0IYPBCw/63subs.xlsx`, sheet "Copy of Sheet3", row 28 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 16).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 48 | 2019-01-01 to 2026-11-13 | 168 | -$12,828 | -0.29 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
