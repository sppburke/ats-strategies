# Strategy 35: the author's open-source classes

Written 2026-12-01 20:35 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-35.md`](../../strategies/strategy-35.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 35 | NQ | Observe | armed | 4 | 2 | 50 | 0.84 | -$485 | -$121 | -$3,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 127). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy35`

*Version:* the author's release.

At each primary bar close, Strategy35 checks two crossovers and a volume comparison on its added NQ range bars. A long or short market entry requires all three conditions for that side, and an opposing entry reverses the position.

- **Entry rule:** For a long, CrossAbove(MACD1.Default, MACD1.Avg, 1) and CrossAbove(DoubleStochastics1, RSS1, 1) must both be true, and VOL1[0] must be strictly greater than VOL1[1] * Vol7. For a short, both CrossBelow tests must be true with the same one-bar lookback, and VOL1[0] must be strictly less than VOL1[1] * Vol7. Equality in the volume comparison produces neither entry. All four indicators use Closes[1]. The strategy submits EnterLong or EnterShort at the primary bar-close callback.
- **Exits:** An opposite managed market entry can reverse the position. There is no explicit stop, profit target or timed exit. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The published setup turns the native session-close exit off.
- **Filters and limits:** Calculate=Calculate.OnBarClose. BarsInProgress must be 0, and CurrentBars[0] and CurrentBars[1] must both be at least 1. BarsRequiredToTrade=20. Vol7=1 by default with an integer minimum of 1. No day, time-of-day or P&L filter appears in the signal.
- **Size:** Each market entry passes Convert.ToInt32(DefaultQuantity) with an empty signal name. The class leaves the quantity value to the platform. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit same-direction entries.
- **Documented set-up:** The October 13, 2021 release specifies an NQ 669-tick primary, a 36-range series for the volume condition, one-bar crossover lookbacks, MACD(12, 26, 9), DoubleStochastics(10), RSS(10, 40, 5) and no exit on close. On November 27, 2021 the author also reported optimizing Strategy 35 on GC. Its GC table shows 333-tick bars and disables the session-close exit. The January 19, 2022 portfolio update reaffirmed the 669-tick setup. The NQ row for March 1, 2021 through March 1, 2022 repeats 669 ticks and no exit on close. The post, marked updated April 7, 2023, says embedded 36-range bars changed to 3,600 ticks. The archived class still loads 36-range bars. The 2026 forward-test row gives no bar size or session window.
- **Needs:** The archived strategy adds 36-range Last bars for NQ 09-21 and passes Closes[1] to NinjaTrader MACD, DoubleStochastics, RSS and VOL. RSS uses its first two settings for the EMA spread and its third for the RSI of that spread. The release bundle includes NinjaTrader indicator sources. Historical range bars and the documented tick primary require tick data.
- **Limits:** The author says the unusual 669-tick period was discovered by accident and published the strategy with that qualification. The release mentions 3,600-tick volume in the entry text as well as a 36-range series in the setup. The executable statements use the 36-range series for all four indicators and compare volume directly to the preceding bar times Vol7.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-35.md:19-25`, `strategies/strategy-35.md:30-50`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:2-5`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:43-53`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:55-79`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:46-50`, `content/ats-research/2022-01-19-automated-trading-strategies-january/index.md:108-114`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:42-42`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:42-42`, `content/ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md:190-196`, `forwardtest/book.csv:127-127`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:25-61`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:62-74`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:77-109`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Indicators/@RSS.cs:49-51`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Indicators/@RSS.cs:57-72`.

**Files.** [`Strategy35.cs`](../../downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 669 tick | 2021-03-01 to 2022-03-01 | $51,625 | 1.16 | -$103,190 | 236 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:42` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 669 | 2026-08-13 to 2026-11-13 | 133 | -$31,435 | -1.16 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 09-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); `Vol7=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssRsiPeriod=5`, `MacdCrossLookback=1`, `OscillatorCrossLookback=1`, `VolumeLookback=1`.
- **To know before running it:** Documented on Tick bars. The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: both the documented 669-tick primary and the added 36-range bars require historical ticks. The November 2026 audit found tick history on the test machine only from late November 2025, so earlier minute-primary study runs also require additional ticks.
- **Comparison with the author's class:** 25 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.46 against -0.11 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.77 against -0.09). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-11-25 or later:** the delivered version makes 34 on NQ and 24 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy35Optimized.cs`](../optimized-originals/Strategy35Optimized.cs), labeled `Strategy35Optimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (34 trades), ES (24 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 2, `MacdSlowPeriod` 26 → 42, `RssRsiPeriod` 5 → 3.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 2, `MacdSlowPeriod` 26 → 42, `RssRsiPeriod` 5 → 3.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 25 | $7 | 0.04 | 0.07 | 1.02 | $125,415 |
| Optimized (delivered) | NQ | 34 | $110 | 0.70 | 1.16 | 1.41 | $67,681 |
| Reference set-up | MNQ | 25 | −$4 | −0.25 | −0.41 | 0.88 | $11,880 |
| Optimized (delivered) | MNQ | 25 | $4 | 0.21 | 0.34 | 1.11 | $7,377 |
| Reference set-up | ES | 13 | −$15 | −0.22 | −0.36 | 0.90 | $50,832 |
| Optimized (delivered) | ES | 24 | $41 | 0.60 | 0.99 | 1.34 | $22,623 |
| Reference set-up | MES | 16 | $2 | 0.27 | 0.35 | 1.12 | $3,302 |
| Optimized (delivered) | MES | 18 | −$1 | −0.12 | −0.16 | 0.95 | $7,650 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $7 → $110 (Sharpe 0.04 → 0.70, since 2024 0.07 → 1.16); MNQ −$4 → $4 (Sharpe −0.25 → 0.21, since 2024 −0.41 → 0.34); ES −$15 → $41 (Sharpe −0.22 → 0.60, since 2024 −0.36 → 0.99); MES $2 → −$1 (Sharpe 0.27 → −0.12, since 2024 0.35 → −0.16). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $110 → $109; MNQ $4 → $4; ES $41 → $41; MES −$1 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 52%; MNQ 108%; ES 57%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$14,045, 2026 $237,110; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$17,087, 2026 $100,742.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 139 contracts (capital about $68,959,711, $13,687 a day); two thirds up to 150 or more (the largest size searched) ($74,413,371, $14,699 a day); the net result a day still grows at 150 contracts, the largest size searched ($74,413,371, $14,699 a day); participation limit: not met even by one contract (50.0% of the entries and 47.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 74 contracts (capital about $3,965,803, $237 a day); two thirds up to 150 or more (the largest size searched) ($8,036,973, $455 a day); the net result a day still grows at 150 contracts, the largest size searched ($8,036,973, $455 a day); participation limit: up to 1 contract (8.0% of the entries and 8.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 150 or more (the largest size searched) contracts (capital about $32,433,226, $5,745 a day); two thirds up to 150 or more (the largest size searched) ($32,433,226, $5,745 a day); the net result a day still grows at 150 contracts, the largest size searched ($32,433,226, $5,745 a day); participation limit: not met even by one contract (16.7% of the entries and 16.7% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (16.7% of the entries and 11.1% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-11-25 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.5% late there; 86% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($680 a day, Sharpe 0.74), two thirds up to 8 ($752 a day, Sharpe 0.64); ES: at least nine tenths of the executed exits on time up to 40 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.3% late there; 88% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 20 ($736 a day, Sharpe 0.56), two thirds up to 40 ($948 a day, Sharpe 0.43).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.46 against −0.11 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.77 and −0.09): on NQ 0.66 over the whole history and 1.09 for 2024-26 (reference set-up: 0.05 and 0.08), on ES 0.51 and 0.85 (−0.19 and −0.32), on MNQ 0.30 and 0.49 (−0.29 and −0.47), on MES −0.09 and −0.12 (0.11 and 0.14). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$1,293 on MES, against $223,065 on NQ, $6,947 on MNQ and $83,655 on ES. **All of its trades fall on 2025-11-25 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DoubleStochasticsPeriod` 2 (the smallest value tested).
- Candidate `s1` scored 0.28. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.07. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.46. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- The author ran it on 669-tick bars; the study's 30-minute bars are a stand-in.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.11) | $7 (0.04 / 0.07; $125,415; 0.07) | −$4 (−0.25 / −0.41; $11,880; −0.38) | −$15 (−0.22 / −0.36; $50,832; −0.26) | **$2 (0.27 / 0.35; $3,302; 0.13)** |
| `s1` (0.28) | $112 (0.69 / 1.15; $74,000; 0.84) | **$7 (0.43 / 0.69; $14,109; 0.57)** | −$18 (−0.27 / −0.44; $72,493; −0.23) | −$1 (−0.14 / −0.18; $4,750; −0.05) |
| `s1b` (-0.07) | $41 (0.25 / 0.42; $126,311; 0.28) | −$6 (−0.35 / −0.57; $17,012; −0.57) | $28 (0.40 / 0.66; $36,184; 0.38) | −$4 (−0.42 / −0.55; $7,515; −0.38) |
| `s2` (0.46), delivered | $110 (0.70 / 1.16; $67,681; 0.87) | $4 (0.21 / 0.34; $7,377; 0.39) | $41 (0.60 / 0.99; $22,623; 0.68) | −$1 (−0.12 / −0.16; $7,650; −0.11) |

- Candidate `s1`, what differs from the delivered settings: `DoubleStochasticsPeriod` 2 → 6, `MacdSlowPeriod` 42 → 34, bar period (minutes) 30 → 18 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `DoubleStochasticsPeriod` 2 → 6, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 42 → 34, `RssRsiPeriod` 3 → 7, bar period (minutes) 30 → 18 (on every market).
- **On MES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: DoubleStochasticsPeriod=6, MacdFastPeriod=12, MacdSlowPeriod=34, RssRsiPeriod=3, Vol7=1, BarMinutes=18 (NQ); DoubleStochasticsPeriod=6, MacdFastPeriod=12, MacdSlowPeriod=34, RssRsiPeriod=3, Vol7=1, BarMinutes=18 (ES).
Bars: [18, 30, 42] -> [10, 14, 18, 30] (lower edge, beyond it).

- DoubleStochasticsPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- MacdFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- MacdSlowPeriod: NQ [34, 42, 50], ES [34, 42, 50] (upper edge, beyond it)
- RssRsiPeriod: NQ [1, 2, 3], ES [1, 2, 3] (lower edge, beyond it)
- Vol7: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)

Sets per market per bar period: 81; per market: 324.

</details>

- **Independent review** ([b16](../optimized-originals/reviews/b16.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): no finding concerns this class alone. The reviewer on the weight of the evidence (figures as they were on that day): Of 486 sets, 60 qualified at three trades per year. The winning neighborhood scored 0.275. NQ went from −$10,221 in 2025 to +$237,569 in 2026, with 59% of net from the best 5%. Doubled costs leave +$111/day NQ and −$19 ES. Every book fails immediate one-contract participation.
- **Independent review** ([b20](../optimized-originals/reviews/b20.md), 2026-12-01 08:50; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 8, 9; corrected or answered since: 4, 8, 9. The reviewer on the weight of the evidence (figures as they were on that day): Of 486 sets, 116 qualified. Seven neighbors spanned −0.24 to 1.14 and 128/252 splits fell below median. NQ lost $10,221 in 2025 and made $237,569 in 2026. The best 5% supplied 59% of its net. Doubled costs leave $110.64 on NQ and −$18.74 on ES. The 34 and 35 grids both allow rising volume to pass the short filter at `Vol7=2`; both deliveries use 1.
