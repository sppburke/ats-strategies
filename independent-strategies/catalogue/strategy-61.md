# Strategy 61: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-61.md`](../../strategies/strategy-61.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 61 | NQ | Observe | armed | 40 | 9 | 33.3 | 0.29 | -$4,910 | -$123 | -$6,350 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 173). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy61b`

*Version:* the author's release.

Strategy61b looks for Thursday morning entries using a double stochastic of Polarized Fractal Efficiency and the direction of the price double stochastic. The opposite signal can close a position on any eligible primary bar close, and the strategy also enables session-close exits.

- **Entry rule:** At the current primary bar close, the timestamp must fall on Thursday strictly after 06:00:00 and strictly before 08:00:00 on the platform clock. The strategy submits an EnterLong market order when the current DoubleStochasticsinput(PFE(Close, 14, 10), 10) is at or above DStop and the current K of DoubleStochastics(Close, 10) exceeds its previous bar’s K. It submits an EnterShort market order when the first oscillator is at or below Dsbottom and the price K is flat or falling. Both entries use an empty signal name.
- **Exits:** After the two entry checks, the strategy calls ExitShort at market on the upper-threshold, rising-K signal and ExitLong at market on the lower-threshold, flat-or-falling-K signal. Both exits use empty exit and entry signal names. These tests run on every eligible primary bar close regardless of weekday or time. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The code submits no protective stop, price target or order to flatten at the end of the entry window.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and BarsRequiredToTrade=20. OnBarUpdate also returns when BarsInProgress differs from zero or CurrentBars[0] is below one. DStop=90 and Dsbottom=10 apply to both entry and exit decisions.
- **Size:** Both entries and both explicit exits pass Convert.ToInt32(DefaultQuantity). The source leaves order size at the platform’s default quantity and contains no sizing progression.
- **Documented set-up:** The February 2, 2023 release lists NQ, MNQ, ES, MES, RTY, M2K, YM, MYM and EMD as equity instruments. Its December 1, 2021–December 1, 2022 backtest table gives 61b a Thursday 08:00–09:00 Eastern slot (07:00–08:00 Central), 60-minute bars, a 17:00 Eastern autoclose (16:00 Central) and one-tick historical fills. The downloadable code accepts Thursday bar closes strictly between 06:00 and 08:00 on the platform clock, with DStop=90, Dsbottom=10 and Period=14. On March 5, 2023 the author reported NQ 60-minute bars and a Thursday 02:00–07:00 Eastern window (01:00–06:00 Central). The March 12 portfolio table again lists 61b on NQ at 60 minutes. The reports leave endpoint inclusion and replacement indicator parameters unspecified.
- **Needs:** The strategy uses NinjaTrader’s PFE and DoubleStochastics plus the author’s DoubleStochasticsinput on the PFE series. The custom indicator uses the extrema of its supplied non-price input and EMA smoothing to compute K. The strategy adds no data series and requires only bar-close updates.
- **Limits:** The source assigns Period=14 and exposes it in the parameters panel, but all three indicator calls supply their periods as literals. Its Description refers to Strategy 6 and Thursday at 7am, while the release identifies the download as the Strategy 9 variant of Strategy 61. The clock test reads the bar’s time directly. The source does not say which time zone the platform uses.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-61.md:7-14`, `strategies/strategy-61.md:36-43`, `strategies/strategy-61.md:50-56`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:81-83`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:119-121`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:167-173`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:187-191`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:224-230`, `content/the-mudder-report/2023-03-05-the-mudder-report-30-22623-03323/index.md:61-63`, `data/ocr/f57288393e5dba9b74a310840b74c3c25a54b1259597b0a43a999631d7df979b.txt:7-7`, `content/the-mudder-report/2023-03-05-the-mudder-report-30-22623-03323/index.md:77-81`, `content/the-mudder-report/2023-03-12-the-mudder-report-30-30523-031023/index.md:88-90`, `downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Strategies/Strategy61b.cs:28-60`, `downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Strategies/Strategy61b.cs:62-79`, `downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Strategies/Strategy61b.cs:81-113`, `downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Strategies/Strategy61b.cs:117-138`, `downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/DoubleStochasticsinput.cs:45-69`, `downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/DoubleStochasticsinput.cs:72-103`, `downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/@PFE.cs:30-33`.

**Files.** [`Strategy61b.cs`](../../downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Strategies/Strategy61b.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/DoubleStochasticsinput.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/@EMA.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/@MIN.cs), [`@PFE.cs`](../../downloads/gdrive/copy-of-strategy-61b__1fO0-ThYTmUAEQ_XE7EfeqtzPJmTCfXm8/src/Indicators/@PFE.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 60 | 2019-01-01 to 2026-11-13 | 102 | $10,490 | 0.09 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 60-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `PfeStochPeriod=10`, `PriceStochPeriod=10`, `EntryStartHour=6`, `EntryStartMinute=0`, `EntryStartSecond=0`, `EntryEndHour=8`, `EntryEndMinute=0`, `EntryEndSecond=0`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput. Study set-up differs from the comparison set-up: the published Thursday 02:00–07:00 Eastern window is 01:00–06:00 Central. Parity uses 06:00–08:00 on the platform clock. The February release backtest used one-tick fills. This study uses High fill resolution with one-minute data. The signal uses primary bar closes.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy61a`

*Version:* the author's release.

A Thursday time window gates entries on crosses between a linear regression and a volume-weighted moving average of primary closes. Corresponding crosses on 60-minute NQ closes can exit either side throughout the session.

- **Entry rule:** On each eligible primary bar close, the current bar timestamp Times[0][0] must be Thursday and its TimeOfDay must be strictly greater than 03:00:00 and strictly less than 05:00:00 on the platform clock. CrossAbove(LinReg(Close, 14), VWMA(Close, 14), 1) submits EnterLong at market. CrossBelow on the same pair with the same one-bar lookback submits EnterShort at market. Both use an empty signal name. The code has no flat-position test.
- **Exits:** After checking entries, each eligible primary close evaluates LinReg(Closes[1], 14) and VWMA(Closes[1], 14) on the first added series, NQ 60-minute Last bars. CrossBelow with lookback 1 submits ExitLong at market. CrossAbove with lookback 1 submits ExitShort at market. Both exit names and from-entry names are empty. Neither exit tests the time or weekday. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. Managed opposite entries can reverse a position. The code sets no price stop, profit target or window-end exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. OnBarUpdate returns when BarsInProgress != 0. It also returns when CurrentBars[0] < 1 or CurrentBars[1] < 1. Native defaults include Slippage=0 and OrderFillResolution=OrderFillResolution.Standard. The class declares no NinjaScriptProperty inputs or P&L limits.
- **Size:** Every entry and signal exit passes Convert.ToInt32(DefaultQuantity). The class does not assign a numeric DefaultQuantity or size trades from account equity.
- **Documented set-up:** The February 2, 2023 release uses 60-minute charts and names NQ, MNQ, ES, MES, RTY, M2K, YM, MYM and EMD as equity instruments. Its December 1, 2021 through December 1, 2022 table gives 61a a Thursday 05:00–06:00 Eastern entry slot (04:00–05:00 Central), autoclose at 17:00 Eastern (16:00 Central) and one-tick secondary data. The author identifies CME US Index Futures ETH as the Analyzer trading-hours template. The downloadable class itself tests strict 03:00–05:00 platform time, uses period 14 for all four indicators and looks back one bar for each cross. The February 12, 2023 portfolio lists 61a on 60-minute NQ bars. The portfolio table published March 5 and repeated March 12 lists 60, 8 and 5 minutes. It gives no replacement 61a window or indicator parameters.
- **Needs:** The download bundles NinjaTrader LinReg, VWMA and SUM. LinReg uses SUM internally. Four added Last series are fixed at 60 minutes and load NQ 03-23 first, followed by YM 03-23, ES 03-23 and RTY 03-23. The source reads only the NQ series for its exit indicators. It needs primary price and volume for VWMA entries and NQ price and volume for VWMA exits. It contains no tick series.
- **Limits:** The author groups results by trade entry time. The release table does not specify which endpoint to include when applying that hour to signal-bar timestamps. The downloadable class tests its own strict window on primary close timestamps and delegates the session exit to NinjaTrader. The publication explicitly distinguishes its illustrative time filters from the setup. Its backtest table describes a one-tick secondary series that the strategy source does not add. The March 5 change to Thursday 02:00–07:00 Eastern is reported for 61b.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-61.md:7-15`, `strategies/strategy-61.md:24-26`, `strategies/strategy-61.md:29-35`, `strategies/strategy-61.md:50-56`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:105-111`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:119-121`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:167-189`, `content/the-mudder-report/2023-02-12-the-mudder-report-30-2523-021023/index.md:50-56`, `data/ocr/5d1a797968d5b3297cb42a3b7189024cac79e1fe858f3faa34005d20d1a12b2d.txt:3-3`, `content/the-mudder-report/2023-03-05-the-mudder-report-30-22623-03323/index.md:77-81`, `content/the-mudder-report/2023-03-12-the-mudder-report-30-30523-031023/index.md:86-90`, `data/ocr/731535db654cd37a4540e412988674a0a9d6402ba573c5cebd0ddabe2e222364.txt:5-7`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:101-105`, `content/the-mudder-report/2022-11-06-the-mudder-report-20-103022-110422/index.md:174-176`, `downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Strategies/Strategy61a.cs:25-59`, `downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Strategies/Strategy61a.cs:61-84`, `downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Strategies/Strategy61a.cs:86-118`, `downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Indicators/@LinReg.cs:60-85`, `downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Indicators/@VWMA.cs:58-100`.

**Files.** [`Strategy61a.cs`](../../downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Strategies/Strategy61a.cs), [`@LinReg.cs`](../../downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Indicators/@LinReg.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Indicators/@VWMA.cs), [`@SUM.cs`](../../downloads/gdrive/copy-of-strategy-61a__1yIxM3neXzFMcpoM9rQ7Vc7VZvbC2QtuD/src/Indicators/@SUM.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 60 | 2019-01-01 to 2026-11-13 | 29 | $22,675 | 0.51 |  |

The class at its code defaults with one change: the contract month written into its code (`ES 03-23`, `NQ 03-23`, `RTY 03-23`, `YM 03-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 29 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 60-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryStartHour=3`, `EntryStartMinute=0`, `EntryStartSecond=0`, `EntryEndHour=5`, `EntryEndMinute=0`, `EntryEndSecond=0`, `EntryLinRegPeriod=14`, `EntryVwmaPeriod=14`, `EntryCrossLookback=1`, `ExitLinRegPeriod=14`, `ExitVwmaPeriod=14`, `ExitCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: YM 12-26. Adds another instrument: ES 12-26. Adds another instrument: RTY 12-26. Study set-up differs from the comparison set-up: the published Thursday 05:00–06:00 Eastern slot is interpreted as 04:00 inclusive to 05:00 exclusive Central. The reference compares strictly after 03:00 and before 05:00 on the platform clock. The release table specifies one-tick historical pricing. The downloadable strategy adds four 60-minute series, which require Standard fills. It requests YM, ES and RTY even though the signal reads none of them.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy61d`

*Version:* the author's release.

Strategy 61d trades crosses of the Fisher Transform through a fixed level during a Thursday morning entry window. Opposite crosses can close positions throughout the session.

- **Entry rule:** Calculate=Calculate.OnBarClose. On the current primary bar, CrossAbove(FisherTransform1, Middle, 1) submits a managed market buy and CrossBelow(FisherTransform1, Middle, 1) submits a managed market short. Both require Thursday and a timestamp strictly later than 03:00:00 and strictly earlier than 04:01:00 on the platform clock. FisherTransform(Close, 10) uses the primary close, and Middle=0.
- **Exits:** CrossBelow(FisherTransform1, Middle, 1) calls ExitLong and CrossAbove(FisherTransform1, Middle, 1) calls ExitShort as market orders, with the same quantity expression as the entries. These tests run on every eligible primary-bar close, regardless of day or time. The source evaluates long entry, long exit, short entry and short exit in that order. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session closing. The four order calls contain no price stop, profit target or forced exit at the entry cutoff.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBars[0] must be at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. The existing integer Middle setting has a lower bound of -10.
- **Size:** All four market orders pass Convert.ToInt32(DefaultQuantity). The class relies on the platform for quantity and contains no position-sizing formula.
- **Documented set-up:** The February 2, 2023 release reports a December 1, 2021 to December 1, 2022 test on 60-minute charts. Its overview labels 61d “Equity Instruments” and names NQ, MNQ, ES and MES among the equity basket in the text. The detailed row labels 61d “Metal Instruments” and gives Thursday 05:00–06:00 Eastern (04:00–05:00 Central). Both tables state a 17:00 Eastern (16:00 Central) autoclose and a secondary one-tick series. The author's fill instructions specify High resolution on ticks. The strategy sets Middle=0 and calls FisherTransform(Close, 10).
- **Needs:** The strategy calls the platform FisherTransform on the primary close. Its implementation uses MAX and MIN of the input over Period bars. The archive includes all three indicator sources. The strategy adds no data series and calculates on bar close. Reproducing the published one-tick fill setup requires historical tick data.
- **Limits:** The tables disagree about which markets produced the 61d results. The release does not identify any individual metal contract for 61d. The later NQ deployment carries no class suffix. The source Description mentions Strategy 9 and 5 am on Thursday, while the release identifies Strategy 12. The code gates the closing-bar timestamp strictly between 03:00:00 and 04:01:00 on the platform clock. The release gives an hour without specifying inclusion at either endpoint. Market orders submit when the condition is evaluated and may fill later. The template determines the session close.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-61.md:20-26`, `strategies/strategy-61.md:44-56`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:81-83`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:117-121`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:167-173`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:189-191`, `downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/src/Strategies/Strategy61d.cs:25-65`, `downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/src/Strategies/Strategy61d.cs:67-113`, `downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/src/Indicators/@FisherTransform.cs:36-55`, `downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/src/Indicators/@FisherTransform.cs:59-83`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:201-205`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:212-215`, `content/strategy-descriptions/2023-02-02-automated-trading-strategy-61/index.md:224-230`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:71-73`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:85-90`.

**Files.** [`Strategy61d.cs`](../../downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/src/Strategies/Strategy61d.cs), [`@FisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/src/Indicators/@FisherTransform.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-61d__1vGA7Yuu2obqaZeKbRz20OKG5E3yqy-M8/src/Indicators/@MIN.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 60 | 2019-01-01 to 2026-11-13 | 27 | -$25,510 | -0.60 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 60-minute bars; `Middle=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryStartHour=3`, `EntryStartMinute=0`, `EntryStartSecond=0`, `EntryEndHour=4`, `EntryEndMinute=1`, `EntryEndSecond=0`, `ExitCrossLookback=1`, `EntryCrossLookback=1`, `FisherPeriod=10`.
- **To know before running it:** Study set-up differs from the comparison set-up: the study interprets the published Thursday hour as 04:00 inclusive to 05:00 exclusive Central. Comparison uses the source's strict 03:00:00–04:01:00 platform-time bounds. The release's overview calls 61d equity instruments and its detailed row calls it metal instruments. NQ is the comparison choice from the stated equity basket. The actual instruments used for the published 61d results remain unresolved. The author specifies High one-tick order fills for this type of published test. The table describes a secondary one-tick series. The class adds no series and the study uses High one-minute fills. The published 17:00 Eastern autoclose corresponds to a 16:00 Central session close. The source relies on the trading-hours template and ExitOnSessionCloseSeconds=30. The Thursday overnight signals also require the template to include those hours.
- **State:** installed; the trade-list comparison with the author's class is queued.
