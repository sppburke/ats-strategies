# Strategy 102: the author's open-source classes

Written 2026-11-29 11:58 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-102.md`](../../strategies/strategy-102.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 102 | NQ | Observe | armed | 48 | 7 | 28.6 | 2.7 | $2,805 | $58 | -$1,055 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 80). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `CHAuthorityVWAP_Retest_v2`

*Version:* version 2.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`CHAuthorityVWAPRetest.cs`](../../downloads/gdrive/strategy-102__1bvqMt9xsC0G_NqJ0fUbPw51Kcsl2b_8P/src/Strategies/CHAuthorityVWAPRetest.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 1,908 | -$26,030 | -0.47 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `CHAuthorityVWAP_Simple_Fixed`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`CHAuthorityVWAPSimple.cs`](../../downloads/gdrive/strategy-102__1bvqMt9xsC0G_NqJ0fUbPw51Kcsl2b_8P/src/Strategies/CHAuthorityVWAPSimple.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 2,109 | $31,110 | 0.18 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `CHAuthorityVWAP_Touch`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`CHAuthorityVWAPTouch.cs`](../../downloads/gdrive/strategy-102__1bvqMt9xsC0G_NqJ0fUbPw51Kcsl2b_8P/src/Strategies/CHAuthorityVWAPTouch.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 3,734 | -$89,515 | -1.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
