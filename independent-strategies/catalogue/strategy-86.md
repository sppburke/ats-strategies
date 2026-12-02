# Strategy 86: the author's open-source classes

Written 2026-12-02 11:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-86.md`](../../strategies/strategy-86.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `ContinuationStrategy`

*Version:* the author's release.

This NQ strategy enters pullbacks in the direction of the trend defined by two simple moving averages. It checks volume on the pullback bar and prepares protective stops before placing the entry.

- **Entry rule:** The strategy evaluates each completed bar. From flat, fastMA[0] > slowMA[0] and Close[0] < fastMA[0] submit a LongEntry market buy. From flat, fastMA[0] < slowMA[0] and Close[0] > fastMA[0] submit a ShortEntry market sell short. Equality in either comparison makes the corresponding entry ineligible.
- **Exits:** Before each entry the class calls SetTrailStop in ticks with a distance of 20 and then SetStopLoss in price mode at Low[1] for a long or High[1] for a short. Each pair of calls uses the same entry signal and passes false for simulated stops. The class sets no profit target and issues no opposite-signal or timed exit. Session-close handling is left at its platform default.
- **Filters and limits:** Calculate=Calculate.OnBarClose. CurrentBar must be at least Math.Max(FastMAPeriod, SlowMAPeriod) + 1, which is 201 at the defaults. Volume[0] must be at least VolumeThreshold. The configuration requires Instrument.MasterInstrument.Name to equal NQ. The class defines no clock or weekday filter.
- **Size:** EnterLong and EnterShort take only the entry signal name and leave quantity to the platform. EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and the flat-position test allow one entry at a time.
- **Documented set-up:** The October 2024 source requires NQ and sets FastMAPeriod=50, SlowMAPeriod=200 and VolumeThreshold=10000, describing the volume value as an example. The release describes a volume-confirmed pullback. It gives no chart period or trading-hours window for the basic strategy.
- **Needs:** The class uses two built-in SMA instances, the primary bar’s prices and volume, and NinjaTrader managed orders. It adds no data series or custom indicators and reads no individual ticks.
- **Limits:** The NQ root check also excludes MNQ. Both protective stop instructions address the same entry signal. The source gives no execution trace showing which orders were accepted or filled.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-86.md:19-35`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:1-5`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:140-150`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:170-174`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs:13-47`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs:49-78`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs:80-98`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs:100-122`.

**Files.** [`ContinuationStrategy.cs`](../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/ContinuationStrategy.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 5,705 | -$10,240 | -0.05 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `FastMAPeriod=50`, `SlowMAPeriod=200`, `VolumeThreshold=10000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `StopReferenceBarsAgo=1`, `TrailTicks=20`.
- **To know before running it:** The author's class refuses every instrument but NQ (an exception in State.Configure); the Optimized copy leaves that check out (2026-11-30) and runs on all four markets, the micros since 2026-12-01. 30-minute reference is a fallback. The earlier five-minute backtest marked its bar period as assumed. SetTrailStop and SetStopLoss use the same entry signal on each side.
- **Comparison with the author's class:** 7,220 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score -0.42 against -1.33 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -0.14 against -1.05). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`ContinuationStrategyOptimized.cs`](../optimized-originals/ContinuationStrategyOptimized.cs), labeled `ContinuationStrategyOptimized`; its defaults are the settings for NQ and MNQ on 69-minute bars. ES and MES: 69-minute bars, and set `TrailTicks=4`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `TrailTicks` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (3387 trades), ES (4699 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FastMAPeriod` 50 → 70, `SlowMAPeriod` 200 → 88, `VolumeThreshold` 10000 → 15000, bar period (minutes) 30 → 69.
- **Changed from the reference set-up, ES and MES:** `TrailTicks` 20 → 4, `FastMAPeriod` 50 → 70, `SlowMAPeriod` 200 → 88, `VolumeThreshold` 10000 → 15000, bar period (minutes) 30 → 69.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 7,173 | −$162 | −1.29 | −0.85 | 0.75 | $335,881 |
| Optimized (delivered) | NQ | 3,357 | −$66 | −0.55 | −0.15 | 0.84 | $172,473 |
| Reference set-up | MNQ | 9,861 | −$27 | −1.48 | −1.31 | 0.73 | $57,085 |
| Optimized (delivered) | MNQ | 4,774 | −$14 | −0.89 | −0.76 | 0.79 | $31,218 |
| Reference set-up | ES | 9,961 | −$98 | −1.04 | −0.62 | 0.80 | $201,513 |
| Optimized (delivered) | ES | 4,669 | −$22 | −0.28 | 0.29 | 0.93 | $73,145 |
| Reference set-up | MES | 5,862 | −$16 | −1.62 | −1.43 | 0.72 | $22,469 |
| Optimized (delivered) | MES | 2,753 | −$5 | −0.55 | −0.25 | 0.87 | $8,346 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$162 → −$66 (Sharpe −1.29 → −0.55, since 2024 −0.85 → −0.15); MNQ −$27 → −$14 (Sharpe −1.48 → −0.89, since 2024 −1.31 → −0.76); ES −$98 → −$22 (Sharpe −1.04 → −0.28, since 2024 −0.62 → 0.29); MES −$16 → −$5 (Sharpe −1.62 → −0.55, since 2024 −1.43 → −0.25).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$66 → −$114; MNQ −$14 → −$25; ES −$22 → −$91; MES −$5 → −$15.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $2,265, 2020 −$31,708, 2021 −$19,326, 2022 −$66,364, 2023 −$972, 2024 $28,377, 2025 $19,074, 2026 −$65,282; ES 2019 −$14,728, 2020 −$10,225, 2021 $392, 2022 −$25,809, 2023 −$15,976, 2024 $17,206, 2025 $9,869, 2026 −$5,885.
- **Trades opened and closed at one time stamp**, that is inside a minute (the fill resolution of the runs), whose order of prices the back-test has to assume (recorded result of the whole run before costs; an exit at the session's close that carries the time of its last tick is not among them): NQ 55% of 3,387 trades, −$9,610 (all other trades −$23,945); MNQ 53% of 4,783 trades, −$1,214 (all other trades −$3,719); ES 54% of 4,699 trades, −$5,812 (all other trades $100,362); MES 54% of 2,780 trades, −$365 (all other trades $6,618).
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (10.8% of the entries and 20.2% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (18.6% of the entries and 23.0% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (4.2% of the entries and 3.6% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (11.2% of the entries and 10.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: not even one contract (1 not priced).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −0.42 against −1.33 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.14 and −1.05): on NQ −0.52 over the whole history and −0.03 for 2024-26 (reference set-up: −1.21 and −1.06), on ES −0.39 and 0.39 (−1.28 and −0.63), on MNQ −1.01 and −0.96 (−1.61 and −1.70), on MES −0.62 and −0.23 (−1.63 and −1.52). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$133,936 on NQ and −$45,157 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.99 on NQ and −1.20 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.56 and −0.21 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.67. In 67% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `SlowMAPeriod` 88 (the smallest value tested).
- Candidate `s1` scored −0.48. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.67. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored −0.42. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.69 (the study's final choice, `s2`, on the same days −0.56, the reference set-up −1.26); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.99 (the study's final choice, `s2`, on the same days −0.56, the reference set-up −1.26); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −1.40 (the study's final choice, `s2`, on the same days −0.21, the reference set-up −1.06); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.20 (the study's final choice, `s2`, on the same days −0.21, the reference set-up −1.06). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.33) | −$162 (−1.29 / −0.85; $335,881; −1.13) | −$27 (−1.48 / −1.31; $57,085; −1.66) | −$98 (−1.04 / −0.62; $201,513; −0.96) | −$16 (−1.62 / −1.43; $22,469; −1.58) |
| `s1` (-0.48) | **−$59 (−0.48 / −0.04; $155,501; −0.21)** | −$14 (−0.86 / −0.41; $33,270; −0.73) | −$45 (−0.54 / −0.03; $107,435; −0.27) | −$9 (−1.01 / −0.47; $13,533; −0.72) |
| `s1b` (-0.67) | **−$53 (−0.52 / 0.25; $148,822; −0.06)** | **−$9 (−0.61 / −0.01; $22,538; −0.47)** | −$71 (−0.99 / −0.10; $163,387; −0.80) | −$12 (−1.58 / −0.76; $17,785; −1.34) |
| `s2` (-0.42), delivered | −$66 (−0.55 / −0.15; $172,473; −0.27) | −$14 (−0.89 / −0.76; $31,218; −0.98) | −$22 (−0.28 / 0.29; $73,145; −0.00) | −$5 (−0.55 / −0.25; $8,346; −0.43) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `SlowMAPeriod` 88 → 120, bar period (minutes) 69 → 55 (on every market).
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `StopReferenceBarsAgo` 1 → 2, `SlowMAPeriod` 88 → 120, `VolumeThreshold` 15000 → 20000, bar period (minutes) 69 → 55 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 600 sets per market.

First-grid choice: FastMAPeriod=70, SlowMAPeriod=120, StopReferenceBarsAgo=1, VolumeThreshold=15000, BarMinutes=55 (NQ); FastMAPeriod=70, SlowMAPeriod=120, StopReferenceBarsAgo=1, VolumeThreshold=15000, BarMinutes=55 (ES).
Bars: [5, 30, 55] -> [30, 55, 69, 83] (upper edge, beyond it).

- FastMAPeriod: NQ [70, 88, 106], ES [70, 88, 106] (upper edge, beyond it)
- SlowMAPeriod: NQ [88, 104, 120], ES [88, 104, 120] (lower edge, beyond it)
- StopReferenceBarsAgo: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- VolumeThreshold: NQ [12500, 15000, 17500], ES [12500, 15000, 17500] (refined: half-gaps)

Sets per market per bar period: 27; per market: 108.

</details>

- **Independent review** ([b05](../optimized-originals/reviews/b05.md), 2026-11-30 23:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 8; corrected or answered since: 4, 8. The reviewer on the weight of the evidence (figures as they were on that day): Across 600/72 settings, neighborhood −0.30 and PBO 67%, joint walk-forward was −0.99/−1.20. Each mini profited in three of eight years. Doubled costs give −$114/−$91 per day. More than half the trades entered and exited at the same reported time (1,849/3,387 NQ, 2,560/4,699 ES). Stops share entry signals with trailing stops. No exported exit was labeled a trail.


### `WyckoffStrategy`

*Version:* the author's release.

A high-volume rejection of a stored swing low triggers a spring buy, and a rejection of a stored swing high triggers an upthrust short. The strategy places a stop beyond the rejected swing and a fixed profit target from the entry.

- **Entry rule:** At each eligible bar close, update the stored swing low and high independently from the current Swing outputs when each is nonzero. For SpringEntry, the current low must be strictly below the stored low and the current close strictly above it. For UpthrustEntry, the high must be strictly above the stored high and the close strictly below it. Each condition requires current volume strictly above VolumeMultiplier times the 20-bar SMA of volume, including the current bar. The strategy submits a managed market order for each qualifying condition, testing long before short in independent if statements.
- **Exits:** Immediately after each entry call, the strategy configures a managed stop-market order priced 10 ticks below the stored swing low for SpringEntry or 10 ticks above the stored swing high for UpthrustEntry. It then sets a profit-target limit order 50 ticks from the entry price for the same entry signal. It submits no other explicit exit orders.
- **Filters and limits:** Calculate=Calculate.OnBarClose and VolumeMultiplier=1.5. The Swing indicator uses strength 5. OnBarUpdate returns while CurrentBar is below 25. The source applies no clock, weekday, flat-position or trade-count filter.
- **Size:** EnterLong and EnterShort take only the signal name, so order size comes from the strategy quantity. The source supplies no quantity setting or resizing rule.
- **Documented set-up:** The Q2 2025 Incubator sheet lists WyckoffStrategy enabled on NQ 03-25 with 30-minute bars and VolumeMultiplier=1.5. The sheet supplies no session hours, and the class imposes no clock window.
- **Needs:** The strategy uses the primary bar series, its volume, and the built-in NinjaTrader Swing and SMA indicators. It adds no secondary series and requires no intrabar tick updates.
- **Limits:** The release text labels Wyckoff 86b in the comparison and 86c in the download caption. The Incubator sheet identifies it by class name. A wide bar can satisfy both independent entry tests. Each stored swing starts at zero, and the entry tests have no separate check that a swing has been recorded.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs:1-39`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs:41-72`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs:74-94`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:2-5`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:146-150`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:174-174`, `strategies/strategy-86.md:17-30`, `strategies/strategy-86.md:34-36`, `content/strategy-descriptions/2025-04-20-automated-trading-strategy-93-set/index.md:207-207`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-1`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:60-60`.

**Files.** [`WyckoffStrategy.cs`](../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/WyckoffStrategy.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 forward test), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 13,821 | -$99,785 | -1.11 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `VolumeMultiplier=1.5`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `VolumeAveragePeriod=20`, `StopOffsetTicks=10`, `ProfitTargetTicks=50`.
- **Comparison with the author's class:** 4,640 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score -0.07 against -1.45 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.08 against -1.05). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`WyckoffStrategyOptimized.cs`](../optimized-originals/WyckoffStrategyOptimized.cs), labeled `WyckoffStrategyOptimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, and set `StopOffsetTicks=4`, `ProfitTargetTicks=11`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `StopOffsetTicks`, `ProfitTargetTicks` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (829 trades), ES (884 trades).
- **First search:** 2 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 720 of the 720 parameter sets of the 4 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `ProfitTargetTicks` 50 → 55, `StopOffsetTicks` 10 → 19, `VolumeAveragePeriod` 20 → 6, `VolumeMultiplier` 1.5 → 2.625.
- **Changed from the reference set-up, ES and MES:** `ProfitTargetTicks` 50 → 11, `StopOffsetTicks` 10 → 4, `VolumeAveragePeriod` 20 → 6, `VolumeMultiplier` 1.5 → 2.625.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 4,607 | −$38 | −0.91 | −0.57 | 0.82 | $82,797 |
| Optimized (delivered) | NQ | 823 | −$1 | −0.03 | 0.66 | 0.99 | $21,497 |
| Reference set-up | MNQ | 4,113 | −$6 | −1.51 | −1.06 | 0.72 | $12,842 |
| Optimized (delivered) | MNQ | 777 | −$0.4 | −0.18 | 0.83 | 0.94 | $2,585 |
| Reference set-up | ES | 4,292 | −$71 | −1.57 | −1.88 | 0.75 | $146,118 |
| Optimized (delivered) | ES | 879 | −$3 | −0.29 | 0.17 | 0.92 | $9,804 |
| Reference set-up | MES | 2,690 | −$13 | −2.61 | −2.56 | 0.61 | $16,890 |
| Optimized (delivered) | MES | 558 | −$1 | −0.76 | −0.45 | 0.80 | $1,453 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$38 → −$1 (Sharpe −0.91 → −0.03, since 2024 −0.57 → 0.66); MNQ −$6 → −$0.4 (Sharpe −1.51 → −0.18, since 2024 −1.06 → 0.83); ES −$71 → −$3 (Sharpe −1.57 → −0.29, since 2024 −1.88 → 0.17); MES −$13 → −$1 (Sharpe −2.61 → −0.76, since 2024 −2.56 → −0.45).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$1 → −$5; MNQ −$0.4 → −$1; ES −$3 → −$8; MES −$1 → −$2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $4,134, 2020 −$1,419, 2021 −$5,301, 2022 −$3,721, 2023 −$6,072, 2024 $5,901, 2025 $3,075, 2026 $1,732; ES 2019 −$1,032, 2020 −$1,251, 2021 −$2,396, 2022 −$233, 2023 −$2,955, 2024 $651, 2025 −$885, 2026 $1,665.
- **Trades opened and closed at one time stamp**, that is inside a minute (the fill resolution of the runs), whose order of prices the back-test has to assume (recorded result of the whole run before costs; an exit at the session's close that carries the time of its last tick is not among them): NQ 36% of 829 trades, $45,505 (all other trades −$39,515); MNQ 37% of 785 trades, $4,587 (all other trades −$3,724); ES 34% of 884 trades, $12,362 (all other trades −$8,462); MES 44% of 569 trades, $1,116 (all other trades −$860). Their winners, followed through the one-minute prices: the exit price trades after the entry (a target is traded through by at least a tick) and the stop (each trade's own level, worked out from the class's rule) is not reached before it for NQ 223 of 231 (the other 8 counted as losses of the stop distance, the run's gross result is $365 instead of $5,990); MNQ 216 of 221 (the other 5 counted as losses of the stop distance, the run's gross result is $464 instead of $862); ES 198 of 203 (the other 5 counted as losses of the stop distance, the run's gross result is $1,412 instead of $3,900); MES 166 of 174 (the other 8 counted as losses of the stop distance, the run's gross result is −$36 instead of $256). How much of a resting target would have been filled is not answered by this. **On MES the gross profit depends on the order of prices inside single minutes;** such a market is in none of the books.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (4.4% of the entries and 6.7% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (4.8% of the entries and 6.5% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 3 contracts (0.3% of the entries and 0.8% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 3 contracts (2.2% of the entries and 2.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −0.07 against −1.45 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.08 and −1.05): on NQ 0.03 over the whole history and 0.71 for 2024-26 (reference set-up: −0.98 and −0.41), on ES −0.44 and 0.02 (−1.35 and −1.47), on MNQ −0.29 and 0.76 (−1.66 and −0.79), on MES −0.80 and −0.57 (−2.57 and −2.37). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$1,672 on NQ and −$6,436 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.25 on NQ and −0.81 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.26 and −0.52 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `VolumeAveragePeriod` 6 (the smallest value tested); `VolumeMultiplier` 2.625 (the largest value tested).
- Candidate `s1` scored −1.52. It is the study's choice over the whole grid.
- Candidate `s1b` scored −1.73. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored −0.07. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.57 (the study's final choice, `s2`, on the same days −0.26, the reference set-up −1.16); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.25 (the study's final choice, `s2`, on the same days −0.26, the reference set-up −1.16); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.61 (the study's final choice, `s2`, on the same days −0.52, the reference set-up −1.53); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.81 (the study's final choice, `s2`, on the same days −0.52, the reference set-up −1.53). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.45) | −$38 (−0.91 / −0.57; $82,797; −0.69) | −$6 (−1.51 / −1.06; $12,842; −1.23) | −$71 (−1.57 / −1.88; $146,118; −1.41) | −$13 (−2.61 / −2.56; $16,890; −2.47) |
| `s1` (-1.52) | −$21 (−0.62 / −0.34; $53,033; −0.39) | −$4 (−1.15 / −0.86; $8,210; −1.02) | −$32 (−1.92 / −2.01; $66,543; −1.96) | −$5 (−2.76 / −2.64; $6,696; −2.73) |
| `s1b` (-1.73) | −$27 (−0.73 / −0.44; $69,768; −0.51) | −$5 (−1.34 / −1.05; $10,313; −1.27) | −$35 (−1.97 / −2.33; $72,744; −2.24) | −$6 (−2.73 / −2.83; $7,266; −2.92) |
| `s2` (-0.07), delivered | −$1 (−0.03 / 0.66; $21,497; 0.37) | −$0.4 (−0.18 / 0.83; $2,585; 0.24) | −$3 (−0.29 / 0.17; $9,804; −0.21) | −$1 (−0.76 / −0.45; $1,453; −0.69) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `ProfitTargetTicks` 55 → 50, `StopOffsetTicks` 19 → 15, `VolumeAveragePeriod` 6 → 12, `VolumeMultiplier` 2.625 → 1.75, bar period (minutes) 30 → 45; ES and MES: `ProfitTargetTicks` 11 → 10, `StopOffsetTicks` 4 → 3, `VolumeAveragePeriod` 6 → 12, `VolumeMultiplier` 2.625 → 1.75, bar period (minutes) 30 → 45.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `ProfitTargetTicks` 55 → 60, `StopOffsetTicks` 19 → 10, `VolumeAveragePeriod` 6 → 12, `VolumeMultiplier` 2.625 → 1.75, bar period (minutes) 30 → 45; ES and MES: `ProfitTargetTicks` 11 → 12, `StopOffsetTicks` 4 → 2, `VolumeAveragePeriod` 6 → 12, `VolumeMultiplier` 2.625 → 1.75, bar period (minutes) 30 → 45.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 540 sets per market.

First-grid choice: ProfitTargetTicks=50.0, StopOffsetTicks=15.0, VolumeAveragePeriod=12.0, VolumeMultiplier=1.75, BarMinutes=45.0 (NQ); ProfitTargetTicks=10.0, StopOffsetTicks=3.0, VolumeAveragePeriod=12.0, VolumeMultiplier=1.75, BarMinutes=45.0 (ES).
Bars: [5, 30, 45] -> [30, 45, 56, 67] (upper edge, beyond it).

- ProfitTargetTicks: NQ [45, 50, 55], ES [9, 10, 11] (refined: half-gaps)
- StopOffsetTicks: NQ [15, 19, 23], ES [3, 4, 5] (upper edge, beyond it)
- VolumeAveragePeriod: NQ [6, 9, 12], ES [6, 9, 12] (lower edge, beyond it)
- VolumeMultiplier: NQ [1.75, 2.1875, 2.625], ES [1.75, 2.1875, 2.625] (upper edge, beyond it)

Sets per market per bar period: 81; per market: 324.

</details>

- **Independent review** ([b11](../optimized-originals/reviews/b11.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 10; corrected or answered since: 6, 10. The reviewer on the weight of the evidence (figures as they were on that day): None of the 540-set grid winner’s six neighbors scored above −0.97. Zero below-median half-splits measure relative ranking among losing settings. Walk-forward was −0.98/−2.17. ES, MNQ and MES had zero profitable years. Doubled costs leave −$85/−$125 on NQ/ES.


### `LivermoreStrategy`

*Version:* the author's release.

On NQ, the strategy trades a close beyond the most recently stored swing price when EMA direction and volume confirm the move. It can add market entries in the same direction and places a fixed tick stop and target.

- **Entry rule:** Calculate=Calculate.OnBarClose. On an eligible bar, the strategy first checks the current SwingHigh and SwingLow values against the retained pivot prices. To go long, the current fast EMA must exceed the current slow EMA, the fast EMA must be rising, volume must exceed the current volume SMA times VolumeMultiplier, and the close must exceed the last stored pivot. To go short, the fast EMA must be below the slow EMA and falling, the same strict volume condition must hold, and the close must be below the last stored pivot. From flat, EnterLong or EnterShort submits a market order. With a position in the signaled direction, the same test can submit another market order while the pyramid counter is below MaxPyramids. An opposite signal leaves the held position alone.
- **Exits:** Configure sets a global stop loss 20 ticks from entry and a profit target 100 ticks from entry using SetStopLoss and SetProfitTarget. There is no coded signal exit or explicit session-close override.
- **Filters and limits:** CurrentBar must reach the largest of FastEMAPeriod, SlowEMAPeriod and VolumeSMAPeriod plus the swing strength of 5. At defaults, that first eligible index is 55. At least one pivot must be stored. On each eligible close, the current nonzero SwingHigh is appended if its price is absent, then the same test is made for SwingLow. If the list now contains more than 10 prices, the strategy removes the oldest price once. Either side compares the close with the same last list element. There is no clock or weekday filter.
- **Size:** The market entry calls omit quantity and use the configured strategy quantity for each entry. From flat, the signal is LongEntry or ShortEntry and the counter is set to 1. An addition uses PyramidLong or PyramidShort followed by the current counter, then increments it. The method resets the counter to 0 at the end of an eligible update if the position still reports flat. In SetDefaults, MaxPyramids=3, EntriesPerDirection=MaxPyramids and EntryHandling=EntryHandling.UniqueEntries.
- **Documented set-up:** The October 6, 2024 release describes trend, pivotal points, volume confirmation and pyramiding. The source requires the NQ master instrument and sets FastEMAPeriod=20, SlowEMAPeriod=50, VolumeSMAPeriod=20, VolumeMultiplier=1.5 and MaxPyramids=3. The source does not say which bar type, period or trading-hours template the author used, and the release gives no Livermore chart settings.
- **Needs:** The class uses NinjaTrader EMA on the primary input, SMA on Volume and Swing with strength 5. It requests no additional data series or tick feed.
- **Limits:** The SwingHigh and SwingLow series carry their last confirmed prices forward. A price trimmed from the strategy’s list can therefore be appended again without a newly confirmed swing on that bar. If both values are appended on one close, the low is last. The trimming step removes only one price even when two have just been added. A close can qualify repeatedly without crossing the pivot anew. The pyramid counter records submissions and may reset before an entry fill if the position still reports flat. The exact NQ master-name check rejects ES and the micro contracts.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:2-5`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:140-150`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:158-160`, `content/strategy-descriptions/2024-10-06-automated-trading-strategy-86-the/index.md:170-174`, `strategies/strategy-86.md:21-35`, `forwardtest/book.csv:1-257`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:14-50`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:52-84`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:87-125`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:127-147`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs:149-175`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs:142-164`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs:179-202`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs:340-347`, `downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Indicators/@Swing.cs:363-370`.

**Files.** [`LivermoreStrategy.cs`](../../downloads/gdrive/continuationstrategies__1JDID4rT1usYcvU5ubeiZ_D-Ga3Y2D-RR/src/Strategies/LivermoreStrategy.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 50,001 | -$486,040 | -2.60 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `FastEMAPeriod=20`, `SlowEMAPeriod=50`, `VolumeSMAPeriod=20`, `MaxPyramids=3`, `VolumeMultiplier=1.5`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `StopTicks=20`, `TargetTicks=100`, `PivotTrimThreshold=10`.
- **To know before running it:** The author's class refuses every instrument but NQ (an exception in State.Configure); the Optimized copy leaves that check out (2026-11-30) and runs on all four markets, the micros since 2026-12-01. Bar period unpublished: 30-minute fallback; the earlier back-test assumed 5 minutes. Same-direction signals can add one-unit entries under the published MaxPyramids=3 setting.
- **Comparison with the author's class:** 14,334 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** none of the candidates of the final comparison beat the author's reference set-up (score -3.42; best candidate `s2` -6.17); the delivered class has the author's documented settings as its defaults. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026.
- **Delivered class:** [`LivermoreStrategyOptimized.cs`](../optimized-originals/LivermoreStrategyOptimized.cs), labeled `LivermoreStrategyOptimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (14334 trades), ES (13102 trades).
- **First search:** 7 of its 10 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 540 of the 540 parameter sets of the 3 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up (delivered) | NQ | 14,205 | −$205 | −4.72 | −5.76 | 0.46 | $419,188 |
| Reference set-up (delivered) | MNQ | 12,024 | −$25 | −5.99 | −6.51 | 0.37 | $48,298 |
| Reference set-up (delivered) | ES | 13,001 | −$183 | −1.58 | −2.21 | 0.77 | $390,396 |
| Reference set-up (delivered) | MES | 7,818 | −$29 | −2.55 | −2.76 | 0.66 | $38,656 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **More than one contract at once:** every entry is one contract, but entries add up: the delivered settings held up to 4 on NQ, 4 on MNQ, 4 on ES, 4 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$205 → −$444; MNQ −$25 → −$53; ES −$183 → −$371; MES −$29 → −$56.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$40,607, 2020 −$35,194, 2021 −$27,684, 2022 −$69,877, 2023 −$50,873, 2024 −$63,156, 2025 −$68,111, 2026 −$62,507; ES 2019 −$22,709, 2020 −$63,449, 2021 $25,656, 2022 −$39,356, 2023 −$74,979, 2024 −$68,371, 2025 −$70,685, 2026 −$59,492.
- **Trades opened and closed at one time stamp**, that is inside a minute (the fill resolution of the runs), whose order of prices the back-test has to assume (recorded result of the whole run before costs; an exit at the session's close that carries the time of its last tick is not among them): NQ 46% of 14,334 trades, −$416,700 (all other trades $482,185); MNQ 47% of 12,174 trades, −$34,790 (all other trades $42,152); ES 6% of 13,102 trades, −$190,250 (all other trades $203,225); MES 8% of 7,933 trades, −$15,125 (all other trades $12,814). Their winners, followed through the one-minute prices: the exit price trades after the entry (a target is traded through by at least a tick) and the stop (its distance in the run's own stop exits; a run without one has none to check) is not reached before it for NQ 372 of 402 (the other 30 counted as losses of the stop distance, the run's gross result is $47,485 instead of $65,485); MNQ 342 of 372 (the other 30 counted as losses of the stop distance, the run's gross result is $5,562 instead of $7,362); ES 10 of 10; MES 10 of 10. How much of a resting target would have been filled is not answered by this.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (13.5% of the entries and 20.4% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (8.4% of the entries and 13.9% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (0.5% of the entries and 4.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (3.3% of the entries and 11.3% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1 not priced); ES: not even one contract (1 not priced).

**Delivered: the reference set-up. No candidate taken to the final comparison beat it.** The best one (`s2`) scores −6.17 against −3.42 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −5.44 and −2.97): on NQ −2.31 over the whole history and −2.99 for 2024-26 (reference set-up: −3.58 and −5.16), on ES −7.74 and −8.73 (−1.23 and −1.91), on MNQ −3.71 and −4.06 (−4.80 and −5.79), on MES −9.86 and −9.96 (−2.38 and −2.48).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `StopTicks` 10 (the smallest value tested); `VolumeMultiplier` 3 (the largest value tested).
- Candidate `s1` scored −8.58. It is the study's choice over the whole grid.
- Candidate `s1b` scored −7.83. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored −6.17. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 4.36 (the grid's own choice, candidate `s2`, not `reference`, on the same days 4.57, the reference set-up −4.35); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 4.57 (the grid's own choice, candidate `s2`, not `reference`, on the same days 4.57, the reference set-up −4.35); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.01 (the grid's own choice, candidate `s2`, not `reference`, on the same days −0.01, the reference set-up −1.26); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.01 (the grid's own choice, candidate `s2`, not `reference`, on the same days −0.01, the reference set-up −1.26). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-3.42), delivered | −$205 (−4.72 / −5.76; $419,188; −4.37) | −$25 (−5.99 / −6.51; $48,298; −5.29) | −$183 (−1.58 / −2.21; $390,396; −1.57) | −$29 (−2.55 / −2.76; $38,656; −2.43) |
| `s1` (-8.58) | **−$73 (−4.10 / −4.78; $149,856; −4.33)** | **−$10 (−5.69 / −6.01; $19,041; −5.78)** | −$114 (−10.71 / −11.67; $231,952; −11.16) | −$15 (−13.49 / −13.30; $19,446; −13.05) |
| `s1b` (-7.83) | **−$67 (−3.51 / −4.07; $136,667; −3.48)** | **−$9 (−5.04 / −5.16; $17,881; −4.83)** | −$114 (−10.13 / −11.28; $232,830; −10.41) | −$15 (−13.04 / −12.95; $19,438; −12.58) |
| `s2` (-6.17) | **−$38 (−2.67 / −3.23; $78,300; −2.65)** | **−$6 (−3.87 / −4.13; $10,840; −3.88)** | −$65 (−7.70 / −8.67; $131,409; −8.23) | −$9 (−9.68 / −10.14; $11,601; −9.91) |

- Candidate `s1`, what differs from the delivered settings: NQ and MNQ: `VolumeMultiplier` 1.5 → 2, `StopTicks` 20 → 10, `TargetTicks` 100 → 50, bar period (minutes) 30 → 45; ES and MES: `VolumeMultiplier` 1.5 → 2, `StopTicks` 20 → 2, `TargetTicks` 100 → 10, bar period (minutes) 30 → 45.
- Candidate `s1b`, what differs from the delivered settings: NQ and MNQ: `VolumeMultiplier` 1.5 → 2, `StopTicks` 20 → 10, `TargetTicks` 100 → 75, `PivotTrimThreshold` 10 → 6, bar period (minutes) 30 → 45; ES and MES: `VolumeMultiplier` 1.5 → 2, `StopTicks` 20 → 2, `TargetTicks` 100 → 15, `PivotTrimThreshold` 10 → 6, bar period (minutes) 30 → 45.
- Candidate `s2`, what differs from the delivered settings: NQ and MNQ: `VolumeMultiplier` 1.5 → 3, `StopTicks` 20 → 10, `TargetTicks` 100 → 50, bar period (minutes) 30 → 45; ES and MES: `VolumeMultiplier` 1.5 → 3, `StopTicks` 20 → 2, `TargetTicks` 100 → 10, bar period (minutes) 30 → 45.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 540 sets per market.

First-grid choice: PivotTrimThreshold=10.0, StopTicks=10.0, TargetTicks=50.0, VolumeMultiplier=2.0, BarMinutes=45.0 (NQ); PivotTrimThreshold=10.0, StopTicks=2.0, TargetTicks=10.0, VolumeMultiplier=2.0, BarMinutes=45.0 (ES).
Bars: [5, 30, 45] -> [30, 45, 56, 67] (upper edge, beyond it).

- PivotTrimThreshold: NQ [8, 10, 12], ES [8, 10, 12] (refined: half-gaps)
- StopTicks: NQ [10], ES [2] (kept: the two markets' lists came out of different length)
- TargetTicks: NQ [26, 38, 50], ES [6, 8, 10] (lower edge, beyond it)
- VolumeMultiplier: NQ [2.0, 2.5, 3.0], ES [2.0, 2.5, 3.0] (upper edge, beyond it)

Sets per market per bar period: 27; per market: 108.

</details>

- **Independent review** ([b12](../optimized-originals/reviews/b12.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 5, 8, 9; corrected or answered since: 4, 5, 8, 9.
