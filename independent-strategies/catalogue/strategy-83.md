# Strategy 83: the author's open-source classes

Written 2026-11-30 17:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-83.md`](../../strategies/strategy-83.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy83b`

*Version:* the author's release.

Strategy83b buys when two upward indicator crosses coincide inside a clock window. Two downward crosses can close the long at any time, and native session-close handling can also flatten the position.

- **Entry rule:** On the current primary bar close, MACD(Close, 12, 26, 9).Default must cross above its Avg and DoubleStochastics(Close, 10) must cross above RSS(Close, 10, 40, 5). Both CrossAbove calls use a one-bar lookback. The primary bar timestamp must be strictly after 00:00:00 and strictly before 22:00:00. EnterLong submits a market order with the default strategy quantity and an empty signal name.
- **Exits:** On any primary bar close, both MACD.Default crossing below MACD.Avg and Double Stochastics crossing below RSS must register with a one-bar lookback for ExitLong to submit a market exit. Both signal-name arguments are empty. The entry-window cutoff alone leaves an open position running. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 provide the session exit. The class places no stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and BarsRequiredToTrade=20. OnBarUpdate returns for any secondary series or when the primary current-bar index is below 1. The clock filter uses the platform bar time and applies only to entries.
- **Size:** Both EnterLong and ExitLong pass Convert.ToInt32(DefaultQuantity). The class defines no separate quantity setting. The Q1 2025 week-10 sheet lists position sizes of six for ES, two for YM and five for NQ.
- **Documented set-up:** The May 2024 release describes a January 1 to May 14, 2024 data-series optimization on ES, NQ, RTY and YM, followed by a May 15 forward-test launch. The Q3 2024 sheet lists ES on 73- and 87-minute bars, NQ on 79- and 82-minute bars, YM on 53-minute bars and RTY on 77- and 88-minute bars. The Q4 sheet lists ES 87, NQ 79 and 82, and YM 53 minutes. The March 20, 2025 post links the January 5 to March 19 forward-test sheet. It lists ES 87, YM 53 and NQ 82 minutes and leaves the parameters column blank. The code uses its strict midnight-to-22:00 platform-time entry window. The author described the forward-test server as running on Chicago time in April 2025.
- **Needs:** Uses the NinjaTrader MACD, DoubleStochastics and RSS indicators, all built from the primary close. The class adds no secondary series, custom indicator or tick-data subscription.
- **Limits:** The Q1 sheet specifies the instrument, position size and bar interval. It gives no separate window, trading-hours template or fill-resolution override for 83b. The entry and exit crosses are independent tests in code order. The 83b source description credits Strategy 7 for entry and Strategy 16 for exit. The May 16 download note calls that combination 83a, so the rules here follow the 83b source.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy-83b__1g5RjKjgDgNfnmR_My8ccVJq8S2zZIDP5/src/Strategies/Strategy83b.cs:25-67`, `downloads/gdrive/strategy-83b__1g5RjKjgDgNfnmR_My8ccVJq8S2zZIDP5/src/Strategies/Strategy83b.cs:70-95`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-7/index.md:71-75`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:2-4`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:78-98`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:122-126`, `strategies/strategy-83.md:30-32`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:13-19`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:49-52`, `content/the-mudder-report/2025-03-20-q1-2025-forward-test-results-are/index.md:2-4`, `content/the-mudder-report/2025-03-20-q1-2025-forward-test-results-are/index.md:36-37`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/03-q1-2025-forward-test.csv:1-2`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/03-q1-2025-forward-test.csv:15-17`, `content/the-mudder-report/2025-03-02-using-machine-learning-to-accelerate/comments.md:27-33`.

**Files.** [`Strategy83b.cs`](../../downloads/gdrive/strategy-83b__1g5RjKjgDgNfnmR_My8ccVJq8S2zZIDP5/src/Strategies/Strategy83b.cs).

**The author's published back-tests and sheets.**

88 rows of the author's own result sheets and posts name this class (88 forward test), in 7 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES |  | 2024-01-01 | $5,525 |  |  | 3 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test |  |  |  | $3,940 |  |  | 8 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ |  | 2024-01-01 | -$755 |  |  | 1 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf`; the same result in `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx`, sheet "Sheet1", row 303 |
| forward test | RTY |  | 2024-01-01 | -$830 |  |  | 4 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ | 82 minute | 2024-09-19 to 2024-12-19 | $40,410 | 7.30 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 52 |
| forward test | NQ | 82 minute | 2024-09-19 to 2024-12-19 | $40,410 | 7.30 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 52 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 17).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 52 | 2019-01-01 to 2026-11-13 | 187 | -$17,072 | -0.22 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 87-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssLength=5`, `EntryCrossLookback=1`, `ExitCrossLookback=1`, `EntryStartHour=0`, `EntryStartMinute=0`, `EntryStartSecond=0`, `EntryEndHour=22`, `EntryEndMinute=0`, `EntryEndSecond=0`.
- **To know before running it:** The Q1 2025 forward-test sheet lists six contracts on ES and five on NQ. The study uses one contract per entry. The author describes High, one-tick fills for historical backtests. The Q1 sheet records a simulated forward test. This study uses High, one-minute fills.
- **Comparison with the author's class:** 85 identical trades on NQ, 87-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
