# Strategy 54: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-54.md`](../../strategies/strategy-54.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 54 A | NQ | Core | live | 113 | 107 | 21.5 | 0.78 | -$9,255 | -$82 | -$15,240 |
| Strategy 54 B | NQ | Core | live | 50 | 576 | 27.3 | 0.82 | -$32,655 | -$653 | -$39,615 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 191, 233). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy54_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

This strategy trades price-momentum crossovers confirmed by on-balance volume and volume momentum. It can trade either direction during a configurable Central-time window and manages each entry with a tick stop and profit target.

- **Entry rule:** On each eligible primary bar close, a long market order requires OBV to rise from the previous bar, the MACD of close-price ROC to cross above its own average within one bar, and the current MACD of volume ROC to be strictly above its own average. A short market order requires OBV to be flat or falling, the price MACD to cross below its average within one bar, and the current volume MACD to be strictly below its average. Direction=TradeDir.Both allows both entries. The code checks long entry, long exit, short entry and short exit in that order.
- **Exits:** Inside the window, a downward price-MACD crossover within one bar and flat or falling OBV submit a long market exit. An upward crossover within one bar and rising OBV submit a short market exit. Neither exit requires volume-MACD confirmation. Each entry has a stop-market order at SL=100 ticks and a limit target at TP=300 ticks. With FlattenAtWindowEnd=true, an outside-window bar close submits a market exit for an open position and returns. With flattening off, outside-window bars still skip the signal exits. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** EnableTimeFilter=true compares the primary bar timestamp to StartTime=130000 inclusive and EndTime=154500 exclusive on the US Central platform clock. An earlier end than start wraps the window over midnight. Matching times produce an empty window. The update ignores nonprimary series and requires CurrentBars[0] to reach 1. BarsRequiredToTrade=20 is the platform trade minimum. EntriesPerDirection=1 limits entries per side.
- **Size:** Quantity=1 is the default fixed number of contracts per entry. The same quantity is passed to the signal exits and the outside-window exit.
- **Documented set-up:** The July 2026 Q3/Q4 table lists NQ, 28-minute bars, both sides and 13:00–15:45 US Central. The source encodes that window with EnableTimeFilter=true, StartTime=130000, EndTime=154500 and FlattenAtWindowEnd=true. Its other settings are Direction=TradeDir.Both, Quantity=1, SL=100 and TP=300. The forward-test book subsequently lists NQ Core deployments 54 A from July 27 and 54 B from September 28 without giving a class name or bar settings.
- **Needs:** NinjaTrader supplies OBV(Close), ROC(Close, 14), MACD on that ROC with periods 12, 26 and 9, VOL(Close), ROC of VOL with period 14 and a second MACD on that volume ROC with periods 12, 26 and 9. All run on the primary series at Calculate.OnBarClose. The class adds no secondary series and requests no tick data.
- **Limits:** Outside NQ the class prints an instrument warning and continues. The source checks the time window at bar close, so the first flatten signal can occur after the stated end. The later book does not identify which class runs either lettered deployment.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:27-31`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:55-68`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:141-143`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-97`, `strategies/strategy-54.md:30-31`, `strategies/strategy-54.md:59-59`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:21-21`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:191-191`, `forwardtest/book.csv:233-233`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:14-23`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:25-36`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:40-71`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:73-96`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:99-125`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:127-159`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs:161-194`.

**Files.** [`Strategy54_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy54_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 28 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 28 | 2019-01-01 to 2026-11-13 | 389 | -$1,485 | -0.04 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 28-minute bars; `SL=100`, `TP=300`, `EnableTimeFilter=true`, `StartTime=130000`, `EndTime=154500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PriceRocPeriod=14`, `PriceMacdFastPeriod=12`, `PriceMacdSlowPeriod=26`, `PriceMacdSignalPeriod=9`, `VolumeRocPeriod=14`, `VolumeMacdFastPeriod=12`, `VolumeMacdSlowPeriod=26`, `VolumeMacdSignalPeriod=9`, `PriceCrossLookback=1`.
- **To know before running it:** The class prints an instrument warning on ES, MES and MNQ and continues trading.
- **Comparison with the author's class:** 389 identical trades on NQ, 28-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.75 against -1.01 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.74 against -0.70). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy54_EnhancedOptimized.cs`](../optimized-originals/Strategy54_EnhancedOptimized.cs), labeled `Strategy54_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 44-minute bars. ES and MES: 44-minute bars, and set `SL=42`, `TP=105`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `SL`, `TP` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (211 trades), ES (238 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 154500 → 134500, `PriceRocPeriod` 14 → 30, `SL` 100 → 210, `StartTime` 130000 → 100000, `TP` 300 → 525, bar period (minutes) 28 → 44.
- **Changed from the reference set-up, ES and MES:** `EndTime` 154500 → 134500, `PriceRocPeriod` 14 → 30, `SL` 100 → 42, `StartTime` 130000 → 100000, `TP` 300 → 105, bar period (minutes) 28 → 44.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 382 | −$2 | −0.13 | −0.29 | 0.95 | $15,700 |
| Optimized (delivered) | NQ | 211 | $18 | 0.76 | 0.85 | 1.47 | $7,451 |
| Reference set-up | MNQ | 363 | −$1 | −0.60 | −0.54 | 0.80 | $2,237 |
| Optimized (delivered) | MNQ | 199 | $2 | 0.73 | 0.76 | 1.44 | $756 |
| Reference set-up | ES | 418 | −$17 | −1.00 | −1.61 | 0.65 | $42,812 |
| Optimized (delivered) | ES | 237 | $2 | 0.19 | 0.24 | 1.09 | $7,160 |
| Reference set-up | MES | 241 | −$3 | −2.03 | −1.57 | 0.41 | $4,440 |
| Optimized (delivered) | MES | 139 | $0.4 | 0.29 | 0.27 | 1.14 | $657 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$2 → $18 (Sharpe −0.13 → 0.76, since 2024 −0.29 → 0.85); MNQ −$1 → $2 (Sharpe −0.60 → 0.73, since 2024 −0.54 → 0.76); ES −$17 → $2 (Sharpe −1.00 → 0.19, since 2024 −1.61 → 0.24); MES −$3 → $0.4 (Sharpe −2.03 → 0.29, since 2024 −1.57 → 0.27).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $18 → $16; MNQ $2 → $1; ES $2 → −$0.3; MES $0.4 → $0.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 79%; MNQ 76%; ES 327%; MES 182%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$3,078, 2020 $324, 2021 $10,859, 2022 $5,068, 2023 $7,176, 2024 $10,886, 2025 $2,367, 2026 $2,743; ES 2019 $1,092, 2020 $3,145, 2021 −$3,469, 2022 $3,797, 2023 −$2,170, 2024 $3,677, 2025 $4,188, 2026 −$5,488.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 42: 0.22, 43: 0.24, **44: 1.06**, 45: 0.36, 46: 0.38 (mean 0.45; the five side by side 0.64, mean correlation of their daily results 0.34; 0% of their entries and 19% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 42: 0.07, 43: −0.37, **44: 0.42**, 45: 0.22, 46: 0.59 (mean 0.18; the five side by side 0.26, mean correlation of their daily results 0.38; 0% of their entries and 17% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $223,812, $50 a day); two thirds up to 17 ($1,272,386, $206 a day); most net result a day at 45 contracts ($3,358,334, $310 a day); participation limit: up to 2 contracts (0.5% of the entries and 1.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $30,881, $6 a day); two thirds up to 19 ($146,397, $23 a day); most net result a day at 59 contracts ($454,468, $35 a day); participation limit: up to 2 contracts (4.5% of the entries and 6.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $39,456, $2 a day); two thirds up to 4 ($158,155, $6 a day); most net result a day at 8 contracts ($316,906, $8 a day); participation limit: up to 8 contracts (0.8% of the entries and 1.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $4,258, $0.4 a day); two thirds up to 5 ($21,332, $1 a day); most net result a day at 10 contracts ($42,735, $2 a day); participation limit: up to 4 contracts (0.7% of the entries and 0.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 15 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.5% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($122 a day, Sharpe 0.67), two thirds up to 15 ($208 a day, Sharpe 0.61); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 0.8% late there; 95% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($2 a day, Sharpe 0.16), two thirds up to 1 ($2 a day, Sharpe 0.16).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.75 against −1.01 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.74 and −0.70): on NQ 0.84 over the whole history and 1.27 for 2024-26 (reference set-up: −0.08 and −0.40), on ES 0.25 and 0.58 (−0.63 and −1.68), on MNQ 0.89 and 1.18 (−0.78 and −0.75), on MES 0.39 and 0.62 (−2.17 and −1.63). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.34 on NQ and 0.05 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.25 and −0.06 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PriceRocPeriod` 30 (the largest value tested); `SL` 210 (the largest value tested); `StartTime` 100000 (the smallest value tested).
- Candidate `s1` scored 0.50. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.37. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.75. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.34 (the study's final choice, `s2`, on the same days 1.25, the reference set-up −0.02); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.34 (the study's final choice, `s2`, on the same days 1.25, the reference set-up −0.02); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.79 (the study's final choice, `s2`, on the same days −0.06, the reference set-up −1.09); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.05 (the study's final choice, `s2`, on the same days −0.06, the reference set-up −1.09). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.01) | −$2 (−0.13 / −0.29; $15,700; −0.24) | −$1 (−0.60 / −0.54; $2,237; −0.76) | −$17 (−1.00 / −1.61; $42,812; −1.15) | −$3 (−2.03 / −1.57; $4,440; −1.90) |
| `s1` (0.50) | $9 (0.47 / 0.98; $7,670; 0.77) | $0.3 (0.16 / 0.53; $903; 0.49) | **$4 (0.39 / 0.81; $4,015; 0.64)** | $0.01 (0.01 / 0.19; $716; 0.10) |
| `s1b` (0.37) | $6 (0.33 / 1.02; $9,478; 0.75) | −$0.1 (−0.05 / 0.50; $1,481; 0.42) | $0.2 (0.02 / 0.63; $5,197; 0.43) | −$0.3 (−0.31 / −0.10; $842; −0.15) |
| `s2` (0.75), delivered | $18 (0.76 / 0.85; $7,451; 1.06) | $2 (0.73 / 0.76; $756; 1.03) | $2 (0.19 / 0.24; $7,160; 0.42) | $0.4 (0.29 / 0.27; $657; 0.50) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `PriceRocPeriod` 30 → 20, `SL` 210 → 140, `StartTime` 100000 → 110000, `TP` 525 → 420; ES and MES: `PriceRocPeriod` 30 → 20, `SL` 42 → 28, `StartTime` 100000 → 110000, `TP` 105 → 84.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `FlattenAtWindowEnd` true → false, `PriceRocPeriod` 30 → 20, `SL` 210 → 140, `StartTime` 100000 → 110000, `TP` 525 → 300; ES and MES: `FlattenAtWindowEnd` true → false, `PriceRocPeriod` 30 → 20, `SL` 42 → 28, `StartTime` 100000 → 110000, `TP` 105 → 60.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: EndTime=134500, FlattenAtWindowEnd=True, PriceRocPeriod=20, SL=140, StartTime=110000, TP=420, BarMinutes=44 (NQ); EndTime=134500, FlattenAtWindowEnd=True, PriceRocPeriod=20, SL=28, StartTime=110000, TP=84, BarMinutes=44 (ES).
Bars: [28, 36, 44] -> [36, 44, 55, 66] (upper edge, beyond it).

- EndTime: NQ [114500, 124500, 134500], ES [114500, 124500, 134500] (lower edge, beyond it, by the list's step)
- PriceRocPeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- SL: NQ [140, 175, 210], ES [28, 35, 42] (upper edge, beyond it)
- StartTime: NQ [100000, 110000, 120000], ES [100000, 110000, 120000] (clock time, the list's step)
- TP: NQ [420, 525, 630], ES [84, 105, 126] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b06](../optimized-originals/reviews/b06.md), 2026-11-30 23:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 12, 13, 14; corrected or answered since: 3, 14. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,944 settings the neighborhood scores 0.35 and annual selection −0.55/−0.16. Six years were profitable on each mini. Concentration is 133%/152% and doubled costs leave $7.16/$1.38. MES earned about one cent per day before that stress.
