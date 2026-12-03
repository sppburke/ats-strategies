# Strategy 15c: the author's open-source classes

Written 2026-12-01 09:47 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 15 C | NQ | Observe | armed | 114 | 9 | 22.2 | 0.23 | -$24,695 | -$217 | -$31,660 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 225). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. The book identifies the deployment by strategy number and variant. It does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy15c_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 15c looks for a stochastic crossing and a MACD crossing on the same bar, with the MACD signal line moving in the trade direction. It uses a morning entry window and can exit on an opposite MACD cross, outside the window or at session close.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy evaluates MACD(Close, 12, 26, 9) and DoubleStochasticsinput(MACD1.Diff, 10) on the primary series. In the session, a long requires CrossAbove(DoubleStochasticsinput1, DSbottom, 1), MACD1.Avg[1] < MACD1.Avg[0], CrossAbove(MACD1.Default, MACD1.Avg, 1) and Direction != TradeDir.Short. A short requires CrossBelow(DoubleStochasticsinput1, DStop, 1), MACD1.Avg[1] > MACD1.Avg[0], CrossBelow(MACD1.Default, MACD1.Avg, 1) and Direction != TradeDir.Long. Each branch submits a managed market entry for Quantity.
- **Exits:** Inside the window, after checking both entries, CrossAbove(MACD1.Default, MACD1.Avg, 1) submits ExitShort and CrossBelow(MACD1.Default, MACD1.Avg, 1) submits ExitLong, each as a market order for Quantity. On a bar close outside the window, FlattenAtWindowEnd=true submits ExitLong for a long position or ExitShort for a short position, each for Quantity. The outside-window branch then returns, even when flattening is off. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no price stop or target.
- **Filters and limits:** BarsInProgress != 0 or CurrentBars[0] < 1 returns immediately. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. With EnableTimeFilter=true, StartTime=71500 and EndTime=91500, the current bar timestamp passes when now >= StartTime && now < EndTime. The overnight branch uses now >= StartTime || now < EndTime when StartTime > EndTime. Disabling the filter passes every time. DSbottom=10 and DStop=90 set the crossing thresholds. Direction=TradeDir.Both allows either direction.
- **Size:** Quantity=1 is passed to each market entry and, through Convert.ToInt32(Quantity), to each explicit exit. The quantity property accepts positive integers.
- **Documented set-up:** The July 2026 Q3/Q4 forward-test table and the Enhanced source header specify NQ 57-minute bars, trading 07:15–09:15 on the US Central platform clock. The source defaults are EnableTimeFilter=true, StartTime=71500, EndTime=91500, FlattenAtWindowEnd=true, Quantity=1, Direction=TradeDir.Both, DSbottom=10 and DStop=90. The class sets OrderFillResolution=OrderFillResolution.Standard and Slippage=0.
- **Needs:** The primary series supplies Close to NinjaTrader MACD. The package's custom DoubleStochasticsinput reads MACD1.Diff and applies two stochastic normalizations with three-period EMA smoothing. The strategy adds no secondary series and requests no tick-level data.
- **Limits:** During data loading, a primary instrument whose master name differs from NQ triggers a printed warning. The check does not disable the strategy. With the time filter enabled and flattening disabled, MACD exits are skipped while the window is closed.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-06-07-automated-trading-strategy-15/index.md:2-4`, `strategies/strategy-15.md:20-24`, `strategies/strategy-15.md:29-31`, `strategies/strategy-15.md:41-41`, `strategies/strategy-15.md:67-73`, `forwardtest/book.csv:225-225`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-7`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:13-21`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:23-53`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:54-73`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:76-102`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:104-133`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs:136-169`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:33-42`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:58-94`.

**Files.** [`Strategy15c_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy15c_Enhanced.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 57 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 57 | 2019-01-01 to 2026-11-13 | 101 | $33,565 | 0.65 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 57-minute bars; `DSbottom=10`, `DStop=90`, `EnableTimeFilter=true`, `StartTime=71500`, `EndTime=91500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticPeriod=10`, `StochasticCrossLookback=1`, `MacdCrossLookback=1`, `MacdSlopeLookback=1`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput. The source prints a warning on instruments other than NQ and continues trading. Use the US Central platform clock for the documented session window.
- **Comparison with the author's class:** 101 identical trades on NQ, 57-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.02 against 0.43 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.04 against 0.44). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy15c_EnhancedOptimized.cs`](../optimized-originals/Strategy15c_EnhancedOptimized.cs), labeled `Strategy15c_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 40-minute bars. ES and MES: 40-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (399 trades), ES (363 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FlattenAtWindowEnd` true → false, `EndTime` 91500 → 131500, `MacdCrossLookback` 1 → 3, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 26 → 42, `MacdSmoothPeriod` 9 → 6, bar period (minutes) 57 → 40.
- **Changed from the reference set-up, ES and MES:** `FlattenAtWindowEnd` true → false, `EndTime` 91500 → 131500, `MacdCrossLookback` 1 → 3, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 26 → 42, `MacdSmoothPeriod` 9 → 6, bar period (minutes) 57 → 40.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 100 | $16 | 0.64 | 0.67 | 1.69 | $6,875 |
| Optimized (delivered) | NQ | 393 | $32 | 0.35 | 1.07 | 1.19 | $76,905 |
| Reference set-up | MNQ | 100 | $2 | 0.65 | 0.65 | 1.68 | $692 |
| Optimized (delivered) | MNQ | 376 | $3 | 0.37 | 1.13 | 1.21 | $7,576 |
| Reference set-up | ES | 95 | $3 | 0.24 | 0.88 | 1.21 | $8,088 |
| Optimized (delivered) | ES | 362 | $41 | 0.81 | 1.19 | 1.58 | $14,599 |
| Reference set-up | MES | 64 | $0.5 | 0.30 | 0.82 | 1.24 | $863 |
| Optimized (delivered) | MES | 216 | $4 | 0.70 | 1.11 | 1.50 | $1,586 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $16 → $32 (Sharpe 0.64 → 0.35, since 2024 0.67 → 1.07); MNQ $2 → $3 (Sharpe 0.65 → 0.37, since 2024 0.65 → 1.13); ES $3 → $41 (Sharpe 0.24 → 0.81, since 2024 0.88 → 1.19); MES $0.5 → $4 (Sharpe 0.30 → 0.70, since 2024 0.82 → 1.11).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $32 → $27; MNQ $3 → $3; ES $41 → $37; MES $4 → $4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 281%; MNQ 263%; ES 117%; MES 134%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $7,660, 2020 −$16,335, 2021 −$13,620, 2022 −$24,375, 2023 $10,985, 2024 $54,165, 2025 $69,382, 2026 −$22,890; ES 2019 −$203, 2020 $15,257, 2021 $6,066, 2022 −$5,504, 2023 $7,485, 2024 $16,529, 2025 $43,454, 2026 $548.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 38: 0.71, 39: 1.27, **40: 0.98**, 41: 0.92, 42: 0.89 (mean 0.95; the five side by side 1.07, mean correlation of their daily results 0.66; 1% of their entries and 53% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 38: 1.31, 39: 0.66, **40: 1.10**, 41: 0.79, 42: 0.97 (mean 0.97; the five side by side 1.10, mean correlation of their daily results 0.66; 2% of their entries and 57% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $866,617, $86 a day); two thirds up to 11 ($3,176,685, $241 a day); most net result a day at 31 contracts ($8,951,100, $377 a day); participation limit: not met even by one contract (2.8% of the entries and 43.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $87,877, $9 a day); two thirds up to 15 ($438,914, $34 a day); most net result a day at 41 contracts ($1,198,489, $53 a day); participation limit: not met even by one contract (2.9% of the entries and 42.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 16 contracts (capital about $2,579,755, $591 a day); two thirds up to 121 ($19,427,694, $3,299 a day); the net result a day still grows at 150 contracts, the largest size searched ($24,068,427, $3,830 a day); participation limit: up to 3 contracts (0.3% of the entries and 0.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $172,223, $34 a day); two thirds up to 60 ($1,143,334, $168 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,848,776, $280 a day); participation limit: up to 1 contract (0.0% of the entries and 4.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.2% late there; 100% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($162 a day, Sharpe 0.31), two thirds up to 6 ($162 a day, Sharpe 0.31); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.1% late there; 100% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 50 ($1,789 a day, Sharpe 0.71), two thirds up to 50 ($1,789 a day, Sharpe 0.71).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.02 against 0.43 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.04 and 0.44): on NQ 0.58 over the whole history and 1.39 for 2024-26 (reference set-up: 0.63 and 0.39), on ES 0.91 and 1.28 (0.07 and 0.67), on MNQ 0.57 and 1.42 (0.68 and 0.36), on MES 0.81 and 1.24 (0.02 and 0.60). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$46,670 together and 2023 to 2026 net $111,642. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$4,846 together and 2023 to 2026 net $11,558. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.34 on NQ and 0.75 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.61 and 0.96 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.85. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.92. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored 0.76. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (delivered) scored 1.02. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.00 (the study's final choice, `s2`, on the same days 0.61, the reference set-up 0.61); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.34 (the study's final choice, `s2`, on the same days 0.61, the reference set-up 0.61); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.45 (the study's final choice, `s2`, on the same days 0.96, the reference set-up 0.22); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.75 (the study's final choice, `s2`, on the same days 0.96, the reference set-up 0.22). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.43) | $16 (0.64 / 0.67; $6,875; 0.51) | $2 (0.65 / 0.65; $692; 0.52) | $3 (0.24 / 0.88; $8,088; 0.37) | $0.5 (0.30 / 0.82; $863; 0.31) |
| `s1` (0.85) | $52 (0.58 / 1.03; $45,180; 0.98) | $5 (0.55 / 1.01; $5,031; 0.96) | $29 (0.56 / 0.84; $19,519; 0.73) | $3 (0.56 / 0.81; $1,138; 0.74) |
| `s1b` (0.92) | **$58 (0.65 / 1.37; $50,895; 1.12)** | **$6 (0.61 / 1.37; $5,662; 1.11)** | $28 (0.54 / 0.89; $17,517; 0.67) | $4 (0.72 / 0.89; $1,431; 0.80) |
| `s1h` (0.76) | $19 (0.38 / 1.07; $30,180; 0.61) | $2 (0.39 / 1.13; $3,262; 0.64) | $17 (0.55 / 1.31; $15,931; 0.84) | $2 (0.66 / 1.32; $1,578; 0.93) |
| `s2` (1.02), delivered | $32 (0.35 / 1.07; $76,905; 0.98) | $3 (0.37 / 1.13; $7,576; 0.99) | $41 (0.81 / 1.19; $14,599; 1.10) | $4 (0.70 / 1.11; $1,586; 1.03) |

- Candidate `s1`, what differs from the delivered settings: `EndTime` 131500 → 111500, `MacdCrossLookback` 3 → 2, `MacdSlowPeriod` 42 → 34 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `EndTime` 131500 → 111500, `MacdCrossLookback` 3 → 2, `MacdFastPeriod` 8 → 12, `MacdSlowPeriod` 42 → 18 (on every market).
- Candidate `s1h`, what differs from the delivered settings: `DoubleStochasticPeriod` 10 → 14, `FlattenAtWindowEnd` false → true, `EndTime` 131500 → 111500, `MacdCrossLookback` 3 → 1, `MacdFastPeriod` 8 → 12, `MacdSlowPeriod` 42 → 18 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5832 sets per market.

First-grid choice: DoubleStochasticPeriod=10, EndTime=111500, FlattenAtWindowEnd=False, MacdCrossLookback=2, MacdFastPeriod=8, MacdSlowPeriod=34, MacdSmoothPeriod=6, StartTime=71500, BarMinutes=40 (NQ); DoubleStochasticPeriod=10, EndTime=111500, FlattenAtWindowEnd=False, MacdCrossLookback=2, MacdFastPeriod=8, MacdSlowPeriod=34, MacdSmoothPeriod=6, StartTime=71500, BarMinutes=40 (ES).
Bars: [40, 57, 74] -> [20, 30, 40, 57] (lower edge, beyond it).

- DoubleStochasticPeriod: NQ [10], ES [10] (refined: half-gaps (dropped: grid cap))
- EndTime: NQ [111500, 131500, 151500], ES [111500, 131500, 151500] (upper edge, beyond it, by the list's step)
- MacdCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- MacdFastPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- MacdSlowPeriod: NQ [34, 42, 50], ES [34, 42, 50] (upper edge, beyond it)
- MacdSmoothPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- StartTime: NQ [71500], ES [71500] (clock time, the list's step (dropped: grid cap))

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b03](../optimized-originals/reviews/b03.md), 2026-11-30 20:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 4, 8, 12; corrected or answered since: 3. The reviewer on the weight of the evidence (figures as they were on that day): 5,832/972 settings, neighbourhood 0.88, selecting-grid joint walk-forward −0.34/0.75. NQ lost $46,660 through 2022. Its best 5% supplied 281% of net, versus 117% on ES. Doubled costs leave $27/$37.
