# Strategy 73: the author's open-source classes

Written 2026-12-01 20:35 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-73.md`](../../strategies/strategy-73.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy732019to2020`

*Version:* the author's release.

This long-only strategy buys during selected months of the 2019–2020 US presidential election cycle. Some orders depend on the weekday, and the requested number of contracts varies with the calendar.

- **Entry rule:** Calculate=Calculate.OnBarClose. Each independent condition compares the primary bar's Times[0][0].Date with inclusive start and end dates (>= and <=). In October 2019 every bar qualifies, with further branches for Thursday and Wednesday. In November–December 2019 only Wednesday and Thursday qualify. In April–June, July–August and November–December 2020 every bar qualifies, with a separate Monday branch in each interval. Each matching branch calls EnterLong with an empty signal name to submit a market buy when the signal bar closes. The general branch precedes the weekday branch in overlapping windows.
- **Exits:** In State.Configure, SetStopLoss configures a stop-market order SL ticks from entry with the simulated-stop argument false. SetProfitTarget configures a limit order TP ticks from entry. Both use an empty from-entry signal. The defaults are SL=1000, TP=1000 and StopTargetHandling=StopTargetHandling.PerEntryExecution. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 select the native session-close behavior on intraday bars. A calendar interval ending does not itself send an exit.
- **Filters and limits:** OnBarUpdate returns when BarsInProgress != 0 or CurrentBars[0] < 1. BarsRequiredToTrade=1, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The strategy tests dates and weekdays in the primary bar timestamp and has no time-of-day or position check before an entry call.
- **Size:** In October 2019 the general buy uses Convert.ToInt32(DefaultQuantity). Wednesday and Thursday each have their own buy request for three and five contracts respectively through December 2019. The 2020 general and additional Monday requests are one and two contracts in April–June, three and five in July–August, and two and three in November–December. These are independent requests subject to the one-entry-per-direction limit. They do not specify an additive filled position.
- **Documented set-up:** The October 2, 2023 release specifies daily bars, US Equities ETH trading hours, and October 1, 2019 through December 31, 2020 for this backtest. The equity-futures tables include NQ 12-23 and ES 12-23. The author describes two exit configurations, a limited target with an unlimited stop and a limited target with a limited stop. The futures tables omit numeric distances. The published historical Strategy Builder tabs show TP=1000 and SL=1000 as default tick distances. For the separate 100-share stock tests, the sheets list a 1,000-tick target with a 1,000,000-tick stop for The Martingale and 5,000 ticks on both sides for The Natural. The same post permits a minute chart to enforce end-of-day exits, without specifying a minute period or a clock window.
- **Needs:** The class uses the primary series timestamp and NinjaTrader's managed entry, stop and target methods. It instantiates no indicators and adds no series. Its Calculate and order logic require no tick input.
- **Limits:** The source Description mentions October 2023 through December 2024, but its executable checks select 2019–2020. The author explains that the Wednesday, Thursday and Monday checks on daily bars target entries the following trading day. On a minute chart a later bar can fill on the same date, and qualifying conditions can recur throughout the session.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732019to2020.cs:26-60`, `downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732019to2020.cs:64-109`, `downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732019to2020.cs:111-156`, `downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732019to2020.cs:158-173`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:2-5`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:51-59`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:59-71`, `data/ocr/7d109ea083d2572a271ea32e9c3e31e8cfa4211ac5b38cf24df773ff8f060fb2.txt:1-11`, `data/ocr/4dd4cfd67e5d903e73a18a156e398db8350cf1b464e51c41d433e86153683f71.txt:1-11`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:71-79`, `downloads/gsheet/ats-stocks-73-martingale__1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/sheets/01-sheet1.csv:1-2`, `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/sheets/01-stocks-the-natural.csv:1-2`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:132-139`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:145-147`, `data/ocr/184ed8641b7c1fb3c9a4c71eb6c6d1c2f083e8f2951408e96ae8e874816379e8.txt:5-7`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:171-173`, `data/ocr/205e737370ac00a414a4e744d1c853bf0466d2e800f843e3ba3774215788f23a.txt:3-5`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:187-193`, `strategies/strategy-73.md:40-44`.

**Files.** [`Strategy732019to2020.cs`](../../downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732019to2020.cs).

**The author's published back-tests and sheets.**

210 rows of the author's own result sheets and posts name this class (208 backtest, 2 other), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | MELI | 1 Day | 2019-10-01 to 2020-12-31 | $104,668 | 2.49 | -$10,042 | 47 | `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx`, sheet "Stocks_The Natural", row 63 |
| backtest | BKNG | 1 Day | 2019-10-01 to 2020-12-31 | $74,125 | 99.00 | $0 | 74 | `downloads/gsheet/ats-stocks-73-martingale__1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/ATS_Stocks_73_Martingale.xlsx`, sheet "Sheet1", row 20 |
| backtest | MELI | 1 Day | 2019-10-01 to 2020-12-31 | $65,289 | 13.08 | -$5,404 | 61 | `downloads/gsheet/ats-stocks-73-martingale__1H8KwUeqKIDL6x_tajY_JOUODQ_WrNIpK8bK6MqrOUlU/ATS_Stocks_73_Martingale.xlsx`, sheet "Sheet1", row 63 |
| backtest | BKNG | 1 Day | 2019-10-01 to 2020-12-31 | $55,051 | 1.31 | -$37,365 | 79 | `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx`, sheet "Stocks_The Natural", row 20 |
| backtest | ALGN | 1 Day | 2019-10-01 to 2020-12-31 | $46,716 | 99.00 | $0 | 8 | `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx`, sheet "Stocks_The Natural", row 8 |
| backtest | CHTR | 1 Day | 2019-10-01 to 2020-12-31 | $35,000 | 8.00 | -$5,000 | 9 | `downloads/gsheet/ats-the-natural__1a2AKCKnPrxMiNIk0CNMQi89Z0-Gc-xRWHEY_EK1scuo/ATS_The Natural.xlsx`, sheet "Stocks_The Natural", row 25 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 210).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Day 1 | 2019-01-01 to 2026-11-13 | 53 | $358,820 | 1.34 | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Day bars); `TP=1000`, `SL=1000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `OctoberThursdayQuantity=5`, `OctoberWednesdayQuantity=3`, `NovDecWednesdayQuantity=3`, `NovDecThursdayQuantity=5`, `AprJunDailyQuantity=1`, `AprJunMondayQuantity=2`, `JulAugDailyQuantity=3`, `JulAugMondayQuantity=5`, `NovDecDailyQuantity=2`, `NovDecMondayQuantity=3`.
- **To know before running it:** Documented on Day bars. Day bars. Trades only on dates written into the code. Sizes itself: calendar and weekday branches request one to five contracts, with DefaultQuantity on the general October 2019 entry. MES history starts 2021-12-01, after the final 2020 entry date. MNQ history covers all entry dates.
- **Comparison with the author's class:** 206 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `TradingHoursInstance` US Equities ETH in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.38 against 0.35 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ and ES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.38 against 0.35). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy732019to2020Optimized.cs`](../optimized-originals/Strategy732019to2020Optimized.cs), labeled `Strategy732019to2020Optimized`; its defaults are the settings for NQ and MNQ on 18-minute bars. ES: 18-minute bars, and set `TP=120`, `SL=180`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `TP`, `SL` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (249 trades), ES (292 trades).
- **First search:** 2 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 784 of the 784 parameter sets of the 4 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `SL` 1000 → 900, `TP` 1000 → 600, bar period (minutes) 30 → 18.
- **Changed from the reference set-up, ES:** `SL` 200 → 180, `TP` 200 → 120, bar period (minutes) 30 → 18.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 205 | $39 | 0.90 | 0.00 | 1.64 | $10,156 |
| Optimized (delivered) | NQ | 248 | $40 | 0.88 | 0.00 | 1.64 | $10,638 |
| Reference set-up | MNQ | 206 | $4 | 0.88 | 0.00 | 1.60 | $1,038 |
| Optimized (delivered) | MNQ | 249 | $4 | 0.87 | 0.00 | 1.60 | $1,070 |
| Reference set-up | ES | 228 | $13 | 0.46 | 0.00 | 1.30 | $12,669 |
| Optimized (delivered) | ES | 291 | $20 | 0.67 | 0.00 | 1.48 | $10,004 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $39 → $40 (Sharpe 0.90 → 0.88, since 2024 0.00 → 0.00); MNQ $4 → $4 (Sharpe 0.88 → 0.87, since 2024 0.00 → 0.00); ES $13 → $20 (Sharpe 0.46 → 0.67, since 2024 0.00 → 0.00).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $40 → $37; MNQ $4 → $4; ES $20 → $16.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 48%; MNQ 49%; ES 56%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $6,715, 2020 $75,462, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $0, 2026 $0; ES 2019 $3,792, 2020 $36,033, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $0, 2026 $0.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $873,616, $218 a day); two thirds up to 35 ($5,083,232, $939 a day); most net result a day at 107 contracts ($15,637,297, $1,581 a day); participation limit: not met even by one contract (33.3% of the entries and 89.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $74,227, $18 a day); two thirds up to 30 ($447,202, $82 a day); most net result a day at 88 contracts ($1,322,579, $134 a day); participation limit: not met even by one contract (48.6% of the entries and 90.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $557,296, $106 a day); two thirds up to 38 ($3,533,094, $497 a day); most net result a day at 118 contracts ($10,964,339, $878 a day); participation limit: not met even by one contract (1.0% of the entries and 10.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1 not priced); ES: not even one contract (1 not priced).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.38 against 0.35 for the reference set-up (mean over NQ, MNQ and ES; over NQ and ES alone 0.38 and 0.35): on NQ 0.86 over the whole history and 0.00 for 2024-26 (reference set-up: 0.89 and 0.00), on ES 0.67 and 0.00 (0.51 and 0.00), on MNQ 0.86 and 0.00 (0.88 and 0.00). **This strategy stops trading in the back-test:** the delivered version enters its last trade on NQ on 2020-12-31 and on ES on 2020-12-31; the reference set-up enters its last trade on NQ on 2020-12-31 and on ES on 2020-12-31 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.00 on NQ and 0.00 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.00 and 0.00 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.80. In 80% of the 231 half/half splits (of 252) in which the rule could choose of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `BarMinutes` 18 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.38. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.38. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.38. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.00 (the settings chosen that way made no trade in those years) (the study's final choice, `s1`, on the same days 0.00, the reference set-up 0.00); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.00 (the settings chosen that way made no trade in those years) (the study's final choice, `s1`, on the same days 0.00, the reference set-up 0.00); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.00 (the settings chosen that way made no trade in those years) (the study's final choice, `s1`, on the same days 0.00, the reference set-up 0.00); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.00 (the settings chosen that way made no trade in those years) (the study's final choice, `s1`, on the same days 0.00, the reference set-up 0.00). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored the same as it to two decimals in 4.
- Not run with the delivered settings: MES (it trades in 2019 and 2020 only, and the MES data here begin on 2021-12-01).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ and ES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES |
|---|---:|---:|---:|
| reference set-up (0.35) | $39 (0.90 / 0.00; $10,156; 0.45) | $4 (0.88 / 0.00; $1,038; 0.44) | $13 (0.46 / 0.00; $12,669; 0.26) |
| `s1` (0.38), delivered | $40 (0.88 / 0.00; $10,638; 0.43) | $4 (0.87 / 0.00; $1,070; 0.43) | $20 (0.67 / 0.00; $10,004; 0.34) |
| `s1b` (0.38) | $42 (0.94 / 0.00; $10,186; 0.46) | $4 (0.91 / 0.00; $1,024; 0.45) | $16 (0.53 / 0.00; $12,098; 0.30) |
| `s2` (0.38) | $40 (0.90 / 0.00; $11,887; 0.44) | $4 (0.85 / 0.00; $1,216; 0.43) | $17 (0.61 / 0.00; $9,328; 0.32) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `SL` 900 → 1300, `TP` 600 → 400; ES: `SL` 180 → 260, `TP` 120 → 80.
- Candidate `s2`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `TP` 600 → 550, bar period (minutes) 18 → 30; ES: `TP` 120 → 110, bar period (minutes) 18 → 30.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 588 sets per market.

First-grid choice: SL=900, TP=600, BarMinutes=18 (NQ); SL=180, TP=120, BarMinutes=18 (ES).
Bars: [18, 30, 50] -> [10, 14, 18, 30] (lower edge, beyond it).

- SL: NQ [850, 900, 950], ES [170, 180, 190] (refined: half-gaps)
- TP: NQ [550, 600, 650], ES [110, 120, 130] (refined: half-gaps)

Sets per market per bar period: 9; per market: 36.

</details>

- **Independent review** ([b13](../optimized-originals/reviews/b13.md), 2026-12-01 03:35; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 9, 11; corrected or answered since: 6, 9, 11. The reviewer on the weight of the evidence (figures as they were on that day): The 588-set grid has five neighbors within 0.363–0.371, yet 185.5/231 splits failed. About 92% of NQ net came from 2020. Doubled costs leave **+$37/+$16**, all earned before the strategy’s 2023 publication. There is no active post-publication or MES sample.


### `Strategy732023to2024v3`

*Version:* version 3.

The strategy buys on a fixed calendar of election-cycle dates from October 2023 through December 2024. It uses weekday-specific orders of different sizes alongside broader calendar entries and attaches exits to entry names.

- **Entry rule:** On each eligible primary bar close, compare Times[0][0].Date against inclusive start and end dates and submit long market orders. In October 2023, submit Long1 every bar, Long2 on Thursdays and Long3 on Wednesdays. In November and December 2023, submit Long4 on Wednesdays and Long5 on Thursdays. In April through June 2024, submit Long6 every bar and Long7 on Mondays. In July and August, submit Long8 every bar and Long5 on Mondays. In November and December, submit Long10 every bar and Long11 on Mondays. Each rule runs in its own if statement and can coincide with another.
- **Exits:** In State.Configure the strategy configures a non-simulated stop-market order and a profit-target limit order for all entries. Their default distances are SL=1000 and TP=1000 ticks. After checking all entries on each close, it issues market exits for DefaultQuantity against the specified entry name whenever the date is at or beyond its threshold. From October 31, 2023 it exits Long1 every bar, Long2 on Thursdays and Long3 on Wednesdays. From December 31, 2023 it exits Long4 on Wednesdays and Long5 on Thursdays. From June 30, 2024 it exits Long6 every bar and Long7 on Mondays. From August 31 it exits Long8 every bar and Long9 on Mondays. From December 31 it exits Long10 every bar and Long11 on Mondays. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The method returns when BarsInProgress differs from zero or CurrentBars[0] is below 1. BarsRequiredToTrade=1, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries are the source defaults. Weekdays refer to the current bar timestamp. The code has no intraday clock window.
- **Size:** October 2023 uses DefaultQuantity for Long1, five contracts on Thursday and three on Wednesday. November and December 2023 use three on Wednesday and five on Thursday. In 2024 the broad April–June, July–August and November–December entries request one, three and two respectively. Their separate Monday entries request two, five and three. Each named market exit requests DefaultQuantity, even when the specified entry requested more.
- **Documented set-up:** The 2023 strategy description specified US Equities ETH and daily bars, with the 2023–2024 election cycle running October 1, 2023 through December 31, 2024. The July 4, 2024 v3 Analyzer screenshot shows NQ 09-24, Last, Day 1, January 1, 2023 through August 1, 2024, instrument trading hours, break at end of day enabled, TP=20000000 and SL=200 ticks. It shows EntriesPerDirection=10, all entries, exit on session close enabled, Standard fills, Slippage=0 and commissions off. The author calls this stop-and-target combination The Natural and specifies at least five entries per direction for overlapping cycles.
- **Needs:** Only the primary bar date, weekday and NinjaTrader managed order methods are used. There are no indicator calls, added data series or explicit tick-data dependencies.
- **Limits:** The July–August Monday entry reuses Long5. Its scheduled Monday exit targets Long9, a name the class never enters, while the earlier Long5 exit remains eligible on Thursdays. Date exit tests have no upper bound and can overlap entries on the last included date. The original article explains that it checks the preceding weekday on daily bars to obtain the intended trade day. No new entries are eligible after December 31, 2024.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/src/Strategies/Strategy732023to2024v3.cs:25-61`, `downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/src/Strategies/Strategy732023to2024v3.cs:64-109`, `downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/src/Strategies/Strategy732023to2024v3.cs:111-154`, `downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/src/Strategies/Strategy732023to2024v3.cs:156-201`, `downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/src/Strategies/Strategy732023to2024v3.cs:203-243`, `strategies/strategy-73.md:24-30`, `strategies/strategy-73.md:40-45`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:130-139`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:2-5`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:85-89`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:135-143`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:156-162`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:174-180`.

**Files.** [`Strategy732023to2024v3.cs`](../../downloads/gdrive/strategy-73-v-3__1qLe3fWL-3orQ_LPgadUNfj4EulEs4avK/src/Strategies/Strategy732023to2024v3.cs).

**The author's published back-tests and sheets.**

1 row of the author's own result sheets and posts name this class (1 backtest), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 1 Day | 2023-01-01 to 2024-08-01 | $1,679,890 |  |  | 123 | `downloads/gsheet/strategy73v3-trades__1-omK3Hl3TYEyH5GW274RI-F-qnWy54y2/Strategy73v3_Trades.xlsx` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Day 1 | 2019-01-01 to 2026-11-13 | 49 | $120,785 | 0.67 | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Day bars); `TP=20000000`, `SL=200`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `OctoberThursdayQuantity=5`, `OctoberWednesdayQuantity=3`, `NovDecWednesdayQuantity=3`, `NovDecThursdayQuantity=5`, `AprJunDailyQuantity=1`, `AprJunMondayQuantity=2`, `JulAugDailyQuantity=3`, `JulAugMondayQuantity=5`, `NovDecDailyQuantity=2`, `NovDecMondayQuantity=3`.
- **To know before running it:** Documented on Day bars. Day bars. Trades only on dates written into the code. Sizes itself: Each calendar entry uses its fixed size of one, two, three or five contracts. A matching calendar exit requests one contract. The study preserves partial exits, overlapping entry sizes and the published ten-entry limit. The July–August Monday rule enters as Long5, while the corresponding Monday exit asks for Long9. The earlier Long5 exit remains eligible on Thursdays.
- **Comparison with the author's class:** 4,883 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `EntriesPerDirection` 10 in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.17 against -0.05 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.20 against 0.03). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy732023to2024v3Optimized.cs`](../optimized-originals/Strategy732023to2024v3Optimized.cs), labeled `Strategy732023to2024v3Optimized`; its defaults are the settings for NQ and MNQ on 18-minute bars. ES and MES: 18-minute bars, and set `SL=160`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `SL` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2723 trades), ES (2774 trades).
- **First search:** 4 of its 12 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 800 of the 800 parameter sets of the 8 runs NinjaTrader had made of the class by then. 2 of them were repeated in NinjaTrader afterwards: 380 of 380 parameter sets identical. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `SL` 200 → 800, bar period (minutes) 30 → 18.
- **Changed from the reference set-up, ES and MES:** `SL` 40 → 160, bar period (minutes) 30 → 18.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 10,527 | $46 | 0.03 | −0.05 | 1.02 | $1,203,405 |
| Optimized (delivered) | NQ | 5,831 | $402 | 0.20 | 0.16 | 1.12 | $1,905,287 |
| Reference set-up | MNQ | 10,537 | $1 | 0.01 | −0.06 | 1.00 | $119,878 |
| Optimized (delivered) | MNQ | 5,833 | $39 | 0.19 | 0.15 | 1.12 | $192,509 |
| Reference set-up | ES | 10,276 | $154 | 0.19 | 0.20 | 1.12 | $497,164 |
| Optimized (delivered) | ES | 5,822 | $316 | 0.32 | 0.38 | 1.21 | $836,122 |
| Reference set-up | MES | 10,334 | −$3 | −0.03 | −0.04 | 0.98 | $60,335 |
| Optimized (delivered) | MES | 5,823 | $38 | 0.30 | 0.27 | 1.15 | $87,023 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **More than one contract at once:** the class sizes its orders itself (an order of q contracts counts as q trades of one contract here), and entries add up: the delivered settings held up to 50 on NQ, 50 on MNQ, 50 on ES, 50 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **Net result a day at one contract, reference set-up → delivered:** NQ $46 → $402 (Sharpe 0.03 → 0.20, since 2024 −0.05 → 0.16); MNQ $1 → $39 (Sharpe 0.01 → 0.19, since 2024 −0.06 → 0.15); ES $154 → $316 (Sharpe 0.19 → 0.32, since 2024 0.20 → 0.38); MES −$3 → $38 (Sharpe −0.03 → 0.30, since 2024 −0.04 → 0.27).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $402 → $155; MNQ $39 → $12; ES $316 → $183; MES $38 → $4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 345%; MNQ 368%; ES 215%; MES 285%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $461,923, 2024 $355,674, 2025 $0, 2026 $0; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $240,917, 2024 $402,392, 2025 $0, 2026 $0.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - The class sets the number of contracts of its orders itself (NQ 2 at the median entry, 5 at most; ES 2 at the median entry, 5 at most). The sizes below are multiples of its own orders: 10 contracts mean ten times what the class sends.
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $6,466,521, $402 a day); two thirds up to 2 ($12,970,644, $618 a day); most net result a day at 3 contracts ($19,503,560, $714 a day); participation limit: not met even by one contract (84.9% of the entries and 89.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $663,078, $39 a day); two thirds up to 2 ($1,329,331, $62 a day); most net result a day at 4 contracts ($2,668,527, $78 a day); participation limit: not met even by one contract (82.9% of the entries and 86.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $6,217,551, $572 a day); two thirds up to 5 ($15,610,244, $1,132 a day); most net result a day at 13 contracts ($40,921,487, $1,651 a day); participation limit: not met even by one contract (78.2% of the entries and 80.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $392,883, $38 a day); two thirds up to 2 ($788,347, $60 a day); most net result a day at 4 contracts ($1,584,774, $77 a day); participation limit: not met even by one contract (81.8% of the entries and 86.3% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1: 28.2% late); ES: at least nine tenths of the executed exits on time up to 3 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.4% late there; 93% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($883 a day, Sharpe 0.32), two thirds up to 3 ($883 a day, Sharpe 0.32).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.17 against −0.05 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.20 and 0.03): on NQ 0.19 over the whole history and 0.12 for 2024-26 (reference set-up: 0.01 and −0.10), on ES 0.27 and 0.20 (0.13 and 0.07), on MNQ 0.18 and 0.11 (−0.02 and −0.12), on MES 0.23 and 0.09 (−0.19 and −0.20). **This strategy stops trading in the back-test:** the delivered version enters its last trade on NQ on 2024-12-31 and on ES on 2024-12-31; the reference set-up enters its last trade on NQ on 2024-12-31 and on ES on 2024-12-31 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.37 on NQ and −1.10 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.18 and 0.24 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.58. In 58% of the 196 half/half splits (of 252) in which the rule could choose of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `TP` 2e+07 (the largest value tested).
- Where candidate `s1`'s settings sit in the two grids: In the first grid the bar period 18 was the smallest value tested. The second grid tested 10, 14, 18 and 30 and its choice has 18 again.
- Candidate `s1` (delivered) scored 0.17. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` scored 0.13. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the first grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2024 to 2026, 743 sessions): −0.52 (the study's final choice, `s1`, on the same days 0.18, the reference set-up −0.10); NQ, chosen from both instruments' earlier years (2024 to 2026, 743 sessions): −0.37 (the study's final choice, `s1`, on the same days 0.18, the reference set-up −0.10); ES, chosen from the instrument's own earlier years (2024 to 2026, 743 sessions): −1.10 (the study's final choice, `s1`, on the same days 0.24, the reference set-up 0.07); ES, chosen from both instruments' earlier years (2024 to 2026, 743 sessions): −1.10 (the study's final choice, `s1`, on the same days 0.24, the reference set-up 0.07). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2024 to 2026, 743 sessions): 0.12 (the study's final choice, `s1`, on the same days 0.18, the reference set-up −0.10); NQ, chosen from both instruments' earlier years (2024 to 2026, 743 sessions): 0.01 (the study's final choice, `s1`, on the same days 0.18, the reference set-up −0.10); ES, chosen from the instrument's own earlier years (2024 to 2026, 743 sessions): 0.12 (the study's final choice, `s1`, on the same days 0.24, the reference set-up 0.07); ES, chosen from both instruments' earlier years (2024 to 2026, 743 sessions): 0.12 (the study's final choice, `s1`, on the same days 0.24, the reference set-up 0.07). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.05) | $46 (0.03 / −0.05; $1,203,405; −0.04) | $1 (0.01 / −0.06; $119,878; −0.07) | $154 (0.19 / 0.20; $497,164; 0.10) | −$3 (−0.03 / −0.04; $60,335; −0.19) |
| `s1` (0.17), delivered | $402 (0.20 / 0.16; $1,905,287; 0.16) | $39 (0.19 / 0.15; $192,509; 0.15) | $316 (0.32 / 0.38; $836,122; 0.23) | $38 (0.30 / 0.27; $87,023; 0.16) |
| `s1b` (0.13) | $323 (0.16 / 0.11; $1,857,464; 0.13) | $32 (0.16 / 0.11; $187,978; 0.12) | $258 (0.27 / 0.31; $815,880; 0.17) | $29 (0.24 / 0.18; $86,282; 0.09) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `SL` 800 → 900, bar period (minutes) 18 → 30; ES and MES: `SL` 160 → 180, bar period (minutes) 18 → 30.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 600 sets per market.

First-grid choice: SL=800, TP=20000000, BarMinutes=18 (NQ); SL=160, TP=20000000, BarMinutes=18 (ES).
Bars: [18, 30, 50] -> [10, 14, 18, 30] (lower edge, beyond it).

- SL: NQ [750, 800, 850], ES [150, 160, 170] (refined: half-gaps)
- TP: NQ [20000000], ES [20000000] (upper edge is an 'off' value: kept)

Sets per market per bar period: 3; per market: 12.

</details>

- **Independent review** ([b13](../optimized-originals/reviews/b13.md), 2026-12-01 03:35; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 11; corrected or answered since: 6, 11. The reviewer on the weight of the evidence (figures as they were on that day): The 600-set grid has four neighbors at 0.156–0.229 and 113/196 failed splits. Only **$198,305 of $1,319,240 NQ gross** came from entries on or after publication on July 4, 2024. The 2,723 NQ exits represent **5,831 contract round trips**. Doubled costs leave **+$155/+$183**, alongside a **$1.91m** NQ daily-close drawdown. The best 5% supplied **345%/215%** of net.


### `Strategy732023to2024`

*Version:* the author's release.

This long-only strategy trades windows from the author’s Nasdaq-100 presidential election cycle study. Its entry size depends on the month and, in selected windows, the weekday of the signal bar.

- **Entry rule:** Calculate=Calculate.OnBarClose. Each qualifying primary bar submits an unnamed long market order. In October 2023 the general call uses DefaultQuantity, followed by a five-contract call on Thursday or a three-contract call on Wednesday. In November and December 2023 only the Wednesday and Thursday calls apply, for three and five contracts respectively. In April–June, July–August and November–December 2024 the general calls request one, three and two contracts respectively. A separate Monday call follows the general call in those periods and requests two, five and three respectively. Each date comparison includes both boundary dates and uses the current bar’s timestamp. The author used the prior signal weekday on daily bars to obtain the intended trading weekday.
- **Exits:** During configuration the strategy sets the stop and target distances in ticks for the empty entry signal name. An entry fill triggers a non-simulated stop-market order and a profit-target limit order. Defaults are SL=1000, TP=1000 and StopTargetHandling=StopTargetHandling.PerEntryExecution. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native intraday session-close exit. Ending a calendar window stops its entry calls. The class contains no explicit window-end exit.
- **Filters and limits:** Only BarsInProgress equal to zero and CurrentBars[0] at least one reach the calendar tests. BarsRequiredToTrade=1. Calendar windows run October 1–31 and November 1–December 31, 2023, then April 1–June 30, July 1–August 31 and November 1–December 31, 2024. There is no time-of-day or price filter.
- **Size:** EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply across all the unnamed long requests. General and weekday calls can both fire on one bar in months with a general entry, subject to the platform limit. Only the October general order reads the platform’s DefaultQuantity. The other order quantities are literal contract counts.
- **Documented set-up:** The October 2023 release reports daily bars on an equity futures basket for the separate 2019–2020 backtest. It specifies US Equities ETH for Strategy 73 and permits minute bars for session-end exits. For the 2023–2024 class, the October 21 update and February 2, 2024 recap report 60-minute bars, testing a 200- or 1,000-tick stop with unlimited target, a 200- or 1,000-tick target with unlimited stop, and both legs unlimited. The reports value 200 ticks at $1,000 and do not name the symbol. The March 10 update says the next long entry window would open on April 1. On July 4, 2024 the author explicitly identified daily NQ bars for the October 2023–June 2024 comparison with the same four single-sided variants. The source does not say which numeric distance represented unlimited in those futures reports.
- **Needs:** The source reads the primary bar timestamp and uses platform-managed orders. It adds no data series, calls no indicator and requests no intrabar tick updates.
- **Limits:** The October release describes entries from January 2024. This source resumes entries on April 1, which the February update also states. The Wednesday, Thursday and Monday checks use the signal bar’s weekday. Switching from daily bars to minute bars repeats eligible calls intraday and changes the relationship between signal date and fill date. The last eligible signal date is December 31, 2024.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732023to2024.cs:26-60`, `downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732023to2024.cs:64-108`, `downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732023to2024.cs:111-155`, `downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732023to2024.cs:158-170`, `strategies/strategy-73.md:26-32`, `strategies/strategy-73.md:40-44`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:49-63`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:120-139`, `content/strategy-descriptions/2023-10-02-automated-trading-strategy-73-the/index.md:177-191`, `content/the-mudder-report/2023-10-21-the-mudder-report-40-forward-test-311/index.md:108-142`, `content/the-mudder-report/2024-02-02-first-mudder-report-of-2024-ats-forward/index.md:157-195`, `content/the-mudder-report/2024-03-10-live-test-update-were-up-20k/index.md:177-179`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:85-89`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:100`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:111-122`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:133-139`, `content/ats-research/2024-07-04-the-presidential-election-cycle-strategy/index.md:174-180`.

**Files.** [`Strategy732023to2024.cs`](../../downloads/gdrive/strategy73__1Xqtdd3kVmR9qALasHOFtOPtigJOiK5hF/src/Strategies/Strategy732023to2024.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Day 1 | 2019-01-01 to 2026-11-13 | 94 | $117,840 | 0.33 | trades only on dates written into the code |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 60-minute bars (documented on Day bars); `TP=1000000`, `SL=200`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `OctDecThursdayContracts=5`, `OctDecWednesdayContracts=3`, `AprJunContracts=1`, `AprJunMondayContracts=2`, `JulAugContracts=3`, `JulAugMondayContracts=5`, `NovDecContracts=2`, `NovDecMondayContracts=3`.
- **To know before running it:** The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests). Trades only on dates written into the code. Sizes itself: calendar and weekday entries request one to five contracts; the one-contract study pins all explicit quantities to one. US Equities ETH trading-hours template. 1,000,000 ticks represents the unlimited target in the selected reference and both target grids. Documented on Day bars. Day bars. The study uses the author’s 60-minute period. The author identifies NQ in the daily report and omits the ticker in the 60-minute reports.
- **Comparison with the author's class:** 531 identical trades on NQ, 60-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `TradingHoursInstance` US Equities ETH in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score -0.04 against -0.17 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -0.00 against -0.11). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy732023to2024Optimized.cs`](../optimized-originals/Strategy732023to2024Optimized.cs), labeled `Strategy732023to2024Optimized`; its defaults are the settings for NQ and MNQ on 80-minute bars. ES and MES: 80-minute bars, and set `TP=200`, `SL=180`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `TP`, `SL` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (260 trades), ES (262 trades).
- **Changed from the reference set-up, NQ and MNQ:** `SL` 200 → 900, `TP` 1000000 → 1000, bar period (minutes) 60 → 80.
- **Changed from the reference set-up, ES and MES:** `SL` 200 → 180, `TP` 1000000 → 200, bar period (minutes) 60 → 80.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 527 | −$2 | −0.04 | 0.04 | 0.98 | $47,646 |
| Optimized (delivered) | NQ | 257 | $3 | 0.04 | 0.17 | 1.02 | $46,380 |
| Reference set-up | MNQ | 527 | −$0.5 | −0.07 | −0.01 | 0.96 | $4,635 |
| Optimized (delivered) | MNQ | 256 | −$0.2 | −0.02 | 0.07 | 0.99 | $4,706 |
| Reference set-up | ES | 223 | −$4 | −0.12 | −0.10 | 0.94 | $29,670 |
| Optimized (delivered) | ES | 259 | −$1 | −0.02 | 0.10 | 0.99 | $26,129 |
| Reference set-up | MES | 224 | −$1 | −0.29 | −0.28 | 0.88 | $3,124 |
| Optimized (delivered) | MES | 261 | −$0.3 | −0.08 | 0.06 | 0.97 | $2,711 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$2 → $3 (Sharpe −0.04 → 0.04, since 2024 0.04 → 0.17); MNQ −$0.5 → −$0.2 (Sharpe −0.07 → −0.02, since 2024 −0.01 → 0.07); ES −$4 → −$1 (Sharpe −0.12 → −0.02, since 2024 −0.10 → 0.10); MES −$1 → −$0.3 (Sharpe −0.29 → −0.08, since 2024 −0.28 → 0.06).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $3 → −$1; MNQ −$0.2 → −$1; ES −$1 → −$4; MES −$0.3 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 1238%; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 −$8,294, 2024 $13,532, 2025 $0, 2026 $0; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 −$5,140, 2024 $3,813, 2025 $0, 2026 $0.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $222,346, $3 a day); two thirds up to 1 ($222,346, $3 a day); most net result a day at 2 contracts ($445,047, $3 a day); participation limit: not met even by one contract (1.5% of the entries and 69.9% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (1.2% of the entries and 68.4% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (0.8% of the entries and 60.4% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (1.5% of the entries and 65.4% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1 not priced); ES: not even one contract (1 not priced).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores −0.04 against −0.17 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.00 and −0.11): on NQ −0.00 over the whole history and 0.13 for 2024-26 (reference set-up: −0.06 and 0.04), on ES −0.09 and −0.05 (−0.18 and −0.23), on MNQ −0.06 and 0.03 (−0.08 and 0.01), on MES −0.18 and −0.11 (−0.38 and −0.45). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $5,238 on NQ and −$1,327 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. **This strategy stops trading in the back-test:** the delivered version enters its last trade on NQ on 2024-12-31 and on ES on 2024-12-31; the reference set-up enters its last trade on NQ on 2024-12-31 and on ES on 2024-12-31 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.45 on NQ and −0.77 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.12 and −0.10 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.50. In 50% of the 196 half/half splits (of 252) in which the rule could choose of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Candidate `s1` scored −0.20. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored −0.04. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored −0.06. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2024 to 2026, 743 sessions): −0.41 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.12, the reference set-up 0.04); NQ, chosen from both instruments' earlier years (2024 to 2026, 743 sessions): −0.45 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.12, the reference set-up 0.04); ES, chosen from the instrument's own earlier years (2024 to 2026, 743 sessions): −0.78 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.10, the reference set-up −0.23); ES, chosen from both instruments' earlier years (2024 to 2026, 743 sessions): −0.77 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.10, the reference set-up −0.23). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.17) | −$2 (−0.04 / 0.04; $47,646; −0.01) | −$0.5 (−0.07 / −0.01; $4,635; −0.04) | −$4 (−0.12 / −0.10; $29,670; −0.20) | −$1 (−0.29 / −0.28; $3,124; −0.41) |
| `s1` (-0.20) | −$6 (−0.08 / −0.03; $49,591; −0.05) | −$1 (−0.14 / −0.11; $4,696; −0.11) | −$2 (−0.05 / −0.05; $21,942; −0.13) | −$2 (−0.37 / −0.41; $3,327; −0.51) |
| `s1b` (-0.04), delivered | $3 (0.04 / 0.17; $46,380; 0.06) | −$0.2 (−0.02 / 0.07; $4,706; −0.02) | −$1 (−0.02 / 0.10; $26,129; −0.07) | −$0.3 (−0.08 / 0.06; $2,711; −0.14) |
| `s2` (-0.06) | −$4 (−0.06 / 0.01; $53,441; 0.06) | −$1 (−0.09 / −0.00; $5,392; 0.06) | −$3 (−0.09 / −0.08; $24,025; −0.02) | −$1 (−0.36 / −0.33; $3,250; −0.35) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `SL` 900 → 250, `TP` 1000 → 1000000, bar period (minutes) 80 → 60; ES and MES: `SL` 180 → 50, `TP` 200 → 1000000, bar period (minutes) 80 → 60.
- Candidate `s2`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `SL` 900 → 250, `TP` 1000 → 1000000, bar period (minutes) 80 → 66; ES and MES: `SL` 180 → 50, `TP` 200 → 1000000, bar period (minutes) 80 → 66.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1900 sets per market.

First-grid choice: SL=250, TP=1000000, BarMinutes=60 (NQ); SL=50, TP=1000000, BarMinutes=60 (ES).
Bars: [36, 48, 60, 80, 100] -> [48, 54, 60, 66, 70, 80] (refined: half-gaps (neighbours and midpoints)).

- SL: NQ [225, 250, 275], ES [45, 50, 55] (refined: half-gaps)
- TP: NQ [1000000], ES [1000000] (upper edge is an 'off' value: kept)

Sets per market per bar period: 3; per market: 18.

</details>

- **Independent review** ([b17](../optimized-originals/reviews/b17.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 14; corrected or answered since: 14. The reviewer on the weight of the evidence (figures as they were on that day): All 1,900 sets operated within two calendar years fixed in the code. The six neighbors of s1b all scored below zero. Its joint walk-forward selection traded only in 2024 and scored −0.45/−0.77. NQ lost $8,294 in 2023 and made $13,532 in 2024. Its best 5% supplied 1,238% of net. All four markets lost at doubled costs. Of 196 usable overfitting splits, 56 had empty test halves. The delivered file’s last eligible signal date was December 31, 2024.
