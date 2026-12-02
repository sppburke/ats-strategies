# Strategy 83: the author's open-source classes

Written 2026-12-01 20:34 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-83.md`](../../strategies/strategy-83.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy83b`

*Version:* the author's release.

Strategy83b buys when two upward indicator crosses coincide inside a clock window. Two downward crosses can close the long at any time, and native session-close handling can also flatten the position.

- **Entry rule:** On the current primary bar close, MACD(Close, 12, 26, 9).Default must cross above its Avg and DoubleStochastics(Close, 10) must cross above RSS(Close, 10, 40, 5). Both CrossAbove calls use a one-bar lookback. The primary bar timestamp must be strictly after 00:00:00 and strictly before 22:00:00. EnterLong submits a market order with the default strategy quantity and an empty signal name.
- **Exits:** On any primary bar close, both MACD.Default crossing below MACD.Avg and Double Stochastics crossing below RSS must register with a one-bar lookback for ExitLong to submit a market exit. Both signal-name arguments are empty. The entry-window cutoff alone leaves an open position running. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 provide the session exit. The class places no stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and BarsRequiredToTrade=20. OnBarUpdate returns for any secondary series or when the primary current-bar index is below 1. The clock filter uses the platform bar time and applies only to entries.
- **Size:** Both EnterLong and ExitLong pass Convert.ToInt32(DefaultQuantity). The class defines no separate quantity setting. The Q1 2025 week-10 sheet lists position sizes of six for ES, two for YM and five for NQ.
- **Documented set-up:** The May 2024 release describes a January 1 to May 14, 2024 data-series optimization on ES, NQ, RTY and YM, followed by a May 15 forward-test launch. The Q3 2024 sheet lists ES on 73- and 87-minute bars, NQ on 79- and 82-minute bars, YM on 53-minute bars and RTY on 77- and 88-minute bars. The Q4 sheet lists ES 87, NQ 79 and 82, and YM 53 minutes. The March 20, 2025 post links the January 5 to March 19 forward-test sheet. It lists ES 87, YM 53 and NQ 82 minutes and leaves the parameters column blank. The code uses its strict midnight-to-22:00 platform-time entry window. The author described the forward-test server as running on Chicago time in April 2025.
- **Needs:** Uses the NinjaTrader MACD, DoubleStochastics and RSS indicators, all built from the primary close. The class adds no secondary series, custom indicator or tick-data subscription.
- **Limits:** The Q1 sheet specifies the instrument, position size and bar interval. It gives no separate window, trading-hours template or fill-resolution override for 83b. The entry and exit crosses are independent tests in code order. The 83b source description credits Strategy 7 for entry and Strategy 16 for exit. The May 16 download note calls that combination 83a, so the rules here follow the 83b source.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy-83b__1g5RjKjgDgNfnmR_My8ccVJq8S2zZIDP5/src/Strategies/Strategy83b.cs:25-67`, `downloads/gdrive/strategy-83b__1g5RjKjgDgNfnmR_My8ccVJq8S2zZIDP5/src/Strategies/Strategy83b.cs:70-95`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-7/index.md:71-75`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:2-4`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:78-98`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:122-126`, `strategies/strategy-83.md:30-32`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:13-19`, `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/sheets/01-q4-forward-test-csv.csv:49-52`, `content/the-mudder-report/2025-03-20-q1-2025-forward-test-results-are/index.md:2-4`, `content/the-mudder-report/2025-03-20-q1-2025-forward-test-results-are/index.md:36-37`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/03-q1-2025-forward-test.csv:1-2`, `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/sheets/03-q1-2025-forward-test.csv:15-17`, `content/the-mudder-report/2025-03-02-using-machine-learning-to-accelerate/comments.md:27-33`.

**Files.** [`Strategy83b.cs`](../../downloads/gdrive/strategy-83b__1g5RjKjgDgNfnmR_My8ccVJq8S2zZIDP5/src/Strategies/Strategy83b.cs).

**The author's published back-tests and sheets.**

88 rows of the author's own result sheets and posts name this class (88 forward test), in 7 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | ES |  | 2024-01-01 | $5,525 |  |  | 3 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test |  |  |  | $3,940 |  |  | 8 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ |  | 2024-01-01 | -$755 |  |  | 1 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf`; the same result in `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx`, sheet "Sheet1", row 303 |
| forward test | RTY |  | 2024-01-01 | -$830 |  |  | 4 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ | 82 minute | 2024-09-19 to 2024-12-19 | $40,410 | 7.30 |  |  | `downloads/gsheet/q4-2024-complete-q1-2025-forward-test-subscribers__1KgztI4jSp_64GbN_EPsuarWHVyRu5X93sdRsAtwhO1I/Q4 2024 (Complete) & Q1 2025 Forward Test (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 52 |
| forward test | NQ | 82 minute | 2024-09-19 to 2024-12-19 | $40,410 | 7.30 |  |  | `downloads/gsheet/q4-2024-q1-2025-forward-test-week10-subscribers__1YfYEN9xyNyoGt_q1nCLMIIjLYNnOvSCjs8g07spIfC8/Q4 2024 & Q1 2025 Forward Test_week10 (Subscribers).xlsx`, sheet "Q4 Forward Test.csv", row 52 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 17).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 52 | 2019-01-01 to 2026-11-13 | 187 | -$17,072 | -0.22 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 87-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssLength=5`, `EntryCrossLookback=1`, `ExitCrossLookback=1`, `EntryStartHour=0`, `EntryStartMinute=0`, `EntryStartSecond=0`, `EntryEndHour=22`, `EntryEndMinute=0`, `EntryEndSecond=0`.
- **To know before running it:** The Q1 2025 forward-test sheet lists six contracts on ES and five on NQ. The study uses one contract per entry. The author describes High, one-tick fills for historical backtests. The Q1 sheet records a simulated forward test. This study uses High, one-minute fills.
- **Comparison with the author's class:** 85 identical trades on NQ, 87-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.99 against 0.79 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.88 against 0.86). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy83bOptimized.cs`](../optimized-originals/Strategy83bOptimized.cs), labeled `Strategy83bOptimized`; its defaults are the settings for NQ and MNQ on 52-minute bars. ES and MES: 52-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (180 trades), ES (167 trades).
- **First search:** 4 of its 10 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 2,160 of the 2,160 parameter sets of the 6 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 6, `EntryEndHour` 22 → 20, `EntryStartHour` 0 → 2, bar period (minutes) 87 → 52.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 6, `EntryEndHour` 22 → 20, `EntryStartHour` 0 → 2, bar period (minutes) 87 → 52.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 83 | $14 | 0.33 | −0.01 | 1.33 | $25,170 |
| Optimized (delivered) | NQ | 180 | $60 | 1.10 | 1.21 | 2.00 | $18,880 |
| Reference set-up | MNQ | 80 | $1 | 0.25 | −0.16 | 1.23 | $2,838 |
| Optimized (delivered) | MNQ | 172 | $7 | 1.09 | 1.37 | 2.07 | $2,050 |
| Reference set-up | ES | 93 | $22 | 1.03 | 1.57 | 2.39 | $8,432 |
| Optimized (delivered) | ES | 165 | $14 | 0.42 | 0.34 | 1.31 | $16,468 |
| Reference set-up | MES | 68 | $2 | 0.98 | 0.91 | 2.05 | $917 |
| Optimized (delivered) | MES | 111 | $3 | 0.81 | 0.45 | 1.67 | $1,411 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $14 → $60 (Sharpe 0.33 → 1.10, since 2024 −0.01 → 1.21); MNQ $1 → $7 (Sharpe 0.25 → 1.09, since 2024 −0.16 → 1.37); ES $22 → $14 (Sharpe 1.03 → 0.42, since 2024 1.57 → 0.34); MES $2 → $3 (Sharpe 0.98 → 0.81, since 2024 0.91 → 0.45). **On ES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on ES, MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $60 → $57; MNQ $7 → $6; ES $14 → $12; MES $3 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 55%; MNQ 61%; ES 149%; MES 82%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $405, 2020 −$4,940, 2021 $21,405, 2022 $42,755, 2023 −$1,365, 2024 $55,645, 2025 $11,200, 2026 −$3,585; ES 2019 $2,549, 2020 −$592, 2021 −$5,806, 2022 $13,792, 2023 $8,304, 2024 $10,436, 2025 $512, 2026 −$1,170.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 48: 0.87, 50: 0.91, **52: 1.34**, 54: 0.64, 56: 0.12 (mean 0.78; the five side by side 1.05, mean correlation of their daily results 0.41; 9% of their entries and 69% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 48: 0.50, 50: 0.65, **52: 0.41**, 54: 0.38, 56: 0.42 (mean 0.47; the five side by side 0.61, mean correlation of their daily results 0.46; 11% of their entries and 71% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $2,396,428, $753 a day); two thirds up to 107 ($18,196,096, $4,216 a day); the net result a day still grows at 150 contracts, the largest size searched ($25,479,434, $5,289 a day); participation limit: not met even by one contract (36.1% of the entries and 66.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 19 contracts (capital about $360,591, $112 a day); two thirds up to 149 ($2,811,867, $645 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,830,686, $648 a day); participation limit: not met even by one contract (18.0% of the entries and 60.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $937,750, $112 a day); two thirds up to 61 ($6,348,744, $561 a day); the net result a day still grows at 150 contracts, the largest size searched ($15,604,702, $934 a day); participation limit: up to 1 contract (5.5% of the entries and 1.8% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $162,242, $37 a day); two thirds up to 107 ($1,229,441, $210 a day); the net result a day still grows at 150 contracts, the largest size searched ($1,719,893, $264 a day); participation limit: not met even by one contract (18.0% of the entries and 12.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.8% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($328 a day, Sharpe 1.04), two thirds up to 6 ($328 a day, Sharpe 1.04); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.1% late there; 97% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($37 a day, Sharpe 0.38), two thirds up to 50 ($478 a day, Sharpe 0.30).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.99 against 0.79 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.88 and 0.86): on NQ 1.20 over the whole history and 1.48 for 2024-26 (reference set-up: 0.47 and 0.31), on ES 0.30 and 0.52 (1.07 and 1.59), on MNQ 1.20 and 1.66 (0.43 and 0.19), on MES 0.95 and 0.59 (1.08 and 1.15). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.72 on NQ and −0.02 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.80 and 0.56 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.50. In 50% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `DoubleStochasticsPeriod` 6 (the smallest value tested); `BarMinutes` 52 (the smallest value tested).
- Candidate `s1` scored 0.78. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.99. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.89. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 1.04 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.80, the reference set-up 0.52); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.72 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.80, the reference set-up 0.52); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.37 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.56, the reference set-up 1.12); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.02 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.56, the reference set-up 1.12). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.79) | $14 (0.33 / −0.01; $25,170; 0.39) | $1 (0.25 / −0.16; $2,838; 0.31) | **$22 (1.03 / 1.57; $8,432; 1.33)** | $2 (0.98 / 0.91; $917; 1.11) |
| `s1` (0.78) | $29 (0.55 / 0.89; $19,030; 0.88) | $2 (0.39 / 0.59; $1,837; 0.61) | $10 (0.35 / 1.22; $19,644; 0.91) | $1 (0.25 / 0.93; $1,730; 0.69) |
| `s1b` (0.99), delivered | $60 (1.10 / 1.21; $18,880; 1.34) | $7 (1.09 / 1.37; $2,050; 1.43) | $14 (0.42 / 0.34; $16,468; 0.41) | $3 (0.81 / 0.45; $1,411; 0.77) |
| `s2` (0.89) | $84 (0.87 / 1.40; $31,360; 1.26) | $7 (0.75 / 1.26; $3,473; 1.09) | **$28 (0.51 / 0.69; $14,634; 0.58)** | $4 (0.56 / 0.84; $1,520; 0.64) |

- Candidate `s1`, what differs from the delivered settings: `DoubleStochasticsPeriod` 6 → 14, `EntryEndHour` 20 → 22, `EntryStartHour` 2 → 6, `MacdSignalPeriod` 9 → 5 (on every market).
- Candidate `s2`, what differs from the delivered settings: `DoubleStochasticsPeriod` 6 → 18, `EntryEndHour` 20 → 22, `EntryStartHour` 2 → 6, `MacdSignalPeriod` 9 → 5, bar period (minutes) 52 → 26 (on every market).
- **On ES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1800 sets per market.

First-grid choice: DoubleStochasticsPeriod=14, EntryEndHour=22, EntryStartHour=6, ExitCrossLookback=1, MacdSignalPeriod=5, BarMinutes=52 (NQ); DoubleStochasticsPeriod=14, EntryEndHour=22, EntryStartHour=6, ExitCrossLookback=1, MacdSignalPeriod=5, BarMinutes=52 (ES).
Bars: [52, 73, 79, 82, 87] -> [26, 39, 52, 73] (lower edge, beyond it).

- DoubleStochasticsPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- EntryEndHour: NQ [22, 23], ES [22, 23] (upper edge, beyond it)
- EntryStartHour: NQ [5, 6, 7], ES [5, 6, 7] (refined: half-gaps)
- ExitCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- MacdSignalPeriod: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)

Sets per market per bar period: 54; per market: 216.

Extension (2026-12-01 13:22 Central, after the study of the runs above and before any run of the extension): the choice sits on the shortest bar period of both grids (26 minutes), so the bar periods [13, 18, 22] are added with the same sets; the study and the choice are made again on the whole second grid (7 bar periods, 378 sets per market).

</details>

- **Independent review** ([b11](../optimized-originals/reviews/b11.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 7, 8, 9; corrected or answered since: 6, 7, 8, 9. The reviewer on the weight of the evidence (figures as they were on that day): Only 103 of 1,800 sets met the trading-frequency requirement on both minis. Exactly **126/252** half-splits trigger the 0.50 weak-evidence threshold. The delivered neighborhood scored 0.65. Walk-forward was 0.72/−0.02 NQ/ES. Each mini gained in five/eight years. Doubled costs leave $57/$12, but the reference beat delivery on ES.
