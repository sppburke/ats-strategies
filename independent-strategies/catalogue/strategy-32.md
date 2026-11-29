# Strategy 32: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-32.md`](../../strategies/strategy-32.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 32 | NQ | Core | live | 49 | 347 | 34.3 | 0.92 | -$11,770 | -$240 | -$20,535 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 201). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy32`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy32.cs`](../../downloads/gdrive/copy-of-strategy-32-nt8__1jcHPZXp0Vprvuq9iQvNsQ4KpfmkJsIJP/src/Strategies/Strategy32.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

204 rows of the author's own result sheets and posts name this class (126 forward test, 69 backtest, 9 optimization), in 27 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 72 minute | 2024-01-01 to 2024-03-22 | $20,040 | 11.55 | -$975 | 10 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 27 |
| backtest | NQ | 72 minute | 2024-01-01 to 2024-03-22 | $20,040 | 11.55 | -$975 | 10 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 27 |
| backtest | NQ | 72 minute | 2024-01-01 to 2024-03-22 | $20,040 | 11.55 | -$975 | 10 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 27 |
| backtest | NQ | 79 minute | 2024-01-01 to 2024-03-22 | $15,749 | 15,750.00 | -$1 | 6 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 25 |
| backtest | NQ | 79 minute | 2024-01-01 to 2024-03-22 | $15,749 | 15,750.00 | -$1 | 6 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 25 |
| backtest | NQ | 79 minute | 2024-01-01 to 2024-03-22 | $15,749 | 15,750.00 | -$1 | 6 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 25 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 115).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 38 | 2019-01-01 to 2026-11-13 | 1,495 | $43,565 | 0.15 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
