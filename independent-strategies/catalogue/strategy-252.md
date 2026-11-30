# Strategy 252: the author's open-source classes

Written 2026-11-30 16:25 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-252.md`](../../strategies/strategy-252.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy252`

*Version:* the author's release.

Strategy 252 follows the weekday NQ price move between two morning closes and exits a few minutes later. Its release-time hypothesis uses the same clock each weekday without consulting an economic calendar.

- **Entry rule:** Calculate=Calculate.OnBarClose. For each clock event, the Eastern time of Time[0] must be at or after the threshold, and Time[1] must have a different Eastern date or an Eastern time strictly before the threshold. Crossing AnchorTime=83000 captures Close[0] and its Eastern date. While flat, the first crossing of SignalTime=83600 requires a non-NaN anchor from the same date and no prior entry submission that date. The move is Close[0] minus the stored anchor. Absolute moves below MinMovePoints=0.25 are skipped, so equality qualifies. Mode=ClockMode.Follow multiplies the sign of the move by +1. Fade multiplies it by −1. A positive result submits an EnterLong market order named Clock. Otherwise it submits EnterShort with the same name. It records the traded date before submitting.
- **Exits:** While holding it checks Crossed(ExitTime), a mismatch between the current Eastern date and the stored anchor date, or an Eastern close time strictly greater than ExitTime=84100. Any one of these sends a ClockExit market exit for the held side, with an empty entry-signal filter. The position branch then returns. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the native session-close exit. The class submits no stop or target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBar must be at least BarsRequiredToTrade=2. The crossing helper also requires CurrentBar >= 1. Saturday, Sunday and a latched daily halt block entries. At the first bar of each session the code clears the halt and counters and snapshots cumulative realized strategy profit. A change from that snapshot at or below minus DailyLossLimit=1000 latches the halt until the next session reset. The halt gates new entries and leaves the clock exit active.
- **Size:** DefaultQuantity=1, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Both entry calls omit an explicit quantity. Each entry requires a flat position and records one submission for the Eastern date.
- **Documented set-up:** On November 11, 2026 the author specified one NQ contract on one-minute bars, CME US Index Futures ETH, with the strategy inputs at defaults. AnchorTime=83000, SignalTime=83600 and ExitTime=84100 select 08:30, 08:36 and 08:41 Eastern, or 07:30, 07:36 and 07:41 Central. Mode=ClockMode.Follow, MinMovePoints=0.25 and DailyLossLimit=1000 complete the setup.
- **Needs:** The rule uses closes and timestamps from the primary series, NinjaTrader position and realized strategy performance, and the Windows Eastern Standard Time zone. It adds no series, indicators, news feed or tick-data requirement. The scaffold writes trades.csv and sessions.csv under the strategy's Documents/ATS folder.
- **Limits:** The clock uses the first close reaching or crossing each threshold. Bar spacing and gaps can shift the submission time. If several thresholds first cross on one bar, the anchor is updated before the entry and exit checks. If MinMovePoints is set to zero, a zero move passes the filter and the nonpositive direction branch submits a short. A failed Eastern zone lookup uses local time, and a failed conversion returns the input timestamp.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-252.md:18-32`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:2-6`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:121-125`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:129-143`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:157-170`, `forwardtest/book.csv:182`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:16-38`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:40-75`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:76-98`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:101-124`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:127-146`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:148-167`.

**Files.** [`Strategy252.cs`](../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 2,019 | -$22,500 | -0.59 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `AnchorTime=83000`, `SignalTime=83600`, `ExitTime=84100`, `Mode=Follow`, `MinMovePoints=0.25`, `DailyLossLimit=1000`.
- **To know before running it:** IsInstantiatedOnEachOptimizationIteration=false. Optimizer iterations append trades.csv and sessions.csv under the same Documents/ATS/&lt;Name> folder, so the CSV files can contain rows from multiple iterations.
- **Comparison with the author's class:** 2,019 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
