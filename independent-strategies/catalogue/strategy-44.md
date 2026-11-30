# Strategy 44: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-44.md`](../../strategies/strategy-44.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 44 | NQ | Qualified | armed | 112 | 40 | 40 | 0.66 | -$25,880 | -$231 | -$36,275 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 226). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy44_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 44 records the secondary-series bid and MACD line when the line crosses its signal average. During its Central morning window, it uses those stored levels to qualify market entries in either direction.

- **Entry rule:** At a primary bar close, the strategy tests one-bar crosses of MACD(Closes[1], 12, 26, 9) against its signal average. Before any window or entry checks, an upward cross overwrites the up-cross bid and MACD records with Convert.ToInt32(GetCurrentBid(1)) and Convert.ToInt32(MACD1.Default[0]). A downward cross likewise overwrites the down-cross records. For every branch the current signal average must be strictly above MACDbottom and strictly below MACDtop. The price compared with each recorded bid is the unrounded secondary bid plus Limitlong times TickSize. An allowed upward cross submits a market buy under any of four conditions. Against the down-cross record, adjusted bid must be higher and current MACD lower, or adjusted bid lower and MACD higher. Against the up-cross record, adjusted bid must be lower and MACD higher, or adjusted bid at least as high and MACD lower. An allowed downward cross submits a market sell-short when adjusted bid is strictly above the up-cross bid and current MACD is either strictly below or strictly above the up-cross MACD. The six entry tests are independent.
- **Exits:** SetStopLoss attaches a stop-market order with SL=1000 ticks and simulated mode false. SetProfitTarget attaches a limit order with TP=1000 ticks. Both use an empty entry signal name and StopTargetHandling=StopTargetHandling.PerEntryExecution. An opposite market entry can reverse the position. With FlattenAtWindowEnd=true, an eligible outside-window primary bar close requests a market exit if a position is open. Native session-close exits are enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** EnableTimeFilter=true, StartTime=53000 and EndTime=91500 use the primary bar timestamp and a start-inclusive, end-exclusive Central window. A start later than the end wraps midnight. Disabling the time filter also bypasses window flattening. Direction=TradeDir.Both permits both sides. MACDbottom=-20 and MACDtop=20 exclude both endpoints. Limitlong=-10 supplies the bid offset on both sides. The strategy runs on Calculate.OnBarClose and returns unless BarsInProgress is zero, CurrentBars[0] is at least 1 and CurrentBars[1] is at least 3. BarsRequiredToTrade=20.
- **Size:** All entry calls submit Quantity=1 by default. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply across all entry branches.
- **Documented set-up:** The March 2022 release described Strategy 44 on one NQ contract. The July 2026 Q3/Q4 roster specifies NQ, 16-minute primary bars, both directions and 05:30–09:15 US Central. The Enhanced source adds the 30-minute secondary series, uses the published window by default and selects OrderFillResolution=OrderFillResolution.Standard and Slippage=0.
- **Needs:** NinjaTrader MACD reads the closes of a second 30-minute series on the primary instrument. Bid observations come from GetCurrentBid(1). The class adds no tick series and calls no custom indicator.
- **Limits:** Before a cross in a given direction has been recorded, the stored bid and MACD for that direction both equal 1. The up-cross entry comparisons against up-cross records use values already overwritten on the same callback. Convert.ToInt32 rounds the stored bids and MACD values, while the current comparisons use unrounded data. The source sets Limitshort=10 but reads Limitlong in both short branches. On a primary instrument other than NQ the source prints a warning and continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md:2-4`, `content/strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md:74-85`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:116-122`, `strategies/strategy-44.md:28-31`, `strategies/strategy-44.md:50-53`, `strategies/strategy-44.md:69-75`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:16-16`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:13-27`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:35-39`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:45-85`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:87-110`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:112-146`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:148-191`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:193-213`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:216-264`.

**Files.** [`Strategy44_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 16 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 16 | 2019-01-01 to 2026-11-13 | 480 | -$14,940 | -0.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 16-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`, `EnableTimeFilter=true`, `StartTime=53000`, `EndTime=91500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). The source prints a warning on instruments other than NQ and continues trading.
- **Comparison with the author's class:** 480 identical trades on NQ, 16-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
