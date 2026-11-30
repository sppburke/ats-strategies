# Strategy 253: the author's open-source classes

Written 2026-11-30 17:01 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-253.md`](../../strategies/strategy-253.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy253`

*Version:* the author's release.

Holds NQ in a selected direction ahead of scheduled FOMC, CPI and payrolls releases, with a long bias by default. The event clock determines when to enter and leave, and a protective stop limits the overnight hold.

- **Entry rule:** On each eligible primary bar close, convert Time[0] to Eastern and find the first event strictly after that close. The close must be at or after the event minus WindowHours, strictly before the event minus ExitMinutesBefore, and at or after the previous event plus NoEntryMinutesAfter if one exists. While flat, submit an Eve market entry if the next event is unfinished and the daily halt is clear. Direction=EveDirection.Long calls EnterLong, and the Short choice calls EnterShort. A session-close or other temporary flatten can allow another entry for the same event.
- **Exits:** For a fresh entry, set a stop loss at StopPoints divided by TickSize, rounded to the nearest whole tick with a one-tick minimum. While holding, submit a PreEventExit market exit on the first eligible close outside the window or when the next event differs from the one held for. The native session exit uses IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. A PreEventExit or an exit whose name contains “stop” without regard to case ends the attempt for that event. On a real-time restart with an adopted position still inside the window, re-arm a stop-market for the held quantity at the average position price minus StopPoints for a long or plus StopPoints for a short, rounded to tick size.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=2 and EntriesPerDirection=1. A primary bar with CurrentBar at least BarsRequiredToTrade resets the halt and records realized cumulative strategy P&L only when Bars.IsFirstBarOfSession is true. A change from that baseline at or below minus DailyLossLimit latches the halt for the session and blocks fresh entries. DailyLossLimit=1000. Malformed calendar entries are logged and skipped, and the class sorts the valid dates before trading.
- **Size:** DefaultQuantity=1. Normal market entries use the platform strategy quantity, with no quantity argument. The author specifies one NQ contract per entry. An adopted position keeps its actual quantity for the restart stop.
- **Documented set-up:** On October 27, 2026 the author started the simulation with one NQ contract. The November 11 installation instructions specify one-minute NQ bars on CME US Index Futures ETH with the default inputs. WindowHours=24, ExitMinutesBefore=5, NoEntryMinutesAfter=30, Direction=EveDirection.Long, StopPoints=200 and DailyLossLimit=1000. EventTimes="2026-06-17 14:00;2026-07-02 08:30;2026-07-14 08:30;2026-07-29 14:00;2026-08-07 08:30;2026-08-12 08:30;2026-09-04 08:30;2026-09-11 08:30;2026-09-16 14:00;2026-10-02 08:30;2026-10-14 08:30;2026-10-28 14:00;2026-11-06 08:30;2026-11-10 08:30;2026-12-04 08:30;2026-12-09 14:00;2026-12-10 08:30". The event times are Eastern. The FOMC release is at 13:00 Central, and CPI and payrolls are at 07:30 Central. The default cutoff is 12:55 or 07:25 Central, five minutes before release. The documented daily CME break is 16:00–17:00 Central.
- **Needs:** Uses a single primary bar series, the configured platform time zone and the Eastern Standard Time zone. The event schedule comes from the EventTimes string. There are no indicator calls, added data series or intrabar tick inputs. The class writes execution and session CSV logs under Documents/ATS/{Name}.
- **Limits:** The shipped calendar begins June 17, 2026 and ends December 10, 2026. The operator must extend it for subsequent releases. A close-time comparison acts only on an available bar. If timezone conversion fails the class uses the supplied timestamp. IsInstantiatedOnEachOptimizationIteration=false and DataLoaded clears the event list but leaves the completed-event set intact. A reused instance can therefore skip events completed in an earlier iteration.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-253.md:18-32`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:123-135`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:147-159`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:165-174`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:14-48`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:50-85`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:91-109`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:111-149`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:150-180`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:183-215`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs:217-239`.

**Files.** [`Strategy253.cs`](../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy253.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 22 | $7,885 | 0.12 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `EventTimes=2026-06-17 14:00;2026-07-02 08:30;2026-07-14 08:30;2026-07-29 14:00;2026-08-07 08:30;2026-08-12 08:30;2026-09-04 08:30;2026-09-11 08:30;2026-09-16 14:00;2026-10-02 08:30;2026-10-14 08:30;2026-10-28 14:00;2026-11-06 08:30;2026-11-10 08:30;2026-12-04 08:30;2026-12-09 14:00;2026-12-10 08:30`, `WindowHours=24`, `ExitMinutesBefore=5`, `NoEntryMinutesAfter=30`, `Direction=Long`, `StopPoints=200`, `DailyLossLimit=1000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MinimumStopTicks=1`.
- **To know before running it:** Trades only on dates written into the code. The shipped EventTimes calendar is editable and in Eastern time. It covers 17 releases from June 17 through December 10, 2026. Only 14 fall inside the study dates, and a holding window may start before a release date. IsInstantiatedOnEachOptimizationIteration=false, and DataLoaded clears only the parsed calendar. On a reused instance, doneEvents can suppress entries for completed releases in later parameter combinations. Running each combination on a fresh instance avoids this carry-over. The supplied property reader skips EventTimes because its Display name contains a semicolon. Its default parser also stops at the first semicolon in the calendar string. Building the comparison and grid from this entry requires a reader that handles quoted strings.
- **Comparison with the author's class:** 22 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
