# Strategy 74: the author's open-source classes

Written 2026-12-01 03:09 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-74.md`](../../strategies/strategy-74.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 74 | NQ | Observe | live | 4 | 2 | 50 | 1.1 | $640 | $160 | -$6,675 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 99). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy74`

*Version:* the author's release.

Strategy74 checks two tick series for a possible reversal at each primary bar close. A Doji on the longer series allows a directional candlestick pattern on the shorter series to trigger a market entry.

- **Entry rule:** Each of four independent conditions requires the current 9,999-tick Doji output to equal 1. On the 1,111-tick series, a current BullishEngulfing reading of 1 calls EnterLong, as does a ThreeWhiteSoldiers reading of 1. A BearishEngulfing reading of 1 calls EnterShort, as does a ThreeBlackCrows reading of 1. The source checks these four confirmations in that order. Each match draws a vertical line at zero bars ago using the same drawing tag and submits a market entry with an empty signal name.
- **Exits:** An accepted opposite entry can reverse an open position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable NinjaTrader’s session-close handling. The source contains no explicit exit order, stop loss or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The strategy returns on every nonprimary update. It also returns if CurrentBars[0] is below 1, CurrentBars[1] is below 0 or CurrentBars[2] is below 0. It defines no clock or weekday filter. The bundled indicator tests a pattern only if that indicator has flagged neither of its two previous bars. It recognizes a Doji when the absolute open-to-close distance is at most 7% of the high-to-low range. The Doji uses trend strength for its initial bar count. The four directional patterns use it to identify the preceding swing trend.
- **Size:** Both entry methods pass Convert.ToInt32(DefaultQuantity). EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit accepted entries on each side. The author tested one contract per instrument.
- **Documented set-up:** The October 17, 2023 release table covers October 16, 2022 through October 15, 2023. It lists 41-minute primary bars for NQ and MNQ, 58-minute bars for ES, MES, EMD, M2K and RTY, 38 minutes for MYM and 19 minutes for NKD. All five patterns use trend strength 4. The archived Strategy74 class enables the native session-close exit with a 30-second setting. The November 2026 deployment lists NQ. The archive gives no trading window or primary bar period for that deployment.
- **Needs:** The class uses NinjaTrader’s CandlestickPattern indicator on two added NQ 12-23 Last series. It needs historical trade ticks to build the 1,111-tick confirmation bars and the 9,999-tick Doji bars. All five indicators use the corresponding Closes series.
- **Limits:** The archived class names NQ for both secondary series even when the primary instrument changes. The author instructs readers to change the embedded series when applying the rules to a different instrument. The code reads each indicator at [0] without requiring both tick series to close together or the pattern to have just appeared.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-74.md:7-13`, `strategies/strategy-74.md:24-33`, `strategies/strategy-74.md:35-41`, `forwardtest/book.csv:99-99`, `content/strategy-descriptions/2023-10-17-automated-trading-strategy-74-hunting/index.md:106-110`, `data/ocr/a0ac081ed2a7196d98afb4ce9b80c3a697cb285a5e53deb8d9900c7ecec86f54.txt:2-10`, `content/strategy-descriptions/2023-10-17-automated-trading-strategy-74-hunting/index.md:114-142`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs:28-60`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs:62-85`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs:87-121`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:282-286`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:297-311`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:377-397`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:477-492`, `downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs:510-519`.

**Files.** [`Strategy74.cs`](../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Strategies/Strategy74.cs), [`@CandlestickPattern.cs`](../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@CandlestickPattern.cs), [`@MAX.cs`](../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/strategy74__1Sf-xEvxTooswodWWEhwfH4qnuCT06eQD/src/Indicators/@MIN.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 41 | 2019-01-01 to 2026-11-13 | 22 | $11,925 | 0.18 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 12-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 41-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `DojiTrendStrength=4`, `BullishEngulfingTrendStrength=4`, `ThreeWhiteSoldiersTrendStrength=4`, `BearishEngulfingTrendStrength=4`, `ThreeBlackCrowsTrendStrength=4`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: the 1,111-tick and 9,999-tick Last bars supply all five candlestick signals.
- **Comparison with the author's class:** 22 identical trades on NQ, 41-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
