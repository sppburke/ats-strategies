# Strategy 71: the author's open-source classes

Written 2026-11-29 14:10 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-71.md`](../../strategies/strategy-71.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy71Energy`

*Version:* the author's release.

Strategy71Energy buys the primary instrument when the current lower band on hourly CL lows is strictly above the preceding lower band on hourly CL highs. A MACD crossover on CL tick bars, a currency stop or target, or the session close can close the long position.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the code evaluates orders only on primary-series updates. It computes two 35-period regression channels at two standard deviations on the highs and lows of the CL 60-minute Last series. If the high-input lower band one bar ago is strictly below the current low-input lower band, it submits an EnterLong market order on the primary instrument. Equality does not trigger entry.
- **Exits:** After the entry test, a separate CrossAbove check compares the default MACD plot computed from CL 1,000-tick highs to the MACD average plot computed from the same series’ lows. Both MACDs use fast 12, slow 26 and signal 9. A cross above within one bar submits an ExitLong market order on the primary series. The strategy also sets a profit-target limit and a non-simulated stop loss in account currency, with source defaults TP=25 and SL=500. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** BarsRequiredToTrade=20. The code also returns while any of the three series has a current bar index below 1. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply. There is no custom time window, weekday filter or short entry.
- **Size:** Both EnterLong and ExitLong pass Convert.ToInt32(DefaultQuantity) with empty signal names. The code has no separate contract-count parameter and places orders only on the primary instrument.
- **Documented set-up:** In the September 2, 2023 Energy table, CL, HO, NG, QG, QM and RB use 43-minute primary bars and the displayed parameters are 43/50000/50000. The release describes the stop and target as unlimited. In the Q3 table covering September 8, 2022 through September 8, 2023, QM, CL and RB use 43 minutes and HO uses 27 minutes, each with no stop or target. The author uses CL as the common signal market for the Energy instruments. The source does not say which intraday session template those Energy rows used.
- **Needs:** The download adds CL 10-23 Last bars at 60 minutes and 1,000 ticks. It calls the NinjaTrader RegressionChannel and MACD indicators. The 1,000-tick series requires CL tick history, including when the primary instrument is QM or another energy contract.
- **Limits:** The published unlimited exit settings differ from the code defaults. SL and TP are positive integers, and the source always configures both orders. The results table’s 50000 values give the numeric settings used in the September release. Changing the primary instrument leaves both signals tied to CL. The historical ledger identifies instruments under Strategy 71 and omits the source class and its parameters. The release’s Analyzer screenshot displays Strategy71Equities.
- **Written from** (file and lines, as they stood on 2026-11-29): `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Energy.cs:26-34`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Energy.cs:38-66`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Energy.cs:68-99`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Energy.cs:103-114`, `strategies/strategy-71.md:20-35`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:2-5`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:84-90`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:112-114`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:124-150`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:172-182`, `data/ocr/e6870e4a9255a62cdea638e954e962285d7fe12ff9a81c644ee0c281052379f8.txt:1-7`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:123-126`, `content/the-mudder-report/2023-10-21-the-mudder-report-40-forward-test-311/index.md:90-99`, `forwardtest/README.md:9-13`, `forwardtest/book.csv:1-257`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:249-258`, `data/ocr/b6d466d7fd44238ab877daea93a16efaf3037ce7b220be17b7f6e20ee8767484.txt:3-22`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Indicators/@RegressionChannel.cs:113-119`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Indicators/@MACD.cs:89-100`.

**Files.** [`Strategy71Energy.cs`](../../downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Energy.cs), [`@RegressionChannel.cs`](../../downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Indicators/@RegressionChannel.cs), [`@MACD.cs`](../../downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

8 rows of the author's own result sheets and posts name this class (8 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-09-08 to 2023-09-08 | $25,280 | 9.09 | -$3,124 | 28 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf` |
| backtest | HO | 27 minute | 2022-09-08 to 2023-09-08 | $25,280 | 9.09 | -$3,124 | 28 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | RB | 43 minute | 2022-09-08 to 2023-09-08 | $17,333 | 8.83 | -$2,213 | 29 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | CL | 43 minute | 2022-09-08 to 2023-09-08 | $13,720 | 13.94 | -$1,060 | 29 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | QM | 43 minute | 2022-09-08 to 2023-09-08 | $6,925 | 16.39 | -$450 | 29 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 43 | 2019-01-01 to 2026-11-13 | 65 | -$562 | -0.28 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): QM 43-minute bars; `SL=50000`, `TP=50000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ChannelPeriod=35`, `ChannelDeviations=2`, `HighChannelBarsAgo=1`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `MacdCrossLookback=1`.
- **To know before running it:** documented on QM. adds another instrument: CL 12-26. needs tick data: the 1,000-tick CL Last series supplies the MACD exit and must initialize before the class can enter. Study tick history starts in late November 2025.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy71Metals`

*Version:* the author's release.

The strategy buys the primary instrument when the current lower regression-channel value calculated from hourly gold lows exceeds the prior lower channel value calculated from hourly gold highs. A MACD crossover on gold tick bars, a currency stop or target, or the session close can exit the long.

- **Entry rule:** On a primary bar close, compare the lower plot of RegressionChannel(Highs[2],35,2) one bar ago with the lower plot of RegressionChannel(Lows[2],35,2) on the current bar. When the former is strictly less than the latter, EnterLong submits a market entry on the primary instrument for Convert.ToInt32(DefaultQuantity). The test is a level comparison and can remain true across successive primary closes.
- **Exits:** After the entry test on the same primary close, CrossAbove checks whether the default MACD line on GC tick-bar highs crossed above the MACD average on GC tick-bar lows with a lookback of one. Both MACDs use 12, 26 and 9. A qualifying cross calls ExitLong to submit a market exit for the default quantity. SetProfitTarget and SetStopLoss set a profit-target limit order and a non-simulated stop-market order at currency distances with source defaults TP=25 and SL=500. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose. BarsInProgress must equal zero and CurrentBars on each of the three series must be at least one. BarsRequiredToTrade=20 and EntriesPerDirection=1. The code has no weekday, time-window or daily profit/loss filter and submits no shorts.
- **Size:** Entry and MACD exit both use Convert.ToInt32(DefaultQuantity). The class does not expose a separate size setting or change size after a trade.
- **Documented set-up:** The September 2, 2023 release assigns GC to the metals group and describes unlimited stops and targets. The September 26 portfolio update lists QO, GC and QI at 27 minutes, SI at 43 and HG at 46, with the stops and targets listed as off. The Q2 backtest for January 1 through March 22, 2024 lists HG at 63, QI at 57, SI at 71 and GC at 60 minutes, again with unlimited stops and targets. For the Q3 forward test scheduled to begin July 7, 2024, the sheet specifies SI 71-minute and QI 57-minute primary charts, each with added GC, a $5,000,000 stop and a $2,500,000 target. Those rows give no session window.
- **Needs:** Two added GC Last series provide 1,000-tick highs and lows to the built-in MACD and 60-minute highs and lows to the built-in RegressionChannel. The source uses OrderFillResolution=OrderFillResolution.Standard and requires GC tick history. Orders use the primary instrument.
- **Limits:** The release discusses NQ, CL and GC separately as the signal markets for their respective asset groups. The metals code keeps gold as its input when the primary chart is silver. Its default currency protection differs from the much larger values on the Q3 2024 deployment sheet.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-71.md:16-35`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Metals.cs:25-62`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Metals.cs:63-76`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Metals.cs:79-113`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:122-150`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:172-182`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-4`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:45-45`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:127-131`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-1`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:58-61`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:53-56`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:67-67`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:75-79`, `forwardtest/README.md:8-12`, `forwardtest/book.csv:1-257`.

**Files.** [`Strategy71Metals.cs`](../../downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Metals.cs).

**The author's published back-tests and sheets.**

24 rows of the author's own result sheets and posts name this class (22 backtest, 2 forward test), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | QI | 57 minute | 2024-01-01 to 2024-03-22 | $592 | 593.00 | -$1 | 18 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 60 |
| backtest | QI | 57 minute | 2024-01-01 to 2024-03-22 | $592 | 593.00 | -$1 | 18 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 60 |
| backtest | QI | 57 minute | 2024-01-01 to 2024-03-22 | $592 | 593.00 | -$1 | 18 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 60 |
| backtest | GC | 60 minute | 2024-01-01 to 2024-03-22 | $509 | 510.00 | -$1 | 20 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 62 |
| backtest | GC | 60 minute | 2024-01-01 to 2024-03-22 | $509 | 510.00 | -$1 | 20 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 62 |
| backtest | GC | 60 minute | 2024-01-01 to 2024-03-22 | $509 | 510.00 | -$1 | 20 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 62 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 18).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 43 | 2019-01-01 to 2026-11-13 | 56 | -$930 | -0.43 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): SI 71-minute bars; `SL=5000000`, `TP=2500000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ChannelPeriod=35`, `ChannelWidth=2`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `HighChannelBarsAgo=1`, `ExitCrossLookback=1`.
- **To know before running it:** documented on SI. adds another instrument: GC 12-26. needs tick data: GC 1,000-tick Last bars drive the MACD exit and are required by the entry readiness guard. Test-machine tick history starts in late November 2025.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy71Equities`

*Version:* the author's release.

This long-only strategy uses NQ hourly regression channels to place buy limits on the primary equity instrument. A crossover on NQ tick bars, a currency stop or target, or the session close can end a trade.

- **Entry rule:** On a primary bar close, compare the lower band of the 35-period, two-standard-deviation regression channel on NQ 60-minute highs one bar ago with the lower band of the same channel on NQ 60-minute lows on the current bar. If the first is strictly below the second, submit EnterLongLimit for DefaultQuantity at the current primary bid minus Limit, measured in price points. The code default Limit=-20 places the order 20 points above the bid.
- **Exits:** On each eligible primary bar close, CrossAbove with a one-bar lookback compares the MACD default line on NQ 1000-tick highs with the MACD average line on NQ 1000-tick lows. Both MACDs have fast period 12, slow period 26 and smoothing 9. A crossover submits an ExitLong market order for DefaultQuantity. A long fill activates a sell-limit profit target and a working sell stop-market order. Both use currency amounts, with TP=25 and SL=500 in the source. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20 and EntriesPerDirection=1. The update returns unless it is for the primary series and the primary, NQ 60-minute and NQ 1000-tick series have each reached index 1. The class has no weekday or clock-window test.
- **Size:** Entry and signal exit pass DefaultQuantity converted to an integer. The author describes one contract per instrument and shows Strategy order quantity in the release Analyzer example. For the Q3 2024 forward test, the author allowed up to five entries on successive signals.
- **Documented set-up:** The September 2023 release table shows ES at 22 minutes and NQ at 37 minutes with Limit=0, SL=50000 and TP=50000. The text calls the exits unlimited. Its separate Analyzer screenshot shows SL=5000 and TP=5000, Last minute bars, instrument trading hours, Standard fills and session-close exits enabled. The Q3 2023 backtest table records 27 minutes on both ES and NQ with no effective stop or target. The Q2 2024 sheet gives 85 minutes on both with unlimited exits and zero limit offset. The Q3 2024 deployment sheet specifies Limit=0, SL=500000 and TP=250000 on both at 85 minutes. The Q4 sheet lists those settings for MES at 85 minutes. The release suggests Monday through Wednesday, 17:00–05:00 and 10:00–14:00 Central after converting from Eastern. Those are proposed restrictions and the source implements no trading window.
- **Needs:** The archived class adds nine Last-data series for NQ 09-23 in this order. It loads volume 1111, 3333, 6666 and 9999, one day, 60 minutes, 45 minutes, 30 minutes and 1000 ticks. The package includes the platform RegressionChannel and MACD sources. RegressionChannel reads the 60-minute series and MACD reads the 1000-tick series. The volume and tick series require trade-level history. These secondary series supply data and all orders address the primary instrument.
- **Limits:** The release uses NQ as the signal instrument for the equity group. The author describes unlimited exits, but the source requires positive integer currency amounts and installs both orders. The posted tables show large finite amounts. Limit is subtracted directly from the bid with no tick-size multiplier.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-71.md:18-35`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:84-94`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:98-106`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:122-150`, `content/strategy-descriptions/2023-09-02-automated-trading-strategy-71-equity/index.md:172-182`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:2-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:117-122`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:54-57`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:57-66`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:95-97`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:36-36`, `content/ats-research/2024-10-14-mudder-report-2024-q4-forward-test/index.md:53-59`, `data/ocr/0a92f0f16cb62aaa7604c19d367325433b567567964af35c60b07cc87daf6144.txt:35-35`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Equities.cs:25-62`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Equities.cs:64-84`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Equities.cs:87-109`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Equities.cs:111-134`, `data/ocr/38d8d9fdccd740690e71607e225e272c471e7f6f2542f655c8c62fb05855a8f2.txt:3-9`, `data/ocr/b6d466d7fd44238ab877daea93a16efaf3037ce7b220be17b7f6e20ee8767484.txt:4-14`, `data/ocr/b6d466d7fd44238ab877daea93a16efaf3037ce7b220be17b7f6e20ee8767484.txt:18-49`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Indicators/@RegressionChannel.cs:137-151`, `downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Indicators/@MACD.cs:49-57`.

**Files.** [`Strategy71Equities.cs`](../../downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Strategies/Strategy71Equities.cs), [`@RegressionChannel.cs`](../../downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Indicators/@RegressionChannel.cs), [`@MACD.cs`](../../downloads/gdrive/strategy71__17ILqu_ZXTu55o-agCJmLn5tauFKbFUAo/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

60 rows of the author's own result sheets and posts name this class (42 backtest, 18 forward test), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 85 minute | 2024-01-01 to 2024-03-22 | $3,737 | 22.35 | -$175 | 4 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 58 |
| backtest | NQ | 85 minute | 2024-01-01 to 2024-03-22 | $3,737 | 22.35 | -$175 | 4 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 58 |
| backtest | NQ | 85 minute | 2024-01-01 to 2024-03-22 | $3,737 | 22.35 | -$175 | 4 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 58 |
| backtest | HG | 55 minute | 2024-01-01 to 2024-03-22 | $2,975 | 4.18 | -$575 | 8 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 57 |
| backtest | HG | 55 minute | 2024-01-01 to 2024-03-22 | $2,975 | 4.18 | -$575 | 8 | `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 57 |
| backtest | HG | 55 minute | 2024-01-01 to 2024-03-22 | $2,975 | 4.18 | -$575 | 8 | `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 57 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 40).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 43 | 2019-01-01 to 2026-11-13 | 46 | -$14,155 | -1.15 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 85-minute bars; `SL=500000`, `TP=250000`, `Limit=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ChannelPeriod=35`, `ChannelWidth=2`, `HighChannelBarsAgo=1`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `MacdCrossLookback=1`.
- **To know before running it:** adds another instrument: NQ 12-26. day bars. needs tick data: NQ 1000-tick bars drive the MACD exit and the readiness check for entries, and the tick and volume series require historical trades. The published stop and target values function as off. All nine NQ series share a dated contract that needs the intended history and rollover mapping. The Q3 deployment allows up to five one-contract long entries from successive signals.
- **State:** installed; the trade-list comparison with the author's class is queued.
