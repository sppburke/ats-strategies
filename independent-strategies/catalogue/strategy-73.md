# Strategy 73: the author's open-source classes

Written 2026-11-30 17:01 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-73.md`](../../strategies/strategy-73.md).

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
- **State:** identical to the author's class at the reference set-up; the search is running.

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
- **State:** identical to the author's class at the reference set-up; the search is running.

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

No row of the author's result sheets or posts was matched to this class name.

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
- **State:** identical to the author's class at the reference set-up; the search is running.
