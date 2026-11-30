# Strategy 36: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-36.md`](../../strategies/strategy-36.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy36`

*Version:* the author's release.

A VWMA cross above on the primary bars can trigger a long limit order, and a VWMA cross below on the secondary bars can trigger a short limit order. The ordering of two EMAs on the corresponding series determines whether each cross submits an entry or an exit.

- **Entry rule:** Calculate=Calculate.OnBarClose. On primary updates, when primary EMA(Close,365)[0] < EMA(Close,180)[0] and VWMA(Close,45) crosses above VWMA(Close,90) within one bar, submit EnterLongLimit. When secondary EMA(Closes[1],365)[0] > EMA(Closes[1],180)[0] and secondary VWMA(40) crosses below VWMA(90) within one bar, submit EnterShortLimit. Both orders use the previous completed primary close, Close[1], as the limit price and an empty signal name.
- **Exits:** On a primary update, secondary EMA(365)[0] < EMA(180)[0] and secondary VWMA(40) crossing below VWMA(90) within one bar submit ExitLong at market. Primary EMA(365)[0] > EMA(180)[0] and primary VWMA(45) crossing above VWMA(90) within one bar submit ExitShort at market. Both exit calls specify DefaultQuantity. The four order conditions run independently. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. It has no price stop or profit target.
- **Filters and limits:** BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and IsFillLimitOnTouch=false. The script returns on secondary updates and requires CurrentBars[0] and CurrentBars[1] each to be at least 1. Equality of the EMAs satisfies neither directional filter. There is no intraday entry window, weekday filter or P&L threshold.
- **Size:** Every entry and signal exit passes Convert.ToInt32(DefaultQuantity). There is no custom quantity setting or dynamic position sizing.
- **Documented set-up:** The October 2021 release specifies NQ, a 5-minute primary chart, a 15-minute secondary series and session-close exits disabled. The March 2022 sheet repeats the 5-minute no-close instruction. The July 2023 portfolio listed ES and YM at 35 minutes and HG at 59. The September 2023 sheet listed ES, MES and MNQ at 49 minutes, HG at 59, NQ at 48 and RTY at 57. The Q1 2024 sheet, published December 30, 2023, lists NQ 84, 49 and 55 minutes, each with VMA1period=45, VMA2period=180, EMA365=365 and EMA180=180. It specifies no time window or session-close override.
- **Needs:** The package contains NinjaTrader EMA and VWMA. The source adds Last bars for NQ 03-22 at a fixed 15-minute interval. Only the primary series submits orders. The strategy reads ordinary minute closes and volumes. The author specifies Standard fill resolution for strategies with multiple series.
- **Limits:** The release text describes the long exit as a cross above and the short exit as a cross below. The source implements CrossBelow for the long exit and CrossAbove for the short exit. The source description calls for disabling session-close exits on the 5-minute setup, while SetDefaults enables them. The release update describes a switch from 36-range bars to 3,600-tick bars. The March 2022 chart heading describes a one-tick secondary series without identifying a fill-resolution setting for Strategy 36. The downloaded class adds a 15-minute Last series. The four public panel settings have no effect because the indicators use numeric literals. The source selects High one-minute fills, although the two-series strategy requires Standard fills.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:26-38`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:42-69`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:71-88`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:92-126`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:131-155`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Indicators/@VWMA.cs:94-103`, `strategies/strategy-36.md:20-32`, `content/strategy-descriptions/2021-10-25-automated-trading-strategy-36/index.md:2-5`, `content/strategy-descriptions/2021-10-25-automated-trading-strategy-36/index.md:43-77`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:43-43`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:164-164`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:66-71`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:2-5`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:27-31`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:31-33`, `content/ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md:190-196`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `forwardtest/README.md:2-6`, `forwardtest/README.md:54-318`.

**Files.** [`Strategy36.cs`](../../downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Indicators/@EMA.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

71 rows of the author's own result sheets and posts name this class (48 forward test, 23 backtest), in 15 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 55 minute | 2022-12-22 to 2023-12-22 | $24,570 | 2.15 | -$6,170 | 34 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 33; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 33 |
| backtest | NQ | 49 minute | 2022-12-22 to 2023-12-22 | $18,925 | 2.25 | -$8,250 | 33 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 32 |
| backtest | NQ | 84 minute | 2022-12-22 to 2023-12-22 | $13,775 | 2.66 | -$4,415 | 16 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 31 |
| backtest | NQ | 48 minute | 2022-09-08 to 2023-09-08 | $16,935 | 1.96 | -$7,475 | 29 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 49 minute | 2022-09-08 to 2023-09-08 | $15,500 | 1.99 | -$3,525 | 38 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | HG | 59 minute | 2022-09-08 to 2023-09-08 | $8,725 | 1.98 | -$2,375 | 29 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 49).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 1,481 | -$55,975 | -0.19 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 55-minute bars; `VMA1period=45`, `VMA2period=180`, `EMA365=365`, `EMA180=180`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PrimarySlowEmaPeriod=365`, `PrimaryFastEmaPeriod=180`, `PrimaryFastVwmaPeriod=45`, `PrimarySlowVwmaPeriod=90`, `SecondarySlowEmaPeriod=365`, `SecondaryFastEmaPeriod=180`, `SecondaryFastVwmaPeriod=40`, `SecondarySlowVwmaPeriod=90`, `PrimaryCrossLookback=1`, `SecondaryCrossLookback=1`, `EntryLimitBarsAgo=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Q1 session-close behavior is inferred from the native default. The original 5-minute setup explicitly disabled it. Multi-series Analyzer runs require Standard fills although the source assigns OrderFillResolution.High. The four original panel settings are unused by the strategy logic. Compare trade lists on NQ 12-26 with matching histories. On ES, MNQ and MES the replica still reads NQ 12-26, while the Optimized class reads the primary instrument. The March 2022 sheet heading mentions a one-tick secondary series, and the release update mentions a 3,600-tick series. The distributed class adds only a 15-minute series.
- **State:** installed; the trade-list comparison with the author's class is queued.
