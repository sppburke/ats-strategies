# Strategy 99: the author's open-source classes

Written 2026-12-01 20:35 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-99.md`](../../strategies/strategy-99.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 99 | NQ | Incubator | armed | 95 | 27 | 55.6 | 1.49 | $4,560 | $48 | -$5,005 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 69). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `AutoStrategy99_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

This long-only strategy buys when current-bar average true range compares below a fixed point threshold during permitted sessions and weekdays. A parabolic stop trails the position, and the window-end setting can close it.

- **Entry rule:** At OnBarUpdate after the primary series reaches BarsRequiredToTrade, test ATR(14)[0].ApproxCompare(12.00000000004) < 0. The current primary bar must fall on Monday, Tuesday, Thursday, Friday or Saturday, pass the trading window and have Direction other than Short. Every qualifying bar calls EnterLong(Quantity, "") with a market order. The class has no crossover requirement or explicit flat-position check. Calculate follows the inherited platform setting.
- **Exits:** State.Configure installs SetParabolicStop(CalculationMode.Percent, 0.0025), a trailing stop-market order with a 0.25% setting. With the time filter active and FlattenAtWindowEnd=true, every outside-window update after the bars gate calls ExitLong() for a long or ExitShort() for a short if still positioned, then returns. FlattenAtWindowEnd=false skips that market exit. The source header also identifies session-close handling. The class leaves the native session-close settings inherited. It sets no profit target.
- **Filters and limits:** EnableTimeFilter=true, StartTime=113000 and EndTime=150000 use the platform clock in US Central. The start is inclusive and the end exclusive. If the end precedes the start the window wraps midnight. Equal endpoints give an empty window while enabled. EnableTimeFilter=false bypasses both the window entry gate and its flatten path. Direction=TradeDir.Long by default. Both also permits long entries, and Short suppresses all entries. CurrentBars[0] must be at least BarsRequiredToTrade.
- **Size:** The source defaults to Quantity=1. Each market entry passes the current value of Quantity, whose minimum is one.
- **Documented set-up:** The July 2026 Q3/Q4 table specifies NQ, 1,400-tick bars, long-only, 11:30–15:00 US Central. The source uses those hours and defaults to EnableTimeFilter=true, StartTime=113000, EndTime=150000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Long. The August 16 deployment report confirms the 1,400-tick bars. On September 6 the author announced a change from one to three contracts for Strategy 99. On September 13 he reported that the sizing changes had gone live.
- **Needs:** Uses the built-in ATR, the NinjaTrader floating-point ApproxCompare extension and the managed parabolic stop. ATR(14) is also displayed on the chart. The class adds no instrument or secondary series. Building the published 1,400-tick primary bars requires historical tick data.
- **Limits:** The weekday comes from the current primary bar timestamp. With the time filter enabled, the first eligible update outside the window can submit an exit after the clock has passed EndTime. The NQ instrument check emits a warning and continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:87-91`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:113-115`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-8`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:68-69`, `forwardtest/strategy/strategy-99.md:20-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:1-9`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:14-19`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:22-30`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:32-60`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:61-76`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:78-101`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs:103-127`, `content/strategy-descriptions/2026-08-16-wave-4-4-weeks-in-the-intermittent/index.md:75-75`, `content/strategy-descriptions/2026-09-06-wave-4-7-weeks-into-a-24-week-test/index.md:96-102`, `content/strategy-descriptions/2026-09-13-wave-4-8-weeks-into-a-24-week-test/index.md:137-141`, `data/ocr/2b8f04aca3af2c6e782614478bb48f0d344bb58cd8c19892f7c4eac921930454.txt:9-9`.

**Files.** [`AutoStrategy99_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/AutoStrategy99_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 1400 tick | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1400 | 2026-08-13 to 2026-11-13 | 23 | $5,920 | 3.16 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); `EnableTimeFilter=true`, `StartTime=113000`, `EndTime=150000`, `FlattenAtWindowEnd=true`, `Quantity=3`, `Direction=Long`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `AtrPeriod=14`, `AtrThresholdPoints=12.00000000004`, `ParabolicStopFraction=0.0025`.
- **To know before running it:** Documented on Tick bars. Needs tick data: reproducing the documented NQ 1,400-tick deployment requires tick history. The study uses minute bars. The class prints an intended-instrument warning on ES, MNQ and MES and continues trading. Keep all digits of AtrThresholdPoints=12.00000000004 when reproducing the default manually. The deployment formatter preserves them.
- **Comparison with the author's class:** 67 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.42 against -0.39 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.48 against -0.32). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy99_EnhancedOptimized.cs`](../optimized-originals/AutoStrategy99_EnhancedOptimized.cs), labeled `AutoStrategy99_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, and set `AtrThresholdPoints=4`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `AtrThresholdPoints` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (352 trades), ES (156 trades).
- **First search:** 3 of its 8 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 2,430 of the 2,430 parameter sets of the 5 runs NinjaTrader had made of the class by then. 2 of them were repeated in NinjaTrader afterwards: 972 of 972 parameter sets identical. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `FlattenAtWindowEnd` true → false, `AtrPeriod` 14 → 25, `AtrThresholdPoints` 12.00000000004 → 20.0000000001, `EndTime` 150000 → 170000, `ParabolicStopFraction` 0.0025 → 0.0015, `StartTime` 113000 → 123000.
- **Changed from the reference set-up, ES and MES:** `FlattenAtWindowEnd` true → false, `AtrPeriod` 14 → 25, `AtrThresholdPoints` 12.00000000004 → 4, `EndTime` 150000 → 170000, `ParabolicStopFraction` 0.0025 → 0.0015, `StartTime` 113000 → 123000.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 66 | −$0.1 | −0.02 | −0.58 | 0.98 | $1,670 |
| Optimized (delivered) | NQ | 331 | $2 | 0.18 | 0.58 | 1.10 | $7,633 |
| Reference set-up | MNQ | 42 | $0.02 | 0.07 | −0.58 | 1.07 | $138 |
| Optimized (delivered) | MNQ | 231 | −$0.02 | −0.02 | 0.58 | 0.99 | $951 |
| Reference set-up | ES | 1,686 | −$13 | −0.34 | −0.64 | 0.93 | $34,449 |
| Optimized (delivered) | ES | 156 | $3 | 0.58 | 0.58 | 1.50 | $3,428 |
| Reference set-up | MES | 939 | −$2 | −0.61 | −0.83 | 0.87 | $4,097 |
| Optimized (delivered) | MES | 2 | $0.03 | 0.35 | 0.58 | 4.85 | $10 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$0.1 → $2 (Sharpe −0.02 → 0.18, since 2024 −0.58 → 0.58); MNQ $0.02 → −$0.02 (Sharpe 0.07 → −0.02, since 2024 −0.58 → 0.58); ES −$13 → $3 (Sharpe −0.34 → 0.58, since 2024 −0.64 → 0.58); MES −$2 → $0.03 (Sharpe −0.61 → 0.35, since 2024 −0.83 → 0.58). **On MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MNQ.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $2 → −$2; MNQ −$0.02 → −$0.4; ES $3 → $1; MES $0.03 → $0.02.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 472%; MNQ no profit; ES 111%; MES 126%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$3,188, 2020 $2,791, 2021 $4,090, 2022 $0, 2023 −$673, 2024 $800, 2025 $0, 2026 $0; ES 2019 $1,392, 2020 $1,540, 2021 $3,142, 2022 $0, 2023 −$75, 2024 $512, 2025 $0, 2026 $0.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $33,397, $2 a day); two thirds up to 1 ($33,397, $2 a day); most net result a day at 2 contracts ($67,104, $2 a day); participation limit: not met even by one contract (9.1% of the entries and 60.4% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (53.7% of the entries and 82.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $52,544, $9 a day); two thirds up to 16 ($280,402, $34 a day); most net result a day at 45 contracts ($791,103, $53 a day); participation limit: up to 2 contracts (0.6% of the entries and 0.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 10 contracts (capital about $2,762, $0.3 a day); two thirds up to 63 ($16,475, $1 a day); the net result a day still grows at 150 contracts, the largest size searched ($38,012, $2 a day); participation limit: not met even by one contract (0.0% of the entries and 50.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.5% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($2 a day, Sharpe 0.22), two thirds up to 2 ($4 a day, Sharpe 0.18); ES: at least nine tenths of the executed exits on time up to 40 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.6% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($24 a day, Sharpe 0.55), two thirds up to 40 ($86 a day, Sharpe 0.41).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.42 against −0.39 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.48 and −0.32): on NQ 0.25 over the whole history and 0.58 for 2024-26 (reference set-up: 0.01 and −0.58), on ES 0.52 and 0.58 (−0.21 and −0.48), on MNQ −0.04 and 0.58 (0.09 and −0.58), on MES 0.32 and 0.58 (−0.65 and −0.72). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$37 on MNQ, against $3,819 on NQ, $6,511 on ES and $40 on MES. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$10 together and 2024 to 2026 net $50. **This strategy stops trading in the back-test:** the delivered version enters its last trade on NQ on 2024-05-21 and on ES on 2024-05-21; the reference set-up enters its last trade on NQ on 2024-07-04 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.59 on NQ and −0.50 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.60 and 0.93 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `StartTime` 123000 (the largest value tested).
- Candidate `s1` scored −0.23. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.47. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.42. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.33 (the study's final choice, `s2`, on the same days 0.60, the reference set-up −0.07); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.59 (the study's final choice, `s2`, on the same days 0.60, the reference set-up −0.07); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.00 (the study's final choice, `s2`, on the same days 0.93, the reference set-up −0.19); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.50 (the study's final choice, `s2`, on the same days 0.93, the reference set-up −0.19). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.39) | −$0.1 (−0.02 / −0.58; $1,670; −0.29) | $0.02 (0.07 / −0.58; $138; −0.24) | −$13 (−0.34 / −0.64; $34,449; −0.35) | −$2 (−0.61 / −0.83; $4,097; −0.68) |
| `s1` (-0.23) | $3 (0.30 / −0.58; $4,702; −0.08) | $0.02 (0.02 / −0.58; $508; −0.22) | $0.4 (0.16 / −0.50; $1,186; −0.12) | $0 (−0.23 / −0.80; $7; −0.51) |
| `s1b` (-0.47) | $2 (0.34 / −0.60; $2,506; −0.07) | $0.04 (0.07 / −0.94; $262; −0.30) | $0.1 (0.04 / −0.81; $1,489; −0.29) | −$0.05 (−1.32 / −1.14; $61; −1.21) |
| `s2` (0.42), delivered | $2 (0.18 / 0.58; $7,633; 0.42) | −$0.02 (−0.02 / 0.58; $951; 0.27) | $3 (0.58 / 0.58; $3,428; 0.55) | $0.03 (0.35 / 0.58; $10; 0.45) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `AtrPeriod` 25 → 20, `AtrThresholdPoints` 20.0000000001 → 16.00000000004, `EndTime` 170000 → 160000, `StartTime` 123000 → 113000, bar period (minutes) 30 → 27; ES and MES: `AtrPeriod` 25 → 20, `AtrThresholdPoints` 4 → 3.2, `EndTime` 170000 → 160000, `StartTime` 123000 → 113000, bar period (minutes) 30 → 27.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `FlattenAtWindowEnd` false → true, `AtrPeriod` 25 → 8, `AtrThresholdPoints` 20.0000000001 → 16.00000000004, `EndTime` 170000 → 160000, `StartTime` 123000 → 113000, bar period (minutes) 30 → 27; ES and MES: `FlattenAtWindowEnd` false → true, `AtrPeriod` 25 → 8, `AtrThresholdPoints` 4 → 3.2, `EndTime` 170000 → 160000, `StartTime` 123000 → 113000, bar period (minutes) 30 → 27.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: AtrPeriod=20, AtrThresholdPoints=16.00000000004, EndTime=160000, FlattenAtWindowEnd=False, ParabolicStopFraction=0.0015, StartTime=113000, BarMinutes=27 (NQ); AtrPeriod=20, AtrThresholdPoints=3.2, EndTime=160000, FlattenAtWindowEnd=False, ParabolicStopFraction=0.0015, StartTime=113000, BarMinutes=27 (ES).
Bars: [27, 30, 40, 50] -> [13, 20, 27, 30] (lower edge, beyond it).

- AtrPeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- AtrThresholdPoints: NQ [16.0, 20.0000000001, 24.0000000001], ES [3.2, 4.0, 4.8] (upper edge, beyond it)
- EndTime: NQ [160000, 170000, 180000], ES [160000, 170000, 180000] (upper edge, beyond it, by the list's step)
- ParabolicStopFraction: NQ [0.0005, 0.001, 0.0015], ES [0.0005, 0.001, 0.0015] (lower edge, beyond it (a level between 0 and 1))
- StartTime: NQ [103000, 113000, 123000], ES [103000, 113000, 123000] (clock time, the list's step)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b13](../optimized-originals/reviews/b13.md), 2026-12-01 03:35; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 10, 12, 13; corrected or answered since: 10, 12, 13. The reviewer on the weight of the evidence (figures as they were on that day): Only 24 of 1,944 sets qualified even at the reduced floor. Seven neighbors ranged from −0.32 to +0.25. Of 266 NQ trades, 232 were in 2019. MES had five trades and neither mini traded after the July 2026 release. The best 5% supplied 250%/306% of net. Doubled costs give **−$0.53/−$0.66**.
