# Strategy 46: the author's open-source classes

Written 2026-11-30 17:01 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-46.md`](../../strategies/strategy-46.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy46`

*Version:* the author's release.

Strategy46 takes long positions during five spring-to-summer windows drawn from the author's Nasdaq-100 event study. It checks calendar dates on primary bar closes and relies on the platform's session-close exit.

- **Entry rule:** With Calculate=Calculate.OnBarClose, each of five independent conditions compares Times[0][0].Date with March 17 and July 21 in its own year (2022, 2021, 2020, 2019 or 2018). Both boundaries are inclusive. On each qualifying close it calls EnterLong(Convert.ToInt32(DefaultQuantity), "") to request a market entry. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit repeated requests while long.
- **Exits:** IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 configure the native session-close exit. Reaching the end of a date window stops new entries. The class issues no explicit exit, stop, target, trailing order, short entry or reversal.
- **Filters and limits:** BarsInProgress must equal 0, and CurrentBars[0] must be at least 1. BarsRequiredToTrade=20. Beyond the five date windows the class has no weekday, intraday clock, price or P&L condition.
- **Size:** Each entry passes DefaultQuantity converted to an integer. The release specifies one NQ contract. The class has no quantity property or size adjustments.
- **Documented set-up:** The April 1, 2022 release specifies one NQ contract on 36-range bars during March 17 through July 21 of 2018–2022. It describes entering at the start of each session and exiting at the close or 45 minutes earlier. The accompanying results sheet lists a 5:00 p.m. Eastern autoclose (4:00 p.m. Central) and a one-tick secondary series for fills. The source first needs a qualifying bar close and sets ExitOnSessionCloseSeconds=30. The May and July portfolio updates list minute-bar trials across markets. Their selected results tables omit Strategy46.
- **Needs:** The primary series supplies bar-close timestamps. The class adds no data series, calls no indicator and requests no tick stream. Reconstructing the published 36-range chart requires tick data.
- **Limits:** The release’s command bullets use strict comparisons and give July 12 as the end date, while its narrative and the source use July 21. The code includes both boundary dates and submits no entry request on a bar dated after July 21, 2022. It reads the calendar date stamped on the current bar and contains no mechanism to repeat the dates in later years.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-46.md:23-38`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:67-85`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:162-200`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:276-278`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:71-73`, `content/newsletter/2022-05-09-may-2022-update-simulation-envy/index.md:139-159`, `content/newsletter/2022-05-16-may-2022-update-volatility-is-king/index.md:140-158`, `content/the-mudder-report/2023-10-03-the-mudder-report-40-forward-test/index.md:73-78`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-70`, `downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/src/Strategies/Strategy46.cs:25-58`, `downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/src/Strategies/Strategy46.cs:60-103`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:71-101`.

**Files.** [`Strategy46.cs`](../../downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/src/Strategies/Strategy46.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | Autoclose at 5:00pm (EST) | $133,800 | 1.50 | -$21,990 | 364 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:71` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 |  |  |  | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Range bars); no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `SeasonStartMonth=3`, `SeasonStartDay=17`, `SeasonEndMonth=7`, `SeasonEndDay=21`.
- **To know before running it:** Documented on Range bars. Needs tick data: the published 36-range chart and the author’s High one-tick fills require historical ticks. Local ticks start in late November 2025, after all five windows. The study uses minute bars and High one-minute fills. Trades only on dates written into the code.
- **Comparison with the author's class:** 364 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy46c`

*Version:* the author's release.

Strategy 46c buys Fridays in two seasonal windows during 2017, 2019 and 2021. Primary bar timestamps supply the entire signal, and the platform’s session-close exit is enabled.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy reads Times[0][0].Date and Times[0][0].DayOfWeek on the primary series. Each completed Friday bar dated March 17 through July 21 inclusive, or October 1 through October 31 inclusive, in any of the three listed years calls EnterLong with the default quantity and an empty signal name. This is a market entry. There is no short entry.
- **Exits:** For each listed year, the March–July ExitLong branch requires a non-Friday whose date is simultaneously at or before March 17 and at or after July 21 of that year. This condition is impossible. Each October branch calls ExitLong at every non-Friday bar close strictly after its October 31 cutoff, with no upper date limit. These market exits pass the default quantity and empty signal and entry names. The native session exit uses IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. There is no price stop or target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBars[0] must be at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. These managed entry settings cap same-direction entries even though each qualifying bar submits an entry request.
- **Size:** Entry and explicit exit calls use Convert.ToInt32(DefaultQuantity). The release describes one NQ contract for the strategy family.
- **Documented set-up:** The 2022 results sheet lists a five-year NQ test using 36-range bars for 46c. Its row gives no exact start or end date. Its common header specifies a 17:00 Eastern auto-close (16:00 Central) and a secondary one-tick series. The release describes odd-year October Fridays for 46c. The archived code also includes the March–July Friday window. The 46c row gives no intraday entry hour. The source does not say which trading-hours template supplied the session close.
- **Needs:** The class reads the primary series on bar close, calls no indicator and adds no series. Reconstructing the published 36-range bars requires tick history. The class sets OrderFillResolution=OrderFillResolution.Standard. The results sheet specifies secondary one-tick data, and the author’s general Analyzer instructions specify High order fill resolution using ticks.
- **Limits:** The year list ends in 2021, so entry logic cannot reach later odd years. The October 2017 exit condition can remain true on non-Fridays during the 2019 and 2021 windows. An October 2023 follow-up reports an inaccurate data pull for Strategy 46 generally. It does not identify a correction to the 46c download. The calendar tests read the platform bar timestamp. With the Central test-machine clock, bars from 23:00 to midnight fall on the preceding calendar date relative to the author’s Eastern clock.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-46.md:7-16`, `strategies/strategy-46.md:32-38`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:2-5`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:195-200`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:270-278`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:324-326`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:73-73`, `downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs:25-60`, `downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs:62-98`, `downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs:100-129`, `downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs:131-163`, `forwardtest/README.md:11-11`, `forwardtest/book.csv:1-257`, `content/the-mudder-report/2023-10-03-the-mudder-report-40-forward-test/index.md:74-78`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:79-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`.

**Files.** [`Strategy46c.cs`](../../downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | Autoclose at 5:00pm (EST) | $28,010 | 2.13 | -$4,160 | 48 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:73` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 |  |  |  | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Range bars); no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MarchStartDay=17`, `JulyEndDay=21`, `OctoberStartDay=1`, `OctoberEndDay=31`.
- **To know before running it:** Documented on Range bars. Trades only on dates written into the code. Needs tick data: reconstructing the published NQ 36-range bars. Author used one-tick fills; study uses one-minute fills. No entry dates after publication. MES excluded: available history begins after the last entry window. Release describes October Fridays only, and the source also trades March–July Fridays. Friday and date filters read Central bar timestamps, with Eastern dates advancing at 23:00 Central.
- **Comparison with the author's class:** 44 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy46e`

*Version:* the author's release.

Strategy 46e buys during calendar windows derived from an election-cycle study of the Nasdaq-100. It holds long during eligible sessions and uses the platform to exit at session close.

- **Entry rule:** At the close of each eligible primary bar, the strategy submits a long market entry for Convert.ToInt32(DefaultQuantity) with an empty signal name. It compares the platform calendar date of Times[0][0] to both boundaries inclusively. In 2018 the window is April 1 through August 31. In 2019 the windows are March 17 through June 30, August 1 through 31 and October 1 through 31. In 2020 the window is March 17 through August 31. In 2021 the windows are March 17 through July 21 and October 1 through 31. In 2022 the windows are April 1 through June 30 and August 1 through 31.
- **Exits:** The class sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. Passing the last eligible date blocks further entry requests. The code issues no explicit exit, stop or target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The code skips secondary updates and returns when CurrentBars[0] < 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no weekday, time-of-day or price filter.
- **Size:** Every entry uses Convert.ToInt32(DefaultQuantity). The published setup uses one NQ contract.
- **Documented set-up:** The April 1, 2022 release specifies 36-range bars and one NQ contract. The author gives two choices for exiting each session, at the close or 45 minutes earlier. The results sheet labels its automatic close as 5 p.m. Eastern (4 p.m. Central). The source selects the session-close exit and exposes no strategy-specific inputs.
- **Needs:** The class reads the primary series on bar close and calls no indicator. The published 36-range chart requires tick history. The results sheet specifies a secondary one-tick series. The author’s general backtest instructions use tick data for High fill resolution. The class defaults to OrderFillResolution=OrderFillResolution.Standard and has no AddDataSeries call.
- **Limits:** The release describes strict date comparisons and gives July 12 for the 2021 spring window. The source includes both endpoints and runs through July 21 that year. The release narrative says the 2022 strategy starts April 1, and the source accepts that date. The printed command requires a date after April 1. The final eligible date is August 31, 2022. The code contains no rule to generate windows for later cycles. In October 2023 the author reported an inaccurate data pull for the Strategy 46 family without identifying a revised 46e download.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-46.md:25-38`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:2-5`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:83-85`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:202-210`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:212-257`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:77-77`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:270-270`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:254-264`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:71-73`, `downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs:28-58`, `downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs:60-93`, `downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs:96-131`, `forwardtest/book.csv:1-257`, `content/the-mudder-report/2023-10-03-the-mudder-report-40-forward-test/index.md:74-78`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:79-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`.

**Files.** [`Strategy46e.cs`](../../downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | Autoclose at 5:00pm (EST) | $201,975 | 1.62 | -$21,990 | 466 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:72` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 |  |  |  | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Range bars); no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MarchStartDay=17`, `AprilStartDay=1`, `JuneEndDay=30`, `JulyEndDay=21`, `AugustStartDay=1`, `AugustEndDay=31`, `OctoberStartDay=1`, `OctoberEndDay=31`.
- **To know before running it:** Study set-up differs from the comparison set-up: the study implements the strict calendar-date bounds in the published 46e commands, including a final eligible date of July 11 in the 2021 spring window. Parity uses the inclusive dates in the source, including July 21. Documented on Range bars. Trades only on dates written into the code. Needs tick data: reconstructing the published NQ 36-range bars. Author used one-tick fills; study uses one-minute fills. MES history overlaps only the April–June and August 2022 entry windows. Calendar dates use the Central platform clock: 23:00 through 23:59 Central is already the next Eastern date, and the class has no intraday offset for historical date boundaries.
- **Comparison with the author's class:** 444 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
