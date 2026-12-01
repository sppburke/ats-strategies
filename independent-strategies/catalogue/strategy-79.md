# Strategy 79: the author's open-source classes

Written 2026-12-01 03:08 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-79.md`](../../strategies/strategy-79.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 79 — Reversed | NQ | Incubator | live | 5 | 192 | 56.2 | 0.8 | -$15,795 | -$3,159 | -$18,875 |
| Strategy 79 | NQ | Core | armed | 50 | 2,271 | 35 | 0.85 | -$103,140 | -$2,063 | -$116,020 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 210, 255). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy79`

*Version:* the author's release.

Strategy79 tests the direction of a double stochastic of the closing-price MACD on each eligible bar. The author backtested it on a daily NQ chart and proposed using its long signals to choose days to run other systems.

- **Entry rule:** At the close of each primary bar after bar zero, both K series use the default line of MACD(Close, 12, 26, 9). If the current long K is strictly above its previous value, EnterLong submits a market entry. A separate condition then calls EnterShort at market if the current short K is flat or lower than its previous value. Parameterlong=12 and Parametershort=12 set the respective stochastic periods by default.
- **Exits:** An accepted opposite-side entry reverses the position. The source defaults enable the platform session-close exit with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The strategy submits no separate price stop, target or timed exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The strategy tests BarsInProgress != 0 and CurrentBars[0] < 1 before it evaluates the signals. BarsRequiredToTrade=0, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries in the source. No clock, weekday or P&L filter restricts entries.
- **Size:** Both market entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. The published Analyzer uses Strategy order quantity. The class defines no quantity setting of its own.
- **Documented set-up:** The January 2024 example used NQ 12-23 daily Last bars, January 24, 2023 through January 24, 2024, with the long and short stochastic periods both set to 14. The Analyzer used instrument trading hours, a 20-bar warm-up, Standard fill resolution, zero slippage, zero commission charged, and the session-close exit unchecked. A second example used a long period of 14 and a short period of 89 after testing both periods from 1 to 99 in steps of one. The 2026 forward-test rows give the market only, without bar size, session window or periods.
- **Needs:** The strategy calls NinjaTrader MACD and requests DoubleStochasticsinput for each side. Both calls use the same MACD input, so equal periods return the same cached indicator. On the MACD input, the indicator normalizes by rolling minima and maxima twice, applying a three-bar EMA at each stage. The strategy adds no secondary series and uses completed primary bars without an intrabar tick requirement.
- **Limits:** With unequal stochastic periods both conditions can hold on one bar, or neither can hold. The source tests the long condition first and lets NinjaTrader handle the resulting managed orders. The published Analyzer screenshot labels the strategy BigCyclesWeekly. The forward-test book identifies deployments by strategy number and gives no class-level settings.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs:25-59`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs:61-100`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs:104-116`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs:47-68`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs:72-103`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs:125-132`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs:161-164`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:2-5`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:95-99`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:109-123`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:131-137`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:170-176`, `data/ocr/5aae0edfd8ef4a087ac9e405bfd46bee94fca692629c4cc518a96dac7265c6e3.txt:3-21`, `data/ocr/5aae0edfd8ef4a087ac9e405bfd46bee94fca692629c4cc518a96dac7265c6e3.txt:21-43`, `data/ocr/0965b7a0331e8ca8a593a52e47407e032ec4fddb758b4796c8bda35ab163cc02.txt:3-3`, `data/ocr/7827573f4b27401da43c355e470bba65c864825dd54c6311288f1b214e29afbb.txt:3-16`, `data/ocr/7827573f4b27401da43c355e470bba65c864825dd54c6311288f1b214e29afbb.txt:18-23`, `strategies/strategy-79.md:30-50`, `forwardtest/members.md:1454-1455`.

**Files.** [`Strategy79.cs`](../../downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Day 1 | 2019-01-01 to 2026-11-13 | 274 | -$2,945 | -0.01 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Day bars); `Parameterlong=14`, `Parametershort=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`.
- **To know before running it:** Documented on Day bars. Day bars. Uses the author's indicator DoubleStochasticsinput.
- **Comparison with the author's class:** 10,994 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `BarsRequiredToTrade` 20, `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** search finished; the final comparison runs are queued.
