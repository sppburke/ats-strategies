# Strategy 251: the author's open-source classes

Written 2026-11-30 21:54 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-251.md`](../../strategies/strategy-251.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 251 | NQ | Core | live | 46 | 93 | 66.7 | 0.86 | -$6,455 | -$140 | -$18,585 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 182). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy251`

*Version:* the author's release.

Strategy 251 measures the change in the NQ close over six minutes starting at 13:30 Eastern and trades against a move of at least a quarter point by default. It can enter once per Eastern weekday and schedules a market exit five minutes after the signal.

- **Entry rule:** With Calculate=Calculate.OnBarClose, each threshold is crossed when the current Eastern bar-close time is at or above it and the previous close was earlier or on another date. Save Close[0] at the anchor crossing. At the signal crossing, while flat and with a valid same-date anchor, subtract the anchor close from Close[0]. Skip a move strictly below MinMovePoints=0.25 in absolute value. With Mode=ClockMode.Fade, sell short on a positive move and buy on a negative move. Follow reverses those directions. The market entry is named Clock, and the date is marked traded at submission.
- **Exits:** For an open long or short, submit the corresponding ClockExit market order when the current close crosses ExitTime, its Eastern time is strictly later than ExitTime, or its Eastern date differs from the anchor date. Native session flattening is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. There is no price stop or target.
- **Filters and limits:** Process only the primary series once CurrentBar is at least BarsRequiredToTrade=2, and skip entries on Eastern Saturdays, Sundays and dates already marked traded. The first bar of a session clears the loss halt and records cumulative realized strategy profit. A subsequent change from that baseline at or below minus DailyLossLimit=1000 latches the halt for the session and blocks new entries. The halt does not itself submit an exit.
- **Size:** DefaultQuantity=1 and EntriesPerDirection=1. Both market entry methods omit an explicit quantity and are called only while flat.
- **Documented set-up:** The November 11, 2026 release specifies one NQ contract on one-minute bars, CME US Index Futures ETH and default inputs. The source specifies AnchorTime=133000, SignalTime=133600 and ExitTime=134100 in Eastern time, corresponding to 12:30, 12:36 and 12:41 Central. Other inputs are Mode=ClockMode.Fade, MinMovePoints=0.25 and DailyLossLimit=1000.
- **Needs:** The class uses primary-series times and closes, configured platform and Eastern time zones, and native strategy performance and position data. It calls no indicators, adds no data series and contains no tick-specific data request. It writes trade and session CSVs under Documents/ATS/Strategy251.
- **Limits:** When a bar spans a clock threshold, the strategy uses the first qualifying bar close. If the Eastern time zone lookup fails it selects the local zone, and a failed timestamp conversion returns the input time. Setting MinMovePoints to zero allows an unchanged close at the signal to reach the short branch in either mode. The post discusses reversal rates by move size, but the source implements only a lower size bound.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-251.md:16-30`, `strategies/strategy-251.md:34-40`, `forwardtest/book.csv:182-182`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:121-133`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:153-170`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:16-51`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:53-85`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:86-98`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:101-145`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:148-166`.

**Files.** [`Strategy251.cs`](../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 1,940 | -$24,865 | -0.61 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `AnchorTime=133000`, `SignalTime=133600`, `ExitTime=134100`, `Mode=Fade`, `MinMovePoints=0.25`, `DailyLossLimit=1000`.
- **To know before running it:** Clock settings use Eastern HHmmss. The strategy converts platform timestamps internally. The documented trading-hours template is CME US Index Futures ETH. Optimizer instances of the same class append to the same trades.csv and sessions.csv files under Documents/ATS/Strategy251Optimized. The files do not identify the parameter set.
- **Comparison with the author's class:** 1,940 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
