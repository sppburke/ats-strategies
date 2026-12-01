# Strategy 38: the author's open-source classes

Written 2026-12-01 06:04 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-38.md`](../../strategies/strategy-38.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 38 | NQ | Observe | live | 4 | 6 | 0 | 0 | -$1,530 | -$382 | -$1,530 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 147). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy38`

*Version:* the author's release.

Strategy38 enters on consecutive up or down bars in the primary market and checks the 6B contract for exits. A tick stop and profit target protect both directions.

- **Entry rule:** On each eligible primary bar close, NBarsUp[0] equal to 1 submits a long market entry. With Barsuplong=7 the latest seven bars must each close strictly above the preceding close and their own open, with a strictly higher high and low than the preceding bar. The short test follows independently. NBarsDown[0] equal to 1 submits a short market entry. With Barsdownshort=9 the latest nine bars must each close strictly below the preceding close and their own open, with a strictly lower high and low than the preceding bar. A longer run can signal again on each qualifying close.
- **Exits:** A filled managed entry in the opposite direction reverses an open position. After checking both entries on a primary close, the strategy tests NBarsUp on Closes[3] with Barsupexitbond=7. When its current value equals 1, it submits a long market exit. Independently, a current NBarsDown value equal to 1 on the same 6B series with Barsdownexitbond=3 submits a short market exit. The 6B indicators use the same strict close-to-close test and all three directional conditions as their primary counterparts. The managed, non-simulated stop-market order uses Stoploss=50 ticks and the limit target uses Takeprofit=550 ticks for any entry. StopTargetHandling=StopTargetHandling.PerEntryExecution. The code defaults to IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The published setup turns session-close exits off.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The method returns for BarsInProgress other than 0, CurrentBars[0] below 1 or CurrentBars[3] below 0. It applies no time-of-day or weekday condition. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Size:** The two entry calls and both signal exit calls request Convert.ToInt32(DefaultQuantity) on the primary instrument. The class supplies no separate contract-count setting and sends no orders to 6B or GC.
- **Documented set-up:** The 2021-12-14 release specifies NQ 36-range bars, the 6B 9-range exit input, seven and nine primary bars for long and short entries and seven and three 6B bars for long and short exits. It gives a 50-tick stop, a 550-tick target and no session-close exit. The results sheet for 2021-03-01 through 2022-03-01 also identifies NQ 36-range with no session-close exit. The post, last updated 2023-04-07, says the author moved away from range bars and changed embedded 36-range bars to 3,600-tick bars. No intraday window or primary bar size accompanies the November 2026 NQ deployment.
- **Needs:** The package includes the built-in NBarsUp and NBarsDown sources. These indicators read the primary close and Closes[3]. In order, the six added Last series are NQ 12-21 at 27 range and 81 range, 6B 12-21 at 9 range, GC 02-22 at 9 range, then NQ 12-21 at 150 ticks and 9 range. Historical tick data are needed to construct the tick and range bars. Only the 6B secondary input appears in the trading conditions.
- **Limits:** The post calls 6B a bond contract and mentions 9,000-tick 6B exits in its rule list. The source reads a 9-range series for 6B, which the author’s instrument list identifies as British pound futures. The downloadable code also retains its original embedded bar types despite the later note about 3,600-tick bars. Its Description says “no exit on close” while its native session-close switch defaults to true. The 2022 sheet header describes a 1-tick secondary series. The only tick-bar series in the downloadable strategy uses 150 ticks. The strategy permits its four bar-count inputs to be set to 1, but both indicators declare a minimum BarCount of 2.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-38.md:7-13`, `strategies/strategy-38.md:29-40`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:147-147`, `content/strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md:2-7`, `content/strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md:55-81`, `content/strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md:83-125`, `content/strategy-descriptions/2021-12-14-automated-trading-strategy-38/index.md:184-191`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:45-45`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:25-65`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:67-85`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:87-120`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:122-158`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:307-333`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:551-577`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:870-892`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs:1205-1227`, `content/ats-research/2021-11-10-2022-could-be-one-of-the-most-volatile/index.md:74-74`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Indicators/@NBarsUp.cs:53-93`, `downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Indicators/@NBarsDown.cs:53-92`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:97-97`.

**Files.** [`Strategy38.cs`](../../downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Strategies/Strategy38.cs), [`@NBarsUp.cs`](../../downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Indicators/@NBarsUp.cs), [`@NBarsDown.cs`](../../downloads/gdrive/copy-of-strategy-38__15wSVKD_794_jFszVjuUiLkYGd48eLZOl/src/Indicators/@NBarsDown.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $10,345 | 1.12 | -$10,750 | 403 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:45` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 401 | -$7,275 | -0.80 |  |

The class at its code defaults with one change: the contract month written into its code (`6B 12-21`, `GC 02-22`, `NQ 12-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Range bars); `Barsuplong=7`, `Barsdownshort=9`, `Stoploss=50`, `Takeprofit=550`, `Barsupexitbond=7`, `Barsdownexitbond=3`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `LongEntryRequiresUpBar=True`, `LongEntryRequiresHigherHigh=True`, `LongEntryRequiresHigherLow=True`, `ShortEntryRequiresDownBar=True`, `ShortEntryRequiresLowerHigh=True`, `ShortEntryRequiresLowerLow=True`, `LongExitRequiresUpBar=True`, `LongExitRequiresHigherHigh=True`, `LongExitRequiresHigherLow=True`, `ShortExitRequiresDownBar=True`, `ShortExitRequiresLowerHigh=True`, `ShortExitRequiresLowerLow=True`.
- **To know before running it:** Documented on Range bars. The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: 6B 12-26. Adds another instrument: GC 12-26. Needs tick data: the 150-tick and range series require historical Last ticks, including 6B and GC. The November 2026 reproduction report dates the test machine’s available tick history to late November 2025. The 2019–2025 portion before that date requires additional history.
- **Price series left out:** the author's class also loads `AddDataSeries(Data.BarsPeriodType.Range, 27)`, `AddDataSeries(Data.BarsPeriodType.Range, 81)`, `AddDataSeries("GC 12-26", Data.BarsPeriodType.Range, 9, Data.MarketDataType.Last)`, `AddDataSeries(Data.BarsPeriodType.Tick, 150)`, `AddDataSeries(Data.BarsPeriodType.Range, 9)`, which its rules never read. The delivered copy does not load it (the trade lists of the two were compared and agree), so a remark above that the class needs tick or range data concerns the author's file.
- **Comparison with the author's class:** 9 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.54 against 0.08 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.67 against 0.08). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall after 2025-12-15:** the delivered version makes 20 on NQ and 14 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy38Optimized.cs`](../optimized-originals/Strategy38Optimized.cs), labeled `Strategy38Optimized`; its defaults are the settings for NQ and MNQ on 18-minute bars. ES and MES: 18-minute bars, and set `Stoploss=10`, `Takeprofit=70`.
- **Changed from the reference set-up, NQ and MNQ:** `Barsdownexitbond` 3 → 2, `Barsupexitbond` 7 → 5, `Takeprofit` 550 → 350, bar period (minutes) 30 → 18.
- **Changed from the reference set-up, ES and MES:** `Barsdownexitbond` 3 → 2, `Barsupexitbond` 7 → 5, `Stoploss` 50 → 10, `Takeprofit` 550 → 70, bar period (minutes) 30 → 18.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 9 | $0.2 | 0.06 | 0.09 | 1.20 | $1,456 |
| Optimized (delivered) | NQ | 20 | $2 | 0.38 | 0.64 | 2.48 | $2,324 |
| Reference set-up | MNQ | 9 | $0.02 | 0.04 | 0.07 | 1.15 | $151 |
| Optimized (delivered) | MNQ | 20 | $0 | 0.01 | 0.02 | 1.02 | $271 |
| Reference set-up | ES | 10 | $0.5 | 0.03 | 0.06 | 1.07 | $6,553 |
| Optimized (delivered) | ES | 14 | $1 | 0.54 | 0.89 | 3.37 | $607 |
| Reference set-up | MES | 10 | $0.1 | 0.04 | 0.05 | 1.06 | $731 |
| Optimized (delivered) | MES | 12 | $0.2 | 0.54 | 0.71 | 2.75 | $67 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $0.2 → $2 (Sharpe 0.06 → 0.38, since 2024 0.09 → 0.64); MNQ $0.02 → $0 (Sharpe 0.04 → 0.01, since 2024 0.07 → 0.02); ES $0.5 → $1 (Sharpe 0.03 → 0.54, since 2024 0.06 → 0.89); MES $0.1 → $0.2 (Sharpe 0.04 → 0.54, since 2024 0.05 → 0.71). **On MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MNQ.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $2 → $2; MNQ $0 → −$0.04; ES $1 → $1; MES $0.2 → $0.1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 40%; MNQ 2147%; ES 30%; MES 41%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$295, 2026 $4,609; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$152, 2026 $3,070.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $34,585, $4 a day); two thirds up to 14 ($242,684, $20 a day); most net result a day at 32 contracts ($549,533, $28 a day); participation limit: not met even by one contract (60.0% of the entries and 58.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $1,296, $0 a day); two thirds up to 1 ($1,296, $0 a day); most net result a day at 1 contract ($1,296, $0 a day); participation limit: up to 1 contract (10.0% of the entries and 5.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 10 contracts (capital about $84,693, $13 a day); two thirds up to 57 ($466,054, $53 a day); most net result a day at 149 contracts ($1,222,729, $87 a day); participation limit: not met even by one contract (28.6% of the entries and 11.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $5,663, $1 a day); two thirds up to 34 ($32,150, $4 a day); most net result a day at 107 contracts ($104,705, $7 a day); participation limit: not met even by one contract (16.7% of the entries and 0.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1: 16% late); ES: at least nine tenths of the executed exits on time up to 4 contracts (the largest size of the tested ladder that still does; 0.0% late there; 82% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 4 ($6 a day, Sharpe 0.57), two thirds up to 4 ($6 a day, Sharpe 0.57).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.54 against 0.08 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.67 and 0.08): on NQ 0.42 over the whole history and 0.70 for 2024-26 (reference set-up: 0.12 and 0.19), on ES 0.59 and 0.97 (0.01 and 0.02), on MNQ 0.07 and 0.11 (0.11 and 0.17), on MES 0.63 and 0.82 (0.01 and 0.01). **All of its trades fall after 2025-12-15** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting. No set of the grid makes 20 trades in those months on both markets; the choice was made among the sets with at least 10 a year.

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `Takeprofit` 350 (the smallest value tested); `BarMinutes` 18 (the smallest value tested).
- Candidate `s1` scored 0.53. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.54. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- The author ran it on 36-range bars; the study's 30-minute bars are a stand-in. The copy still needs the 9-range bars of 6B, built from ticks.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.08) | $0.2 (0.06 / 0.09; $1,456; 0.15) | **$0.02 (0.04 / 0.07; $151; 0.14)** | $0.5 (0.03 / 0.06; $6,553; 0.01) | $0.1 (0.04 / 0.05; $731; 0.01) |
| `s1` (0.53) | $2 (0.38 / 0.64; $2,324; 0.56) | −$0.01 (−0.03 / −0.05; $301; 0.06) | $1 (0.54 / 0.89; $607; 0.78) | $0.2 (0.54 / 0.71; $67; 0.73) |
| `s1b` (0.54), delivered | $2 (0.38 / 0.64; $2,324; 0.56) | $0 (0.01 / 0.02; $271; 0.09) | $1 (0.54 / 0.89; $607; 0.78) | $0.2 (0.54 / 0.71; $67; 0.73) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `Barsdownexitbond` 2 → 3, `ShortEntryRequiresDownBar` true → false (on every market).
- **On MNQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

- **Independent review** ([b16](../optimized-originals/reviews/b16.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): no finding concerns this class alone. The reviewer on the weight of the evidence (figures as they were on that day): The 576 settings per mini produced only 36 distinct logged outcomes on NQ and 80 on ES. Each reference book had one winning target and eight or nine stops. Its best trade supplied 660–880% of net. Doubled costs leave four cents per day on NQ and a small loss on MNQ. The historical record supplies little evidence about the 6B signal exit.
