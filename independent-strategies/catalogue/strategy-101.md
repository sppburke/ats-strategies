# Strategy 101: the author's open-source classes

Written 2026-11-29 11:58 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-101.md`](../../strategies/strategy-101.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 101 V3 | NQ | Observe | armed | 113 | 8 | 12.5 | 0.18 | -$1,260 | -$11 | -$1,535 |
| Strategy 101 V2 | NQ | Observe | armed | 113 | 8 | 12.5 | 0.18 | -$1,290 | -$11 | -$1,565 |
| Strategy 101 V3 — Reversed | NQ | Core | live | 55 | 108 | 39.8 | 0.88 | -$1,500 | -$27 | -$4,250 |
| Strategy 101 V2 — Reversed | NQ | Core | live | 55 | 112 | 40.2 | 0.87 | -$1,720 | -$31 | -$4,395 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 139, 141, 144, 152). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Claude37`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Claude37.cs`](../../downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/src/Strategies/Claude37.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 31 | 2019-01-01 to 2026-11-13 | 3,226 | $69,745 | 0.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `GROK3`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`GROK3.cs`](../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/GROK3.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 31 | 2019-01-01 to 2026-11-13 | 3 | $2,740 | 0.46 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Manus`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Manus.cs`](../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/Manus.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 31 | 2019-01-01 to 2026-11-13 | 6 | $265 | 0.10 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `OpenAI03`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`OpenAI03.cs`](../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/OpenAI03.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 31 | 2019-01-01 to 2026-11-13 | 4 | -$760 | -0.50 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `OpenAI04Reversed`

*Version:* reversed version.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`OpenAI04.cs`](../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/OpenAI04.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 31 | 2019-01-01 to 2026-11-13 | 1,756 | -$1,439,205 | -0.62 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy101`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy101.cs`](../../downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/src/Strategies/Strategy101.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 31 | 2019-01-01 to 2026-11-13 | 1,258 | -$12,915 | -1.67 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
