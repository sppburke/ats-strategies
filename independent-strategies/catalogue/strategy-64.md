# Strategy 64: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-64.md`](../../strategies/strategy-64.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 64 A | NQ | Qualified | live | 27 | 390 | 43.1 | 0.9 | -$14,895 | -$552 | -$31,155 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 207). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy64c`

*Version:* the author's release.

Strategy64c trades a Thursday window using MACD crossovers on a fixed 30-minute NQ series. It compares NQ bids and MACD values recorded at crossovers to select market entries on the primary instrument.

- **Entry rule:** On a primary bar close, CrossAbove or CrossBelow tests whether the NQ MACD line crossed its average within one bar. Before testing any entry, the code saves the current secondary bid and MACD line for that crossing direction using Convert.ToInt32. Each entry tests the current unrounded MACD line and the current secondary bid plus Limitlong times the primary TickSize. On an up-cross, four independent tests can submit EnterLong. The adjusted bid must be above the stored down-cross bid with MACD below the stored down-cross MACD, below the stored up-cross bid with MACD above the stored up-cross MACD, at or above the stored up-cross bid with MACD below the stored up-cross MACD, or below the stored down-cross bid with MACD above the stored down-cross MACD. On a down-cross, two independent tests can submit EnterShort. Both require the adjusted bid strictly above the stored up-cross bid. One requires MACD below the stored up-cross MACD, the other requires MACD above it. Each successful branch submits a market entry on the primary instrument.
- **Exits:** SetProfitTarget uses a tick-based limit target and SetStopLoss uses a tick-based stop with the simulated-stop flag false. The source defaults are TP=1000 and SL=1000. The managed entry methods can reverse an existing opposite position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. Crossing the end of the entry window does not itself exit a trade.
- **Filters and limits:** Every entry requires the current MACD average strictly above MACDbottom=-20 and strictly below MACDtop=20 at the source defaults. The primary timestamp must fall strictly after 04:00 and strictly before 15:00 on Thursday in platform time. Calculate=Calculate.OnBarClose. The code only processes BarsInProgress 0, after CurrentBars[0] reaches 1 and CurrentBars[1] reaches 3. Native defaults include BarsRequiredToTrade=20 and EntriesPerDirection=1. The source sets Limitlong=-10 and Limitshort=10. Both directions use Limitlong.
- **Size:** Every market entry passes Convert.ToInt32(DefaultQuantity). There is no position-sizing formula. The published test used one contract per primary instrument.
- **Documented set-up:** The March 16, 2023 release describes one-contract micro futures tests from March 1, 2022 to March 1, 2023. Its Strategy 64c rows list MNQ 06-23 at 26, 34 and 39 minutes, MYM 06-23 at 34 minutes and M2K 06-23 at 39 minutes. All use SL=500, TP=20, Limitlong=0, Limitshort=0, MACDtop=40 and MACDbottom=-40. The timing table gives Thursday 04:00–15:00 Eastern, equivalent to 03:00–14:00 Central. On April 19, 2023 the author suggested checking the Chicago and New York time-zone settings when reproducing results.
- **Needs:** The archived strategy adds a 30-minute Last series for NQ 06-23. It reads GetCurrentBid(1) and uses NinjaTrader MACD on Closes[1] with fast period 12, slow period 26 and smoothing 9. The package includes the standard MACD source. The strategy calls for no tick series.
- **Limits:** The stored bids and MACD lines are rounded to integers. An up-cross branch that compares with the up-cross snapshot is already using the values saved on this update. The crossover snapshots start at 1, and PreviouscrossaboveMACDbid and Limitshort have no effect on entries. GetCurrentBid(1) requests a bid, while the added series is Last. The source does not say how NinjaTrader substitutes historical bid prices when running on minute bars.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:2-6`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:71-77`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:94-108`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:110-122`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:134-140`, `data/ocr/73b19bd2c8912ba8cc6cc3082ea0805068a1ae36d622b1eef304c47ba35c9bd7.txt:3-5`, `data/ocr/ec54cbf332c451dd679cb33282b127971c0afc8f6857a73982021d8816a027f2.txt:3-5`, `data/ocr/ec54cbf332c451dd679cb33282b127971c0afc8f6857a73982021d8816a027f2.txt:32-34`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/comments.md:37-39`, `strategies/strategy-64.md:43-54`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs:26-36`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs:41-73`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs:75-94`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs:96-118`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs:120-143`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs:146-170`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs:172-196`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs:200-236`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Indicators/@MACD.cs:34-57`, `downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Indicators/@MACD.cs:90-100`, `content/newsletter/2022-11-29-how-to-update-a-strategy-to-the-current/index.md:28-33`.

**Files.** [`Strategy64c.cs`](../../downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Strategies/Strategy64c.cs), [`@MACD.cs`](../../downloads/gdrive/strategy-64c__14GwsYY1s3EaiV3rwvgTNyGuLAwJZBAk1/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 184 | $45,115 | 0.49 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 119 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 34-minute bars; `SL=500`, `TP=20`, `Limitlong=0`, `Limitshort=0`, `MACDtop=40`, `MACDbottom=-40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `CrossLookbackBars=1`, `EntryStartHour=4`, `EntryStartMinute=0`, `EntryStartSecond=0`, `EntryEndHour=15`, `EntryEndMinute=0`, `EntryEndSecond=0`.
- **To know before running it:** Documented on MNQ. Adds another instrument: NQ 12-26. Study set-up differs from the comparison set-up: the study uses Thursday 03:00–14:00 Central for the published 04:00–15:00 Eastern window. Comparison uses the reference’s literal Thursday 04:00–15:00 platform time.
- **Comparison with the author's class:** 238 identical trades on NQ, 34-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.52 against -0.28 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.68 against -0.28). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy64cOptimized.cs`](../optimized-originals/Strategy64cOptimized.cs), labeled `Strategy64cOptimized`; its defaults are the settings for NQ and MNQ on 4-minute bars. ES and MES: 4-minute bars, and set `SL=625`, `TP=20`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults, gives exactly the trades of the study's final runs: NQ (538 trades), ES (559 trades).
- **Reference set-up of the study:** the author's published set-up, expressed through settings that this copy exposes (`EntryStartHour=3`, `EntryEndHour=14`; clock times in US Central). The author's class as downloaded cannot be set to it; the comparison of trade lists was made at the class's own defaults.
- **Changed from the reference set-up, NQ and MNQ:** `EntryEndHour` 14 → 13, `MacdSmoothPeriod` 9 → 4, `SL` 500 → 3125, `TP` 20 → 100, bar period (minutes) 34 → 4.
- **Changed from the reference set-up, ES and MES:** `EntryEndHour` 14 → 13, `MacdSmoothPeriod` 9 → 4, `SL` 500 → 625, bar period (minutes) 34 → 4.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 252 | $1 | 0.17 | −0.32 | 1.16 | $5,168 |
| Optimized (delivered) | NQ | 534 | $24 | 0.58 | 0.55 | 1.35 | $16,295 |
| Reference set-up | MNQ | 239 | $0.1 | 0.18 | −0.42 | 1.19 | $561 |
| Optimized (delivered) | MNQ | 511 | $2 | 0.54 | 0.50 | 1.33 | $1,775 |
| Reference set-up | ES | 246 | −$3 | −0.19 | −0.81 | 0.87 | $14,189 |
| Optimized (delivered) | ES | 555 | $7 | 0.34 | 1.29 | 1.19 | $19,831 |
| Reference set-up | MES | 137 | −$1 | −0.41 | −0.90 | 0.75 | $1,528 |
| Optimized (delivered) | MES | 312 | −$0.2 | −0.07 | 0.67 | 0.96 | $1,413 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $1 → $24 (Sharpe 0.17 → 0.58, since 2024 −0.32 → 0.55); MNQ $0.1 → $2 (Sharpe 0.18 → 0.54, since 2024 −0.42 → 0.50); ES −$3 → $7 (Sharpe −0.19 → 0.34, since 2024 −0.81 → 1.29); MES −$1 → −$0.2 (Sharpe −0.41 → −0.07, since 2024 −0.90 → 0.67).
- **With the costs doubled** (net result a day at one contract): NQ $24 → $19; MNQ $2 → $2; ES $7 → $3; MES −$0.2 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 32%; MNQ 34%; ES 49%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $2,580, 2020 $33,835, 2021 −$495, 2022 −$8,675, 2023 $4,320, 2024 $1,825, 2025 $14,630, 2026 $655; ES 2019 $2,423, 2020 $15,691, 2021 −$6,860, 2022 −$6,219, 2023 −$5,159, 2024 $5,290, 2025 $8,101, 2026 $1,746.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $261,855, $44 a day); two thirds up to 7 ($914,737, $117 a day); most net result a day at 13 contracts ($1,696,175, $138 a day); participation limit: not met even by one contract (24.7% of the entries and 64.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $26,525, $4 a day); two thirds up to 9 ($119,150, $14 a day); most net result a day at 22 contracts ($291,794, $18 a day); participation limit: not met even by one contract (17.0% of the entries and 59.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $138,164, $13 a day); two thirds up to 7 ($482,684, $35 a day); most net result a day at 14 contracts ($965,400, $47 a day); participation limit: up to 1 contract (2.0% of the entries and 5.2% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (8.0% of the entries and 8.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the largest size of the tested ladder that still does; 8.8% late there); 90% of the one-contract Sharpe ratio up to 3 ($66 a day, Sharpe 0.52), two thirds up to 3 ($66 a day, Sharpe 0.52); ES: at least nine tenths of the executed exits on time up to 15 contracts (the largest size of the tested ladder that still does; 9.5% late there); 90% of the one-contract Sharpe ratio up to 15 ($102 a day, Sharpe 0.32), two thirds up to 15 ($102 a day, Sharpe 0.32).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.52 against −0.28 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.68 and −0.28): on NQ 0.61 over the whole history and 0.38 for 2024-26 (reference set-up: −0.02 and −0.12), on ES 0.34 and 1.37 (−0.22 and −0.76), on MNQ 0.65 and 0.33 (0.31 and −0.24), on MES −0.03 and 0.52 (−0.36 and −0.84). **It runs on 4-minute bars, where the reference set-up runs on 34-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 8.5 times less clock time; one that was changed as well covers its new number of the new bars. The delivered version is the same rule on another clock, and its trade list differs from the reference set-up's; the "Changed from the reference set-up" lines above list the bar period with the other settings. **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$195 on MES, against $48,675 on NQ, $4,431 on MNQ and $15,012 on ES. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.41 on NQ and −0.53 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.26 and 0.00 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.93. In 93% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Candidate `s1` scored 0.23. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.20. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.52. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: −0.51 (the study's final choice, `s2`, on the same days 0.26); NQ, chosen from both instruments' earlier years: −0.41 (the study's final choice, `s2`, on the same days 0.26); ES, chosen from the instrument's own earlier years: −0.68 (the study's final choice, `s2`, on the same days 0.00); ES, chosen from both instruments' earlier years: −0.53 (the study's final choice, `s2`, on the same days 0.00). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.28) | $1 (0.17 / −0.32; $5,168; −0.07) | $0.1 (0.18 / −0.42; $561; 0.03) | −$3 (−0.19 / −0.81; $14,189; −0.49) | −$1 (−0.41 / −0.90; $1,528; −0.60) |
| `s1` (0.23) | $26 (0.73 / 0.36; $10,425; 0.62) | $3 (0.73 / 0.33; $1,049; 0.66) | $4 (0.19 / −0.01; $12,026; 0.08) | −$1 (−0.29 / −0.40; $1,353; −0.42) |
| `s1b` (0.20) | $20 (0.55 / 0.25; $12,619; 0.52) | $2 (0.53 / 0.22; $1,266; 0.54) | $3 (0.14 / 0.02; $12,780; 0.13) | −$1 (−0.32 / −0.36; $1,280; −0.38) |
| `s2` (0.52), delivered | $24 (0.58 / 0.55; $16,295; 0.49) | $2 (0.54 / 0.50; $1,775; 0.49) | $7 (0.34 / 1.29; $19,831; 0.86) | −$0.2 (−0.07 / 0.67; $1,413; 0.24) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `EntryEndHour` 13 → 14, `MacdSmoothPeriod` 4 → 5, `SL` 3125 → 2500, bar period (minutes) 4 → 5; ES and MES: `EntryEndHour` 13 → 14, `MacdSmoothPeriod` 4 → 5, `SL` 625 → 500, bar period (minutes) 4 → 5.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `EntryEndHour` 13 → 14, `EntryStartHour` 3 → 4, `MacdSmoothPeriod` 4 → 5, `SL` 3125 → 2000, bar period (minutes) 4 → 5; ES and MES: `EntryEndHour` 13 → 14, `EntryStartHour` 3 → 4, `MacdSmoothPeriod` 4 → 5, `SL` 625 → 400, bar period (minutes) 4 → 5.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 600 sets per market.

First-grid choice: EntryEndHour=14, EntryStartHour=3, MacdSmoothPeriod=5, SL=2500, TP=100, BarMinutes=5 (NQ); EntryEndHour=14, EntryStartHour=3, MacdSmoothPeriod=5, SL=500, TP=20, BarMinutes=5 (ES).
Bars: [5, 34] -> [3, 4, 5, 34] (lower edge, beyond it).

- EntryEndHour: NQ [12, 13, 14], ES [12, 13, 14] (lower edge, beyond it)
- EntryStartHour: NQ [1, 2, 3], ES [1, 2, 3] (lower edge, beyond it)
- MacdSmoothPeriod: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)
- SL: NQ [2500, 3125, 3750], ES [500, 625, 750] (upper edge, beyond it)
- TP: NQ [100, 125, 150], ES [20, 25, 30] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>


### `Strategy64b`

*Version:* the author's release.

Strategy64b trades a Wednesday window using MACD crosses and bid comparisons from a fixed 30-minute NQ series. It sends market entries on the primary instrument and attaches a tick-based target and stop.

- **Entry rule:** On each primary bar close, an upward or downward cross of MACD.Default against MACD.Avg within one bar first saves the current NQ bid and current MACD.Default for that direction, each rounded with Convert.ToInt32. Every branch compares the current unrounded MACD and an adjusted bid equal to GetCurrentBid(1) plus Limitlong times the primary TickSize. On an up-cross, four independent conditions can submit a long. The first requires the adjusted bid above the saved down-cross bid and MACD below the saved down-cross MACD. The second requires the bid below the saved up-cross bid and MACD above the saved up-cross MACD. The third requires the bid at or above the saved up-cross bid and MACD below the saved up-cross MACD. The fourth requires the bid below the saved down-cross bid and MACD above the saved down-cross MACD. On a down-cross, both short branches require the adjusted bid above the saved up-cross bid. One requires MACD below the saved up-cross MACD, the other requires it above. All six branches also require the same time, weekday and signal-line filters. Each qualifying branch submits a market entry on the primary instrument.
- **Exits:** SetProfitTarget attaches a limit target at TP ticks and SetStopLoss a non-simulated stop at SL ticks. The source defaults are TP=1000 and SL=1000. StopTargetHandling=StopTargetHandling.PerEntryExecution. Opposite entries can reverse the managed position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. Reaching the end of the Wednesday entry window alone does not submit an exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The primary bar timestamp must fall on Wednesday strictly after 04:00:00 and strictly before 15:00:00 on the platform clock. The current NQ MACD.Avg must be strictly above MACDbottom and strictly below MACDtop. Defaults are MACDbottom=-20, MACDtop=20, Limitlong=-10 and Limitshort=10. The code returns unless BarsInProgress is zero, CurrentBars[0] is at least 1 and CurrentBars[1] is at least 3. Native settings include BarsRequiredToTrade=20 and EntriesPerDirection=1.
- **Size:** EnterLong and EnterShort pass Convert.ToInt32(DefaultQuantity) for the primary instrument. The release reports one contract per instrument.
- **Documented set-up:** The March 16, 2023 release, updated April 8, tested one micro contract per instrument from March 1, 2022 through March 1, 2023. Its table gives the 64b window as Wednesday 04:00–15:00 Eastern, equivalent to 03:00–14:00 Central. The table covers MCL, MGC, M2K, MES, MYM and MNQ with different primary minute periods. Its MNQ rows use 28, 29, 31, 34, 35, 44, 47, 48 and 51 minutes. The MES rows use 31, 41, 51, 54 and 57 minutes. The parameters are SL=500, TP=20, Limitlong=0, Limitshort=0, MACDtop=40 and MACDbottom=-40. The table's Period is the primary bar interval. The source fixes the added series at 30 minutes. On April 19 the author suggested trying Chicago and New York platform time if results differed. The comment gives no revised window or definitive platform time zone for the original runs.
- **Needs:** The archive adds NQ 06-23, 30-minute Last bars. The NinjaTrader MACD reads Closes[1] with fast, slow and smoothing periods of 12, 26 and 9. GetCurrentBid(1) reads the secondary instrument. The download includes NinjaTrader's MACD source. The strategy declares no tick series.
- **Limits:** Limitshort is a public setting, but every long and short branch uses Limitlong. All saved values start at 1, and PreviouscrossaboveMACDbid is never read. Snapshots are updated before any entry test, including outside the entry window. An up-cross branch that compares with the saved up-cross value can therefore compare the current unrounded observation with the value rounded on that same evaluation. The source specifies GetCurrentBid(1) but does not say which historical bid observations were available for the published runs.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:2-5`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:94-110`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:112-122`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/comments.md:37-39`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:134-140`, `data/ocr/73b19bd2c8912ba8cc6cc3082ea0805068a1ae36d622b1eef304c47ba35c9bd7.txt:3-5`, `data/ocr/ec54cbf332c451dd679cb33282b127971c0afc8f6857a73982021d8816a027f2.txt:1-3`, `data/ocr/ec54cbf332c451dd679cb33282b127971c0afc8f6857a73982021d8816a027f2.txt:11-30`, `strategies/strategy-64.md:41-43`, `strategies/strategy-64.md:48-54`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Strategies/Strategy64b.cs:28-36`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Strategies/Strategy64b.cs:41-83`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Strategies/Strategy64b.cs:87-117`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Strategies/Strategy64b.cs:120-143`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Strategies/Strategy64b.cs:146-170`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Strategies/Strategy64b.cs:172-196`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Strategies/Strategy64b.cs:200-235`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Indicators/@MACD.cs:27-58`, `downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Indicators/@MACD.cs:77-101`, `content/newsletter/2022-11-29-how-to-update-a-strategy-to-the-current/index.md:55-76`.

**Files.** [`Strategy64b.cs`](../../downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Strategies/Strategy64b.cs), [`@MACD.cs`](../../downloads/gdrive/strategy-64b__1WKNdQ5q0a3K3M6Jlx0_ThIxomSlNRW_d/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 227 | -$35,000 | -0.33 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 148 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 35-minute bars; `SL=500`, `TP=20`, `Limitlong=0`, `Limitshort=0`, `MACDtop=40`, `MACDbottom=-40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `CrossLookbackBars=1`, `EntryStartHour=4`, `EntryStartMinute=0`, `EntryStartSecond=0`, `EntryEndHour=15`, `EntryEndMinute=0`, `EntryEndSecond=0`.
- **To know before running it:** Documented on MNQ. Adds another instrument: NQ 12-26. Study set-up differs from the comparison set-up: the published Wednesday 04:00–15:00 Eastern window is 03:00–14:00 Central. Parity uses the source literals of 04:00–15:00 on the platform clock. Requires the fixed 30-minute NQ 12-26 signal series on every market. Orders go only to the primary instrument. Limitshort is displayed but the order tests use Limitlong on both sides.
- **State:** installed; the trade-list comparison with the author's class is queued.

### `Strategy60a`

*Version:* the author's release.

Strategy60a enters when a smoothed inverse Fisher transform of RSI crosses an extreme on the primary bars and the 30-minute NQ reading confirms the move. A Double Stochastics cross through 50 exits the corresponding side.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the class acts only on primary bar updates. It reads the latest available 30-minute transform at [0]. A reading strictly above 90 and a primary transform cross above 90 within one bar submit an EnterLong market order. A reading strictly below 10 and a primary transform cross below 10 within one bar submit an EnterShort market order. Each transform uses RSI_Period=4 and EMA_Period=4.
- **Exits:** After both entry tests on the same primary close, the class tests CrossBelow on primary DoubleStochastics(Close, 10) at 50 with a one-bar lookback and submits ExitLong at market. A separate CrossAbove test at 50 with the same lookback submits ExitShort at market. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session exit. The source has no price stop or profit target.
- **Filters and limits:** The update returns unless BarsInProgress is 0, the primary bar index is at least 1 and the added bar index is at least 0. BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. The entry code has no clock, weekday or position test.
- **Size:** Both entries and both signal exits pass Convert.ToInt32(DefaultQuantity). The release reports one contract on each instrument. There is no strategy-specific quantity setting.
- **Documented set-up:** The March 2023 publication describes a Strategy 44 portfolio. The author tested one contract per instrument from March 1, 2022 to March 1, 2023. Its A variation trades Tuesdays from 4 a.m. to 3 p.m. Eastern (3 a.m. to 2 p.m. Central). The parameters table lists minute periods 37, 46 and 57 for MNQ, 57 for MES and M2K, and 35, 49 and 57 for MYM, with SL=500, TP=20, Limitlong=0, Limitshort=0, MACDtop=40 and MACDbottom=-40 for that portfolio. The distributed Strategy60a has no corresponding time, weekday, stop, target or MACD settings. Its secondary series is fixed at 30 minutes. The later NQ deployment omits its primary period and session window.
- **Needs:** The class uses the bundled SmoothedRsiInverseFisherTransform on the added close series and the primary close series, plus NinjaTrader DoubleStochastics with Period=10 on the primary bars. Double Stochastics uses the current close and the rolling high and low. Each transform takes RSI length first and EMA length second. It computes RSI on a weighted blend of nested WMAs, centers the RSI, combines two successive EMAs and applies the inverse Fisher transform. The download adds 30-minute Last data for NQ 03-23. OrderFillResolution=OrderFillResolution.Standard. No tick series is requested.
- **Limits:** The code implements a two-series oscillator system. Reproducing the article’s MACD, bracket and Tuesday rules would require different strategy code. The archived NQ deployment identifies neither its implementation nor its primary bar period. The 57-minute micro portfolio rows therefore cannot establish the primary NQ period for this class. The separate Strategy60 has published 23-minute NQ and 13-minute ES runs and uses Double Stochastics exit levels 90 and 10. Strategy60a uses 50 in both directions.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-64.md:7-15`, `strategies/strategy-64.md:29-40`, `strategies/strategy-64.md:48-54`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:207-207`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:2-5`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:94-106`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:108-120`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:134-136`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Strategies/Strategy60a.cs:25-34`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Strategies/Strategy60a.cs:35-69`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Strategies/Strategy60a.cs:72-107`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/SmoothedRsiInverseFisherTransform.cs:52-54`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/SmoothedRsiInverseFisherTransform.cs:132-144`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/SmoothedRsiInverseFisherTransform.cs:70-96`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/SmoothedRsiInverseFisherTransform.cs:169-176`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:91-94`, `downloads/gdrive/copy-of-strategy-60__1gpwEPB3oOoI1vDf__PFgZZEFQVHZ6eh-/src/Strategies/Strategy60.cs:95-105`, `data/ocr/73b19bd2c8912ba8cc6cc3082ea0805068a1ae36d622b1eef304c47ba35c9bd7.txt:1-5`, `data/ocr/ec54cbf332c451dd679cb33282b127971c0afc8f6857a73982021d8816a027f2.txt:1-9`, `content/strategy-descriptions/2023-03-16-automated-trading-strategy-64/index.md:69-77`, `content/strategy-descriptions/2023-01-15-automated-trading-strategy-60/index.md:145-169`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@DoubleStochastics.cs:48-55`, `downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@DoubleStochastics.cs:63-94`.

**Files.** [`Strategy60a.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Strategies/Strategy60a.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@EMA.cs), [`@MAX.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@MIN.cs), [`@RSI.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@RSI.cs), [`@SMA.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@SMA.cs), [`@WMA.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/@WMA.cs), [`SmoothedRsiInverseFisherTransform.cs`](../../downloads/gdrive/strategy-64a__1z15_ohV9_yjm601NFM8nuaHPmwqFGLzt/src/Indicators/SmoothedRsiInverseFisherTransform.cs). Calls the author's indicator `SmoothedRsiInverseFisherTransform`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| EMD | Minute 14 | 2019-01-01 to 2026-11-13 | 5,340 | -$31,710 | -0.14 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 57-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RsiPeriod=4`, `EmaPeriod=4`, `DoubleStochasticsPeriod=10`, `LongEntryLevel=90`, `ShortEntryLevel=10`, `EntryCrossLookback=1`, `ExitLevel=50`, `ExitCrossLookback=1`.
- **To know before running it:** Documented on MNQ. Adds another instrument: NQ 12-26. Uses the author's indicator SmoothedRsiInverseFisherTransform. The later NQ deployment gives no primary period, session or implementation. Strategy 64 A release window and MACD/bracket settings cannot be expressed by the distributed Strategy60a code.
- **State:** installed; the trade-list comparison with the author's class is queued.
