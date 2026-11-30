# Strategy 96: the author's open-source classes

Written 2026-11-30 17:37 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-96.md`](../../strategies/strategy-96.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 96 | NQ | Incubator | armed | 12 | 34 | 41.2 | 1.88 | $18,690 | $1,558 | -$11,005 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 33). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy96NQ`

*Version:* the author's release.

The strategy buys upward MACD crosses in selected market regimes. It sets an ATR stop at entry and increases order size when particular regimes persist.

- **Entry rule:** At a primary bar close, the latest classified regime must be enabled and the position must be flat. CrossAbove(macd.Default, macd.Avg, 1) on the primary series submits an EnterLong market order named MACDRegimeLong for the current regime quantity. Fast=12, Slow=26 and Smooth=9.
- **Exits:** Before submitting a buy, the strategy sets a managed stop-loss distance in ticks equal to 2.5 times the current primary ATR(14) divided by TickSize. While long, a primary close with an enabled regime and CrossBelow(macd.Default, macd.Avg, 1) submits a market exit named MACDRegimeExit for MACDRegimeLong. A disabled regime skips both cross checks. IsExitOnSessionCloseStrategy=true enables the platform’s session-close exit. The class specifies neither a trailing stop nor a profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=50. At secondary bar index 30 or later, the classifier reads current ATR(14), EMA(3) minus EMA(7), the change in VWAP over three bars divided by 3.0, current high minus low divided by ATR, and current volume divided by SMA(volume,14). It standardizes each feature with a fixed mean and scale and selects the centroid with the smallest sum of squared differences. The comparison is strict (<), so an exact tie keeps the first minimum. If every comparison fails, the initial regime index of zero stands. The primary index must reach 50 and a classified regime must exist. Reg0=false, Reg1=false, Reg2=false, Reg3=true, Reg4=true and Reg5=true. There is no clock or weekday filter.
- **Size:** BaseQty=1. A new 30-minute regime starts its streak at one. In regime 3, two consecutive bars give BaseQty+1 and three or more give BaseQty+2. In regime 4, two or more give BaseQty+1. Other cases use BaseQty. The strategy applies the resulting quantity when the next eligible entry occurs.
- **Documented set-up:** The May 12, 2025 release uses 30-minute secondary bars for regime detection. The source uses BaseQty=1, Fast=12, Slow=26 and Smooth=9. The release enables regimes 3 and 4, keeps 0 to 2 off and holds regime 5 true in its toggle study. The November 2026 deployment page identifies NQ. Neither the release nor the deployment page gives a primary bar period or a trading window.
- **Needs:** The primary stream supplies MACD and the trading ATR. AddDataSeries(BarsPeriodType.Minute, 30) adds the same instrument for regime ATR, two EMAs, the volume SMA and the author’s VWAP. The downloaded indicator file VWAPx.cs declares class VWAP, with display name VWAPx. It resets cumulative volume and volume-weighted typical price on the first session bar. The strategy evaluates bar closes and adds no tick series.
- **Limits:** The release describes five-bar range compression. The source uses only the current 30-minute bar’s high and low divided by its ATR. The source applies the regime gate to MACD exits as well as entries. The forward-test page does not identify the compiled class or its parameter values.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Strategies/Strategy96NQ.cs:12-34`, `downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Strategies/Strategy96NQ.cs:39-60`, `downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Strategies/Strategy96NQ.cs:62-84`, `downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Strategies/Strategy96NQ.cs:87-108`, `downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Strategies/Strategy96NQ.cs:110-128`, `downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Strategies/Strategy96NQ.cs:131-159`, `downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Indicators/VWAPx.cs:25-42`, `downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Indicators/VWAPx.cs:101-121`, `content/the-mudder-report/2025-05-12-automated-trading-strategy-96-smart/index.md:2-5`, `content/the-mudder-report/2025-05-12-automated-trading-strategy-96-smart/index.md:83-95`, `content/the-mudder-report/2025-05-12-automated-trading-strategy-96-smart/index.md:109-135`, `content/the-mudder-report/2025-05-12-automated-trading-strategy-96-smart/index.md:139-141`, `content/the-mudder-report/2025-05-12-automated-trading-strategy-96-smart/index.md:151-157`, `data/ocr/a56fd2ff2ef0b3e4e0e43b299a2381d556cef52147e758c2e67ba945499ecdc9.txt:1-12`, `strategies/strategy-96.md:24-36`, `forwardtest/strategy/strategy-96.md:12-22`, `independent-strategies/replay/RESULTS.md:56-56`.

**Files.** [`Strategy96NQ.cs`](../../downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Strategies/Strategy96NQ.cs), [`VWAPx.cs`](../../downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Indicators/VWAPx.cs), [`@MACD.cs`](../../downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Indicators/@MACD.cs), [`@ATR.cs`](../../downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Indicators/@ATR.cs), [`@EMA.cs`](../../downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Indicators/@EMA.cs), [`@SMA.cs`](../../downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Indicators/@SMA.cs), [`@VOL.cs`](../../downloads/gdrive/strategy96__1K3Y_AUCNa6V529wkW3Gp6oSTRDJ3RIWt/src/Indicators/@VOL.cs). Calls the author's indicator `VWAP`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 8 | $103,730 | 0.64 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `BaseQty=1`, `Fast=12`, `Slow=26`, `Smooth=9`, `Reg0=false`, `Reg1=false`, `Reg2=false`, `Reg3=true`, `Reg4=true`, `Reg5=true`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `StopAtrMultiplier=2.5`, `StopAtrPeriod=14`, `EntryCrossLookback=1`, `ExitCrossLookback=1`, `RegimeAtrPeriod=14`, `RegimeFastEmaPeriod=3`, `RegimeSlowEmaPeriod=7`, `VwapSlopeBars=3`, `VwapSlopeDivisor=3.0`, `RelativeVolumePeriod=14`, `RegimeWarmupBars=30`, `Regime3FirstAddBars=2`, `Regime3FirstAddQty=1`, `Regime3SecondAddBars=3`, `Regime3SecondAddQty=2`, `Regime4AddBars=2`, `Regime4AddQty=1`.
- **To know before running it:** Uses the author's indicator VWAPx. The added data series follows the market on the chart (the author's code fixes one contract). Sizes itself: regimes 3 and 4 add contracts for consecutive 30-minute bars. Standard fill resolution is required for the added 30-minute series. The reference has no Description assignment. The required new label triggers the supplied token check even though the trading logic matches at the new settings’ defaults.
- **Comparison with the author's class:** 8 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
