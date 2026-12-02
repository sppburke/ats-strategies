# Strategy 46: the author's open-source classes

Written 2026-12-01 20:36 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-46.md`](../../strategies/strategy-46.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy46`

*Version:* the author's release.

Strategy46 takes long positions during five spring-to-summer windows drawn from the author's Nasdaq-100 event study. It checks calendar dates on primary bar closes and relies on the platform's session-close exit.

- **Entry rule:** With Calculate=Calculate.OnBarClose, each of five independent conditions compares Times[0][0].Date with March 17 and July 21 in its own year (2022, 2021, 2020, 2019 or 2018). Both boundaries are inclusive. On each qualifying close it calls EnterLong(Convert.ToInt32(DefaultQuantity), "") to request a market entry. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit repeated requests while long.
- **Exits:** IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 configure the native session-close exit. Reaching the end of a date window stops new entries. The class issues no explicit exit, stop, target, trailing order, short entry or reversal.
- **Filters and limits:** BarsInProgress must equal 0, and CurrentBars[0] must be at least 1. BarsRequiredToTrade=20. Beyond the five date windows the class has no weekday, intraday clock, price or P&L condition.
- **Size:** Each entry passes DefaultQuantity converted to an integer. The release specifies one NQ contract. The class has no quantity property or size adjustments.
- **Documented set-up:** The April 1, 2022 release specifies one NQ contract on 36-range bars during March 17 through July 21 of 2018–2022. It describes entering at the start of each session and exiting at the close or 45 minutes earlier. The accompanying results sheet lists a 5:00 p.m. Eastern autoclose (4:00 p.m. Central) and a one-tick secondary series for fills. The source first needs a qualifying bar close and sets ExitOnSessionCloseSeconds=30. The May and July portfolio updates list minute-bar trials across markets. Their selected results tables omit Strategy46.
- **Needs:** The primary series supplies bar-close timestamps. The class adds no data series, calls no indicator and requests no tick stream. Reconstructing the published 36-range chart requires tick data.
- **Limits:** The release’s command bullets use strict comparisons and give July 12 as the end date, while its narrative and the source use July 21. The code includes both boundary dates and submits no entry request on a bar dated after July 21, 2022. It reads the calendar date stamped on the current bar and contains no mechanism to repeat the dates in later years.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-46.md:23-38`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:67-85`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:162-200`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:276-278`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:71-73`, `content/newsletter/2022-05-09-may-2022-update-simulation-envy/index.md:139-159`, `content/newsletter/2022-05-16-may-2022-update-volatility-is-king/index.md:140-158`, `content/the-mudder-report/2023-10-03-the-mudder-report-40-forward-test/index.md:73-78`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-70`, `downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/src/Strategies/Strategy46.cs:25-58`, `downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/src/Strategies/Strategy46.cs:60-103`, `content/newsletter/2022-07-14-automated-trading-strategies-july/index.md:71-101`.

**Files.** [`Strategy46.cs`](../../downloads/gdrive/copy-of-strategy-46__173BdXAPZ4E0dNhw51lrZbyA9cqr9aUbI/src/Strategies/Strategy46.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | Autoclose at 5:00pm (EST) | $133,800 | 1.50 | -$21,990 | 364 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:71` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 |  |  |  | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Range bars); no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `SeasonStartMonth=3`, `SeasonStartDay=17`, `SeasonEndMonth=7`, `SeasonEndDay=21`.
- **To know before running it:** Documented on Range bars. Needs tick data: the published 36-range chart and the author’s High one-tick fills require historical ticks. Local ticks start in late November 2025, after all five windows. The study uses minute bars and High one-minute fills. Trades only on dates written into the code.
- **Comparison with the author's class:** 364 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.22 against 0.13 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.28 against 0.22). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy46Optimized.cs`](../optimized-originals/Strategy46Optimized.cs), labeled `Strategy46Optimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (440 trades), ES (440 trades).
- **First search:** 6 of its 10 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 1,512 of the 1,512 parameter sets of the 4 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `SeasonEndDay` 21 → 15, `SeasonEndMonth` 7 → 8, `SeasonStartDay` 17 → 15.
- **Changed from the reference set-up, ES and MES:** `SeasonEndDay` 21 → 15, `SeasonEndMonth` 7 → 8, `SeasonStartDay` 17 → 15.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 364 | $40 | 0.42 | 0.00 | 1.19 | $81,975 |
| Optimized (delivered) | NQ | 440 | $63 | 0.61 | 0.00 | 1.26 | $81,975 |
| Reference set-up | MNQ | 306 | $4 | 0.42 | 0.00 | 1.20 | $8,266 |
| Optimized (delivered) | MNQ | 381 | $6 | 0.61 | 0.00 | 1.27 | $8,266 |
| Reference set-up | ES | 364 | $24 | 0.39 | 0.00 | 1.18 | $48,585 |
| Optimized (delivered) | ES | 440 | $40 | 0.60 | 0.00 | 1.26 | $48,585 |
| Reference set-up | MES | 91 | −$2 | −0.31 | 0.00 | 0.83 | $4,966 |
| Optimized (delivered) | MES | 110 | $1 | 0.10 | 0.00 | 1.06 | $4,966 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $40 → $63 (Sharpe 0.42 → 0.61, since 2024 0.00 → 0.00); MNQ $4 → $6 (Sharpe 0.42 → 0.61, since 2024 0.00 → 0.00); ES $24 → $40 (Sharpe 0.39 → 0.60, since 2024 0.00 → 0.00); MES −$2 → $1 (Sharpe −0.31 → 0.10, since 2024 0.00 → 0.00).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $63 → $56; MNQ $6 → $5; ES $40 → $33; MES $1 → $0.2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 130%; MNQ 124%; ES 141%; MES 464%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $4,970, 2020 $75,805, 2021 $34,065, 2022 $13,805, 2023 $0, 2024 $0, 2025 $0, 2026 $0; ES 2019 $3,112, 2020 $46,742, 2021 $21,757, 2022 $9,037, 2023 $0, 2024 $0, 2025 $0, 2026 $0.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $1,310,445, $228 a day); two thirds up to 19 ($6,221,257, $806 a day); most net result a day at 56 contracts ($18,333,290, $1,291 a day); participation limit: not met even by one contract (100.0% of the entries and 98.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $99,287, $18 a day); two thirds up to 18 ($595,398, $77 a day); most net result a day at 52 contracts ($1,720,355, $121 a day); participation limit: not met even by one contract (98.4% of the entries and 99.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $1,266,988, $216 a day); two thirds up to 40 ($8,438,823, $1,057 a day); most net result a day at 128 contracts ($26,986,796, $1,797 a day); participation limit: not met even by one contract (56.8% of the entries and 1.8% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $17,968, $1 a day); two thirds up to 5 ($89,840, $2 a day); most net result a day at 11 contracts ($197,652, $2 a day); participation limit: not met even by one contract (51.8% of the entries and 18.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.0% late there; 47% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($402 a day, Sharpe 0.84), two thirds up to 6 ($402 a day, Sharpe 0.84); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 2.8% late there; 28% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 100 ($2,504 a day, Sharpe 0.76), two thirds up to 100 ($2,504 a day, Sharpe 0.76).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.22 against 0.13 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.28 and 0.22): on NQ 0.59 over the whole history and 0.00 for 2024-26 (reference set-up: 0.51 and 0.00), on ES 0.51 and 0.00 (0.37 and 0.00), on MNQ 0.57 and 0.00 (0.52 and 0.00), on MES 0.06 and 0.00 (−0.40 and 0.00). **This strategy stops trading in the back-test:** the delivered version enters its last trade on NQ on 2022-08-15 and on ES on 2022-08-15; the reference set-up enters its last trade on NQ on 2022-07-21 and on ES on 2022-07-21 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.10 on NQ and −0.08 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.39 and 0.42 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `SeasonEndMonth` 8 (the largest value tested); `SeasonStartDay` 15 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.22. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.21. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.20. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.10 (the study's final choice, `s1`, on the same days 0.39, the reference set-up 0.07); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.10 (the study's final choice, `s1`, on the same days 0.39, the reference set-up 0.07); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.08 (the study's final choice, `s1`, on the same days 0.42, the reference set-up 0.04); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.08 (the study's final choice, `s1`, on the same days 0.42, the reference set-up 0.04). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.13) | $40 (0.42 / 0.00; $81,975; 0.26) | $4 (0.42 / 0.00; $8,266; 0.26) | $24 (0.39 / 0.00; $48,585; 0.18) | −$2 (−0.31 / 0.00; $4,966; −0.20) |
| `s1` (0.22), delivered | $63 (0.61 / 0.00; $81,975; 0.29) | $6 (0.61 / 0.00; $8,266; 0.29) | $40 (0.60 / 0.00; $48,585; 0.26) | $1 (0.10 / 0.00; $4,966; 0.03) |
| `s1b` (0.21) | $62 (0.60 / 0.00; $81,965; 0.28) | $7 (0.68 / 0.00; $7,618; 0.30) | $38 (0.58 / 0.00; $48,823; 0.24) | $0.4 (0.08 / 0.00; $4,972; 0.02) |
| `s2` (0.20) | $58 (0.53 / 0.00; $82,305; 0.29) | $5 (0.48 / 0.00; $8,294; 0.25) | $37 (0.51 / 0.00; $48,623; 0.26) | $0.2 (0.04 / 0.00; $4,966; 0.00) |

- Candidate `s1b`, what differs from the delivered settings: `SeasonEndDay` 15 → 13, bar period (minutes) 30 → 27 (on every market).
- Candidate `s2`, what differs from the delivered settings: `SeasonStartDay` 15 → 11, bar period (minutes) 30 → 28 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1890 sets per market.

First-grid choice: SeasonEndDay=15, SeasonEndMonth=8, SeasonStartDay=15, SeasonStartMonth=3, BarMinutes=30 (NQ); SeasonEndDay=15, SeasonEndMonth=8, SeasonStartDay=15, SeasonStartMonth=3, BarMinutes=30 (ES).
Bars: [27, 30, 36, 45, 60] -> [27, 28, 30, 32, 33, 36] (refined: half-gaps (neighbours and midpoints)).

- SeasonEndDay: NQ [14, 15, 16], ES [14, 15, 16] (refined: half-gaps)
- SeasonEndMonth: NQ [8, 10, 12], ES [8, 10, 12] (upper edge, beyond it)
- SeasonStartDay: NQ [7, 11, 15], ES [7, 11, 15] (lower edge, beyond it)
- SeasonStartMonth: NQ [2, 3, 4], ES [2, 3, 4] (refined: half-gaps)

Sets per market per bar period: 81; per market: 486.

</details>

- **Independent review** ([b14](../optimized-originals/reviews/b14.md), 2026-12-01 04:17; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 12, 14; corrected or answered since: 6, 12, 14. The reviewer on the weight of the evidence (figures as they were on that day): The 1,890 sets produced a 0.276 winner and 0.236 neighbourhood. Doubled costs leave $56/$33 a day, top-5% shares 130%/141%. The **96 entries per mini after the April 1, 2022 release lost $22,810/$10,655 net**. The first was April 3 and the last August 15. All 2023–26 results are zero by construction.


### `Strategy46c`

*Version:* the author's release.

Strategy 46c buys Fridays in two seasonal windows during 2017, 2019 and 2021. Primary bar timestamps supply the entire signal, and the platform’s session-close exit is enabled.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy reads Times[0][0].Date and Times[0][0].DayOfWeek on the primary series. Each completed Friday bar dated March 17 through July 21 inclusive, or October 1 through October 31 inclusive, in any of the three listed years calls EnterLong with the default quantity and an empty signal name. This is a market entry. There is no short entry.
- **Exits:** For each listed year, the March–July ExitLong branch requires a non-Friday whose date is simultaneously at or before March 17 and at or after July 21 of that year. This condition is impossible. Each October branch calls ExitLong at every non-Friday bar close strictly after its October 31 cutoff, with no upper date limit. These market exits pass the default quantity and empty signal and entry names. The native session exit uses IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. There is no price stop or target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBars[0] must be at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. These managed entry settings cap same-direction entries even though each qualifying bar submits an entry request.
- **Size:** Entry and explicit exit calls use Convert.ToInt32(DefaultQuantity). The release describes one NQ contract for the strategy family.
- **Documented set-up:** The 2022 results sheet lists a five-year NQ test using 36-range bars for 46c. Its row gives no exact start or end date. Its common header specifies a 17:00 Eastern auto-close (16:00 Central) and a secondary one-tick series. The release describes odd-year October Fridays for 46c. The archived code also includes the March–July Friday window. The 46c row gives no intraday entry hour. The source does not say which trading-hours template supplied the session close.
- **Needs:** The class reads the primary series on bar close, calls no indicator and adds no series. Reconstructing the published 36-range bars requires tick history. The class sets OrderFillResolution=OrderFillResolution.Standard. The results sheet specifies secondary one-tick data, and the author’s general Analyzer instructions specify High order fill resolution using ticks.
- **Limits:** The year list ends in 2021, so entry logic cannot reach later odd years. The October 2017 exit condition can remain true on non-Fridays during the 2019 and 2021 windows. An October 2023 follow-up reports an inaccurate data pull for Strategy 46 generally. It does not identify a correction to the 46c download. The calendar tests read the platform bar timestamp. With the Central test-machine clock, bars from 23:00 to midnight fall on the preceding calendar date relative to the author’s Eastern clock.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-46.md:7-16`, `strategies/strategy-46.md:32-38`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:2-5`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:195-200`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:270-278`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:324-326`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:73-73`, `downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs:25-60`, `downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs:62-98`, `downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs:100-129`, `downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs:131-163`, `forwardtest/README.md:11-11`, `forwardtest/book.csv:1-257`, `content/the-mudder-report/2023-10-03-the-mudder-report-40-forward-test/index.md:74-78`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:79-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`.

**Files.** [`Strategy46c.cs`](../../downloads/gdrive/copy-of-strategy-46c__1uFsu939wegWAR_m6ZOaRYit7WMYegKeE/src/Strategies/Strategy46c.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | Autoclose at 5:00pm (EST) | $28,010 | 2.13 | -$4,160 | 48 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:73` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 |  |  |  | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Range bars); no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MarchStartDay=17`, `JulyEndDay=21`, `OctoberStartDay=1`, `OctoberEndDay=31`.
- **To know before running it:** Documented on Range bars. Trades only on dates written into the code. Needs tick data: reconstructing the published NQ 36-range bars. Author used one-tick fills; study uses one-minute fills. No entry dates after publication. MES excluded: available history begins after the last entry window. Release describes October Fridays only, and the source also trades March–July Fridays. Friday and date filters read Central bar timestamps, with Eastern dates advancing at 23:00 Central.
- **Comparison with the author's class:** 44 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.47 against 0.25 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ and ES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.46 against 0.24). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy46cOptimized.cs`](../optimized-originals/Strategy46cOptimized.cs), labeled `Strategy46cOptimized`; its defaults are the settings for NQ and MNQ on 100-minute bars. ES: 100-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (47 trades), ES (47 trades).
- **First search:** 4 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 360 of the 360 parameter sets of the 2 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `JulyEndDay` 21 → 14, `MarchStartDay` 17 → 1, bar period (minutes) 30 → 100.
- **Changed from the reference set-up, ES:** `JulyEndDay` 21 → 14, `MarchStartDay` 17 → 1, bar period (minutes) 30 → 100.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 44 | $11 | 0.59 | 0.00 | 1.92 | $4,085 |
| Optimized (delivered) | NQ | 47 | $20 | 0.97 | 0.00 | 3.16 | $4,140 |
| Reference set-up | MNQ | 34 | $1 | 0.65 | 0.00 | 2.24 | $408 |
| Optimized (delivered) | MNQ | 34 | $2 | 1.01 | 0.00 | 4.12 | $412 |
| Reference set-up | ES | 44 | $9 | 0.67 | 0.00 | 2.15 | $3,730 |
| Optimized (delivered) | ES | 47 | $15 | 1.04 | 0.00 | 3.71 | $3,793 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $11 → $20 (Sharpe 0.59 → 0.97, since 2024 0.00 → 0.00); MNQ $1 → $2 (Sharpe 0.65 → 1.01, since 2024 0.00 → 0.00); ES $9 → $15 (Sharpe 0.67 → 1.04, since 2024 0.00 → 0.00).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $20 → $19; MNQ $2 → $2; ES $15 → $14.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 35%; MNQ 25%; ES 34%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $8,580, 2020 $0, 2021 $31,495, 2022 $0, 2023 $0, 2024 $0, 2025 $0, 2026 $0; ES 2019 $7,797, 2020 $0, 2021 $21,967, 2022 $0, 2023 $0, 2024 $0, 2025 $0, 2026 $0.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 29 contracts (capital about $1,833,480, $506 a day); two thirds up to 150 or more (the largest size searched) ($9,293,532, $2,092 a day); the net result a day still grows at 150 contracts, the largest size searched ($9,293,532, $2,092 a day); participation limit: not met even by one contract (100.0% of the entries and 97.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 21 contracts (capital about $128,757, $37 a day); two thirds up to 148 ($889,221, $189 a day); the net result a day still grows at 150 contracts, the largest size searched ($901,171, $190 a day); participation limit: not met even by one contract (100.0% of the entries and 97.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 95 contracts (capital about $4,169,279, $1,229 a day); two thirds up to 150 or more (the largest size searched) ($6,552,257, $1,868 a day); the net result a day still grows at 150 contracts, the largest size searched ($6,552,257, $1,868 a day); participation limit: not met even by one contract (38.3% of the entries and 0.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 2 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.1% late there; 85% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($33 a day, Sharpe 0.87), two thirds up to 2 ($33 a day, Sharpe 0.87); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.3% late there; 38% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 100 ($718 a day, Sharpe 1.09), two thirds up to 100 ($718 a day, Sharpe 1.09).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.47 against 0.25 for the reference set-up (mean over NQ, MNQ and ES; over NQ and ES alone 0.46 and 0.24): on NQ 0.89 over the whole history and 0.00 for 2024-26 (reference set-up: 0.44 and 0.00), on ES 0.95 and 0.00 (0.53 and 0.00), on MNQ 0.97 and 0.00 (0.48 and 0.00). **This strategy stops trading in the back-test:** the delivered version enters its last trade on NQ on 2021-10-29 and on ES on 2021-10-29; the reference set-up enters its last trade on NQ on 2021-10-29 and on ES on 2021-10-29 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.81 on NQ and 0.75 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.93 and 0.85 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.44. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.38. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.47. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.81 (the study's final choice, `s2`, on the same days 0.93, the reference set-up 0.61); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.81 (the study's final choice, `s2`, on the same days 0.93, the reference set-up 0.61); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.85 (the study's final choice, `s2`, on the same days 0.85, the reference set-up 0.56); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.75 (the study's final choice, `s2`, on the same days 0.85, the reference set-up 0.56). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.
- Not run with the delivered settings: MES (its season ends before the MES data here begin (2021-12-01)).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ and ES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES |
|---|---:|---:|---:|
| reference set-up (0.25) | $11 (0.59 / 0.00; $4,085; 0.22) | $1 (0.65 / 0.00; $408; 0.24) | $9 (0.67 / 0.00; $3,730; 0.27) |
| `s1` (0.44) | $17 (0.87 / 0.00; $4,165; 0.41) | $2 (0.91 / 0.00; $417; 0.45) | $14 (0.99 / 0.00; $3,730; 0.45) |
| `s1b` (0.38) | $14 (0.74 / 0.00; $4,085; 0.35) | $1 (0.78 / 0.00; $408; 0.38) | $11 (0.87 / 0.00; $3,730; 0.39) |
| `s2` (0.47), delivered | $20 (0.97 / 0.00; $4,140; 0.45) | $2 (1.01 / 0.00; $412; 0.49) | $15 (1.04 / 0.00; $3,793; 0.47) |

- Candidate `s1`, what differs from the delivered settings: `MarchStartDay` 1 → 3, bar period (minutes) 100 → 50 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `JulyEndDay` 14 → 7, `MarchStartDay` 1 → 3, bar period (minutes) 100 → 30 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 540 sets per market.

First-grid choice: JulyEndDay=14, MarchStartDay=3, OctoberEndDay=31, OctoberStartDay=1, BarMinutes=50 (NQ); JulyEndDay=14, MarchStartDay=3, OctoberEndDay=31, OctoberStartDay=1, BarMinutes=50 (ES).
Bars: [18, 30, 50] -> [30, 50, 62, 74] (upper edge, beyond it).

- JulyEndDay: NQ [10, 14, 18], ES [10, 14, 18] (refined: half-gaps)
- MarchStartDay: NQ [1, 2, 3], ES [1, 2, 3] (lower edge, beyond it)
- OctoberEndDay: NQ [31], ES [31] (fixed at the chosen value: there is no valid value beyond the edge)
- OctoberStartDay: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)

Sets per market per bar period: 9; per market: 36.

Extension (2026-12-01 13:16 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (74 minutes), so the bar periods [85, 100, 118, 148] are added with the same sets; the study and the choice are made again on the whole second grid (8 bar periods, 72 sets per market).

</details>

- **Independent review** ([b14](../optimized-originals/reviews/b14.md), 2026-12-01 04:17; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 8, 12; corrected or answered since: 6, 8, 12. The reviewer on the weight of the evidence (figures as they were on that day): Only 177/540 sets qualified. The winner scored 0.428, neighbourhood 0.383. All 46 delivered trades on each mini preceded publication. The six-year joint walk-forward’s 19 trades per mini were all in 2021. The top 5% supplied 39%/37%, and doubled costs leave $16/$13 a day on the historical calendar. The last entry was October 29, 2021.


### `Strategy46e`

*Version:* the author's release.

Strategy 46e buys during calendar windows derived from an election-cycle study of the Nasdaq-100. It holds long during eligible sessions and uses the platform to exit at session close.

- **Entry rule:** At the close of each eligible primary bar, the strategy submits a long market entry for Convert.ToInt32(DefaultQuantity) with an empty signal name. It compares the platform calendar date of Times[0][0] to both boundaries inclusively. In 2018 the window is April 1 through August 31. In 2019 the windows are March 17 through June 30, August 1 through 31 and October 1 through 31. In 2020 the window is March 17 through August 31. In 2021 the windows are March 17 through July 21 and October 1 through 31. In 2022 the windows are April 1 through June 30 and August 1 through 31.
- **Exits:** The class sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. Passing the last eligible date blocks further entry requests. The code issues no explicit exit, stop or target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The code skips secondary updates and returns when CurrentBars[0] < 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no weekday, time-of-day or price filter.
- **Size:** Every entry uses Convert.ToInt32(DefaultQuantity). The published setup uses one NQ contract.
- **Documented set-up:** The April 1, 2022 release specifies 36-range bars and one NQ contract. The author gives two choices for exiting each session, at the close or 45 minutes earlier. The results sheet labels its automatic close as 5 p.m. Eastern (4 p.m. Central). The source selects the session-close exit and exposes no strategy-specific inputs.
- **Needs:** The class reads the primary series on bar close and calls no indicator. The published 36-range chart requires tick history. The results sheet specifies a secondary one-tick series. The author’s general backtest instructions use tick data for High fill resolution. The class defaults to OrderFillResolution=OrderFillResolution.Standard and has no AddDataSeries call.
- **Limits:** The release describes strict date comparisons and gives July 12 for the 2021 spring window. The source includes both endpoints and runs through July 21 that year. The release narrative says the 2022 strategy starts April 1, and the source accepts that date. The printed command requires a date after April 1. The final eligible date is August 31, 2022. The code contains no rule to generate windows for later cycles. In October 2023 the author reported an inaccurate data pull for the Strategy 46 family without identifying a revised 46e download.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-46.md:25-38`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:2-5`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:83-85`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:202-210`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:212-257`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:77-77`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:270-270`, `content/strategy-descriptions/2022-04-01-automated-trading-strategy-46/index.md:254-264`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:71-73`, `downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs:28-58`, `downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs:60-93`, `downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs:96-131`, `forwardtest/book.csv:1-257`, `content/the-mudder-report/2023-10-03-the-mudder-report-40-forward-test/index.md:74-78`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:79-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`.

**Files.** [`Strategy46e.cs`](../../downloads/gdrive/copy-of-strategy-46e__1_zH3BYvzd-FNMYlGzUAfsZJTujtQjAx8/src/Strategies/Strategy46e.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | Autoclose at 5:00pm (EST) | $201,975 | 1.62 | -$21,990 | 466 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:72` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 |  |  |  | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Range bars); no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MarchStartDay=17`, `AprilStartDay=1`, `JuneEndDay=30`, `JulyEndDay=21`, `AugustStartDay=1`, `AugustEndDay=31`, `OctoberStartDay=1`, `OctoberEndDay=31`.
- **To know before running it:** Study set-up differs from the comparison set-up: the study implements the strict calendar-date bounds in the published 46e commands, including a final eligible date of July 11 in the 2021 spring window. Parity uses the inclusive dates in the source, including July 21. Documented on Range bars. Trades only on dates written into the code. Needs tick data: reconstructing the published NQ 36-range bars. Author used one-tick fills; study uses one-minute fills. MES history overlaps only the April–June and August 2022 entry windows. Calendar dates use the Central platform clock: 23:00 through 23:59 Central is already the next Eastern date, and the class has no intraday offset for historical date boundaries.
- **Comparison with the author's class:** 444 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.16 against 0.10 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.32 against 0.25). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy46eOptimized.cs`](../optimized-originals/Strategy46eOptimized.cs), labeled `Strategy46eOptimized`; its defaults are the settings for NQ and MNQ on 27-minute bars. ES and MES: 27-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (408 trades), ES (408 trades).
- **First search:** 7 of its 10 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 1,152 of the 1,152 parameter sets of the 3 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Reference set-up of the study:** the author's published set-up, expressed through settings that this copy exposes (`MarchStartDay=18`, `AprilStartDay=2`, `JuneEndDay=29`, `JulyEndDay=11`, `AugustStartDay=2`, `AugustEndDay=30`, `OctoberStartDay=2`, `OctoberEndDay=30`; clock times in US Central). The author's class as downloaded cannot be set to it; the comparison of trade lists was made at the class's own defaults.
- **Changed from the reference set-up, NQ and MNQ:** `AugustEndDay` 30 → 31, `JuneEndDay` 29 → 30, `OctoberEndDay` 30 → 31, `AprilStartDay` 2 → 3, `AugustStartDay` 2 → 3, `MarchStartDay` 18 → 26, `OctoberStartDay` 2 → 3, bar period (minutes) 30 → 27.
- **Changed from the reference set-up, ES and MES:** `AugustEndDay` 30 → 31, `JuneEndDay` 29 → 30, `OctoberEndDay` 30 → 31, `AprilStartDay` 2 → 3, `AugustStartDay` 2 → 3, `MarchStartDay` 18 → 26, `OctoberStartDay` 2 → 3, bar period (minutes) 30 → 27.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 423 | $43 | 0.43 | 0.00 | 1.18 | $82,330 |
| Optimized (delivered) | NQ | 408 | $48 | 0.49 | 0.00 | 1.21 | $81,230 |
| Reference set-up | MNQ | 366 | $4 | 0.43 | 0.00 | 1.18 | $8,300 |
| Optimized (delivered) | MNQ | 354 | $5 | 0.52 | 0.00 | 1.23 | $7,546 |
| Reference set-up | ES | 423 | $28 | 0.43 | 0.00 | 1.18 | $46,603 |
| Optimized (delivered) | ES | 408 | $32 | 0.51 | 0.00 | 1.22 | $46,828 |
| Reference set-up | MES | 85 | −$4 | −0.67 | 0.00 | 0.65 | $4,764 |
| Optimized (delivered) | MES | 86 | −$3 | −0.62 | 0.00 | 0.67 | $4,770 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $43 → $48 (Sharpe 0.43 → 0.49, since 2024 0.00 → 0.00); MNQ $4 → $5 (Sharpe 0.43 → 0.52, since 2024 0.00 → 0.00); ES $28 → $32 (Sharpe 0.43 → 0.51, since 2024 0.00 → 0.00); MES −$4 → −$3 (Sharpe −0.67 → −0.62, since 2024 0.00 → 0.00).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $48 → $41; MNQ $5 → $4; ES $32 → $26; MES −$3 → −$4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 149%; MNQ 131%; ES 154%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $21,725, 2020 $96,775, 2021 $52,305, 2022 −$73,455, 2023 $0, 2024 $0, 2025 $0, 2026 $0; ES 2019 $18,420, 2020 $57,922, 2021 $29,747, 2022 −$41,093, 2023 $0, 2024 $0, 2025 $0, 2026 $0.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $923,031, $131 a day); two thirds up to 15 ($4,613,535, $479 a day); most net result a day at 41 contracts ($12,609,827, $737 a day); participation limit: not met even by one contract (100.0% of the entries and 99.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $92,810, $14 a day); two thirds up to 15 ($463,582, $51 a day); most net result a day at 42 contracts ($1,297,228, $78 a day); participation limit: not met even by one contract (100.0% of the entries and 99.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $994,561, $145 a day); two thirds up to 31 ($6,158,372, $664 a day); most net result a day at 98 contracts ($19,444,853, $1,121 a day); participation limit: not met even by one contract (82.4% of the entries and 1.5% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (100.0% of the entries and 18.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.8% late there; 51% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 5 ($252 a day, Sharpe 0.65), two thirds up to 5 ($252 a day, Sharpe 0.65); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 3.0% late there; 28% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 100 ($1,855 a day, Sharpe 0.63), two thirds up to 100 ($1,855 a day, Sharpe 0.63).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.16 against 0.10 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.32 and 0.25): on NQ 0.68 over the whole history and 0.00 for 2024-26 (reference set-up: 0.56 and 0.00), on ES 0.61 and 0.00 (0.44 and 0.00), on MNQ 0.71 and 0.00 (0.59 and 0.00), on MES −0.70 and 0.00 (−0.75 and 0.00). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$4,231 on MES, against $97,350 on NQ, $9,815 on MNQ and $64,997 on ES. **This strategy stops trading in the back-test:** the delivered version enters its last trade on NQ on 2022-08-31 and on ES on 2022-08-31; the reference set-up enters its last trade on NQ on 2022-08-30 and on ES on 2022-08-30 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.07 on NQ and −0.04 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.01 and −0.01 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.85. In 85% of the 241 half/half splits (of 252) in which the rule could choose of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MarchStartDay` 26 (the largest value tested).
- Candidate `s1` scored 0.13. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.13. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.16. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.14 (the study's final choice, `s2`, on the same days −0.01, the reference set-up −0.08); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.07 (the study's final choice, `s2`, on the same days −0.01, the reference set-up −0.08); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.04 (the study's final choice, `s2`, on the same days −0.01, the reference set-up −0.07); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.04 (the study's final choice, `s2`, on the same days −0.01, the reference set-up −0.07). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.10) | $43 (0.43 / 0.00; $82,330; 0.28) | $4 (0.43 / 0.00; $8,300; 0.29) | $28 (0.43 / 0.00; $46,603; 0.22) | −$4 (−0.67 / 0.00; $4,764; −0.37) |
| `s1` (0.13) | $47 (0.47 / 0.00; $81,230; 0.31) | $5 (0.50 / 0.00; $7,546; 0.32) | $31 (0.48 / 0.00; $46,828; 0.25) | −$3 (−0.63 / 0.00; $4,770; −0.35) |
| `s1b` (0.13) | $48 (0.48 / 0.00; $81,230; 0.31) | $5 (0.50 / 0.00; $7,546; 0.32) | $32 (0.49 / 0.00; $46,828; 0.25) | −$3 (−0.63 / 0.00; $4,770; −0.35) |
| `s2` (0.16), delivered | $48 (0.49 / 0.00; $81,230; 0.34) | $5 (0.52 / 0.00; $7,546; 0.36) | $32 (0.51 / 0.00; $46,828; 0.30) | −$3 (−0.62 / 0.00; $4,770; −0.35) |

- Candidate `s1`, what differs from the delivered settings: `AprilStartDay` 3 → 2, `AugustStartDay` 3 → 2, `MarchStartDay` 26 → 18, `OctoberStartDay` 3 → 2 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `AprilStartDay` 3 → 1, `AugustStartDay` 3 → 2, `MarchStartDay` 26 → 18, `OctoberStartDay` 3 → 1 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1920 sets per market.

First-grid choice: AprilStartDay=2, AugustEndDay=31, AugustStartDay=2, JulyEndDay=11, JuneEndDay=30, MarchStartDay=18, OctoberEndDay=31, OctoberStartDay=2, BarMinutes=27 (NQ); AprilStartDay=2, AugustEndDay=31, AugustStartDay=2, JulyEndDay=11, JuneEndDay=30, MarchStartDay=18, OctoberEndDay=31, OctoberStartDay=2, BarMinutes=27 (ES).
Bars: [27, 30, 36, 42, 50] -> [13, 20, 27, 30] (lower edge, beyond it).

- AprilStartDay: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- AugustEndDay: NQ [31], ES [31] (fixed at the chosen value: there is no valid value beyond the edge)
- AugustStartDay: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- JulyEndDay: NQ [5, 8, 11], ES [5, 8, 11] (lower edge, beyond it)
- JuneEndDay: NQ [30], ES [30] (fixed at the chosen value: there is no valid value beyond the edge)
- MarchStartDay: NQ [18, 22, 26], ES [18, 22, 26] (upper edge, beyond it)
- OctoberEndDay: NQ [31], ES [31] (fixed at the chosen value: there is no valid value beyond the edge)
- OctoberStartDay: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b14](../optimized-originals/reviews/b14.md), 2026-12-01 04:17; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 8, 12, 14; corrected or answered since: 6, 8, 12, 14. The reviewer on the weight of the evidence (figures as they were on that day): The 1,920 sets gave a 0.281 winner and 0.274 neighbourhood. Joint walk-forward was −0.12/−0.12. The 87 entries per mini after publication lost **$73,030/$41,322.50 net**. The top 5% supplied 160%/171%. Doubled costs leave $40/$25 a day across the full sample, with no entries after August 31, 2022.
