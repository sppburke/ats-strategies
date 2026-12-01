# Strategy 251: the author's open-source classes

Written 2026-12-01 09:59 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-251.md`](../../strategies/strategy-251.md).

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
- **Result:** optimized settings delivered (candidate `s1b`): score -0.60 against -2.27 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -0.36 against -1.86). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy251Optimized.cs`](../optimized-originals/Strategy251Optimized.cs), labeled `Strategy251Optimized`; its defaults are the settings for NQ and MNQ on 2-minute bars. ES and MES: 2-minute bars, and set `MinMovePoints=1.75`. **On the micros the settings in account currency are one tenth:** MNQ `DailyLossLimit=100`; MES `DailyLossLimit=100` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MinMovePoints` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (570 trades), ES (604 trades).
- **First search:** 2 of its 4 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 192 of the 192 parameter sets of the 2 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `AnchorTime` 133000 → 133200, `ExitTime` 134100 → 133900, `MinMovePoints` 0.25 → 7.75, `SignalTime` 133600 → 133400, bar period (minutes) 1 → 2.
- **Changed from the reference set-up, ES and MES:** `AnchorTime` 133000 → 133200, `ExitTime` 134100 → 133900, `MinMovePoints` 0.25 → 1.75, `SignalTime` 133600 → 133400, bar period (minutes) 1 → 2.
- **On the micros** these settings are in account currency and are divided by ten: `DailyLossLimit`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,920 | −$17 | −0.86 | −0.94 | 0.83 | $45,120 |
| Optimized (delivered) | NQ | 569 | −$3 | −0.20 | 0.28 | 0.93 | $21,850 |
| Reference set-up | MNQ | 1,841 | −$3 | −1.37 | −1.37 | 0.75 | $6,177 |
| Optimized (delivered) | MNQ | 575 | −$1 | −0.39 | 0.09 | 0.88 | $2,635 |
| Reference set-up | ES | 1,850 | −$21 | −1.75 | −1.49 | 0.67 | $44,466 |
| Optimized (delivered) | ES | 600 | −$7 | −0.70 | −0.18 | 0.78 | $18,665 |
| Reference set-up | MES | 1,169 | −$4 | −2.55 | −2.36 | 0.57 | $4,725 |
| Optimized (delivered) | MES | 486 | −$1 | −1.37 | −1.06 | 0.65 | $2,209 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$17 → −$3 (Sharpe −0.86 → −0.20, since 2024 −0.94 → 0.28); MNQ −$3 → −$1 (Sharpe −1.37 → −0.39, since 2024 −1.37 → 0.09); ES −$21 → −$7 (Sharpe −1.75 → −0.70, since 2024 −1.49 → −0.18); MES −$4 → −$1 (Sharpe −2.55 → −1.37, since 2024 −2.36 → −1.06).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$3 → −$7; MNQ −$1 → −$1; ES −$7 → −$13; MES −$1 → −$3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$1,270, 2020 −$135, 2021 $1,930, 2022 −$8,270, 2023 −$3,020, 2024 −$4,705, 2025 −$2,495, 2026 $11,650; ES 2019 −$968, 2020 −$3,900, 2021 $134, 2022 −$4,553, 2023 −$3,102, 2024 −$2,933, 2025 −$806, 2026 $2,040.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 2 contracts (0.5% of the entries and 0.5% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 2 contracts (2.6% of the entries and 2.8% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 10 contracts (0.0% of the entries and 0.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 5 contracts (0.2% of the entries and 0.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores −0.60 against −2.27 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.36 and −1.86): on NQ −0.37 over the whole history and −0.01 for 2024-26 (reference set-up: −1.41 and −1.32), on ES −0.82 and −0.24 (−2.59 and −2.13), on MNQ −0.58 and −0.21 (−2.03 and −1.84), on MES −1.43 and −1.16 (−3.45 and −3.36). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$6,315 on NQ and −$14,088 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.29 on NQ and −1.04 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored −0.43 and −0.54 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `AnchorTime` 133200 (the largest value tested); `ExitTime` 133900 (the smallest value tested); `MinMovePoints` 7.75 (the largest value tested).
- Candidate `s1` scored −0.63. It is the study's choice over the whole grid. The choice of the grid's cash-hours sets is this same set, so candidate `s1c` is this candidate and has no run of its own.
- Candidate `s1b` (delivered) scored −0.60. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.19 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.43, the reference set-up −0.96); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.29 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.43, the reference set-up −0.96); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.99 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.54, the reference set-up −2.18); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.04 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.54, the reference set-up −2.18). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-2.27) | −$17 (−0.86 / −0.94; $45,120; −1.37) | −$3 (−1.37 / −1.37; $6,177; −1.94) | −$21 (−1.75 / −1.49; $44,466; −2.36) | −$4 (−2.55 / −2.36; $4,725; −3.40) |
| `s1` (-0.63) | −$6 (−0.31 / −0.39; $27,665; −0.41) | −$1 (−0.38 / −0.35; $2,805; −0.43) | −$7 (−0.55 / −0.20; $18,212; −0.46) | −$2 (−1.24 / −1.09; $2,339; −1.24) |
| `s1b` (-0.60), delivered | −$3 (−0.20 / 0.28; $21,850; −0.19) | −$1 (−0.39 / 0.09; $2,635; −0.39) | −$7 (−0.70 / −0.18; $18,665; −0.53) | −$1 (−1.37 / −1.06; $2,209; −1.29) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `ExitTime` 133900 → 134300, bar period (minutes) 2 → 1 (on every market).

- **Independent review** ([b10](../optimized-originals/reviews/b10.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 4, 7, 9, 10; corrected or answered since: 2, 4, 7, 9, 10. The reviewer on the weight of the evidence (figures as they were on that day): Across 192 sets, neighborhood −0.63, walk-forward −0.29/−1.04, overfitting 12/252. NQ and ES each profited in two of eight years. All four full-period nets are negative. Doubled costs leave −$7/−$13. The run ends two weekdays after the release, and the selection saw those dates.
