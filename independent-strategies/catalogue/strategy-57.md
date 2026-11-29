# Strategy 57: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-57.md`](../../strategies/strategy-57.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 57 | NQ | Incubator | live | 49 | 27 | 48.1 | 0.51 | -$10,375 | -$212 | -$16,935 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 195). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy57`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy57.cs`](../../downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs).

**The author's published back-tests and sheets.**

85 rows of the author's own result sheets and posts name this class (60 forward test, 25 backtest), in 17 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-12-22 to 2023-12-22 | $43,935 | 4.17 | -$5,855 | 40 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 45 |
| backtest | NQ | 86 minute | 2022-12-22 to 2023-12-22 | $43,935 | 4.17 | -$5,855 | 40 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 45 |
| backtest | NQ | 85 minute | 2022-12-22 to 2023-12-22 | $33,120 | 6.71 | -$3,335 | 30 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 46 |
| backtest | NQ | 90 minute | 2022-12-22 to 2023-12-22 | $28,850 | 8.12 | -$3,265 | 25 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 47 |
| backtest | NQ | 89 minute | 2022-12-22 to 2023-12-22 | $24,240 | 7.88 | -$3,300 | 20 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 48 |
| backtest | NQ | 79 minute | 2022-12-22 to 2023-12-22 | $21,995 | 6.99 | -$3,215 | 22 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 50 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 48).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 17 | 2019-01-01 to 2026-11-13 | 547 | $118,140 | 0.94 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
