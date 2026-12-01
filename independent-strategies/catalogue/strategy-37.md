# Strategy 37: the author's open-source classes

Written 2026-12-01 06:05 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-37.md`](../../strategies/strategy-37.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 37 | NQ | Observe | live | 4 | 6 | 0 | 0 | -$1,535 | -$384 | -$1,535 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 148). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy37`

*Version:* the author's release.

Strategy 37 follows consecutive directional bars on the primary instrument and uses a run of gold bars as an exit signal. A fixed tick stop and profit target also protect each entry.

- **Entry rule:** On each eligible primary bar close, submit a market long entry when NBarsUp(Close, Barsuplong, true, true, true)[0] equals 1. With Barsuplong=7, each of seven successive bars must close strictly above its predecessor’s close and its own open and have a strictly higher high and low than its predecessor. Independently, submit a market short entry when NBarsDown(Close, Barsdownshort, true, true, true)[0] equals 1. With Barsdownshort=9, each of nine successive bars must close strictly below its predecessor’s close and its own open and have a strictly lower high and low. Each indicator tests the run ending on the current bar, so a continuing run can signal on successive primary closes.
- **Exits:** A filled managed entry in the opposite direction reverses the primary position. After both entry checks on the same primary close, submit a market ExitLong when NBarsUp(Closes[4], BarsupexitGC, true, true, true)[0] equals 1 and a market ExitShort when NBarsDown(Closes[4], BarsdownexitGC, true, true, true)[0] equals 1. BarsupexitGC=8 and BarsdownexitGC=7 count gold bars using the same strict comparisons as the respective entry indicators. SetStopLoss uses Stoploss=50 ticks with simulated stops disabled, and SetProfitTarget uses Takeprofit=550 ticks. The managed stop-market and limit target apply to any entry. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The release directs the operator to turn off the session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update returns unless BarsInProgress equals 0, the primary bar index is at least 1 and the gold bar index is at least 0. The class sets EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no clock, weekday or separate flat-position test in the four order conditions.
- **Size:** Entries and gold-triggered exits pass Convert.ToInt32(DefaultQuantity) for the primary instrument. Order size comes from the platform. The class has no quantity input or scaling rule.
- **Documented set-up:** The December 2021 release, marked updated December 17, 2023, gives NQ 3,600-tick primary bars, Barsuplong=7, BarsupexitGC=8, Barsdownshort=9, BarsdownexitGC=7, Stoploss=50 and Takeprofit=550, with no exit on close. The March 2021 to March 2022 results sheet records NQ 36-range bars and no exit on close. The August 2, 2023 report lists three-minute GC and one-minute SI. Its Strategy 37 entry gives no named parameter values for those markets. The November 2026 book names NQ but gives no bar period or clock window for this deployment.
- **Needs:** NinjaTrader supplies NBarsUp and NBarsDown. The archived class adds Last-price range bars for NQ 12-21 at 27 and 81 ticks, 6B 12-21 at nine ticks and GC 02-22 at nine ticks. These series need historical ticks to build range bars. Only the primary and the fourth added series feed the trading indicators, and the orders target the primary instrument.
- **Limits:** The release describes 9,000-tick GC bars in its overview and nine-range GC bars in its exit instructions. It also reports a change from 36-range to 3,600-tick data and warns about simulated range bars. The downloadable class still requests four range series and reads the nine-range GC series for exits. Its native session-close default differs from the published setup. The four strategy lookbacks allow 1 in the property editor. Both bundled indicators declare a minimum BarCount of 2. The 2022 sheet header describes a one-tick secondary series. The downloadable strategy configures four range series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-37.md:7-13`, `strategies/strategy-37.md:24-40`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:148-148`, `content/strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md:2-6`, `content/strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md:57-99`, `content/strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md:101-129`, `content/strategy-descriptions/2021-12-03-automated-trading-strategy-37/index.md:194-201`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:44-44`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-166`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:30-35`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:38-65`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:67-81`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:85-118`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:120-155`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:304-327`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:623-646`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:882-905`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs:1200-1223`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsUp.cs:53-85`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsDown.cs:53-85`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsUp.cs:89-93`, `downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsDown.cs:88-92`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:97-97`.

**Files.** [`Strategy37.cs`](../../downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Strategies/Strategy37.cs), [`@NBarsUp.cs`](../../downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsUp.cs), [`@NBarsDown.cs`](../../downloads/gdrive/copy-of-strategy-37__1jT_3xiXyCy8szmgMbu157gJV58z0geih/src/Indicators/@NBarsDown.cs).

**The author's published back-tests and sheets.**

4 rows of the author's own result sheets and posts name this class (4 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | SI | 1 minute | 2022-07-01 to 2023-07-01 | $19,775 | 7.76 | -$1,625 | 23 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | GC | 3 minute | 2022-07-01 to 2023-07-01 | $10,890 | 5.03 | -$1,130 | 21 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $6,250 | 1.07 | -$10,750 | 404 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:44` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 3600 | 2026-08-13 to 2026-11-13 | 18 | -$1,680 | -1.26 |  |

The class at its code defaults with one change: the contract month written into its code (`6B 12-21`, `GC 02-22`, `NQ 12-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 3-minute bars (documented on Tick bars); `Barsuplong=7`, `BarsupexitGC=8`, `Barsdownshort=9`, `BarsdownexitGC=7`, `Stoploss=50`, `Takeprofit=550`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `LongEntryRequiresUpBar=True`, `LongEntryRequiresHigherHigh=True`, `LongEntryRequiresHigherLow=True`, `LongExitRequiresUpBar=True`, `LongExitRequiresHigherHigh=True`, `LongExitRequiresHigherLow=True`, `ShortEntryRequiresDownBar=True`, `ShortEntryRequiresLowerHigh=True`, `ShortEntryRequiresLowerLow=True`, `ShortExitRequiresDownBar=True`, `ShortExitRequiresLowerHigh=True`, `ShortExitRequiresLowerLow=True`.
- **To know before running it:** Documented on Tick bars. The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: 6B 12-26. Adds another instrument: GC 12-26. Needs tick data: the four added range series require historical Last ticks on the primary instrument, 6B and GC even when the primary chart uses minutes.
- **Price series left out:** the author's class also loads `AddDataSeries(Data.BarsPeriodType.Range, 27)`, `AddDataSeries(Data.BarsPeriodType.Range, 81)`, `AddDataSeries("6B 12-26", Data.BarsPeriodType.Range, 9, Data.MarketDataType.Last)`, which its rules never read. The delivered copy does not load it (the trade lists of the two were compared and agree), so a remark above that the class needs tick or range data concerns the author's file.
- **Comparison with the author's class:** 76 identical trades on NQ, 3-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score -0.12 against -1.13 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: -0.07 against -1.20). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall after 2025-11-24:** the delivered version makes 117 on NQ and 75 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy37Optimized.cs`](../optimized-originals/Strategy37Optimized.cs), labeled `Strategy37Optimized`; its defaults are the settings for NQ and MNQ on 2-minute bars. ES and MES: 2-minute bars, and set `Stoploss=14`, `Takeprofit=110`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `Stoploss`, `Takeprofit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (117 trades), ES (75 trades).
- **Changed from the reference set-up, NQ and MNQ:** `BarsupexitGC` 8 → 5, `LongEntryRequiresUpBar` true → false, `Stoploss` 50 → 70, bar period (minutes) 3 → 2.
- **Changed from the reference set-up, ES and MES:** `BarsupexitGC` 8 → 5, `LongEntryRequiresUpBar` true → false, `Stoploss` 50 → 14, `Takeprofit` 550 → 110, bar period (minutes) 3 → 2.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 76 | −$6 | −0.69 | −1.15 | 0.48 | $12,450 |
| Optimized (delivered) | NQ | 117 | −$1 | −0.06 | −0.09 | 0.95 | $9,488 |
| Reference set-up | MNQ | 80 | −$0.5 | −0.51 | −0.82 | 0.60 | $1,063 |
| Optimized (delivered) | MNQ | 117 | $0.2 | 0.12 | 0.20 | 1.10 | $586 |
| Reference set-up | ES | 41 | −$13 | −1.09 | −1.81 | 0.26 | $28,033 |
| Optimized (delivered) | ES | 75 | −$1 | −0.12 | −0.19 | 0.89 | $3,266 |
| Reference set-up | MES | 50 | −$2 | −1.02 | −1.34 | 0.43 | $2,857 |
| Optimized (delivered) | MES | 72 | −$0.3 | −0.46 | −0.60 | 0.69 | $417 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$6 → −$1 (Sharpe −0.69 → −0.06, since 2024 −1.15 → −0.09); MNQ −$0.5 → $0.2 (Sharpe −0.51 → 0.12, since 2024 −0.82 → 0.20); ES −$13 → −$1 (Sharpe −1.09 → −0.12, since 2024 −1.81 → −0.19); MES −$2 → −$0.3 (Sharpe −1.02 → −0.46, since 2024 −1.34 → −0.60).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$1 → −$3; MNQ $0.2 → −$0.1; ES −$1 → −$2; MES −$0.3 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ 469%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$2,254, 2026 $658; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$775, 2026 −$366.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (47.9% of the entries and 42.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $4,551, $0.2 a day); two thirds up to 2 ($9,112, $0.2 a day); most net result a day at 2 contracts ($9,112, $0.2 a day); participation limit: up to 1 contract (0.9% of the entries and 0.9% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (12.0% of the entries and 12.5% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (11.1% of the entries and 17.4% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 1 contract (the largest size of the tested ladder that still does; 0.0% late there; 81% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 1 ($2 a day, Sharpe 0.17), two thirds up to 1 ($2 a day, Sharpe 0.17); ES: at least nine tenths of the executed exits on time up to 4 contracts (the largest size of the tested ladder that still does; 6.5% late there; 68% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 4 ($2 a day, Sharpe 0.13), two thirds up to 4 ($2 a day, Sharpe 0.13).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores −0.12 against −1.13 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.07 and −1.20): on NQ 0.10 over the whole history and 0.16 for 2024-26 (reference set-up: −0.66 and −1.09), on ES −0.20 and −0.33 (−1.15 and −1.91), on MNQ 0.24 and 0.39 (−0.65 and −1.06), on MES −0.57 and −0.74 (−1.08 and −1.42). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$1,597 on NQ and −$1,140 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. **All of its trades fall after 2025-11-24** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `Stoploss` 70 (the largest value tested).
- Candidate `s1` (delivered) scored −0.12. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.13. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.13) | −$6 (−0.69 / −1.15; $12,450; −0.88) | −$0.5 (−0.51 / −0.82; $1,063; −0.86) | −$13 (−1.09 / −1.81; $28,033; −1.53) | −$2 (−1.02 / −1.34; $2,857; −1.25) |
| `s1` (-0.12), delivered | −$1 (−0.06 / −0.09; $9,488; 0.13) | $0.2 (0.12 / 0.20; $586; 0.31) | −$1 (−0.12 / −0.19; $3,266; −0.26) | −$0.3 (−0.46 / −0.60; $417; −0.65) |
| `s1b` (-0.13) | −$2 (−0.14 / −0.23; $10,177; −0.06) | **$0.3 (0.23 / 0.36; $534; 0.42)** | **−$0.2 (−0.05 / −0.08; $3,249; −0.20)** | −$0.3 (−0.55 / −0.72; $477; −0.68) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `LongEntryRequiresUpBar` false → true, `ShortEntryRequiresDownBar` true → false (on every market).
