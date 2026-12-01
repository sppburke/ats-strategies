# Strategy 54: the author's open-source classes

Written 2026-12-01 09:54 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-54.md`](../../strategies/strategy-54.md).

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
- **Result:** optimized settings delivered (candidate `s1`): score 0.50 against -1.01 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.71 against -0.70). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy54_EnhancedOptimized.cs`](../optimized-originals/Strategy54_EnhancedOptimized.cs), labeled `Strategy54_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 44-minute bars. ES and MES: 44-minute bars, and set `SL=28`, `TP=84`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `SL`, `TP` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (230 trades), ES (242 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 154500 → 134500, `PriceRocPeriod` 14 → 20, `SL` 100 → 140, `StartTime` 130000 → 110000, `TP` 300 → 420, bar period (minutes) 28 → 44.
- **Changed from the reference set-up, ES and MES:** `EndTime` 154500 → 134500, `PriceRocPeriod` 14 → 20, `SL` 100 → 28, `StartTime` 130000 → 110000, `TP` 300 → 84, bar period (minutes) 28 → 44.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 382 | −$2 | −0.13 | −0.29 | 0.95 | $15,700 |
| Optimized (delivered) | NQ | 226 | $9 | 0.47 | 0.98 | 1.26 | $7,670 |
| Reference set-up | MNQ | 363 | −$1 | −0.60 | −0.54 | 0.80 | $2,237 |
| Optimized (delivered) | MNQ | 213 | $0.3 | 0.16 | 0.53 | 1.08 | $903 |
| Reference set-up | ES | 418 | −$17 | −1.00 | −1.61 | 0.65 | $42,812 |
| Optimized (delivered) | ES | 237 | $4 | 0.39 | 0.81 | 1.20 | $4,015 |
| Reference set-up | MES | 241 | −$3 | −2.03 | −1.57 | 0.41 | $4,440 |
| Optimized (delivered) | MES | 162 | $0.01 | 0.01 | 0.19 | 1.00 | $716 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$2 → $9 (Sharpe −0.13 → 0.47, since 2024 −0.29 → 0.98); MNQ −$1 → $0.3 (Sharpe −0.60 → 0.16, since 2024 −0.54 → 0.53); ES −$17 → $4 (Sharpe −1.00 → 0.39, since 2024 −1.61 → 0.81); MES −$3 → $0.01 (Sharpe −2.03 → 0.01, since 2024 −1.57 → 0.19).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $9 → $7; MNQ $0.3 → −$0.05; ES $4 → $1; MES $0.01 → −$0.5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 133%; MNQ 372%; ES 152%; MES 8660%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$664, 2020 $407, 2021 $2,169, 2022 $1,259, 2023 −$149, 2024 $7,961, 2025 $4,369, 2026 $3,538; ES 2019 −$1,648, 2020 $2,110, 2021 $2,124, 2022 $102, 2023 −$1,018, 2024 $1,893, 2025 $2,909, 2026 $1,707.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $123,992, $17 a day); two thirds up to 5 ($310,361, $33 a day); most net result a day at 12 contracts ($744,038, $46 a day); participation limit: up to 2 contracts (2.2% of the entries and 2.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $6,069, $0.3 a day); two thirds up to 2 ($12,141, $0.5 a day); most net result a day at 3 contracts ($18,230, $1 a day); participation limit: up to 1 contract (4.7% of the entries and 4.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $64,891, $7 a day); two thirds up to 7 ($227,041, $20 a day); most net result a day at 18 contracts ($583,325, $29 a day); participation limit: up to 8 contracts (0.0% of the entries and 0.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $3,542, $0.01 a day); two thirds up to 1 ($3,542, $0.01 a day); most net result a day at 1 contract ($3,542, $0.01 a day); participation limit: up to 4 contracts (0.6% of the entries and 0.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 15 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.6% late there; 94% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 10 ($73 a day, Sharpe 0.41), two thirds up to 15 ($92 a day, Sharpe 0.34); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 3.4% late there; 92% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 10 ($40 a day, Sharpe 0.44), two thirds up to 25 ($76 a day, Sharpe 0.33).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.50 against −1.01 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.71 and −0.70): on NQ 0.42 over the whole history and 1.12 for 2024-26 (reference set-up: −0.08 and −0.40), on ES 0.33 and 0.96 (−0.63 and −1.68), on MNQ 0.25 and 0.73 (−0.78 and −0.75), on MES −0.07 and 0.26 (−2.17 and −1.63). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$137 together and 2024 to 2026 net $148. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.55 on NQ and −0.16 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.63 and 0.47 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EndTime` 134500 (the smallest value tested); `PriceRocPeriod` 20 (the largest value tested); `SL` 140 (the largest value tested); `TP` 420 (the largest value tested); `BarMinutes` 44 (the largest value tested).
- Candidate `s1` (delivered) scored 0.50. It is the study's choice over the whole grid. The choice of the grid's cash-hours sets is this same set, so candidate `s1c` is this candidate and has no run of its own.
- Candidate `s1b` scored 0.37. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.09 (the study's final choice, `s1`, on the same days 0.63, the reference set-up −0.02); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.55 (the study's final choice, `s1`, on the same days 0.63, the reference set-up −0.02); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.49 (the study's final choice, `s1`, on the same days 0.47, the reference set-up −1.09); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.16 (the study's final choice, `s1`, on the same days 0.47, the reference set-up −1.09). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.01) | −$2 (−0.13 / −0.29; $15,700; −0.24) | −$1 (−0.60 / −0.54; $2,237; −0.76) | −$17 (−1.00 / −1.61; $42,812; −1.15) | −$3 (−2.03 / −1.57; $4,440; −1.90) |
| `s1` (0.50), delivered | $9 (0.47 / 0.98; $7,670; 0.77) | $0.3 (0.16 / 0.53; $903; 0.49) | $4 (0.39 / 0.81; $4,015; 0.64) | $0.01 (0.01 / 0.19; $716; 0.10) |
| `s1b` (0.37) | $6 (0.33 / 1.02; $9,478; 0.75) | −$0.1 (−0.05 / 0.50; $1,481; 0.42) | $0.2 (0.02 / 0.63; $5,197; 0.43) | −$0.3 (−0.31 / −0.10; $842; −0.15) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `FlattenAtWindowEnd` true → false, `TP` 420 → 300; ES and MES: `FlattenAtWindowEnd` true → false, `TP` 84 → 60.

- **Independent review** ([b06](../optimized-originals/reviews/b06.md), 2026-11-30 23:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 12, 13, 14; corrected or answered since: 3, 14. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,944 settings the neighborhood scores 0.35 and annual selection −0.55/−0.16. Six years were profitable on each mini. Concentration is 133%/152% and doubled costs leave $7.16/$1.38. MES earned about one cent per day before that stress.
