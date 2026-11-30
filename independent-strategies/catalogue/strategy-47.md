# Strategy 47: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-47.md`](../../strategies/strategy-47.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 47 A | CL | Qualified | armed | 113 | 37 | 94.6 | 999 | $3,470 | $31 | $0 |
| Strategy 47 B Event Gate | RTY | Observe | armed | 5 | 2 | 50 | 10 | $45 | $9 | -$5 |
| Strategy 47 B | RTY | Incubator | armed | 104 | 14 | 71.4 | 0.55 | -$450 | -$4 | -$700 |
| Strategy 47 C | NQ | Observe | armed | 114 | 5 | 40 | 0.15 | -$5,100 | -$45 | -$5,100 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 74, 109, 123, 174). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy47_C_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment C.

Strategy 47 C looks for a pullback while two earlier bars show the same moving-average trend. It trades long and short through the session, using a protective stop and a market exit on a favorable close.

- **Entry rule:** Evaluate at each primary bar close. Brackets give bars ago, with [0] the current bar. VWMA1=VWMA(Close,180), EMA1=EMA(Close,180), EMA2=EMA(Close,360), VWMA2=VWMA(Close,14), SMA1 and SMA2 both equal SMA(Close,90), and VWMA3=VWMA(Close,90). For a short, require VWMA1 < EMA1 < EMA2 at both [2] and [5], High[0] > VWMA1[0], Close[1] < VWMA1[0], Close[1] < Close[0], Close[1] < VWMA2[0], High[2] < VWMA1[1], Close[1] < SMA1[0], SMA2[0] < VWMA1[0], and Direction other than Long. Submit an EnterShort market order for Quantity. For a long, require VWMA1 > EMA1 > EMA2 at both [2] and [5], Low[0] < VWMA1[0], Close[1] > VWMA1[0], Close[1] > Close[0], Close[1] > VWMA2[0], Low[2] > VWMA1[1], Close[1] > SMA1[0], SMA2[0] > VWMA3[0], EMA1[1] < EMA1[0], and Direction other than Short. Submit an EnterLong market order for Quantity. Neither entry checks the held side before submission.
- **Exits:** SetStopLoss uses CalculationMode.Ticks for all entry signals, with SL=400 and a non-simulated stop. On a bar close, ExitShort requests Quantity at market if Close[0] < Position.AveragePrice, and ExitLong requests Quantity at market if Close[0] > Position.AveragePrice. Equality triggers neither profit exit. The method checks short entry, short exit, long entry and long exit in that order as independent conditions. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native close-of-session exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The method returns unless BarsInProgress equals zero and CurrentBars[0] is at least 5. BarsRequiredToTrade=20 is the platform trading minimum. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit same-direction entries. Direction=TradeDir.Both allows both sides, with Long and Short available. There is no intraday time gate. Applying the strategy off NQ prints a warning without blocking entry.
- **Size:** Quantity=1 supplies both market entry sizes and the integer quantity passed to each market exit. The parameter accepts whole numbers of at least one.
- **Documented set-up:** The April 2022 release used 36-range bars for the original Strategy 47. The July 2026 Wave 4 C build specifies NQ on 16-minute bars, all session, with the platform clock on US Central. The Tactical row lists long and short. The source does not name a trading-hours template. Source defaults are SL=400 ticks, Quantity=1 and Direction=TradeDir.Both.
- **Needs:** The strategy uses NinjaTrader VWMA, EMA and SMA on the close series of the primary chart. VWMA uses bar volume. The source adds no secondary series or tick-data input and evaluates on bar close.
- **Limits:** All-session governs eligibility for entry within the instrument’s trading session. The native session-close exit still applies. The favorable-close checks submit market exits, so their comparison with average entry price does not specify the eventual fill price.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:2-5`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:98-106`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:171-173`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:47-55`, `strategies/strategy-47.md:37-37`, `strategies/strategy-47.md:62-62`, `strategies/strategy-47.md:75-84`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:66-66`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:71-73`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:14-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:26-34`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:36-65`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:66-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:95-126`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:128-150`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:153-166`, `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Indicators/@VWMA.cs:31-34`.

**Files.** [`Strategy47_C_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 16 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 16 | 2019-01-01 to 2026-11-13 | 114 | $6,740 | 0.27 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 16-minute bars; `SL=400`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `SmaPeriod=90`, `AlignmentVwmaPeriod=90`, `NearAlignmentBarsAgo=2`, `FarAlignmentBarsAgo=5`, `PullbackCloseBarsAgo=1`, `PriorExtremeBarsAgo=2`, `ExtremeVwmaBarsAgo=1`, `EmaSlopeBarsAgo=1`.
- **To know before running it:** The source prints a warning on instruments other than NQ and continues trading.
- **Comparison with the author's class:** 114 identical trades on NQ, 16-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy47_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

During an early-morning Central window, Strategy 47 A sells a bounce into a bearish moving-average alignment or buys a dip into a bullish alignment. It submits an exit on a favorable bar close and uses a fixed tick stop.

- **Entry rule:** On each eligible primary bar close, the short requires VWMA(180) below EMA(180) below EMA(360) both two and five bars ago. The current high must exceed the current VWMA(180). The prior close must be below the current VWMA(180), close, VWMA(14) and SMA(90). The high two bars ago must be below the VWMA(180) one bar ago, and the current SMA(90) must be below the current VWMA(180). If shorts are allowed, the strategy submits a market sell-short order. The long requires VWMA(180) above EMA(180) above EMA(360) both two and five bars ago. The current low must be below the current VWMA(180). The prior close must exceed the current VWMA(180), close, VWMA(14) and SMA(90). The low two bars ago must exceed the VWMA(180) one bar ago. The current SMA(90) must exceed the current VWMA(90), and the current EMA(180) must exceed its prior value. If longs are allowed, the strategy submits a market buy order.
- **Exits:** The strategy sets a managed, non-simulated stop loss at SL=100 ticks. Inside the window it submits a market buy-to-cover when the current close is strictly below Position.AveragePrice and a market sell exit when the close is strictly above it. Equality triggers neither profit exit. It checks the short entry, short exit, long entry and long exit in that order. Outside the window, FlattenAtWindowEnd=true submits a market exit for the held side at the first eligible outside-window close and repeats on subsequent closes if still holding. The native session-close exit is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The strategy skips nonprimary updates and primary bar indices below five. EnableTimeFilter=true restricts signal processing to StartTime=50000 inclusive through EndTime=64500 exclusive on the Central platform clock. A start later than the end wraps through midnight. Equal times produce an empty window. Direction=TradeDir.Both permits both sides. Long and Short each limit entries to the named side.
- **Size:** Quantity=1 supplies the fixed contract count for entries and explicit exits. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries are the source defaults.
- **Documented set-up:** The original 2022 Strategy 47 post describes 36-range bars. For the July 2026 Q3/Q4 deployment, Strategy 47 A uses CL 3-minute bars with long and short entries from 05:00 inclusive to 06:45 exclusive, US Central. The package header identifies SL=100 ticks for this deployment and 400 ticks as the earlier base-code default. The package sets Quantity=1 and FlattenAtWindowEnd=true.
- **Needs:** The strategy applies NinjaTrader VWMA, EMA and SMA to primary-series closes. It adds no secondary series and contains no tick-by-tick callback.
- **Limits:** Applying it to another primary instrument prints a CL warning and continues. With the time filter enabled and window flattening disabled, the bar-close profit exits are skipped outside the window. The protective stop and native session-close handling are configured independently. An exit decision uses the bar close, while the order itself is a market order.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:2-5`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:22-24`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:100-106`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:2-5`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:117-120`, `strategies/strategy-47.md:36-38`, `strategies/strategy-47.md:60-60`, `forwardtest/strategy/strategy-47-a.md:2-9`, `forwardtest/strategy/strategy-47-a.md:20-22`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:30-30`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:12-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:26-34`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:36-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:70-96`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:98-124`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:126-148`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:150-173`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:175-204`.

**Files.** [`Strategy47_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | CL | 3 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| CL | Minute 3 | 2019-01-01 to 2026-11-13 | 118 | -$2,040 | -0.32 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): CL 3-minute bars; `SL=100`, `EnableTimeFilter=true`, `StartTime=50000`, `EndTime=64500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `PriceFilterSmaPeriod=90`, `AlignmentSmaPeriod=90`, `AlignmentVwmaPeriod=90`, `RecentAlignmentBarsAgo=2`, `OlderAlignmentBarsAgo=5`, `PriorCloseBarsAgo=1`, `PullbackExtremeBarsAgo=2`, `PullbackVwmaBarsAgo=1`, `EmaSlopeBarsAgo=1`.
- **To know before running it:** The author's recipe is for CL; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The source logs its intended CL instrument when applied to other markets and continues processing.
- **Comparison with the author's class:** 144 identical trades on NQ, 3-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy47`

*Version:* the author's release.

Strategy47 trades a pullback through a 180-bar volume-weighted moving average after three averages have aligned at two earlier points. It enters with a market order and can exit on a favorable closing price, a tick stop or the session close.

- **Entry rule:** All moving averages use Close. For a short, VWMA(180) < EMA(180) < EMA(360) both two and five bars ago. The current high must exceed the current VWMA(180), and the previous close must be below the current VWMA(180), close, VWMA(14) and SMA(90). The high two bars ago must be below VWMA(180) one bar ago, and the current SMA(90) must be below the current VWMA(180). For a long, VWMA(180) > EMA(180) > EMA(360) both two and five bars ago. The current low must be below the current VWMA(180), and the previous close must be above the current VWMA(180), close, VWMA(14) and SMA(90). The low two bars ago must exceed VWMA(180) one bar ago. The current SMA(90) must exceed the current VWMA(90), and the current EMA(180) must exceed its value one bar ago. Qualifying primary-bar closes submit EnterShort or EnterLong market orders.
- **Exits:** At each primary-bar close, the strategy submits ExitShort when Close[0] < Position.AveragePrice and ExitLong when Close[0] > Position.AveragePrice. Both are market exit calls. The code checks short entry, short exit, long entry and long exit in that order. SetStopLoss applies a non-simulated stop measured in ticks, with SL=400 by default. Native session-close handling is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. OnBarUpdate also returns when BarsInProgress differs from zero or the primary bar index is below five. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class has no intraday-window, weekday or cumulative-profit filter.
- **Size:** Each entry and explicit market exit passes Convert.ToInt32(DefaultQuantity). The strategy leaves quantity to the platform and has no position-sizing setting of its own.
- **Documented set-up:** The April 2022 release specified 36-range bars, an unlimited stop and exit on session close. The September 2022 master list records ES on nine-minute and HG on 12-minute bars with a 40,000,000-tick stop. A December 2022 equity-futures sheet lists 13-minute EMD and six-minute MYM with a 100,000-tick stop and a study-wide 4 p.m. Central autoclose (5 p.m. Eastern). The August 2, 2023 update listed NQ on three-minute bars with two contracts. The Q2 incubator sheet linked March 2, 2025 also records YM on 14-minute bars, ZB on nine-minute bars, and 6B on one-, seven- and 16-minute bars, all with a 100-tick stop. On March 30, 2025, the author proposed increasing the three-minute CL deployment with a 100-tick stop from three to eight contracts. The May 14, 2025 Week 7 sheet lists ES 06-25 on 16-minute bars with a 100-tick stop and also lists RTY on five, GC on four, CL on three and 6B on seven-minute bars, each with the same 100-tick stop. The sheet gives no entry window for these rows. A June 8, 2025 report describes a test on one full-size CL contract and gives no chart interval or stop for it. The September 19, 2025 Q4 proposal lists Strategy 47 on NQ without a bar period or stop setting.
- **Needs:** NinjaTrader VWMA, EMA and SMA use only the primary close series. The source adds no secondary series and requests no intrabar tick updates.
- **Limits:** The release calls the stop unlimited, while the code default is SL=400. The release compares the high or low two bars ago to the current VWMA(180), while the code compares it to VWMA(180) one bar ago. The release describes the short-side SMA(90) comparison against VWMA(90). The code uses VWMA(180) there. The December equity-futures sheet says the tests added a secondary one-tick series. The published class has no AddDataSeries call.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs:25-62`, `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs:64-89`, `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs:92-120`, `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs:122-153`, `strategies/strategy-47.md:20-36`, `strategies/strategy-47.md:60-62`, `strategies/strategy-47.md:75-84`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:102-123`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:125-151`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:166-171`, `content/the-mudder-report/2025-05-14-q2-2025-forward-test-results/index.md:2-5`, `content/the-mudder-report/2025-05-14-q2-2025-forward-test-results/index.md:26-29`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:16-20`, `content/the-mudder-report/2025-09-19-the-mudder-report-q3-ended-up-154k/index.md:166-176`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:23-23`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:79-79`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:311-313`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:20-21`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:93-94`, `content/the-mudder-report/2025-03-30-nasdaq-futures-violate-multi-year/index.md:142-147`, `content/the-mudder-report/2025-05-14-q2-2025-forward-test-results/index.md:138-143`, `content/ats-research/2025-06-08-using-ai-to-develop-prop-firm-strategies-86f/index.md:141-148`, `content/the-mudder-report/2025-03-02-using-machine-learning-to-accelerate/index.md:2-4`, `content/the-mudder-report/2025-03-02-using-machine-learning-to-accelerate/index.md:24-24`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:16-21`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:69-71`.

**Files.** [`Strategy47.cs`](../../downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs).

**The author's published back-tests and sheets.**

65 rows of the author's own result sheets and posts name this class (60 forward test, 3 backtest, 2 optimization), in 12 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 3 minute | 2022-07-01 to 2023-07-01 | $15,685 | 2.93 | -$5,700 | 131 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | EMD | 13 minute | 2021-12-01 to 2022-12-01 | $6,970 | 117.17 | -$40 | 21 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:93` |
| backtest | MYM | 6 minute | 2021-12-01 to 2022-12-01 | $642 | 643.00 | -$1 | 50 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:94` |
| optimization | ES | 9 Minute | 2021-09-01 to 2022-09-02 | $4,375 | 99.00 | $0 | 24 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 313 |
| optimization | HG | 12 Minute | 2021-09-01 to 2022-09-02 | $2,763 | 99.00 | $0 | 25 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 311 |
| forward test |  |  |  | -$300 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 23 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 27).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 83 | $4,160 | 3.25 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MYM 6-minute bars; `SL=100000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `PriceFilterSmaPeriod=90`, `AlignmentSmaPeriod=90`, `AlignmentVwmaPeriod=90`, `RecentAlignmentBarsAgo=2`, `OlderAlignmentBarsAgo=5`, `PriorCloseBarsAgo=1`, `PullbackExtremeBarsAgo=2`, `PullbackVwmaBarsAgo=1`, `EmaSlopeBarsAgo=1`.
- **To know before running it:** The author's recipe is for MYM; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The master sheet reports secondary one-tick data. The archived class uses only its primary series.
- **Comparison with the author's class:** 361 identical trades on NQ, 6-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy47_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

Strategy 47 B trades a pullback to a volume-weighted moving average after two earlier bars confirm the ordering of three trend averages. It enters both directions during its overnight RTY window and submits a market exit when a bar closes on the profitable side of the average entry price.

- **Entry rule:** All averages use Close. On a primary bar close, a short requires VWMA(180) < EMA(180) < EMA(360) both two and five bars ago. The current high must exceed the current VWMA(180). The prior close must be below the current VWMA(180), close, VWMA(14) and SMA(90). The high two bars ago must be below the VWMA(180) one bar ago, and the current SMA(90) must be below VWMA(180). For a long, both earlier stacks require VWMA(180) > EMA(180) > EMA(360). The current low must be below the current VWMA(180). The prior close must exceed the current VWMA(180), close, VWMA(14) and SMA(90). The low two bars ago must exceed the VWMA(180) one bar ago. The current SMA(90) must exceed VWMA(90), and the current EMA(180) must exceed its previous value. A permitted setup submits a market entry for Quantity on that bar-close evaluation.
- **Exits:** SetStopLoss places a non-simulated stop-market order at SL=100 ticks from entry. When the time gate permits trading, a close strictly below Position.AveragePrice submits a short market exit, and a close strictly above submits a long market exit. An allowed opposite market entry can reverse an open position because neither entry requires the strategy to be flat. There is no fixed profit target. With the time filter enabled, FlattenAtWindowEnd=true submits a market exit for the held side on each eligible bar close outside the window until flat. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update also requires BarsInProgress equal to zero and CurrentBars[0] at least five. EnableTimeFilter=true uses StartTime=1500 inclusive and EndTime=31500 exclusive on the Central clock. A start later than the end wraps through midnight. Outside the window the method returns after its flatten check, skipping both signal entries and close-based profit exits. Direction=TradeDir.Both allows both sides, while Long and Short restrict the entry side. A different primary instrument triggers a warning at data load and still runs the logic.
- **Size:** Quantity=1 sets the entry, close-based exit and window exit order size. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply. The source has no automatic size changes.
- **Documented set-up:** The April 2022 description used 36-range bars for the original Strategy 47. The July 2026 Q3/Q4 roster lists the RTY deployment on 5-minute bars from 00:15 to 03:15 US Central in both directions. The B class header identifies the stop as 100 ticks and gives the earlier base-code default as 400 ticks. Its defaults are SL=100, EnableTimeFilter=true, StartTime=1500, EndTime=31500, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both.
- **Needs:** Uses the primary instrument’s bars and volume with NinjaTrader VWMA, EMA and SMA. The source declares no added data series, external indicator or tick-by-tick signal processing.
- **Limits:** A profitable close triggers a market exit and does not specify its fill price. The long side compares SMA(90) with VWMA(90) and checks the EMA slope. The short side compares SMA(90) with VWMA(180) and has no slope condition. With the time filter active and window flattening disabled, close-based profit exits resume when the window reopens.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:1-5`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:98-106`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:171-173`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:1-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:30-31`, `strategies/strategy-47.md:36-37`, `strategies/strategy-47.md:60-62`, `strategies/strategy-47.md:75-84`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:12-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:28-68`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:70-95`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:98-124`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:126-148`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:150-172`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:175-203`.

**Files.** [`Strategy47_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | RTY | 5 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| RTY | Minute 5 | 2019-01-01 to 2026-11-13 | 43 | -$1,440 | -0.47 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): RTY 5-minute bars; `SL=100`, `EnableTimeFilter=true`, `StartTime=1500`, `EndTime=31500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `SmaPeriod=90`, `MiddleVwmaPeriod=90`, `ComparisonBarsAgo=1`, `RecentAlignmentBarsAgo=2`, `EarlierAlignmentBarsAgo=5`.
- **To know before running it:** The author's recipe is for RTY; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The class prints an instrument warning on NQ, ES and their micros and continues evaluating signals.
- **Comparison with the author's class:** 42 identical trades on NQ, 5-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
