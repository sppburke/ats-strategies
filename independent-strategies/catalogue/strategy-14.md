# Strategy 14: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-14.md`](../../strategies/strategy-14.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 14 B | ES | Qualified | armed | 113 | 73 | 53.4 | 1.78 | $36,588 | $324 | -$8,725 |
| Strategy 14 A | GC | Qualified | armed | 113 | 35 | 48.6 | 1.36 | $16,270 | $144 | -$23,690 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 18, 40). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy14_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

The strategy trades MACD crosses confirmed by DoubleStochastics and RSS during the ES deployment’s early-morning window. An opposite MACD cross can exit even when the entry filters reject the other side.

- **Entry rule:** At each eligible primary bar close the short rule runs first. IsRising is false for both DoubleStochastics K and RSS (each is flat or lower than on the previous bar), the MACD line crosses below its average within one bar, and current DoubleStochastics is at or below DShigh. Unless Direction is Long, EnterShort submits a market order for Quantity. The long rule requires both indicators strictly rising, a MACD cross above its average within one bar, and the same inclusive DShigh ceiling. Unless Direction is Short, EnterLong submits a market order for Quantity.
- **Exits:** Inside the window the code evaluates exits after the two entries. A MACD cross below its average within one bar submits ExitLong for Quantity, and a cross above submits ExitShort for Quantity. These market exits require neither slope confirmation nor a permitted entry direction. Outside the window, FlattenAtWindowEnd=true submits a market exit for Quantity on any bar close with an open position. The method then returns. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 provide the native session exit. The source specifies no price stop or target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20 and EntriesPerDirection=1. The handler requires the primary series and CurrentBars[0] of at least 1. EnableTimeFilter=true compares the bar timestamp with StartTime=31500 inclusive and EndTime=63000 exclusive. A later start wraps through midnight, while equal endpoints admit no bars. Disabling the filter bypasses the window and its flattening. DShigh=90 caps both entries. Dslow=10 is declared and unused. Direction=TradeDir.Both allows either entry side.
- **Size:** Quantity=1 is the contract count used for entries and passed to explicit exits. The strategy does not calculate size from equity or volatility.
- **Documented set-up:** The July 2026 Q3/Q4 roster lists both directions for its ES Strategy 14 row. The deployment page identifies ES as Strategy 14 B, and the Enhanced B source confirms 62-minute bars with a 03:15 inclusive to 06:30 exclusive US Central window. The release post says to retain the preset trading window and gives a one-contract default. The code sets EnableTimeFilter=true, StartTime=31500, EndTime=63000, FlattenAtWindowEnd=true, Quantity=1, Direction=TradeDir.Both, DShigh=90 and Dslow=10. DoubleStochastics(Close, 10), RSS(Close, 10, 40, 5) and MACD(Close, 12, 26, 9) use the primary close.
- **Needs:** Uses the NinjaTrader DoubleStochastics, RSS and MACD indicator types. The source header describes DoubleStochastics and RSS as vendor dependencies. The strategy adds no secondary series and its bar-close logic requires no intrabar tick stream.
- **Limits:** The 2021 post describes DoubleStochastics below 90 for longs and above 10 for shorts, with falling indicators on shorts. The Enhanced B code checks DoubleStochastics at or below DShigh on both sides and accepts flat indicators for shorts. The time gate reads platform time without conversion. Applying the class to a root other than ES prints a warning and continues.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-14.md:19-25`, `strategies/strategy-14.md:40-42`, `strategies/strategy-14.md:50-51`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115`, `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:47-69`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:12-13`, `forwardtest/strategy/strategy-14-b.md:12-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:10-32`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:36-75`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:79-105`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:107-138`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:141-173`.

**Files.** [`Strategy14_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES | 62 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 62 | 2019-01-01 to 2026-11-13 | 398 | $6,598 | 0.17 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 62-minute bars; `DShigh=90`, `Dslow=10`, `EnableTimeFilter=true`, `StartTime=31500`, `EndTime=63000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `DoubleStochasticsPeriod=10`, `RssEma1Period=10`, `RssEma2Period=40`, `RssLength=5`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `MacdCrossLookback=1`.
- **To know before running it:** Use US Central platform time. Applying the strategy to any root other than ES prints an advisory during DataLoaded and continues. The source header identifies DoubleStochastics and RSS as vendor indicators. The strategy calls these installed types directly.
- **Comparison with the author's class:** 401 identical trades on NQ, 62-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1h`): score 0.71 against -0.07 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.71 against 0.01). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy14_B_EnhancedOptimized.cs`](../optimized-originals/Strategy14_B_EnhancedOptimized.cs), labeled `Strategy14_B_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 42-minute bars. ES and MES: 42-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (417 trades), ES (432 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 63000 → 73000, `MacdCrossLookback` 1 → 2, `MacdFastPeriod` 12 → 16, `MacdSmoothPeriod` 9 → 6, `StartTime` 31500 → 41500, bar period (minutes) 62 → 42.
- **Changed from the reference set-up, ES and MES:** `EndTime` 63000 → 73000, `MacdCrossLookback` 1 → 2, `MacdFastPeriod` 12 → 16, `MacdSmoothPeriod` 9 → 6, `StartTime` 31500 → 41500, bar period (minutes) 62 → 42.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 398 | $5 | 0.17 | 0.01 | 1.07 | $25,219 |
| Optimized (delivered) | NQ | 415 | $12 | 0.31 | 1.49 | 1.16 | $33,510 |
| Reference set-up | MNQ | 381 | $0.5 | 0.16 | −0.03 | 1.07 | $3,029 |
| Optimized (delivered) | MNQ | 401 | $1 | 0.33 | 1.42 | 1.17 | $3,100 |
| Reference set-up | ES | 394 | $1 | 0.03 | −0.44 | 1.01 | $14,315 |
| Optimized (delivered) | ES | 428 | $4 | 0.19 | 1.26 | 1.10 | $19,766 |
| Reference set-up | MES | 253 | −$0.2 | −0.12 | −0.81 | 0.96 | $1,783 |
| Optimized (delivered) | MES | 268 | $1 | 0.34 | 0.98 | 1.17 | $1,235 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $5 → $12 (Sharpe 0.17 → 0.31, since 2024 0.01 → 1.49); MNQ $0.5 → $1 (Sharpe 0.16 → 0.33, since 2024 −0.03 → 1.42); ES $1 → $4 (Sharpe 0.03 → 0.19, since 2024 −0.44 → 1.26); MES −$0.2 → $1 (Sharpe −0.12 → 0.34, since 2024 −0.81 → 0.98).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $12 → $5; MNQ $1 → $0.4; ES $4 → −$2; MES $1 → −$0.1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 317%; MNQ 305%; ES 548%; MES 314%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$3,250, 2020 −$9,343, 2021 −$4,507, 2022 −$5,895, 2023 −$10,324, 2024 $4,394, 2025 $14,217, 2026 $39,220; ES 2019 −$4,012, 2020 −$3,372, 2021 −$538, 2022 −$7,080, 2023 −$3,655, 2024 $3,540, 2025 $3,802, 2026 $20,275.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 40: 0.58, 41: 0.34, **42: 0.76**, 43: 0.86, 44: 0.68 (mean 0.64; the five side by side 0.75, mean correlation of their daily results 0.67; 6% of their entries and 26% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 40: 0.61, 41: 0.11, **42: 0.66**, 43: 0.33, 44: 0.23 (mean 0.39; the five side by side 0.44, mean correlation of their daily results 0.72; 6% of their entries and 27% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $122,443, $12 a day); two thirds up to 2 ($244,733, $19 a day); most net result a day at 4 contracts ($489,107, $26 a day); participation limit: not met even by one contract (76.1% of the entries and 21.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $12,266, $1 a day); two thirds up to 3 ($36,807, $3 a day); most net result a day at 6 contracts ($73,646, $4 a day); participation limit: not met even by one contract (45.9% of the entries and 20.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $72,972, $4 a day); two thirds up to 2 ($145,891, $7 a day); most net result a day at 4 contracts ($291,651, $9 a day); participation limit: up to 1 contract (8.6% of the entries and 2.8% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $8,360, $1 a day); two thirds up to 3 ($25,052, $2 a day); most net result a day at 6 contracts ($50,058, $3 a day); participation limit: not met even by one contract (41.4% of the entries and 5.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.3% late there; 23% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 10 ($124 a day, Sharpe 0.33), two thirds up to 25 ($214 a day, Sharpe 0.27); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.2% late there; 78% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($18 a day, Sharpe 0.19), two thirds up to 10 ($36 a day, Sharpe 0.15).

**Delivered: optimized settings (candidate `s1h`).** On the final comparison it scores 0.71 against −0.07 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.71 and 0.01): on NQ 0.04 over the whole history and 1.48 for 2024-26 (reference set-up: 0.23 and 0.03), on ES 0.05 and 1.26 (0.17 and −0.38), on MNQ 0.07 and 1.38 (0.28 and −0.06), on MES 0.38 and 1.04 (−0.09 and −0.75). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$22,995 together and 2023 to 2026 net $47,507. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$2,388 together and 2023 to 2026 net $4,891. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$15,001 together and 2023 to 2026 net $23,963. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$924 together and 2024 to 2026 net $2,060. In the walk-forward check of its study (the holding family of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.33 on NQ and −0.15 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.44 and 0.43 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that scores higher is not the default, because it holds trades longer than ten hours and the reference set-up does not, which is the test of the holding rule:** `s2` scores 0.91, and 94% of its NQ trades and 93% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 12 hours). Its settings and results are under "Alternative" below.

How the choice was made and tested:

- Of candidate `s1h`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EndTime` 73000 (the largest value tested); `MacdFastPeriod` 16 (the largest value tested); `MacdSmoothPeriod` 6 (the smallest value tested); `StartTime` 41500 (the largest value tested); `BarMinutes` 42 (the smallest value tested).
- Candidate `s1` scored 0.89. It is the study's choice over the whole grid. It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 91% of its NQ trades and 89% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 13 hours), with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1b` scored 0.67. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 95% of its NQ trades and 95% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 12 hours), with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1h` (delivered) scored 0.71. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (the alternative) scored 0.91. It is the choice of a second grid (the note written before its runs is under "Second grid" below). It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 94% of its NQ trades and 93% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 12 hours), with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Walk-forward inside the holding family of the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.13 (the study's final choice, `s1h`, on the same days 0.44, the reference set-up 0.31); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.33 (the study's final choice, `s1h`, on the same days 0.44, the reference set-up 0.31); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.34 (the study's final choice, `s1h`, on the same days 0.43, the reference set-up 0.21); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.15 (the study's final choice, `s1h`, on the same days 0.43, the reference set-up 0.21). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.07) | $5 (0.17 / 0.01; $25,219; 0.13) | $0.5 (0.16 / −0.03; $3,029; 0.11) | $1 (0.03 / −0.44; $14,315; −0.11) | −$0.2 (−0.12 / −0.81; $1,783; −0.42) |
| `s1` (0.89) | $79 (0.51 / 1.11; $64,330; 0.78) | $7 (0.46 / 1.07; $6,734; 0.74) | **$38 (0.45 / 1.45; $54,012; 1.03)** | **$5 (0.49 / 1.47; $5,484; 1.00)** |
| `s1b` (0.67) | $27 (0.30 / 0.85; $29,085; 0.61) | $3 (0.37 / 0.81; $2,936; 0.65) | $24 (0.52 / 1.02; $18,556; 0.74) | **$3 (0.61 / 0.99; $1,848; 0.66)** |
| `s1h` (0.71), delivered | $12 (0.31 / 1.49; $33,510; 0.76) | $1 (0.33 / 1.42; $3,100; 0.73) | $4 (0.19 / 1.26; $19,766; 0.66) | $1 (0.34 / 0.98; $1,235; 0.71) |
| `s2` (0.91) | $74 (0.54 / 0.96; $65,685; 0.62) | $8 (0.57 / 0.97; $6,543; 0.65) | **$70 (0.88 / 1.61; $33,955; 1.18)** | **$10 (1.06 / 1.50; $2,622; 1.19)** |

- Candidate `s1`, what differs from the delivered settings: `EndTime` 73000 → 53000, `FlattenAtWindowEnd` true → false, `MacdFastPeriod` 16 → 8, `MacdSlowPeriod` 26 → 18, `StartTime` 41500 → 21500, bar period (minutes) 42 → 82 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `EndTime` 73000 → 53000, `FlattenAtWindowEnd` true → false, `MacdSlowPeriod` 26 → 18, `MacdSmoothPeriod` 6 → 12, bar period (minutes) 42 → 62 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5832 sets per market.

First-grid choice: EndTime=53000, FlattenAtWindowEnd=False, MacdCrossLookback=2, MacdFastPeriod=8, MacdSlowPeriod=18, MacdSmoothPeriod=6, StartTime=21500, BarMinutes=82 (NQ); EndTime=53000, FlattenAtWindowEnd=False, MacdCrossLookback=2, MacdFastPeriod=8, MacdSlowPeriod=18, MacdSmoothPeriod=6, StartTime=21500, BarMinutes=82 (ES).
Bars: [42, 62, 82, 102] -> [62, 72, 82, 92, 102] (refined: half-gaps (neighbours and midpoints)).

- EndTime: NQ [33000, 43000, 53000], ES [33000, 43000, 53000] (lower edge, beyond it, by the list's step)
- MacdCrossLookback: NQ [2], ES [2] (refined: half-gaps (dropped: grid cap))
- MacdFastPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- MacdSlowPeriod: NQ [10, 14, 18], ES [10, 14, 18] (lower edge, beyond it)
- MacdSmoothPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- StartTime: NQ [1500, 11500, 21500], ES [1500, 11500, 21500] (lower edge, beyond it, by the list's step)

Sets per market per bar period: 243; per market: 1215.

</details>

**Second grid inside the holding family.** The note written before its runs:

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first and the second grid's 7047 sets per market.

First grid's best set that keeps the holding rule: EndTime=73000, MacdCrossLookback=2, MacdFastPeriod=16, MacdSlowPeriod=26, MacdSmoothPeriod=6, StartTime=41500, BarMinutes=42 (NQ); EndTime=73000, MacdCrossLookback=2, MacdFastPeriod=16, MacdSlowPeriod=26, MacdSmoothPeriod=6, StartTime=41500, BarMinutes=42 (ES).
Bars: [42, 62, 82, 102] -> [22, 32, 42, 62] (lower edge, beyond it).

- EndTime: NQ [73000, 83000, 93000], ES [73000, 83000, 93000] (upper edge, beyond it, by the list's step)
- MacdCrossLookback: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- MacdFastPeriod: NQ [16, 20, 24], ES [16, 20, 24] (upper edge, beyond it)
- MacdSlowPeriod: NQ [26], ES [26] (refined: half-gaps (dropped: grid cap))
- MacdSmoothPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- StartTime: NQ [41500, 51500, 61500], ES [41500, 51500, 61500] (upper edge, beyond it, by the list's step)

Sets per market per bar period: 243; per market: 972.

</details>

**Alternative** (candidate `s2`, score 0.91; not the class's defaults). It scores higher than the delivered version and is not the default because of the holding rule.

- **To get it from the delivered settings, NQ and MNQ:** `EndTime` 73000 → 53000, `FlattenAtWindowEnd` true → false, `MacdFastPeriod` 16 → 8, `MacdSlowPeriod` 26 → 18, `StartTime` 41500 → 21500, bar period (minutes) 42 → 92.
- **To get it from the delivered settings, ES and MES:** `EndTime` 73000 → 53000, `FlattenAtWindowEnd` true → false, `MacdFastPeriod` 16 → 8, `MacdSlowPeriod` 26 → 18, `StartTime` 41500 → 21500, bar period (minutes) 42 → 92.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 415 | $12 | 0.31 | 1.49 | 1.16 | $33,510 |
| Alternative | NQ | 562 | $74 | 0.54 | 0.96 | 1.21 | $65,685 |
| Delivered | MNQ | 401 | $1 | 0.33 | 1.42 | 1.17 | $3,100 |
| Alternative | MNQ | 537 | $8 | 0.57 | 0.97 | 1.22 | $6,543 |
| Delivered | ES | 428 | $4 | 0.19 | 1.26 | 1.10 | $19,766 |
| Alternative | ES | 566 | $70 | 0.88 | 1.61 | 1.39 | $33,955 |
| Delivered | MES | 268 | $1 | 0.34 | 0.98 | 1.17 | $1,235 |
| Alternative | MES | 356 | $10 | 1.06 | 1.50 | 1.49 | $2,622 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,751,856, $269 a day); two thirds up to 20 ($8,746,200, $997 a day); most net result a day at 59 contracts ($25,760,355, $1,607 a day); participation limit: not met even by one contract (96.8% of the entries and 75.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $223,103, $36 a day); two thirds up to 27 ($1,203,437, $144 a day); most net result a day at 83 contracts ($3,695,658, $239 a day); participation limit: not met even by one contract (53.8% of the entries and 67.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $3,501,885, $875 a day); two thirds up to 102 ($25,413,855, $4,707 a day); the net result a day still grows at 150 contracts, the largest size searched ($37,328,886, $6,093 a day); participation limit: not met even by one contract (14.0% of the entries and 3.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 12 contracts (capital about $352,009, $106 a day); two thirds up to 86 ($2,510,122, $562 a day); the net result a day still grows at 150 contracts, the largest size searched ($4,368,246, $802 a day); participation limit: not met even by one contract (62.1% of the entries and 15.2% of those exits exceed it at one contract).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.28 (the study's final choice, `s2`, on the same days 0.44, the reference set-up 0.31); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.28 (the study's final choice, `s2`, on the same days 0.44, the reference set-up 0.31); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.42 (the study's final choice, `s2`, on the same days 0.94, the reference set-up 0.21); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.25 (the study's final choice, `s2`, on the same days 0.94, the reference set-up 0.21). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 7, 10, 11. The reviewer on the weight of the evidence (figures as they were on that day): Of 5,832 first-grid sets, 2,916 formed the holding family. Its winner scored 0.76, neighborhood 0.56, walk-forward 0.33/−0.15. Both minis lost in each of 2019–23. NQ’s 2026 gain of $39,220 exceeded its entire net of $24,630. The best 5% supplied 315%/545% of mini net. Doubled costs leave $5/−$2 per mini day.


### `Strategy14`

*Version:* the author's release.

Strategy14 enters on a MACD crossover when Double Stochastics and RSS confirm the direction and Double Stochastics meets a shared ceiling. An opposite crossover or the native session-close rule can exit the position.

- **Entry rule:** On each primary bar close, compare MACD(Close, 12, 26, 9).Default with its Avg over the last bar. A cross below submits a short market entry when IsRising returns false for both DoubleStochastics(Close, 10).K and RSS(Close, 10, 40, 5), so either reading can be flat. A cross above submits a long market entry when both readings rise. IsRising compares the just-closed bar with the preceding bar. Both checks use DoubleStochastics1[0] <= DShigh. The strategy evaluates the short entry before the long entry.
- **Exits:** After both entry checks, a MACD cross below Avg in the last bar calls ExitLong and a cross above calls ExitShort, regardless of the two confirming indicators. Both are market exits. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable NinjaTrader's session-close exit. The source defines no stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update returns for BarsInProgress != 0 or CurrentBars[0] < 1. EntryHandling=EntryHandling.AllEntries and EntriesPerDirection=1. DShigh=90 and Dslow=10 each accept integers of at least 1. Only DShigh is read in the trading logic. The class has no intraday time filter.
- **Size:** Every entry and signal exit requests Convert.ToInt32(DefaultQuantity). The position size comes from the platform quantity setting.
- **Documented set-up:** The 2021 release names NQ. The March 2021–March 2022 sheet lists the NQ run as “36 range, both legs” and gives a table-wide autoclose at 17:00 Eastern (16:00 Central). The master list records ES 09-22 at period 42 and NQ 09-22 at period 80 with DShigh=90 and Dslow=10. The April 2022–April 2023 backtest lists FDAX at 52 minutes with a single parameter value of 32. The sheet does not identify that setting. The Q2 2025 incubator lists ES 03-25 at 62 minutes and GC 04-25 at 50 minutes with DShigh=90 and Dslow=10. The Q2 2025 Week 7 portfolio sheet specifies ES 06-25 at 62 minutes and GC 04-25 at 88 minutes with the same two values and no daily window stated. The separate July 2026 deployments use 88-minute GC at 17:00–20:00 Central and 62-minute ES at 03:15–06:30 Central.
- **Needs:** The strategy calls NinjaTrader's DoubleStochastics, RSS and MACD on Close. The download includes the NinjaTrader indicator sources. The code runs on the chart's primary series and adds no secondary series or tick-data dependency.
- **Limits:** The release post describes a strict long threshold below 90 and a strict short threshold above 10 with both short-side indicators falling. The source uses <= DShigh on both sides and accepts a flat reading for either short confirmation. The 2022 sheet mentions a secondary tick series in its table header. The published strategy source adds none.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:2-5`, `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:43-73`, `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:79-81`, `strategies/strategy-14.md:28-40`, `strategies/strategy-14.md:50-51`, `downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Strategies/Strategy14.cs:25-69`, `downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Strategies/Strategy14.cs:72-123`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:24`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:52`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:131`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:1-2`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:12-13`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:12-13`, `forwardtest/strategy/strategy-14-a.md:20-22`, `forwardtest/strategy/strategy-14-b.md:20-22`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:25-25`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-3`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:45-45`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:18-20`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_B_Enhanced.cs:19-21`.

**Files.** [`Strategy14.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Strategies/Strategy14.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@EMA.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@MACD.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@MIN.cs), [`@RSI.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@RSI.cs), [`@RSS.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@RSS.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-14-nt8__1x9Le-cLB5UBpreinK_CaKcXyytcMPPQ8/src/Indicators/@SMA.cs).

**The author's published back-tests and sheets.**

51 rows of the author's own result sheets and posts name this class (26 forward test, 21 optimization, 4 backtest), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | FDAX | 52 minute | 2022-04-01 to 2023-04-01 | $52,425 | 1.38 | -$16,775 | 193 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:25`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 26 |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $100,700 | 1.06 | -$27,065 | 10,606 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:24` |
| optimization | NQ | 80 Minute | 2021-09-01 to 2022-09-02 | $80,925 | 1.36 | -$30,460 | 220 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 131 |
| optimization | ES | 42 Minute | 2021-09-01 to 2022-09-02 | $57,062 | 1.25 | -$20,962 | 410 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 52 |
| optimization | FDAX | 86 Minute | 2021-09-01 to 2022-09-02 | $47,450 | 1.74 | -$8,975 | 97 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 236 |
| optimization | YM | 12 Minute | 2021-09-01 to 2022-09-02 | $42,560 | 1.15 | -$14,275 | 1,417 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 9 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 30).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 9,062 | -$54,090 | -1.91 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 62-minute bars; `DShigh=90`, `Dslow=10`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `DoubleStochasticsPeriod=10`, `RssEma1Period=10`, `RssEma2Period=40`, `RssLength=5`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `MacdCrossLookback=1`.
- **Comparison with the author's class:** 2,119 identical trades on NQ, 62-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.79 against 0.61 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.83 against 0.69). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy14Optimized.cs`](../optimized-originals/Strategy14Optimized.cs), labeled `Strategy14Optimized`; its defaults are the settings for NQ and MNQ on 62-minute bars. ES and MES: 62-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2352 trades), ES (2390 trades).
- **First search:** 2 of its 8 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 11,664 of the 11,664 parameter sets of the 6 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 14, `MacdCrossLookback` 1 → 2, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 26 → 18, `MacdSmoothPeriod` 9 → 12, `RssEma2Period` 40 → 18, `RssLength` 5 → 9.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 14, `MacdCrossLookback` 1 → 2, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 26 → 18, `MacdSmoothPeriod` 9 → 12, `RssEma2Period` 40 → 18, `RssLength` 5 → 9.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,109 | $135 | 0.67 | 0.99 | 1.16 | $111,032 |
| Optimized (delivered) | NQ | 2,330 | $195 | 0.90 | 1.29 | 1.22 | $53,312 |
| Reference set-up | MNQ | 2,006 | $12 | 0.61 | 0.85 | 1.14 | $11,270 |
| Optimized (delivered) | MNQ | 2,204 | $19 | 0.87 | 1.29 | 1.21 | $5,519 |
| Reference set-up | ES | 2,148 | $22 | 0.21 | 0.24 | 1.05 | $52,497 |
| Optimized (delivered) | ES | 2,365 | $20 | 0.17 | 0.47 | 1.04 | $66,272 |
| Reference set-up | MES | 1,343 | −$0.04 | −0.00 | 0.02 | 1.00 | $6,375 |
| Optimized (delivered) | MES | 1,472 | $1 | 0.08 | 0.40 | 1.02 | $4,739 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $135 → $195 (Sharpe 0.67 → 0.90, since 2024 0.99 → 1.29); MNQ $12 → $19 (Sharpe 0.61 → 0.87, since 2024 0.85 → 1.29); ES $22 → $20 (Sharpe 0.21 → 0.17, since 2024 0.24 → 0.47); MES −$0.04 → $1 (Sharpe −0.00 → 0.08, since 2024 0.02 → 0.40). **On ES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on ES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $195 → $159; MNQ $19 → $14; ES $20 → −$13; MES $1 → −$4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 270%; MNQ 278%; ES 1386%; MES 2971%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $12,842, 2020 $65,911, 2021 $26,359, 2022 $54,225, 2023 −$34,531, 2024 $103,868, 2025 $69,547, 2026 $98,399; ES 2019 $21,391, 2020 −$13,471, 2021 $1,457, 2022 −$13,542, 2023 −$2,602, 2024 $19,331, 2025 $15,920, 2026 $11,905.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 58: 0.69, 60: 0.83, **62: 1.15**, 64: 0.68, 66: 0.59 (mean 0.79; the five side by side 0.84, mean correlation of their daily results 0.84; 4% of their entries and 62% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 58: 0.33, 60: 0.25, **62: 0.50**, 64: 0.44, 66: 0.21 (mean 0.35; the five side by side 0.37, mean correlation of their daily results 0.86; 4% of their entries and 60% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,380,246, $364 a day); two thirds up to 9 ($6,238,692, $1,190 a day); most net result a day at 23 contracts ($16,028,303, $1,746 a day); participation limit: not met even by one contract (59.6% of the entries and 57.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $139,482, $36 a day); two thirds up to 11 ($770,289, $141 a day); most net result a day at 29 contracts ($2,040,365, $211 a day); participation limit: not met even by one contract (41.1% of the entries and 50.8% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $374,992, $20 a day); two thirds up to 2 ($750,628, $31 a day); most net result a day at 3 contracts ($1,126,690, $35 a day); participation limit: not met even by one contract (24.5% of the entries and 7.2% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $41,048, $1 a day); two thirds up to 1 ($41,048, $1 a day); most net result a day at 1 contract ($41,048, $1 a day); participation limit: not met even by one contract (39.6% of the entries and 17.3% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.4% late there; 88% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($1,076 a day, Sharpe 0.87), two thirds up to 6 ($1,076 a day, Sharpe 0.87); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.9% late there; 83% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($30 a day, Sharpe 0.08), two thirds up to 6 ($42 a day, Sharpe 0.06).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.79 against 0.61 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.83 and 0.69): on NQ 0.91 over the whole history and 1.40 for 2024-26 (reference set-up: 0.66 and 1.19), on ES 0.39 and 0.61 (0.41 and 0.51), on MNQ 0.89 and 1.42 (0.62 and 1.03), on MES 0.19 and 0.52 (0.18 and 0.27). **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$4,164 together and 2023 to 2026 net $44,554. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,660 together and 2024 to 2026 net $3,961. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.43 on NQ and 0.35 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.77 and 0.36 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.64. In 64% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Candidate `s1` scored 0.78. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.73. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.79. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.59 (the study's final choice, `s2`, on the same days 0.77, the reference set-up 0.77); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.43 (the study's final choice, `s2`, on the same days 0.77, the reference set-up 0.77); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.26 (the study's final choice, `s2`, on the same days 0.36, the reference set-up 0.41); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.35 (the study's final choice, `s2`, on the same days 0.36, the reference set-up 0.41). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.61) | $135 (0.67 / 0.99; $111,032; 0.92) | $12 (0.61 / 0.85; $11,270; 0.82) | $22 (0.21 / 0.24; $52,497; 0.46) | −$0.04 (−0.00 / 0.02; $6,375; 0.23) |
| `s1` (0.78) | $191 (0.88 / 1.26; $53,312; 1.14) | $18 (0.82 / 1.21; $5,519; 1.10) | $21 (0.18 / 0.46; $64,003; 0.51) | **$1 (0.09 / 0.41; $4,739; 0.36)** |
| `s1b` (0.73) | $159 (0.75 / 0.92; $76,054; 0.81) | $16 (0.75 / 0.89; $7,657; 0.80) | **$60 (0.53 / 0.74; $43,960; 0.73)** | **$4 (0.35 / 0.65; $4,462; 0.59)** |
| `s2` (0.79), delivered | $195 (0.90 / 1.29; $53,312; 1.15) | $19 (0.87 / 1.29; $5,519; 1.15) | $20 (0.17 / 0.47; $66,272; 0.50) | $1 (0.08 / 0.40; $4,739; 0.35) |

- Candidate `s1`, what differs from the delivered settings: `RssEma2Period` 18 → 24, `RssLength` 9 → 7 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `MacdCrossLookback` 2 → 1, `MacdFastPeriod` 16 → 8, `RssEma2Period` 18 → 24, `RssLength` 9 → 7, bar period (minutes) 62 → 86 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 7776 sets per market.

First-grid choice: DoubleStochasticsPeriod=14, MacdCrossLookback=2, MacdFastPeriod=16, MacdSlowPeriod=18, MacdSmoothPeriod=12, RssEma1Period=10, RssEma2Period=24, RssLength=7, BarMinutes=62 (NQ); DoubleStochasticsPeriod=14, MacdCrossLookback=2, MacdFastPeriod=16, MacdSlowPeriod=18, MacdSmoothPeriod=12, RssEma1Period=10, RssEma2Period=24, RssLength=7, BarMinutes=62 (ES).
Bars: [38, 52, 62, 86] -> [52, 57, 62, 67, 74, 86] (refined: half-gaps (neighbours and midpoints)).

- DoubleStochasticsPeriod: NQ [14, 18], ES [14, 18] (upper edge, beyond it (values dropped: grid cap))
- MacdCrossLookback: NQ [2, 3], ES [2, 3] (upper edge, beyond it (values dropped: grid cap))
- MacdFastPeriod: NQ [16, 17], ES [16, 17] (upper edge, beyond it)
- MacdSlowPeriod: NQ [17, 18], ES [17, 18] (lower edge, beyond it)
- MacdSmoothPeriod: NQ [12, 15], ES [12, 15] (upper edge, beyond it (values dropped: grid cap))
- RssEma1Period: NQ [10], ES [10] (refined: half-gaps (dropped: grid cap))
- RssEma2Period: NQ [12, 18, 24], ES [12, 18, 24] (lower edge, beyond it)
- RssLength: NQ [7, 9, 11], ES [7, 9, 11] (upper edge, beyond it)

Sets per market per bar period: 288; per market: 1728.

</details>

- **Independent review** ([b10](../optimized-originals/reviews/b10.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 8, 11; corrected or answered since: 2, 8, 11. The reviewer on the weight of the evidence (figures as they were on that day): Across 7,776 sets, neighborhood 0.71, neighbors 0.45–0.85, walk-forward 0.58/0.23, overfitting 122/252. NQ profited in seven years and still earns $161 at doubled costs. ES falls to −$10. The best 5% supplied 272% of NQ and 1,247% of ES net. All four books breach one-contract participation.


### `Strategy14_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 14 A buys an upward MACD crossover when Double Stochastics K and RSS both rise, and sells short on a downward crossover when neither rises. Both entries require the current stochastic value at or below the DShigh ceiling (default 90), and the GC deployment submits a market exit at the first outside-window bar close if it holds a position.

- **Entry rule:** Calculate=Calculate.OnBarClose. Inside the allowed window, the long rule requires both Double Stochastics K and RSS to rise from the previous bar, a one-bar cross of MACD.Default above MACD.Avg, DoubleStochastics1[0] <= DShigh, and Direction other than Short. The short rule requires both IsRising tests to return false, a one-bar cross below, the same inclusive DShigh ceiling, and Direction other than Long. A passing rule submits EnterLong or EnterShort as a market order for Quantity with an empty signal name. Neither rule requires a flat position.
- **Exits:** After the entry tests, a one-bar MACD cross below its average calls ExitLong for Quantity and a cross above calls ExitShort for Quantity, independently of the slope, stochastic ceiling and direction filters. Outside the window the strategy skips those cross exits. With FlattenAtWindowEnd=true it requests a market exit for Quantity according to the held side whenever an outside-window bar closes with a position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the native session-close exit. The class sets no stop-loss or profit-target price.
- **Filters and limits:** EnableTimeFilter=true compares the primary bar’s timestamp, Time[0], in the platform’s configured time zone against StartTime=170000 inclusive and EndTime=200000 exclusive. A start later than the end wraps across midnight. Disabling the filter admits every time. Processing requires BarsInProgress equal to zero and CurrentBars[0] at least one. BarsRequiredToTrade=20, Direction=TradeDir.Both, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Both sides use DShigh=90. Dslow=10 is declared and assigned but never read by the order rules.
- **Size:** Quantity=1 supplies the entry quantity and the quantity for every explicit market exit. The source defines no variable sizing rule.
- **Documented set-up:** The June 2021 description uses NQ with Double Stochastics period 10, RSS EMA periods 10 and 40 and length 5, and MACD fast 12, slow 26 and smoothing 9. The July 2026 Q3/Q4 roster assigns Strategy 14 A both directions on GC, 88-minute bars, 17:00–20:00 US Central. The Enhanced source uses the same indicator periods and defaults to end-of-window flattening and one contract. OrderFillResolution=OrderFillResolution.Standard and Slippage=0 are its source defaults.
- **Needs:** The class calls DoubleStochastics, RSS and MACD on Close. The source header identifies DoubleStochastics and RSS as vendor indicators. It adds no data series and uses no tick-specific inputs.
- **Limits:** The 2021 post describes a strict upper threshold for long entries and a lower threshold for shorts. The Enhanced implementation applies the inclusive upper threshold to both sides and admits flat readings on the short-side slope tests. Its GC check only prints a warning when another primary instrument is selected. An outside-window exit is evaluated at a bar close, which can occur after EndTime.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:2-4`, `content/strategy-descriptions/2021-06-04-automated-trading-strategy-14/index.md:43-73`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:97-105`, `strategies/strategy-14.md:40-50`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:12-12`, `forwardtest/strategy/strategy-14-a.md:6-14`, `forwardtest/strategy/strategy-14-a.md:20-22`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:10-21`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:23-39`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:40-67`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:68-85`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:87-105`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:106-137`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs:140-173`.

**Files.** [`Strategy14_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy14_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | GC | 88 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Minute 88 | 2019-01-01 to 2026-11-13 | 130 | -$20,990 | -0.74 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): GC 88-minute bars; `DShigh=90`, `Dslow=10`, `EnableTimeFilter=true`, `StartTime=170000`, `EndTime=200000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssLength=5`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmooth=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The author's recipe is for GC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The class prints an intended-market warning on NQ, ES, MNQ and MES and continues processing.
- **Comparison with the author's class:** 120 identical trades on NQ, 88-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2h`): score 0.73 against -0.67 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.72 against -0.59). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy14_A_EnhancedOptimized.cs`](../optimized-originals/Strategy14_A_EnhancedOptimized.cs), labeled `Strategy14_A_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 56-minute bars. ES and MES: 56-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (399 trades), ES (391 trades).
- **First search:** 3 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 5,832 of the 5,832 parameter sets of the 3 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 200000 → 220000, `ExitCrossLookback` 1 → 4, `MacdFastPeriod` 12 → 21, `MacdSlowPeriod` 26 → 34, `MacdSmooth` 9 → 4, bar period (minutes) 88 → 56.
- **Changed from the reference set-up, ES and MES:** `EndTime` 200000 → 220000, `ExitCrossLookback` 1 → 4, `MacdFastPeriod` 12 → 21, `MacdSlowPeriod` 26 → 34, `MacdSmooth` 9 → 4, bar period (minutes) 88 → 56.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 118 | −$2 | −0.15 | −0.11 | 0.88 | $13,095 |
| Optimized (delivered) | NQ | 395 | $12 | 0.49 | 1.35 | 1.26 | $12,550 |
| Reference set-up | MNQ | 110 | −$0.01 | −0.01 | 0.18 | 0.99 | $990 |
| Optimized (delivered) | MNQ | 376 | $1 | 0.51 | 1.50 | 1.27 | $1,438 |
| Reference set-up | ES | 126 | −$4 | −0.75 | −1.38 | 0.59 | $10,053 |
| Optimized (delivered) | ES | 387 | $6 | 0.43 | 1.35 | 1.21 | $8,043 |
| Reference set-up | MES | 72 | −$1 | −1.40 | −1.64 | 0.33 | $1,169 |
| Optimized (delivered) | MES | 235 | $1 | 0.66 | 1.16 | 1.33 | $633 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$2 → $12 (Sharpe −0.15 → 0.49, since 2024 −0.11 → 1.35); MNQ −$0.01 → $1 (Sharpe −0.01 → 0.51, since 2024 0.18 → 1.50); ES −$4 → $6 (Sharpe −0.75 → 0.43, since 2024 −1.38 → 1.35); MES −$1 → $1 (Sharpe −1.40 → 0.66, since 2024 −1.64 → 1.16).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $12 → $6; MNQ $1 → $0.5; ES $6 → $0.2; MES $1 → $0.05.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 216%; MNQ 206%; ES 217%; MES 141%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$3,675, 2020 −$7,000, 2021 $6,100, 2022 −$3,845, 2023 −$1,845, 2024 $5,685, 2025 $14,800, 2026 $15,145; ES 2019 −$2,215, 2020 −$423, 2021 −$663, 2022 −$238, 2023 −$528, 2024 −$1,930, 2025 $9,970, 2026 $8,050.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 52: 0.52, 54: −0.04, **56: 0.80**, 58: 0.27, 60: 0.18 (mean 0.35; the five side by side 0.40, mean correlation of their daily results 0.70; 0% of their entries and 0% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 52: 0.41, 54: 0.53, **56: 0.64**, 58: 0.54, 60: −0.47 (mean 0.33; the five side by side 0.39, mean correlation of their daily results 0.68; 0% of their entries and 0% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $81,125, $12 a day); two thirds up to 2 ($162,035, $20 a day); most net result a day at 4 contracts ($323,603, $24 a day); participation limit: not met even by one contract (100.0% of the entries and 100.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $8,364, $1 a day); two thirds up to 3 ($25,070, $3 a day); most net result a day at 7 contracts ($58,464, $4 a day); participation limit: not met even by one contract (75.5% of the entries and 80.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $43,328, $6 a day); two thirds up to 3 ($129,706, $12 a day); most net result a day at 5 contracts ($215,914, $14 a day); participation limit: not met even by one contract (68.5% of the entries and 89.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $4,316, $1 a day); two thirds up to 4 ($17,192, $2 a day); most net result a day at 7 contracts ($30,022, $3 a day); participation limit: not met even by one contract (74.9% of the entries and 88.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1: 29.1% late); ES: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 5.4% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($30 a day, Sharpe 0.36), two thirds up to 6 ($30 a day, Sharpe 0.36).

**Delivered: optimized settings (candidate `s2h`).** On the final comparison it scores 0.73 against −0.67 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.72 and −0.59): on NQ 0.19 over the whole history and 1.40 for 2024-26 (reference set-up: −0.33 and 0.04), on ES 0.13 and 1.14 (−0.59 and −1.49), on MNQ 0.06 and 1.58 (−0.20 and 0.42), on MES 0.43 and 0.93 (−1.45 and −1.77). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$8,420 together and 2023 to 2026 net $33,785. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$1,210 together and 2023 to 2026 net $3,849. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$3,538 together and 2023 to 2026 net $15,562. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$228 together and 2024 to 2026 net $1,378. In the walk-forward check of its study (the second grid inside the holding family), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.11 on NQ and 0.45 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s2h`), made with the whole history in view, scored 0.88 and 0.51 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.55. In 55% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2h`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `ExitCrossLookback` 4 (the largest value tested).
- Candidate `s1` scored 0.71. It is the study's choice over the whole grid. It carries trades overnight where the reference set-up does not: 47% of its NQ trades and 44% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1b` scored 0.67. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It carries trades overnight where the reference set-up does not: 43% of its NQ trades and 41% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1h` scored 0.59. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` scored 0.70. It is the choice of a second grid (the note written before its runs is under "Second grid" below). It carries trades overnight where the reference set-up does not: 22% of its NQ trades and 22% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s2h` (delivered) scored 0.73. It is the choice of a second grid inside the holding family (2026-12-01): the second grid's rule around the first grid's best set that keeps the holding rule, with `FlattenAtWindowEnd` on as in the reference set-up, chosen among the sets with a trading window of at most ten hours. The second grid before it had been laid out around the study's own choice, which carries trades overnight and cannot be the default.
- Walk-forward inside the second grid inside the holding family against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.20 (the grid's own choice, candidate `s1`, not `s2h`, on the same days 0.88, the reference set-up −0.00); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.11 (the grid's own choice, candidate `s1`, not `s2h`, on the same days 0.88, the reference set-up −0.00); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.26 (the grid's own choice, candidate `s1`, not `s2h`, on the same days 0.51, the reference set-up −0.93); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.45 (the grid's own choice, candidate `s1`, not `s2h`, on the same days 0.51, the reference set-up −0.93). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.67) | −$2 (−0.15 / −0.11; $13,095; −0.14) | −$0.01 (−0.01 / 0.18; $990; 0.11) | −$4 (−0.75 / −1.38; $10,053; −1.04) | −$1 (−1.40 / −1.64; $1,169; −1.61) |
| `s1` (0.71) | **$157 (0.99 / 1.39; $41,094; 1.07)** | $15 (0.94 / 1.35; $4,189; 1.01) | $32 (0.37 / 0.71; $46,438; 0.49) | $0.4 (0.05 / 0.49; $4,951; 0.25) |
| `s1b` (0.67) | **$127 (0.98 / 1.52; $55,813; 1.14)** | $12 (0.89 / 1.42; $5,622; 1.01) | $28 (0.38 / 0.72; $40,413; 0.38) | $0.1 (0.01 / 0.51; $4,941; 0.14) |
| `s1h` (0.59) | $13 (0.49 / 1.31; $14,025; 0.78) | $1 (0.41 / 1.30; $1,555; 0.64) | $4 (0.27 / 1.15; $10,591; 0.48) | $1 (0.47 / 0.87; $780; 0.46) |
| `s2` (0.70) | $115 (0.55 / 1.29; $103,503; 1.04) | $11 (0.50 / 1.21; $10,518; 1.00) | −$3 (−0.03 / 0.56; $86,557; 0.51) | −$2 (−0.18 / 0.46; $8,412; 0.24) |
| `s2h` (0.73), delivered | $12 (0.49 / 1.35; $12,550; 0.80) | $1 (0.51 / 1.50; $1,438; 0.82) | $6 (0.43 / 1.35; $8,043; 0.64) | $1 (0.66 / 1.16; $633; 0.68) |

- Candidate `s1`, what differs from the delivered settings: `EntryCrossLookback` 1 → 2, `FlattenAtWindowEnd` true → false, `EndTime` 220000 → 210000, `ExitCrossLookback` 4 → 2, `MacdFastPeriod` 21 → 17, `MacdSlowPeriod` 34 → 18, `MacdSmooth` 4 → 5, `StartTime` 170000 → 110000 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `FlattenAtWindowEnd` true → false, `EndTime` 220000 → 200000, `ExitCrossLookback` 4 → 2, `MacdFastPeriod` 21 → 17, `MacdSlowPeriod` 34 → 18, `MacdSmooth` 4 → 5, `StartTime` 170000 → 110000 (on every market).
- Candidate `s1h`, what differs from the delivered settings: `ExitCrossLookback` 4 → 2, `MacdFastPeriod` 21 → 17, `MacdSmooth` 4 → 5 (on every market).
- Candidate `s2`, what differs from the delivered settings: `EntryCrossLookback` 1 → 3, `FlattenAtWindowEnd` true → false, `ExitCrossLookback` 4 → 2, `MacdFastPeriod` 21 → 17, `MacdSlowPeriod` 34 → 18, `MacdSmooth` 4 → 3, `StartTime` 170000 → 50000, bar period (minutes) 56 → 88 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5832 sets per market.

First-grid choice: EndTime=210000, EntryCrossLookback=2, ExitCrossLookback=2, FlattenAtWindowEnd=False, MacdFastPeriod=17, MacdSlowPeriod=18, MacdSmooth=5, StartTime=110000, BarMinutes=56 (NQ); EndTime=210000, EntryCrossLookback=2, ExitCrossLookback=2, FlattenAtWindowEnd=False, MacdFastPeriod=17, MacdSlowPeriod=18, MacdSmooth=5, StartTime=110000, BarMinutes=56 (ES).
Bars: [56, 88, 120] -> [28, 42, 56, 88] (lower edge, beyond it).

- EndTime: NQ [200000, 210000, 220000], ES [200000, 210000, 220000] (clock time, the list's step)
- EntryCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- ExitCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- MacdFastPeriod: NQ [17], ES [17] (fixed at the chosen value: there is no valid value beyond the edge)
- MacdSlowPeriod: NQ [18], ES [18] (fixed at the chosen value: there is no valid value beyond the edge)
- MacdSmooth: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)
- StartTime: NQ [50000, 80000, 110000], ES [50000, 80000, 110000] (lower edge, beyond it, by the list's step)

Sets per market per bar period: 243; per market: 972.

</details>

**Second grid inside the holding family.** The note written before its runs:

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first and the second grid's 6804 sets per market.

First grid's best set that keeps the holding rule: EndTime=220000, EntryCrossLookback=1, ExitCrossLookback=2, MacdFastPeriod=17, MacdSlowPeriod=34, MacdSmooth=5, StartTime=170000, BarMinutes=56 (NQ); EndTime=220000, EntryCrossLookback=1, ExitCrossLookback=2, MacdFastPeriod=17, MacdSlowPeriod=34, MacdSmooth=5, StartTime=170000, BarMinutes=56 (ES).
Bars: [56, 88, 120] -> [28, 42, 56, 88] (lower edge, beyond it).

- EndTime: NQ [220000, 230000], ES [220000, 230000] (upper edge, beyond it, by the list's step)
- EntryCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- ExitCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- MacdFastPeriod: NQ [17, 21, 25], ES [17, 21, 25] (upper edge, beyond it)
- MacdSlowPeriod: NQ [34, 42, 50], ES [34, 42, 50] (upper edge, beyond it)
- MacdSmooth: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)
- StartTime: NQ [170000, 200000, 230000], ES [170000, 200000, 230000] (upper edge, beyond it, by the list's step)

Sets per market per bar period: 486; per market: 1944.

</details>

- **Independent review** ([b10](../optimized-originals/reviews/b10.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 11; corrected or answered since: 2, 11. The reviewer on the weight of the evidence (figures as they were on that day): Of 5,832 sets, 2,592 were in the holding family, with 1,414 distinct paired outcomes. Neighborhood 0.37, walk-forward 0.07/−0.61, overfitting 196/252. NQ lost $9,120 through 2023 and earned $34,755 thereafter. The best 5% supplied 212% of NQ and 332% of ES net. Doubled costs leave $6/−$2. Every market breaches one-contract participation. With a 22:00 Central window end, 380 of 413 NQ exits occurred at 22:37.
