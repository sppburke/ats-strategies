# Strategy 1: the author's open-source classes

Written 2026-11-29 17:02 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-1.md`](../../strategies/strategy-1.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 1 | GC | Qualified | armed | 113 | 60 | 48.3 | 0.96 | -$3,020 | -$27 | -$37,750 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 163). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy1`

*Version:* the author's release.

Strategy1 trades crossovers between a linear regression line and a volume-weighted moving average on closing prices. It enters long on an upward cross and short on a downward cross.

- **Entry rule:** On each primary bar close the class evaluates CrossAbove(LinReg1, VWMA1, 1), then independently evaluates CrossBelow(LinReg1, VWMA1, 1). A cross to strictly above submits a long market entry, and a cross to strictly below submits a short market entry. An equal reading on the current close alone triggers neither. Both indicators use Close and both orders use an empty signal name.
- **Exits:** An opposite market entry reverses an open position. The platform's session-close exit is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class defines no protective stop, profit target, trailing stop or other exit.
- **Filters and limits:** The class skips updates when BarsInProgress differs from zero or CurrentBars[0] is below 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no intraday entry window, weekday filter or daily profit or loss limit in this class.
- **Size:** EnterLong and EnterShort each pass Convert.ToInt32(DefaultQuantity). There is no separate sizing parameter or rule to increase the quantity.
- **Documented set-up:** The source defaults are LinRegres=14 and VMARes=14. For March 2021–March 2022 the author listed NQ 36-range bars, both directions, with a 17:00 Eastern autoclose (16:00 Central). The April 2022–April 2023 sheet listed MGC 60, NQ 56, EMD 58 and FDAX 46-minute bars, each at 14/14. The companion sheet specifies 17:00 Eastern autoclose (16:00 Central) and gives no entry window. The first strategy row of the published Q2 2023 chart lists MNQ 57-minute bars at 14/14 for July 2022–July 2023. The Q2 2025 incubator listed GC 88-minute and NQ 54-minute bars at 14/14. The April 2026 Wave 2 reset guide assigned Strategy 1 to HG, 6B, NQ and ES and changed the chart period from 29 to 33 minutes. From May 17 to June 7, 2026, Wave 3 used the original indicator defaults on HG, 6B and ES at 33 minutes, with one contract on HG and ES and five on 6B. The July 2026 table lists the separate Strategy1_Enhanced deployment on GC 88-minute bars, long and short, from 09:15 to 12:30 Central.
- **Needs:** The class instantiates NinjaTrader's LinReg(Close, Convert.ToInt32(LinRegres)) and VWMA(Close, Convert.ToInt32(VMARes)). It processes the primary series on Calculate.OnBarClose. It adds no secondary series or custom indicator and sets high fill resolution with one-minute data.
- **Limits:** The original class exposes only the two indicator periods, so it cannot set the July deployment's trading window. The 2023 backtest sheet specifies a secondary one-tick series. The original class uses one-minute High fill resolution.
- **Written from** (file and lines, as they stood on 2026-11-29): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md:43-67`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md:73-79`, `strategies/strategy-1.md:35-41`, `strategies/strategy-1.md:82-88`, `content/newsletter/2026-01-30-revisiting-automated-trading-strategy/index.md:2-5`, `content/newsletter/2026-01-30-revisiting-automated-trading-strategy/index.md:41-55`, `content/newsletter/2026-01-30-revisiting-automated-trading-strategy/index.md:69-73`, `downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs:25-60`, `downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs:62-90`, `downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs:94-109`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:10-10`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-8`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:43-44`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:4-5`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:30-38`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:293-295`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:52-54`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:8-8`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`, `content/newsletter/2023-07-22-stop-press-new-q2-backtest-results/index.md:67-67`, `content/ats-research/2026-04-04-wave-2-apm-experiment-update-reset/index.md:83-85`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:53-54`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:143-146`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:225-239`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:276-288`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:14-25`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:61-67`.

**Files.** [`Strategy1.cs`](../../downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs).

**The author's published back-tests and sheets.**

22 rows of the author's own result sheets and posts name this class (13 backtest, 9 forward test), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | MNQ | 57 minute | 2022-07-01 to 2023-07-01 | $13,323 | 1.37 | -$4,891 | 577 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 56 minute | 2022-04-01 to 2023-04-01 | $116,145 | 1.25 | -$27,330 | 569 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:6` |
| backtest | NQ | 56 minute | 2022-04-01 to 2023-04-01 | $116,145 | 1.25 | -$27,330 | 569 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 6 |
| backtest | FDAX | 46 minute | 2022-04-01 to 2023-04-01 | $109,750 | 1.49 | -$18,275 | 337 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:7` |
| backtest | FDAX | 46 minute | 2022-04-01 to 2023-04-01 | $109,750 | 1.49 | -$18,275 | 337 | `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 7 |
| backtest | EMD | 58 minute | 2022-04-01 to 2023-04-01 | $86,540 | 1.22 | -$27,120 | 545 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:5` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 12).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 12,893 | -$146,035 | -4.35 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MGC 60-minute bars; `LinRegres=14`, `VMARes=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `CrossLookbackBars=1`.
- **To know before running it:** documented on MGC.
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy1_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 1 trades crosses between a linear regression of closing prices and a volume-weighted moving average of closing prices. The Enhanced build controls when the strategy can enter, which direction it may trade and how many contracts it submits.

- **Entry rule:** With Calculate=Calculate.OnBarClose, each eligible primary bar tests CrossAbove(LinReg1, VWMA1, 1) for a long market entry unless Direction is Short, then independently tests CrossBelow(LinReg1, VWMA1, 1) for a short market entry unless Direction is Long. Both use the current bar’s crossover test with a one-bar lookback. An eligible opposite entry can reverse an existing position.
- **Exits:** With FlattenAtWindowEnd=true, the first bar close outside the allowed window with an open position calls ExitLong() or ExitShort() at market. With the switch off, the strategy holds through the window boundary. Opposite entries can still reverse the position, and IsExitOnSessionCloseStrategy=true with ExitOnSessionCloseSeconds=30 enables the platform’s separate session-close exit. The class submits no stop-loss or profit-target orders.
- **Filters and limits:** EnableTimeFilter=true compares ToTime(Time[0]) to StartTime and EndTime on the Central clock. Start is inclusive and end is exclusive. If start exceeds end, the window spans midnight. Turning the filter off admits all times and bypasses the window flatten. BarsInProgress must equal zero and CurrentBars[0] must be at least one. BarsRequiredToTrade=20 and EntriesPerDirection=1.
- **Size:** Quantity=1 is passed directly to both entry orders. The Quantity property has a minimum of one contract.
- **Documented set-up:** In July 2026 the Q3/Q4 table lists GC on 88-minute bars, long and short, from 09:15 through the 12:30 Central cut-off. The source sets LinRegres=14, VMARes=14, EnableTimeFilter=true, StartTime=91500, EndTime=123000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. It sets OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Minute and OrderFillResolutionValue=1.
- **Needs:** LinReg and VWMA are NinjaTrader indicators applied to Close. The strategy adds no secondary series and uses bar-close logic with one-minute historical fills.
- **Limits:** Applying the class to an instrument other than GC prints a warning and allows trading to continue. Window exits are evaluated at bar closes, so the exit can be submitted after the configured cut-off.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-1.md:26-29`, `strategies/strategy-1.md:44-44`, `strategies/strategy-1.md:57-57`, `strategies/strategy-1.md:82-88`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:44-44`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:60-60`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:52-54`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:14-27`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:34-59`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:61-75`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:78-104`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:106-123`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:125-149`.

**Files.** [`Strategy1_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | GC | 88 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Minute 88 | 2019-01-01 to 2026-11-13 | 512 | -$11,170 | -0.18 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): GC 88-minute bars; `LinRegres=14`, `VMARes=14`, `EnableTimeFilter=true`, `StartTime=91500`, `EndTime=123000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `CrossLookbackBars=1`.
- **To know before running it:** documented on GC. The source prints an intended-instrument warning on NQ, ES, MNQ and MES. Orders still run on the selected primary instrument.
- **State:** installed; the trade-list comparison with the author's class is queued.
