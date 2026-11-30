# Strategy 99: the author's open-source classes

Written 2026-11-30 17:01 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-99.md`](../../strategies/strategy-99.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 99 | NQ | Incubator | armed | 95 | 27 | 55.6 | 1.49 | $4,560 | $48 | -$5,005 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 69). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `AutoStrategy99_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

This long-only strategy buys when current-bar average true range compares below a fixed point threshold during permitted sessions and weekdays. A parabolic stop trails the position, and the window-end setting can close it.

- **Entry rule:** At OnBarUpdate after the primary series reaches BarsRequiredToTrade, test ATR(14)[0].ApproxCompare(12.00000000004) < 0. The current primary bar must fall on Monday, Tuesday, Thursday, Friday or Saturday, pass the trading window and have Direction other than Short. Every qualifying bar calls EnterLong(Quantity, "") with a market order. The class has no crossover requirement or explicit flat-position check. Calculate follows the inherited platform setting.
- **Exits:** State.Configure installs SetParabolicStop(CalculationMode.Percent, 0.0025), a trailing stop-market order with a 0.25% setting. With the time filter active and FlattenAtWindowEnd=true, every outside-window update after the bars gate calls ExitLong() for a long or ExitShort() for a short if still positioned, then returns. FlattenAtWindowEnd=false skips that market exit. The source header also identifies session-close handling. The class leaves the native session-close settings inherited. It sets no profit target.
- **Filters and limits:** EnableTimeFilter=true, StartTime=113000 and EndTime=150000 use the platform clock in US Central. The start is inclusive and the end exclusive. If the end precedes the start the window wraps midnight. Equal endpoints give an empty window while enabled. EnableTimeFilter=false bypasses both the window entry gate and its flatten path. Direction=TradeDir.Long by default. Both also permits long entries, and Short suppresses all entries. CurrentBars[0] must be at least BarsRequiredToTrade.
- **Size:** The source defaults to Quantity=1. Each market entry passes the current value of Quantity, whose minimum is one.
- **Documented set-up:** The July 2026 Q3/Q4 table specifies NQ, 1,400-tick bars, long-only, 11:30–15:00 US Central. The source uses those hours and defaults to EnableTimeFilter=true, StartTime=113000, EndTime=150000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Long. The August 16 deployment report confirms the 1,400-tick bars. On September 6 the author announced a change from one to three contracts for Strategy 99. On September 13 he reported that the sizing changes had gone live.
- **Needs:** Uses the built-in ATR, the NinjaTrader floating-point ApproxCompare extension and the managed parabolic stop. ATR(14) is also displayed on the chart. The class adds no instrument or secondary series. Building the published 1,400-tick primary bars requires historical tick data.
- **Limits:** The weekday comes from the current primary bar timestamp. With the time filter enabled, the first eligible update outside the window can submit an exit after the clock has passed EndTime. The NQ instrument check emits a warning and continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-91`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:113-115`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-8`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:68-69`, `forwardtest/strategy/strategy-99.md:20-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:1-9`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:14-19`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:22-30`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:32-60`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:61-76`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:78-101`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:103-127`, `content/strategy-descriptions/2026-08-16-wave-4-4-weeks-in-the-intermittent/index.md:75-75`, `content/strategy-descriptions/2026-09-06-wave-4-7-weeks-into-a-24-week-test/index.md:96-102`, `content/strategy-descriptions/2026-09-13-wave-4-8-weeks-into-a-24-week-test/index.md:137-141`, `data/ocr/2b8f04aca3af2c6e782614478bb48f0d344bb58cd8c19892f7c4eac921930454.txt:9-9`.

**Files.** [`AutoStrategy99_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 1400 tick | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1400 | 2026-08-13 to 2026-11-13 | 23 | $5,920 | 3.16 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); `EnableTimeFilter=true`, `StartTime=113000`, `EndTime=150000`, `FlattenAtWindowEnd=true`, `Quantity=3`, `Direction=Long`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `AtrPeriod=14`, `AtrThresholdPoints=12.00000000004`, `ParabolicStopFraction=0.0025`.
- **To know before running it:** Documented on Tick bars. Needs tick data: reproducing the documented NQ 1,400-tick deployment requires tick history. The study uses minute bars. The class prints an intended-instrument warning on ES, MNQ and MES and continues trading. Keep all digits of AtrThresholdPoints=12.00000000004 when reproducing the default manually. The deployment formatter preserves them.
- **Comparison with the author's class:** 67 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
