# Strategy 82: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-82.md`](../../strategies/strategy-82.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 82 Short | NQ | Incubator | armed | 111 | 29 | 58.6 | 0.99 | -$350 | -$3 | -$27,510 |
| Strategy 82 Long | NQ | Incubator | live | 109 | 16 | 43.8 | 0.17 | -$18,900 | -$173 | -$18,900 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 122, 217). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy82`

*Version:* the author's release.

God's Touch trades crossings of zero by the slope of a linear regression on closing prices. It submits long and short entries during an afternoon and evening window and requests a parabolic trailing stop.

- **Entry rule:** Calculate=Calculate.OnBarClose. On a primary bar close, CrossAbove(LinRegSlope(Close, 14), 0, 1) triggers EnterLong and CrossBelow of the same series and level with the same one-bar lookback triggers EnterShort, subject to the time and weekday filters. Both are managed market entries with an empty signal name. The code does not require a flat position before submitting.
- **Exits:** During State.DataLoaded SetParabolicStop configures a managed trailing stop-market order for all entry signals. The call uses CalculationMode.Percent with FloorValue=100, isSimulatedStop=false, initial acceleration V1=0.02, maximum acceleration V2=0.2 and acceleration step V3=0.02. StopTargetHandling=StopTargetHandling.PerEntryExecution. An opposing entry can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no explicit profit target or exit when the entry window closes.
- **Filters and limits:** The strategy ignores secondary updates and returns while CurrentBars[0] < 1. BarsRequiredToTrade=1. The timestamp of the current primary bar must be strictly later than 14:02:00 and strictly earlier than 23:02:00. The code excludes Sunday, Monday and Tuesday. The author describes Wednesday through Friday trading, although the code also admits any available Saturday bar inside the window.
- **Size:** Each entry submits Convert.ToInt32(DefaultQuantity) contracts. EntriesPerDirection=5 and EntryHandling=EntryHandling.AllEntries are the code defaults. The published Analyzer panel uses eight entries per direction. There is no position-size calculation in the entry rule.
- **Documented set-up:** The May 2, 2024 release shows Last-price minute bars, instrument trading hours, break at end of day enabled, Standard historical fills, Slippage=0, commission disabled and EntriesPerDirection=8 for April 28, 2023 through April 28, 2024. Its NQ 06-24 row uses 67-minute bars, V1=0.8, V2=2.24, V3=0.58 and FloorValue=58. Its ES 06-24 row uses 59-minute bars, V1=0.22, V2=1.9, V3=1.8 and FloorValue=15. The release gives no timezone for its fixed 14:02–23:02 window. The author reported using an Eastern backtest clock in 2022. If that convention applied in 2024, the equivalent window was 13:02–22:02 Central. The June 2025 one-contract NQ chart identifies a six-minute TPv1 variant. The author does not identify it as the released Strategy82 class. The 2026 catalogue gives no updated bar period or stop parameters for its two NQ deployments.
- **Needs:** The strategy uses NinjaTrader's LinRegSlope on primary closes. The download includes the platform LinRegSlope and SUM sources. It adds no secondary data series and makes all signal decisions on bar close.
- **Limits:** The code passes FloorValue directly to CalculationMode.Percent. It contains no conversion from percentage points and no fallback protective order. On a Central platform, the reference still compares the local clock to 14:02 and 23:02. The source has no long-only or short-only switch to recreate the later direction-specific deployments.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-82.md:19-34`, `strategies/strategy-82.md:36-43`, `content/strategy-descriptions/2024-05-02-automated-trading-strategy-82-gods/index.md:2-5`, `content/strategy-descriptions/2024-05-02-automated-trading-strategy-82-gods/index.md:105-112`, `content/strategy-descriptions/2024-05-02-automated-trading-strategy-82-gods/index.md:124-140`, `data/ocr/2179658d1efe0bc66d522d4fb0961812521de7e0d3584a1fc8ad1d8a8db6e799.txt:5-8`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`, `content/ats-research/2025-06-08-using-ai-to-develop-prop-firm-strategies-86f/index.md:128-139`, `data/ocr/97fd1fd3d9bfb12db61de92908d9bbbb25cdb06eeb0dedc074e4999d3ec6dbac.txt:1-1`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs:25-70`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs:73-103`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs:105-129`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs:1473-1481`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Indicators/@LinRegSlope.cs:50-94`.

**Files.** [`Strategy82.cs`](../../downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs), [`@LinRegSlope.cs`](../../downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Indicators/@LinRegSlope.cs), [`@SUM.cs`](../../downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Indicators/@SUM.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| 6B | Minute 58 | 2019-01-01 to 2026-11-13 | 491 | -$9,836 | -0.44 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 67-minute bars; `V1=0.8`, `V2=2.24`, `V3=0.58`, `FloorValue=58.0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `SlopePeriod=14`, `SlopeThreshold=0`, `CrossLookbackBars=1`, `EntryStartHour=14`, `EntryStartMinute=2`, `EntryStartSecond=0`, `EntryEndHour=23`, `EntryEndMinute=2`, `EntryEndSecond=0`.
- **To know before running it:** Study set-up differs from the comparison set-up: the study uses the Eastern backtest window converted to 13:02–22:02 Central. The boxed comparison uses its hard-coded 14:02–23:02 on the Central platform. Both bounds are strict. A prior code-default run on 6B reported that the calculated parabolic stop price was at or below zero and that no trail stop was placed. Check the Analyzer log for stop placement.
- **Comparison with the author's class:** 322 identical trades on NQ, 67-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `EntriesPerDirection` 8 in the Analyzer).
- **State:** identical to the author's class at the reference set-up; the search is running.
