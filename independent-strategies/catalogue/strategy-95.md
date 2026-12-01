# Strategy 95: the author's open-source classes

Written 2026-12-01 03:07 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-95.md`](../../strategies/strategy-95.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 95 | NQ | Incubator | live | 49 | 27 | 59.3 | 1.26 | $19,330 | $394 | -$32,555 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 32). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy95`

*Version:* the author's release.

Strategy95 uses MACD crosses to select a position and the current MACD histogram to decide how to act on the cross. Below the threshold it can reverse the signal, reduce the order size, or sit out while retaining the position.

- **Entry rule:** Calculate=Calculate.OnBarClose. Starting at zero-based bar index 26, the strategy reads the current MACD(12, 26, 9) line and its signal line, subtracts the latter from the former and tests for crosses with CrossAbove and CrossBelow over one bar. When that difference is at or above RegimeThreshold, an upward cross selects long and a downward cross selects short. Strictly below the threshold, UnfavorableAction=0 sends long on a downward cross and short on an upward cross. Action 1 uses the ordinary cross directions with reduced quantity, and action 2 submits no orders. If the selected side differs from the current position, the strategy submits a managed market entry on the bar-close update, after first sending a market exit when holding the opposite side.
- **Exits:** A qualifying opposite-side signal submits ExitShort before EnterLong or ExitLong before EnterShort. A regime change on its own sends no exit, and sit-out mode leaves an open position alone. There is no price stop, target or strategy-defined timed exit. The class sets ExitOnSessionCloseSeconds=30. Whether the native session-close exit runs depends on the inherited IsExitOnSessionCloseStrategy setting.
- **Filters and limits:** The strategy skips updates while CurrentBar < 26. Its defaults are RegimeThreshold=0.0 and UnfavorableAction=0. The histogram comparison uses the current signed difference, including equality as favorable. EntriesPerDirection=1 and the same-side checks prevent another entry into the held side. There is no custom clock, weekday or P&L filter.
- **Size:** Quantity=1 supplies each ordinary or flipped entry. With action 1 and ReducedPositionSize=0.5, the strategy rounds Quantity times ReducedPositionSize with Math.Round, converts to an integer and takes the larger of that value and one. At the default quantity the reduced order is still one contract.
- **Documented set-up:** The March 27, 2025 post, updated April 12, describes testing 1–90 minute bars. Its two NQ 06-25 rows at 36 minutes use RegimeThreshold values of 4 and 5. The three-minute ES 06-25 row uses a threshold of 3. All three rows use action 2 (sit out), a reduced-size fraction of 0.1 and one contract. The release does not state a session window. The September 2026 NQ deployment page gives the market and inception date. The source does not say which bars, session window or parameters that deployment used.
- **Needs:** The archive includes the NinjaTrader MACD indicator. It computes the difference between fast and slow exponential averages and smooths that difference for the signal line. Strategy95 uses only the primary bar series and evaluates it on bar close. It adds no secondary series and does not request intrabar ticks.
- **Limits:** The release describes offline cluster analysis. The running class identifies the regime solely from the MACD histogram. With the published positive threshold and sit-out mode, a fresh downward cross has a negative histogram and therefore cannot trigger the ordinary long exit or short entry on that bar.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-95.md:18-31`, `content/strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md:2-5`, `content/strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md:64-68`, `content/strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md:143-150`, `content/strategy-descriptions/2025-03-27-automated-trading-strategy-95-hunting/index.md:177-200`, `data/ocr/e4a1951c3722695e28b11caad29c47a8cd57ff66d3b1f92d5aeca2eee454094b.txt:7-7`, `data/ocr/e4a1951c3722695e28b11caad29c47a8cd57ff66d3b1f92d5aeca2eee454094b.txt:13-16`, `forwardtest/strategy/strategy-95.md:6-14`, `forwardtest/strategy/strategy-95.md:20-22`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:13-37`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:39-60`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:62-92`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:93-110`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs:111-136`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Indicators/@MACD.cs:27-36`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Indicators/@MACD.cs:45-73`, `downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Indicators/@MACD.cs:77-101`.

**Files.** [`Strategy95.cs`](../../downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Strategies/Strategy95.cs), [`@MACD.cs`](../../downloads/gdrive/strategy95__1jH2XpwaLSwAg9dFkWT4YJqKPFF_ey4Bw/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 36 | 2019-01-01 to 2026-11-13 | 1,999 | $178,890 | 0.32 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 36-minute bars; `RegimeThreshold=4`, `UnfavorableAction=2`, `ReducedPositionSize=0.1`, `Quantity=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `WarmupBars=26`, `CrossLookbackBars=1`.
- **To know before running it:** Sizes itself: reduced mode rounds Quantity times ReducedPositionSize and floors the result at one contract. Pinning Quantity to 1 keeps every entry at one.
- **Comparison with the author's class:** 287 identical trades on NQ, 36-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 1.18 against 0.29 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 1.16 against 0.26). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy95Optimized.cs`](../optimized-originals/Strategy95Optimized.cs), labeled `Strategy95Optimized`; its defaults are the settings for NQ and MNQ on 36-minute bars. ES and MES: 36-minute bars, and set `RegimeThreshold=1.4`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `RegimeThreshold` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (219 trades), ES (281 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MacdFastPeriod` 12 → 8, `MacdSignalPeriod` 9 → 13, `MacdSlowPeriod` 26 → 17, `RegimeThreshold` 4 → 7.
- **Changed from the reference set-up, ES and MES:** `MacdFastPeriod` 12 → 8, `MacdSignalPeriod` 9 → 13, `MacdSlowPeriod` 26 → 17, `RegimeThreshold` 4 → 1.4.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 286 | $48 | 0.37 | 0.52 | 1.23 | $51,845 |
| Optimized (delivered) | NQ | 219 | $101 | 0.95 | 1.44 | 1.73 | $58,260 |
| Reference set-up | MNQ | 288 | $5 | 0.39 | 0.55 | 1.23 | $4,501 |
| Optimized (delivered) | MNQ | 221 | $10 | 0.96 | 1.44 | 1.71 | $5,860 |
| Reference set-up | ES | 2 | −$1 | −0.25 | 0.00 | 0.27 | $1,705 |
| Optimized (delivered) | ES | 281 | $32 | 0.55 | 1.27 | 1.32 | $26,621 |
| Reference set-up | MES | not run | | | | | |
| Optimized (delivered) | MES | 220 | $7 | 0.83 | 1.25 | 1.54 | $1,301 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $48 → $101 (Sharpe 0.37 → 0.95, since 2024 0.52 → 1.44); MNQ $5 → $10 (Sharpe 0.39 → 0.96, since 2024 0.55 → 1.44); ES −$1 → $32 (Sharpe −0.25 → 0.55, since 2024 0.00 → 1.27).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $101 → $98; MNQ $10 → $10; ES $32 → $28; MES $7 → $6.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 71%; MNQ 77%; ES 143%; MES 108%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $25,035, 2021 $12,590, 2022 −$13,350, 2023 $14,840, 2024 $49,570, 2025 $15,775, 2026 $101,235; ES 2019 $3,356, 2020 −$10,661, 2021 $11,878, 2022 −$2,155, 2023 $2,190, 2024 $12,802, 2025 $19,456, 2026 $28,476.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $4,706,241, $1,270 a day); two thirds up to 101 ($33,775,084, $6,755 a day); the net result a day still grows at 150 contracts, the largest size searched ($50,097,102, $8,786 a day); participation limit: not met even by one contract (36.1% of the entries and 51.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 19 contracts (capital about $654,083, $178 a day); two thirds up to 150 or more (the largest size searched) ($5,144,211, $1,038 a day); the net result a day still grows at 150 contracts, the largest size searched ($5,144,211, $1,038 a day); participation limit: not met even by one contract (13.6% of the entries and 43.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 10 contracts (capital about $1,867,987, $289 a day); two thirds up to 69 ($12,860,586, $1,475 a day); the net result a day still grows at 150 contracts, the largest size searched ($27,923,424, $2,339 a day); participation limit: up to 1 contract (9.3% of the entries and 0.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 12 contracts (capital about $298,758, $71 a day); two thirds up to 92 ($2,282,708, $399 a day); the net result a day still grows at 150 contracts, the largest size searched ($3,717,463, $548 a day); participation limit: not met even by one contract (15.9% of the entries and 11.4% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 7.8% late there; 95% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 8 ($758 a day, Sharpe 0.92), two thirds up to 8 ($758 a day, Sharpe 0.92); ES: at least nine tenths of the executed exits on time up to 3 contracts (the largest size of the tested ladder that still does; 0.0% late there; 99% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 3 ($98 a day, Sharpe 0.55), two thirds up to 3 ($98 a day, Sharpe 0.55).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 1.18 against 0.29 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.16 and 0.26): on NQ 1.07 over the whole history and 1.56 for 2024-26 (reference set-up: 0.53 and 0.72), on ES 0.63 and 1.36 (−0.21 and 0.00), on MNQ 1.08 and 1.55 (0.54 and 0.73), on MES 0.80 and 1.38 (0.00 and 0.00). **The reference set-up stops trading in the back-test; the delivered version does not:** the reference set-up enters its last trade on ES on 2020-03-13; the delivered version enters its last trade on NQ on 2026-11-12 and on ES on 2026-11-10 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.16 on NQ and 0.31 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.15 and 0.95 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1b` scores 0.89 on the final comparison (delivered: 1.18). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets nothing on NQ (strict size zero) and $48 a day on ES with 1 contract; the delivered settings net nothing on NQ (strict size zero) and $32 a day on ES with 1 contract. Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Where candidate `s1`'s settings sit in the two grids: In the first grid `MacdFastPeriod` 8 was the smallest value tested. The second grid tested 4, 6 and 8 and its choice has 8 again. In the first grid `MacdSignalPeriod` 13 was the largest value tested. The second grid tested 13, 16 and 19 and its choice has 13 again. In the first grid `MacdSlowPeriod` 17 was the smallest value tested. The second grid tested 9, 13 and 17 and its choice has 17 again. No setting of it is on the same edge of both grids.
- Candidate `s1` (delivered) scored 1.18. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` (the capacity alternative) scored 0.89. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the first grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.05 (the study's final choice, `s1`, on the same days 1.15, the reference set-up 0.57); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.16 (the study's final choice, `s1`, on the same days 1.15, the reference set-up 0.57); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.29 (the study's final choice, `s1`, on the same days 0.95, the reference set-up 0.00); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.31 (the study's final choice, `s1`, on the same days 0.95, the reference set-up 0.00). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.51 (the study's final choice, `s1`, on the same days 1.15, the reference set-up 0.57); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.65 (the study's final choice, `s1`, on the same days 1.15, the reference set-up 0.57); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.45 (the study's final choice, `s1`, on the same days 0.95, the reference set-up 0.00); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.41 (the study's final choice, `s1`, on the same days 0.95, the reference set-up 0.00). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.29) | $48 (0.37 / 0.52; $51,845; 0.62) | $5 (0.39 / 0.55; $4,501; 0.64) | −$1 (−0.25 / 0.00; $1,705; −0.11) | n/a |
| `s1` (1.18), delivered | $101 (0.95 / 1.44; $58,260; 1.31) | $10 (0.96 / 1.44; $5,860; 1.32) | $32 (0.55 / 1.27; $26,621; 1.00) | $7 (0.83 / 1.25; $1,301; 1.09) |
| `s1b` (0.89) | $140 (0.92 / 1.27; $61,725; 1.23) | $15 (0.96 / 1.27; $6,205; 1.25) | $48 (0.53 / 0.67; $39,028; 0.62) | $3 (0.33 / 0.63; $3,907; 0.47) |


**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1458 sets per market.

First-grid choice: CrossLookbackBars=1, MacdFastPeriod=8, MacdSignalPeriod=13, MacdSlowPeriod=17, RegimeThreshold=7, BarMinutes=36 (NQ); CrossLookbackBars=1.0, MacdFastPeriod=8.0, MacdSignalPeriod=13.0, MacdSlowPeriod=17.0, RegimeThreshold=1.4, BarMinutes=36.0 (ES).
Bars: [22, 36, 50] -> [22, 29, 36, 43, 50] (refined: half-gaps (neighbours and midpoints)).

- CrossLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- MacdFastPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- MacdSignalPeriod: NQ [13, 16, 19], ES [13, 16, 19] (upper edge, beyond it)
- MacdSlowPeriod: NQ [9, 13, 17], ES [9, 13, 17] (lower edge, beyond it)
- RegimeThreshold: NQ [6.5, 7.0, 7.5], ES [1.3, 1.4, 1.5] (refined: half-gaps)

Sets per market per bar period: 81; per market: 405.

</details>

**Capacity alternative** (candidate `s1b`, score 0.89; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `CrossLookbackBars` 1 → 2, `MacdSignalPeriod` 13 → 5, `RegimeThreshold` 7 → 8.
- **To get it from the delivered settings, ES and MES (after the ES settings of the class file's header are entered):** `CrossLookbackBars` 1 → 2, `MacdSignalPeriod` 13 → 5, `RegimeThreshold` 1.4 → 1.6.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 219 | $101 | 0.95 | 1.44 | 1.73 | $58,260 |
| Capacity alternative | NQ | 494 | $140 | 0.92 | 1.27 | 1.46 | $61,725 |
| Delivered | MNQ | 221 | $10 | 0.96 | 1.44 | 1.71 | $5,860 |
| Capacity alternative | MNQ | 495 | $15 | 0.96 | 1.27 | 1.47 | $6,205 |
| Delivered | ES | 281 | $32 | 0.55 | 1.27 | 1.32 | $26,621 |
| Capacity alternative | ES | 540 | $48 | 0.53 | 0.67 | 1.24 | $39,028 |
| Delivered | MES | 220 | $7 | 0.83 | 1.25 | 1.54 | $1,301 |
| Capacity alternative | MES | 411 | $3 | 0.33 | 0.63 | 1.13 | $3,907 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 8 contracts (capital about $3,855,021, $1,009 a day); two thirds up to 50 ($24,015,405, $4,656 a day); the net result a day still grows at 150 contracts, the largest size searched ($71,859,948, $7,928 a day); participation limit: not met even by one contract (31.2% of the entries and 54.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 11 contracts (capital about $543,342, $148 a day); two thirds up to 78 ($3,843,201, $772 a day); the net result a day still grows at 150 contracts, the largest size searched ($7,383,715, $1,158 a day); participation limit: not met even by one contract (14.9% of the entries and 42.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $2,002,517, $301 a day); two thirds up to 45 ($12,871,690, $1,430 a day); most net result a day at 146 contracts ($41,779,295, $2,458 a day); participation limit: up to 1 contract (10.0% of the entries and 0.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $64,653, $6 a day); two thirds up to 11 ($355,713, $25 a day); most net result a day at 31 contracts ($1,003,030, $39 a day); participation limit: not met even by one contract (14.4% of the entries and 8.0% of those exits exceed it at one contract).
- Of the capacity alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `MacdFastPeriod` 8 (the smallest value tested); `MacdSignalPeriod` 5 (the smallest value tested); `MacdSlowPeriod` 17 (the smallest value tested); `RegimeThreshold` 8 (the largest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.05 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.15, the reference set-up 0.57); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.16 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.15, the reference set-up 0.57); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.29 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.95, the reference set-up 0.00); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.31 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.95, the reference set-up 0.00). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 6, 13. The reviewer on the weight of the evidence (figures as they were on that day): The 1,458/405 grids selected the same barred recipe, with neighborhood scores 0.81/0.83. First-grid walk-forward was 0.16/0.31. The delivered NQ reference had one losing year and its best 5% supplied 211% of net. Doubled costs leave $44/day NQ and −$0.64 ES. Two ES trades and an empty MES history give little evidence for the delivered S&P settings.
