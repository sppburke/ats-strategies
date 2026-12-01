# Strategy 82: the author's open-source classes

Written 2026-12-01 03:08 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-82.md`](../../strategies/strategy-82.md).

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

No row of the author's result sheets or posts was matched to this class name.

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
- **Result:** optimized settings delivered (candidate `s1`): score 0.61 against -0.11 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.69 against -0.08). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy82Optimized.cs`](../optimized-originals/Strategy82Optimized.cs), labeled `Strategy82Optimized`; its defaults are the settings for NQ and MNQ on 75-minute bars. ES and MES: 75-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (276 trades), ES (275 trades).
- **Reference set-up of the study:** the author's published set-up, expressed through settings that this copy exposes (`EntryStartHour=13`, `EntryEndHour=22`; clock times in US Central). The author's class as downloaded cannot be set to it; the comparison of trade lists was made at the class's own defaults.
- **Changed from the reference set-up, NQ and MNQ:** `SlopePeriod` 14 → 20, `V1` 0.8 → 0.365, `V3` 0.58 → 1.8, bar period (minutes) 67 → 75.
- **Changed from the reference set-up, ES and MES:** `SlopePeriod` 14 → 20, `V1` 0.8 → 0.365, `V3` 0.58 → 1.8, bar period (minutes) 67 → 75.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 340 | −$12 | −0.19 | −0.66 | 0.89 | $75,142 |
| Optimized (delivered) | NQ | 272 | $31 | 0.59 | 0.99 | 1.47 | $24,794 |
| Reference set-up | MNQ | 326 | −$1 | −0.21 | −0.69 | 0.88 | $7,512 |
| Optimized (delivered) | MNQ | 260 | $3 | 0.60 | 0.99 | 1.48 | $2,482 |
| Reference set-up | ES | 370 | $10 | 0.31 | −0.23 | 1.18 | $20,775 |
| Optimized (delivered) | ES | 269 | $4 | 0.16 | 0.04 | 1.10 | $15,821 |
| Reference set-up | MES | 217 | $1 | 0.20 | −0.26 | 1.11 | $2,023 |
| Optimized (delivered) | MES | 160 | −$0.5 | −0.20 | −0.08 | 0.89 | $1,721 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **More than one contract at once:** every entry is one contract, but entries add up: the delivered settings held up to 2 on NQ, 2 on MNQ, 2 on ES, 2 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **Net result a day at one contract, reference set-up → delivered:** NQ −$12 → $31 (Sharpe −0.19 → 0.59, since 2024 −0.66 → 0.99); MNQ −$1 → $3 (Sharpe −0.21 → 0.60, since 2024 −0.69 → 0.99); ES $10 → $4 (Sharpe 0.31 → 0.16, since 2024 −0.23 → 0.04); MES $1 → −$0.5 (Sharpe 0.20 → −0.20, since 2024 −0.26 → −0.08). **On ES, MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on ES, MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $31 → $26; MNQ $3 → $3; ES $4 → −$0.2; MES −$0.5 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 137%; MNQ 133%; ES 483%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $4,806, 2020 −$7,538, 2021 $625, 2022 $3,536, 2023 $7,994, 2024 $35,008, 2025 $19,106, 2026 −$656; ES 2019 $5,097, 2020 $3,311, 2021 $2,613, 2022 −$5,534, 2023 $1,453, 2024 $9,390, 2025 −$5,394, 2026 −$3,342.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $330,402, $58 a day); two thirds up to 11 ($1,813,823, $229 a day); most net result a day at 29 contracts ($4,784,425, $341 a day); participation limit: not met even by one contract (62.1% of the entries and 73.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $50,738, $9 a day); two thirds up to 14 ($236,305, $30 a day); most net result a day at 38 contracts ($641,098, $45 a day); participation limit: not met even by one contract (45.8% of the entries and 68.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $72,870, $4 a day); two thirds up to 3 ($218,744, $8 a day); most net result a day at 7 contracts ($510,848, $11 a day); participation limit: not met even by one contract (16.0% of the entries and 12.6% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (30.0% of the entries and 21.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 1 contract (the largest size of the tested ladder that still does; 4.6% late there; 96% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 1 ($23 a day, Sharpe 0.47), two thirds up to 1 ($23 a day, Sharpe 0.47); ES: at least nine tenths of the executed exits on time up to 4 contracts (the largest size of the tested ladder that still does; 8.6% late there; 99% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 4 ($16 a day, Sharpe 0.17), two thirds up to 4 ($16 a day, Sharpe 0.17).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.61 against −0.11 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.69 and −0.08): on NQ 0.82 over the whole history and 1.20 for 2024-26 (reference set-up: −0.10 and −0.58), on ES 0.55 and 0.20 (0.46 and −0.12), on MNQ 0.86 and 1.19 (−0.09 and −0.60), on MES −0.06 and 0.14 (0.30 and −0.14). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$634 on MES, against $62,882 on NQ, $6,220 on MNQ and $7,595 on ES. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.41 on NQ and 0.07 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.74 and 0.15 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `SlopePeriod` 20 (the largest value tested); `BarMinutes` 75 (the largest value tested).
- Candidate `s1` (delivered) scored 0.61. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.61. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.02 (the study's final choice, `s1`, on the same days 0.74, the reference set-up 0.04); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.41 (the study's final choice, `s1`, on the same days 0.74, the reference set-up 0.04); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.12 (the study's final choice, `s1`, on the same days 0.15, the reference set-up 0.30); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.07 (the study's final choice, `s1`, on the same days 0.15, the reference set-up 0.30). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.11) | −$12 (−0.19 / −0.66; $75,142; −0.34) | −$1 (−0.21 / −0.69; $7,512; −0.35) | $10 (0.31 / −0.23; $20,775; 0.17) | $1 (0.20 / −0.26; $2,023; 0.08) |
| `s1` (0.61), delivered | $31 (0.59 / 0.99; $24,794; 1.01) | $3 (0.60 / 0.99; $2,482; 1.02) | $4 (0.16 / 0.04; $15,821; 0.37) | −$0.5 (−0.20 / −0.08; $1,721; 0.04) |
| `s1b` (0.61) | $31 (0.59 / 0.99; $24,794; 1.01) | $3 (0.60 / 0.99; $2,482; 1.02) | $4 (0.16 / 0.04; $15,821; 0.37) | −$0.5 (−0.20 / −0.08; $1,721; 0.04) |

- Candidate `s1b`, what differs from the delivered settings: `V1` 0.365 → 0.22, `V2` 2.24 → 1.9 (on every market).

- **Independent review** ([b06](../optimized-originals/reviews/b06.md), 2026-11-30 23:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 4, 10, 12, 13, 14; corrected or answered since: 2, 14. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,920 settings the neighborhood scores 0.43 and annual selection +0.41/+0.07. Six/five years were profitable. Concentration is 137%/479%. Doubled costs leave $26.66/−$0.11 and every market fails one-contract participation. The identical finalist tapes provide one observed result.
