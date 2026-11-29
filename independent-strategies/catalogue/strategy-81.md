# Strategy 81: the author's open-source classes

Written 2026-11-29 17:02 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-81.md`](../../strategies/strategy-81.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 81 | NQ | Incubator | armed | 39 | 14 | 64.3 | 1.9 | $1,495 | $38 | -$805 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 86). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `AutoStrategy93`

*Version:* the author's release.

AutoStrategy93 buys when the current Forecast Oscillator is below a fixed negative threshold on one of four weekdays. A 1% profit target and a 0.5% stop loss manage the long position.

- **Entry rule:** OnBarUpdate first requires CurrentBars[0] to be at least BarsRequiredToTrade. It calls EnterLong() at market when FOSC(14)[0].ApproxCompare(-0.544) is strictly less than zero and the current primary bar's date is a Sunday, Monday, Friday or Saturday. Equality under ApproxCompare does not qualify. The source uses the current reading without checking for a crossing or a flat position. The class leaves Calculate at NinjaTrader's default of OnBarClose.
- **Exits:** In State.Configure the strategy calls SetProfitTarget(CalculationMode.Percent, 0.01) and SetStopLoss(CalculationMode.Percent, 0.005). These request a managed profit-taking limit 1% above the long entry and a protective stop-market order 0.5% below it. An oscillator recovery or a change of weekday does not trigger an explicit exit. The class inherits the platform's session-close handling.
- **Filters and limits:** The weekday test reads Times[0][0].DayOfWeek on the platform clock. The class specifies no intraday window, daily limit or short entry. It sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() omits quantity and uses the strategy's default order quantity. The source does not say how many contracts the author selected in the platform. It has no sizing inputs or scale-in schedule.
- **Documented set-up:** The March 19, 2024 release describes a one-year sweep over 1–90 minute bars. Its AutoStrategy 93 table identifies NQ 03-24 and includes 14 minutes. The earlier Q1 2024 subscriber sheet, published December 30, 2023, lists NQ 14-, 78- and 32-minute bars under “Strategy 75 (AI 16, 93)” for December 22, 2022 through December 22, 2023. The source fixes the FOSC length at 14, the threshold at -0.544, the target at 1% and the stop at 0.5%. Neither source specifies an intraday trading window for this class.
- **Needs:** The strategy plots and reads the built-in Forecast Oscillator (FOSC) on the primary series and compares its current value with ApproxCompare. The bundled FOSC calls TSF with a zero-bar forecast, and TSF uses SUM. The class uses only the primary series and has no explicit tick-data requirement.
- **Limits:** The day filter follows the bar's calendar date, which can change during an overnight futures session. The publisher also catalogues a separate block-trade strategy under number 81. The forward-test page does not establish which class ran.
- **Written from** (file and lines, as they stood on 2026-11-29): `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs:17-25`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs:29-53`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs:57-69`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@FOSC.cs:63-72`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@TSF.cs:70-73`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@SUM.cs:48-51`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:2-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:22-24`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-117`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:123-133`, `data/ocr/1a924ae89006468032d08622d0d98b8eae1305adfa4dcd700148f75c77c4b481.txt:1-12`, `data/manifests/images.json:9115-9118`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:2-4`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:30-30`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:84-86`, `strategies/strategy-81.md:24-32`, `strategies/strategy-81.md:49-56`, `strategies/strategy-81.md:65-74`, `forwardtest/strategy/strategy-81.md:14-22`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`, `independent-strategies/catalogue/strategy-81.md:41-47`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/comments.md:76-78`.

**Files.** [`AutoStrategy93.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs), [`@FOSC.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@FOSC.cs), [`@TSF.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@TSF.cs), [`@SUM.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@SUM.cs). A Central-time copy is used on the test machine.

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

- **Reference set-up** (the author's documented settings, the starting point): NQ 14-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.01`, `StopLossFraction=0.005`, `FoscPeriod=14`, `FoscThreshold=-0.544`.
- **To know before running it:** reference is the Central-time copy.
- **State:** identical to the author's class at the reference set-up; the search is running.

### `AutoStrategy98`

*Version:* the author's release.

AutoStrategy98 buys an upward ADX crossing on Monday, Wednesday or Saturday. It manages the long position with a percentage-based parabolic stop.

- **Entry rule:** At the close of a primary bar, CrossAbove(ADX(14), 40.800000000032, 1) must register a cross above the level within one bar, and Times[0][0].DayOfWeek must equal Monday, Wednesday or Saturday. EnterLong() then submits a managed long market entry. There is no short entry or explicit flat-position check. The class inherits the platform’s default bar-close calculation.
- **Exits:** State.Configure calls SetParabolicStop(CalculationMode.Percent, 0.0125), setting the initial parabolic stop distance to 1.25% of entry price. The class supplies no profit target, explicit market exit, time exit or custom session-close setting.
- **Filters and limits:** CurrentBars[0] must be greater than or equal to BarsRequiredToTrade before the signal is evaluated. The weekday filter reads the current primary bar timestamp. No intraday start or end time is specified. The source sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() supplies no quantity argument. The strategy uses the platform default order quantity, with no position-sizing formula.
- **Documented set-up:** On March 19, 2024 the author reported a one-year test of 1- through 90-minute bars. The AutoStrategy 98 table shows NQ 03-24 with a 90-minute first row and other intervals below it. The post does not specify a trading-hours template or intraday window for this class. The source supplies the ADX length, crossing level and lookback, weekday selection and parabolic stop directly.
- **Needs:** NinjaTrader ADX(14) supplies the entry signal. The class adds both ADX(14) and ADL() to the chart, but the entry reads only ADX. It uses only the primary bars and declares no additional series or tick-data dependency.
- **Limits:** The April 3, 2024 “Block Trades Rock” article and its Strategy81Long download describe a separate strategy under the same catalogue number. The March release presents several bar periods without designating a preferred one for this class. The class reads the platform weekday. From 23:00 up to midnight Central, the equivalent Eastern timestamp falls on the following weekday and can change entry eligibility.
- **Written from** (file and lines, as they stood on 2026-11-29): `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:1-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:22-24`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-125`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:139-141`, `data/manifests/images.json:20363-20370`, `data/ocr/9dcf96f3877a541540670af0e88d189ef9a708b2d3d22f1a260bd4d41ca88e96.txt:2-13`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:175-179`, `strategies/strategy-81.md:24-32`, `strategies/strategy-81.md:49-56`, `strategies/strategy-81.md:65-74`, `forwardtest/strategy/strategy-81.md:20-22`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy98.cs:28-55`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy98.cs:57-69`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:101-105`, `strategies/strategy-81.md:33-34`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/comments.md:76-78`.

**Files.** [`AutoStrategy98.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy98.cs), [`@ADL.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@ADL.cs), [`@ADX.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@ADX.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 340 | $69,620 | 0.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 90-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0125`, `AdxPeriod=14`, `AdxThreshold=40.800000000032`, `CrossLookbackBars=1`.
- **To know before running it:** Both the replica and Optimized class read the Central platform weekday. From 23:00 up to midnight Central, an Eastern timestamp falls on the next weekday and can change entry eligibility.
- **State:** identical to the author's class at the reference set-up; the search is running.

### `AutoStrategy79`

*Version:* the author's release.

AutoStrategy79 buys when the Chaikin oscillator crosses below a fixed positive level. Each entry has a percentage profit target and a percentage trailing stop.

- **Entry rule:** At a primary bar close under the inherited default Calculate mode, CurrentBars[0] must be at least BarsRequiredToTrade. CrossBelow(ChaikinOscillator(3, 10), 17200, 1) tests whether the oscillator crossed strictly below 17200 on the current bar. Remaining below 17200 on subsequent bars does not produce another crossing. When the condition is true, EnterLong() submits a long market order.
- **Exits:** State.Configure specifies the exits that NinjaTrader manages for a filled long entry. SetProfitTarget(CalculationMode.Percent, 0.0125) specifies a limit order 1.25% above entry. SetTrailStop(CalculationMode.Percent, 0.01) specifies a trailing stop-market order with a 1% distance. The source defines no signal exit and leaves session-close handling at the platform default.
- **Filters and limits:** The primary-bar warm-up is the only explicit gate. There is no clock, weekday, direction switch or position test. The source assigns IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() omits the quantity and uses the strategy order quantity. The class has no sizing parameter or scaling rule.
- **Documented set-up:** In March 2024 the author tested NQ 03-24 over one year using bar intervals from 1 through 90 minutes. The class-specific results include 4, 5 and 7 minutes. The post specifies no single required interval or trading-hours window. The signal and percentage exits are hard-coded in the published class.
- **Needs:** The strategy uses the built-in ChaikinOscillator on the primary data series. It plots both ChaikinOscillator(3, 10) and ChaikinOscillator(4, 12), and reads only the first in the entry rule. It adds no secondary series and requests no tick series or custom indicator.
- **Limits:** The numbered forward-test listings cannot establish which implementation was deployed. The session template and exact dates of the one-year result table are unspecified.
- **Written from** (file and lines, as they stood on 2026-11-29): `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy79.cs:24-54`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy79.cs:58-69`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy79.cs:29-69`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/comments.md:76-78`, `strategies/strategy-75.md:23-32`, `strategies/strategy-75.md:49-51`, `strategies/strategy-75.md:58-64`, `strategies/strategy-81.md:29-32`, `strategies/strategy-81.md:49-52`, `strategies/strategy-81.md:68-74`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-139`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:2-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-119`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:123-137`, `data/manifests/images.json:10435-10438`, `data/ocr/bd7c7ad1a83221b7d3f9123e5433008facde1b3683392590817b6938cbf472b2.txt:1-11`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:188-192`.

**Files.** [`AutoStrategy79.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy79.cs), [`AutoStrategy79.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy79.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 73 | $21,495 | 0.30 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 5-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.0125`, `TrailStopFraction=0.01`, `FastPeriod=3`, `SlowPeriod=10`, `CrossBelowThreshold=17200`, `CrossLookbackBars=1`.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `AutoStrategy97`

*Version:* the author's release.

The long rule accepts eligible weekdays unless ADX has just crossed down through its threshold. On the same days, either an upward Bollinger-to-pivot cross or an upward ADL threshold cross can trigger a short, with a percentage profit target and trailing stop on entries.

- **Entry rule:** On each primary bar update after the bar-count gate, use the weekday of Times[0][0]. On Monday, Tuesday, Wednesday, Thursday or Saturday, submit EnterLong() at market whenever CrossBelow(ADX(14), 35.400000000041, 1) is false. ADX can already be below the threshold and still qualify. Next, on the same weekdays, submit EnterShort() at market if the upper band of Bollinger(2, 14) crosses above the R2 resistance level from the preceding trading day’s intraday high, low and close within one bar, or if ADL() crosses above 11980 within one bar. Each short trigger requires a cross. The independent if statements allow both entry calls on one update in that order. The Q3 template evaluates at bar close.
- **Exits:** During State.Configure, the strategy sets a managed profit-target limit at 3.5% and a managed trailing stop-market order at 1.75% using CalculationMode.Percent. Opposite market entries can reverse an existing position. The common Q3 portfolio template enables the native session-close exit and sets its offset to 1,800 seconds.
- **Filters and limits:** Return while CurrentBars[0] < BarsRequiredToTrade. Friday and Sunday trigger neither entry. There is no test of intraday clock time, account profit or loss, or current position. The source sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() and EnterShort() use the strategy quantity with no quantity argument. The Q3 portfolio specifies one contract per entry. Its general template permits up to five entries per direction.
- **Documented set-up:** The March 19, 2024 release optimized one year of NQ data over 1–90 minute bars. Its AutoStrategy97 table includes 42 minutes. The Q2 sheet for January 1 through March 22, 2024 lists AutoStrategy97 under Strategy 75 (AI 18) on NQ 57-, 51- and 84-minute bars and MNQ 57-, 51- and 49-minute bars. The Q3 2024 forward test, officially starting July 7, lists the class on NQ 09-24 at 57 and 51 minutes. Those rows give no class inputs or clock window. The general June 30 template uses instrument trading hours, bar-close calculation, Standard historical fills, one bar required to trade, five entries per direction and the native session-close exit configured at 1,800 seconds. The class rows give no overrides.
- **Needs:** Uses NinjaTrader ADX(14), Bollinger(2, 14), ADL() and daily Pivots. Pivots uses high, low and close from the primary intraday series. Its three zero arguments apply only to user-defined input values, and 20 sets the drawing width. ATR(14) appears on the chart only. The class uses the primary series and requires no custom indicator, secondary series or tick subscription for its bar-close rules.
- **Limits:** The March release discusses restricting entries to particular hours as a possible modification. The distributed source filters weekdays only. ADL adds each bar’s volume contribution to the preceding ADL value, starting from zero before the first bar. The amount of history loaded can change its threshold crossings.
- **Written from** (file and lines, as they stood on 2026-11-29): `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy97.cs:29-49`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy97.cs:51-78`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Bollinger.cs:48-53`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Bollinger.cs:99-102`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Pivots.cs:90-98`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Pivots.cs:178-205`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Pivots.cs:311-321`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@ADL.cs:55-62`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Pivots.cs:377-381`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:2-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:115-125`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:143-149`, `data/manifests/images.json:16589-16592`, `data/ocr/e53dfa8eadab292b87042d16400200e222bebea5f044bc938a7365f2f226031b.txt:3-8`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:188-192`, `strategies/strategy-81.md:24-32`, `strategies/strategy-81.md:49-56`, `strategies/strategy-81.md:65-74`, `content/ats-research/2024-07-26-the-future-of-automated-trading-is/index.md:217-222`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:98-103`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1-1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:122-123`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:53-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-67`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:103-105`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:220-220`, `forwardtest/strategy/strategy-81.md:14-22`, `independent-strategies/catalogue/strategy-81.md:106-112`.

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

- **Reference set-up** (the author's documented settings, the starting point): NQ 57-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.035`, `TrailingStopFraction=0.0175`, `AdxPeriod=14`, `AdxThreshold=35.400000000041`, `AdxCrossLookback=1`, `BollingerStdDevs=2`, `BollingerPeriod=14`, `BollingerPivotCrossLookback=1`, `AdlThreshold=11980`, `AdlCrossLookback=1`.
- **To know before running it:** reference is the Central-time copy. The Q3 portfolio template permits up to five entries per direction at one contract per entry.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `AutoStrategy101`

*Version:* the author's release.

AutoStrategy101 enters long when the previous bar’s running trading-day high is at or below an older double exponential moving average under NinjaTrader’s approximate comparison. It configures a parabolic stop at 0.75% of price.

- **Entry rule:** OnBarUpdate returns while CurrentBars[0] < BarsRequiredToTrade. Once the primary bar index reaches that threshold, an ApproxCompare result of zero or less for CurrentDayOHL().Values[1][1] against DEMA(14)[2] triggers the managed market entry EnterLong(). The high is the running high for the trading day of the bar one primary bar ago. The average is read two bars ago. The condition is tested on each eligible update without an explicit crossover or flat-position check. The class inherits its Calculate mode.
- **Exits:** In State.Configure, SetParabolicStop(CalculationMode.Percent, 0.0075) configures the managed parabolic stop for entries. The source specifies no profit target, explicit exit order, acceleration settings or session-close override.
- **Filters and limits:** The only explicit trading guard is CurrentBars[0] < BarsRequiredToTrade. The source has no clock window, weekday, direction switch or daily P&L limit. SetDefaults assigns IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() takes no quantity argument and delegates sizing to the strategy order quantity. The source sets no quantity and has no custom sizing rule.
- **Documented set-up:** On March 19, 2024 the author described a one-year Batch 3 optimization over bar periods of 1 to 90 minutes. The AutoStrategy 101 table shows NQ 03-24 and lists a 57-minute period first. The source hard-codes DEMA(14) and a 0.0075 parabolic-stop fraction. The post suggests researching the 8 p.m. and 2 a.m. entry hours without specifying a time zone or implementing an entry window.
- **Needs:** The class calls NinjaTrader’s CurrentDayOHL and DEMA indicators on the primary series and adds both to the chart. CurrentDayOHL accumulates the high for the trading day on intraday bars. It uses ApproxCompare and the managed parabolic stop. It adds no data series and makes no tick-data request.
- **Limits:** The 57-minute value is a displayed test row. The post does not designate a single production period or publish a session template for this class. Order acceptance and session-close behavior depend on inherited NinjaTrader settings.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-81.md:18-32`, `strategies/strategy-81.md:49-56`, `strategies/strategy-81.md:65-74`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:2-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-125`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:153-161`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:188-194`, `data/ocr/69ebc41d41a3bb9371d615ff76727848cc45436da6240516404f2033a2036efb.txt:1-11`, `forwardtest/strategy/strategy-81.md:2-9`, `forwardtest/strategy/strategy-81.md:18-22`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs:17-31`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs:34-54`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs:57-68`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@CurrentDayOHL.cs:83-104`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@CurrentDayOHL.cs:118-123`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@DEMA.cs:30-36`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@DEMA.cs:50-59`.

**Files.** [`AutoStrategy101.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs), [`@CurrentDayOHL.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@CurrentDayOHL.cs), [`@DEMA.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@DEMA.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 818 | $28,940 | 0.23 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 57-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0075`, `DemaPeriod=14`, `DayHighBarsAgo=1`, `DemaBarsAgo=2`.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `AutoStrategy94`

*Version:* the author's release.

AutoStrategy94 buys when the current 14-bar Forecast Oscillator is at or below 0.016 on four specified weekdays. A profit target, a trailing stop and an exit window measured from the session end manage the long position.

- **Entry rule:** On a primary bar update, once CurrentBars[0] is at least BarsRequiredToTrade, the strategy compares FOSC(14)[0] with 0.016 using ApproxCompare. A comparison result at or below zero on Monday, Tuesday, Thursday or Friday calls EnterLong() for a market entry. The condition can fire on successive qualifying bars. The published Q3 template calculates on bar close.
- **Exits:** SetProfitTarget(CalculationMode.Percent, 0.03) configures a 3% profit-target limit order and SetTrailStop(CalculationMode.Percent, 0.015) configures a trailing stop-market order at a distance of 1.5%. On initialization of the session iterator and on each first bar of a session, the strategy sets the timed exit start 105 minutes before the actual session end and the end 60 minutes after the start. On Tuesday, Wednesday, Thursday or Friday, a bar timestamp strictly after the start and at or before the end calls ExitLong() for a market exit. The entry check precedes this independent exit check, so both may issue calls on the same bar. The Q3 template also enables NinjaTrader’s session-close exit.
- **Filters and limits:** The weekday tests use the calendar date of Times[0][0]. Monday permits an entry without a timed exit, and Wednesday permits a timed exit without an entry. The class sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() supplies no explicit quantity. The Q3 2024 portfolio used one contract per entry and its common template allowed five entries per direction. A position could accumulate more than one contract under that template.
- **Documented set-up:** The March 19, 2024 release reports a one-year backtest varying the bar period from 1 through 90 minutes. For the July 7 start of Q3 forward testing, the sheet lists NQ 09-24 on 75-minute, 81-minute and 750-tick bars with no class parameter or fixed clock window specified. On August 26 the author discussed all three. The June 30 portfolio template required one bar, allowed five entries per direction and enabled the session-close exit with a setting of 1,800 seconds. The example used the instrument’s trading hours, bar-close calculation and Standard historical fills. The timed exit in the class always depends on the selected trading-hours session.
- **Needs:** The strategy uses NinjaTrader’s Forecast Oscillator (FOSC) and SessionIterator on the primary series. FOSC calls the platform’s Time Series Forecast (TSF) indicator. The minute setups use only minute bars. The separate 750-tick setup requires tick data.
- **Limits:** A bar must land inside the timed exit window for the market-exit call to occur. The code reads the session end from the primary series. Changing the trading-hours template can move the exit window. The Q3 post presents the native settings as a portfolio default, using Strategy83c as the example. On the Central-time test machine, bars from 23:00 to midnight have the previous calendar date relative to Eastern time.
- **Written from** (file and lines, as they stood on 2026-11-29): `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy94.cs:28-56`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy94.cs:60-88`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@FOSC.cs:46-72`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:22-31`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-129`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:188-192`, `content/ats-research/2024-07-26-the-future-of-automated-trading-is/index.md:217-222`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:124-126`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:53-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-67`, `content/the-mudder-report/2024-08-26-the-mudder-report-q3-forward-test-cc2/index.md:63-69`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:217-219`, `strategies/strategy-81.md:20-32`, `strategies/strategy-81.md:49-56`, `forwardtest/strategy/strategy-81.md:12-22`.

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

- **Reference set-up** (the author's documented settings, the starting point): NQ 81-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ExitStartOffsetMinutes=-105`, `ExitWindowMinutes=60`, `ProfitTargetFraction=0.03`, `TrailStopFraction=0.015`, `FoscPeriod=14`, `FoscThreshold=0.016`.
- **To know before running it:** Q3 2024 common template allows five entries per direction, one contract per entry. Timed exits use the active trading-hours template. The start is exclusive and the end is inclusive.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy81Long`

*Version:* the author's release.

The strategy buys when block volume qualifies, the MACD-line double stochastic is low and the stochastic for the applicable entry signal is rising. The four named long signals use different ages of block volume and share three crossover exits.

- **Entry rule:** On a primary bar close before 11:30:00 platform time, every entry requires the current double stochastic of MACD.Default to be strictly below DSLong. Long0 requires block volume on the just-closed bar to be at least BlockVolumeLong and the K line of the double stochastic of MACD.Diff to be rising. Long1, Long2 and Long3 each require the K line of the double stochastic of MACD.Default to be rising and block volume at least BlockVolumeLong on the bar one, two or three bars ago, respectively. Each qualifying branch submits its own EnterLong market order with the corresponding signal name.
- **Exits:** On a primary bar close, any one of three CrossAbove tests with a one-bar lookback triggers an ExitLong market order for each matching entry name and its configured quantity. The crosses are MACD.Default above MACD.Avg, LinReg above VWMA, and the double stochastic of MACD.Default above 10. The exit tests have no time restriction. Long0’s exit is evaluated after its entry and before the other entries. The three other exits follow the other entries. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class places no fixed stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The strategy returns on secondary-series updates and while CurrentBars[0] < 3, in addition to BarsRequiredToTrade=1. Entries are eligible from midnight up to the exclusive 11:30 cutoff wherever the trading-hours template supplies bars. The code has no weekday or minimum start-hour filter.
- **Size:** QuantityLong0=1, QuantityLong1=1, QuantityLong2=1 and QuantityLong3=1. Each entry and its associated exit use the relevant quantity. EntriesPerDirection=20 and EntryHandling=EntryHandling.AllEntries permit repeated long entries. The source has no flat-position requirement.
- **Documented set-up:** The April 3 release illustrates block volume on a 30-minute NQ chart and gives a weighted example allocating five contracts to Long2. Its Analyzer screen shows NQ 06-24 Last, a 22-minute selection, DSLong at 20 and BlockVolumeLong at 101 for March 19, 2023 through April 3, 2024. The screen labels the strategy Strategy82Long. The May 6, 2024 Q2 portfolio sheet lists this class on 7-, 17-, 18-, 26-, 61- and 64-minute NQ bars for January 1 through March 22, 2024. All listed rows use DSLong=20, BlockVolumeLong=100, QuantityLong0=1, QuantityLong1=1, QuantityLong2=1 and QuantityLong3=1. The May 17 trade-statistics workbook repeats those rows, including two for 26 minutes. The September 15 update links the same Q2 setup. No separate session window is given for those rows. On the author's Eastern backtest clock, the source permits entries from midnight up to 11:30. In Central time that interval starts at 23:00 the previous day and ends just before 10:30.
- **Needs:** The downloaded strategy configures an NQ 06-24 one-tick Last series. The bundled BlockVolume sums Last-tick volume from transactions of at least 100 contracts. MACD uses periods of 12, 26 and 9. Two instances of the bundled DoubleStochasticsinput use period 10 on MACD.Diff and MACD.Default, respectively. LinReg and VWMA both use 14 periods on Close. Historical runs need tick data for the added series.
- **Limits:** The source evaluates each branch independently, so several signals can submit on one bar. The entry cutoff does not flatten positions. On a Central platform the reference applies its cutoff at 11:30 Central. The two 26-minute sheet rows list the same six inputs and different results. The source does not say what explains that difference.
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:2-5`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:93-103`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:115-128`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:158-164`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:184-190`, `strategies/strategy-81.md:54-66`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:39-70`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:72-94`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:97-121`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:122-147`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:149-173`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:175-210`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/DoubleStochasticsinput.cs:33-69`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/DoubleStochasticsinput.cs:72-108`, `content/newsletter/2024-05-06-q2-2024-backtest-portfolio/index.md:139-143`, `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/sheets/01-3-m.csv:122-128`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:103-106`, `forwardtest/strategy/strategy-81.md:20-23`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:154-158`, `data/ocr/01df26b7dcd0805e4fb1d6bc8a4b94aaf6e20ca1f45a8e8389a05e478e7405a5.txt:3-19`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:2-5`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:134-134`, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/sheets/01-3-m.csv:122-128`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@BlockVolume.cs:49-65`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:230-230`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:127-128`.

**Files.** [`Strategy81Long.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/DoubleStochasticsinput.cs), [`@BlockVolume.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@BlockVolume.cs), [`@EMA.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@EMA.cs), [`@LinReg.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@LinReg.cs), [`@MACD.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@MACD.cs), [`@MAX.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@MIN.cs), [`@SUM.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@SUM.cs), [`@VWMA.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@VWMA.cs). Calls the author's indicator `DoubleStochasticsinput`.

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

- **Reference set-up** (the author's documented settings, the starting point): NQ 26-minute bars; `DSLong=20`, `BlockVolumeLong=100`, `QuantityLong0=1`, `QuantityLong1=1`, `QuantityLong2=1`, `QuantityLong3=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryCutoffHour=11`, `EntryCutoffMinute=30`, `EntryCutoffSecond=0`, `ExitCrossLookback=1`, `ExitStochLevel=10`, `BlockTradeMinimumSize=100`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `MacdDiffStochPeriod=10`, `MacdLineStochPeriod=10`, `LinRegPeriod=14`, `VwmaPeriod=14`, `Long0BlockBarsAgo=0`, `Long1BlockBarsAgo=1`, `Long2BlockBarsAgo=2`, `Long3BlockBarsAgo=3`.
- **To know before running it:** added series follows the primary instrument. needs tick data: BlockVolume requires a same-instrument one-tick Last series. uses the author's indicator DoubleStochasticsinput. The replica uses 00:00–11:30 Central. The author's Eastern rule converts to 23:00–10:30 Central across midnight. Multiple one-contract entries can accumulate under EntriesPerDirection=20.
- **State:** installed; the trade-list comparison with the author's class is queued.
