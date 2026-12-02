# Strategy 251: the author's open-source classes

Written 2026-12-01 20:34 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-251.md`](../../strategies/strategy-251.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 251 | NQ | Core | live | 46 | 93 | 66.7 | 0.86 | -$6,455 | -$140 | -$18,585 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 182). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy251`

*Version:* the author's release.

Strategy 251 measures the change in the NQ close over six minutes starting at 13:30 Eastern and trades against a move of at least a quarter point by default. It can enter once per Eastern weekday and schedules a market exit five minutes after the signal.

- **Entry rule:** With Calculate=Calculate.OnBarClose, each threshold is crossed when the current Eastern bar-close time is at or above it and the previous close was earlier or on another date. Save Close[0] at the anchor crossing. At the signal crossing, while flat and with a valid same-date anchor, subtract the anchor close from Close[0]. Skip a move strictly below MinMovePoints=0.25 in absolute value. With Mode=ClockMode.Fade, sell short on a positive move and buy on a negative move. Follow reverses those directions. The market entry is named Clock, and the date is marked traded at submission.
- **Exits:** For an open long or short, submit the corresponding ClockExit market order when the current close crosses ExitTime, its Eastern time is strictly later than ExitTime, or its Eastern date differs from the anchor date. Native session flattening is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. There is no price stop or target.
- **Filters and limits:** Process only the primary series once CurrentBar is at least BarsRequiredToTrade=2, and skip entries on Eastern Saturdays, Sundays and dates already marked traded. The first bar of a session clears the loss halt and records cumulative realized strategy profit. A subsequent change from that baseline at or below minus DailyLossLimit=1000 latches the halt for the session and blocks new entries. The halt does not itself submit an exit.
- **Size:** DefaultQuantity=1 and EntriesPerDirection=1. Both market entry methods omit an explicit quantity and are called only while flat.
- **Documented set-up:** The November 11, 2026 release specifies one NQ contract on one-minute bars, CME US Index Futures ETH and default inputs. The source specifies AnchorTime=133000, SignalTime=133600 and ExitTime=134100 in Eastern time, corresponding to 12:30, 12:36 and 12:41 Central. Other inputs are Mode=ClockMode.Fade, MinMovePoints=0.25 and DailyLossLimit=1000.
- **Needs:** The class uses primary-series times and closes, configured platform and Eastern time zones, and native strategy performance and position data. It calls no indicators, adds no data series and contains no tick-specific data request. It writes trade and session CSVs under Documents/ATS/Strategy251.
- **Limits:** When a bar spans a clock threshold, the strategy uses the first qualifying bar close. If the Eastern time zone lookup fails it selects the local zone, and a failed timestamp conversion returns the input time. Setting MinMovePoints to zero allows an unchanged close at the signal to reach the short branch in either mode. The post discusses reversal rates by move size, but the source implements only a lower size bound.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-251.md:16-30`, `strategies/strategy-251.md:34-40`, `forwardtest/book.csv:182-182`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:121-133`, `content/strategy-descriptions/2026-11-11-the-thorp-shuffle-hunting-the-order/index.md:153-170`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:16-51`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:53-85`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:86-98`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:101-145`, `downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs:148-166`.

**Files.** [`Strategy251.cs`](../../downloads/gdrive/strategies-251-252-253__1GA6KaO5jjuoiNgIEXS8hXkpHqnirC-Xe/src/Strategies/Strategy251.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 1,940 | -$24,865 | -0.61 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `AnchorTime=133000`, `SignalTime=133600`, `ExitTime=134100`, `Mode=Fade`, `MinMovePoints=0.25`, `DailyLossLimit=1000`.
- **To know before running it:** Clock settings use Eastern HHmmss. The strategy converts platform timestamps internally. The documented trading-hours template is CME US Index Futures ETH. Optimizer instances of the same class append to the same trades.csv and sessions.csv files under Documents/ATS/Strategy251Optimized. The files do not identify the parameter set.
- **Comparison with the author's class:** 1,940 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score -0.56 against -2.27 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -0.38 against -1.86). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy251Optimized.cs`](../optimized-originals/Strategy251Optimized.cs), labeled `Strategy251Optimized`; its defaults are the settings for NQ and MNQ on 1-minute bars. ES and MES: 1-minute bars, and set `MinMovePoints=1.75`. **On the micros the settings in account currency are one tenth:** MNQ `DailyLossLimit=100`; MES `DailyLossLimit=100` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MinMovePoints` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (570 trades), ES (604 trades).
- **First search:** 2 of its 4 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 192 of the 192 parameter sets of the 2 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `AnchorTime` 133000 → 133200, `ExitTime` 134100 → 134500, `MinMovePoints` 0.25 → 7.75, `SignalTime` 133600 → 133400.
- **Changed from the reference set-up, ES and MES:** `AnchorTime` 133000 → 133200, `ExitTime` 134100 → 134500, `MinMovePoints` 0.25 → 1.75, `SignalTime` 133600 → 133400.
- **On the micros** these settings are in account currency and are divided by ten: `DailyLossLimit`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,920 | −$17 | −0.86 | −0.94 | 0.83 | $45,120 |
| Optimized (delivered) | NQ | 569 | −$4 | −0.22 | −0.24 | 0.93 | $25,315 |
| Reference set-up | MNQ | 1,841 | −$3 | −1.37 | −1.37 | 0.75 | $6,177 |
| Optimized (delivered) | MNQ | 575 | −$1 | −0.30 | −0.26 | 0.90 | $2,616 |
| Reference set-up | ES | 1,850 | −$21 | −1.75 | −1.49 | 0.67 | $44,466 |
| Optimized (delivered) | ES | 600 | −$7 | −0.51 | −0.19 | 0.83 | $18,481 |
| Reference set-up | MES | 1,169 | −$4 | −2.55 | −2.36 | 0.57 | $4,725 |
| Optimized (delivered) | MES | 486 | −$2 | −1.06 | −0.96 | 0.72 | $2,304 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$17 → −$4 (Sharpe −0.86 → −0.22, since 2024 −0.94 → −0.24); MNQ −$3 → −$1 (Sharpe −1.37 → −0.30, since 2024 −1.37 → −0.26); ES −$21 → −$7 (Sharpe −1.75 → −0.51, since 2024 −1.49 → −0.19); MES −$4 → −$2 (Sharpe −2.55 → −1.06, since 2024 −2.36 → −0.96).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$4 → −$9; MNQ −$1 → −$1; ES −$7 → −$13; MES −$2 → −$3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$1,420, 2020 $2,240, 2021 $2,220, 2022 −$3,280, 2023 −$3,885, 2024 −$5,870, 2025 −$5,200, 2026 $6,205; ES 2019 −$1,006, 2020 −$4,875, 2021 $1,146, 2022 −$1,915, 2023 −$4,927, 2024 −$3,796, 2025 −$743, 2026 $2,127.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 2 contracts (0.5% of the entries and 0.7% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 2 contracts (2.6% of the entries and 2.6% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 10 contracts (0.0% of the entries and 0.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 5 contracts (0.2% of the entries and 0.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −0.56 against −2.27 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.38 and −1.86): on NQ −0.27 over the whole history and −0.35 for 2024-26 (reference set-up: −1.41 and −1.32), on ES −0.63 and −0.27 (−2.59 and −2.13), on MNQ −0.37 and −0.35 (−2.03 and −1.84), on MES −1.18 and −1.10 (−3.45 and −3.36). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$8,990 on NQ and −$13,988 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.15 on NQ and −0.55 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.29 and −0.47 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.94. In 94% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `ExitTime` 134500 (the largest value tested).
- Candidate `s1` scored −0.63. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.60. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored −0.56. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.30 (the study's final choice, `s2`, on the same days −0.29, the reference set-up −0.96); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.15 (the study's final choice, `s2`, on the same days −0.29, the reference set-up −0.96); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.58 (the study's final choice, `s2`, on the same days −0.47, the reference set-up −2.18); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.55 (the study's final choice, `s2`, on the same days −0.47, the reference set-up −2.18). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-2.27) | −$17 (−0.86 / −0.94; $45,120; −1.37) | −$3 (−1.37 / −1.37; $6,177; −1.94) | −$21 (−1.75 / −1.49; $44,466; −2.36) | −$4 (−2.55 / −2.36; $4,725; −3.40) |
| `s1` (-0.63) | −$6 (−0.31 / −0.39; $27,665; −0.41) | −$1 (−0.38 / −0.35; $2,805; −0.43) | −$7 (−0.55 / −0.20; $18,212; −0.46) | −$2 (−1.24 / −1.09; $2,339; −1.24) |
| `s1b` (-0.60) | **−$3 (−0.20 / 0.28; $21,850; −0.19)** | −$1 (−0.39 / 0.09; $2,635; −0.39) | −$7 (−0.70 / −0.18; $18,665; −0.53) | −$1 (−1.37 / −1.06; $2,209; −1.29) |
| `s2` (-0.56), delivered | −$4 (−0.22 / −0.24; $25,315; −0.31) | −$1 (−0.30 / −0.26; $2,616; −0.36) | −$7 (−0.51 / −0.19; $18,481; −0.45) | −$2 (−1.06 / −0.96; $2,304; −1.14) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `ExitTime` 134500 → 134300 (on every market).
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `ExitTime` 134500 → 133900, bar period (minutes) 1 → 2 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 192 sets per market.

First-grid choice: AnchorTime=133200.0, ExitTime=134300.0, MinMovePoints=7.75, SignalTime=133400.0, BarMinutes=1.0 (NQ); AnchorTime=133200.0, ExitTime=134300.0, MinMovePoints=1.75, SignalTime=133400.0, BarMinutes=1.0 (ES).
Bars: [1, 2] -> [1, 2] (lower edge, beyond it).

- AnchorTime: NQ [133200, 133400, 133600], ES [133200, 133400, 133600] (upper edge, beyond it, by the list's step)
- ExitTime: NQ [134100, 134300, 134500], ES [134100, 134300, 134500] (clock time, the list's step)
- MinMovePoints: NQ [7.75, 9.6875, 11.625], ES [1.75, 2.1875, 2.625] (upper edge, beyond it)
- SignalTime: NQ [133000, 133200, 133400], ES [133000, 133200, 133400] (lower edge, beyond it, by the list's step)

Sets per market per bar period: 81; per market: 162.

</details>

- **Independent review** ([b10](../optimized-originals/reviews/b10.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 4, 7, 9, 10; corrected or answered since: 2, 4, 7, 9, 10. The reviewer on the weight of the evidence (figures as they were on that day): Across 192 sets, neighborhood −0.63, walk-forward −0.29/−1.04, overfitting 12/252. NQ and ES each profited in two of eight years. All four full-period nets are negative. Doubled costs leave −$7/−$13. The run ends two weekdays after the release, and the selection saw those dates.
