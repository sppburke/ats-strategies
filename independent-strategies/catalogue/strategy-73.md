# Strategy 73: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-73.md`](../../strategies/strategy-73.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy732019to2020`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy732019to2020.cs`](../../downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732019to2020.cs).

**The author's published back-tests and sheets.**

210 rows of the author's own result sheets and posts name this class (208 backtest, 2 other), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | MELI | 1 Day | 2019-10-01 to 2020-12-31 | $104,668 | 2.49 | -$10,042 | 47 | `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx`, sheet "Stocks_The Natural", row 63 |
| backtest | BKNG | 1 Day | 2019-10-01 to 2020-12-31 | $74,125 | 99.00 | $0 | 74 | `downloads/gsheet/ats-stocks-73-martingale__1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/ATS_Stocks_73_Martingale.xlsx`, sheet "Sheet1", row 20 |
| backtest | MELI | 1 Day | 2019-10-01 to 2020-12-31 | $65,289 | 13.08 | -$5,404 | 61 | `downloads/gsheet/ats-stocks-73-martingale__1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/ATS_Stocks_73_Martingale.xlsx`, sheet "Sheet1", row 63 |
| backtest | BKNG | 1 Day | 2019-10-01 to 2020-12-31 | $55,051 | 1.31 | -$37,365 | 79 | `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx`, sheet "Stocks_The Natural", row 20 |
| backtest | ALGN | 1 Day | 2019-10-01 to 2020-12-31 | $46,716 | 99.00 | $0 | 8 | `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx`, sheet "Stocks_The Natural", row 8 |
| backtest | CHTR | 1 Day | 2019-10-01 to 2020-12-31 | $35,000 | 8.00 | -$5,000 | 9 | `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx`, sheet "Stocks_The Natural", row 25 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 210).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Day 1 | 2019-01-01 to 2026-11-13 | 53 | $358,820 | 1.34 | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy732023to2024v3`

*Version:* version 3.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy732023to2024v3.cs`](../../downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/src/Strategies/Strategy732023to2024v3.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 1 Day | 2023-01-01 to 2024-08-01 | $1,679,890 |  |  | 123 | `downloads/gsheet/strategy73v3-trades__1-omK3Hl3TYEyH5GW274RI-F-qnWy54y2/Strategy73v3_Trades.xlsx` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Day 1 | 2019-01-01 to 2026-11-13 | 49 | $120,785 | 0.67 | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy732023to2024`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy732023to2024.cs`](../../downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732023to2024.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Day 1 | 2019-01-01 to 2026-11-13 | 94 | $117,840 | 0.33 | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
