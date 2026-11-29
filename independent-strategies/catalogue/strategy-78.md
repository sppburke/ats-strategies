# Strategy 78: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-78.md`](../../strategies/strategy-78.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 78 A | NQ | Core | armed | 111 | 96 | 96.9 | 1.23 | $475 | $4 | -$1,425 |
| Strategy 78 B | NQ | Incubator | live | 102 | 26 | 88.5 | 1.61 | $265 | $3 | -$435 |
| Strategy 78 C | NQ | Observe | armed | 111 | 9 | 77.8 | 1.33 | $70 | $1 | -$215 |
| Strategy 78 B 5x | NQ | Incubator | live | 26 | 15 | 80 | 0.73 | -$145 | -$6 | -$545 |
| Strategy 78 C2 | NQ | Observe | armed | 99 | 6 | 66.7 | 0.76 | -$1,425 | -$14 | -$6,040 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 101, 103, 107, 117, 143). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy78c1unlocked`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy78c1unlocked.cs`](../../downloads/gdrive/strategy-78-v1__1ryPu5zjKYDs4Wd8Qu74RuzkqQ8_5SCvX/src/Strategies/Strategy78c1unlocked.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

4 rows of the author's own result sheets and posts name this class (3 backtest, 1 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 80 minute | 2024-01-01 to 2024-03-22 | $1,299 | 1,300.00 | -$1 | 13 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 109 |
| backtest | NQ | 80 minute | 2024-01-01 to 2024-03-22 | $1,299 | 1,300.00 | -$1 | 13 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 109 |
| backtest | NQ | 80 minute | 2024-01-01 to 2024-03-22 | $1,299 | 1,300.00 | -$1 | 13 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 109 |
| forward test | NQ |  | 2023-01-01 to 2024-05-24 | $1,000 |  |  | 4 | `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx`, sheet "Sheet1", row 296 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 86 | 2019-01-01 to 2026-11-13 | 593 | -$9,590 | -0.60 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy78scalper2`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy78scalper2.cs`](../../downloads/gdrive/strategy-78v2__11Vr6698nOcpMNCYt68gLCg8nMrdo_Ktf/src/Strategies/Strategy78scalper2.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

54 rows of the author's own result sheets and posts name this class (32 optimization, 21 backtest, 1 forward test), in 5 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 3 minute | 2024-01-01 to 2024-03-22 | $2,799 | 2,800.00 | -$1 | 28 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 110 |
| backtest | NQ | 3 minute | 2024-01-01 to 2024-03-22 | $2,799 | 2,800.00 | -$1 | 28 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 110 |
| backtest | NQ | 3 minute | 2024-01-01 to 2024-03-22 | $2,799 | 2,800.00 | -$1 | 28 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 110 |
| backtest | NQ | 1 Minute | 2023-01-07 to 2024-01-07 | $5,100 |  |  | 51 | `downloads/gsheet/subs-ats-strategy-78__1_IYgTM74CiliD1uRYQeGRTBxJhqAUQgvrfpStNQhUYg/Subs-ATS Strategy 78.xlsx` |
| backtest | NQ | 16 Minute | 2023-01-07 to 2024-01-07 | $5,010 |  |  | 51 | `downloads/gsheet/subs-ats-strategy-78__1_IYgTM74CiliD1uRYQeGRTBxJhqAUQgvrfpStNQhUYg/Subs-ATS Strategy 78.xlsx` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 86 | 2019-01-01 to 2026-11-13 | 102 | $8,810 | 0.13 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
