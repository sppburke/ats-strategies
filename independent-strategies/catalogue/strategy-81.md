# Strategy 81: the author's open-source classes

Written 2026-11-29 11:59 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-81.md`](../../strategies/strategy-81.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 81 | NQ | Incubator | armed | 39 | 14 | 64.3 | 1.9 | $1,495 | $38 | -$805 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 86). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `AutoStrategy101`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`AutoStrategy101.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 818 | $28,940 | 0.23 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `AutoStrategy93`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`AutoStrategy93.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

6 rows of the author's own result sheets and posts name this class (6 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-12-22 to 2023-12-22 | $22,980 | 3.04 | -$6,990 | 31 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 85 |
| backtest | NQ | 78 minute | 2022-12-22 to 2023-12-22 | $22,980 | 3.04 | -$6,990 | 31 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 85 |
| backtest | NQ | 32 minute | 2022-12-22 to 2023-12-22 | $18,145 | 2.64 | -$6,990 | 27 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 86 |
| backtest | NQ | 14 minute | 2022-12-22 to 2023-12-22 | $16,315 | 3.49 | -$6,990 | 17 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 84 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 292 | $116,585 | 0.93 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `AutoStrategy94`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`AutoStrategy94.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy94.cs).

**The author's published back-tests and sheets.**

11 rows of the author's own result sheets and posts name this class (11 forward test), in 5 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test |  |  |  | $39,230 |  |  | 296 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ |  | 2024-01-01 | $39,230 |  |  | 296 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ |  | 2023-01-01 to 2024-05-24 | $30,590 |  |  | 160 | `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx`, sheet "Sheet1", row 342 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 4,039 | $55,565 | 0.10 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `AutoStrategy97`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`AutoStrategy97.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy97.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

28 rows of the author's own result sheets and posts name this class (18 backtest, 10 forward test), in 8 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 57 minute | 2024-01-01 to 2024-03-22 | $31,720 | 1.56 | -$8,720 | 70 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 99 |
| backtest | NQ | 57 minute | 2024-01-01 to 2024-03-22 | $31,720 | 1.56 | -$8,720 | 70 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 99 |
| backtest | NQ | 57 minute | 2024-01-01 to 2024-03-22 | $31,720 | 1.56 | -$8,720 | 70 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 99 |
| backtest | NQ | 51 minute | 2024-01-01 to 2024-03-22 | $30,255 | 1.53 | -$8,950 | 69 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 100 |
| backtest | NQ | 51 minute | 2024-01-01 to 2024-03-22 | $30,255 | 1.53 | -$8,950 | 69 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 100 |
| backtest | NQ | 51 minute | 2024-01-01 to 2024-03-22 | $30,255 | 1.53 | -$8,950 | 69 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 100 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 21).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 3,271 | $256,980 | 0.46 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `AutoStrategy98`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`AutoStrategy98.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy98.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 340 | $69,620 | 0.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.

### `Strategy81Long`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy81Long.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

21 rows of the author's own result sheets and posts name this class (21 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 7 minute | 2024-01-01 to 2024-03-22 | $16,760 | 10.21 | -$1,820 | 38 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 124 |
| backtest | NQ | 7 minute | 2024-01-01 to 2024-03-22 | $16,760 | 10.21 | -$1,820 | 38 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 124 |
| backtest | NQ | 7 minute | 2024-01-01 to 2024-03-22 | $16,760 | 10.21 | -$1,820 | 38 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 124 |
| backtest | NQ | 26 minute | 2024-01-01 to 2024-03-22 | $14,200 | 5.11 | -$3,455 | 20 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 129 |
| backtest | NQ | 26 minute | 2024-01-01 to 2024-03-22 | $14,200 | 5.11 | -$3,455 | 20 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 129 |
| backtest | NQ | 26 minute | 2024-01-01 to 2024-03-22 | $14,200 | 5.11 | -$3,455 | 20 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 129 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 18).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 146 | -$44,595 | -0.36 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **State:** waiting for its set-up to be written.
