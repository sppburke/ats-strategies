# Strategy 51: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-51.md`](../../strategies/strategy-51.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy51`

*Version:* the author's release.

Strategy51 enters long on the primary instrument when a bullish MACD cross on 60-minute RTY bars coincides with a lower RTY bid and a higher RTY MACD than the saved up-cross values. An upward MACD cross on the primary instrument triggers the exit, and cumulative realized strategy profit sets the order quantity.

- **Entry rule:** The strategy evaluates signals only on primary bar closes. GetCurrentBid(1) must be strictly below the saved RTY up-cross bid, and the RTY MACD must cross above its average with lookback 1. The current RTY MACD at [0] must be strictly above its saved up-cross value, which must be strictly below the saved down-cross MACD. EnterLong submits a market order on the primary instrument for the current order quantity. After the entry and exit checks, on an observed RTY up-cross or down-cross, the strategy saves that direction’s current RTY bid and MACD as rounded integers using Convert.ToInt32. Secondary-series updates do not run these checks or write these values.
- **Exits:** After the entry check on each primary bar close, an upward cross of the primary MACD above its average with lookback 1 submits ExitLong at market for the current order quantity. This rule does not place a resting stop or target. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and BarsRequiredToTrade=20. The signal logic also requires CurrentBars[0] >= 1 and CurrentBars[1] >= 3. The class only enters long and sets no clock or weekday restriction. Limitlong=-10 and Limitshort=10 are declared but never tested.
- **Size:** With the source defaults, the order quantity is one through and including Two_Contract_Minimum=1500 of cumulative realized strategy profit. It is two above that threshold through Three_Contract_Minimum=2000 inclusive, three above that through Four_Contract_Minimum=4000 inclusive, four above that through Five_Contract_Minimum=8000 inclusive and five above 8000. Each primary update recalculates the size before entry and exit checks, so a decline in profit can lower it.
- **Documented set-up:** The July 15, 2022 release reports tests from July 1, 2021 to July 1, 2022, first with one contract and then with up to five per instrument. The scaled portfolio chart shows 2-minute bars for ES and NQ. The release specifies Limitlong=0, Limitshort=0 and profit thresholds of 200, 300, 400 and 500. On August 8 the author gave NQ 15 minutes as a portfolio example. A September 19 report mentions a risk-parameter change without giving replacement values in the text. The December 2022 master sheet lists ES and NQ on 2-minute bars with the July thresholds and a 5 p.m. Eastern auto-close, or 4 p.m. Central. The accompanying instructions specify CME US Index Futures ETH. On July 22, 2023, the author linked the revised Q2 chart for July 1, 2022 to July 1, 2023. Its rows 48 through 51 show ES 53 minutes, HG 41, NQ 35 and YM 43, all with Limitlong=0, Limitshort=0 and tier thresholds of 1500, 2000, 4000 and 8000. The chart gives no intraday entry window.
- **Needs:** The bundled NinjaTrader MACD uses fast, slow and signal lengths of 12, 26 and 9 for both RTY closes and primary closes. The added series consists of 60-minute Last bars on RTY 03-23 and supplies the entry MACD and GetCurrentBid(1). The release reports a Standard backtest and says High fill resolution was skipped for this multi-instrument strategy. The December master sheet's header mentions a secondary one-tick series for the portfolio. The released class adds only the RTY minute series.
- **Limits:** The release article describes buying above the previous down-cross bid with the current MACD below the previous down-cross MACD. The source tests the current bid below the previous up-cross bid and the current MACD above the previous up-cross MACD. All five saved-cross fields start at 1. Until the corresponding cross has been observed, the entry comparisons read that initial value for the saved up-cross bid, up-cross MACD or down-cross MACD. The strategy writes the down-cross bid without reading it. PreviouscrossaboveMACDbid is initialized and has no subsequent use.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-51.md:18-31`, `content/strategy-descriptions/2022-07-15-automated-trading-strategy-51/index.md:2-5`, `content/strategy-descriptions/2022-07-15-automated-trading-strategy-51/index.md:68-88`, `content/strategy-descriptions/2022-07-15-automated-trading-strategy-51/index.md:94-98`, `content/strategy-descriptions/2022-07-15-automated-trading-strategy-51/index.md:130-165`, `content/strategy-descriptions/2022-07-15-automated-trading-strategy-51/index.md:185-197`, `content/the-mudder-report/2022-08-08-the-mudder-report-20/index.md:93-93`, `content/the-mudder-report/2022-09-19-the-mudder-report-20-91122-91622/index.md:126-130`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:103-104`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:111-113`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:128-132`, `content/newsletter/2023-07-22-stop-press-new-q2-backtest-results/index.md:65-77`, `downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Strategies/Strategy51.cs:25-39`, `downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Strategies/Strategy51.cs:43-86`, `downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Strategies/Strategy51.cs:89-129`, `downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Strategies/Strategy51.cs:131-169`, `downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Strategies/Strategy51.cs:172-208`, `downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Indicators/@MACD.cs:46-55`, `forwardtest/README.md:54-317`.

**Files.** [`Strategy51.cs`](../../downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Strategies/Strategy51.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy51__1WwFtrtqAirBQn99O5pLX3NCCN6UTUOwA/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

11 rows of the author's own result sheets and posts name this class (6 backtest, 5 optimization), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 35 minute | 2022-07-01 to 2023-07-01 | $85,015 | 2.55 | -$26,975 | 39 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 53 minute | 2022-07-01 to 2023-07-01 | $61,875 | 3.27 | -$19,125 | 28 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | YM | 43 minute | 2022-07-01 to 2023-07-01 | $49,740 | 3.95 | -$9,400 | 34 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | HG | 41 minute | 2022-07-01 to 2023-07-01 | $33,375 | 5.77 | -$3,687 | 29 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 2 minute | 2021-12-01 to 2022-12-01 | $87,115 | 2.01 | -$27,175 | 88 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:104` |
| backtest | ES | 2 minute | 2021-12-01 to 2022-12-01 | $73,000 | 2.55 | -$17,937 | 92 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:103` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 11).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| CL | Minute 11 | 2019-01-01 to 2026-11-13 | 433 | -$17,930 | -0.30 |  |

The class at its code defaults with one change: the contract month written into its code (`RTY 03-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 35-minute bars; `Limitlong=0`, `Limitshort=0`, `Two_Contract_Minimum=1500`, `Three_Contract_Minimum=2000`, `Four_Contract_Minimum=4000`, `Five_Contract_Minimum=8000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyFastPeriod=12`, `RtySlowPeriod=26`, `RtySignalPeriod=9`, `PrimaryFastPeriod=12`, `PrimarySlowPeriod=26`, `PrimarySignalPeriod=9`, `RtyCrossLookback=1`, `PrimaryExitCrossLookback=1`, `ContractsAboveTwoMinimum=2`, `ContractsAboveThreeMinimum=3`, `ContractsAboveFourMinimum=4`, `ContractsAboveFiveMinimum=5`.
- **To know before running it:** Adds another instrument: RTY 12-26. Sizes itself: cumulative realized strategy profit selects one through five contracts in parity. The study pins all four higher tiers to one.
- **Comparison with the author's class:** 339 identical trades on NQ, 35-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
