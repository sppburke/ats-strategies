# Strategy 48: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-48.md`](../../strategies/strategy-48.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 48 | NQ | Incubator | armed | 41 | 21 | 23.8 | 4.51 | $16,265 | $397 | -$2,230 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 41). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy48`

*Version:* the author's release.

Strategy 48 buys on a higher close when the earlier trend VWMA was below both EMAs and sells short on a lower close when it was above both EMAs, subject to price and moving-average filters. It submits a market exit if the close is on the losing side of the average entry price, and enables session-close liquidation by default.

- **Entry rule:** The primary bar close triggers the checks. For a long, two and five bars ago VWMA(180) must each time be strictly below EMA(180), which must be strictly below EMA(360). The current high must exceed current VWMA(180), and the high two bars ago must be below VWMA(180) one bar ago. The preceding close must be below the current close, VWMA(180), VWMA(14) and SMA(90). The second SMA(90) must be below current VWMA(180). For a short, the stack must be strictly descending at both checkpoints. The current low must be below current VWMA(180), and the low two bars ago must exceed VWMA(180) one bar ago. The preceding close must exceed the current close, VWMA(180), VWMA(14) and SMA(90). The second SMA(90) must exceed current VWMA(90), and current EMA(180) must exceed its preceding value. EnterLong and EnterShort submit managed market entries.
- **Exits:** ExitLong submits a market exit when the current close is strictly below Position.AveragePrice. ExitShort submits a market exit when the close is strictly above it. Equality triggers neither price exit. Both use the default quantity. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The source submits no resting stop or target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The strategy returns when BarsInProgress differs from zero or the primary bar index is below five. It has no entry clock or weekday restriction.
- **Size:** The release specifies one NQ contract. Each entry and explicit exit passes Convert.ToInt32(DefaultQuantity). There is no profit-based sizing rule.
- **Documented set-up:** The May 15, 2022 release specifies one NQ contract on one-minute bars with exit on session close for its May 1, 2021 through May 1, 2022 test. The release also tests the session-close exit disabled. The July and September updates report both choices. The November 16 table repeats both September runs. The December 19 weekly report lists the unlettered strategy on one-minute NQ under a 5 p.m. Eastern session close (4 p.m. Central). The author specifies CME US Index Futures ETH trading hours and High order-fill resolution on tick data for single-series backtests. The class has no separate entry window.
- **Needs:** The primary series supplies the close for three VWMAs, two EMAs and two SMAs. The executable source adds six chart indicators. The strategy adds no data series and uses NinjaTrader indicators. Its source sets OrderFillResolution=OrderFillResolution.Standard. Reproducing the author’s documented High fill resolution uses one-tick historical data.
- **Limits:** The source description says “1 minute, limit orders,” although the entry methods submit market orders. The release compares the high or low two bars ago with the current VWMA(180) and describes the long SMA comparison against VWMA(90). The code uses the preceding bar’s VWMA(180) in the high/low comparison and the current VWMA(180) in the long SMA comparison.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:2-5`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:104-111`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:159-201`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:259-261`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:127-130`, `content/the-mudder-report/2022-12-19-the-mudder-report-20-121122-121622/index.md:44-52`, `forwardtest/strategy/strategy-48.md:12-22`, `strategies/strategy-48.md:30-36`, `downloads/gdrive/copy-of-strategy-48__18tr2-xjlO7rOw9koUNQE2_Sffv0VYaOH/src/Strategies/Strategy48.cs:26-61`, `downloads/gdrive/copy-of-strategy-48__18tr2-xjlO7rOw9koUNQE2_Sffv0VYaOH/src/Strategies/Strategy48.cs:63-88`, `downloads/gdrive/copy-of-strategy-48__18tr2-xjlO7rOw9koUNQE2_Sffv0VYaOH/src/Strategies/Strategy48.cs:90-118`, `downloads/gdrive/copy-of-strategy-48__18tr2-xjlO7rOw9koUNQE2_Sffv0VYaOH/src/Strategies/Strategy48.cs:120-145`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:37-41`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:62-64`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:82-84`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:86-89`, `content/the-mudder-report/2022-12-19-the-mudder-report-20-121122-121622/index.md:31-33`, `content/the-mudder-report/2022-12-19-the-mudder-report-20-121122-121622/index.md:46-52`, `content/the-mudder-report/2022-12-19-the-mudder-report-20-121122-121622/index.md:146-149`.

**Files.** [`Strategy48.cs`](../../downloads/gdrive/copy-of-strategy-48__18tr2-xjlO7rOw9koUNQE2_Sffv0VYaOH/src/Strategies/Strategy48.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-48__18tr2-xjlO7rOw9koUNQE2_Sffv0VYaOH/src/Indicators/@EMA.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-48__18tr2-xjlO7rOw9koUNQE2_Sffv0VYaOH/src/Indicators/@SMA.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-48__18tr2-xjlO7rOw9koUNQE2_Sffv0VYaOH/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 3,353 | $23,970 | 0.21 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `PriceSmaPeriod=90`, `FilterSmaPeriod=90`, `FilterVwmaPeriod=90`, `PreviousBarsAgo=1`, `RecentBarsAgo=2`, `EarlierBarsAgo=5`.
- **To know before running it:** Needs tick data: reproducing the author's High fill resolution on one-tick data requires historical ticks. The strategy calculates its signals on minute-bar closes.
- **Comparison with the author's class:** 3,353 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score -0.13 against -1.68 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.04 against -1.45). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy48Optimized.cs`](../optimized-originals/Strategy48Optimized.cs), labeled `Strategy48Optimized`; its defaults are the settings for NQ and MNQ on 1-minute bars. ES and MES: 1-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (938 trades), ES (919 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FastVwmaPeriod` 14 → 6, `PriceSmaPeriod` 90 → 134, `SlowEmaPeriod` 360 → 702, `TrendEmaPeriod` 180 → 60, `TrendVwmaPeriod` 180 → 240.
- **Changed from the reference set-up, ES and MES:** `FastVwmaPeriod` 14 → 6, `PriceSmaPeriod` 90 → 134, `SlowEmaPeriod` 360 → 702, `TrendEmaPeriod` 180 → 60, `TrendVwmaPeriod` 180 → 240.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 3,320 | −$20 | −0.37 | −0.43 | 0.87 | $62,518 |
| Optimized (delivered) | NQ | 929 | $10 | 0.25 | 0.22 | 1.27 | $14,115 |
| Reference set-up | MNQ | 3,232 | −$4 | −0.60 | −0.70 | 0.79 | $8,646 |
| Optimized (delivered) | MNQ | 904 | $0.01 | 0.00 | −0.03 | 1.00 | $1,841 |
| Reference set-up | ES | 3,216 | −$43 | −1.56 | −3.10 | 0.60 | $88,045 |
| Optimized (delivered) | ES | 910 | −$8 | −0.51 | −0.19 | 0.70 | $17,936 |
| Reference set-up | MES | 2,059 | −$7 | −2.73 | −3.28 | 0.46 | $9,924 |
| Optimized (delivered) | MES | 567 | −$1 | −0.88 | −0.87 | 0.62 | $1,684 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$20 → $10 (Sharpe −0.37 → 0.25, since 2024 −0.43 → 0.22); MNQ −$4 → $0.01 (Sharpe −0.60 → 0.00, since 2024 −0.70 → −0.03); ES −$43 → −$8 (Sharpe −1.56 → −0.51, since 2024 −3.10 → −0.19); MES −$7 → −$1 (Sharpe −2.73 → −0.88, since 2024 −3.28 → −0.87).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $10 → −$4; MNQ $0.01 → −$2; ES −$8 → −$21; MES −$1 → −$3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 472%; MNQ 48499%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$1,370, 2020 $5,600, 2021 −$8,070, 2022 $17,895, 2023 −$1,265, 2024 −$6,954, 2025 $13,715, 2026 $350; ES 2019 −$4,414, 2020 −$8,209, 2021 $1,682, 2022 −$1,182, 2023 −$2,216, 2024 $507, 2025 $4,091, 2026 −$7,152.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $122,321, $10 a day); two thirds up to 1 ($122,321, $10 a day); most net result a day at 1 contract ($122,321, $10 a day); participation limit: not met even by one contract (67.3% of the entries and 67.2% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $12,337, $0.01 a day); two thirds up to 1 ($12,337, $0.01 a day); most net result a day at 1 contract ($12,337, $0.01 a day); participation limit: not met even by one contract (49.1% of the entries and 48.3% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (31.6% of the entries and 29.9% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (47.4% of the entries and 45.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 20 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 10.0% late there; 22% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 20 ($337 a day, Sharpe 0.53), two thirds up to 20 ($337 a day, Sharpe 0.53); ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −0.13 against −1.68 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.04 and −1.45): on NQ 0.10 over the whole history and 0.04 for 2024-26 (reference set-up: −0.71 and −0.40), on ES −0.30 and 0.31 (−1.83 and −2.87), on MNQ −0.27 and −0.37 (−0.98 and −0.85), on MES −0.33 and −0.20 (−2.47 and −3.32). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $19,901 on NQ and −$16,893 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −1.34 on NQ and −1.22 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.05 and 0.18 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.79. In 79% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PriceSmaPeriod` 134 (the largest value tested); `SlowEmaPeriod` 702 (the largest value tested); `TrendEmaPeriod` 60 (the smallest value tested); `BarMinutes` 1 (the smallest value tested).
- Candidate `s1` scored −0.40. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.35. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored −0.13. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.20 (the study's final choice, `s2`, on the same days 0.05, the reference set-up −0.26); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.34 (the study's final choice, `s2`, on the same days 0.05, the reference set-up −0.26); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.66 (the study's final choice, `s2`, on the same days 0.18, the reference set-up −1.45); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.22 (the study's final choice, `s2`, on the same days 0.18, the reference set-up −1.45). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.68) | −$20 (−0.37 / −0.43; $62,518; −0.55) | −$4 (−0.60 / −0.70; $8,646; −0.92) | −$43 (−1.56 / −3.10; $88,045; −2.35) | −$7 (−2.73 / −3.28; $9,924; −2.89) |
| `s1` (-0.40) | $5 (0.16 / 0.19; $11,610; 0.12) | −$1 (−0.22 / −0.52; $2,137; −0.16) | **−$5 (−0.34 / −0.05; $18,673; −0.39)** | −$1 (−1.05 / −0.40; $2,365; −1.15) |
| `s1b` (-0.35) | $3 (0.10 / −0.09; $11,999; −0.12) | −$0.3 (−0.10 / −0.44; $1,836; −0.08) | **−$4 (−0.31 / 0.17; $17,570; −0.21)** | −$1 (−0.94 / −0.30; $2,231; −1.00) |
| `s2` (-0.13), delivered | $10 (0.25 / 0.22; $14,115; 0.07) | $0.01 (0.00 / −0.03; $1,841; −0.32) | −$8 (−0.51 / −0.19; $17,936; 0.01) | −$1 (−0.88 / −0.87; $1,684; −0.26) |

- Candidate `s1`, what differs from the delivered settings: `FastVwmaPeriod` 6 → 8, `PriceSmaPeriod` 134 → 90, `SlowEmaPeriod` 702 → 468, `TrendEmaPeriod` 60 → 120, bar period (minutes) 1 → 2 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `FastVwmaPeriod` 6 → 8, `PriceSmaPeriod` 134 → 60, `SlowEmaPeriod` 702 → 360, `TrendEmaPeriod` 60 → 120, bar period (minutes) 1 → 2 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 324 sets per market.

First-grid choice: FastVwmaPeriod=8, PriceSmaPeriod=90, SlowEmaPeriod=468, TrendEmaPeriod=120, TrendVwmaPeriod=240, BarMinutes=2 (NQ); FastVwmaPeriod=8, PriceSmaPeriod=90, SlowEmaPeriod=468, TrendEmaPeriod=120, TrendVwmaPeriod=240, BarMinutes=2 (ES).
Bars: [1, 2] -> [1, 2, 3, 4] (upper edge, beyond it).

- FastVwmaPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- PriceSmaPeriod: NQ [90, 112, 134], ES [90, 112, 134] (upper edge, beyond it)
- SlowEmaPeriod: NQ [468, 585, 702], ES [468, 585, 702] (upper edge, beyond it)
- TrendEmaPeriod: NQ [60, 90, 120], ES [60, 90, 120] (lower edge, beyond it)
- TrendVwmaPeriod: NQ [240, 300, 360], ES [240, 300, 360] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b05](../optimized-originals/reviews/b05.md), 2026-11-30 23:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 11, 14. The reviewer on the weight of the evidence (figures as they were on that day): Across 324 settings the delivered neighborhood was −0.39, PBO 44% and joint walk-forward −0.16/−0.72. Four/three years were positive. NQ’s best 5% supplied 1,051% of net. Every market loses at doubled costs, including −$4/−$12 per day on the minis. The author’s favorable one-year results used a different fill resolution.


### `Strategy48c`

*Version:* the author's release.

Subject to its trend and price filters, Strategy48c buys when the high is above the current 180-bar VWMA and the prior close is below it, or sells short when the low is below that average and the prior close is above it. Realized strategy profit determines the quantity used on subsequent entry and exit orders.

- **Entry rule:** All averages use Close. For a long, the 180-bar VWMA is below the 180-bar EMA, which is below the 360-bar EMA, both two and five bars ago. The current high must exceed the current 180-bar VWMA. The prior close must be below the current close, the current 180- and 14-bar VWMAs and the current 90-bar SMA. The high two bars ago must be below the prior bar’s 180-bar VWMA, and the current 90-bar SMA must be below the current 180-bar VWMA. For a short, the 180-bar VWMA is above the 180-bar EMA, which is above the 360-bar EMA, both two and five bars ago. The current low must be below the current 180-bar VWMA. The prior close must exceed the current close, the current 180- and 14-bar VWMAs and the current 90-bar SMA. The low two bars ago must exceed the prior bar’s 180-bar VWMA, the current 90-bar SMA must exceed the current 90-bar VWMA, and the current 180-bar EMA must exceed its prior value. At a qualifying primary bar close the strategy submits EnterLong or EnterShort at market. Every comparison is strict.
- **Exits:** At each eligible primary bar close, a close below Position.AveragePrice triggers ExitLong and a close above it triggers ExitShort. Equality triggers neither price exit. Both are market exits for the current OrderQuantity. The code evaluates the long entry, long exit, short entry and short exit in that order. An opposite entry can reverse an open position because neither entry requires the strategy to be flat. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. There is no standing stop-loss or profit-target order.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The code returns unless BarsInProgress is zero and CurrentBars[0] is at least five. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit entries in each direction. The source specifies no clock window or weekday filter.
- **Size:** OrderQuantity=1 initially. After evaluating that bar’s orders, four separate tests compare cumulative realized strategy profit in account currency with Two_Contract_Minimum=1500, Three_Contract_Minimum=2000, Four_Contract_Minimum=4000 and Five_Contract_Minimum=8000. Strictly exceeding those thresholds sets OrderQuantity to 2, 3, 4 or 5, respectively. When several tests pass, the last assignment wins. If profit falls through a higher tier, a lower qualifying tier can reduce quantity. If none qualifies, quantity keeps its prior value.
- **Documented set-up:** The May 15, 2022 release specifies one-minute NQ bars, one initial contract and four profit thresholds of $1,000, $1,500, $4,000 and $8,000. The source initializes the first two thresholds at $1,500 and $2,000. The July 14 update lists runs with session-close liquidation enabled and disabled. Both appear in September’s table for September 1, 2021 through September 1, 2022 and again in the November 16 table, with size reaching up to five contracts. The author specifies CME US Index Futures ETH trading hours and High order-fill resolution for single-series backtests. The November table labels the fill series as one tick and the session close as 5:00 p.m. Eastern (4:00 p.m. Central). The class has no separate entry window.
- **Needs:** The strategy uses NinjaTrader’s EMA, SMA and VWMA on the primary series. The download includes their source files. It adds no data series and contains no intrabar tick logic.
- **Limits:** The May article describes the two-bars-ago high and low comparisons against the current 180-bar VWMA. The source reads the VWMA one bar ago for both. The article also describes the final long SMA comparison against the 90-bar VWMA, while the source uses the 180-bar VWMA.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:2-5`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:159-201`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:208-223`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:2-5`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:132-135`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:2-5`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:82-84`, `strategies/strategy-48.md:42-46`, `forwardtest/strategy/strategy-48.md:20-22`, `downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Strategies/Strategy48c.cs:28-38`, `downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Strategies/Strategy48c.cs:40-81`, `downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Strategies/Strategy48c.cs:97-125`, `downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Strategies/Strategy48c.cs:127-148`, `downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Strategies/Strategy48c.cs:150-174`, `downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Strategies/Strategy48c.cs:176-203`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:2-5`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:37-41`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:62-64`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:86-89`.

**Files.** [`Strategy48c.cs`](../../downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Strategies/Strategy48c.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Indicators/@EMA.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Indicators/@SMA.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-48c__1wX5sHvdlT1m452qd27Ni9tpgj0Whe7GU/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 3,353 | $118,510 | 0.22 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `Two_Contract_Minimum=1000`, `Three_Contract_Minimum=1500`, `Four_Contract_Minimum=4000`, `Five_Contract_Minimum=8000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `PriceSmaPeriod=90`, `FilterSmaPeriod=90`, `FilterVwmaPeriod=90`, `PreviousBarsAgo=1`, `RecentBarsAgo=2`, `EarlierBarsAgo=5`, `QuantityAtTier1=2`, `QuantityAtTier2=3`, `QuantityAtTier3=4`, `QuantityAtTier4=5`.
- **To know before running it:** Sizes itself: cumulative realized strategy profit sets the quantity for subsequent orders at four thresholds. Needs tick data: reproducing the author’s High one-tick historical fills requires tick history. Entry and exit conditions use minute bars.
- **Comparison with the author's class:** 3,353 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.07 against -1.68 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.17 against -1.45). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy48cOptimized.cs`](../optimized-originals/Strategy48cOptimized.cs), labeled `Strategy48cOptimized`; its defaults are the settings for NQ and MNQ on 1-minute bars. ES and MES: 1-minute bars, the same settings. **On the micros the settings in account currency are one tenth:** MNQ `Two_Contract_Minimum=100`, `Three_Contract_Minimum=150`, `Four_Contract_Minimum=400`, `Five_Contract_Minimum=800`; MES `Two_Contract_Minimum=100`, `Three_Contract_Minimum=150`, `Four_Contract_Minimum=400`, `Five_Contract_Minimum=800` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (469 trades), ES (433 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FastVwmaPeriod` 14 → 6, `PriceSmaPeriod` 90 → 158, `SlowEmaPeriod` 360 → 258, `TrendEmaPeriod` 180 → 81, `TrendVwmaPeriod` 180 → 315.
- **Changed from the reference set-up, ES and MES:** `FastVwmaPeriod` 14 → 6, `PriceSmaPeriod` 90 → 158, `SlowEmaPeriod` 360 → 258, `TrendEmaPeriod` 180 → 81, `TrendVwmaPeriod` 180 → 315.
- **On the micros** these settings are in account currency and are divided by ten: `Two_Contract_Minimum`, `Three_Contract_Minimum`, `Four_Contract_Minimum`, `Five_Contract_Minimum`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 3,320 | −$20 | −0.37 | −0.43 | 0.87 | $62,518 |
| Optimized (delivered) | NQ | 467 | $9 | 0.35 | 0.52 | 1.51 | $8,330 |
| Reference set-up | MNQ | 3,232 | −$4 | −0.60 | −0.70 | 0.79 | $8,646 |
| Optimized (delivered) | MNQ | 385 | $0.2 | 0.10 | 0.08 | 1.12 | $907 |
| Reference set-up | ES | 3,216 | −$43 | −1.56 | −3.10 | 0.60 | $88,045 |
| Optimized (delivered) | ES | 426 | −$3 | −0.30 | 0.18 | 0.77 | $10,259 |
| Reference set-up | MES | 2,059 | −$7 | −2.73 | −3.28 | 0.46 | $9,924 |
| Optimized (delivered) | MES | 275 | −$1 | −0.52 | −0.13 | 0.66 | $819 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$20 → $9 (Sharpe −0.37 → 0.35, since 2024 −0.43 → 0.52); MNQ −$4 → $0.2 (Sharpe −0.60 → 0.10, since 2024 −0.70 → 0.08); ES −$43 → −$3 (Sharpe −1.56 → −0.30, since 2024 −3.10 → 0.18); MES −$7 → −$1 (Sharpe −2.73 → −0.52, since 2024 −3.28 → −0.13).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $9 → $3; MNQ $0.2 → −$1; ES −$3 → −$9; MES −$1 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 299%; MNQ 912%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$1,705, 2020 $4,382, 2021 −$4,065, 2022 $7,875, 2023 −$265, 2024 −$5,230, 2025 $14,565, 2026 $3,330; ES 2019 −$849, 2020 −$763, 2021 −$1,391, 2022 −$2,785, 2023 −$2,295, 2024 −$159, 2025 $5,118, 2026 −$3,008.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $84,651, $9 a day); two thirds up to 2 ($169,311, $13 a day); most net result a day at 3 contracts ($254,031, $14 a day); participation limit: not met even by one contract (62.7% of the entries and 61.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $7,259, $0.2 a day); two thirds up to 1 ($7,259, $0.2 a day); most net result a day at 1 contract ($7,259, $0.2 a day); participation limit: not met even by one contract (48.8% of the entries and 48.3% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (32.9% of the entries and 28.9% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (48.0% of the entries and 44.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 20 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.3% late there; 22% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($63 a day, Sharpe 0.41), two thirds up to 15 ($78 a day, Sharpe 0.27); ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.07 against −1.68 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.17 and −1.45): on NQ 0.11 over the whole history and 0.34 for 2024-26 (reference set-up: −0.71 and −0.40), on ES −0.13 and 0.36 (−1.83 and −2.87), on MNQ −0.06 and −0.15 (−0.98 and −0.85), on MES −0.12 and 0.23 (−2.47 and −3.32). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$6,131 on ES and −$740 on MES, against $18,887 on NQ and $441 on MNQ. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.00 on NQ and −0.24 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.16 and −0.14 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.62. In 62% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Candidate `s1` scored −0.50. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.27. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.07. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.35 (the study's final choice, `s2`, on the same days 0.16, the reference set-up −0.26); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.00 (the study's final choice, `s2`, on the same days 0.16, the reference set-up −0.26); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.32 (the study's final choice, `s2`, on the same days −0.14, the reference set-up −1.45); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.24 (the study's final choice, `s2`, on the same days −0.14, the reference set-up −1.45). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-1.68) | −$20 (−0.37 / −0.43; $62,518; −0.55) | −$4 (−0.60 / −0.70; $8,646; −0.92) | −$43 (−1.56 / −3.10; $88,045; −2.35) | −$7 (−2.73 / −3.28; $9,924; −2.89) |
| `s1` (-0.50) | −$8 (−0.39 / −0.15; $22,562; −0.39) | −$2 (−0.84 / −1.37; $3,424; −1.29) | −$8 (−0.53 / −0.04; $20,706; −0.06) | −$1 (−0.88 / −0.64; $1,747; −0.24) |
| `s1b` (-0.27) | −$8 (−0.29 / 0.13; $24,912; −0.16) | −$2 (−0.56 / −0.52; $3,173; −0.65) | −$12 (−0.74 / −0.31; $28,173; −0.19) | −$1 (−0.84 / −0.38; $2,166; −0.07) |
| `s2` (0.07), delivered | $9 (0.35 / 0.52; $8,330; 0.23) | $0.2 (0.10 / 0.08; $907; −0.11) | −$3 (−0.30 / 0.18; $10,259; 0.12) | −$1 (−0.52 / −0.13; $819; 0.05) |

- Candidate `s1`, what differs from the delivered settings: `FastVwmaPeriod` 6 → 8, `PriceSmaPeriod` 158 → 126, `TrendEmaPeriod` 81 → 108, `TrendVwmaPeriod` 315 → 252 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `FastVwmaPeriod` 6 → 14, `PriceSmaPeriod` 158 → 90, `SlowEmaPeriod` 258 → 462, `TrendEmaPeriod` 81 → 108, `TrendVwmaPeriod` 315 → 252 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 324 sets per market.

First-grid choice: FastVwmaPeriod=8, PriceSmaPeriod=126, SlowEmaPeriod=258, TrendEmaPeriod=108, TrendVwmaPeriod=252, BarMinutes=1 (NQ); FastVwmaPeriod=8, PriceSmaPeriod=126, SlowEmaPeriod=258, TrendEmaPeriod=108, TrendVwmaPeriod=252, BarMinutes=1 (ES).
Bars: [1, 2] -> [1, 2] (lower edge, beyond it).

- FastVwmaPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- PriceSmaPeriod: NQ [126, 158, 190], ES [126, 158, 190] (upper edge, beyond it)
- SlowEmaPeriod: NQ [130, 194, 258], ES [130, 194, 258] (lower edge, beyond it)
- TrendEmaPeriod: NQ [54, 81, 108], ES [54, 81, 108] (lower edge, beyond it)
- TrendVwmaPeriod: NQ [252, 315, 378], ES [252, 315, 378] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 486.

</details>

- **Independent review** ([b06](../optimized-originals/reviews/b06.md), 2026-11-30 23:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 11, 12; corrected or answered since: 1. The reviewer on the weight of the evidence (figures as they were on that day): Across 324 settings the neighborhood scores −0.45, annual selection −0.57/−0.82 and overfitting 144/252. Only one/two years were profitable. All four full-period results lose money. Doubling costs leaves −$25/−$27 on the minis.


### `Strategy48d`

*Version:* the author's release.

Strategy 48d uses the ordering of volume-weighted and exponential moving averages on two prior bars to qualify a move through the current 180-bar VWMA. It submits limit orders at offsets from the bid or ask and sets the quantity for later orders from realized cumulative profit.

- **Entry rule:** Evaluate at the close of the primary bar. For a long, VWMA(180) < EMA(180) < EMA(360) on both the bar two bars ago and the bar five bars ago. The current high must exceed the current VWMA(180). The previous close must be below the current close, VWMA(180), VWMA(14) and first SMA(90). The high two bars ago must be below the previous bar’s VWMA(180), and the current second SMA(90) must be below the current VWMA(180). Submit a buy limit for OrderQuantity at the current bid plus BidLimit ticks. For a short, VWMA(180) > EMA(180) > EMA(360) at both historical bars. The current low must be below the current VWMA(180). The previous close must be above the current close, VWMA(180), VWMA(14) and first SMA(90). The low two bars ago must be above the previous bar’s VWMA(180), the current second SMA(90) must exceed the current VWMA(90), and the current EMA(180) must exceed its previous value. Submit a sell-short limit for OrderQuantity at the current ask plus AskLimit ticks.
- **Exits:** On a bar close strictly below Position.AveragePrice, the code requests a long exit for OrderQuantity at the current ask plus AskLimit ticks. On a close strictly above Position.AveragePrice, it requests a short exit for DefaultQuantity at the current bid plus BidLimit ticks. Both exits are limit orders. Equality triggers neither exit condition. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The source sets no separate stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The bar update requires BarsInProgress to be zero and CurrentBars[0] to be at least five. The native minimum is BarsRequiredToTrade=20. There is no clock, weekday or explicit position-side filter. IsFillLimitOnTouch=false.
- **Size:** OrderQuantity=1 initially. After the entry and exit checks on each eligible bar, four independent checks compare realized cumulative strategy profit in currency to Two_Contract_Minimum=1500, Three_Contract_Minimum=2000, Four_Contract_Minimum=4000 and Five_Contract_Minimum=8000. A strict excess assigns OrderQuantity to 2, 3, 4 or 5 in that order. The last qualifying assignment governs future orders. If none qualifies, the last quantity persists. Both entries and the long exit use OrderQuantity. The short exit reads NinjaTrader’s DefaultQuantity.
- **Documented set-up:** The May 15, 2022 release lists one-minute NQ bars and one starting contract. It describes 48d as combining 48a’s bid and ask offsets of −6 and +7 ticks with 48c’s profit thresholds of $1,000, $1,500, $4,000 and $8,000. The 48d table row disables exit on session close. The September 14 portfolio table repeats that choice for September 1, 2021 through September 1, 2022, with size reaching up to five contracts. The November 16 table repeats the September row. Its general 5 p.m. Eastern autoclose is 4 p.m. Central and the 48d row explicitly disables it. Source defaults include BidLimit=0, AskLimit=0, Two_Contract_Minimum=1500, Three_Contract_Minimum=2000 and IsExitOnSessionCloseStrategy=true. The author specifies CME US Index Futures ETH trading hours and High order-fill resolution on one-tick data for single-series backtests. The class has no separate entry window.
- **Needs:** All indicators use the close of the primary series. NinjaTrader supplies three VWMA instances with periods 180, 14 and 90, two EMA instances with periods 180 and 360, and two SMA references configured for 90 bars. The class reads the primary bid and ask for limit prices. The class adds no data series or custom indicator and calculates on bar close. Its source default is OrderFillResolution=OrderFillResolution.Standard. The published High fill test requires one-tick history for fills.
- **Limits:** The release describes current-bar VWMA comparisons for the high or low two bars ago. The source compares them to the previous bar’s VWMA(180). The release describes a 90-bar VWMA for the long SMA filter, while the source uses VWMA(180) on the long side and VWMA(90) on the short side. A price-exit signal only requests a limit order. As size increases, the short exit can request fewer contracts than the position holds.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:2-5`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:163-188`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:198-223`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:271-273`, `strategies/strategy-48.md:47-51`, `forwardtest/strategy/strategy-48.md:20-22`, `downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Strategies/Strategy48d.cs:25-38`, `downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Strategies/Strategy48d.cs:40-83`, `downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Strategies/Strategy48d.cs:84-106`, `downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Strategies/Strategy48d.cs:107-149`, `downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Strategies/Strategy48d.cs:152-176`, `downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Strategies/Strategy48d.cs:178-214`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:45-49`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:2-5`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:78-84`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:2-5`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:39-39`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:62-64`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:86-89`.

**Files.** [`Strategy48d.cs`](../../downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Strategies/Strategy48d.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Indicators/@EMA.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Indicators/@SMA.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-48d__1ACzes1sBNeQQ3Z_EggyCh73EaDu5yNy6/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 6,847 | -$133,570 | -0.32 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `Two_Contract_Minimum=1000`, `Three_Contract_Minimum=1500`, `Four_Contract_Minimum=4000`, `Five_Contract_Minimum=8000`, `BidLimit=-6`, `AskLimit=7`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `PriceSmaPeriod=90`, `FilterSmaPeriod=90`, `FilterVwmaPeriod=90`, `PreviousBarsAgo=1`, `RecentBarsAgo=2`, `EarlierBarsAgo=5`, `QuantityAtTier1=2`, `QuantityAtTier2=3`, `QuantityAtTier3=4`, `QuantityAtTier4=5`.
- **To know before running it:** Sizes itself: realized cumulative strategy profit above each of four thresholds sets future order quantity; pin all four tier quantities to one in study runs. Needs tick data: reproducing the author's High fill resolution requires historical one-tick data for limit fills.
- **Comparison with the author's class:** 4,224 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score -0.02 against -0.44 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -0.02 against -0.32). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy48dOptimized.cs`](../optimized-originals/Strategy48dOptimized.cs), labeled `Strategy48dOptimized`; its defaults are the settings for NQ and MNQ on 1-minute bars. ES and MES: 1-minute bars, and set `BidLimit=0`, `AskLimit=3`. **On the micros the settings in account currency are one tenth:** MNQ `Two_Contract_Minimum=100`, `Three_Contract_Minimum=150`, `Four_Contract_Minimum=400`, `Five_Contract_Minimum=800`; MES `Two_Contract_Minimum=100`, `Three_Contract_Minimum=150`, `Four_Contract_Minimum=400`, `Five_Contract_Minimum=800` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `BidLimit`, `AskLimit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1105 trades), ES (1317 trades).
- **First search:** 4 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 144 of the 144 parameter sets of the 2 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `AskLimit` 7 → 17, `BidLimit` -6 → -1, `TrendEmaPeriod` 180 → 252, `TrendVwmaPeriod` 180 → 252.
- **Changed from the reference set-up, ES and MES:** `AskLimit` 7 → 3, `BidLimit` -6 → 0, `TrendEmaPeriod` 180 → 252, `TrendVwmaPeriod` 180 → 252.
- **On the micros** these settings are in account currency and are divided by ten: `Two_Contract_Minimum`, `Three_Contract_Minimum`, `Four_Contract_Minimum`, `Five_Contract_Minimum`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,658 | $10 | 0.18 | −0.28 | 1.08 | $50,640 |
| Optimized (delivered) | NQ | 1,025 | $10 | 0.14 | −0.51 | 1.07 | $44,152 |
| Reference set-up | MNQ | 1,761 | $4 | 0.57 | 0.71 | 1.31 | $2,204 |
| Optimized (delivered) | MNQ | 1,119 | $0.3 | 0.04 | −0.43 | 1.02 | $3,309 |
| Reference set-up | ES | 483 | −$21 | −0.70 | −1.49 | 0.71 | $66,515 |
| Optimized (delivered) | ES | 1,300 | −$17 | −0.57 | −0.43 | 0.80 | $36,133 |
| Reference set-up | MES | 361 | −$3 | −1.11 | −2.47 | 0.57 | $3,799 |
| Optimized (delivered) | MES | 884 | −$2 | −0.63 | −0.53 | 0.78 | $2,642 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $10 → $10 (Sharpe 0.18 → 0.14, since 2024 −0.28 → −0.51); MNQ $4 → $0.3 (Sharpe 0.57 → 0.04, since 2024 0.71 → −0.43); ES −$21 → −$17 (Sharpe −0.70 → −0.57, since 2024 −1.49 → −0.43); MES −$3 → −$2 (Sharpe −1.11 → −0.63, since 2024 −2.47 → −0.53). **On MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ, MNQ.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $10 → $6; MNQ $0.3 → −$1; ES −$17 → −$20; MES −$2 → −$3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 839%; MNQ 2985%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $7,158, 2020 $6,748, 2021 −$4,200, 2022 $32,685, 2023 $3,130, 2024 $12,035, 2025 −$19,155, 2026 −$18,480; ES 2019 $582, 2020 −$6,705, 2021 −$8,478, 2022 −$7,695, 2023 −$563, 2024 $21,287, 2025 −$15,140, 2026 −$17,565.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $977,530, $42 a day); two thirds up to 6 ($1,142,999, $43 a day); most net result a day at 6 contracts ($1,142,999, $43 a day); participation limit: not met even by one contract (0.0% of the entries and 96.9% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (0.0% of the entries and 100.0% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (0.0% of the entries and 50.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (0.0% of the entries and 100.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores −0.02 against −0.44 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.02 and −0.32): on NQ 0.41 over the whole history and −0.25 for 2024-26 (reference set-up: 0.39 and 0.13), on ES −0.27 and 0.03 (−0.26 and −1.54), on MNQ 0.27 and −0.21 (0.61 and 0.69), on MES −0.19 and 0.01 (−0.81 and −2.75). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $19,920 on NQ and −$34,275 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.47 on NQ and −0.12 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.38 and −0.22 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `AskLimit` 17 (the largest value tested); `BidLimit` -1 (the largest value tested); `TrendEmaPeriod` 252 (the largest value tested); `TrendVwmaPeriod` 252 (the largest value tested).
- Candidate `s1` scored −0.13. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` (delivered) scored −0.02. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.34 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.38, the reference set-up 0.39); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.47 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.38, the reference set-up 0.39); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.90 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.22, the reference set-up −0.78); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.12 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.22, the reference set-up −0.78). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.44) | $10 (0.18 / −0.28; $50,640; 0.26) | **$4 (0.57 / 0.71; $2,204; 0.65)** | −$21 (−0.70 / −1.49; $66,515; −0.90) | −$3 (−1.11 / −2.47; $3,799; −1.78) |
| `s1` (-0.13) | **$23 (0.34 / −0.00; $48,178; 0.43)** | **$2 (0.31 / 0.08; $2,970; 0.24)** | −$11 (−0.30 / −0.75; $36,758; −0.19) | −$5 (−1.63 / −1.56; $6,960; −1.00) |
| `s1b` (-0.02), delivered | $10 (0.14 / −0.51; $44,152; 0.08) | $0.3 (0.04 / −0.43; $3,309; 0.03) | −$17 (−0.57 / −0.43; $36,133; −0.12) | −$2 (−0.63 / −0.53; $2,642; −0.09) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `TrendEmaPeriod` 252 → 180, `TrendVwmaPeriod` 252 → 180 (on every market).
- **On MNQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 360 sets per market.

First-grid choice: AskLimit=17, BidLimit=-1, TrendEmaPeriod=180, TrendVwmaPeriod=180, BarMinutes=1 (NQ); AskLimit=3, BidLimit=0, TrendEmaPeriod=180, TrendVwmaPeriod=180, BarMinutes=1 (ES).
Bars: [1, 2] -> [1, 2] (lower edge, beyond it).

- AskLimit: NQ [17, 21, 25], ES [3, 4, 5] (upper edge, beyond it)
- BidLimit: NQ [-1, 4, 9], ES [0, 1, 2] (upper edge, beyond it)
- TrendEmaPeriod: NQ [144, 180, 216], ES [144, 180, 216] (refined: half-gaps)
- TrendVwmaPeriod: NQ [144, 180, 216], ES [144, 180, 216] (refined: half-gaps)

Sets per market per bar period: 81; per market: 162.

</details>

- **Independent review** ([b11](../optimized-originals/reviews/b11.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 6, 7, 8, 9; corrected or answered since: 3, 6, 7, 8, 9. The reviewer on the weight of the evidence (figures as they were on that day): All 360 grid results per mini and all 12 final/reference files match 48a. The selected neighborhood scored −0.08. Under the limit replay, five/eight NQ years and two/eight ES years gained. The best 5% supplied 838% of NQ net. Doubled costs leave $6.49/−$20.03. The study supplies no performance test of the author’s sizing ladder at these settings.


### `Strategy48a`

*Version:* the author's release.

Strategy 48a uses limit orders to trade moves back across VWMA(180), comparing the current high or low and the previous close with that average after two earlier bars show the required ordering of three averages. A close on the losing side of the position’s average price triggers a limit exit, and the class enables the session-close exit by default.

- **Entry rule:** All comparisons are strict and use the primary series at bar close. For a long, VWMA(180) must be below EMA(180) and EMA(180) below EMA(360) both two and five bars ago. The current high must exceed the current VWMA(180). The previous close must be below the current VWMA(180), current close, current VWMA(14) and current SMA(90). The high two bars ago must be below the previous bar's VWMA(180), and current SMA(90) must be below current VWMA(180). The buy limit is the current bid plus Bidlimit times TickSize. For a short, VWMA(180) must be above EMA(180) and EMA(180) above EMA(360) both two and five bars ago. The current low must be below the current VWMA(180). The previous close must exceed the current VWMA(180), current close, current VWMA(14) and current SMA(90). The low two bars ago must exceed the previous bar's VWMA(180), current SMA(90) must exceed current VWMA(90), and current EMA(180) must exceed its previous value. The sell-short limit is the current ask plus Asklimit times TickSize.
- **Exits:** When the current close is strictly below Position.AveragePrice, the strategy calls ExitLongLimit at the current ask plus Asklimit times TickSize. When the current close is strictly above Position.AveragePrice, it calls ExitShortLimit at the current bid plus Bidlimit times TickSize. Equality triggers neither exit. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The source defines no price stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The method returns for secondary-series updates and while the primary bar index is below five. The source has no clock window, weekday gate or daily loss limit. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Size:** Entries and explicit exits use DefaultQuantity converted to an integer. The release specifies one NQ contract.
- **Documented set-up:** The May 15, 2022 release specifies one NQ contract on one-minute bars with the bid limit six ticks below the bid and the ask limit seven ticks above the ask. The release's command list calls for exiting on session close. Its separate 48a table row explicitly disables that exit. The September 14 and November 16 tables repeat the 48a row for September 1, 2021 through September 1, 2022. Their 5 p.m. Eastern session close is 4 p.m. Central. The source defaults are Bidlimit=0, Asklimit=0 and IsExitOnSessionCloseStrategy=true. The author specifies CME US Index Futures ETH trading hours and High order-fill resolution on tick data for single-series backtests. The class has no separate entry window.
- **Needs:** The strategy uses built-in VWMA, EMA and SMA indicators on closing prices, and reads the primary series' current bid and ask for limit prices. The source adds no other data series or tick stream.
- **Limits:** The release's command list describes comparing the high or low two bars ago with the current VWMA(180). The code compares it with the previous bar's VWMA(180). The published long filter compares SMA(90) with VWMA(90), whereas the class compares the current SMA(90) with VWMA(180) for longs and VWMA(90) for shorts. IsFillLimitOnTouch=false. A limit-order signal can go unfilled.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:2-5`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:159-189`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:190-206`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:259-265`, `strategies/strategy-48.md:37-41`, `forwardtest/strategy/strategy-48.md:20-22`, `downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Strategies/Strategy48a.cs:25-36`, `downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Strategies/Strategy48a.cs:38-66`, `downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Strategies/Strategy48a.cs:68-89`, `downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Strategies/Strategy48a.cs:92-119`, `downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Strategies/Strategy48a.cs:122-145`, `downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Strategies/Strategy48a.cs:147-159`, `content/strategy-descriptions/2022-05-15-automated-trading-strategy-48/index.md:45-49`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:78-84`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:4-4`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:37-41`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:62-64`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:82-84`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:86-89`.

**Files.** [`Strategy48a.cs`](../../downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Strategies/Strategy48a.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Indicators/@EMA.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Indicators/@SMA.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-48a__1uACNxsrm5CkbESCSiIVE9PwhSHGi7ZuL/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 3,063 | -$58,050 | -0.59 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 1-minute bars; `Bidlimit=-6`, `Asklimit=7`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `PriceSmaPeriod=90`, `FilterSmaPeriod=90`, `FilterVwmaPeriod=90`, `PreviousBarsAgo=1`, `RecentBarsAgo=2`, `EarlierBarsAgo=5`.
- **To know before running it:** Needs tick data: reproducing the author's High order-fill resolution on one-tick history. The strategy evaluates its signals on primary minute-bar closes.
- **Comparison with the author's class:** 1,818 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score -0.02 against -0.44 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -0.02 against -0.32). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy48aOptimized.cs`](../optimized-originals/Strategy48aOptimized.cs), labeled `Strategy48aOptimized`; its defaults are the settings for NQ and MNQ on 1-minute bars. ES and MES: 1-minute bars, and set `Bidlimit=0`, `Asklimit=3`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `Bidlimit`, `Asklimit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1105 trades), ES (1317 trades).
- **First search:** 4 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 144 of the 144 parameter sets of the 2 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `Asklimit` 7 → 17, `Bidlimit` -6 → -1, `TrendEmaPeriod` 180 → 252, `TrendVwmaPeriod` 180 → 252.
- **Changed from the reference set-up, ES and MES:** `Asklimit` 7 → 3, `Bidlimit` -6 → 0, `TrendEmaPeriod` 180 → 252, `TrendVwmaPeriod` 180 → 252.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,658 | $10 | 0.18 | −0.28 | 1.08 | $50,640 |
| Optimized (delivered) | NQ | 1,025 | $10 | 0.14 | −0.51 | 1.07 | $44,152 |
| Reference set-up | MNQ | 1,761 | $4 | 0.57 | 0.71 | 1.31 | $2,204 |
| Optimized (delivered) | MNQ | 1,119 | $0.3 | 0.04 | −0.43 | 1.02 | $3,309 |
| Reference set-up | ES | 483 | −$21 | −0.70 | −1.49 | 0.71 | $66,515 |
| Optimized (delivered) | ES | 1,300 | −$17 | −0.57 | −0.43 | 0.80 | $36,133 |
| Reference set-up | MES | 361 | −$3 | −1.11 | −2.47 | 0.57 | $3,799 |
| Optimized (delivered) | MES | 884 | −$2 | −0.63 | −0.53 | 0.78 | $2,642 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $10 → $10 (Sharpe 0.18 → 0.14, since 2024 −0.28 → −0.51); MNQ $4 → $0.3 (Sharpe 0.57 → 0.04, since 2024 0.71 → −0.43); ES −$21 → −$17 (Sharpe −0.70 → −0.57, since 2024 −1.49 → −0.43); MES −$3 → −$2 (Sharpe −1.11 → −0.63, since 2024 −2.47 → −0.53). **On MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ, MNQ.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $10 → $6; MNQ $0.3 → −$1; ES −$17 → −$20; MES −$2 → −$3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 839%; MNQ 2985%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $7,158, 2020 $6,748, 2021 −$4,200, 2022 $32,685, 2023 $3,130, 2024 $12,035, 2025 −$19,155, 2026 −$18,480; ES 2019 $582, 2020 −$6,705, 2021 −$8,478, 2022 −$7,695, 2023 −$563, 2024 $21,287, 2025 −$15,140, 2026 −$17,565.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $977,530, $42 a day); two thirds up to 6 ($1,142,999, $43 a day); most net result a day at 6 contracts ($1,142,999, $43 a day); participation limit: not met even by one contract (0.0% of the entries and 96.9% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (0.0% of the entries and 100.0% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (0.0% of the entries and 50.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (0.0% of the entries and 100.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores −0.02 against −0.44 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.02 and −0.32): on NQ 0.41 over the whole history and −0.25 for 2024-26 (reference set-up: 0.39 and 0.13), on ES −0.27 and 0.03 (−0.26 and −1.54), on MNQ 0.27 and −0.21 (0.61 and 0.69), on MES −0.19 and 0.01 (−0.81 and −2.75). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $19,920 on NQ and −$34,275 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.47 on NQ and −0.12 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.38 and −0.22 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `Asklimit` 17 (the largest value tested); `Bidlimit` -1 (the largest value tested); `TrendEmaPeriod` 252 (the largest value tested); `TrendVwmaPeriod` 252 (the largest value tested).
- Candidate `s1` scored −0.13. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` (delivered) scored −0.02. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.34 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.38, the reference set-up 0.39); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.47 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.38, the reference set-up 0.39); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.90 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.22, the reference set-up −0.78); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.12 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.22, the reference set-up −0.78). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.44) | $10 (0.18 / −0.28; $50,640; 0.26) | **$4 (0.57 / 0.71; $2,204; 0.65)** | −$21 (−0.70 / −1.49; $66,515; −0.90) | −$3 (−1.11 / −2.47; $3,799; −1.78) |
| `s1` (-0.13) | **$23 (0.34 / −0.00; $48,178; 0.43)** | **$2 (0.31 / 0.08; $2,970; 0.24)** | −$11 (−0.30 / −0.75; $36,758; −0.19) | −$5 (−1.63 / −1.56; $6,960; −1.00) |
| `s1b` (-0.02), delivered | $10 (0.14 / −0.51; $44,152; 0.08) | $0.3 (0.04 / −0.43; $3,309; 0.03) | −$17 (−0.57 / −0.43; $36,133; −0.12) | −$2 (−0.63 / −0.53; $2,642; −0.09) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `TrendEmaPeriod` 252 → 180, `TrendVwmaPeriod` 252 → 180 (on every market).
- **On MNQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 360 sets per market.

First-grid choice: Asklimit=17, Bidlimit=-1, TrendEmaPeriod=180, TrendVwmaPeriod=180, BarMinutes=1 (NQ); Asklimit=3, Bidlimit=0, TrendEmaPeriod=180, TrendVwmaPeriod=180, BarMinutes=1 (ES).
Bars: [1, 2] -> [1, 2] (lower edge, beyond it).

- Asklimit: NQ [17, 21, 25], ES [3, 4, 5] (upper edge, beyond it)
- Bidlimit: NQ [-1, 4, 9], ES [0, 1, 2] (upper edge, beyond it)
- TrendEmaPeriod: NQ [144, 180, 216], ES [144, 180, 216] (refined: half-gaps)
- TrendVwmaPeriod: NQ [144, 180, 216], ES [144, 180, 216] (refined: half-gaps)

Sets per market per bar period: 81; per market: 162.

</details>

- **Independent review** ([b11](../optimized-originals/reviews/b11.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 6, 7, 8; corrected or answered since: 3, 6, 7, 8. The reviewer on the weight of the evidence (figures as they were on that day): This is the same 360-set one-contract experiment as 48d. Walk-forward was 0.47/−0.12. One delivered NQ trade lasted **175 days**, crossed contract rolls and earned $24,480 gross. Limit queues, roll execution and the small NQ margin over the reference matter more here than a second class name.
