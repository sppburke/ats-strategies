# Strategy 69: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-69.md`](../../strategies/strategy-69.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 69 | NQ | Core | live | 50 | 152 | 28.9 | 0.75 | -$4,845 | -$97 | -$6,065 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 171). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy69`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy69.cs`](../../downloads/gdrive/strategy69-69a-69v2__1HoeMk4CZ9hsfiV8QayuQ5bgsJAnBGqaC/src/Strategies/Strategy69.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 50 minute | 2022-07-01 to 2023-07-01 | $17,885 | 2.62 | -$2,125 | 67 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 57 minute | 2022-07-01 to 2023-07-01 | $10,950 | 3.02 | -$1,962 | 52 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 40 | 2019-01-01 to 2026-11-13 | 714 | -$10,575 | -0.31 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy69a`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy69a.cs`](../../downloads/gdrive/strategy69-69a-69v2__1HoeMk4CZ9hsfiV8QayuQ5bgsJAnBGqaC/src/Strategies/Strategy69a.cs).

**The author's published back-tests and sheets.**

16 rows of the author's own result sheets and posts name this class (16 forward test), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test |  |  |  | $41,230 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 38 |
| forward test | NQ |  |  | $41,015 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 304 |
| forward test | NQ |  |  | $41,015 |  |  |  | `downloads/gsheet/ats-forward-test-ending-9-29__1JoYpoTSyp9cJ9kwzVs4YU3FB_uzY38q_RKKg3UfBmas/ATS Forward Test Ending 9_29.xlsx`, sheet "TPS", row 37 |
| forward test |  |  | 2023-06-27 | $20,650 |  |  |  | `downloads/gsheet/ats-forward-test__1FLyATcq5iwCl_sDm4iwr2lzGOFWINnY1BFzd3aI5y04/ATS Forward Test.xlsx`, sheet "Sheet2", row 38 |
| forward test | NQ |  |  | $20,435 |  |  |  | `downloads/gsheet/ats-forward-test__1FLyATcq5iwCl_sDm4iwr2lzGOFWINnY1BFzd3aI5y04/ATS Forward Test.xlsx`, sheet "Sheet2", row 39 |
| forward test |  |  |  | $19,465 |  |  | 147 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 10).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 40 | 2019-01-01 to 2026-11-13 | 714 | -$14,635 | -0.43 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy69v2`

*Version:* version 2.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy69v2.cs`](../../downloads/gdrive/strategy69-69a-69v2__1HoeMk4CZ9hsfiV8QayuQ5bgsJAnBGqaC/src/Strategies/Strategy69v2.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 40 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
