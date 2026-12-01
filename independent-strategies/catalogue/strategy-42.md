# Strategy 42: the author's open-source classes

Written 2026-11-30 20:36 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-42.md`](../../strategies/strategy-42.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 42 A | NQ | Qualified | armed | 112 | 37 | 64.9 | 1.16 | $8,570 | $77 | -$18,550 |
| Strategy 42 B | ES | Qualified | armed | 113 | 59 | 50.8 | 1.12 | $5,238 | $46 | -$8,888 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 51, 64). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy42_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 42 A trades MACD crosses using the relationship between the current bid, current MACD and stored cross values. Cross tracking continues outside the morning entry window, where the strategy can also flatten an open position.

- **Entry rule:** On each eligible primary update, each one-bar upward or downward cross of MACD(Close, 12, 26, 9).Default against its Avg stores that side’s current primary bid and MACD Default[0] using Convert.ToInt32. Entry tests then run independently inside both windows. On a permitted upward cross, the first long branch calls EnterLong when bid + Limitlong × TickSize exceeds the saved down-cross bid and current MACD is below the saved down-cross MACD. The second long branch separately calls EnterLong when that adjusted bid is below the rounded up-cross bid just stored and current MACD exceeds the rounded up-cross MACD just stored. Both are market entry calls. For a permitted downward cross, both short branches require bid + Limitshort × TickSize to exceed the saved up-cross bid. One branch requires current MACD strictly below the saved up-cross MACD and the other requires it strictly above. Equality triggers neither branch. Each qualifying branch calls EnterShort with a market order.
- **Exits:** The strategy registers a profit-target limit order at TP=1000 ticks and a non-simulated stop-market order at SL=1000 ticks for all entries. StopTargetHandling=StopTargetHandling.PerEntryExecution. With FlattenAtWindowEnd=true it calls ExitLong or ExitShort on any eligible update outside the wrapper window while the position is still open. Allowed opposite market entries can reverse a position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnEachTick processes BarsInProgress 0 after CurrentBars[0] reaches 1, with BarsRequiredToTrade=20. EnableTimeFilter=true compares the current primary bar timestamp to StartTime=70000 inclusive and EndTime=110000 exclusive, on the Central platform clock. A start later than the end wraps past midnight. Disabling the wrapper bypasses its flatten branch. All four entry sets separately require the primary bar time strictly after 00:00 and strictly before 22:00. Direction=TradeDir.Both permits both sides. All five cross-tracking fields initialize to 1.
- **Size:** Quantity=1 is passed to every entry. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply.
- **Documented set-up:** The July 2026 Q3/Q4 table and the A source specify NQ, 86-minute bars, both directions and 07:00–11:00 US Central. The July 13 v4 comments describe Limitlong=0 and Limitshort=0 as inferred for the recorded deployment. The v4 source sets SL=1000 and TP=1000 ticks, EnableTimeFilter=true, StartTime=70000, EndTime=110000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both.
- **Needs:** Uses NinjaTrader’s built-in MACD on primary Close, CrossAbove, CrossBelow and GetCurrentBid(0). It adds no data series or custom indicator files. Reproducing intrabar signal changes requires tick updates and the bid values used when those updates are processed.
- **Limits:** Conversion to Int32 rounds each stored bid and MACD before comparison with the current unrounded values. An entry can compare against the initial value of 1 until the opposite cross has occurred. The forward-test book identifies the ES deployment as Strategy 42 B. The July table gives ES 83-minute bars and 17:00–21:15 US Central. The A source identifies the NQ deployment and prints a warning on other markets. The source does not say which historical tick or bid replay settings were used.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-02-02-strategy-42/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:4-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `strategies/strategy-42.md:33-33`, `strategies/strategy-42.md:53-53`, `forwardtest/book.csv:51-51`, `forwardtest/book.csv:64-64`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-10`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:47-47`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:14-25`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:29-39`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:43-81`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:83-105`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:107-141`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:143-186`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:189-229`.

**Files.** [`Strategy42_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 86 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 86 | 2019-01-01 to 2026-11-13 | 295 | $74,830 | 0.80 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 86-minute bars; `SL=1000`, `TP=1000`, `Limitlong=0`, `Limitshort=0`, `EnableTimeFilter=true`, `StartTime=70000`, `EndTime=110000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookbackBars=1`, `BaseStartHour=0`, `BaseStartMinute=0`, `BaseStartSecond=0`, `BaseEndHour=22`, `BaseEndMinute=0`, `BaseEndSecond=0`.
- **To know before running it:** Needs tick data: OnEachTick MACD crosses, bid snapshots and orders can change within a primary bar. The strategy prints a diagnostic when applied to an instrument other than NQ and continues processing.
- **Comparison with the author's class:** 295 identical trades on NQ, 86-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.92 against 0.01 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.92 against 0.13). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy42_A_EnhancedOptimized.cs`](../optimized-originals/Strategy42_A_EnhancedOptimized.cs), labeled `Strategy42_A_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 117-minute bars. ES and MES: 117-minute bars, and set `SL=120`, `TP=200`.
- **Variant: bar close.** The author's class acts inside the bar (`Calculate.OnEachTick`); a back-test on bars evaluates it once per bar close, and the tick history starts in late November 2025, so nothing before that can be tested tick by tick. This class therefore evaluates the same rules once per bar close (`Calculate.OnBarClose`), the mode every figure below was measured in. The each-tick variant is [`Strategy42_A_EnhancedOptimizedEachTick.cs`](../optimized-originals/Strategy42_A_EnhancedOptimizedEachTick.cs), its settings searched with a simulator on the tick history (and compared with NinjaTrader's Playback).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults, gives exactly the trades of the study's final runs: NQ (373 trades), ES (341 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FlattenAtWindowEnd` true → false, `EndTime` 110000 → 130000, `MacdFastPeriod` 12 → 14, `MacdSlowPeriod` 26 → 18, `SL` 1000 → 600, bar period (minutes) 86 → 117.
- **Changed from the reference set-up, ES and MES:** `FlattenAtWindowEnd` true → false, `TP` 1000 → 200, `EndTime` 110000 → 130000, `MacdFastPeriod` 12 → 14, `MacdSlowPeriod` 26 → 18, `SL` 1000 → 120, bar period (minutes) 86 → 117.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 294 | $36 | 0.79 | 1.09 | 1.44 | $14,590 |
| Optimized (delivered) | NQ | 370 | $29 | 0.52 | 0.86 | 1.22 | $36,537 |
| Reference set-up | MNQ | 302 | $4 | 0.73 | 0.73 | 1.38 | $1,396 |
| Optimized (delivered) | MNQ | 346 | $3 | 0.52 | 0.96 | 1.22 | $2,991 |
| Reference set-up | ES | 298 | −$5 | −0.19 | −0.44 | 0.91 | $20,693 |
| Optimized (delivered) | ES | 321 | $22 | 0.81 | 1.32 | 1.40 | $8,742 |
| Reference set-up | MES | 203 | −$2 | −0.53 | −0.49 | 0.78 | $2,333 |
| Optimized (delivered) | MES | 208 | $2 | 0.76 | 1.46 | 1.35 | $1,146 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $36 → $29 (Sharpe 0.79 → 0.52, since 2024 1.09 → 0.86); MNQ $4 → $3 (Sharpe 0.73 → 0.52, since 2024 0.73 → 0.96); ES −$5 → $22 (Sharpe −0.19 → 0.81, since 2024 −0.44 → 1.32); MES −$2 → $2 (Sharpe −0.53 → 0.76, since 2024 −0.49 → 1.46). **On NQ, MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ, MNQ.
- **With the costs doubled** (net result a day at one contract): NQ $29 → $24; MNQ $3 → $2; ES $22 → $18; MES $2 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 155%; MNQ 150%; ES 92%; MES 90%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $7,560, 2020 $20,103, 2021 −$15,701, 2022 $6,780, 2023 $175, 2024 $31,485, 2025 $9,657, 2026 −$1,279; ES 2019 −$1,982, 2020 $11,171, 2021 $4,610, 2022 $6,241, 2023 −$4,023, 2024 $22,595, 2025 $3,986, 2026 $3,159.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 109: 0.42, 113: 0.49, **117: 0.70**, 121: 1.08, 125: 0.64 (mean 0.67; the five side by side 0.85, mean correlation of their daily results 0.51); ES 109: 0.82, 113: 0.17, **117: 1.15**, 121: 0.31, 125: 0.63 (mean 0.62; the five side by side 0.83, mean correlation of their daily results 0.43). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length. It is not a way to trade with less market impact: the five charts often enter together, and all leave at the session's close together.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $534,283, $79 a day); two thirds up to 13 ($2,318,069, $256 a day); most net result a day at 38 contracts ($6,793,601, $405 a day); participation limit: not met even by one contract (1.4% of the entries and 61.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $53,829, $8 a day); two thirds up to 16 ($287,396, $32 a day); most net result a day at 44 contracts ($791,564, $49 a day); participation limit: not met even by one contract (5.2% of the entries and 56.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 10 contracts (capital about $885,382, $204 a day); two thirds up to 72 ($6,389,032, $1,083 a day); the net result a day still grows at 150 contracts, the largest size searched ($13,284,941, $1,640 a day); participation limit: up to 2 contracts (0.0% of the entries and 1.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $59,808, $13 a day); two thirds up to 34 ($339,378, $54 a day); most net result a day at 107 contracts ($1,067,616, $89 a day); participation limit: up to 1 contract (0.5% of the entries and 6.3% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 8.6% late there); 90% of the one-contract Sharpe ratio up to 6 ($105 a day, Sharpe 0.33), two thirds up to 6 ($105 a day, Sharpe 0.33); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 10.0% late there); 90% of the one-contract Sharpe ratio up to 40 ($1,212 a day, Sharpe 1.11), two thirds up to 50 ($1,484 a day, Sharpe 1.09).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.92 against 0.01 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.92 and 0.13): on NQ 0.49 over the whole history and 0.91 for 2024-26 (reference set-up: 0.53 and 0.80), on ES 0.81 and 1.48 (−0.22 and −0.59), on MNQ 0.41 and 0.90 (0.51 and 0.42), on MES 0.85 and 1.49 (−0.70 and −0.67). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$408 together and 2024 to 2026 net $3,437. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.42 on NQ and −0.31 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.18 and 0.89 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.53. In 53% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half. **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1h` scores 0.89 on the final comparison (delivered: 0.92). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets $44 a day on NQ with 2 contracts and $119 a day on ES with 9 contracts; the delivered settings net nothing on NQ (strict size zero) and $44 a day on ES with 2 contracts. Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Candidate `s1` scored 0.89. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.86. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` (the capacity alternative) scored 0.89. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (delivered) scored 0.92. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.45 (the study's final choice, `s2`, on the same days 0.18, the reference set-up 0.58); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.42 (the study's final choice, `s2`, on the same days 0.18, the reference set-up 0.58); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.65 (the study's final choice, `s2`, on the same days 0.89, the reference set-up −0.32); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.31 (the study's final choice, `s2`, on the same days 0.89, the reference set-up −0.32). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.01) | **$36 (0.79 / 1.09; $14,590; 0.66)** | $4 (0.73 / 0.73; $1,396; 0.47) | −$5 (−0.19 / −0.44; $20,693; −0.41) | −$2 (−0.53 / −0.49; $2,333; −0.68) |
| `s1` (0.89) | $15 (0.28 / 0.87; $60,062; 0.52) | $1 (0.22 / 0.78; $5,656; 0.41) | **$33 (1.20 / 1.84; $7,403; 1.46)** | **$3 (0.90 / 1.66; $935; 1.18)** |
| `s1b` (0.86) | $17 (0.33 / 0.63; $48,531; 0.45) | $1 (0.15 / 0.56; $4,992; 0.30) | **$28 (1.01 / 1.89; $17,067; 1.42)** | **$3 (0.99 / 1.95; $1,522; 1.28)** |
| `s1h` (0.89) | $23 (0.54 / 1.36; $35,005; 0.85) | $1 (0.14 / 0.71; $3,835; 0.28) | $15 (0.62 / 1.93; $15,217; 1.12) | **$3 (0.89 / 2.34; $1,510; 1.31)** |
| `s2` (0.92), delivered | $29 (0.52 / 0.86; $36,537; 0.70) | $3 (0.52 / 0.96; $2,991; 0.66) | $22 (0.81 / 1.32; $8,742; 1.15) | $2 (0.76 / 1.46; $1,146; 1.17) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `EndTime` 130000 → 110000, `MacdFastPeriod` 14 → 12 (on every market).
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `MacdSignalPeriod` 9 → 13, `EndTime` 130000 → 110000, `MacdFastPeriod` 14 → 8 (on every market).
- **On NQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5832 sets per market.

First-grid choice: EndTime=110000, FlattenAtWindowEnd=False, MacdFastPeriod=12, MacdSignalPeriod=9, MacdSlowPeriod=18, SL=600, StartTime=70000, TP=1000, BarMinutes=117 (NQ); EndTime=110000, FlattenAtWindowEnd=False, MacdFastPeriod=12, MacdSignalPeriod=9, MacdSlowPeriod=18, SL=120, StartTime=70000, TP=200, BarMinutes=117 (ES).
Bars: [55, 86, 117] -> [86, 117, 146, 175] (upper edge, beyond it).

- EndTime: NQ [110000, 130000, 150000], ES [110000, 130000, 150000] (upper edge, beyond it, by the list's step)
- MacdFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- MacdSignalPeriod: NQ [9], ES [9] (refined: half-gaps (dropped: grid cap))
- MacdSlowPeriod: NQ [14, 16, 18], ES [14, 16, 18] (lower edge, beyond it)
- SL: NQ [300, 450, 600], ES [60, 90, 120] (lower edge, beyond it)
- StartTime: NQ [70000, 90000, 110000], ES [70000, 90000, 110000] (upper edge, beyond it, by the list's step)
- TP: NQ [1000], ES [200] (refined: half-gaps (dropped: grid cap))

Sets per market per bar period: 243; per market: 972.

</details>

**Capacity alternative** (candidate `s1h`, score 0.89; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `FlattenAtWindowEnd` false → true, `MacdSignalPeriod` 9 → 13, `EndTime` 130000 → 110000, `MacdFastPeriod` 14 → 8, `SL` 600 → 1400.
- **To get it from the delivered settings, ES and MES (after the ES settings of the class file's header are entered):** `FlattenAtWindowEnd` false → true, `MacdSignalPeriod` 9 → 13, `EndTime` 130000 → 110000, `MacdFastPeriod` 14 → 8, `SL` 120 → 280.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 370 | $29 | 0.52 | 0.86 | 1.22 | $36,537 |
| Capacity alternative | NQ | 295 | $23 | 0.54 | 1.36 | 1.29 | $35,005 |
| Delivered | MNQ | 346 | $3 | 0.52 | 0.96 | 1.22 | $2,991 |
| Capacity alternative | MNQ | 267 | $1 | 0.14 | 0.71 | 1.07 | $3,835 |
| Delivered | ES | 321 | $22 | 0.81 | 1.32 | 1.40 | $8,742 |
| Capacity alternative | ES | 261 | $15 | 0.62 | 1.93 | 1.38 | $15,217 |
| Delivered | MES | 208 | $2 | 0.76 | 1.46 | 1.35 | $1,146 |
| Capacity alternative | MES | 166 | $3 | 0.89 | 2.34 | 1.54 | $1,510 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $413,862, $64 a day); two thirds up to 14 ($1,932,310, $222 a day); most net result a day at 42 contracts ($5,803,665, $353 a day); participation limit: up to 2 contracts (1.0% of the entries and 2.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $14,225, $1 a day); two thirds up to 3 ($42,696, $1 a day); most net result a day at 6 contracts ($85,436, $2 a day); participation limit: not met even by one contract (1.5% of the entries and 13.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 8 contracts (capital about $603,327, $107 a day); two thirds up to 53 ($3,996,709, $523 a day); the net result a day still grows at 150 contracts, the largest size searched ($11,315,168, $888 a day); participation limit: up to 9 contracts (0.0% of the entries and 2.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 10 contracts (capital about $90,885, $23 a day); two thirds up to 68 ($617,975, $116 a day); the net result a day still grows at 150 contracts, the largest size searched ($1,361,842, $182 a day); participation limit: up to 6 contracts (0.0% of the entries and 3.3% of those exits exceed it at one contract).
- Of the capacity alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `MacdFastPeriod` 8 (the smallest value tested); `MacdSignalPeriod` 13 (the largest value tested); `MacdSlowPeriod` 18 (the smallest value tested); `SL` 1400 (the largest value tested); `BarMinutes` 117 (the largest value tested).
- Walk-forward inside the holding family of the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.45 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.41, the reference set-up 0.58); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.39 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.41, the reference set-up 0.58); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.92 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.54, the reference set-up −0.32); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.02 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.54, the reference set-up −0.32). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Each-tick variant.** [`Strategy42_A_EnhancedOptimizedEachTick.cs`](../optimized-originals/Strategy42_A_EnhancedOptimizedEachTick.cs): the author's calculation mode, one contract, studied on the exported tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the next quote plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 55-minute bars on NQ and MNQ, 55 on ES and MES; `MaxEntriesPerBar` 1.
- **NQ:** 99 trades, $183 a day, Sharpe 1.53, largest drawdown $13,670; the author's settings each tick: without a limit on entries 89 trades, −$1 a day, Sharpe −0.01, largest drawdown $37,635; with one entry a bar 86 trades, −$26 a day, Sharpe −0.21, largest drawdown $36,630.
- **ES:** 76 trades, $68 a day, Sharpe 1.42, largest drawdown $4,278; the author's settings each tick: without a limit on entries 98 trades, $22 a day, Sharpe 0.37, largest drawdown $11,015; with one entry a bar 90 trades, $27 a day, Sharpe 0.49, largest drawdown $9,148.
- **Bar length:** score of the same settings at seven neighbouring bar lengths: 52: 1.10, 53: 1.72, 54: 0.25, **55: 1.47**, 56: 1.92, 57: 0.21, 58: 1.23 (mean 1.13, lowest 0.21; the author's settings on average 0.09). **The mean over the bar lengths is the figure to expect, not the delivered length's own score**; the choice itself was made on the bar-length averages.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is 1.47 over the whole period, 2.58 in the first half and 0.50 in the second (split 2026-06-01); the author's settings score 0.18 without a limit on entries and 0.14 with one entry a bar. The same choice made on the first half alone scored 2.82 there and −0.91 in the second half, so the choice does not carry over by itself.
- **Doubled costs:** score 1.36; NQ $178 a day, ES $60 a day.
- **Concentration:** the best five days bring NQ 54% and ES 75% of the net result.
- **Fill delay:** net result a day when the strategy's own market orders fill 0.25 s (1 s) after the signal: NQ $178 ($176); ES $67 ($67) (replayed with the class's order handling; stops, targets and the session close keep their own clock).
- **Search:** 1,481 sets a market; 43.3% of them score above zero, 18.6% in both halves.
- **Port check:** 34 of 35 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 34 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-30, at the settings of an earlier choice (not the delivered ones): 3 of the 4 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds (4 within a minute); the simulation makes 4; 3 of them leave within 3 seconds of it; gross result $975 in Playback and $875 simulated (the simulated prices of this class include one adverse tick a market or stop fill). A matched entry time is not a matched price: the gross results show the difference.
- The author's class ignores order errors (`RealtimeErrorHandling.IgnoreAllErrors`) and has no handler for a refused order: when a protective order is refused the position stays open without it.


### `Strategy42`

*Version:* the author's release.

Strategy42 compares the current bid and MACD against integer values recorded on MACD signal-line crosses to trade the slow-moving trends described in the release. Managed tick stops and targets, opposite market entries and the platform’s session-close handling can exit positions.

- **Entry rule:** On each primary bar close, test whether the MACD line on Close has crossed above or below its average in the last bar. First store the current bid and current-bar MACD for the matching cross direction, each rounded by Convert.ToInt32. Every entry compares the current bid plus Limitlong times TickSize. An upward cross submits a market buy if that adjusted bid is strictly above the stored downward-cross bid and current MACD is strictly below the stored downward-cross MACD, or if the adjusted bid is strictly below the upward-cross bid and current MACD is strictly above the upward-cross MACD. The two long tests run independently and each match calls EnterLong. The second uses upward-cross values just written on this bar. A downward cross submits a market short if the adjusted bid is strictly above the upward-cross bid and current MACD is either strictly below or strictly above the upward-cross MACD. Equality fails each respective comparison.
- **Exits:** SetProfitTarget places a profit-target limit order, measured in ticks, with TP=1000. SetStopLoss places a stop-market order, measured in ticks, with SL=1000 and its simulated-stop argument false. The class configures both in State.DataLoaded for entry executions. Both use an empty entry-signal name and StopTargetHandling=StopTargetHandling.PerEntryExecution. Opposite market entries can reverse a position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update skips nonprimary series and returns if CurrentBars[0] is below 1. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class has no entry clock or weekday filter. Defaults are Limitlong=-10 and Limitshort=10. Both offsets accept integers from -100 upward, but only Limitlong is read by the entry code.
- **Size:** Every market entry passes Convert.ToInt32(DefaultQuantity). The class has no separate size parameter or internal size adjustments. The release describes one contract.
- **Documented set-up:** The February 2022 release specifies 30-minute NQ bars, zero for both offsets, unlimited stop and target distances, and session-close exits. The release also reports a test on MNQ. For the March 2021 to March 2022 test, the results sheet lists 30-minute NQ bars, a 17:00 Eastern (16:00 Central) autoclose and a secondary one-tick series in the test setup. The October 2022 Mudder Report also added 39-minute MCL. In Q2 2025 the Incubator lists 31- and 55-minute NQ, 83-minute ES and 81-minute GC with Limitlong=-10 and Limitshort=10. It also lists 86-minute NQ and 76-minute GC with both offsets zero. All six rows specify SL=1000 and TP=1000 and give no entry window. In July 2026 the enhanced A/B deployments used 86-minute NQ from 07:00 to 11:00 Central and 83-minute ES from 17:00 to 21:15 Central, respectively.
- **Needs:** NinjaTrader MACD uses Close with fast period 12, slow period 26 and average smoothing 9. The archive bundles the NinjaTrader MACD source. The class calls GetCurrentBid(0) on primary bar closes and adds no data series. It does not request a tick series or intrabar signal evaluation.
- **Limits:** The release describes unlimited exits, but the source always configures finite tick distances and requires both SL and TP to be positive integers. Limitshort and PreviouscrossaboveMACDbid are unused by the entry rules. Rounding takes place before entry comparisons, so the current unrounded MACD can differ from the stored value even on the same cross. Until the first cross in each direction, the bid and MACD records for that direction retain their initial integer value of 1.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-42.md:19-32`, `strategies/strategy-42.md:53-54`, `strategies/strategy-42.md:71-78`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:2-5`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:57-74`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:102-140`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:144-148`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:60-60`, `content/the-mudder-report/2022-10-24-the-mudder-report-20-101622-102122/index.md:33-35`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-2`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:27-33`, `content/the-mudder-report/2025-09-19-the-mudder-report-q3-ended-up-154k/index.md:156-169`, `content/ats-research/2025-12-15-automated-trading-portfolio-filters/index.md:83-91`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-10`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:46-47`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_A_Enhanced.cs:18-29`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:17-26`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:25-48`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:49-84`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:87-117`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:119-151`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs:153-177`, `downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Indicators/@MACD.cs:27-58`.

**Files.** [`Strategy42.cs`](../../downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Strategies/Strategy42.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-42__1ZIOt3R2FjBbP-3qZRgSx6dTBzj0qBhuO/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

8 rows of the author's own result sheets and posts name this class (6 forward test, 2 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 30 minute | 2021-03-01 to 2022-03-01 | $38,220 | 1.14 | -$40,665 | 329 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:60` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 3,026 | $226,500 | 0.56 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 86-minute bars; `SL=1000`, `TP=1000`, `Limitlong=0`, `Limitshort=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookbackBars=1`.
- **Comparison with the author's class:** 1,131 identical trades on NQ, 86-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.83 against 0.09 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.84 against -0.03). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy42Optimized.cs`](../optimized-originals/Strategy42Optimized.cs), labeled `Strategy42Optimized`; its defaults are the settings for NQ and MNQ on 86-minute bars. ES and MES: 86-minute bars, and set `SL=200`, `TP=300`.
- **Changed from the reference set-up, NQ and MNQ:** `MacdSignalPeriod` 9 → 12, `MacdSlowPeriod` 26 → 34, `TP` 1000 → 1500.
- **Changed from the reference set-up, ES and MES:** `MacdSignalPeriod` 9 → 12, `MacdSlowPeriod` 26 → 34, `SL` 1000 → 200, `TP` 1000 → 300.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,121 | −$2 | −0.02 | 0.18 | 1.00 | $97,456 |
| Optimized (delivered) | NQ | 979 | $31 | 0.25 | 0.42 | 1.07 | $50,655 |
| Reference set-up | MNQ | 1,071 | $2 | 0.18 | 0.16 | 1.04 | $9,728 |
| Optimized (delivered) | MNQ | 931 | $6 | 0.46 | 0.84 | 1.13 | $7,683 |
| Reference set-up | ES | 1,135 | −$21 | −0.24 | 0.07 | 0.94 | $72,508 |
| Optimized (delivered) | ES | 957 | $55 | 0.85 | 1.82 | 1.25 | $23,757 |
| Reference set-up | MES | 692 | −$0.1 | −0.01 | 0.47 | 1.00 | $3,843 |
| Optimized (delivered) | MES | 594 | $6 | 0.81 | 1.35 | 1.23 | $2,526 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$2 → $31 (Sharpe −0.02 → 0.25, since 2024 0.18 → 0.42); MNQ $2 → $6 (Sharpe 0.18 → 0.46, since 2024 0.16 → 0.84); ES −$21 → $55 (Sharpe −0.24 → 0.85, since 2024 0.07 → 1.82); MES −$0.1 → $6 (Sharpe −0.01 → 0.81, since 2024 0.47 → 1.35).
- **With the costs doubled** (net result a day at one contract): NQ $31 → $16; MNQ $6 → $4; ES $55 → $42; MES $6 → $4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 558%; MNQ 307%; ES 159%; MES 146%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $3,175, 2020 −$9,693, 2021 $17,449, 2022 $22,642, 2023 −$14,876, 2024 $61,287, 2025 −$26,615, 2026 $9,201; ES 2019 −$3,016, 2020 $27,127, 2021 −$1,141, 2022 $8,912, 2023 −$16,837, 2024 $33,734, 2025 $27,070, 2026 $36,914.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): ES 80: −0.16, 83: 0.35, **86: 1.22**, 89: 0.57, 92: 0.48 (mean 0.49; the five side by side 0.56, mean correlation of their daily results 0.65). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length. It is not a way to trade with less market impact: the five charts often enter together, and all leave at the session's close together.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $389,181, $31 a day); two thirds up to 3 ($1,168,577, $68 a day); most net result a day at 7 contracts ($2,729,188, $89 a day); participation limit: not met even by one contract (48.0% of the entries and 67.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $76,595, $10 a day); two thirds up to 8 ($306,623, $30 a day); most net result a day at 19 contracts ($728,658, $42 a day); participation limit: not met even by one contract (37.3% of the entries and 60.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $1,248,927, $300 a day); two thirds up to 35 ($7,307,108, $1,301 a day); most net result a day at 109 contracts ($22,866,321, $2,233 a day); participation limit: not met even by one contract (21.9% of the entries and 1.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $94,534, $22 a day); two thirds up to 18 ($427,114, $73 a day); most net result a day at 57 contracts ($1,364,887, $124 a day); participation limit: not met even by one contract (37.7% of the entries and 9.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 7.8% late there); 90% of the one-contract Sharpe ratio up to 5 ($178 a day, Sharpe 0.31), two thirds up to 5 ($178 a day, Sharpe 0.31); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 8.4% late there); 90% of the one-contract Sharpe ratio up to 30 ($1,407 a day, Sharpe 0.77), two thirds up to 50 ($2,031 a day, Sharpe 0.71).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.83 against 0.09 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.84 and −0.03): on NQ 0.25 over the whole history and 0.67 for 2024-26 (reference set-up: −0.11 and 0.39), on ES 0.62 and 1.82 (−0.39 and 0.00), on MNQ 0.38 and 1.07 (0.08 and 0.35), on MES 0.63 and 1.21 (−0.06 and 0.44). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.63 on NQ and −0.37 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.48 and 0.66 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.52. In 52% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `MacdSignalPeriod` 12 (the largest value tested); `MacdSlowPeriod` 34 (the largest value tested); `TP` 1500 (the largest value tested).
- Candidate `s1` scored 0.76. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.83. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.79. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.14 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.48, the reference set-up −0.05); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.63 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.48, the reference set-up −0.05); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.04 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.66, the reference set-up −0.47); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.37 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.66, the reference set-up −0.47). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.09) | −$2 (−0.02 / 0.18; $97,456; 0.14) | $2 (0.18 / 0.16; $9,728; 0.22) | −$21 (−0.24 / 0.07; $72,508; −0.19) | −$0.1 (−0.01 / 0.47; $3,843; 0.19) |
| `s1` (0.76) | $66 (0.53 / 0.06; $81,919; 0.50) | $6 (0.46 / −0.03; $8,441; 0.43) | $57 (0.82 / 1.45; $23,740; 1.04) | **$7 (0.92 / 1.36; $2,926; 1.08)** |
| `s1b` (0.83), delivered | $31 (0.25 / 0.42; $50,655; 0.46) | $6 (0.46 / 0.84; $7,683; 0.72) | $55 (0.85 / 1.82; $23,757; 1.22) | $6 (0.81 / 1.35; $2,526; 0.92) |
| `s2` (0.79) | **$77 (0.59 / 0.65; $50,735; 0.65)** | $8 (0.60 / 0.73; $4,908; 0.70) | $42 (0.58 / 1.00; $40,881; 0.85) | $4 (0.53 / 1.31; $3,438; 0.94) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `Limitlong` 0 → -10, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 34 → 26; ES and MES: `Limitlong` 0 → -2, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 34 → 26.
- Candidate `s2`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `Limitlong` 0 → -10, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 34 → 22, `TP` 1500 → 1875; ES and MES: `Limitlong` 0 → -2, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 34 → 22, `TP` 300 → 375.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5832 sets per market.

First-grid choice: CrossLookbackBars=1, Limitlong=-10, MacdFastPeriod=16, MacdSignalPeriod=12, MacdSlowPeriod=26, SL=1000, TP=1500, BarMinutes=86 (NQ); CrossLookbackBars=1, Limitlong=-2, MacdFastPeriod=16, MacdSignalPeriod=12, MacdSlowPeriod=26, SL=200, TP=300, BarMinutes=86 (ES).
Bars: [58, 86, 114, 142] -> [58, 72, 86, 100, 114] (refined: half-gaps (neighbours and midpoints)).

- CrossLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- Limitlong: NQ [-30, -20, -10], ES [-6, -4, -2] (lower edge, beyond it)
- MacdFastPeriod: NQ [16, 20, 24], ES [16, 20, 24] (upper edge, beyond it)
- MacdSignalPeriod: NQ [12, 15, 18], ES [12, 15, 18] (upper edge, beyond it)
- MacdSlowPeriod: NQ [22, 26, 30], ES [22, 26, 30] (refined: half-gaps)
- SL: NQ [1000], ES [200] (refined: half-gaps (dropped: grid cap))
- TP: NQ [1500, 1875, 2250], ES [300, 375, 450] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 1215.

</details>


### `Strategy42_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

This version looks for divergence between the bid and MACD at crosses of the MACD line and its signal average. It trades both directions during the configured Central-time window, with tick-based protective orders and optional flattening when the window ends.

- **Entry rule:** On each eligible primary-series update, the class tests the current MACD line for a cross of its signal average with a one-bar lookback. Before checking the window, it uses Convert.ToInt32 to store the current bid and MACD line in the fields for that cross direction. On an up-cross, add Limitlong × TickSize to the current bid. Submit a long market entry if the adjusted bid is above the stored down-cross bid and current MACD is below the stored down-cross MACD. A separate long test submits if the adjusted bid is below the just-stored up-cross bid and current MACD is above the just-stored up-cross MACD. On a down-cross, add Limitshort × TickSize to the current bid. Both short market-entry tests require this adjusted bid to exceed the stored up-cross bid. One requires current MACD below the stored up-cross MACD and the other requires it above. All price and MACD inequalities are strict.
- **Exits:** During State.DataLoaded the class configures a TP-tick profit target with SetProfitTarget and an SL-tick stop with SetStopLoss. The target is a limit order and the stop is a stop-market order with simulation disabled. An allowed opposite market entry can reverse a position. With FlattenAtWindowEnd=true, each outside-window update that finds an open position calls ExitLong or ExitShort for the held side. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Only the primary series runs the update logic, starting when CurrentBars[0] is at least 1. BarsRequiredToTrade=20 is the native trading minimum. With EnableTimeFilter=true, the current primary bar timestamp must reach StartTime=170000 and precede EndTime=211500 on the US Central clock. When the start is later than the end, the allowed window crosses midnight. Turning the filter off bypasses the outer gate and its flatten request. A separate entry condition always requires the current primary bar time to be strictly after 00:00 and strictly before 22:00. Direction=TradeDir.Both permits both sides.
- **Size:** Quantity=1 sets the number of contracts passed to each market entry. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit managed entries on each side.
- **Documented set-up:** The February 2022 post specified 30-minute NQ bars, unlimited stop loss and take profit, and zero bid offsets for the original strategy. The July 2026 B deployment specifies 83-minute ES bars and 17:00–21:15 US Central. Its source defaults are SL=1000 and TP=1000 in ticks, Limitlong=-10 and Limitshort=10 in ticks, EnableTimeFilter=true, StartTime=170000, EndTime=211500, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The July 16 correction table assigns zero bid offsets to Strategy 42_A. The B source uses MACD periods of 12, 26 and 9.
- **Needs:** NinjaTrader’s built-in MACD uses the primary Close series. Calculate=Calculate.OnEachTick and GetCurrentBid(0) make the live signal sensitive to intrabar ticks and bids. The class adds no secondary data series or custom indicator.
- **Limits:** The four active cross-tracking fields start at 1 and hold rounded integers after their first matching cross. Current bid and MACD retain fractional precision. The second long test compares the current values with the up-cross values stored on that same update. The intended-instrument check prints a warning on a market other than ES and execution continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-02-02-strategy-42/index.md:2-4`, `content/strategy-descriptions/2022-02-02-strategy-42/index.md:130-136`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:97-99`, `data/ocr/9b0b88d70d2baac674274019c995537ff97e55db14e21e9684f98c8dce818654.txt:23-23`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-42.md:33-33`, `strategies/strategy-42.md:53-54`, `strategies/strategy-42.md:71-78`, `forwardtest/book.csv:64-64`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:47-47`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:14-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:26-32`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:38-44`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:53-59`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:64-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:71-81`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:85-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:94-110`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:112-121`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:123-142`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:144-163`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs:196-206`.

**Files.** [`Strategy42_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy42_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES | 83 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 83 | 2019-01-01 to 2026-11-13 | 180 | -$850 | -0.05 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 83-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `EnableTimeFilter=true`, `StartTime=170000`, `EndTime=211500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `CrossLookbackBars=1`, `BaseEntryStartHour=0`, `BaseEntryStartMinute=0`, `BaseEntryStartSecond=0`, `BaseEntryEndHour=22`, `BaseEntryEndMinute=0`, `BaseEntryEndSecond=0`.
- **To know before running it:** Needs tick data: Calculate.OnEachTick evaluates MACD crosses intrabar and GetCurrentBid(0) uses the prevailing bid in live trading. The reference prints an intended-instrument warning on instruments other than ES.
- **Comparison with the author's class:** 176 identical trades on NQ, 83-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.

**Each-tick variant.** [`Strategy42_B_EnhancedOptimizedEachTick.cs`](../optimized-originals/Strategy42_B_EnhancedOptimizedEachTick.cs): the author's calculation mode, one contract, studied on the exported tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the next quote plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 51-minute bars on NQ and MNQ, 51 on ES and MES; `MaxEntriesPerBar` 0.
- **NQ:** 114 trades, $29 a day, Sharpe 0.37, largest drawdown $8,940; the author's settings each tick: without a limit on entries 46 trades, $12 a day, Sharpe 0.22, largest drawdown $12,440; with one entry a bar 46 trades, $12 a day, Sharpe 0.22, largest drawdown $12,440.
- **ES:** 91 trades, $23 a day, Sharpe 1.09, largest drawdown $4,852; the author's settings each tick: without a limit on entries 48 trades, $14 a day, Sharpe 0.74, largest drawdown $2,242; with one entry a bar 48 trades, $14 a day, Sharpe 0.74, largest drawdown $2,242.
- **Bar length:** score of the same settings at seven neighbouring bar lengths: 48: 1.01, 49: 0.69, 50: 1.20, **51: 0.73**, 52: 1.24, 53: 0.78, 54: 0.72 (mean 0.91, lowest 0.69; the author's settings on average 0.59). **The mean over the bar lengths is the figure to expect, not the delivered length's own score**; the choice itself was made on the bar-length averages.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is 0.73 over the whole period, 0.63 in the first half and 0.84 in the second (split 2026-06-01); the author's settings score 0.48 without a limit on entries and 0.48 with one entry a bar. The same choice made on the first half alone scored 2.43 there and −0.28 in the second half, so the choice does not carry over by itself.
- **Doubled costs:** score 0.44; NQ $23 a day, ES $12 a day.
- **Concentration:** the best five days bring NQ 315% and ES 113% of the net result.
- **Fill delay:** net result a day when the strategy's own market orders fill 0.25 s (1 s) after the signal: NQ $15 ($13); ES $23 ($22) (replayed with the class's order handling; stops, targets and the session close keep their own clock).
- **Search:** 1,446 sets a market; 70.1% of them score above zero, 29.1% in both halves.
- **Port check:** 28 of 28 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 28 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-30, at the settings of an earlier choice (not the delivered ones): 3 of the 4 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds (4 within a minute); the simulation makes 4; 3 of them leave within 3 seconds of it; gross result −$4,460 in Playback and −$4,455 simulated (the simulated prices of this class include one adverse tick a market or stop fill). A matched entry time is not a matched price: the gross results show the difference.
- The author's class ignores order errors (`RealtimeErrorHandling.IgnoreAllErrors`) and has no handler for a refused order: when a protective order is refused the position stays open without it.
