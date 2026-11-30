# Strategy 103: the author's open-source classes

Written 2026-11-29 23:29 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-103.md`](../../strategies/strategy-103.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 103 | NQ | Qualified | armed | 50 | 74 | 54.1 | 1.21 | $5,060 | $101 | -$8,090 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 65). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy103TheDog`

*Version:* the author's release.

The Dog places limit orders along one side of the Bollinger Bands when a new bar starts and the strategy is flat. It seeks an exit at the moving middle band and manages an optional ATR stop for the combined position.

- **Entry rule:** On the first tick of a primary bar while flat, the strategy reads Close[0], the current Bollinger middle, upper and lower bands, and StdDev[0]. It tests Close[0] <= middle for longs and Close[0] >= middle for shorts. The long branch runs first and the short is an else-if, so equality submits buys only. The first buy limit is the lower band minus EntryOffsetTicks ticks. The first sell-short limit is the upper band plus that offset. ScaleLevels >= 1 adds a limit one ScaleStepDevs times the current standard deviation farther from the band. ScaleLevels >= 2 adds another at twice that distance. Each buy price has a one-tick floor. Each order is submitted on the primary series with its live-until-cancelled flag set to false.
- **Exits:** When flat or when position quantity is zero or less, the strategy cancels tracked active exits and clears the order references and cached prices. Otherwise, given a valid current Bollinger middle, its full-position limit target is the middle minus TpOffsetTicks ticks for a long or plus that offset for a short. Its stop price is Position.AveragePrice minus StopAtrMult times ATR[0] for a long or plus that distance for a short. Both prices round to the instrument tick. A change in side or quantity on a primary update, the first tick of a bar, or a move of at least two ticks in either price since the last refresh permits an update. A missing target is submitted as a limit order. With UseStopLoss=true a missing stop is submitted as a stop-market order. Both cover Position.Quantity on the primary series and stay live until cancelled. An existing exit is amended when its order price or quantity differs from the required price or quantity.
- **Filters and limits:** The primary bar index must reach the maximum of BarsRequiredToTrade=50, BbPeriod and AtrPeriod. Undefined Bollinger values suppress entries. An undefined or nonpositive standard deviation falls back to one tick. EntriesPerDirection=10 and EntryHandling=EntryHandling.AllEntries apply. The class has no clock, weekday or trend filter.
- **Size:** DefaultQuantity=1 sets the base. The first limit uses the base. The second uses the rounded product of the base and ScaleQtyMult, and the third uses the rounded product of the base and the square of ScaleQtyMult. Each order has a one-contract floor. ScaleLevels=2 and ScaleQtyMult=2.0 give quantities of one, two and four, for seven contracts if all three fill. The stop and target each cover Position.Quantity.
- **Documented set-up:** The September 2025 release reports one-minute training and demonstrates micro gold (MGC) and micro copper (MHG) on bars described as five minutes or higher. The post gives no exact interval for either instrument and no clock window. It describes the three-level ladder, twofold size increases and a stop 1.5 ATR from the average entry. Source defaults are BbPeriod=20, BbStdDev=2.0, AtrPeriod=14, StopAtrMult=1.5, EntryOffsetTicks=0, ScaleLevels=2, ScaleStepDevs=0.5, ScaleQtyMult=2.0, UseStopLoss=true, TpOffsetTicks=0, UseAuxTickSeries=false and VerboseLogs=false. The release also suggests a conservative profile with zero adds and four-tick entry and target offsets, and a moderate profile with one add and two-tick offsets. Both suggestions leave auxiliary ticks and logging off. The source does not say which profile was used for the demonstration.
- **Needs:** NinjaTrader Bollinger and StdDev use Close and BbPeriod, and ATR uses AtrPeriod. The strategy reads the instrument tick size. Calculate=Calculate.OnEachTick makes the intrabar update sequence relevant. Enabling UseAuxTickSeries adds a one-tick series for the primary instrument and calls exit maintenance on auxiliary updates after warm-up. No custom indicator file is required.
- **Limits:** The author reports database crashes during development and cautions that high-speed market replay and volatile live periods can stress order handling. The code reads the current middle band and ATR for open positions, so both exit prices can move during a bar. It evaluates movement of the calculated stop in the refresh test even when the stop order is disabled.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-103.md:24-29`, `strategies/strategy-103.md:38-46`, `content/newsletter/2025-09-27-automated-trading-strategy-103-the/index.md:2-5`, `content/newsletter/2025-09-27-automated-trading-strategy-103-the/index.md:51-59`, `content/newsletter/2025-09-27-automated-trading-strategy-103-the/index.md:69-75`, `content/newsletter/2025-09-27-automated-trading-strategy-103-the/index.md:97-112`, `content/newsletter/2025-09-27-automated-trading-strategy-103-the/index.md:126-140`, `data/ocr/cdbc65d120541ff21aa7e6341a1c631fcf7472fc98bc1915c1b461bceb613038.txt:1-18`, `content/ats-research/2026-04-02-where-we-have-been-and-where-we-are/index.md:39-39`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:20-55`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:79-105`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:124-138`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:143-167`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:172-188`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:190-225`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:232-257`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:259-284`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:287-305`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs:308-315`.

**Files.** [`Strategy103TheDog.cs`](../../downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Strategy103TheDog.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Minute 5 | 2019-01-01 to 2026-11-13 | 102,262 | -$9,463,965 | -5.37 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MGC 30-minute bars; `BbPeriod=20`, `BbStdDev=2.0`, `AtrPeriod=14`, `StopAtrMult=1.5`, `EntryOffsetTicks=0`, `ScaleLevels=2`, `ScaleStepDevs=0.5`, `ScaleQtyMult=2.0`, `UseStopLoss=true`, `TpOffsetTicks=0`, `UseAuxTickSeries=false`, `VerboseLogs=false`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ExitRepriceTicks=2`.
- **To know before running it:** The author's recipe is for MGC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Needs tick data: Calculate.OnEachTick maintains price-sensitive exits intrabar and the optional auxiliary series uses one-tick bars. Sizes itself: at one base contract the first limit is one, the second is two and the third is four. ScaleQtyMult=2.0 preserves the published ladder. The added data series follows the market on the chart (the author's code fixes one contract) (as authored, only when UseAuxTickSeries is true).
- **Comparison with the author's class:** 19,882 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
