# Strategy 82: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-82.md`](../../strategies/strategy-82.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 82 Short | NQ | Incubator | armed | 111 | 29 | 58.6 | 0.99 | -$350 | -$3 | -$27,510 |
| Strategy 82 Long | NQ | Incubator | live | 109 | 16 | 43.8 | 0.17 | -$18,900 | -$173 | -$18,900 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 122, 217). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy82`

*Version:* the author's release.

God's Touch trades crossings of zero by the slope of a linear regression on closing prices. It submits long and short entries during an afternoon and evening window and requests a parabolic trailing stop.

- **Entry rule:** Calculate=Calculate.OnBarClose. On a primary bar close, CrossAbove(LinRegSlope(Close, 14), 0, 1) triggers EnterLong and CrossBelow of the same series and level with the same one-bar lookback triggers EnterShort, subject to the time and weekday filters. Both are managed market entries with an empty signal name. The code does not require a flat position before submitting.
- **Exits:** During State.DataLoaded SetParabolicStop configures a managed trailing stop-market order for all entry signals. The call uses CalculationMode.Percent with FloorValue=100, isSimulatedStop=false, initial acceleration V1=0.02, maximum acceleration V2=0.2 and acceleration step V3=0.02. StopTargetHandling=StopTargetHandling.PerEntryExecution. An opposing entry can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no explicit profit target or exit when the entry window closes.
- **Filters and limits:** The strategy ignores secondary updates and returns while CurrentBars[0] < 1. BarsRequiredToTrade=1. The timestamp of the current primary bar must be strictly later than 14:02:00 and strictly earlier than 23:02:00. The code excludes Sunday, Monday and Tuesday. The author describes Wednesday through Friday trading, although the code also admits any available Saturday bar inside the window.
- **Size:** Each entry submits Convert.ToInt32(DefaultQuantity) contracts. EntriesPerDirection=5 and EntryHandling=EntryHandling.AllEntries are the code defaults. The published Analyzer panel uses eight entries per direction. There is no position-size calculation in the entry rule.
- **Documented set-up:** The May 2, 2024 release shows Last-price minute bars, instrument trading hours, break at end of day enabled, Standard historical fills, Slippage=0, commission disabled and EntriesPerDirection=8 for April 28, 2023 through April 28, 2024. Its NQ 06-24 row uses 67-minute bars, V1=0.8, V2=2.24, V3=0.58 and FloorValue=58. Its ES 06-24 row uses 59-minute bars, V1=0.22, V2=1.9, V3=1.8 and FloorValue=15. The release gives no timezone for its fixed 14:02–23:02 window. The author reported using an Eastern backtest clock in 2022. If that convention applied in 2024, the equivalent window was 13:02–22:02 Central. The June 2025 one-contract NQ chart identifies a six-minute TPv1 variant. The author does not identify it as the released Strategy82 class. The 2026 catalogue gives no updated bar period or stop parameters for its two NQ deployments.
- **Needs:** The strategy uses NinjaTrader's LinRegSlope on primary closes. The download includes the platform LinRegSlope and SUM sources. It adds no secondary data series and makes all signal decisions on bar close.
- **Limits:** The code passes FloorValue directly to CalculationMode.Percent. It contains no conversion from percentage points and no fallback protective order. On a Central platform, the reference still compares the local clock to 14:02 and 23:02. The source has no long-only or short-only switch to recreate the later direction-specific deployments.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-82.md:19-34`, `strategies/strategy-82.md:36-43`, `content/strategy-descriptions/2024-05-02-automated-trading-strategy-82-gods/index.md:2-5`, `content/strategy-descriptions/2024-05-02-automated-trading-strategy-82-gods/index.md:105-112`, `content/strategy-descriptions/2024-05-02-automated-trading-strategy-82-gods/index.md:124-140`, `data/ocr/2179658d1efe0bc66d522d4fb0961812521de7e0d3584a1fc8ad1d8a8db6e799.txt:5-8`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`, `content/ats-research/2025-06-08-using-ai-to-develop-prop-firm-strategies-86f/index.md:128-139`, `data/ocr/97fd1fd3d9bfb12db61de92908d9bbbb25cdb06eeb0dedc074e4999d3ec6dbac.txt:1-1`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs:25-70`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs:73-103`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs:105-129`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs:1473-1481`, `downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Indicators/@LinRegSlope.cs:50-94`.

**Files.** [`Strategy82.cs`](../../downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Strategies/Strategy82.cs), [`@LinRegSlope.cs`](../../downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Indicators/@LinRegSlope.cs), [`@SUM.cs`](../../downloads/gdrive/strategy82__1Svtxi9I9tHgdGXGRSEz5rCqdFvl2mikv/src/Indicators/@SUM.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| 6B | Minute 58 | 2019-01-01 to 2026-11-13 | 491 | -$9,836 | -0.44 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 67-minute bars; `V1=0.8`, `V2=2.24`, `V3=0.58`, `FloorValue=58.0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `SlopePeriod=14`, `SlopeThreshold=0`, `CrossLookbackBars=1`, `EntryStartHour=14`, `EntryStartMinute=2`, `EntryStartSecond=0`, `EntryEndHour=23`, `EntryEndMinute=2`, `EntryEndSecond=0`.
- **To know before running it:** Study set-up differs from the comparison set-up: the study uses the Eastern backtest window converted to 13:02–22:02 Central. The boxed comparison uses its hard-coded 14:02–23:02 on the Central platform. Both bounds are strict. A prior code-default run on 6B reported that the calculated parabolic stop price was at or below zero and that no trail stop was placed. Check the Analyzer log for stop placement.
- **Comparison with the author's class:** 322 identical trades on NQ, 67-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `EntriesPerDirection` 8 in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.92 against -0.11 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.94 against -0.08). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy82Optimized.cs`](../optimized-originals/Strategy82Optimized.cs), labeled `Strategy82Optimized`; its defaults are the settings for NQ and MNQ on 75-minute bars. ES and MES: 75-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (321 trades), ES (315 trades).
- **Reference set-up of the study:** the author's published set-up, expressed through settings that this copy exposes (`EntryStartHour=13`, `EntryEndHour=22`; clock times in US Central). The author's class as downloaded cannot be set to it; the comparison of trade lists was made at the class's own defaults.
- **Changed from the reference set-up, NQ and MNQ:** `V3` 0.58 → 1.8, `EntryEndHour` 22 → 20, `EntryStartHour` 13 → 12, `SlopePeriod` 14 → 20, `V1` 0.8 → 0.365, `V2` 2.24 → 2.8, bar period (minutes) 67 → 75.
- **Changed from the reference set-up, ES and MES:** `V3` 0.58 → 1.8, `EntryEndHour` 22 → 20, `EntryStartHour` 13 → 12, `SlopePeriod` 14 → 20, `V1` 0.8 → 0.365, `V2` 2.24 → 2.8, bar period (minutes) 67 → 75.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 340 | −$12 | −0.19 | −0.66 | 0.89 | $75,142 |
| Optimized (delivered) | NQ | 317 | $50 | 1.03 | 1.51 | 1.85 | $13,687 |
| Reference set-up | MNQ | 326 | −$1 | −0.21 | −0.69 | 0.88 | $7,512 |
| Optimized (delivered) | MNQ | 302 | $6 | 1.08 | 1.63 | 1.91 | $1,381 |
| Reference set-up | ES | 370 | $10 | 0.31 | −0.23 | 1.18 | $20,775 |
| Optimized (delivered) | ES | 310 | $5 | 0.20 | 0.54 | 1.12 | $11,398 |
| Reference set-up | MES | 217 | $1 | 0.20 | −0.26 | 1.11 | $2,023 |
| Optimized (delivered) | MES | 191 | $1 | 0.23 | 0.36 | 1.13 | $1,249 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$12 → $50 (Sharpe −0.19 → 1.03, since 2024 −0.66 → 1.51); MNQ −$1 → $6 (Sharpe −0.21 → 1.08, since 2024 −0.69 → 1.63); ES $10 → $5 (Sharpe 0.31 → 0.20, since 2024 −0.23 → 0.54); MES $1 → $1 (Sharpe 0.20 → 0.23, since 2024 −0.26 → 0.36). **On ES, MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on ES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $50 → $45; MNQ $6 → $5; ES $5 → $1; MES $1 → −$0.03.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 92%; MNQ 91%; ES 425%; MES 399%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $5,450, 2020 −$3,425, 2021 $6,951, 2022 $11,046, 2023 $9,553, 2024 $27,543, 2025 $24,637, 2026 $20,508; ES 2019 $1, 2020 $1,867, 2021 −$4,137, 2022 −$945, 2023 $2,417, 2024 $7,731, 2025 $5,548, 2026 −$2,471.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 71: 0.82, 73: 1.03, **75: 1.37**, 77: 0.15, 79: 0.40 (mean 0.75; the five side by side 0.86, mean correlation of their daily results 0.61; 3% of their entries and 67% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 71: 0.29, 73: 0.36, **75: 0.50**, 77: 0.52, 79: 0.06 (mean 0.35; the five side by side 0.44, mean correlation of their daily results 0.53; 3% of their entries and 64% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $620,461, $181 a day); two thirds up to 19 ($2,940,003, $635 a day); most net result a day at 54 contracts ($8,384,766, $995 a day); participation limit: not met even by one contract (39.7% of the entries and 67.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $81,426, $25 a day); two thirds up to 26 ($422,046, $97 a day); most net result a day at 80 contracts ($1,300,271, $160 a day); participation limit: not met even by one contract (29.5% of the entries and 62.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $78,627, $5 a day); two thirds up to 4 ($314,678, $14 a day); most net result a day at 9 contracts ($708,495, $18 a day); participation limit: up to 1 contract (6.5% of the entries and 6.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $8,784, $1 a day); two thirds up to 3 ($26,350, $1 a day); most net result a day at 6 contracts ($52,706, $2 a day); participation limit: not met even by one contract (17.8% of the entries and 15.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 2 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.0% late there; 97% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($89 a day, Sharpe 0.95), two thirds up to 2 ($89 a day, Sharpe 0.95); ES: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.4% late there; 100% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($32 a day, Sharpe 0.16), two thirds up to 8 ($32 a day, Sharpe 0.16).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.92 against −0.11 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.94 and −0.08): on NQ 1.23 over the whole history and 1.51 for 2024-26 (reference set-up: −0.10 and −0.58), on ES 0.48 and 0.53 (0.46 and −0.12), on MNQ 1.26 and 1.63 (−0.09 and −0.60), on MES 0.34 and 0.40 (0.30 and −0.14). **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$3,213 together and 2023 to 2026 net $13,226. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.61 on NQ and 0.36 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.14 and 0.37 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EntryEndHour` 20 (the smallest value tested).
- Candidate `s1` scored 0.61. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.61. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.92. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.60 (the study's final choice, `s2`, on the same days 1.14, the reference set-up 0.04); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.61 (the study's final choice, `s2`, on the same days 1.14, the reference set-up 0.04); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.27 (the study's final choice, `s2`, on the same days 0.37, the reference set-up 0.30); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.36 (the study's final choice, `s2`, on the same days 0.37, the reference set-up 0.30). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.11) | −$12 (−0.19 / −0.66; $75,142; −0.34) | −$1 (−0.21 / −0.69; $7,512; −0.35) | $10 (0.31 / −0.23; $20,775; 0.17) | $1 (0.20 / −0.26; $2,023; 0.08) |
| `s1` (0.61) | $31 (0.59 / 0.99; $24,794; 1.01) | $3 (0.60 / 0.99; $2,482; 1.02) | $4 (0.16 / 0.04; $15,821; 0.37) | −$0.5 (−0.20 / −0.08; $1,721; 0.04) |
| `s1b` (0.61) | $31 (0.59 / 0.99; $24,794; 1.01) | $3 (0.60 / 0.99; $2,482; 1.02) | $4 (0.16 / 0.04; $15,821; 0.37) | −$0.5 (−0.20 / −0.08; $1,721; 0.04) |
| `s2` (0.92), delivered | $50 (1.03 / 1.51; $13,687; 1.37) | $6 (1.08 / 1.63; $1,381; 1.44) | $5 (0.20 / 0.54; $11,398; 0.50) | $1 (0.23 / 0.36; $1,249; 0.37) |

- Candidate `s1`, what differs from the delivered settings: `EntryEndHour` 20 → 22, `EntryStartHour` 12 → 13, `V2` 2.8 → 2.24 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `EntryEndHour` 20 → 22, `EntryStartHour` 12 → 13, `V1` 0.365 → 0.22, `V2` 2.8 → 1.9 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1920 sets per market.

First-grid choice: EntryEndHour=22.0, EntryStartHour=13.0, FloorValue=58.0, SlopePeriod=20.0, V1=0.365, V2=2.24, V3=1.8, BarMinutes=75.0 (NQ); EntryEndHour=22.0, EntryStartHour=13.0, FloorValue=58.0, SlopePeriod=20.0, V1=0.365, V2=2.24, V3=1.8, BarMinutes=75.0 (ES).
Bars: [51, 59, 67, 75] -> [67, 75, 94, 113] (upper edge, beyond it).

- EntryEndHour: NQ [20, 21, 22], ES [20, 21, 22] (lower edge, beyond it)
- EntryStartHour: NQ [11, 12, 13], ES [11, 12, 13] (lower edge, beyond it)
- FloorValue: NQ [58.0], ES [58.0] (upper edge is an 'off' value: kept)
- SlopePeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- V1: NQ [0.2925, 0.365, 0.4375], ES [0.2925, 0.365, 0.4375] (refined: half-gaps)
- V2: NQ [2.24, 2.8, 3.36], ES [2.24, 2.8, 3.36] (upper edge, beyond it)
- V3: NQ [1.8], ES [1.8] (upper edge is an 'off' value: kept)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b06](../optimized-originals/reviews/b06.md), 2026-11-30 23:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 4, 10, 12, 13, 14; corrected or answered since: 2, 14. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,920 settings the neighborhood scores 0.43 and annual selection +0.41/+0.07. Six/five years were profitable. Concentration is 137%/479%. Doubled costs leave $26.66/−$0.11 and every market fails one-contract participation. The identical finalist tapes provide one observed result.
