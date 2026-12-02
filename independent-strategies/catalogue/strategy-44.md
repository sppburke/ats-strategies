# Strategy 44: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-44.md`](../../strategies/strategy-44.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 44 | NQ | Qualified | armed | 112 | 40 | 40 | 0.66 | -$25,880 | -$231 | -$36,275 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 226). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy44_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 44 records the secondary-series bid and MACD line when the line crosses its signal average. During its Central morning window, it uses those stored levels to qualify market entries in either direction.

- **Entry rule:** At a primary bar close, the strategy tests one-bar crosses of MACD(Closes[1], 12, 26, 9) against its signal average. Before any window or entry checks, an upward cross overwrites the up-cross bid and MACD records with Convert.ToInt32(GetCurrentBid(1)) and Convert.ToInt32(MACD1.Default[0]). A downward cross likewise overwrites the down-cross records. For every branch the current signal average must be strictly above MACDbottom and strictly below MACDtop. The price compared with each recorded bid is the unrounded secondary bid plus Limitlong times TickSize. An allowed upward cross submits a market buy under any of four conditions. Against the down-cross record, adjusted bid must be higher and current MACD lower, or adjusted bid lower and MACD higher. Against the up-cross record, adjusted bid must be lower and MACD higher, or adjusted bid at least as high and MACD lower. An allowed downward cross submits a market sell-short when adjusted bid is strictly above the up-cross bid and current MACD is either strictly below or strictly above the up-cross MACD. The six entry tests are independent.
- **Exits:** SetStopLoss attaches a stop-market order with SL=1000 ticks and simulated mode false. SetProfitTarget attaches a limit order with TP=1000 ticks. Both use an empty entry signal name and StopTargetHandling=StopTargetHandling.PerEntryExecution. An opposite market entry can reverse the position. With FlattenAtWindowEnd=true, an eligible outside-window primary bar close requests a market exit if a position is open. Native session-close exits are enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** EnableTimeFilter=true, StartTime=53000 and EndTime=91500 use the primary bar timestamp and a start-inclusive, end-exclusive Central window. A start later than the end wraps midnight. Disabling the time filter also bypasses window flattening. Direction=TradeDir.Both permits both sides. MACDbottom=-20 and MACDtop=20 exclude both endpoints. Limitlong=-10 supplies the bid offset on both sides. The strategy runs on Calculate.OnBarClose and returns unless BarsInProgress is zero, CurrentBars[0] is at least 1 and CurrentBars[1] is at least 3. BarsRequiredToTrade=20.
- **Size:** All entry calls submit Quantity=1 by default. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply across all entry branches.
- **Documented set-up:** The March 2022 release described Strategy 44 on one NQ contract. The July 2026 Q3/Q4 roster specifies NQ, 16-minute primary bars, both directions and 05:30–09:15 US Central. The Enhanced source adds the 30-minute secondary series, uses the published window by default and selects OrderFillResolution=OrderFillResolution.Standard and Slippage=0.
- **Needs:** NinjaTrader MACD reads the closes of a second 30-minute series on the primary instrument. Bid observations come from GetCurrentBid(1). The class adds no tick series and calls no custom indicator.
- **Limits:** Before a cross in a given direction has been recorded, the stored bid and MACD for that direction both equal 1. The up-cross entry comparisons against up-cross records use values already overwritten on the same callback. Convert.ToInt32 rounds the stored bids and MACD values, while the current comparisons use unrounded data. The source sets Limitshort=10 but reads Limitlong in both short branches. On a primary instrument other than NQ the source prints a warning and continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md:2-4`, `content/strategy-descriptions/2022-03-01-automated-trading-strategies-44/index.md:74-85`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:116-122`, `strategies/strategy-44.md:28-31`, `strategies/strategy-44.md:50-53`, `strategies/strategy-44.md:69-75`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:2-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:16-16`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:13-27`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:35-39`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:45-85`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:87-110`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:112-146`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:148-191`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:193-213`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs:216-264`.

**Files.** [`Strategy44_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy44_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 16 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 16 | 2019-01-01 to 2026-11-13 | 480 | -$14,940 | -0.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 16-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`, `EnableTimeFilter=true`, `StartTime=53000`, `EndTime=91500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). The source prints a warning on instruments other than NQ and continues trading.
- **Comparison with the author's class:** 480 identical trades on NQ, 16-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.65 against -0.61 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.74 against -0.50). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy44_EnhancedOptimized.cs`](../optimized-originals/Strategy44_EnhancedOptimized.cs), labeled `Strategy44_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 26-minute bars. ES and MES: 26-minute bars, and set `SL=60`, `TP=200`, `Limitlong=-2`, `MACDtop=4`, `MACDbottom=-4`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `SL`, `TP`, `Limitlong`, `MACDtop`, `MACDbottom` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (515 trades), ES (497 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FlattenAtWindowEnd` true → false, `MacdFastPeriod` 12 → 8, `SL` 1000 → 300, `StartTime` 53000 → 50000, bar period (minutes) 16 → 26.
- **Changed from the reference set-up, ES and MES:** `Limitlong` -10 → -2, `MACDbottom` -20 → -4, `MACDtop` 20 → 4, `FlattenAtWindowEnd` true → false, `MacdFastPeriod` 12 → 8, `SL` 1000 → 60, `StartTime` 53000 → 50000, `TP` 1000 → 200, bar period (minutes) 16 → 26.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 472 | −$10 | −0.22 | −0.35 | 0.92 | $48,253 |
| Optimized (delivered) | NQ | 508 | $62 | 0.98 | 1.20 | 1.38 | $34,027 |
| Reference set-up | MNQ | 437 | −$1 | −0.26 | −0.54 | 0.91 | $5,829 |
| Optimized (delivered) | MNQ | 460 | $4 | 0.69 | 0.74 | 1.26 | $3,238 |
| Reference set-up | ES | 653 | −$12 | −0.38 | −0.78 | 0.88 | $33,296 |
| Optimized (delivered) | ES | 492 | $4 | 0.13 | 0.66 | 1.04 | $17,496 |
| Reference set-up | MES | 393 | −$3 | −0.82 | −1.06 | 0.76 | $3,520 |
| Optimized (delivered) | MES | 261 | $1 | 0.21 | 0.41 | 1.07 | $2,009 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$10 → $62 (Sharpe −0.22 → 0.98, since 2024 −0.35 → 1.20); MNQ −$1 → $4 (Sharpe −0.26 → 0.69, since 2024 −0.54 → 0.74); ES −$12 → $4 (Sharpe −0.38 → 0.13, since 2024 −0.78 → 0.66); MES −$3 → $1 (Sharpe −0.82 → 0.21, since 2024 −1.06 → 0.41).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $62 → $53; MNQ $4 → $3; ES $4 → −$3; MES $1 → −$0.3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 103%; MNQ 136%; ES 774%; MES 415%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $10,372, 2020 $16,356, 2021 $23,687, 2022 −$22,063, 2023 $39,856, 2024 $32,650, 2025 −$5,674, 2026 $30,315; ES 2019 −$4,773, 2020 −$1,271, 2021 $2,108, 2022 −$4,443, 2023 $296, 2024 $8,657, 2025 −$7,850, 2026 $15,294.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 24: 0.83, 25: 0.57, **26: 1.06**, 27: 0.74, 28: 0.43 (mean 0.73; the five side by side 0.77, mean correlation of their daily results 0.88; 14% of their entries and 55% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 24: 0.46, 25: 0.43, **26: 0.41**, 27: 0.49, 28: 0.55 (mean 0.47; the five side by side 0.50, mean correlation of their daily results 0.86; 16% of their entries and 50% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $797,176, $225 a day); two thirds up to 24 ($4,780,998, $989 a day); most net result a day at 72 contracts ($14,343,462, $1,599 a day); participation limit: not met even by one contract (40.0% of the entries and 50.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $59,088, $12 a day); two thirds up to 15 ($295,489, $44 a day); most net result a day at 44 contracts ($868,505, $71 a day); participation limit: not met even by one contract (28.5% of the entries and 45.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $96,083, $4 a day); two thirds up to 2 ($192,234, $6 a day); most net result a day at 5 contracts ($480,936, $9 a day); participation limit: not met even by one contract (5.7% of the entries and 2.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $9,925, $1 a day); two thirds up to 3 ($29,802, $1 a day); most net result a day at 6 contracts ($59,658, $2 a day); participation limit: not met even by one contract (18.0% of the entries and 8.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.9% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($215 a day, Sharpe 0.87), two thirds up to 5 ($261 a day, Sharpe 0.85); ES: not even one contract (1 not priced).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.65 against −0.61 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.74 and −0.50): on NQ 1.04 over the whole history and 1.09 for 2024-26 (reference set-up: −0.21 and −0.66), on ES 0.17 and 0.64 (−0.31 and −0.81), on MNQ 0.88 and 0.72 (−0.10 and −0.79), on MES 0.25 and 0.41 (−0.81 and −1.17). **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$8,379 together and 2023 to 2026 net $16,397. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$140 together and 2024 to 2026 net $973. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.29 on NQ and −0.03 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.94 and 0.33 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that scores higher is not the default, because it holds trades longer than ten hours and the reference set-up does not, which is the test of the holding rule:** `s2` scores 0.73, and 8% of its NQ trades and 8% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 11 hours). Its settings and results are under "Alternative" below.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `TP` 1000 (the largest value tested); `BarMinutes` 26 (the largest value tested).
- Candidate `s1` (delivered) scored 0.65. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.50. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 7% of its NQ trades and 9% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 10 hours), with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1h` scored 0.22. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (the alternative) scored 0.73. It is the choice of a second grid (the note written before its runs is under "Second grid" below). It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 8% of its NQ trades and 8% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 11 hours), with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.52 (the study's final choice, `s1`, on the same days 0.94, the reference set-up −0.33); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.29 (the study's final choice, `s1`, on the same days 0.94, the reference set-up −0.33); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.11 (the study's final choice, `s1`, on the same days 0.33, the reference set-up −0.36); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.03 (the study's final choice, `s1`, on the same days 0.33, the reference set-up −0.36). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.61) | −$10 (−0.22 / −0.35; $48,253; −0.43) | −$1 (−0.26 / −0.54; $5,829; −0.44) | −$12 (−0.38 / −0.78; $33,296; −0.56) | −$3 (−0.82 / −1.06; $3,520; −0.99) |
| `s1` (0.65), delivered | $62 (0.98 / 1.20; $34,027; 1.06) | $4 (0.69 / 0.74; $3,238; 0.80) | $4 (0.13 / 0.66; $17,496; 0.41) | $1 (0.21 / 0.41; $2,009; 0.33) |
| `s1b` (0.50) | $30 (0.38 / 0.54; $33,195; 0.52) | $4 (0.45 / 0.58; $2,946; 0.54) | **$18 (0.47 / 0.99; $16,345; 0.77)** | −$0.05 (−0.01 / 0.19; $2,370; 0.20) |
| `s1h` (0.22) | $10 (0.44 / −0.02; $18,536; 0.21) | $2 (0.70 / 0.03; $1,696; 0.50) | −$1 (−0.13 / 0.46; $11,765; 0.32) | −$1 (−0.57 / −0.01; $1,094; −0.14) |
| `s2` (0.73) | **$69 (1.01 / 1.42; $31,369; 1.15)** | **$5 (0.76 / 1.00; $3,079; 0.94)** | **$6 (0.17 / 0.76; $20,692; 0.46)** | **$1 (0.21 / 0.53; $2,248; 0.37)** |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `EndTime` 91500 → 84500, `MacdFastPeriod` 8 → 12, `SL` 300 → 1000; ES and MES: `EndTime` 91500 → 84500, `MacdFastPeriod` 8 → 12, `SL` 60 → 200.
- Candidate `s1h`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `FlattenAtWindowEnd` false → true, `MacdFastPeriod` 8 → 12, `TP` 1000 → 100; ES and MES: `FlattenAtWindowEnd` false → true, `MacdFastPeriod` 8 → 12, `TP` 200 → 20.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 576 sets per market.

First-grid choice: EndTime=91500, FlattenAtWindowEnd=False, MacdFastPeriod=8, SL=300, StartTime=50000, TP=1000, BarMinutes=26 (NQ); EndTime=91500, FlattenAtWindowEnd=False, MacdFastPeriod=8, SL=60, StartTime=50000, TP=200, BarMinutes=26 (ES).
Bars: [10, 16, 26] -> [16, 26, 32, 38] (upper edge, beyond it).

- EndTime: NQ [91500, 94500, 101500], ES [91500, 94500, 101500] (upper edge, beyond it, by the list's step)
- MacdFastPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- SL: NQ [250, 300], ES [50, 60] (refined: half-gaps)
- StartTime: NQ [40000, 43000, 50000], ES [40000, 43000, 50000] (lower edge, beyond it, by the list's step)
- TP: NQ [1000], ES [200] (upper edge is an 'off' value: kept)

Sets per market per bar period: 54; per market: 216.

</details>

**Alternative** (candidate `s2`, score 0.73; not the class's defaults). It scores higher than the delivered version and is not the default because of the holding rule.

- **To get it from the delivered settings, NQ and MNQ:** `StartTime` 50000 → 40000.
- **To get it from the delivered settings, ES and MES (after the ES settings of the class file's header are entered):** `StartTime` 50000 → 40000.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 508 | $62 | 0.98 | 1.20 | 1.38 | $34,027 |
| Alternative | NQ | 580 | $69 | 1.01 | 1.42 | 1.37 | $31,369 |
| Delivered | MNQ | 460 | $4 | 0.69 | 0.74 | 1.26 | $3,238 |
| Alternative | MNQ | 526 | $5 | 0.76 | 1.00 | 1.27 | $3,079 |
| Delivered | ES | 492 | $4 | 0.13 | 0.66 | 1.04 | $17,496 |
| Alternative | ES | 566 | $6 | 0.17 | 0.76 | 1.05 | $20,692 |
| Delivered | MES | 261 | $1 | 0.21 | 0.41 | 1.07 | $2,009 |
| Alternative | MES | 303 | $1 | 0.21 | 0.53 | 1.07 | $2,248 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $862,860, $249 a day); two thirds up to 21 ($4,530,343, $974 a day); most net result a day at 65 contracts ($14,021,146, $1,577 a day); participation limit: not met even by one contract (48.6% of the entries and 49.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $64,223, $14 a day); two thirds up to 16 ($342,841, $55 a day); most net result a day at 46 contracts ($988,159, $88 a day); participation limit: not met even by one contract (33.8% of the entries and 45.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $106,446, $6 a day); two thirds up to 3 ($319,591, $13 a day); most net result a day at 6 contracts ($639,706, $16 a day); participation limit: not met even by one contract (8.1% of the entries and 2.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $11,059, $1 a day); two thirds up to 3 ($33,217, $2 a day); most net result a day at 6 contracts ($66,513, $2 a day); participation limit: not met even by one contract (27.4% of the entries and 9.2% of those exits exceed it at one contract).
- Of the alternative's settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `StartTime` 40000 (the smallest value tested); `TP` 1000 (the largest value tested).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.88 (the study's final choice, `s2`, on the same days 0.91, the reference set-up −0.33); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.76 (the study's final choice, `s2`, on the same days 0.91, the reference set-up −0.33); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.59 (the study's final choice, `s2`, on the same days 0.35, the reference set-up −0.36); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.14 (the study's final choice, `s2`, on the same days 0.35, the reference set-up −0.36). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

- **Independent review** ([b08](../optimized-originals/reviews/b08.md), 2026-12-01 01:36; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 7, 9, 13; corrected or answered since: 7, 9, 13. The reviewer on the weight of the evidence (figures as they were on that day): All 576 settings produced distinct outcomes. The winning neighborhood scored 0.54 and walk-forward −0.29/−0.03. NQ lost $22,063 in 2022. The best 5% supplied 103% of NQ and 768% of ES net. Doubled costs leave +$53/−$3. Historical last-price bars cannot validate the bid comparisons. One NQ long branch compares the current bid minus 2.5 points with its own just-rounded bid and cannot fire on a frozen quote.
