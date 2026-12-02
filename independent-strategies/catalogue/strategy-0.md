# Strategy 0: the author's open-source classes

Written 2026-12-02 11:04 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-0.md`](../../strategies/strategy-0.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 0 B | NQ | Core | live | 113 | 750 | 74.3 | 0.97 | -$1,870 | -$17 | -$6,690 |
| Strategy 0 A | GC | Core | live | 111 | 322 | 72 | 0.86 | -$7,560 | -$68 | -$9,090 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 155, 187). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy0_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

This strategy trades a reversal in the MACD histogram while the MACD average is inside a price band. It can enter either direction during its overnight gold trading window and brackets each entry with a tick target and stop.

- **Entry rule:** At a primary bar close, MACD(Close, 12, 26, 9).Avg[0] must be at least MACDbottom=-1 and at most MACDtop=1. With the latch clear, the strategy submits a short market entry when Diff[0] is at least MACDDifftop=1, Diff[1] is strictly greater than Diff[0] and Direction permits shorts. After checking cumulative profit, it submits a long market entry when the latch is still clear, Diff[0] is at most MACDDiffbottom=-1, Diff[1] is strictly less than Diff[0] and Direction permits longs. Both entries use the current closed bar and the immediately preceding bar.
- **Exits:** SetProfitTarget places a limit target at TP=20 ticks and SetStopLoss a stop-market order at SL=60 ticks. A permitted opposite market entry can reverse an open position. With FlattenAtWindowEnd=true, an outside-window bar close submits a market exit if a position is still open. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform session-close exit.
- **Filters and limits:** EnableTimeFilter=true admits bar timestamps from StartTime=20000 inclusive until EndTime=61500 exclusive on the Central clock. If the start exceeds the end the interval wraps across midnight. Outside the window the method returns before checking the latch or entries. Direction=TradeDir.Both permits both sides, EntriesPerDirection=1 and BarsRequiredToTrade=20. The strategy checks cumulative realized strategy profit after the short test and before the long test. At or above MaxPnl=50000000 or at or below MaxlossPnl=-50000000, it blocks subsequent entries for the lifetime of the instance. The latch itself submits no exit.
- **Size:** EnterShort and EnterLong both pass Quantity=1. The quantity property accepts positive integers.
- **Documented set-up:** The July 2026 Q3/Q4 table lists the GC experiment on 1,000-tick bars from 02:00 through the 06:15 cutoff US Central, long and short. The A source specifies Quantity=1, the MACD settings and tick exits above, and High fill resolution with one-minute bars. Source comments date the move to the wide cumulative limits to July 13 and the widened allowed range for MaxlossPnl to July 16. For the original Strategy 0, the June 2022 release tested 36-range and one-minute bars, and the master sheet documents NQ 52-minute bars. The other July deployment, B, used NQ 1,000-tick bars from 23:30 to 06:15 Central.
- **Needs:** The built-in MACD uses the primary close series and the strategy adds no data series. The documented GC tick chart requires trade-tick history. The source calculates on bar close.
- **Limits:** The name Dailylimitreached can be misleading because the source never resets it at a new session. A short can be submitted on the bar that first trips the latch because the short check runs first. The window exit depends on an outside-window bar close. A primary instrument other than GC produces a warning and trading continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:2-11`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:191-201`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:255-265`, `strategies/strategy-0.md:21-36`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:55-55`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:62-62`, `strategies/strategy-0.md:71-78`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:99-99`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:15-29`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:31-56`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:57-75`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:77-98`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:100-117`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:119-147`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:151-181`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs:183-206`.

**Files.** [`Strategy0_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | GC | 1000 tick | 2026-07-19 to 2026-07-24 | -$400 | 0.33 | $600 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Tick 1000 | 2026-08-13 to 2026-11-13 | 30 | -$790 | -0.79 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): GC 30-minute bars (documented on Tick bars); `MACDtop=1`, `MACDbottom=-1`, `MaxPnl=50000000`, `MaxlossPnl=-50000000`, `SL=60`, `TP=20`, `MACDDifftop=1`, `MACDDiffbottom=-1`, `EnableTimeFilter=true`, `StartTime=20000`, `EndTime=61500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FastPeriod=12`, `SlowPeriod=26`, `SignalPeriod=9`, `DiffLookbackBars=1`.
- **To know before running it:** The author's recipe is for GC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Documented on Tick bars. Needs tick data: the documented GC 1,000-tick chart requires trade ticks. The minute-bar study uses one-minute fill data. For Strategy Analyzer settings discovery, keep the reference text copy with this batch. One semicolon in the MaxlossPnl attribute-line comment is a comma there, allowing the settings reader to see all 14 properties. The compiled reference class is Strategy0_A_Enhanced.
- **Comparison with the author's class:** 258 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.35 against -1.24 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.41 against -1.13). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy0_A_EnhancedOptimized.cs`](../optimized-originals/Strategy0_A_EnhancedOptimized.cs), labeled `Strategy0_A_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 40-minute bars. ES and MES: 40-minute bars, and set `MACDtop=1`, `MACDbottom=-1`, `SL=54`, `TP=25`, `MACDDifftop=1`, `MACDDiffbottom=-1`. **On the micros the settings in account currency are one tenth:** MNQ `MaxPnl=5000000`, `MaxlossPnl=-5000000`; MES `MaxPnl=5000000`, `MaxlossPnl=-5000000` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MACDtop`, `MACDbottom`, `SL`, `TP`, `MACDDifftop`, `MACDDiffbottom` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (190 trades), ES (248 trades).
- **First search:** 1 of its 8 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 3,150 of the 3,150 parameter sets of the 7 runs NinjaTrader had made of the class by then. 1 of them was repeated in NinjaTrader afterwards: 450 of 450 parameter sets identical. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `FlattenAtWindowEnd` true → false, `EndTime` 61500 → 51500, `SL` 60 → 270, `StartTime` 20000 → 0, `TP` 20 → 125, bar period (minutes) 30 → 40.
- **Changed from the reference set-up, ES and MES:** `FlattenAtWindowEnd` true → false, `EndTime` 61500 → 51500, `SL` 60 → 54, `StartTime` 20000 → 0, `TP` 20 → 25, bar period (minutes) 30 → 40.
- **On the micros** these settings are in account currency and are divided by ten: `MaxPnl`, `MaxlossPnl`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 522 | −$8 | −1.39 | −1.84 | 0.56 | $18,380 |
| Optimized (delivered) | NQ | 189 | $7 | 0.39 | −0.12 | 1.21 | $8,384 |
| Reference set-up | MNQ | 520 | −$1 | −1.53 | −1.45 | 0.51 | $2,171 |
| Optimized (delivered) | MNQ | 183 | $1 | 0.37 | −0.16 | 1.19 | $868 |
| Reference set-up | ES | 367 | −$4 | −0.45 | −0.36 | 0.83 | $8,986 |
| Optimized (delivered) | ES | 245 | $4 | 0.42 | 0.83 | 1.20 | $5,858 |
| Reference set-up | MES | 245 | −$1 | −0.56 | −0.57 | 0.80 | $772 |
| Optimized (delivered) | MES | 161 | $0.1 | 0.08 | 0.61 | 1.04 | $625 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$8 → $7 (Sharpe −1.39 → 0.39, since 2024 −1.84 → −0.12); MNQ −$1 → $1 (Sharpe −1.53 → 0.37, since 2024 −1.45 → −0.16); ES −$4 → $4 (Sharpe −0.45 → 0.42, since 2024 −0.36 → 0.83); MES −$1 → $0.1 (Sharpe −0.56 → 0.08, since 2024 −0.57 → 0.61).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $7 → $4; MNQ $1 → $0.3; ES $4 → $1; MES $0.1 → −$0.4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 45%; MNQ 48%; ES 48%; MES 244%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $1,190, 2020 $1,166, 2021 $12,159, 2022 −$1,662, 2023 $2,395, 2024 −$3,677, 2025 $3,806, 2026 −$1,957; ES 2019 $142, 2020 $860, 2021 $3,518, 2022 −$4,798, 2023 $1,768, 2024 $2,301, 2025 $4,771, 2026 −$496.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $54,258, $7 a day); two thirds up to 3 ($163,010, $14 a day); most net result a day at 5 contracts ($271,954, $17 a day); participation limit: not met even by one contract (84.7% of the entries and 51.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $10,967, $1 a day); two thirds up to 5 ($27,523, $2 a day); most net result a day at 8 contracts ($43,959, $3 a day); participation limit: not met even by one contract (40.4% of the entries and 14.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $60,289, $7 a day); two thirds up to 5 ($151,326, $14 a day); most net result a day at 9 contracts ($272,613, $17 a day); participation limit: not met even by one contract (24.1% of the entries and 4.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $3,177, $0.1 a day); two thirds up to 1 ($3,177, $0.1 a day); most net result a day at 1 contract ($3,177, $0.1 a day); participation limit: not met even by one contract (44.1% of the entries and 18.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 1 contract (the last step of the tested ladder before one that is late or cannot be priced in full; 2.2% late there; 96% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($8 a day, Sharpe 0.49), two thirds up to 1 ($8 a day, Sharpe 0.49); ES: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.0% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($11 a day, Sharpe 0.40), two thirds up to 6 ($18 a day, Sharpe 0.32).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.35 against −1.24 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.41 and −1.13): on NQ 0.57 over the whole history and −0.21 for 2024-26 (reference set-up: −1.29 and −1.83), on ES 0.39 and 0.88 (−0.70 and −0.71), on MNQ 0.59 and −0.33 (−1.64 and −1.92), on MES 0.20 and 0.68 (−0.87 and −0.94). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$376 together and 2024 to 2026 net $480. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.16 on NQ and −0.05 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.58 and 0.58 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1b` scores 0.26 on the final comparison (delivered: 0.35). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets nothing on NQ (strict size zero) and $0.5 a day on ES with 1 contract; the delivered settings net nothing on NQ (strict size zero) and nothing on ES (strict size zero). Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EndTime` 51500 (the smallest value tested).
- Candidate `s1` scored 0.28. It is the study's choice over the whole grid.
- Candidate `s1b` (the capacity alternative) scored 0.26. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored −0.03. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (delivered) scored 0.35. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.05 (the study's final choice, `s2`, on the same days 0.58, the reference set-up −1.55); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.16 (the study's final choice, `s2`, on the same days 0.58, the reference set-up −1.55); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.06 (the study's final choice, `s2`, on the same days 0.58, the reference set-up −0.58); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.05 (the study's final choice, `s2`, on the same days 0.58, the reference set-up −0.58). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.24) | −$8 (−1.39 / −1.84; $18,380; −1.56) | −$1 (−1.53 / −1.45; $2,171; −1.78) | −$4 (−0.45 / −0.36; $8,986; −0.71) | −$1 (−0.56 / −0.57; $772; −0.91) |
| `s1` (0.28) | $7 (0.48 / 0.13; $7,953; 0.52) | **$1 (0.55 / 0.07; $772; 0.57)** | $1 (0.17 / 0.11; $4,135; 0.11) | −$0.1 (−0.08 / −0.06; $444; −0.10) |
| `s1b` (0.26) | **$8 (0.53 / 0.11; $7,520; 0.42)** | **$1 (0.53 / 0.02; $771; 0.32)** | $0.5 (0.06 / 0.71; $8,122; 0.33) | −$0.3 (−0.39 / 0.46; $854; −0.03) |
| `s1h` (-0.03) | $3 (0.30 / −0.12; $6,724; 0.25) | $0.4 (0.37 / −0.08; $625; 0.32) | $0.1 (0.01 / −0.19; $6,138; −0.11) | −$0.3 (−0.51 / −0.44; $696; −0.56) |
| `s2` (0.35), delivered | $7 (0.39 / −0.12; $8,384; 0.18) | $1 (0.37 / −0.16; $868; 0.13) | $4 (0.42 / 0.83; $5,858; 0.63) | $0.1 (0.08 / 0.61; $625; 0.44) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `EndTime` 51500 → 61500, `SL` 270 → 240, `StartTime` 0 → 10000, `TP` 125 → 100, bar period (minutes) 40 → 52; ES and MES: `EndTime` 51500 → 61500, `SL` 54 → 48, `StartTime` 0 → 10000, `TP` 25 → 20, bar period (minutes) 40 → 52.
- Candidate `s1h`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `FlattenAtWindowEnd` false → true, `EndTime` 51500 → 61500, `SL` 270 → 240, `StartTime` 0 → 10000, `TP` 125 → 100, bar period (minutes) 40 → 52; ES and MES: `FlattenAtWindowEnd` false → true, `EndTime` 51500 → 61500, `SL` 54 → 48, `StartTime` 0 → 10000, `TP` 25 → 20, bar period (minutes) 40 → 52.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1800 sets per market.

First-grid choice: EndTime=61500, FlattenAtWindowEnd=False, SL=240, StartTime=10000, TP=100, BarMinutes=52 (NQ); EndTime=61500, FlattenAtWindowEnd=False, SL=48, StartTime=10000, TP=20, BarMinutes=52 (ES).
Bars: [27, 30, 40, 52] -> [40, 52, 65, 78] (upper edge, beyond it).

- EndTime: NQ [51500, 61500, 71500], ES [51500, 61500, 71500] (clock time, the list's step)
- SL: NQ [210, 240, 270], ES [42, 48, 54] (refined: half-gaps)
- StartTime: NQ [0, 10000], ES [0, 10000] (lower edge, beyond it, by the list's step)
- TP: NQ [100, 125, 150], ES [20, 25, 30] (upper edge, beyond it)

Sets per market per bar period: 54; per market: 216.

</details>

**Capacity alternative** (candidate `s1b`, score 0.26; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `EndTime` 51500 → 61500, `SL` 270 → 300, `StartTime` 0 → 20000, `TP` 125 → 100.
- **To get it from the delivered settings, ES and MES (after the ES settings of the class file's header are entered):** `EndTime` 51500 → 61500, `SL` 54 → 60, `StartTime` 0 → 20000, `TP` 25 → 20.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 189 | $7 | 0.39 | −0.12 | 1.21 | $8,384 |
| Capacity alternative | NQ | 174 | $8 | 0.53 | 0.11 | 1.32 | $7,520 |
| Delivered | MNQ | 183 | $1 | 0.37 | −0.16 | 1.19 | $868 |
| Capacity alternative | MNQ | 170 | $1 | 0.53 | 0.02 | 1.33 | $771 |
| Delivered | ES | 245 | $4 | 0.42 | 0.83 | 1.20 | $5,858 |
| Capacity alternative | ES | 209 | $0.5 | 0.06 | 0.71 | 1.03 | $8,122 |
| Delivered | MES | 161 | $0.1 | 0.08 | 0.61 | 1.04 | $625 |
| Capacity alternative | MES | 127 | −$0.3 | −0.39 | 0.46 | 0.82 | $854 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $46,794, $8 a day); two thirds up to 5 ($235,585, $27 a day); most net result a day at 9 contracts ($426,361, $32 a day); participation limit: not met even by one contract (81.0% of the entries and 46.2% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $9,473, $1 a day); two thirds up to 7 ($33,236, $4 a day); most net result a day at 20 contracts ($95,964, $6 a day); participation limit: not met even by one contract (32.4% of the entries and 19.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $26,861, $0.5 a day); two thirds up to 1 ($26,861, $0.5 a day); most net result a day at 1 contract ($26,861, $0.5 a day); participation limit: up to 1 contract (4.8% of the entries and 2.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (33.9% of the entries and 11.8% of those exits exceed it at one contract).
- Of the capacity alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `SL` 300 (the largest value tested); `TP` 100 (the largest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.18 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.57, the reference set-up −1.55); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.34 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.57, the reference set-up −1.55); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.81 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.30, the reference set-up −0.58); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.56 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.30, the reference set-up −0.58). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

- **Independent review** ([b11](../optimized-originals/reviews/b11.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 9; corrected or answered since: 5, 9. The reviewer on the weight of the evidence (figures as they were on that day): The 1,800 sets include a 900-set restricted study. The neighborhood scored 0.17 and walk-forward 0.34/−0.56. Both minis gained in five/eight years. ES’s best 5% supplied 93% of net and doubled costs turn $1.13/day into −$0.71. MES already loses.


### `Strategy0_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

Fades a turning MACD histogram while the MACD signal line is inside a narrow band. The NQ deployment uses an overnight Central-time window and brackets entries with a tick target and stop.

- **Entry rule:** Calculate=Calculate.OnBarClose. MACD(Close, 12, 26, 9) supplies Avg and Diff. Both entries require MACDbottom <= Avg[0] <= MACDtop and a clear P&L latch. The short test runs first. If Diff[0] >= MACDDifftop and Diff[1] > Diff[0], and Direction allows shorts, EnterShort(Quantity, "") submits a market order. After the latch check, if Diff[0] <= MACDDiffbottom and Diff[1] < Diff[0], and Direction allows longs, EnterLong(Quantity, "") submits a market order. Each slope comparison uses the current and previous bars' histogram values. The strategy can submit an entry while holding a position.
- **Exits:** SetProfitTarget and SetStopLoss attach a limit target at TP=20 ticks and a stop-market order at SL=60 ticks, with the simulated-stop argument false. The managed opposite entry can reverse a position. With FlattenAtWindowEnd=true, an outside-window bar close submits ExitLong or ExitShort at market if still holding. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session-close handling. The P&L latch itself sends no exit.
- **Filters and limits:** MACDbottom=-1, MACDtop=1, MACDDifftop=1 and MACDDiffbottom=-1. The strategy processes only BarsInProgress 0, checks CurrentBars[0] >= 1 and sets BarsRequiredToTrade=20. EnableTimeFilter=true, StartTime=233000 and EndTime=61500 use the platform clock. A bar at the start qualifies and one at the end does not. Overnight windows wrap across midnight. Only inside the window, after checking the short but before checking the long, cumulative realized strategy profit >= MaxPnl=50000000 or <= MaxlossPnl=-50000000 sets Dailylimitreached. The source never clears the latch within the instance.
- **Size:** Quantity=1 and Direction=TradeDir.Both. Both entries pass Quantity, with EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Position size has no P&L adjustment.
- **Documented set-up:** The July 2026 Q3/Q4 table lists experiment 42 on NQ 1,000-tick bars from 23:30 to 06:15 US Central. The B source has the same hours and series in its header and defaults to High resolution with one-minute fills, Slippage=0. The forward-test roster identifies Strategy 0 B on NQ and gives July 27 as its start. The June 2022 base strategy article includes 36-range and one-minute examples, and the equity futures master table includes a 52-minute NQ row for Strategy 0.
- **Needs:** Uses NinjaTrader's MACD on primary Close and the built-in strategy P&L series. The source calls no custom indicator or AddDataSeries. Building the documented 1,000-tick primary bars requires tick data.
- **Limits:** Despite the variable name Dailylimitreached, there is no daily reset. At a newly breached limit the short check can already have submitted an order before the long check is blocked. The instrument-name check prints a warning on other markets and leaves trading enabled. Bar timestamps determine when the window-end flatten can be submitted.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:2-5`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:25-31`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:170-179`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:255-265`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `strategies/strategy-0.md:30-37`, `forwardtest/members.md:1381-1381`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:62-62`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:99-99`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:15-23`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:29-57`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:58-88`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:91-117`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:119-147`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:150-181`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs:183-206`.

**Files.** [`Strategy0_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy0_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 1000 tick | 2026-07-19 to 2026-07-24 | -$200 | 0.33 | $300 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1000 | 2026-08-13 to 2026-11-13 | 38 | -$920 | -1.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 52-minute bars (documented on Tick bars); `MACDtop=1`, `MACDbottom=-1`, `MaxPnl=50000000`, `MaxlossPnl=-50000000`, `SL=60`, `TP=20`, `MACDDifftop=1`, `MACDDiffbottom=-1`, `EnableTimeFilter=true`, `StartTime=233000`, `EndTime=61500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DiffLookbackBars=1`.
- **To know before running it:** Documented on Tick bars. Needs tick data: the documented 1,000-tick chart requires tick history. The minute study uses primary minute bars and one-minute fills. The earlier 52-minute base-strategy test used one-tick fills. The B source specifies High resolution with one-minute fills, which the minute-bar study also uses. The non-NQ instrument warning only prints a message. The shared property reader omits MaxlossPnl at installed source line 163. The entry uses a token-identical batch-local mirror for queue metadata. The comparison runs the installed Strategy0_B_Enhanced class.
- **Comparison with the author's class:** 125 identical trades on NQ, 52-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score -0.02 against -0.53 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.09 against -0.47). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy0_B_EnhancedOptimized.cs`](../optimized-originals/Strategy0_B_EnhancedOptimized.cs), labeled `Strategy0_B_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 52-minute bars. ES and MES: 52-minute bars, and set `SL=25`, `TP=8`. **On the micros the settings in account currency are one tenth:** MNQ `MaxPnl=5000000`, `MaxlossPnl=-5000000`; MES `MaxPnl=5000000`, `MaxlossPnl=-5000000` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `SL`, `TP` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (233 trades), ES (225 trades).
- **First search:** 2 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 2,592 of the 2,592 parameter sets of the 4 runs NinjaTrader had made of the class by then. 2 of them were repeated in NinjaTrader afterwards: 1,296 of 1,296 parameter sets identical. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `FlattenAtWindowEnd` true → false, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 26 → 22, `SL` 60 → 125, `TP` 20 → 38.
- **Changed from the reference set-up, ES and MES:** `FlattenAtWindowEnd` true → false, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 26 → 22, `SL` 60 → 25, `TP` 20 → 8.
- **On the micros** these settings are in account currency and are divided by ten: `MaxPnl`, `MaxlossPnl`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 123 | −$1 | −0.44 | −0.29 | 0.73 | $2,993 |
| Optimized (delivered) | NQ | 226 | $1 | 0.17 | 1.03 | 1.09 | $4,329 |
| Reference set-up | MNQ | 108 | −$0.1 | −0.57 | −0.03 | 0.65 | $387 |
| Optimized (delivered) | MNQ | 216 | −$0.05 | −0.07 | 0.43 | 0.96 | $530 |
| Reference set-up | ES | 234 | −$3 | −0.40 | −0.50 | 0.81 | $9,145 |
| Optimized (delivered) | ES | 225 | −$2 | −0.37 | −0.27 | 0.79 | $4,527 |
| Reference set-up | MES | 156 | −$1 | −0.73 | −0.65 | 0.69 | $909 |
| Optimized (delivered) | MES | 173 | −$0.2 | −0.41 | −0.77 | 0.79 | $406 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$1 → $1 (Sharpe −0.44 → 0.17, since 2024 −0.29 → 1.03); MNQ −$0.1 → −$0.05 (Sharpe −0.57 → −0.07, since 2024 −0.03 → 0.43); ES −$3 → −$2 (Sharpe −0.40 → −0.37, since 2024 −0.50 → −0.27); MES −$1 → −$0.2 (Sharpe −0.73 → −0.41, since 2024 −0.65 → −0.77).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $1 → −$2; MNQ −$0.05 → −$0.5; ES −$2 → −$4; MES −$0.2 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 108%; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$377, 2020 $88, 2021 −$1,182, 2022 −$310, 2023 −$331, 2024 $317, 2025 $2,520, 2026 $1,557; ES 2019 −$525, 2020 −$1,648, 2021 −$485, 2022 $547, 2023 $38, 2024 $41, 2025 −$1,422, 2026 $360.
- **Trades opened and closed at one time stamp**, that is inside a minute (the fill resolution of the runs), whose order of prices the back-test has to assume (recorded result of the whole run before costs; an exit at the session's close that carries the time of its last tick is not among them): NQ 4% of 233 trades, $1,900 (all other trades $5,840); MNQ 5% of 219 trades, $190 (all other trades $561); ES 8% of 225 trades, $1,288 (all other trades $50); MES 9% of 178 trades, $119 (all other trades $218). Their winners, followed through the one-minute prices: the exit price trades after the entry (a target is traded through by at least a tick) and the stop (its distance in the run's own stop exits; a run without one has none to check) is not reached before it for NQ 10 of 10; MNQ 10 of 10; ES 16 of 16; MES 15 of 15. How much of a resting target would have been filled is not answered by this.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $21,289, $1 a day); two thirds up to 1 ($21,289, $1 a day); most net result a day at 1 contract ($21,289, $1 a day); participation limit: not met even by one contract (85.8% of the entries and 79.4% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (56.9% of the entries and 48.5% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (33.8% of the entries and 10.4% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (50.3% of the entries and 32.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 1 contract (the last step of the tested ladder before one that is late or cannot be priced in full; 6.9% late there; 90% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($1 a day, Sharpe 0.20), two thirds up to 1 ($1 a day, Sharpe 0.20); ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −0.02 against −0.53 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.09 and −0.47): on NQ 0.16 over the whole history and 1.02 for 2024-26 (reference set-up: −0.38 and −0.53), on ES −0.54 and −0.27 (−0.36 and −0.60), on MNQ 0.16 and 0.44 (−0.56 and −0.28), on MES −0.43 and −0.69 (−0.82 and −0.72). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $2,283 on NQ and −$3,094 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.68 on NQ and −0.62 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.35 and −0.25 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.56. In 56% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Candidate `s1` scored −0.53. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.64. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored −0.64. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (delivered) scored −0.02. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.92 (the study's final choice, `s2`, on the same days 0.35, the reference set-up −0.66); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.68 (the study's final choice, `s2`, on the same days 0.35, the reference set-up −0.66); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −1.11 (the study's final choice, `s2`, on the same days −0.25, the reference set-up −0.38); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.62 (the study's final choice, `s2`, on the same days −0.25, the reference set-up −0.38). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.53) | −$1 (−0.44 / −0.29; $2,993; −0.45) | −$0.1 (−0.57 / −0.03; $387; −0.42) | −$3 (−0.40 / −0.50; $9,145; −0.48) | −$1 (−0.73 / −0.65; $909; −0.77) |
| `s1` (-0.53) | −$1 (−0.21 / 0.61; $4,989; 0.09) | −$0.2 (−0.30 / 0.55; $552; 0.00) | −$3 (−0.87 / −0.96; $6,590; −0.91) | −$0.5 (−1.18 / −1.44; $600; −1.28) |
| `s1b` (-0.64) | −$2 (−0.39 / −0.52; $4,796; −0.29) | −$0.2 (−0.45 / −0.60; $502; −0.40) | −$3 (−0.74 / −0.74; $6,393; −0.68) | −$0.5 (−1.26 / −1.33; $660; −1.19) |
| `s1h` (-0.64) | −$2 (−0.35 / −0.52; $4,199; −0.27) | −$0.2 (−0.47 / −0.60; $480; −0.42) | −$3 (−0.73 / −0.74; $6,277; −0.68) | −$0.5 (−1.26 / −1.33; $660; −1.19) |
| `s2` (-0.02), delivered | $1 (0.17 / 1.03; $4,329; 0.59) | −$0.05 (−0.07 / 0.43; $530; 0.30) | −$2 (−0.37 / −0.27; $4,527; −0.41) | −$0.2 (−0.41 / −0.77; $406; −0.56) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `MacdSlowPeriod` 22 → 26, `SL` 125 → 100, `TP` 38 → 30; ES and MES: `MacdSlowPeriod` 22 → 26, `SL` 25 → 20, `TP` 8 → 6.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `StartTime` 233000 → 213000, `MacdSlowPeriod` 22 → 34, `SL` 125 → 100, `TP` 38 → 30; ES and MES: `StartTime` 233000 → 213000, `MacdSlowPeriod` 22 → 34, `SL` 25 → 20, `TP` 8 → 6.
- Candidate `s1h`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `FlattenAtWindowEnd` false → true, `StartTime` 233000 → 213000, `MacdSlowPeriod` 22 → 34, `SL` 125 → 100, `TP` 38 → 30; ES and MES: `FlattenAtWindowEnd` false → true, `StartTime` 233000 → 213000, `MacdSlowPeriod` 22 → 34, `SL` 25 → 20, `TP` 8 → 6.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: EndTime=61500, FlattenAtWindowEnd=False, MacdFastPeriod=16, MacdSlowPeriod=26, SL=100, StartTime=233000, TP=30, BarMinutes=52 (NQ); EndTime=61500, FlattenAtWindowEnd=False, MacdFastPeriod=16, MacdSlowPeriod=26, SL=20, StartTime=233000, TP=6, BarMinutes=52 (ES).
Bars: [32, 52, 84] -> [32, 42, 52, 62, 68, 84] (refined: half-gaps (neighbours and midpoints)).

- EndTime: NQ [61500, 81500, 101500], ES [61500, 81500, 101500] (upper edge, beyond it, by the list's step)
- MacdFastPeriod: NQ [16, 20, 24], ES [16, 20, 24] (upper edge, beyond it)
- MacdSlowPeriod: NQ [22, 26, 30], ES [22, 26, 30] (refined: half-gaps)
- SL: NQ [100, 125, 150], ES [20, 25, 30] (upper edge, beyond it)
- StartTime: NQ [233000], ES [233000] (upper edge, beyond it, by the list's step)
- TP: NQ [30, 38, 46], ES [6, 8, 10] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 1458.

</details>

- **Independent review** ([b11](../optimized-originals/reviews/b11.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 9; corrected or answered since: 5, 9. The reviewer on the weight of the evidence (figures as they were on that day): The 1,944 settings include a 972-set restricted study. The neighborhood scored −0.46 and walk-forward −0.63/−1.34. All four delivered markets lost money, including every ES year. Scores of **−0.525424 versus −0.531922** both print −0.53. Removing one calendar year at a time changes the winner in five of eight checks. Doubled costs leave −$3.65/−$5.57 on the minis.


### `Strategy0`

*Version:* the author's release.

With the MACD signal line inside its band, Strategy 0 sells short when the histogram falls from the previous bar while at or above its upper threshold and goes long when it rises while at or below its lower threshold. A cumulative realized P&L threshold blocks further entries, and each entry has a tick-based stop and target.

- **Entry rule:** At each primary bar close, both sides require MACDbottom ≤ MACD1.Avg[0] ≤ MACDtop and an open P&L gate. The strategy first submits an EnterShort market order if MACD1.Diff[0] ≥ MACDDifftop and MACD1.Diff[1] > MACD1.Diff[0]. After checking the P&L limits, it submits an EnterLong market order if MACD1.Diff[0] ≤ MACDDiffbottom and MACD1.Diff[1] < MACD1.Diff[0]. An accepted opposite-side order can reverse the position.
- **Exits:** At data load, the strategy configures SetProfitTarget and SetStopLoss for all entry signals. An entry execution triggers a limit target at TP=20 ticks and a non-simulated stop-market order at SL=60 ticks by default. StopTargetHandling=StopTargetHandling.PerEntryExecution. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable platform session-close exits. Reaching a P&L limit blocks entries without submitting a liquidation order.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The source processes BarsInProgress 0 once CurrentBars[0] ≥ 1. Defaults are MACDtop=1, MACDbottom=-1, MACDDifftop=1 and MACDDiffbottom=-1. Dailylimitreached=false initially. It becomes true when cumulative realized strategy P&L is at or above MaxPnl=50 or at or below MaxlossPnl=-1000. There is no session reset or intraday clock filter.
- **Size:** Both managed market entry calls use Convert.ToInt32(DefaultQuantity). The post describes trading one contract. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Documented set-up:** The June 2022 release describes restarting the strategy at the start of each session. Tests 1–5 use 36-range bars with MACDtop 1, MACDbottom −1 and a −$1,000 loss limit. Test 1 uses a $50 profit cap, 250-tick stop, 20-tick target and histogram thresholds +1/−1. Tests 2 and 3 change the stop to 60 and 100 ticks. Test 4 restores the 250-tick stop and changes the histogram thresholds to +2/−2. Test 5 retains both changes and raises the profit cap to $200. Test 6 uses one-minute bars, a $1,000 profit cap, −$1,000 loss limit, 60-tick stop, 30-tick target and +2/−2 histogram thresholds. NQ is inferred from the post’s table heading and tick-dollar example. The July 2026 forward-test table lists 1,000-tick bars for both deployments, 02:00–06:15 Central on GC and 23:30–06:15 Central on NQ.
- **Needs:** One built-in MACD(Close, 12, 26, 9) supplies the smoothed signal line Avg and histogram Diff. Diff equals the MACD line less its signal line. The download includes the platform MACD source. The strategy adds no secondary data series. Its High historical order-fill resolution uses one-minute data.
- **Limits:** The release calls the P&L gate daily and describes manual restarts. In a continuous run it remains latched after a threshold is reached. On the triggering bar a qualifying short can be submitted before the latch changes, while the long check occurs after it. A later master-sheet row labels NQ 52-minute bars as Strategy 0 but repeats the nine inputs and the full result row for Strategy 45c. Those inputs cannot be mapped reliably to the eight settings in this release.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs:25-81`, `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs:85-120`, `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs:122-169`, `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Indicators/@MACD.cs:45-58`, `downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Indicators/@MACD.cs:77-101`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:2-5`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:22-31`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:39-43`, `data/ocr/0923721e4d643cf1fadb954daef23dab32663d687e549b929d9c9e3a24b68706.txt:1-1`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:77-89`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:147-151`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:167-179`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:191-201`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:207-217`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:223-233`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:239-249`, `content/strategy-descriptions/2022-06-03-automated-trading-strategy-0/index.md:255-265`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:86-86`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:99-99`, `strategies/strategy-0.md:19-37`, `strategies/strategy-0.md:71-78`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:55-55`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:62-62`.

**Files.** [`Strategy0.cs`](../../downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Strategies/Strategy0.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-0__1bVMQfccmRv0dIcqe4V7ZVkB93MGxThLp/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 52 minute | 2021-12-01 to 2022-12-01 | $47,105 | 5.38 | -$2,730 | 28 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:99` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 1 | $90 | 1.93 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `MACDtop=1`, `MACDbottom=-1`, `MaxPnl=1000`, `MaxlossPnl=-1000`, `SL=60`, `TP=30`, `MACDDifftop=2`, `MACDDiffbottom=-2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DiffLookbackBars=1`.
- **To know before running it:** The cumulative P&L entry latch persists across sessions. A continuous test can stop entering early. The published tests restarted each session. The later NQ 52-minute row exactly repeats Strategy 45c and cannot supply parameters for this class. The later master sheet specifies one-tick historical pricing. The June Test 6 release gives the primary period only. The study uses High one-minute fills, and the data source's tick history starts in late November 2025.
- **Comparison with the author's class:** 16 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** no candidate qualified for the final comparison, so none beat the author's reference set-up (score -0.12); the delivered class has the author's documented settings as its defaults. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, ES and MES and over the whole history and 2024 to 2026.
- **Delivered class:** [`Strategy0Optimized.cs`](../optimized-originals/Strategy0Optimized.cs), labeled `Strategy0Optimized`; its defaults are the settings for NQ and MNQ on 1-minute bars. ES and MES: 1-minute bars, the same settings. **On the micros the settings in account currency are one tenth:** MNQ `MaxPnl=100`, `MaxlossPnl=-100`; MES `MaxPnl=100`, `MaxlossPnl=-100` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (16 trades), ES (21 trades).
- **First search:** 2 of its 4 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 192 of the 192 parameter sets of the 2 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **On the micros** these settings are in account currency and are divided by ten: `MaxPnl`, `MaxlossPnl`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up (delivered) | NQ | n/a: the cost model could price none of its 16 trades | | | | | |
| Reference set-up (delivered) | MNQ | n/a: the cost model could price none of its 7 trades | | | | | |
| Reference set-up (delivered) | ES | 21 | $0.3 | 0.16 | 0.00 | 1.40 | $1,201 |
| Reference set-up (delivered) | MES | 1 | −$0.1 | −0.44 | 0.00 | 0.00 | $79 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): ES $0.3 → $0.1; MES −$0.1 → −$0.1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): ES 109%; MES no profit.
- **Net result by year** (one contract, after modeled costs): ES 2019 −$62, 2020 $728, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $0, 2026 $0.
- **Trades opened and closed at one time stamp**, that is inside a minute (the fill resolution of the runs), whose order of prices the back-test has to assume (recorded result of the whole run before costs; an exit at the session's close that carries the time of its last tick is not among them): NQ 6% of 16 trades, −$300 (all other trades $1,350); ES 5% of 21 trades, $375 (all other trades $750). Their winners, followed through the one-minute prices: the exit price trades after the entry (a target is traded through by at least a tick) and the stop (its distance in the run's own stop exits; a run without one has none to check) is not reached before it for ES 1 of 1. How much of a resting target would have been filled is not answered by this.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: not available
  - MNQ: not available
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $6,339, $0.3 a day); two thirds up to 4 ($25,328, $1 a day); most net result a day at 7 contracts ($44,357, $1 a day); participation limit: up to 2 contracts (0.0% of the entries and 0.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 14 contracts (0.0% of the entries and 0.0% of those exits exceed it at one contract).

**Delivered: the reference set-up. There is no candidate.** No set of the first grid makes three trades a year on NQ and on ES: the class stops entering for good once its cumulative profit or loss passes a limit (the author restarted it every session), so over the eight years the 192 sets make between 1 and 261 trades on NQ and between 1 and 33 on ES. Nothing can be chosen from so few trades. The reference set-up scores −0.12. **This strategy stops trading in the back-test:** the reference set-up enters its last trade on NQ on 2019-01-09 and on ES on 2020-03-06 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists).

- **Independent review** ([b13](../optimized-originals/reviews/b13.md), 2026-12-01 03:35; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 7, 13; corrected or answered since: 7, 13. The reviewer on the weight of the evidence (figures as they were on that day): Across 192 pairs, the largest count on the less active mini was 23, below even the relaxed three-per-252-sessions minimum of 25 over this history. ES averaged **+$0.33** at base costs and **+$0.10** doubled. One priced MES trade and no priced Nasdaq trades cannot support a cost or robustness comparison.
