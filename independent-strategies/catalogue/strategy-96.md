# Strategy 96: the author's open-source classes

Written 2026-12-02 11:06 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-96.md`](../../strategies/strategy-96.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 96 | NQ | Incubator | armed | 12 | 34 | 41.2 | 1.88 | $18,690 | $1,558 | -$11,005 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 33). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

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

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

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
- **State:** decided.
- **Result:** no candidate qualified for the final comparison, so none beat the study's reference set-up (score 0.38); the delivered class has the study's reference settings with one-contract sizing as its defaults. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026.
- **Delivered class:** [`Strategy96NQOptimized.cs`](../optimized-originals/Strategy96NQOptimized.cs), labeled `Strategy96NQOptimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (8 trades), ES (0 trades).
- **First search:** 4 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 972 of the 972 parameter sets of the 2 runs NinjaTrader had made of the class by then. 2 of them were repeated in NinjaTrader afterwards: 972 of 972 parameter sets identical. Every final run of the candidates was made in NinjaTrader.
- **Needs the indicator `VWAPx`:** [`indicators/VWAPx.cs`](../optimized-originals/indicators/VWAPx.cs), the author's indicator with its class renamed to the name by which the strategy calls it; the downloaded `VWAPx.cs` declares the class as `VWAP` and does not compile with the strategy.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up (delivered) | NQ | 8 | $40 | 0.57 | 0.95 | n/a | $0 |
| Reference set-up (delivered) | MNQ | 8 | $4 | 0.59 | 0.95 | n/a | $0 |
| Reference set-up (delivered) | ES | 0: ran without a single trade | $0 | 0.00 | 0.00 | n/a | $0 |
| Reference set-up (delivered) | MES | 0: ran without a single trade | $0 | 0.00 | 0.00 | n/a | $0 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $40 → $40; MNQ $4 → $4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 56%; MNQ 56%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $62,265, 2026 $20,120.
- **Trades opened and closed at one time stamp**, that is inside a bar of the chart (Standard fills), whose order of prices the back-test has to assume (recorded result of the whole run before costs; an exit at the session's close that carries the time of its last tick is not among them): NQ 25% of 8 trades, $1,095 (all other trades $81,550); MNQ 25% of 8 trades, $106 (all other trades $8,150). Their winners, followed through the one-minute prices: the exit price trades after the entry (a target is traded through by at least a tick) and the stop (its distance in the run's own stop exits; a run without one has none to check) is not reached before it for NQ 2 of 2; MNQ 2 of 2.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 150 or more (the largest size searched) contracts (capital about $32,796,570, $5,634 a day); two thirds up to 150 or more (the largest size searched) ($32,796,570, $5,634 a day); the net result a day still grows at 150 contracts, the largest size searched ($32,796,570, $5,634 a day); participation limit: not met even by one contract (50.0% of the entries and 37.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 150 or more (the largest size searched) contracts (capital about $3,373,855, $606 a day); two thirds up to 150 or more (the largest size searched) ($3,373,855, $606 a day); the net result a day still grows at 150 contracts, the largest size searched ($3,373,855, $606 a day); participation limit: not met even by one contract (0.0% of the entries and 12.5% of those exits exceed it at one contract).
  - ES: not available
  - MES: not available

**Delivered: the reference set-up. There is no candidate.** No set of the first grid makes three trades a year on NQ and on ES: the 1,458 sets on NQ make between 3 and 19 trades each in the eight years, and none of the sets makes a single trade on ES. Nothing can be chosen from so few trades. The reference set-up scores 0.38. **This strategy stops trading in the back-test:** the reference set-up has no trade on ES (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists).

How the choice was made and tested:

- The delivered settings make no trade in the whole run on ES and MES.

- **Independent review** ([b13](../optimized-originals/reviews/b13.md), 2026-12-01 03:35; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 9, 10, 12, 13; corrected or answered since: 9, 10, 12, 13. The reviewer on the weight of the evidence (figures as they were on that day): No paired set qualified, so there is no eligible neighborhood or walk-forward test. All eight NQ reference trades occurred in 2025–26. One on April 9, 2025 made **$46,045 of $82,645 gross**. Two profitable trades have identical entry and exit timestamps. Doubled costs leave **+$40** on NQ. ES/MES provide no trading evidence.
