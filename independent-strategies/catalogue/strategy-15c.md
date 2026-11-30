# Strategy 15c: the author's open-source classes

Written 2026-11-30 14:05 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 57-minute bars; `DSbottom=10`, `DStop=90`, `EnableTimeFilter=true`, `StartTime=71500`, `EndTime=91500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticPeriod=10`, `StochasticCrossLookback=1`, `MacdCrossLookback=1`, `MacdSlopeLookback=1`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput. The source prints a warning on instruments other than NQ and continues trading. Use the US Central platform clock for the documented session window.
- **Comparison with the author's class:** 101 identical trades on NQ, 57-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.94 against 0.43 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.93 against 0.44). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy15c_EnhancedOptimized.cs`](../optimized-originals/Strategy15c_EnhancedOptimized.cs), labeled `Strategy15c_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, the same settings.
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 91500 → 111500, `FlattenAtWindowEnd` true → false, `DoubleStochasticPeriod` 10 → 12, `MacdCrossLookback` 1 → 3, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 26 → 42, `MacdSmoothPeriod` 9 → 6, bar period (minutes) 57 → 30.
- **Changed from the reference set-up, ES and MES:** `EndTime` 91500 → 111500, `FlattenAtWindowEnd` true → false, `DoubleStochasticPeriod` 10 → 12, `MacdCrossLookback` 1 → 3, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 26 → 42, `MacdSmoothPeriod` 9 → 6, bar period (minutes) 57 → 30.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 100 | $16 | 0.64 | 0.67 | 1.69 | $6,875 |
| Optimized (delivered) | NQ | 395 | $48 | 0.51 | 0.64 | 1.29 | $38,260 |
| Reference set-up | MNQ | 100 | $2 | 0.65 | 0.65 | 1.68 | $692 |
| Optimized (delivered) | MNQ | 376 | $5 | 0.57 | 0.65 | 1.32 | $3,788 |
| Reference set-up | ES | 95 | $3 | 0.24 | 0.88 | 1.21 | $8,088 |
| Optimized (delivered) | ES | 378 | $43 | 0.82 | 1.36 | 1.56 | $18,997 |
| Reference set-up | MES | 64 | $0.5 | 0.30 | 0.82 | 1.24 | $863 |
| Optimized (delivered) | MES | 243 | $6 | 0.95 | 1.24 | 1.66 | $1,121 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $16 → $48 (Sharpe 0.64 → 0.51, since 2024 0.67 → 0.64); MNQ $2 → $5 (Sharpe 0.65 → 0.57, since 2024 0.65 → 0.65); ES $3 → $43 (Sharpe 0.24 → 0.82, since 2024 0.88 → 1.36); MES $0.5 → $6 (Sharpe 0.30 → 0.95, since 2024 0.82 → 1.24).
- **With the costs doubled** (net result a day at one contract): NQ $48 → $44; MNQ $5 → $5; ES $43 → $39; MES $6 → $5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 186%; MNQ 168%; ES 118%; MES 112%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $2,295, 2020 $10,720, 2021 −$10,945, 2022 $13,350, 2023 $20,530, 2024 $12,405, 2025 $52,395, 2026 −$2,080; ES 2019 $3,576, 2020 −$1,463, 2021 −$2,138, 2022 $7,778, 2023 $4,875, 2024 $18,222, 2025 $49,767, 2026 $7,866.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 28: 0.54, 29: 0.66, **30: 0.64**, 31: 0.27, 32: 0.57 (mean 0.54; the five side by side 0.59, mean correlation of their daily results 0.73); ES 28: 1.04, 29: 1.28, **30: 1.22**, 31: 0.76, 32: 0.87 (mean 1.04; the five side by side 1.14, mean correlation of their daily results 0.74). The mean says more about what to expect than the delivered length alone. Five charts with one contract each, side by side, send smaller orders at different moments than one chart with five.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,201,281, $175 a day); two thirds up to 20 ($5,989,835, $645 a day); most net result a day at 58 contracts ($17,319,157, $1,020 a day); participation limit: not met even by one contract (1.8% of the entries and 45.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $153,145, $25 a day); two thirds up to 26 ($794,297, $95 a day); most net result a day at 81 contracts ($2,467,804, $159 a day); participation limit: not met even by one contract (2.9% of the entries and 42.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 15 contracts (capital about $2,526,338, $587 a day); two thirds up to 113 ($18,965,709, $3,262 a day); the net result a day still grows at 150 contracts, the largest size searched ($25,159,103, $3,963 a day); participation limit: up to 2 contracts (0.0% of the entries and 1.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 11 contracts (capital about $221,227, $60 a day); two thirds up to 80 ($1,602,485, $320 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,999,668, $474 a day); participation limit: up to 1 contract (0.4% of the entries and 9.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: exits on time up to 6 contracts; 90% of the one-contract Sharpe ratio up to 6 ($239 a day, Sharpe 0.45), two thirds up to 6 ($239 a day, Sharpe 0.45); ES: exits on time up to 50 contracts; 90% of the one-contract Sharpe ratio up to 6 ($220 a day, Sharpe 0.72), two thirds up to 50 ($1,609 a day, Sharpe 0.63).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.94 against 0.43 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.93 and 0.44): on NQ 0.61 over the whole history and 0.67 for 2024-26 (reference set-up: 0.63 and 0.39), on ES 0.95 and 1.49 (0.07 and 0.67), on MNQ 0.73 and 0.68 (0.68 and 0.36), on MES 1.02 and 1.34 (0.02 and 0.60). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.19 on NQ and 0.59 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.60 and 1.07 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1h` scores 0.76 on the final comparison (delivered: 0.94). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets $19 a day on NQ with 1 contract and $81 a day on ES with 5 contracts; the delivered settings net nothing on NQ (strict size zero) and $86 a day on ES with 2 contracts. Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Candidate `s1` scored 0.85. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.92. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` (the capacity alternative) scored 0.76. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (delivered) scored 0.94. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.45 (the study's final choice, `s2`, on the same days 0.60); NQ, chosen from both instruments' earlier years: 0.19 (the study's final choice, `s2`, on the same days 0.60); ES, chosen from the instrument's own earlier years: 0.78 (the study's final choice, `s2`, on the same days 1.07); ES, chosen from both instruments' earlier years: 0.59 (the study's final choice, `s2`, on the same days 1.07). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.43) | $16 (0.64 / 0.67; $6,875; 0.51) | $2 (0.65 / 0.65; $692; 0.52) | $3 (0.24 / 0.88; $8,088; 0.37) | $0.5 (0.30 / 0.82; $863; 0.31) |
| `s1` (0.85) | **$52 (0.58 / 1.03; $45,180; 0.98)** | $5 (0.55 / 1.01; $5,031; 0.96) | $29 (0.56 / 0.84; $19,519; 0.73) | $3 (0.56 / 0.81; $1,138; 0.74) |
| `s1b` (0.92) | **$58 (0.65 / 1.37; $50,895; 1.12)** | **$6 (0.61 / 1.37; $5,662; 1.11)** | $28 (0.54 / 0.89; $17,517; 0.67) | $4 (0.72 / 0.89; $1,431; 0.80) |
| `s1h` (0.76) | $19 (0.38 / 1.07; $30,180; 0.61) | $2 (0.39 / 1.13; $3,262; 0.64) | $17 (0.55 / 1.31; $15,931; 0.84) | $2 (0.66 / 1.32; $1,578; 0.93) |
| `s2` (0.94), delivered | $48 (0.51 / 0.64; $38,260; 0.64) | $5 (0.57 / 0.65; $3,788; 0.70) | $43 (0.82 / 1.36; $18,997; 1.22) | $6 (0.95 / 1.24; $1,121; 1.18) |

- Candidate `s1`, what differs from the delivered settings: `DoubleStochasticPeriod` 12 → 10, `MacdCrossLookback` 3 → 2, `MacdSlowPeriod` 42 → 34, bar period (minutes) 30 → 40 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `DoubleStochasticPeriod` 12 → 10, `MacdCrossLookback` 3 → 2, `MacdFastPeriod` 8 → 12, `MacdSlowPeriod` 42 → 18, bar period (minutes) 30 → 40 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5832 sets per market.

First-grid choice: DoubleStochasticPeriod=10, EndTime=111500, FlattenAtWindowEnd=False, MacdCrossLookback=2, MacdFastPeriod=8, MacdSlowPeriod=34, MacdSmoothPeriod=6, StartTime=71500, BarMinutes=40 (NQ); DoubleStochasticPeriod=10, EndTime=111500, FlattenAtWindowEnd=False, MacdCrossLookback=2, MacdFastPeriod=8, MacdSlowPeriod=34, MacdSmoothPeriod=6, StartTime=71500, BarMinutes=40 (ES).
Bars: [40, 57, 74] -> [20, 30, 40, 57] (lower edge, beyond it).

- DoubleStochasticPeriod: NQ [8, 10, 12], ES [8, 10, 12] (refined: half-gaps)
- EndTime: NQ [111500], ES [111500] (clock time, the list's step (dropped: grid cap))
- MacdCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- MacdFastPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- MacdSlowPeriod: NQ [34, 42, 50], ES [34, 42, 50] (upper edge, beyond it)
- MacdSmoothPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- StartTime: NQ [71500], ES [71500] (refined: half-gaps (dropped: grid cap))

Sets per market per bar period: 243; per market: 972.

</details>

**Capacity alternative** (candidate `s1h`, score 0.76; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `FlattenAtWindowEnd` false → true, `DoubleStochasticPeriod` 12 → 14, `MacdCrossLookback` 3 → 1, `MacdFastPeriod` 8 → 12, `MacdSlowPeriod` 42 → 18, bar period (minutes) 30 → 40.
- **To get it from the delivered settings, ES and MES:** `FlattenAtWindowEnd` false → true, `DoubleStochasticPeriod` 12 → 14, `MacdCrossLookback` 3 → 1, `MacdFastPeriod` 8 → 12, `MacdSlowPeriod` 42 → 18, bar period (minutes) 30 → 40.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 395 | $48 | 0.51 | 0.64 | 1.29 | $38,260 |
| Capacity alternative | NQ | 266 | $19 | 0.38 | 1.07 | 1.21 | $30,180 |
| Delivered | MNQ | 376 | $5 | 0.57 | 0.65 | 1.32 | $3,788 |
| Capacity alternative | MNQ | 256 | $2 | 0.39 | 1.13 | 1.22 | $3,262 |
| Delivered | ES | 378 | $43 | 0.82 | 1.36 | 1.56 | $18,997 |
| Capacity alternative | ES | 234 | $17 | 0.55 | 1.31 | 1.44 | $15,931 |
| Delivered | MES | 243 | $6 | 0.95 | 1.24 | 1.66 | $1,121 |
| Capacity alternative | MES | 138 | $2 | 0.66 | 1.32 | 1.57 | $1,578 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $314,521, $35 a day); two thirds up to 10 ($1,570,416, $124 a day); most net result a day at 25 contracts ($3,921,794, $179 a day); participation limit: up to 1 contract (1.9% of the entries and 2.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $48,600, $5 a day); two thirds up to 12 ($194,243, $16 a day); most net result a day at 34 contracts ($549,994, $25 a day); participation limit: up to 1 contract (3.5% of the entries and 7.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $896,206, $139 a day); two thirds up to 59 ($5,857,558, $675 a day); the net result a day still grows at 150 contracts, the largest size searched ($14,858,710, $1,126 a day); participation limit: up to 5 contracts (0.0% of the entries and 0.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $105,763, $20 a day); two thirds up to 61 ($713,541, $99 a day); the net result a day still grows at 150 contracts, the largest size searched ($1,748,640, $162 a day); participation limit: up to 2 contracts (0.0% of the entries and 0.7% of those exits exceed it at one contract).
- Of the capacity alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `DoubleStochasticPeriod` 14 (the largest value tested); `MacdSlowPeriod` 18 (the smallest value tested); `MacdSmoothPeriod` 6 (the smallest value tested); `BarMinutes` 40 (the smallest value tested).
- Walk-forward inside the holding family of the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: −0.93 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.25, the reference set-up 0.62); NQ, chosen from both instruments' earlier years: −0.71 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.25, the reference set-up 0.62); ES, chosen from the instrument's own earlier years: −0.80 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.57, the reference set-up 0.23); ES, chosen from both instruments' earlier years: −0.20 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.57, the reference set-up 0.23). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**
