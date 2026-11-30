# Strategy 95: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-95.md`](../../strategies/strategy-95.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 95 | NQ | Incubator | live | 49 | 27 | 59.3 | 1.26 | $19,330 | $394 | -$32,555 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 32). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy95`

*Version:* the author's release.

Strategy95 uses MACD crosses to select a position and the current MACD histogram to decide how to act on the cross. Below the threshold it can reverse the signal, reduce the order size, or sit out while retaining the position.

- **Entry rule:** Calculate=Calculate.OnBarClose. Starting at zero-based bar index 26, the strategy reads the current MACD(12, 26, 9) line and its signal line, subtracts the latter from the former and tests for crosses with CrossAbove and CrossBelow over one bar. When that difference is at or above RegimeThreshold, an upward cross selects long and a downward cross selects short. Strictly below the threshold, UnfavorableAction=0 sends long on a downward cross and short on an upward cross. Action 1 uses the ordinary cross directions with reduced quantity, and action 2 submits no orders. If the selected side differs from the current position, the strategy submits a managed market entry on the bar-close update, after first sending a market exit when holding the opposite side.
- **Exits:** A qualifying opposite-side signal submits ExitShort before EnterLong or ExitLong before EnterShort. A regime change on its own sends no exit, and sit-out mode leaves an open position alone. There is no price stop, target or strategy-defined timed exit. The class sets ExitOnSessionCloseSeconds=30. Whether the native session-close exit runs depends on the inherited IsExitOnSessionCloseStrategy setting.
- **Filters and limits:** The strategy skips updates while CurrentBar < 26. Its defaults are RegimeThreshold=0.0 and UnfavorableAction=0. The histogram comparison uses the current signed difference, including equality as favorable. EntriesPerDirection=1 and the same-side checks prevent another entry into the held side. There is no custom clock, weekday or P&L filter.
- **Size:** Quantity=1 supplies each ordinary or flipped entry. With action 1 and ReducedPositionSize=0.5, the strategy rounds Quantity times ReducedPositionSize with Math.Round, converts to an integer and takes the larger of that value and one. At the default quantity the reduced order is still one contract.
- **Documented set-up:** The March 27, 2025 post, updated April 12, describes testing 1–90 minute bars. Its two NQ 06-25 rows at 36 minutes use RegimeThreshold values of 4 and 5. The three-minute ES 06-25 row uses a threshold of 3. All three rows use action 2 (sit out), a reduced-size fraction of 0.1 and one contract. The release does not state a session window. The September 2026 NQ deployment page gives the market and inception date. The source does not say which bars, session window or parameters that deployment used.
- **Needs:** The archive includes the NinjaTrader MACD indicator. It computes the difference between fast and slow exponential averages and smooths that difference for the signal line. Strategy95 uses only the primary bar series and evaluates it on bar close. It adds no secondary series and does not request intrabar ticks.
- **Limits:** The release describes offline cluster analysis. The running class identifies the regime solely from the MACD histogram. With the published positive threshold and sit-out mode, a fresh downward cross has a negative histogram and therefore cannot trigger the ordinary long exit or short entry on that bar.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-95.md:18-31`, `content/strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md:2-5`, `content/strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md:64-68`, `content/strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md:143-150`, `content/strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md:177-200`, `data/ocr/e4a1951c3722695e28b11caad29c47a8cd57ff66d3b1f92d5aeca2eee454094b.txt:7-7`, `data/ocr/e4a1951c3722695e28b11caad29c47a8cd57ff66d3b1f92d5aeca2eee454094b.txt:13-16`, `forwardtest/strategy/strategy-95.md:6-14`, `forwardtest/strategy/strategy-95.md:20-22`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:13-37`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:39-60`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:62-92`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:93-110`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:111-136`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Indicators/@MACD.cs:27-36`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Indicators/@MACD.cs:45-73`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Indicators/@MACD.cs:77-101`.

**Files.** [`Strategy95.cs`](../../downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs), [`@MACD.cs`](../../downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 36 | 2019-01-01 to 2026-11-13 | 1,999 | $178,890 | 0.32 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 36-minute bars; `RegimeThreshold=4`, `UnfavorableAction=2`, `ReducedPositionSize=0.1`, `Quantity=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `WarmupBars=26`, `CrossLookbackBars=1`.
- **To know before running it:** Sizes itself: reduced mode rounds Quantity times ReducedPositionSize and floors the result at one contract. Pinning Quantity to 1 keeps every entry at one.
- **Comparison with the author's class:** 287 identical trades on NQ, 36-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
