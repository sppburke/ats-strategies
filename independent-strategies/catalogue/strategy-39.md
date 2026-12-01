# Strategy 39: the author's open-source classes

Written 2026-12-01 09:51 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-39.md`](../../strategies/strategy-39.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 39 | ES | Incubator | armed | 113 | 16 | 31.2 | 0.58 | -$7,362 | -$65 | -$9,688 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 185). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy39_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 39 trades opposing MACD and signal-line crosses when the signal line is at an extreme. The enhanced edition adds direction and order-size controls and trades throughout the chart session.

- **Entry rule:** On each primary bar close, the strategy checks the signal-line value MACD1.Avg[0]. If it is strictly below MACDMinimum and the MACD line crosses above its signal line with a one-bar lookback, EnterShort(Quantity, "") submits a market order when Direction permits shorts. If the signal line is strictly above MACDMaximum and the MACD line crosses below it with a one-bar lookback, EnterLong(Quantity, "") submits a market order when Direction permits longs. The conditions do not require a flat position.
- **Exits:** ExitShort submits a market exit when the MACD line crosses below ShortMACDexit within one bar. ExitLong submits a market exit when the line crosses above LongMACDexit within one bar. Both use Quantity and empty order and entry-signal names. Each close evaluates short entry, short exit, long entry, then long exit as four separate conditions. Direction gates only entries. IsExitOnSessionCloseStrategy=false allows positions to remain open across sessions. The class submits no protective stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. OnBarUpdate returns when BarsInProgress differs from zero or CurrentBars[0] is below one. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class has no intraday time gate or weekday filter. A primary instrument other than ES triggers an informational message during data loading and proceeds to the same trading logic.
- **Size:** Quantity=1 is the default, and its minimum is one contract. Each entry uses Quantity and each explicit exit uses Convert.ToInt32(Quantity). Direction=TradeDir.Both allows both entries. The other selections are TradeDir.Long and TradeDir.Short.
- **Documented set-up:** The December 2021 release described 36-range bars with the signal-line extremes at +12 and −18 and both MACD exits at zero. The performance sheet for the year ending March 1, 2022 identifies the original market as NQ. The August 2023 portfolio listed the base strategy on ES 10-minute bars with two contracts. The Q2 2025 incubator sheet listed RTY 60-minute and ES 20-minute bars, both with the same four MACD levels. In July 2026 the Q3/Q4 table specified ES 20-minute bars, both directions and all-session trading in US Central for the enhanced class. The v4 defaults are MACDMaximum=12, MACDMinimum=-18, LongMACDexit=0, ShortMACDexit=0, Quantity=1 and Direction=TradeDir.Both. The MACD calculation uses close prices and lengths 12, 26 and 9.
- **Needs:** The strategy uses the native NinjaTrader MACD on the primary close and displays it on the chart. It adds no data series. For historical fills, OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 request single-tick data.
- **Limits:** The July 10 release post is absent from the archive. The July 11 post records the release and the July 16 post documents v4. The deployment table gives the market, bars, side and window. The Live Strategy Book also lists this ES deployment as all-session Central. The July 16 release note gives the one-contract default. The enhanced class's four MACD levels come from the packaged source.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:2-5`, `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:65-79`, `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:83-105`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:37-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:111-115`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:117-122`, `strategies/strategy-39.md:28-33`, `strategies/strategy-39.md:46-48`, `strategies/strategy-39.md:71-77`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:64-64`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:11-27`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:29-64`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:66-85`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:87-115`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:117-144`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:51-51`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-166`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:35-36`, `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174-174`.

**Files.** [`Strategy39_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES | 20 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 20 | 2019-01-01 to 2026-11-13 | 284 | $37,455 | 0.22 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 20-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `LongMACDexit=0`, `ShortMACDexit=0`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `ShortEntryCrossLookback=1`, `ShortExitCrossLookback=1`, `LongEntryCrossLookback=1`, `LongExitCrossLookback=1`.
- **To know before running it:** Needs tick data: the source requests High historical order fill resolution at one tick. Signals run on primary bar closes. On NQ, MNQ and MES the source prints an intended-instrument warning at data loading. Trading continues.
- **Comparison with the author's class:** 1,892 identical trades on NQ, 20-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.90 against 0.40 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.85 against 0.36). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy39_EnhancedOptimized.cs`](../optimized-originals/Strategy39_EnhancedOptimized.cs), labeled `Strategy39_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 10-minute bars. ES and MES: 10-minute bars, and set `MACDMaximum=12`, `MACDMinimum=-18`, `LongMACDexit=2`, `ShortMACDexit=2`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MACDMaximum`, `MACDMinimum`, `LongMACDexit`, `ShortMACDexit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (170 trades), ES (221 trades).
- **Changed from the reference set-up, NQ and MNQ:** `LongMACDexit` 0 → 10, `ShortMACDexit` 0 → 10, bar period (minutes) 20 → 10.
- **Changed from the reference set-up, ES and MES:** `LongMACDexit` 0 → 2, `ShortMACDexit` 0 → 2, bar period (minutes) 20 → 10.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 237 | $29 | 0.23 | 0.30 | 1.11 | $94,868 |
| Optimized (delivered) | NQ | 170 | $52 | 0.45 | 0.72 | 1.33 | $32,605 |
| Reference set-up | MNQ | 237 | $3 | 0.20 | 0.30 | 1.09 | $9,440 |
| Optimized (delivered) | MNQ | 170 | $5 | 0.45 | 0.71 | 1.33 | $3,292 |
| Reference set-up | ES | 283 | $17 | 0.21 | 0.62 | 1.10 | $45,868 |
| Optimized (delivered) | ES | 221 | $51 | 0.67 | 1.42 | 1.48 | $50,924 |
| Reference set-up | MES | 226 | $4 | 0.46 | 0.60 | 1.20 | $2,715 |
| Optimized (delivered) | MES | 174 | $11 | 1.22 | 1.37 | 1.93 | $1,826 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $29 → $52 (Sharpe 0.23 → 0.45, since 2024 0.30 → 0.72); MNQ $3 → $5 (Sharpe 0.20 → 0.45, since 2024 0.30 → 0.71); ES $17 → $51 (Sharpe 0.21 → 0.67, since 2024 0.62 → 1.42); MES $4 → $11 (Sharpe 0.46 → 1.22, since 2024 0.60 → 1.37).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $52 → $49; MNQ $5 → $5; ES $51 → $48; MES $11 → $10.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 107%; MNQ 108%; ES 112%; MES 75%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 −$15,175, 2021 −$1,230, 2022 $20,645, 2023 $8,590, 2024 $25,324, 2025 $69,797, 2026 −$2,508; ES 2019 −$3,738, 2020 −$22,554, 2021 −$8,232, 2022 $30,295, 2023 $2,368, 2024 $20,429, 2025 $73,590, 2026 $11,977.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 8: 0.62, 9: 0.56, **10: 0.62**, 11: 0.37, 12: 0.73 (mean 0.58; the five side by side 0.63, mean correlation of their daily results 0.82; 4% of their entries and 10% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 8: 0.62, 9: 0.84, **10: 1.08**, 11: 1.06, 12: 1.03 (mean 0.93; the five side by side 0.98, mean correlation of their daily results 0.84; 4% of their entries and 11% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $1,817,792, $234 a day); two thirds up to 28 ($10,126,051, $967 a day); most net result a day at 85 contracts ($30,569,812, $1,589 a day); participation limit: not met even by one contract (31.2% of the entries and 57.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 8 contracts (capital about $297,211, $38 a day); two thirds up to 53 ($1,961,747, $187 a day); the net result a day still grows at 150 contracts, the largest size searched ($5,537,397, $319 a day); participation limit: not met even by one contract (12.9% of the entries and 15.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 15 contracts (capital about $3,634,353, $691 a day); two thirds up to 111 ($26,927,048, $3,797 a day); the net result a day still grows at 150 contracts, the largest size searched ($36,409,842, $4,674 a day); participation limit: not met even by one contract (7.2% of the entries and 15.8% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 30 contracts (capital about $821,249, $284 a day); two thirds up to 150 or more (the largest size searched) ($4,075,468, $1,173 a day); the net result a day still grows at 150 contracts, the largest size searched ($4,075,468, $1,173 a day); participation limit: not met even by one contract (13.8% of the entries and 30.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 5.3% late there; 97% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($489 a day, Sharpe 0.56), two thirds up to 8 ($489 a day, Sharpe 0.56); ES: at least nine tenths of the executed exits on time up to 25 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 5.0% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 25 ($1,356 a day, Sharpe 0.70), two thirds up to 25 ($1,356 a day, Sharpe 0.70).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.90 against 0.40 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.85 and 0.36): on NQ 0.50 over the whole history and 0.74 for 2024-26 (reference set-up: 0.16 and 0.22), on ES 0.68 and 1.47 (0.22 and 0.86), on MNQ 0.48 and 0.72 (0.12 and 0.22), on MES 1.20 and 1.39 (0.58 and 0.83). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.04 on NQ and 0.01 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.78 and 1.02 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `LongMACDexit` 10 (the largest value tested); `ShortMACDexit` 10 (the largest value tested); `BarMinutes` 10 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.90. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.62. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.87. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.01 (the study's final choice, `s1`, on the same days 0.78, the reference set-up 0.20); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.04 (the study's final choice, `s1`, on the same days 0.78, the reference set-up 0.20); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.20 (the study's final choice, `s1`, on the same days 1.02, the reference set-up 0.33); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.01 (the study's final choice, `s1`, on the same days 1.02, the reference set-up 0.33). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.40) | $29 (0.23 / 0.30; $94,868; 0.19) | $3 (0.20 / 0.30; $9,440; 0.17) | $17 (0.21 / 0.62; $45,868; 0.54) | $4 (0.46 / 0.60; $2,715; 0.70) |
| `s1` (0.90), delivered | $52 (0.45 / 0.72; $32,605; 0.62) | $5 (0.45 / 0.71; $3,292; 0.60) | $51 (0.67 / 1.42; $50,924; 1.08) | $11 (1.22 / 1.37; $1,826; 1.30) |
| `s1b` (0.62) | $35 (0.31 / 0.93; $71,809; 0.60) | $3 (0.30 / 0.89; $6,963; 0.57) | $25 (0.34 / 1.01; $57,799; 0.59) | $6 (0.71 / 0.97; $2,228; 0.72) |
| `s2` (0.87) | **$60 (0.54 / 0.93; $30,805; 0.71)** | **$6 (0.57 / 0.97; $3,424; 0.72)** | $50 (0.58 / 1.29; $53,206; 0.92) | $11 (1.08 / 1.30; $2,080; 1.15) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `LongMACDexit` 10 → 0, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 26 → 18, `MacdSmoothPeriod` 9 → 6; ES and MES: `LongMACDexit` 2 → 0, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 26 → 18, `MacdSmoothPeriod` 9 → 6.
- Candidate `s2`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `MacdFastPeriod` 12 → 14, `MacdSlowPeriod` 26 → 30, bar period (minutes) 10 → 8 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: LongMACDexit=10, MacdFastPeriod=12, MacdSlowPeriod=26, MacdSmoothPeriod=9, ShortMACDexit=10, BarMinutes=10 (NQ); LongMACDexit=2, MacdFastPeriod=12, MacdSlowPeriod=26, MacdSmoothPeriod=9, ShortMACDexit=2, BarMinutes=10 (ES).
Bars: [10, 20, 30] -> [6, 8, 10, 20] (lower edge, beyond it).

- LongMACDexit: NQ [10, 20, 30], ES [2, 4, 6] (upper edge, beyond it)
- MacdFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- MacdSlowPeriod: NQ [22, 26, 30], ES [22, 26, 30] (refined: half-gaps)
- MacdSmoothPeriod: NQ [9, 11, 13], ES [9, 11, 13] (upper edge, beyond it)
- ShortMACDexit: NQ [10, 20, 30], ES [2, 4, 6] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b03](../optimized-originals/reviews/b03.md), 2026-11-30 20:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 7, 9, 14; corrected or answered since: 14. The reviewer on the weight of the evidence (figures as they were on that day): 486/972 settings, neighbourhood 0.53, first-grid joint walk-forward 0.04/0.01. In 2025 alone the minis made $69,945/$73,649. Top shares are 107%/112%, and doubled costs leave $50/$48. Positions can carry across sessions without a protective stop.


### `Strategy39`

*Version:* the author's release.

Strategy 39 buys downward MACD crosses in the upper extreme and sells upward crosses in the lower extreme. The MACD line crossing a separate exit level closes each side, and positions can carry across sessions.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy reads the current signal average of MACD(Close, 12, 26, 9). If MACD1.Avg[0] < MACDMinimum and the MACD line crosses above its average within one bar, it submits a short market entry. If MACD1.Avg[0] > MACDMaximum and the line crosses below its average within one bar, it submits a long market entry. The defaults are MACDMinimum=-18 and MACDMaximum=12.
- **Exits:** A one-bar cross below ShortMACDexit=0 by the MACD line submits a short market exit. A one-bar cross above LongMACDexit=0 submits a long market exit. The four independent tests run in the order short entry, short exit, long entry, long exit. Orders use empty signal names. The source sets IsExitOnSessionCloseStrategy=false and defines no stop-loss or profit-target orders.
- **Filters and limits:** The code returns on secondary-series updates or when CurrentBars[0] < 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Entries have no clock, weekday or flat-position filter.
- **Size:** Both market entries and both market exits pass Convert.ToInt32(DefaultQuantity). The platform's default order quantity supplies the size for each side.
- **Documented set-up:** The December 2021 release and its source specify NQ 36-range bars with MACDMaximum=12, MACDMinimum=-18, LongMACDexit=0, ShortMACDexit=0 and IsExitOnSessionCloseStrategy=false. The author suggested entry levels of 6 and -9 for an 18-range chart. The August 2023 portfolio listed ES 10-minute bars and two contracts. The Q2 2025 incubator lists the four source thresholds on ES 20-minute and RTY 60-minute bars. The July 2026 roster lists Strategy 39 on ES 20-minute bars, both directions, all-session.
- **Needs:** The source uses the built-in NinjaTrader MACD on primary Close and adds it to the chart. It adds no data series or custom indicators. Its historical fill settings are OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1, so reproducing those fills requires tick history.
- **Limits:** The July 2026 roster names the deployment by number. Its row omits the implementing class and MACD levels. The Q2 2025 incubator identifies the original class and its settings directly.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-39.md:19-33`, `strategies/strategy-39.md:47`, `strategies/strategy-39.md:71-77`, `downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs:26-73`, `downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs:76-110`, `downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs:112-139`, `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:2-5`, `content/strategy-descriptions/2021-12-30-automated-trading-strategy-39/index.md:67-103`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:166`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:35-36`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:64`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy39_Enhanced.cs:25-36`.

**Files.** [`Strategy39.cs`](../../downloads/gdrive/copy-of-strategy-39__14EIVT3aj3aZ5i3beChpNBR1GVDLAGYxr/src/Strategies/Strategy39.cs).

**The author's published back-tests and sheets.**

5 rows of the author's own result sheets and posts name this class (3 backtest, 2 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | ES | 10 minute | 2022-07-01 to 2023-07-01 | $20,587 | 4.01 | -$2,925 | 25 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $68,405 | 1.37 | -$17,000 | 561 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:51` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 560 | -$5,845 | -0.30 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 20-minute bars; `MACDMaximum=12`, `MACDMinimum=-18`, `LongMACDexit=0`, `ShortMACDexit=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `ShortEntryCrossLookback=1`, `ShortExitCrossLookback=1`, `LongEntryCrossLookback=1`, `LongExitCrossLookback=1`.
- **To know before running it:** Needs tick data: the author configured High one-tick fills. The study uses High one-minute fills because tick history starts in late November 2025, and the signal evaluates at bar close.
- **Comparison with the author's class:** 1,892 identical trades on NQ, 20-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.75 against -0.00 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.71 against -0.04). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy39Optimized.cs`](../optimized-originals/Strategy39Optimized.cs), labeled `Strategy39Optimized`; its defaults are the settings for NQ and MNQ on 10-minute bars. ES and MES: 10-minute bars, and set `MACDMaximum=12`, `MACDMinimum=-18`, `LongMACDexit=2`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MACDMaximum`, `MACDMinimum`, `LongMACDexit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (205 trades), ES (273 trades).
- **Changed from the reference set-up, NQ and MNQ:** `LongMACDexit` 0 → 10, `MACDMaximum` 12 → 60, `MACDMinimum` -18 → -90, `MacdSmoothPeriod` 9 → 6, bar period (minutes) 20 → 10.
- **Changed from the reference set-up, ES and MES:** `LongMACDexit` 0 → 2, `MacdSmoothPeriod` 9 → 6, bar period (minutes) 20 → 10.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,878 | −$106 | −0.44 | −0.62 | 0.91 | $336,209 |
| Optimized (delivered) | NQ | 205 | $40 | 0.35 | 0.54 | 1.23 | $42,167 |
| Reference set-up | MNQ | 1,840 | −$12 | −0.47 | −0.62 | 0.91 | $33,578 |
| Optimized (delivered) | MNQ | 205 | $4 | 0.35 | 0.51 | 1.23 | $4,439 |
| Reference set-up | ES | 283 | $17 | 0.21 | 0.62 | 1.10 | $45,868 |
| Optimized (delivered) | ES | 273 | $39 | 0.52 | 1.25 | 1.32 | $48,651 |
| Reference set-up | MES | 226 | $4 | 0.46 | 0.60 | 1.20 | $2,715 |
| Optimized (delivered) | MES | 214 | $8 | 1.00 | 1.20 | 1.63 | $2,270 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$106 → $40 (Sharpe −0.44 → 0.35, since 2024 −0.62 → 0.54); MNQ −$12 → $4 (Sharpe −0.47 → 0.35, since 2024 −0.62 → 0.51); ES $17 → $39 (Sharpe 0.21 → 0.52, since 2024 0.62 → 1.25); MES $4 → $8 (Sharpe 0.46 → 1.00, since 2024 0.60 → 1.20).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $40 → $37; MNQ $4 → $4; ES $39 → $35; MES $8 → $8.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 147%; MNQ 150%; ES 129%; MES 82%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 −$9,641, 2021 $715, 2022 $8,917, 2023 $12,030, 2024 $18,030, 2025 $76,413, 2026 −$24,784; ES 2019 −$3,375, 2020 −$20,582, 2021 −$8,383, 2022 $16,701, 2023 $3,935, 2024 $11,820, 2025 $65,060, 2026 $13,900.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 8: 0.59, 9: 0.71, **10: 0.54**, 11: 0.48, 12: 0.44 (mean 0.55; the five side by side 0.59, mean correlation of their daily results 0.83; 5% of their entries and 11% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 8: 0.62, 9: 0.62, **10: 0.88**, 11: 0.75, 12: 0.85 (mean 0.74; the five side by side 0.79, mean correlation of their daily results 0.85; 6% of their entries and 11% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,103,895, $110 a day); two thirds up to 14 ($5,142,040, $376 a day); most net result a day at 38 contracts ($13,934,028, $576 a day); participation limit: not met even by one contract (26.3% of the entries and 58.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $151,165, $15 a day); two thirds up to 25 ($943,939, $69 a day); most net result a day at 76 contracts ($2,868,908, $113 a day); participation limit: not met even by one contract (13.2% of the entries and 17.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $1,668,995, $247 a day); two thirds up to 47 ($11,214,779, $1,224 a day); the net result a day still grows at 150 contracts, the largest size searched ($35,878,289, $2,135 a day); participation limit: not met even by one contract (9.2% of the entries and 16.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $371,851, $105 a day); two thirds up to 102 ($2,686,834, $564 a day); the net result a day still grows at 150 contracts, the largest size searched ($3,941,973, $728 a day); participation limit: not met even by one contract (13.6% of the entries and 29.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.9% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($71 a day, Sharpe 0.30), two thirds up to 8 ($200 a day, Sharpe 0.22); ES: at least nine tenths of the executed exits on time up to 25 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 5.5% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 25 ($936 a day, Sharpe 0.48), two thirds up to 25 ($936 a day, Sharpe 0.48).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.75 against −0.00 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.71 and −0.04): on NQ 0.45 over the whole history and 0.64 for 2024-26 (reference set-up: −0.44 and −0.79), on ES 0.56 and 1.19 (0.22 and 0.86), on MNQ 0.44 and 0.62 (−0.46 and −0.80), on MES 0.97 and 1.10 (0.58 and 0.83). **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$15,639 together and 2023 to 2026 net $94,715. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.20 on NQ and −0.15 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.64 and 0.90 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `BarMinutes` 10 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.75. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.50. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.78 (the study's final choice, `s1`, on the same days 0.64, the reference set-up −0.77); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.20 (the study's final choice, `s1`, on the same days 0.64, the reference set-up −0.77); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.68 (the study's final choice, `s1`, on the same days 0.90, the reference set-up 0.33); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.15 (the study's final choice, `s1`, on the same days 0.90, the reference set-up 0.33). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.00) | −$106 (−0.44 / −0.62; $336,209; −0.62) | −$12 (−0.47 / −0.62; $33,578; −0.63) | $17 (0.21 / 0.62; $45,868; 0.54) | $4 (0.46 / 0.60; $2,715; 0.70) |
| `s1` (0.75), delivered | $40 (0.35 / 0.54; $42,167; 0.54) | $4 (0.35 / 0.51; $4,439; 0.53) | $39 (0.52 / 1.25; $48,651; 0.88) | $8 (1.00 / 1.20; $2,270; 1.04) |
| `s1b` (0.50) | $66 (0.28 / 0.50; $122,875; 0.43) | $5 (0.21 / 0.38; $12,466; 0.38) | $86 (0.63 / 1.03; $86,036; 0.66) | $8 (0.53 / 0.88; $7,605; 0.52) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `MACDMaximum` 60 → 12, `MacdFastPeriod` 12 → 16; ES and MES: `MACDMaximum` 12 → 2, `MacdFastPeriod` 12 → 16.

- **Independent review** ([b09](../optimized-originals/reviews/b09.md), 2026-12-01 01:39; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 12, 13, 14; corrected or answered since: 5, 13. The reviewer on the weight of the evidence (figures as they were on that day): Among 576 sets the winner's neighborhood scored 0.42, with 18% overfitting. Walk-forward was −0.20/−0.15. The best 5% supplied 146%/129% of net. Doubling costs left $38/$36, but NQ made $76,630 of its $82,130 total in 2025 and lost $24,685 in 2026. The class has no protective stop.
