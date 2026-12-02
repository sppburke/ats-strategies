# Strategy 252: the author's open-source classes

Written 2026-12-01 20:34 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-252.md`](../../strategies/strategy-252.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy252`

*Version:* the author's release.

Strategy 252 follows the weekday NQ price move between two morning closes and exits a few minutes later. Its release-time hypothesis uses the same clock each weekday without consulting an economic calendar.

- **Entry rule:** Calculate=Calculate.OnBarClose. For each clock event, the Eastern time of Time[0] must be at or after the threshold, and Time[1] must have a different Eastern date or an Eastern time strictly before the threshold. Crossing AnchorTime=83000 captures Close[0] and its Eastern date. While flat, the first crossing of SignalTime=83600 requires a non-NaN anchor from the same date and no prior entry submission that date. The move is Close[0] minus the stored anchor. Absolute moves below MinMovePoints=0.25 are skipped, so equality qualifies. Mode=ClockMode.Follow multiplies the sign of the move by +1. Fade multiplies it by −1. A positive result submits an EnterLong market order named Clock. Otherwise it submits EnterShort with the same name. It records the traded date before submitting.
- **Exits:** While holding it checks Crossed(ExitTime), a mismatch between the current Eastern date and the stored anchor date, or an Eastern close time strictly greater than ExitTime=84100. Any one of these sends a ClockExit market exit for the held side, with an empty entry-signal filter. The position branch then returns. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the native session-close exit. The class submits no stop or target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBar must be at least BarsRequiredToTrade=2. The crossing helper also requires CurrentBar >= 1. Saturday, Sunday and a latched daily halt block entries. At the first bar of each session the code clears the halt and counters and snapshots cumulative realized strategy profit. A change from that snapshot at or below minus DailyLossLimit=1000 latches the halt until the next session reset. The halt gates new entries and leaves the clock exit active.
- **Size:** DefaultQuantity=1, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Both entry calls omit an explicit quantity. Each entry requires a flat position and records one submission for the Eastern date.
- **Documented set-up:** On November 11, 2026 the author specified one NQ contract on one-minute bars, CME US Index Futures ETH, with the strategy inputs at defaults. AnchorTime=83000, SignalTime=83600 and ExitTime=84100 select 08:30, 08:36 and 08:41 Eastern, or 07:30, 07:36 and 07:41 Central. Mode=ClockMode.Follow, MinMovePoints=0.25 and DailyLossLimit=1000 complete the setup.
- **Needs:** The rule uses closes and timestamps from the primary series, NinjaTrader position and realized strategy performance, and the Windows Eastern Standard Time zone. It adds no series, indicators, news feed or tick-data requirement. The scaffold writes trades.csv and sessions.csv under the strategy's Documents/ATS folder.
- **Limits:** The clock uses the first close reaching or crossing each threshold. Bar spacing and gaps can shift the submission time. If several thresholds first cross on one bar, the anchor is updated before the entry and exit checks. If MinMovePoints is set to zero, a zero move passes the filter and the nonpositive direction branch submits a short. A failed Eastern zone lookup uses local time, and a failed conversion returns the input timestamp.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-252.md:18-32`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:2-6`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:121-125`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:129-143`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:157-170`, `forwardtest/book.csv:182`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:16-38`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:40-75`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:76-98`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:101-124`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:127-146`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs:148-167`.

**Files.** [`Strategy252.cs`](../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy252.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 2,019 | -$22,500 | -0.59 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `AnchorTime=83000`, `SignalTime=83600`, `ExitTime=84100`, `Mode=Follow`, `MinMovePoints=0.25`, `DailyLossLimit=1000`.
- **To know before running it:** IsInstantiatedOnEachOptimizationIteration=false. Optimizer iterations append trades.csv and sessions.csv under the same Documents/ATS/&lt;Name> folder, so the CSV files can contain rows from multiple iterations.
- **Comparison with the author's class:** 2,019 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score -0.33 against -2.82 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -0.10 against -2.53). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy252Optimized.cs`](../optimized-originals/Strategy252Optimized.cs), labeled `Strategy252Optimized`; its defaults are the settings for NQ and MNQ on 1-minute bars. ES and MES: 1-minute bars, and set `MinMovePoints=1`. **On the micros the settings in account currency are one tenth:** MNQ `DailyLossLimit=100`; MES `DailyLossLimit=100` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MinMovePoints` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (925 trades), ES (1058 trades).
- **First search:** 2 of its 4 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 192 of the 192 parameter sets of the 2 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `MinMovePoints` 0.25 → 5, `AnchorTime` 83000 → 83200, `ExitTime` 84100 → 85100, `SignalTime` 83600 → 83400.
- **Changed from the reference set-up, ES and MES:** `MinMovePoints` 0.25 → 1, `AnchorTime` 83000 → 83200, `ExitTime` 84100 → 85100, `SignalTime` 83600 → 83400.
- **On the micros** these settings are in account currency and are divided by ten: `DailyLossLimit`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,998 | −$35 | −1.88 | −1.37 | 0.68 | $75,800 |
| Optimized (delivered) | NQ | 923 | −$1 | −0.05 | 0.46 | 0.99 | $28,005 |
| Reference set-up | MNQ | 1,905 | −$4 | −2.29 | −1.66 | 0.63 | $8,914 |
| Optimized (delivered) | MNQ | 926 | −$1 | −0.25 | 0.12 | 0.94 | $3,028 |
| Reference set-up | ES | 1,916 | −$30 | −2.71 | −2.16 | 0.57 | $62,038 |
| Optimized (delivered) | ES | 1,050 | −$9 | −0.55 | −0.08 | 0.87 | $25,325 |
| Reference set-up | MES | 1,216 | −$4 | −3.31 | −3.37 | 0.51 | $5,481 |
| Optimized (delivered) | MES | 750 | −$2 | −1.12 | −0.63 | 0.77 | $3,022 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$35 → −$1 (Sharpe −1.88 → −0.05, since 2024 −1.37 → 0.46); MNQ −$4 → −$1 (Sharpe −2.29 → −0.25, since 2024 −1.66 → 0.12); ES −$30 → −$9 (Sharpe −2.71 → −0.55, since 2024 −2.16 → −0.08); MES −$4 → −$2 (Sharpe −3.31 → −1.12, since 2024 −3.37 → −0.63).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$1 → −$17; MNQ −$1 → −$3; ES −$9 → −$24; MES −$2 → −$5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $1,800, 2020 $165, 2021 −$1,330, 2022 −$14,535, 2023 −$555, 2024 $3,085, 2025 $5,445, 2026 $3,355; ES 2019 −$98, 2020 −$3,105, 2021 −$4,835, 2022 −$7,045, 2023 −$2,070, 2024 −$1,283, 2025 −$1,615, 2026 $1,837.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (4.7% of the entries and 9.1% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (4.5% of the entries and 5.9% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 3 contracts (0.7% of the entries and 0.6% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (1.6% of the entries and 1.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 30 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.3% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to none, two thirds up to none; ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −0.33 against −2.82 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.10 and −2.53): on NQ −0.02 over the whole history and 0.43 for 2024-26 (reference set-up: −2.60 and −1.55), on ES −0.62 and −0.19 (−3.49 and −2.50), on MNQ −0.22 and 0.10 (−2.99 and −1.90), on MES −1.28 and −0.83 (−3.70 and −3.87). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$2,570 on NQ and −$18,213 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.25 on NQ and −0.79 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.18 and −0.70 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.90. In 90% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `ExitTime` 85100 (the largest value tested); `BarMinutes` 1 (the smallest value tested).
- Candidate `s1` scored −0.53. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.84. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored −0.33. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.25 (the study's final choice, `s2`, on the same days −0.18, the reference set-up −2.07); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.25 (the study's final choice, `s2`, on the same days −0.18, the reference set-up −2.07); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.79 (the study's final choice, `s2`, on the same days −0.70, the reference set-up −3.16); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.79 (the study's final choice, `s2`, on the same days −0.70, the reference set-up −3.16). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-2.82) | −$35 (−1.88 / −1.37; $75,800; −2.07) | −$4 (−2.29 / −1.66; $8,914; −2.45) | −$30 (−2.71 / −2.16; $62,038; −2.99) | −$4 (−3.31 / −3.37; $5,481; −3.78) |
| `s1` (-0.53) | −$7 (−0.28 / 0.35; $35,400; −0.06) | −$1 (−0.44 / 0.06; $3,743; −0.30) | −$11 (−0.72 / −0.21; $26,875; −0.62) | −$2 (−1.17 / −0.78; $3,011; −1.16) |
| `s1b` (-0.84) | −$17 (−0.62 / −0.13; $40,590; −0.36) | −$2 (−0.90 / −0.51; $5,358; −0.66) | −$16 (−1.00 / −0.44; $34,378; −0.87) | −$3 (−1.50 / −1.32; $3,509; −1.48) |
| `s2` (-0.33), delivered | −$1 (−0.05 / 0.46; $28,005; 0.21) | −$1 (−0.25 / 0.12; $3,028; −0.06) | −$9 (−0.55 / −0.08; $25,325; −0.41) | −$2 (−1.12 / −0.63; $3,022; −1.05) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `ExitTime` 85100 → 84700, bar period (minutes) 1 → 2 (on every market).
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `AnchorTime` 83200 → 83000, `ExitTime` 85100 → 84700 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 192 sets per market.

First-grid choice: AnchorTime=83200.0, ExitTime=84700.0, MinMovePoints=5.0, SignalTime=83400.0, BarMinutes=2.0 (NQ); AnchorTime=83200.0, ExitTime=84700.0, MinMovePoints=1.0, SignalTime=83400.0, BarMinutes=2.0 (ES).
Bars: [1, 2] -> [1, 2, 3, 4] (upper edge, beyond it).

- AnchorTime: NQ [83200, 83400, 83600], ES [83200, 83400, 83600] (upper edge, beyond it, by the list's step)
- ExitTime: NQ [84700, 84900, 85100], ES [84700, 84900, 85100] (upper edge, beyond it, by the list's step)
- MinMovePoints: NQ [5.0], ES [1.0] (upper edge is an 'off' value: kept)
- SignalTime: NQ [83000, 83200, 83400], ES [83000, 83200, 83400] (lower edge, beyond it, by the list's step)

Sets per market per bar period: 27; per market: 108.

</details>

- **Independent review** ([b10](../optimized-originals/reviews/b10.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 7, 9, 10; corrected or answered since: 2, 7, 9, 10. The reviewer on the weight of the evidence (figures as they were on that day): Across 192 sets, neighborhood −0.68, walk-forward −0.44/−1.21, overfitting 0/252. All four markets lost money, with only one profitable ES year. Doubled costs leave −$23/−$27. The study includes the publicized CPI example in selection and provides no post-selection test of its later exit.
