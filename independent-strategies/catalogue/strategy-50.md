# Strategy 50: the author's open-source classes

Written 2026-11-30 23:55 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-50.md`](../../strategies/strategy-50.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy50c1`

*Version:* the author's release.

This long-only strategy uses the hourly RTY MACD and bid to time market entries in the primary instrument. It compares the current RTY bid and MACD with integers refreshed on the up-cross and requests a long exit when the primary MACD crosses above its signal line.

- **Entry rule:** At a primary bar close, an RTY MACD line crossing above its signal line over one bar stores the current RTY bid and the current RTY MACD line [0] using Convert.ToInt32. A down-cross stores the corresponding integer bid and MACD. After those updates, a market buy is submitted on the primary instrument if the RTY bid is strictly below the stored up-cross bid, RTY MACD crosses above its signal line over one bar, the current RTY MACD line is strictly above its stored up-cross value, and that stored value is strictly below the stored down-cross MACD. The stored down-cross bid plays no part in the test.
- **Exits:** After the entry test, a crossover of the primary MACD line above its signal line over one bar submits a market exit for the long position. Both order calls can be reached on the same primary bar. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the native session-close exit. The strategy places no price stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1 and BarsRequiredToTrade=20. Processing runs only on the primary series, once the primary CurrentBars index is at least 1 and the RTY index at least 3. The cross-tracking integers start at 1. There is no clock or weekday entry filter. The published defaults SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20, MACDbottom=-20, MACDtop2=20 and MACDbottom2=-20 do not take part in any order or filter.
- **Size:** Both market orders pass Convert.ToInt32(DefaultQuantity). The class uses the strategy quantity supplied by NinjaTrader, with one entry per direction and no orders on RTY.
- **Documented set-up:** The July 7, 2022 release describes 10-minute primary bars, 60-minute RTY and tests with and without a session-close exit. That release used a separate reversed variant on NQ in market replay. The equity-futures master sheet gives this specific 50c1 row NQ 15-minute bars for December 1, 2021 through December 1, 2022. Its heading gives 17:00 Eastern (16:00 Central) autoclose, and the December 12, 2022 post specifies the CME US Index Futures ETH session template. The row prints six unlabelled numbers, 10000/10000/-10/10/20/-20. The sheet does not map them to the eight properties in this source.
- **Needs:** NinjaTrader MACD runs on the closes of the RTY 60-minute Last series for entries and on the primary closes for exits. Each MACD uses fast period 12, slow period 26 and smoothing 9. The entry reads GetCurrentBid(1) for RTY. The source adds no one-tick series or local custom indicator.
- **Limits:** The release prose describes the bid above the prior down-cross bid and current MACD below the prior down-cross MACD. In the source, the bid must fall below its rounded up-cross value and the MACD must exceed its rounded up-cross value, both written earlier in the same update. The master sheet has a general one-tick-series heading. The release says High fills were unavailable for Strategy 50, and the file adds an hourly RTY series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-50.md:29-36`, `strategies/strategy-50.md:49-51`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:83-87`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:124-144`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:150-178`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:185-205`, `content/the-mudder-report/2023-01-17-the-mudder-report-30-1823-11323-week/index.md:39-39`, `content/the-mudder-report/2023-02-26-the-mudder-report-30-21923-022423/index.md:53-53`, `forwardtest/README.md:6-11`, `forwardtest/book.csv:1-257`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-8`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:102-102`, `downloads/gdrive/copy-of-strategy-50c__1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/src/Strategies/Strategy50c1.cs:28-38`, `downloads/gdrive/copy-of-strategy-50c__1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/src/Strategies/Strategy50c1.cs:42-76`, `downloads/gdrive/copy-of-strategy-50c__1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/src/Strategies/Strategy50c1.cs:78-96`, `downloads/gdrive/copy-of-strategy-50c__1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/src/Strategies/Strategy50c1.cs:98-135`, `downloads/gdrive/copy-of-strategy-50c__1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/src/Strategies/Strategy50c1.cs:139-187`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:102-104`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`.

**Files.** [`Strategy50c1.cs`](../../downloads/gdrive/copy-of-strategy-50c__1qa-Prfm4tEtv03KuXpgluMHPi8EuUFAy/src/Strategies/Strategy50c1.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 15 minute | 2021-12-01 to 2022-12-01 | $28,340 | 4.15 | -$5,565 | 29 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:102` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 10 | 2019-01-01 to 2026-11-13 | 294 | $4,175 | 0.05 |  |

The class at its code defaults with one change: the contract month written into its code (`RTY 03-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 15-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`, `MACDtop2=20`, `MACDbottom2=-20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyMacdFastPeriod=12`, `RtyMacdSlowPeriod=26`, `RtyMacdSmoothPeriod=9`, `PrimaryMacdFastPeriod=12`, `PrimaryMacdSlowPeriod=26`, `PrimaryMacdSmoothPeriod=9`, `RtyCrossLookback=1`, `PrimaryExitCrossLookback=1`.
- **To know before running it:** Adds another instrument: RTY 12-26.
- **Comparison with the author's class:** 275 identical trades on NQ, 15-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.02 against 0.35 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 1.00 against 0.34). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy50c1Optimized.cs`](../optimized-originals/Strategy50c1Optimized.cs), labeled `Strategy50c1Optimized`; its defaults are the settings for NQ and MNQ on 15-minute bars. ES and MES: 15-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (218 trades), ES (214 trades).
- **Changed from the reference set-up, NQ and MNQ:** `PrimaryExitCrossLookback` 1 → 3, `PrimaryMacdFastPeriod` 12 → 10, `PrimaryMacdSlowPeriod` 26 → 22, `PrimaryMacdSmoothPeriod` 9 → 13, `RtyMacdFastPeriod` 12 → 21.
- **Changed from the reference set-up, ES and MES:** `PrimaryExitCrossLookback` 1 → 3, `PrimaryMacdFastPeriod` 12 → 10, `PrimaryMacdSlowPeriod` 26 → 22, `PrimaryMacdSmoothPeriod` 9 → 13, `RtyMacdFastPeriod` 12 → 21.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 270 | $4 | 0.08 | 0.71 | 1.05 | $39,325 |
| Optimized (delivered) | NQ | 216 | $46 | 0.69 | 1.22 | 1.98 | $15,615 |
| Reference set-up | MNQ | 259 | $1 | 0.11 | 0.69 | 1.07 | $3,604 |
| Optimized (delivered) | MNQ | 211 | $5 | 0.67 | 1.22 | 1.93 | $1,556 |
| Reference set-up | ES | 271 | $14 | 0.45 | 0.82 | 1.34 | $8,290 |
| Optimized (delivered) | ES | 212 | $22 | 0.56 | 1.29 | 1.76 | $15,735 |
| Reference set-up | MES | 183 | $2 | 0.53 | 0.78 | 1.40 | $424 |
| Optimized (delivered) | MES | 129 | $4 | 0.83 | 1.25 | 2.53 | $728 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $4 → $46 (Sharpe 0.08 → 0.69, since 2024 0.71 → 1.22); MNQ $1 → $5 (Sharpe 0.11 → 0.67, since 2024 0.69 → 1.22); ES $14 → $22 (Sharpe 0.45 → 0.56, since 2024 0.82 → 1.29); MES $2 → $4 (Sharpe 0.53 → 0.83, since 2024 0.78 → 1.25).
- **With the costs doubled** (net result a day at one contract): NQ $46 → $43; MNQ $5 → $4; ES $22 → $19; MES $4 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 107%; MNQ 113%; ES 120%; MES 90%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$3,145, 2020 −$1,080, 2021 $2,435, 2022 −$600, 2023 $3,195, 2024 $11,000, 2025 $44,015, 2026 $36,870; ES 2019 $586, 2020 −$10,898, 2021 $452, 2022 −$2,972, 2023 $1,703, 2024 $5,492, 2025 $31,945, 2026 $17,471.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 13: 0.84, 14: 0.98, **15: 0.94**, 16: 1.01, 17: 0.76 (mean 0.90; the five side by side 0.97, mean correlation of their daily results 0.82; 14% of their entries and 26% of their exits fall on the same time and side as one on another of the five charts); ES 13: 1.18, 14: 0.94, **15: 1.07**, 16: 1.04, 17: 0.85 (mean 1.02; the five side by side 1.04, mean correlation of their daily results 0.89; 14% of their entries and 27% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $1,262,505, $247 a day); two thirds up to 38 ($7,939,714, $1,145 a day); most net result a day at 117 contracts ($24,288,822, $1,899 a day); participation limit: not met even by one contract (38.4% of the entries and 34.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $150,548, $29 a day); two thirds up to 48 ($1,028,403, $145 a day); the net result a day still grows at 150 contracts, the largest size searched ($3,206,156, $248 a day); participation limit: not met even by one contract (27.0% of the entries and 26.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $1,100,958, $175 a day); two thirds up to 62 ($7,556,658, $887 a day); the net result a day still grows at 150 contracts, the largest size searched ($18,238,559, $1,458 a day); participation limit: up to 1 contract (9.9% of the entries and 5.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $203,422, $48 a day); two thirds up to 104 ($1,493,812, $261 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,147,573, $333 a day); participation limit: not met even by one contract (17.1% of the entries and 20.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 10 contracts (the largest size of the tested ladder that still does; 9.6% late there); 90% of the one-contract Sharpe ratio up to 10 ($455 a day, Sharpe 0.71), two thirds up to 10 ($455 a day, Sharpe 0.71); ES: at least nine tenths of the executed exits on time up to 40 contracts (the largest size of the tested ladder that still does; 8.0% late there); 90% of the one-contract Sharpe ratio up to 40 ($811 a day, Sharpe 0.53), two thirds up to 40 ($811 a day, Sharpe 0.53).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.02 against 0.35 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.00 and 0.34): on NQ 0.58 over the whole history and 1.31 for 2024-26 (reference set-up: −0.18 and 0.62), on ES 0.59 and 1.54 (0.29 and 0.62), on MNQ 0.54 and 1.30 (−0.15 and 0.60), on MES 0.81 and 1.47 (0.40 and 0.57). **On ES the gain comes from the later years:** 2019 to 2022 net −$12,833 together and 2023 to 2026 net $56,612. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.50 on NQ and 0.67 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.77 and 0.79 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.54. In 54% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half. **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1b` scores 0.96 on the final comparison (delivered: 1.02). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets nothing on NQ (strict size zero) and $26 a day on ES with 1 contract; the delivered settings net nothing on NQ (strict size zero) and $22 a day on ES with 1 contract. Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Candidate `s1` scored 0.94. It is the study's choice over the whole grid.
- Candidate `s1b` (the capacity alternative) scored 0.96. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 1.02. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.24 (the study's final choice, `s2`, on the same days 0.77); NQ, chosen from both instruments' earlier years: 0.50 (the study's final choice, `s2`, on the same days 0.77); ES, chosen from the instrument's own earlier years: 0.49 (the study's final choice, `s2`, on the same days 0.79); ES, chosen from both instruments' earlier years: 0.67 (the study's final choice, `s2`, on the same days 0.79). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.35) | $4 (0.08 / 0.71; $39,325; 0.22) | $1 (0.11 / 0.69; $3,604; 0.22) | $14 (0.45 / 0.82; $8,290; 0.45) | $2 (0.53 / 0.78; $424; 0.48) |
| `s1` (0.94) | $38 (0.66 / 1.29; $24,890; 0.90) | $4 (0.64 / 1.28; $2,516; 0.87) | $23 (0.71 / 1.22; $16,568; 0.96) | $4 (1.01 / 1.20; $1,073; 1.04) |
| `s1b` (0.96) | $35 (0.62 / 1.23; $25,780; 0.85) | $3 (0.61 / 1.23; $2,610; 0.82) | $26 (0.81 / 1.26; $16,481; 1.07) | $4 (1.06 / 1.23; $993; 1.10) |
| `s2` (1.02), delivered | $46 (0.69 / 1.22; $15,615; 0.94) | $5 (0.67 / 1.22; $1,556; 0.92) | $22 (0.56 / 1.29; $15,735; 1.07) | $4 (0.83 / 1.25; $728; 1.14) |

- Candidate `s1`, what differs from the delivered settings: `PrimaryExitCrossLookback` 3 → 2, `PrimaryMacdFastPeriod` 10 → 12, `PrimaryMacdSlowPeriod` 22 → 26, `RtyMacdFastPeriod` 21 → 17, bar period (minutes) 15 → 20 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1458 sets per market.

First-grid choice: PrimaryExitCrossLookback=2, PrimaryMacdFastPeriod=12, PrimaryMacdSlowPeriod=26, PrimaryMacdSmoothPeriod=13, RtyMacdFastPeriod=17, RtyMacdSlowPeriod=26, BarMinutes=20 (NQ); PrimaryExitCrossLookback=2, PrimaryMacdFastPeriod=12, PrimaryMacdSlowPeriod=26, PrimaryMacdSmoothPeriod=13, RtyMacdFastPeriod=17, RtyMacdSlowPeriod=26, BarMinutes=20 (ES).
Bars: [10, 15, 20] -> [15, 20, 25, 30] (upper edge, beyond it).

- PrimaryExitCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- PrimaryMacdFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- PrimaryMacdSlowPeriod: NQ [22, 26, 30], ES [22, 26, 30] (refined: half-gaps)
- PrimaryMacdSmoothPeriod: NQ [13, 16, 19], ES [13, 16, 19] (upper edge, beyond it)
- RtyMacdFastPeriod: NQ [17, 21, 25], ES [17, 21, 25] (upper edge, beyond it)
- RtyMacdSlowPeriod: NQ [26], ES [26] (refined: half-gaps (dropped: grid cap))

Sets per market per bar period: 243; per market: 972.

</details>

**Capacity alternative** (candidate `s1b`, score 0.96; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `PrimaryExitCrossLookback` 3 → 2, `PrimaryMacdFastPeriod` 10 → 17, `PrimaryMacdSlowPeriod` 22 → 18, `RtyMacdFastPeriod` 21 → 17, bar period (minutes) 15 → 20.
- **To get it from the delivered settings, ES and MES:** `PrimaryExitCrossLookback` 3 → 2, `PrimaryMacdFastPeriod` 10 → 17, `PrimaryMacdSlowPeriod` 22 → 18, `RtyMacdFastPeriod` 21 → 17, bar period (minutes) 15 → 20.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 216 | $46 | 0.69 | 1.22 | 1.98 | $15,615 |
| Capacity alternative | NQ | 214 | $35 | 0.62 | 1.23 | 1.50 | $25,780 |
| Delivered | MNQ | 211 | $5 | 0.67 | 1.22 | 1.93 | $1,556 |
| Capacity alternative | MNQ | 207 | $3 | 0.61 | 1.23 | 1.48 | $2,610 |
| Delivered | ES | 212 | $22 | 0.56 | 1.29 | 1.76 | $15,735 |
| Capacity alternative | ES | 214 | $26 | 0.81 | 1.26 | 1.74 | $16,481 |
| Delivered | MES | 129 | $4 | 0.83 | 1.25 | 2.53 | $728 |
| Capacity alternative | MES | 128 | $4 | 1.06 | 1.23 | 2.11 | $993 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $887,104, $156 a day); two thirds up to 26 ($4,573,591, $600 a day); most net result a day at 77 contracts ($13,420,936, $970 a day); participation limit: not met even by one contract (43.5% of the entries and 36.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $109,022, $19 a day); two thirds up to 34 ($614,739, $79 a day); most net result a day at 106 contracts ($1,907,099, $132 a day); participation limit: not met even by one contract (29.0% of the entries and 31.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 13 contracts (capital about $1,304,310, $300 a day); two thirds up to 96 ($9,555,185, $1,626 a day); the net result a day still grows at 150 contracts, the largest size searched ($14,890,474, $2,177 a day); participation limit: up to 1 contract (9.8% of the entries and 5.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 16 contracts (capital about $184,197, $56 a day); two thirds up to 120 ($1,360,092, $304 a day); the net result a day still grows at 150 contracts, the largest size searched ($1,695,788, $353 a day); participation limit: not met even by one contract (21.1% of the entries and 15.6% of those exits exceed it at one contract).
- Of the capacity alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `PrimaryMacdFastPeriod` 17 (the largest value tested); `PrimaryMacdSlowPeriod` 18 (the smallest value tested); `PrimaryMacdSmoothPeriod` 13 (the largest value tested); `RtyMacdFastPeriod` 17 (the largest value tested); `BarMinutes` 20 (the largest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.11 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.84, the reference set-up 0.21); NQ, chosen from both instruments' earlier years: −0.12 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.84, the reference set-up 0.21); ES, chosen from the instrument's own earlier years: 0.31 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.06, the reference set-up 0.45); ES, chosen from both instruments' earlier years: 0.10 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.06, the reference set-up 0.45). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

- **Independent review** ([b01](../optimized-originals/reviews/b01.md), 2026-11-30 14:24; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 7, 8, 9, 10, 13; corrected or answered since: 3, 7, 8. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,458/972 settings, walk-forward scored 0.50/0.67 and overfitting was 54%. The eight winning neighbors ranged from 0.66 to 1.04. All 324 second-grid sets with RTY periods 25/26 missed the trade-count minimum. Double costs leave $43/$19, but $80,885 of $92,690 NQ net came in 2025–26. Lines 127–155 round the current RTY bid and MACD before comparing against the same cross. Historical Last bars cannot establish the bid or reproduce that rounding test against live quotes.


### `Strategy50g1`

*Version:* the author's release.

The strategy enters long on the primary instrument using the bid and MACD from 60-minute RTY bars. A bearish crossover of the primary MACD or the native session-close rule can close the position.

- **Entry rule:** On each eligible primary bar close, a one-bar cross above of RTY MACD(12,26,9) over its average stores the current RTY bid and current MACD as integers using Convert.ToInt32. A cross below stores the corresponding down-cross values. After those updates and the primary exit check, submit a market EnterLong when RTY bid is strictly above the stored up-cross bid, the one-bar RTY cross above is present, current RTY MACD is strictly below the stored up-cross MACD, and the stored up-cross MACD is strictly below the stored down-cross MACD. Both the bid comparison and the current MACD comparison use up-cross records already refreshed on this update.
- **Exits:** On the primary bar close, a one-bar cross below of the primary MACD(12,26,9) under its average submits a market ExitLong for DefaultQuantity. The exit check precedes the entry check. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session exit. The code submits no price stop or target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. OnBarUpdate returns on secondary updates and when CurrentBars[0] is below 1 or CurrentBars[5] is below 3. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The source has no clock or weekday gate.
- **Size:** The primary entry and exit both pass Convert.ToInt32(DefaultQuantity). The source uses the platform's default quantity and sends no orders on RTY or ZN.
- **Documented set-up:** The July 2022 release table reports 50g1 on ES and NQ at 5 minutes, ZW at 17, YM and RTY at 10 and FDAX at 6. The table header labels the June 1, 2021 through June 1, 2022 tests with autoclose at 5:00 p.m. Eastern (4:00 p.m. Central) and a secondary one-tick series. The g1 source description instead lists ZW at 15 and spells FDAX as FDAC. The release's 10-minute baseline and session-close comparisons describe the unlettered Strategy 50. The executable g1 class has no intraday entry window. Its settings default to SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20, MACDbottom=-20, MACDtop2=20 and MACDbottom2=-20.
- **Needs:** The package includes the standard MACD source. Two MACD instances use RTY closes and primary closes. The archive adds, in order, NQ 03-22 36-range and 30-minute, NQ 06-22 30-minute and 36-range, RTY 09-22 60-minute and ZN 09-22 50-minute, all Last. The range bars require tick history. RTY is series 5. The executable conditions reference neither the other four NQ series nor ZN.
- **Limits:** The stored up-cross bid and MACD used for entry have just been rounded with Convert.ToInt32, so their comparisons can depend on the fractional part of the current values. The down-cross MACD starts at 1 until first updated. All eight published settings are unused in the executable signal and exit logic. The release describes the unlettered strategy's rules separately from the g1 download. The table header names a one-tick secondary series. The g1 source adds six series and sets OrderFillResolution=OrderFillResolution.Standard. The author's fill guide requires Standard for strategies with multiple embedded series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-50.md:29-35`, `strategies/strategy-50.md:58-60`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:83-87`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:126-142`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:150-155`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:185-205`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:227-241`, `downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/src/Strategies/Strategy50g1.cs:26-38`, `downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/src/Strategies/Strategy50g1.cs:42-76`, `downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/src/Strategies/Strategy50g1.cs:78-101`, `downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/src/Strategies/Strategy50g1.cs:103-141`, `downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/src/Strategies/Strategy50g1.cs:144-192`, `forwardtest/book.csv:1-257`, `downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/src/Indicators/@MACD.cs:34-57`, `data/ocr/ecdb98c24d7b32215e56d7abcb8ecb065282be6b25d23add293f1c6802f81a15.txt:1-1`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`.

**Files.** [`Strategy50g1.cs`](../../downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/src/Strategies/Strategy50g1.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-50g1__1bbsix9NQQZvMVttgrBou-In6MpTE3gRb/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 10 | 2019-01-01 to 2026-11-13 | 289 | $5,445 | 0.09 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`, `NQ 06-22`, `RTY 09-22`, `ZN 09-22`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 5-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`, `MACDtop2=20`, `MACDbottom2=-20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyMacdFastPeriod=12`, `RtyMacdSlowPeriod=26`, `RtyMacdSmoothPeriod=9`, `PrimaryMacdFastPeriod=12`, `PrimaryMacdSlowPeriod=26`, `PrimaryMacdSmoothPeriod=9`, `RtyCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: RTY 12-26. Adds another instrument: ZN 12-26. Needs tick data: two added 36-range Last series require historical ticks. The release table has a table-wide one-tick fill label. The author requires Standard order fills for an embedded multi-series strategy such as g1, and the g1 source contains no one-tick series.
- **Comparison with the author's class:** 347 identical trades on NQ, 5-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.35 against -0.64 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.36 against -0.59). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy50g1Optimized.cs`](../optimized-originals/Strategy50g1Optimized.cs), labeled `Strategy50g1Optimized`; its defaults are the settings for NQ and MNQ on 14-minute bars. ES and MES: 14-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (240 trades), ES (241 trades).
- **Changed from the reference set-up, NQ and MNQ:** `PrimaryMacdFastPeriod` 12 → 16, `PrimaryMacdSlowPeriod` 26 → 17, `PrimaryMacdSmoothPeriod` 9 → 18, `RtyMacdFastPeriod` 12 → 16, bar period (minutes) 5 → 14.
- **Changed from the reference set-up, ES and MES:** `PrimaryMacdFastPeriod` 12 → 16, `PrimaryMacdSlowPeriod` 26 → 17, `PrimaryMacdSmoothPeriod` 9 → 18, `RtyMacdFastPeriod` 12 → 16, bar period (minutes) 5 → 14.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 344 | −$13 | −0.43 | −0.58 | 0.76 | $30,085 |
| Optimized (delivered) | NQ | 240 | $4 | 0.10 | 0.48 | 1.06 | $26,475 |
| Reference set-up | MNQ | 331 | −$1 | −0.43 | −0.65 | 0.76 | $3,168 |
| Optimized (delivered) | MNQ | 235 | $0.3 | 0.06 | 0.45 | 1.04 | $2,694 |
| Reference set-up | ES | 354 | −$11 | −0.61 | −0.90 | 0.65 | $24,809 |
| Optimized (delivered) | ES | 241 | $3 | 0.15 | 0.36 | 1.09 | $11,275 |
| Reference set-up | MES | 210 | −$2 | −0.79 | −1.00 | 0.57 | $2,103 |
| Optimized (delivered) | MES | 150 | $1 | 0.24 | 0.29 | 1.15 | $762 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$13 → $4 (Sharpe −0.43 → 0.10, since 2024 −0.58 → 0.48); MNQ −$1 → $0.3 (Sharpe −0.43 → 0.06, since 2024 −0.65 → 0.45); ES −$11 → $3 (Sharpe −0.61 → 0.15, since 2024 −0.90 → 0.36); MES −$2 → $1 (Sharpe −0.79 → 0.24, since 2024 −1.00 → 0.29).
- **With the costs doubled** (net result a day at one contract): NQ $4 → $1; MNQ $0.3 → −$0.2; ES $3 → $0.1; MES $1 → $0.05.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 818%; MNQ 1377%; ES 573%; MES 352%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $1,205, 2020 −$3,355, 2021 $3,250, 2022 −$13,790, 2023 $2,800, 2024 $12,410, 2025 $1,745, 2026 $4,395; ES 2019 $1,434, 2020 −$3,052, 2021 $2,157, 2022 −$1,808, 2023 $1,929, 2024 $3,168, 2025 −$736, 2026 $3,623.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $137,182, $4 a day); two thirds up to 2 ($274,538, $6 a day); most net result a day at 3 contracts ($412,018, $6 a day); participation limit: not met even by one contract (57.1% of the entries and 53.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $14,011, $0.3 a day); two thirds up to 1 ($14,011, $0.3 a day); most net result a day at 2 contracts ($28,032, $0.3 a day); participation limit: not met even by one contract (40.9% of the entries and 37.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $70,860, $3 a day); two thirds up to 3 ($212,753, $7 a day); most net result a day at 7 contracts ($496,979, $10 a day); participation limit: not met even by one contract (19.9% of the entries and 15.8% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $7,302, $1 a day); two thirds up to 4 ($29,259, $2 a day); most net result a day at 8 contracts ($58,616, $2 a day); participation limit: not met even by one contract (42.0% of the entries and 34.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 8.9% late there); 90% of the one-contract Sharpe ratio up to 3 ($5 a day, Sharpe 0.04), two thirds up to 3 ($5 a day, Sharpe 0.04); ES: at least nine tenths of the executed exits on time up to 30 contracts (the largest size of the tested ladder that still does; 10.0% late there); 90% of the one-contract Sharpe ratio up to 2 ($6 a day, Sharpe 0.14), two thirds up to 10 ($24 a day, Sharpe 0.11).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.35 against −0.64 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.36 and −0.59): on NQ 0.26 over the whole history and 0.67 for 2024-26 (reference set-up: −0.33 and −0.50), on ES 0.19 and 0.34 (−0.59 and −0.94), on MNQ 0.19 and 0.64 (−0.31 and −0.63), on MES 0.26 and 0.25 (−0.76 and −1.08). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$12,690 together and 2023 to 2026 net $21,350. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$1,480 together and 2023 to 2026 net $1,993. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$1,269 together and 2023 to 2026 net $7,984. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.45 on NQ and −0.32 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.34 and 0.26 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.78. In 78% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PrimaryMacdSlowPeriod` 17 (the smallest value tested); `PrimaryMacdSmoothPeriod` 18 (the largest value tested).
- Candidate `s1` scored −0.01. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.00. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.35. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.50 (the study's final choice, `s2`, on the same days 0.34, the reference set-up −0.35); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.45 (the study's final choice, `s2`, on the same days 0.34, the reference set-up −0.35); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.18 (the study's final choice, `s2`, on the same days 0.26, the reference set-up −0.72); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.32 (the study's final choice, `s2`, on the same days 0.26, the reference set-up −0.72). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.64) | −$13 (−0.43 / −0.58; $30,085; −0.41) | −$1 (−0.43 / −0.65; $3,168; −0.47) | −$11 (−0.61 / −0.90; $24,809; −0.76) | −$2 (−0.79 / −1.00; $2,103; −0.92) |
| `s1` (-0.01) | −$0.1 (−0.00 / 0.13; $20,670; 0.13) | −$0.1 (−0.04 / 0.14; $2,128; 0.09) | −$2 (−0.11 / 0.02; $11,284; −0.09) | −$0.2 (−0.13 / −0.11; $1,034; −0.17) |
| `s1b` (-0.00) | −$15 (−0.41 / −0.07; $38,905; −0.20) | −$2 (−0.44 / −0.08; $3,995; −0.26) | −$0.1 (−0.00 / 0.41; $12,656; 0.19) | $0.4 (0.19 / 0.22; $773; 0.26) |
| `s2` (0.35), delivered | $4 (0.10 / 0.48; $26,475; 0.47) | $0.3 (0.06 / 0.45; $2,694; 0.41) | $3 (0.15 / 0.36; $11,275; 0.26) | $1 (0.24 / 0.29; $762; 0.25) |

- Candidate `s1`, what differs from the delivered settings: `PrimaryMacdSlowPeriod` 17 → 18, `PrimaryMacdSmoothPeriod` 18 → 12, bar period (minutes) 14 → 10 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `PrimaryMacdSlowPeriod` 17 → 26, `PrimaryMacdSmoothPeriod` 18 → 12, `RtyMacdFastPeriod` 16 → 8, bar period (minutes) 14 → 10 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: ExitCrossLookback=1, PrimaryMacdFastPeriod=16, PrimaryMacdSlowPeriod=18, PrimaryMacdSmoothPeriod=12, RtyMacdFastPeriod=16, BarMinutes=10 (NQ); ExitCrossLookback=1, PrimaryMacdFastPeriod=16, PrimaryMacdSlowPeriod=18, PrimaryMacdSmoothPeriod=12, RtyMacdFastPeriod=16, BarMinutes=10 (ES).
Bars: [5, 10] -> [5, 10, 12, 14] (upper edge, beyond it).

- ExitCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- PrimaryMacdFastPeriod: NQ [16, 17], ES [16, 17] (upper edge, beyond it)
- PrimaryMacdSlowPeriod: NQ [17, 18], ES [17, 18] (lower edge, beyond it)
- PrimaryMacdSmoothPeriod: NQ [12, 15, 18], ES [12, 15, 18] (upper edge, beyond it)
- RtyMacdFastPeriod: NQ [16, 20, 24], ES [16, 20, 24] (upper edge, beyond it)

Sets per market per bar period: 36; per market: 144.

Extension (2026-11-30 15:53 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (14 minutes), so the bar periods [16, 19, 22, 28] are added with the same sets; the study and the choice are made again on the whole second grid (8 bar periods, 288 sets per market).

</details>

- **Independent review** ([b03](../optimized-originals/reviews/b03.md), 2026-11-30 20:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 2, 4, 6, 8, 10, 13; corrected or answered since: 1, 2. The reviewer on the weight of the evidence (figures as they were on that day): 486/288 settings, neighbourhood 0.32, overfitting 78%, walk-forward −0.45/−0.32. The repaired result is positive on all four markets. Its best 5% supplied 818%/573% of mini net. Doubled costs leave $0.84/$0.08, and MNQ still loses. Execution assumptions dominate this edge.


### `Strategy50i`

*Version:* the author's release.

Strategy 50i sells short on the primary instrument using the bid and MACD of a 60-minute RTY series. A bearish crossover on the primary instrument’s MACD requests a cover, and native session-close handling is enabled.

- **Entry rule:** Calculate=Calculate.OnBarClose. Only a primary-series update runs the rules. A one-bar CrossAbove of the RTY MACD line over its average stores GetCurrentBid(5) and MACD1.Default[0] as integers using Convert.ToInt32. A one-bar CrossBelow stores the down-cross bid and MACD line the same way. After these writes and after the exit check, the strategy calls EnterShort for a market short on the primary when all four conditions hold. The RTY bid is strictly above the saved up-cross bid, the RTY MACD crosses above its average within one bar, the current RTY MACD line at [0] is strictly above the saved up-cross MACD, and PreviouscrossaboveMACDbid is strictly below the saved down-cross MACD. PreviouscrossaboveMACDbid stays at its initial value of 1. There is no long entry.
- **Exits:** On a one-bar CrossBelow of the primary MACD line below its average, ExitShort submits a market cover for the default quantity with empty signal names. This check precedes the short-entry block and the two checks are independent. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. Neither SL nor TP places a protective order.
- **Filters and limits:** BarsRequiredToTrade=20. Execution returns when BarsInProgress differs from 0, CurrentBars[0] is below 1, or CurrentBars[5] is below 3. The five tracking fields start at 1. The code sets EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. It contains no explicit clock or weekday window.
- **Size:** EnterShort and ExitShort each pass Convert.ToInt32(DefaultQuantity). Only the primary contract receives orders. The source contains no separate sizing rule.
- **Documented set-up:** The July 7, 2022 minute-bar table lists 50i on NQ 18, ES 17, ZB 51, ZW 10, ZN 53, FDAX 6 and GC 4. The release’s selections by market also include GC 4 and ZB 51 for this variant. The table labels the sample June 1, 2021 through June 1, 2022 and auto-close at 5 p.m. Eastern (4 p.m. Central). The class description names NQ(18) and RTY(50). The same release gives 10 minutes for the unlettered strategy and identifies 60-minute RTY as the common input. The source sets SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20, MACDbottom=-20, MACDtop2=20 and MACDbottom2=-20. It uses 12, 26 and 9 for both MACDs. The source does not say which trading-hours template or session start was used.
- **Needs:** Two built-in MACDs take Closes[5] and the primary Close, respectively. The download adds, in order, NQ 03-22 36-range and 30-minute bars, NQ 06-22 30-minute and 36-range bars, RTY 09-22 60-minute bars and ZN 09-22 50-minute bars, all Last. The primary and RTY supply the only direct signal inputs. The range bars need historical tick data. The class sets OrderFillResolution=OrderFillResolution.Standard.
- **Limits:** On an up-cross the entry compares unrounded values to integers just saved from that same up-cross. Convert.ToInt32 rounds to the nearest integer, using the even integer at a midpoint. An earlier up-cross is not retained for those comparisons. PreviouscrossdownBid is written but never read. The eight public parameters are unused by the active trading rules. The release table mentions a one-tick secondary series. The author describes the variant tests as Standard backtests and says the multiple instruments precluded High fills. The class registers six range and minute series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-50.md:29-35`, `strategies/strategy-50.md:61-63`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:102-102`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:130-146`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:150-178`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:196-209`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:229-235`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:213-226`, `forwardtest/book.csv:1-257`, `downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/src/Strategies/Strategy50i.cs:26-38`, `downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/src/Strategies/Strategy50i.cs:40-76`, `downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/src/Strategies/Strategy50i.cs:78-91`, `downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/src/Strategies/Strategy50i.cs:94-125`, `downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/src/Strategies/Strategy50i.cs:127-142`, `downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/src/Strategies/Strategy50i.cs:144-192`.

**Files.** [`Strategy50i.cs`](../../downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/src/Strategies/Strategy50i.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-50i__11Fr72VANCeU8kirrgevzFxuMal62hBqw/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 10 | 2019-01-01 to 2026-11-13 | 222 | $14,000 | 0.20 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`, `NQ 06-22`, `RTY 09-22`, `ZN 09-22`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 18-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`, `MACDtop2=20`, `MACDbottom2=-20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyMacdFast=12`, `RtyMacdSlow=26`, `RtyMacdSmooth=9`, `PrimaryMacdFast=12`, `PrimaryMacdSlow=26`, `PrimaryMacdSmooth=9`, `RtyCrossLookback=1`, `PrimaryCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: RTY 12-26. Adds another instrument: ZN 12-26. Needs tick data: the two added 36-range Last series require tick history even though the signal code does not read them. The down-cross RTY MACD threshold of 1 is a private SetDefaults seed. Check the trading-hours template for the documented 16:00 Central session close.
- **Comparison with the author's class:** 199 identical trades on NQ, 18-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.

### `Strategy50d`

*Version:* the author's release.

Strategy50d buys the primary futures contract on a 60-minute Russell 2000 futures (RTY) MACD upcross when the RTY bid and MACD pass two comparisons against rounded values. A primary-chart MACD upcross or the native session close can exit the long position.

- **Entry rule:** At a primary bar close, CrossAbove(RTY MACD.Default, RTY MACD.Avg, 1) updates PreviousCrossupBid from GetCurrentBid(5) and PreviouscrossaboveMACD from MACD1.Default[0], using Convert.ToInt32 for both. The entry block reads the RTY bid again and submits a managed EnterLong market order when that bid is strictly below PreviousCrossupBid, the same RTY upcross test is true, and the current RTY MACD is strictly above PreviouscrossaboveMACD. This block follows the primary exit test. There is no short entry.
- **Exits:** CrossAbove(MACD2.Default, MACD2.Avg, 1) on the primary Close submits a managed ExitLong market order on the primary bar-close update. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session exits. The class submits no price stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. Only BarsInProgress 0 runs the logic, and the primary and RTY CurrentBars indexes must be at least 1 and 3 respectively. BarsRequiredToTrade=20 and EntriesPerDirection=1. There is no entry clock or weekday filter. SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20, MACDbottom=-20, MACDtop2=20 and MACDbottom2=-20 are declared inputs with no effect on the order rules.
- **Size:** EnterLong and ExitLong each pass Convert.ToInt32(DefaultQuantity). EntriesPerDirection=1 limits concurrent long entries, and the strategy supplies no independent sizing rule.
- **Documented set-up:** The July 7, 2022 release table tests 50d on NQ and ES at 13 minutes in rows 23 and 21, CL at 31 minutes, ZW at 15 and ZN at 10. Its market-by-market selection table repeats ES 13 and CL 31. The test spans June 1, 2021 through June 1, 2022 with a 17:00 Eastern (16:00 Central) autoclose. The release gives no entry window or 50d parameter overrides. The class description lists FDAX 8, YM 9, NQ 15, ES 13, ZW 15, CL 31, 6B 8 and ZN 11. The release's 10-minute default and its published portfolio apply to the unlettered Strategy 50 and its reverse.
- **Needs:** Two built-in MACDs use periods 12, 26 and 9. One reads Closes[5] from RTY and the other reads the primary Close. In registration order, the six added Last series are NQ 03-22 Range 36, NQ 03-22 Minute 30, NQ 06-22 Minute 30, NQ 06-22 Range 36, RTY 09-22 Minute 60 and ZN 09-22 Minute 50. Historical ticks are needed to construct the range bars. The active order rules read prices only from RTY and the primary series. There is no custom indicator dependency.
- **Limits:** The two upcross snapshots used for entry are refreshed earlier in the same OnBarUpdate. Both comparisons use the newly rounded integers. Downcrosses also store a bid and MACD, but the long-entry block reads neither. The table heading mentions an added one-tick series. The author calls the variant tests Standard backtests and says multiple instruments precluded High order fill. The class sets OrderFillResolution=OrderFillResolution.Standard and registers only range and minute series. Its session exit is relative to the configured session end.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Strategies/Strategy50d.cs:25-38`, `downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Strategies/Strategy50d.cs:40-76`, `downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Strategies/Strategy50d.cs:78-101`, `downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Strategies/Strategy50d.cs:103-125`, `downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Strategies/Strategy50d.cs:127-141`, `downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Strategies/Strategy50d.cs:143-191`, `downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Indicators/@MACD.cs:27-59`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:2-5`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:69-79`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:99-104`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:126-144`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:150-160`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:196-213`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:237-243`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:213-226`, `strategies/strategy-50.md:52-54`, `forwardtest/README.md:5-11`, `forwardtest/book.csv:1-257`.

**Files.** [`Strategy50d.cs`](../../downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Strategies/Strategy50d.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-50d__1XDnwQxKtzQIUh-ECM1Q8lyvlCECCZ33Y/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 10 | 2019-01-01 to 2026-11-13 | 433 | $13,145 | 0.12 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`, `NQ 06-22`, `RTY 09-22`, `ZN 09-22`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 13-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`, `MACDtop2=20`, `MACDbottom2=-20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyMacdFast=12`, `RtyMacdSlow=26`, `RtyMacdSmooth=9`, `PrimaryMacdFast=12`, `PrimaryMacdSlow=26`, `PrimaryMacdSmooth=9`, `RtyCrossLookback=1`, `PrimaryCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: RTY 12-26. Adds another instrument: ZN 12-26. Needs tick data: the two added 36-range series require historical ticks for the primary instrument. The source registers the ZN series and both pairs of extra primary-market series without using their prices in the signal.
- **Comparison with the author's class:** 416 identical trades on NQ, 13-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.83 against 0.22 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.81 against 0.22). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy50dOptimized.cs`](../optimized-originals/Strategy50dOptimized.cs), labeled `Strategy50dOptimized`; its defaults are the settings for NQ and MNQ on 13-minute bars. ES and MES: 13-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (354 trades), ES (358 trades).
- **Changed from the reference set-up, NQ and MNQ:** `PrimaryCrossLookback` 1 → 3, `PrimaryMacdSlow` 26 → 18, `PrimaryMacdSmooth` 9 → 11, `RtyMacdSmooth` 9 → 15.
- **Changed from the reference set-up, ES and MES:** `PrimaryCrossLookback` 1 → 3, `PrimaryMacdSlow` 26 → 18, `PrimaryMacdSmooth` 9 → 11, `RtyMacdSmooth` 9 → 15.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 409 | $5 | 0.08 | 0.12 | 1.04 | $29,365 |
| Optimized (delivered) | NQ | 345 | $25 | 0.53 | 0.79 | 1.34 | $21,245 |
| Reference set-up | MNQ | 390 | $0.3 | 0.05 | 0.10 | 1.03 | $2,968 |
| Optimized (delivered) | MNQ | 326 | $2 | 0.51 | 0.77 | 1.33 | $2,143 |
| Reference set-up | ES | 402 | $11 | 0.37 | 0.36 | 1.20 | $13,714 |
| Optimized (delivered) | ES | 350 | $16 | 0.65 | 0.87 | 1.45 | $9,826 |
| Reference set-up | MES | 261 | $1 | 0.45 | 0.28 | 1.23 | $1,302 |
| Optimized (delivered) | MES | 214 | $2 | 0.78 | 0.80 | 1.55 | $1,012 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $5 → $25 (Sharpe 0.08 → 0.53, since 2024 0.12 → 0.79); MNQ $0.3 → $2 (Sharpe 0.05 → 0.51, since 2024 0.10 → 0.77); ES $11 → $16 (Sharpe 0.37 → 0.65, since 2024 0.36 → 0.87); MES $1 → $2 (Sharpe 0.45 → 0.78, since 2024 0.28 → 0.80).
- **With the costs doubled** (net result a day at one contract): NQ $25 → $20; MNQ $2 → $2; ES $16 → $11; MES $2 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 143%; MNQ 145%; ES 127%; MES 99%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $1,420, 2020 $65, 2021 $4,330, 2022 −$415, 2023 $9,820, 2024 $29,540, 2025 −$9,745, 2026 $15,675; ES 2019 $1,810, 2020 −$990, 2021 $1,254, 2022 $6,282, 2023 $4,362, 2024 $10,582, 2025 −$6,739, 2026 $15,414.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 11: 0.80, 12: 0.64, **13: 0.80**, 14: 0.87, 15: 0.74 (mean 0.77; the five side by side 0.79, mean correlation of their daily results 0.90; 14% of their entries and 27% of their exits fall on the same time and side as one on another of the five charts); ES 11: 0.74, 12: 0.56, **13: 0.83**, 14: 0.59, 15: 0.55 (mean 0.65; the five side by side 0.67, mean correlation of their daily results 0.87; 14% of their entries and 27% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $299,466, $46 a day); two thirds up to 8 ($1,198,135, $137 a day); most net result a day at 21 contracts ($3,148,808, $201 a day); participation limit: not met even by one contract (51.3% of the entries and 49.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $30,490, $5 a day); two thirds up to 11 ($167,729, $18 a day); most net result a day at 29 contracts ($442,665, $27 a day); participation limit: not met even by one contract (37.1% of the entries and 36.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $307,418, $57 a day); two thirds up to 20 ($1,536,718, $210 a day); most net result a day at 59 contracts ($4,537,763, $338 a day); participation limit: not met even by one contract (19.4% of the entries and 12.3% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $25,982, $6 a day); two thirds up to 18 ($155,845, $26 a day); most net result a day at 53 contracts ($459,539, $42 a day); participation limit: not met even by one contract (35.0% of the entries and 23.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 6.9% late there); 90% of the one-contract Sharpe ratio up to 6 ($164 a day, Sharpe 0.58), two thirds up to 6 ($164 a day, Sharpe 0.58); ES: at least nine tenths of the executed exits on time up to 30 contracts (the largest size of the tested ladder that still does; 9.2% late there); 90% of the one-contract Sharpe ratio up to 30 ($432 a day, Sharpe 0.59), two thirds up to 30 ($432 a day, Sharpe 0.59).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.83 against 0.22 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.81 and 0.22): on NQ 0.56 over the whole history and 1.03 for 2024-26 (reference set-up: 0.04 and 0.27), on ES 0.61 and 1.05 (0.27 and 0.29), on MNQ 0.57 and 1.00 (0.04 and 0.24), on MES 0.83 and 0.96 (0.40 and 0.20). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.63 on NQ and 0.14 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.72 and 0.82 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.62. In 62% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Candidate `s1` scored 0.61. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.64. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.83. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.37 (the study's final choice, `s2`, on the same days 0.72, the reference set-up 0.27); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.63 (the study's final choice, `s2`, on the same days 0.72, the reference set-up 0.27); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.08 (the study's final choice, `s2`, on the same days 0.82, the reference set-up 0.53); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.14 (the study's final choice, `s2`, on the same days 0.82, the reference set-up 0.53). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.22) | $5 (0.08 / 0.12; $29,365; 0.15) | $0.3 (0.05 / 0.10; $2,968; 0.14) | $11 (0.37 / 0.36; $13,714; 0.28) | $1 (0.45 / 0.28; $1,302; 0.30) |
| `s1` (0.61) | $32 (0.48 / 0.74; $30,010; 0.60) | $3 (0.47 / 0.77; $3,186; 0.65) | $17 (0.47 / 0.75; $17,819; 0.56) | $3 (0.63 / 0.68; $1,029; 0.62) |
| `s1b` (0.64) | $25 (0.47 / 0.69; $31,510; 0.61) | $2 (0.44 / 0.67; $3,262; 0.59) | $19 (0.52 / 0.81; $16,294; 0.63) | $3 (0.68 / 0.75; $900; 0.70) |
| `s2` (0.83), delivered | $25 (0.53 / 0.79; $21,245; 0.80) | $2 (0.51 / 0.77; $2,143; 0.79) | $16 (0.65 / 0.87; $9,826; 0.83) | $2 (0.78 / 0.80; $1,012; 0.89) |

- Candidate `s1`, what differs from the delivered settings: `PrimaryCrossLookback` 3 → 2, `PrimaryMacdSmooth` 11 → 9, `RtyMacdSmooth` 15 → 12, bar period (minutes) 13 → 16 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `PrimaryCrossLookback` 3 → 2, `PrimaryMacdFast` 12 → 8, `PrimaryMacdSmooth` 11 → 12, `RtyMacdSmooth` 15 → 12, bar period (minutes) 13 → 16 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: PrimaryCrossLookback=2, PrimaryMacdFast=12, PrimaryMacdSlow=18, PrimaryMacdSmooth=9, RtyMacdSmooth=12, BarMinutes=16 (NQ); PrimaryCrossLookback=2, PrimaryMacdFast=12, PrimaryMacdSlow=18, PrimaryMacdSmooth=9, RtyMacdSmooth=12, BarMinutes=16 (ES).
Bars: [10, 13, 16] -> [13, 16, 20, 24] (upper edge, beyond it).

- PrimaryCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- PrimaryMacdFast: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- PrimaryMacdSlow: NQ [14, 16, 18], ES [14, 16, 18] (lower edge, beyond it)
- PrimaryMacdSmooth: NQ [7, 9, 11], ES [7, 9, 11] (refined: half-gaps)
- RtyMacdSmooth: NQ [12, 15, 18], ES [12, 15, 18] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b03](../optimized-originals/reviews/b03.md), 2026-11-30 20:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 2, 4, 6, 8, 10, 12, 13; corrected or answered since: 1, 2. The reviewer on the weight of the evidence (figures as they were on that day): 486/972 settings, neighbourhood 0.70, overfitting 62%, walk-forward 0.63/0.14. After restoring the exits, 2026 NQ earns $15,675, top shares are 143%/127%, and doubled costs leave $20/$11. The historical RTY bid and the timing of its MACD cross matter to execution.


### `Strategy50a1`

*Version:* the author's release.

Strategy 50a1 uses an upward cross of the hourly RTY MACD and comparisons against stored RTY bid and MACD values to sell short on the primary instrument. A separate upward MACD cross on the primary instrument signals a cover.

- **Entry rule:** On a primary bar close, test whether RTY MACD(12,26,9) crossed above or below its average with a one-bar lookback. Store the current RTY bid and MACD at each detected cross, rounding each to an integer with Convert.ToInt32. After those updates, submit a market EnterShort when an RTY cross above is present, GetCurrentBid(1) is strictly above the stored down-cross bid, and both current RTY MACD[0] and the just-updated integer up-cross MACD are strictly below the stored down-cross MACD.
- **Exits:** After the entry test on each eligible primary bar close, a one-bar cross above of the primary MACD(12,26,9) over its average submits a market ExitShort. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class submits no protective stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update returns when BarsInProgress differs from 0, CurrentBars[0] is below 1 or CurrentBars[1] is below 3. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The code applies no weekday or clock filter.
- **Size:** EnterShort and ExitShort both use Convert.ToInt32(DefaultQuantity) on the primary instrument. The strategy submits no RTY orders and sets no separate contract quantity.
- **Documented set-up:** The July 2022 article gives a 10-minute baseline for the unlettered strategy. Its variant table lists 50a1 on ZS at 15 minutes, NQ at 50 and ZB at 45 for June 1, 2021 through June 1, 2022. The December 2022 equity futures master sheet gives NQ 54-minute bars for December 1, 2021 through December 1, 2022, with both SL and TP set to 10000 and the four other inputs at their code defaults. The header specifies a 5 p.m. Eastern autoclose (4 p.m. Central) and the accompanying post specifies CME US Index Futures ETH trading hours. The class defaults are SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20 and MACDbottom=-20.
- **Needs:** The download includes the NinjaTrader MACD indicator. The class calculates one MACD on 60-minute RTY Last-bar closes and one on primary closes. It reads GetCurrentBid(1) for RTY and adds no tick series.
- **Limits:** All six user settings are unused by the order logic. The down-cross bid and MACD start at 1 and serve as comparison values until the first detected down-cross. An entry can therefore precede the first recorded down-cross. The stored up-cross bid is never read, and PreviouscrossaboveMACDbid is only initialized. The master sheet lists a secondary one-tick series. The distributed class adds hourly RTY bars and sets OrderFillResolution=OrderFillResolution.Standard.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-50.md:46-48`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:2-5`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:83-87`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:130-136`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:142-144`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:152-154`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:202-205`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:2-4`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:211-222`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:101`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:87`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:139`, `downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/src/Strategies/Strategy50a1.cs:26-38`, `downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/src/Strategies/Strategy50a1.cs:42-84`, `downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/src/Strategies/Strategy50a1.cs:87-135`, `downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/src/Strategies/Strategy50a1.cs:137-172`, `downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/src/Indicators/@MACD.cs:27-56`, `downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/src/Indicators/@MACD.cs:77-100`, `forwardtest/README.md:11`, `forwardtest/book.csv:1-257`.

**Files.** [`Strategy50a1.cs`](../../downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/src/Strategies/Strategy50a1.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-50a1__1edcro9Sz9AYNctfnUiIz_CiAIwLTZZXI/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 54 minute | 2021-12-01 to 2022-12-01 | $41,490 | 1.98 | -$8,430 | 50 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:101` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 10 | 2019-01-01 to 2026-11-13 | 520 | $7,250 | 0.06 |  |

The class at its code defaults with one change: the contract month written into its code (`RTY 03-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 54-minute bars; `SL=10000`, `TP=10000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyMacdFastPeriod=12`, `RtyMacdSlowPeriod=26`, `RtyMacdSmoothPeriod=9`, `PrimaryMacdFastPeriod=12`, `PrimaryMacdSlowPeriod=26`, `PrimaryMacdSmoothPeriod=9`, `RtyCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Adds another instrument: RTY 12-26. Use CME US Index Futures ETH for the documented session close. The master sheet lists a secondary one-tick series, but the class adds only hourly RTY Last bars and requires Standard fill resolution.
- **Comparison with the author's class:** 473 identical trades on NQ, 54-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.74 against -0.15 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.73 against -0.17). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy50a1Optimized.cs`](../optimized-originals/Strategy50a1Optimized.cs), labeled `Strategy50a1Optimized`; its defaults are the settings for NQ and MNQ on 50-minute bars. ES and MES: 50-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (474 trades), ES (475 trades).
- **Changed from the reference set-up, NQ and MNQ:** `ExitCrossLookback` 1 → 2, `PrimaryMacdFastPeriod` 12 → 8, `PrimaryMacdSlowPeriod` 26 → 38, `PrimaryMacdSmoothPeriod` 9 → 6, `RtyMacdSlowPeriod` 26 → 38, bar period (minutes) 54 → 50.
- **Changed from the reference set-up, ES and MES:** `ExitCrossLookback` 1 → 2, `PrimaryMacdFastPeriod` 12 → 8, `PrimaryMacdSlowPeriod` 26 → 38, `PrimaryMacdSmoothPeriod` 9 → 6, `RtyMacdSlowPeriod` 26 → 38, bar period (minutes) 54 → 50.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 465 | −$3 | −0.03 | −0.62 | 0.99 | $67,675 |
| Optimized (delivered) | NQ | 467 | $52 | 0.54 | 0.86 | 1.28 | $30,945 |
| Reference set-up | MNQ | 448 | −$0.1 | −0.01 | −0.64 | 0.99 | $7,216 |
| Optimized (delivered) | MNQ | 451 | $5 | 0.54 | 0.83 | 1.28 | $3,022 |
| Reference set-up | ES | 464 | −$8 | −0.18 | −0.39 | 0.93 | $35,372 |
| Optimized (delivered) | ES | 468 | $25 | 0.49 | 0.67 | 1.25 | $14,912 |
| Reference set-up | MES | 291 | −$0.3 | −0.06 | −0.44 | 0.98 | $3,892 |
| Optimized (delivered) | MES | 295 | $4 | 0.63 | 0.61 | 1.35 | $1,561 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$3 → $52 (Sharpe −0.03 → 0.54, since 2024 −0.62 → 0.86); MNQ −$0.1 → $5 (Sharpe −0.01 → 0.54, since 2024 −0.64 → 0.83); ES −$8 → $25 (Sharpe −0.18 → 0.49, since 2024 −0.39 → 0.67); MES −$0.3 → $4 (Sharpe −0.06 → 0.63, since 2024 −0.44 → 0.61).
- **With the costs doubled** (net result a day at one contract): NQ $52 → $46; MNQ $5 → $4; ES $25 → $19; MES $4 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 207%; MNQ 205%; ES 216%; MES 172%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $4,900, 2020 −$1,725, 2021 −$2,325, 2022 $30,105, 2023 −$9,955, 2024 −$1,145, 2025 $10,380, 2026 $75,850; ES 2019 −$72, 2020 −$10,031, 2021 $9,866, 2022 $21,201, 2023 −$2,453, 2024 −$4,300, 2025 $13,047, 2026 $23,501.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $926,773, $143 a day); two thirds up to 14 ($4,316,324, $495 a day); most net result a day at 40 contracts ($12,307,320, $784 a day); participation limit: not met even by one contract (46.3% of the entries and 54.2% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $126,389, $19 a day); two thirds up to 20 ($630,846, $72 a day); most net result a day at 59 contracts ($1,857,668, $115 a day); participation limit: not met even by one contract (31.5% of the entries and 44.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $649,532, $91 a day); two thirds up to 25 ($4,054,114, $416 a day); most net result a day at 75 contracts ($12,148,204, $679 a day); participation limit: not met even by one contract (16.5% of the entries and 3.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $73,996, $14 a day); two thirds up to 24 ($442,814, $59 a day); most net result a day at 73 contracts ($1,343,396, $97 a day); participation limit: not met even by one contract (30.2% of the entries and 12.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 8.6% late there); 90% of the one-contract Sharpe ratio up to 6 ($257 a day, Sharpe 0.45), two thirds up to 6 ($257 a day, Sharpe 0.45); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 8.6% late there); 90% of the one-contract Sharpe ratio up to 6 ($125 a day, Sharpe 0.41), two thirds up to 30 ($465 a day, Sharpe 0.32).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.74 against −0.15 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.73 and −0.17): on NQ 0.59 over the whole history and 0.92 for 2024-26 (reference set-up: 0.11 and −0.58), on ES 0.65 and 0.76 (−0.01 and −0.20), on MNQ 0.64 and 0.88 (0.18 and −0.60), on MES 0.75 and 0.70 (0.15 and −0.26). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.37 on NQ and −0.02 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.68 and 0.90 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PrimaryMacdFastPeriod` 8 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.74. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.61. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.02 (the study's final choice, `s1`, on the same days 0.68, the reference set-up 0.25); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.37 (the study's final choice, `s1`, on the same days 0.68, the reference set-up 0.25); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.22 (the study's final choice, `s1`, on the same days 0.90, the reference set-up 0.19); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.02 (the study's final choice, `s1`, on the same days 0.90, the reference set-up 0.19). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.15) | −$3 (−0.03 / −0.62; $67,675; −0.24) | −$0.1 (−0.01 / −0.64; $7,216; −0.21) | −$8 (−0.18 / −0.39; $35,372; −0.11) | −$0.3 (−0.06 / −0.44; $3,892; −0.05) |
| `s1` (0.74), delivered | $52 (0.54 / 0.86; $30,945; 0.76) | $5 (0.54 / 0.83; $3,022; 0.76) | $25 (0.49 / 0.67; $14,912; 0.70) | $4 (0.63 / 0.61; $1,561; 0.72) |
| `s1b` (0.61) | $40 (0.40 / 0.41; $39,495; 0.48) | $4 (0.40 / 0.39; $4,175; 0.48) | $21 (0.44 / 0.65; $16,735; 0.71) | $3 (0.63 / 0.61; $1,659; 0.77) |

- Candidate `s1b`, what differs from the delivered settings: `PrimaryMacdSlowPeriod` 38 → 26, bar period (minutes) 50 → 54 (on every market).

- **Independent review** ([b06](../optimized-originals/reviews/b06.md), November 2026; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 9, 12, 14. The reviewer on the weight of the evidence (figures as they were on that day): Across 576 settings the neighborhood scores 0.46 and annual selection +0.37/−0.02. Four years were profitable on each mini. NQ earned $75,850 in 2026 alone. Concentration is 207%/216% and doubled costs leave $46/$19. Execution depends on the RTY feed and all four markets fail one-contract participation.


### `Strategy50`

*Version:* the author's release.

This version sells short on the primary instrument when the RTY bid is above its stored down-cross bid and the RTY MACD crosses up below the integer MACD value saved at that down-cross. A crossover on the primary instrument supplies the signal to cover.

- **Entry rule:** Calculate=Calculate.OnBarClose. On each eligible primary close, the strategy records the bid and current MACD line of the 60-minute RTY series on each one-bar crossover of its MACD line and average, using Convert.ToInt32 for each stored observation. The fields initially hold 1, so the first short can use 1 for both down-cross comparisons before an eligible primary update has recorded a down-cross. On an RTY cross above, it sends a market short on the primary if GetCurrentBid(1) is strictly above the stored down-cross bid and the current RTY MACD line is strictly below the stored down-cross MACD. It stores the new cross observations before testing the entry.
- **Exits:** After the entry check, a cross above of the primary MACD line over its average within one bar submits a market order to cover. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. Both MACDs use fast 12, slow 26 and smoothing 9. The class places no stop or profit-target order.
- **Filters and limits:** BarsRequiredToTrade=20. The method returns on secondary callbacks, on a primary bar index below 1 or on an RTY bar index below 3. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Both signals can be evaluated on the same primary close. The code contains no additional clock window.
- **Size:** Entry and exit both pass Convert.ToInt32(DefaultQuantity). The strategy contains no sizing tiers. RTY supplies the signal and receives no orders.
- **Documented set-up:** The July 2022 portfolio update lists 10-minute ES, NQ and YM charts. The release tested 10-minute bars with session-close exits both enabled and disabled. It specifies Standard fills and a quarterly roll of the 60-minute RTY signal contract. After market replay the author reversed NQ, FDAX and ZN in the July portfolio. The December 2022 master sheet lists NQ 52-minute bars with 10000 for both SL and TP. Its other four inputs match the source defaults. It specifies a 17:00 Eastern autoclose (16:00 Central), and its linking post specifies CME US Index Futures ETH. The separate Strategy50_Original download labels its chart as NQ 50-minute. An August 2023 update lists HG at 29 minutes and RTY at 51 minutes.
- **Needs:** The source creates NinjaTrader MACD on the secondary RTY closes and on the primary close. It adds one 60-minute Last series for RTY 03-23 and requests RTY bid prices. The source sets OrderFillResolution=OrderFillResolution.Standard. The master sheet mentions one-tick secondary data in its general heading. This class has no added tick series.
- **Limits:** The release walkthrough describes a long entry with a fourth comparison between saved MACD values. The selected source submits only shorts and tests three conditions. The source defaults SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20 and MACDbottom=-20 are never read by the order logic. The bid and MACD at an up-cross are stored but never used in an order condition.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-50.md:29-45`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:2-5`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:102-104`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:154-178`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:185-213`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:139-145`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-5`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:100-100`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:139-139`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:171-171`, `downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/src/Strategies/Strategy50.cs:28-39`, `downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/src/Strategies/Strategy50.cs:42-78`, `downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/src/Strategies/Strategy50.cs:80-94`, `downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/src/Strategies/Strategy50.cs:96-132`, `downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/src/Strategies/Strategy50.cs:136-172`, `downloads/gdrive/copy-of-strategy-50-original__1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/src/Strategies/Strategy50.cs:76-88`, `downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/src/Indicators/@MACD.cs:45-59`, `forwardtest/book.csv:1-257`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:83-87`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:227-233`, `downloads/gdrive/copy-of-strategy-50-original__1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/src/Strategies/Strategy50.cs:28-28`, `downloads/gdrive/copy-of-strategy-50-original__1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/src/Strategies/Strategy50.cs:44-45`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:87-87`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:2-4`, `forwardtest/README.md:6-11`.

**Files.** [`Strategy50.cs`](../../downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/src/Strategies/Strategy50.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-50__11BfN85l7WyM2_fHOVxkMNWUAVdZqWULN/src/Indicators/@MACD.cs), [`Strategy50.cs`](../../downloads/gdrive/copy-of-strategy-50-original__1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/src/Strategies/Strategy50.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-50-original__1hgoVzpjTgwYbtuNtzrWd1zP0oj3zaM_D/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

3 rows of the author's own result sheets and posts name this class (3 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | RTY | 51 minute | 2022-07-01 to 2023-07-01 | $12,695 | 1.71 | -$5,405 | 66 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | HG | 29 minute | 2022-07-01 to 2023-07-01 | $12,425 | 1.76 | -$5,112 | 66 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 52 minute | 2021-12-01 to 2022-12-01 | $56,955 | 2.01 | -$8,445 | 75 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:100` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 10 | 2019-01-01 to 2026-11-13 | 745 | $23,630 | 0.16 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`, `NQ 06-22`, `RTY 03-23`, `RTY 09-22`, `ZN 09-22`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 52-minute bars; `SL=10000`, `TP=10000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyFastPeriod=12`, `RtySlowPeriod=26`, `RtySignalPeriod=9`, `ExitFastPeriod=12`, `ExitSlowPeriod=26`, `ExitSignalPeriod=9`, `RtyCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Adds another instrument: RTY 12-26. The master sheet mentions one-tick data. The release specifies Standard fills because this strategy adds RTY.
- **Comparison with the author's class:** 653 identical trades on NQ, 52-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.71 against -0.02 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.72 against -0.01). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy50Optimized.cs`](../optimized-originals/Strategy50Optimized.cs), labeled `Strategy50Optimized`; its defaults are the settings for NQ and MNQ on 52-minute bars. ES and MES: 52-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (621 trades), ES (622 trades).
- **Changed from the reference set-up, NQ and MNQ:** `ExitCrossLookback` 1 → 2, `ExitFastPeriod` 12 → 16, `ExitSlowPeriod` 26 → 34, `RtySlowPeriod` 26 → 36.
- **Changed from the reference set-up, ES and MES:** `ExitCrossLookback` 1 → 2, `ExitFastPeriod` 12 → 16, `ExitSlowPeriod` 26 → 34, `RtySlowPeriod` 26 → 36.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 643 | $28 | 0.27 | −0.23 | 1.10 | $65,880 |
| Optimized (delivered) | NQ | 613 | $57 | 0.53 | 0.85 | 1.24 | $29,185 |
| Reference set-up | MNQ | 617 | $3 | 0.28 | −0.25 | 1.10 | $6,670 |
| Optimized (delivered) | MNQ | 585 | $6 | 0.56 | 0.81 | 1.25 | $3,042 |
| Reference set-up | ES | 645 | −$7 | −0.13 | −0.41 | 0.96 | $37,432 |
| Optimized (delivered) | ES | 614 | $23 | 0.42 | 0.77 | 1.19 | $32,368 |
| Reference set-up | MES | 404 | −$1 | −0.16 | −0.54 | 0.95 | $4,457 |
| Optimized (delivered) | MES | 381 | $2 | 0.36 | 0.70 | 1.16 | $3,390 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $28 → $57 (Sharpe 0.27 → 0.53, since 2024 −0.23 → 0.85); MNQ $3 → $6 (Sharpe 0.28 → 0.56, since 2024 −0.25 → 0.81); ES −$7 → $23 (Sharpe −0.13 → 0.42, since 2024 −0.41 → 0.77); MES −$1 → $2 (Sharpe −0.16 → 0.36, since 2024 −0.54 → 0.70).
- **With the costs doubled** (net result a day at one contract): NQ $57 → $48; MNQ $6 → $5; ES $23 → $15; MES $2 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 232%; MNQ 220%; ES 288%; MES 337%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$1,005, 2020 $2,320, 2021 $12,360, 2022 $19,895, 2023 −$10,460, 2024 −$3,655, 2025 $11,595, 2026 $84,470; ES 2019 −$1,978, 2020 $10,260, 2021 $5,503, 2022 −$1,077, 2023 −$5,768, 2024 −$8,279, 2025 −$810, 2026 $49,030.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,014,265, $154 a day); two thirds up to 12 ($4,052,292, $464 a day); most net result a day at 34 contracts ($11,466,839, $723 a day); participation limit: not met even by one contract (49.4% of the entries and 57.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $103,744, $17 a day); two thirds up to 18 ($621,803, $74 a day); most net result a day at 51 contracts ($1,760,302, $115 a day); participation limit: not met even by one contract (36.9% of the entries and 48.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $522,984, $63 a day); two thirds up to 15 ($2,613,704, $235 a day); most net result a day at 44 contracts ($7,663,936, $376 a day); participation limit: not met even by one contract (22.6% of the entries and 7.2% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $39,295, $4 a day); two thirds up to 8 ($157,120, $12 a day); most net result a day at 21 contracts ($412,301, $19 a day); participation limit: not met even by one contract (34.1% of the entries and 18.4% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 7.3% late there); 90% of the one-contract Sharpe ratio up to 6 ($259 a day, Sharpe 0.44), two thirds up to 6 ($259 a day, Sharpe 0.44); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 8.5% late there); 90% of the one-contract Sharpe ratio up to 5 ($98 a day, Sharpe 0.36), two thirds up to 20 ($292 a day, Sharpe 0.27).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.71 against −0.02 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.72 and −0.01): on NQ 0.57 over the whole history and 0.92 for 2024-26 (reference set-up: 0.42 and −0.16), on ES 0.51 and 0.89 (−0.03 and −0.26), on MNQ 0.71 and 0.86 (0.48 and −0.18), on MES 0.41 and 0.81 (−0.05 and −0.40). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$772 together and 2024 to 2026 net $3,617. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.02 on NQ and 0.22 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.52 and 0.57 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `ExitFastPeriod` 16 (the largest value tested); `ExitSlowPeriod` 34 (the largest value tested); `RtySlowPeriod` 36 (the largest value tested).
- Candidate `s1` scored 0.63. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.71. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.10 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.52, the reference set-up 0.57); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.02 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.52, the reference set-up 0.57); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.12 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.57, the reference set-up 0.19); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.22 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.57, the reference set-up 0.19). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.02) | $28 (0.27 / −0.23; $65,880; 0.13) | $3 (0.28 / −0.25; $6,670; 0.15) | −$7 (−0.13 / −0.41; $37,432; −0.14) | −$1 (−0.16 / −0.54; $4,457; −0.22) |
| `s1` (0.63) | $50 (0.47 / 0.85; $46,010; 0.67) | $5 (0.49 / 0.83; $4,565; 0.72) | $19 (0.36 / 0.63; $22,269; 0.59) | $2 (0.33 / 0.56; $2,599; 0.53) |
| `s1b` (0.71), delivered | $57 (0.53 / 0.85; $29,185; 0.75) | $6 (0.56 / 0.81; $3,042; 0.79) | $23 (0.42 / 0.77; $32,368; 0.70) | $2 (0.36 / 0.70; $3,390; 0.61) |

- Candidate `s1`, what differs from the delivered settings: `ExitSignalPeriod` 9 → 13, `ExitSlowPeriod` 34 → 26 (on every market).


### `Strategy50c1rev`

*Version:* reversed version.

Strategy 50 Reverse sells the primary contract short when the 60-minute RTY MACD crosses above its average and the bid and MACD pass three strict comparisons. An upward MACD cross on the primary contract submits a cover, and the session-close exit is enabled by default.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the entry is evaluated on a primary bar close. MACD1 takes series 5 closes (60-minute RTY) with fast 12, slow 26 and smoothing 9. A one-bar cross above its average writes GetCurrentBid(5) and the current MACD line [0] to integer fields using Convert.ToInt32. A one-bar cross below its average writes the corresponding down-cross fields. After these updates, an upward cross submits EnterShort at market if the RTY bid is strictly below the integer bid just stored, the current RTY MACD line is strictly above the integer MACD just stored, and that integer MACD is strictly below the stored down-cross MACD.
- **Exits:** After testing entry, a one-bar cross of the primary close MACD(12,26,9) line above its average submits ExitShort at market using DefaultQuantity. The native session exit uses IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. There is no long entry, price stop or profit target.
- **Filters and limits:** BarsRequiredToTrade=20 and EntriesPerDirection=1. The code also requires CurrentBars[0] at least 1 and CurrentBars[5] at least 3. The five bid and MACD memory fields start at 1. There is no custom weekday or time filter.
- **Size:** Both managed orders use Convert.ToInt32(DefaultQuantity) on the primary instrument. The class sets no separate quantity and never submits an order on RTY or ZN.
- **Documented set-up:** The July 7, 2022 release specifies 10-minute primary bars for all contracts and identifies FDAX, NQ and ZN as the contracts traded in reverse in the June 12 to July 1 market replay. It compares session-close and overnight runs for the family. The source does not say which session-close choice the reverse replay used or give an intraday window. The file description also lists FDAX (8), YM (9), NQ (12), ES (7), ZW (59), CL (26), 6B (18) and ZN (10). The source defaults are SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20, MACDbottom=-20, MACDtop2=20 and MACDbottom2=-20.
- **Needs:** Both indicator instances use the native MACD, whose source is included in the download. The archive adds NQ 03-22 at 36 range and 30 minutes, NQ 06-22 at 30 minutes and 36 range, RTY 09-22 at 60 minutes and ZN 09-22 at 50 minutes, all Last. The two range series require tick history to build. The order logic reads the primary series and RTY.
- **Limits:** The comparison against the stored down-cross MACD uses its initial integer value of 1 until the first observed downward cross. On an up-cross, rounding the just-read RTY bid and MACD can determine whether the other two strict comparisons pass. The stored down-cross bid, the field PreviouscrossaboveMACDbid and all eight public inputs have no effect on orders. The release's long-entry walkthrough describes the forward version.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Strategies/Strategy50c1rev.cs:24-38`, `downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Strategies/Strategy50c1rev.cs:40-76`, `downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Strategies/Strategy50c1rev.cs:78-91`, `downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Strategies/Strategy50c1rev.cs:94-125`, `downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Strategies/Strategy50c1rev.cs:127-140`, `downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Strategies/Strategy50c1rev.cs:144-192`, `downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Indicators/@MACD.cs:34-58`, `downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Indicators/@MACD.cs:79-118`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:2-6`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:83-87`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:102-108`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:118-120`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:134-145`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:150-160`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:185-211`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:227-231`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:139-147`, `strategies/strategy-50.md:64-66`, `forwardtest/README.md:6-11`, `forwardtest/book.csv:1-257`.

**Files.** [`Strategy50c1rev.cs`](../../downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Strategies/Strategy50c1rev.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy50-reversed__1SBXCa7HRWWBHMf0CDJEMI3s8JqO6-IQ-/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 10 | 2019-01-01 to 2026-11-13 | 294 | -$10,055 | -0.12 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`, `NQ 06-22`, `RTY 09-22`, `ZN 09-22`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 10-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`, `MACDtop2=20`, `MACDbottom2=-20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyMacdFastPeriod=12`, `RtyMacdSlowPeriod=26`, `RtyMacdSignalPeriod=9`, `RtyCrossLookback=1`, `ExitMacdFastPeriod=12`, `ExitMacdSlowPeriod=26`, `ExitMacdSignalPeriod=9`, `ExitCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: RTY 12-26. Adds another instrument: ZN 12-26. Needs tick data: building the two 36-range auxiliary series requires historical ticks, even though the order logic reads only primary and RTY data. Only the primary instrument receives orders. The four same-root subscriptions and the ZN subscription are unused by the signal, and all six secondary slots must keep their order.
- **Comparison with the author's class:** 294 identical trades on NQ, 10-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy50f1`

*Version:* the author's release.

On each primary bar close, this long-only strategy checks an upward MACD crossover on 60-minute RTY bars and compares the RTY bid and MACD with integer crossing records. An upward MACD crossover on the primary bars submits the primary long exit.

- **Entry rule:** On an RTY MACD up-cross, store the current RTY bid and current RTY MACD line [0] as integers using Convert.ToInt32. On a down-cross, store the corresponding down-cross bid and MACD. These updates run on primary closes, before the order tests. Submit a primary EnterLong market order when the RTY bid is strictly above the stored up-cross bid, the RTY MACD line crosses above its average within one bar, its current value is strictly below the stored up-cross MACD, and that stored value is strictly below the stored down-cross MACD. Because the up-cross assignments have already run, the bid and MACD comparisons use the values rounded on that same evaluation.
- **Exits:** A one-bar upward cross of the primary MACD line over its average submits ExitLong at market before the entry test. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. SL=1000 and TP=1000 do not submit a stop or a target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The guard requires CurrentBars[0] >= 1 and CurrentBars[5] >= 3. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. All five integer crossing records start at 1. The code contains no clock or weekday entry filter and issues no short order.
- **Size:** EnterLong and ExitLong both pass Convert.ToInt32(DefaultQuantity) on the primary series. The class has no position-sizing input or secondary-instrument order.
- **Documented set-up:** The July 7, 2022 release table tests June 1, 2021 through June 1, 2022 with a 5 p.m. Eastern autoclose (4 p.m. Central). It lists 50f1 on ES 9-minute and NQ 4-minute bars and also lists YM 7, ZW 55, RTY 10, ZB 29, ZS 10 and 6B 10 minutes. The source description agrees on NQ and ES and lists YM 7, NQ 4, ES 9, ZW 56, 6B 24, ZS 10 and RTY 9. The July table specifies the close time. The source does not say when entries must begin. The release gives 10 minutes across markets for unlettered Strategy 50 and compares both session-close choices there. For f1 the source sets SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20, MACDbottom=-20, MACDtop2=20 and MACDbottom2=-20. None enters a trading expression.
- **Needs:** NinjaTrader MACD takes 12, 26 and 9 on RTY closes and on primary closes. The archive includes the platform MACD source. In order, the class adds NQ 03-22 36-range and 30-minute bars, NQ 06-22 30-minute and 36-range bars, RTY 09-22 60-minute bars, and ZN 09-22 50-minute bars, all Last. The trading expressions read the primary series and RTY at index 5. The range series require tick history for construction. The author describes Standard order fills for this multi-instrument backtest.
- **Limits:** The release explains the unlettered 50c1 entry using down-cross variables. The f1 source compares the current bid and current MACD to the crossing records it has just refreshed on an up-cross. The stored down-cross MACD starts at 1 and keeps that value until the first observed down-cross. PreviouscrossdownBid is written but never read, and PreviouscrossaboveMACDbid is only initialized. The table heading mentions a one-tick secondary series. This class registers six range or minute series and selects Standard order fills.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-50.md:33-36`, `strategies/strategy-50.md:55-57`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:2-5`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:83-87`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:102-108`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:126-144`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:150-155`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:185-205`, `content/strategy-descriptions/2022-07-07-automated-trading-strategy-50/index.md:227-237`, `data/ocr/ecdb98c24d7b32215e56d7abcb8ecb065282be6b25d23add293f1c6802f81a15.txt:1-1`, `downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Strategies/Strategy50f1.cs:26-38`, `downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Strategies/Strategy50f1.cs:42-76`, `downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Strategies/Strategy50f1.cs:78-101`, `downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Strategies/Strategy50f1.cs:103-140`, `downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Strategies/Strategy50f1.cs:144-192`, `downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Indicators/@MACD.cs:27-57`, `forwardtest/book.csv:1-257`.

**Files.** [`Strategy50f1.cs`](../../downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Strategies/Strategy50f1.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-50f1__1Jv0hLjMZmN637YA_DQ4LkrGFkdbJA5Sr/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 10 | 2019-01-01 to 2026-11-13 | 266 | -$43,315 | -0.58 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`, `NQ 06-22`, `RTY 09-22`, `ZN 09-22`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 4-minute bars; `SL=1000`, `TP=1000`, `Limitlong=-10`, `Limitshort=10`, `MACDtop=20`, `MACDbottom=-20`, `MACDtop2=20`, `MACDbottom2=-20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RtyMacdFastPeriod=12`, `RtyMacdSlowPeriod=26`, `RtyMacdSmoothPeriod=9`, `PrimaryMacdFastPeriod=12`, `PrimaryMacdSlowPeriod=26`, `PrimaryMacdSmoothPeriod=9`, `RtyCrossLookback=1`, `PrimaryCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Adds another instrument: RTY 12-26. Adds another instrument: ZN 12-26. Needs tick data: the two 36-range Last series need ticks to build. The study feed has tick history only from late November 2025. The strategy checks CurrentBars only for primary and RTY data. The July table labels a one-tick secondary series. The released multi-series class uses Standard fills and declares only range and minute series.
- **Comparison with the author's class:** 345 identical trades on NQ, 4-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
