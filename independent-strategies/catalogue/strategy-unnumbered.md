# Strategy unnumbered: the author's open-source classes

Written 2026-12-01 10:01 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Stddev`

*Version:* the author's release.

Stddev trades both directions on bar-close signals from R-squared and MACD. Each trade has a tick stop and target and can also exit on a MACD crossover or at session close.

- **Entry rule:** On the primary bar close, read the current values of RSquared(Close, 12) and MACD(Close, 12, 26, 9). If R-squared is strictly above 0.75, enter long at market when the MACD line is strictly above both its signal average and 10, or short at market when the line is strictly below both its signal average and −10. Entries use the current relationship between the lines without a crossover requirement.
- **Exits:** Submit a market exit from long when the MACD line crosses above its signal average over a one-bar lookback and the current MACD line is strictly below −10. Exit short at market when the line crosses below its average over one bar and the current MACD line is strictly above 10. Both sides use a limit profit target of Tp=40 ticks and a non-simulated stop-market order of Sl=40 ticks. Opposite entries can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20 and EntriesPerDirection=1. The update returns when BarsInProgress differs from zero or CurrentBars[0] is less than one. The source tests long entry, long exit, short entry and short exit in that order using separate if statements. It has no flat-position check, custom entry window, weekday selection or daily limit.
- **Size:** Each entry and each explicit MACD exit passes Convert.ToInt32(DefaultQuantity). The class supplies no separate size parameter. StopTargetHandling=StopTargetHandling.PerEntryExecution attaches protection per entry execution.
- **Documented set-up:** The source defaults are Diff=5, Sl=40 and Tp=40. It does not specify a market, primary bar type, period or trading window. The 53-minute NQ chart in the December 23, 2024 Strategy 90 post is assigned to Strategy 90, which the download lists separately from Stddev.
- **Needs:** The class uses the built-in RSquared and MACD indicators on Close and plots both. It adds no secondary series and requires no tick series.
- **Limits:** Diff=5 is declared and assigned but never participates in a calculation or order. Despite its class name, the strategy calculates R-squared and MACD and never calls the standard-deviation indicator.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs:25-60`, `downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs:61-85`, `downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs:87-117`, `downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs:119-140`, `strategies/strategy-75.md:24-32`, `strategies/strategy-75.md:47-56`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:2-4`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-139`, `strategies/strategy-90.md:44-46`, `content/strategy-descriptions/2024-12-23-automated-trading-strategy-90-a-systematic/index.md:72-72`, `strategies/strategy-105.md:24-29`, `strategies/strategy-105.md:35-43`, `content/newsletter/2025-11-24-automated-trading-strategy-105-the/index.md:2-4`, `content/newsletter/2025-11-24-automated-trading-strategy-105-the/index.md:232-232`, `forwardtest/README.md:6-11`, `forwardtest/README.md:54-57`, `forwardtest/book.csv:1-257`, `downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Stddev.cs:26-32`, `downloads/gdrive/strategy92__1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/src/Strategies/Stddev.cs:26-32`.

**Files.** [`Stddev.cs`](../../downloads/gdrive/strategy105__1fr25OjLHXqbx8c-vT0BrDmn5RfB3vyxS/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/ai-created-strategies-grok-manus-openai3-4__1S0tJP7-ISmAKA5nY5H3rhwEvcpjWow1R/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/ai6and9longshort__1BmDjve_TehJ3dwTkNgaVDM8tDdOoVDOB/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/claude__1TNZtgrSXYiWHp3_VFnJhRxGLM-fZ4f7e/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/strategy103-the-dog__1gTETxvEf707V6V4zBS-Fq6Uelid8exui/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/strategy90__13jL7cMp_JLCwXxejQka2hczKIUZqEvHU/src/Strategies/Stddev.cs), [`Stddev.cs`](../../downloads/gdrive/strategy92__1DCJYu3A-RUPAP66sXmUHcJKTypL9k9Or/src/Strategies/Stddev.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 53 | 2019-01-01 to 2026-11-13 | 7,458 | -$46,945 | -0.96 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `Diff=5`, `Sl=40`, `Tp=40`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RSquaredPeriod=12`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `RSquaredThreshold=0.75`, `MacdThreshold=10`, `ExitCrossLookback=1`.
- **To know before running it:** No class-specific chart or strategy number published: NQ 30-minute study fallback.
- **Comparison with the author's class:** 10,970 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score -1.55 against -2.64 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -1.28 against -2.00). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`StddevOptimized.cs`](../optimized-originals/StddevOptimized.cs), labeled `StddevOptimized`; its defaults are the settings for NQ and MNQ on 53-minute bars. ES and MES: 53-minute bars, and set `MacdThreshold=2`, `Sl=12`, `Tp=12`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MacdThreshold`, `Sl`, `Tp` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1688 trades), ES (1687 trades).
- **First search:** 5 of its 8 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 1,458 of the 1,458 parameter sets of the 3 runs NinjaTrader had made of the class by then. 2 of them were repeated in NinjaTrader afterwards: 972 of 972 parameter sets identical. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `RSquaredPeriod` 12 → 8, `RSquaredThreshold` 0.75 → 0.9, `Sl` 40 → 60, `Tp` 40 → 60, bar period (minutes) 30 → 53.
- **Changed from the reference set-up, ES and MES:** `MacdThreshold` 10 → 2, `RSquaredPeriod` 12 → 8, `RSquaredThreshold` 0.75 → 0.9, `Sl` 40 → 12, `Tp` 40 → 12, bar period (minutes) 30 → 53.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 10,912 | −$143 | −3.94 | −3.86 | 0.45 | $296,275 |
| Optimized (delivered) | NQ | 1,678 | −$14 | −0.79 | −0.91 | 0.81 | $33,842 |
| Reference set-up | MNQ | 10,739 | −$21 | −6.15 | −6.18 | 0.31 | $42,050 |
| Optimized (delivered) | MNQ | 1,604 | −$2 | −1.33 | −1.34 | 0.70 | $4,985 |
| Reference set-up | ES | 2,474 | −$21 | −0.63 | 0.21 | 0.85 | $75,348 |
| Optimized (delivered) | ES | 1,671 | −$19 | −2.24 | −2.17 | 0.56 | $40,228 |
| Reference set-up | MES | 1,884 | −$3 | −0.81 | −0.39 | 0.82 | $6,388 |
| Optimized (delivered) | MES | 1,136 | −$3 | −2.88 | −2.72 | 0.48 | $3,446 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$143 → −$14 (Sharpe −3.94 → −0.79, since 2024 −3.86 → −0.91); MNQ −$21 → −$2 (Sharpe −6.15 → −1.33, since 2024 −6.18 → −1.34); ES −$21 → −$19 (Sharpe −0.63 → −2.24, since 2024 0.21 → −2.17); MES −$3 → −$3 (Sharpe −0.81 → −2.88, since 2024 −0.39 → −2.72).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$14 → −$36; MNQ −$2 → −$5; ES −$19 → −$39; MES −$3 → −$6.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $2,646, 2020 −$7,381, 2021 −$4,003, 2022 −$7,785, 2023 $2,815, 2024 −$6,566, 2025 −$8,816, 2026 $1,094; ES 2019 −$2,843, 2020 −$7,357, 2021 −$4,346, 2022 −$5,617, 2023 −$3,909, 2024 −$2,029, 2025 −$10,404, 2026 −$3,030.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (50.3% of the entries and 50.5% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (33.5% of the entries and 33.4% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (19.7% of the entries and 15.1% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (31.8% of the entries and 22.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores −1.55 against −2.64 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −1.28 and −2.00): on NQ −0.50 over the whole history and −0.90 for 2024-26 (reference set-up: −3.50 and −4.01), on ES −1.91 and −1.81 (−0.60 and 0.11), on MNQ −1.04 and −1.29 (−5.65 and −6.22), on MES −2.56 and −2.38 (−0.82 and −0.44). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$27,996 on NQ and −$39,535 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.78 on NQ and −2.09 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.87 and −1.64 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `RSquaredPeriod` 8 (the smallest value tested); `RSquaredThreshold` 0.9 (the largest value tested); `Sl` 60 (the largest value tested); `Tp` 60 (the largest value tested); `BarMinutes` 53 (the largest value tested).
- Candidate `s1` (delivered) scored −1.55. It is the study's choice over the whole grid.
- Candidate `s1b` scored −1.62. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1d` scored −1.59. It was the first study's second candidate before that study was made again on 2026-12-01 (orders that go out together priced as one order; the second candidate measured from the chosen set itself); its runs had been made, so it stays in the comparison.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −1.36 (the study's final choice, `s1`, on the same days −0.87, the reference set-up −3.94); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.78 (the study's final choice, `s1`, on the same days −0.87, the reference set-up −3.94); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −2.24 (the study's final choice, `s1`, on the same days −1.64, the reference set-up −0.26); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −2.09 (the study's final choice, `s1`, on the same days −1.64, the reference set-up −0.26). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-2.64) | −$143 (−3.94 / −3.86; $296,275; −3.76) | −$21 (−6.15 / −6.18; $42,050; −5.93) | −$21 (−0.63 / 0.21; $75,348; −0.25) | −$3 (−0.81 / −0.39; $6,388; −0.63) |
| `s1` (-1.55), delivered | −$14 (−0.79 / −0.91; $33,842; −0.70) | −$2 (−1.33 / −1.34; $4,985; −1.16) | −$19 (−2.24 / −2.17; $40,228; −1.86) | −$3 (−2.88 / −2.72; $3,446; −2.47) |
| `s1b` (-1.62) | **−$9 (−0.66 / −0.72; $23,912; −0.77)** | **−$1 (−1.06 / −1.22; $3,203; −1.11)** | **−$16 (−1.92 / −1.99; $32,787; −1.75)** | −$2 (−2.99 / −3.05; $3,164; −2.87) |
| `s1d` (-1.59) | −$14 (−0.81 / −0.87; $34,113; −0.71) | −$2 (−1.37 / −1.31; $4,996; −1.20) | −$18 (−2.16 / −2.26; $37,253; −1.89) | −$3 (−2.93 / −2.83; $3,399; −2.57) |

- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `ExitCrossLookback` 1 → 2, `MacdThreshold` 10 → 15, `RSquaredPeriod` 8 → 16; ES and MES: `ExitCrossLookback` 1 → 2, `MacdThreshold` 2 → 3, `RSquaredPeriod` 8 → 16.
- Candidate `s1d`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `MacdThreshold` 10 → 15; ES and MES: `MacdThreshold` 2 → 3.

- **Independent review** ([b12](../optimized-originals/reviews/b12.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 5, 8; corrected or answered since: 3, 5, 8. 


### `ShowcaseFeed`

*Version:* the author's release.

ShowcaseFeed writes each selected simulation account’s unrealized dollar P&L and first open position to showcase_feed.csv. The dashboard builder combines these snapshots with closed-trade history to show realized and floating P&L.

- **Entry rule:** The class submits no entry orders. OnBarUpdate calls WriteFeed only in State.Realtime when at least 55 seconds have elapsed since the previous write attempt.
- **Exits:** There are no exit orders, stops or targets. IsExitOnSessionCloseStrategy=false.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The helper checks the local clock at each real-time bar close, skips elapsed times below 55 seconds and records the time before attempting the write. Regardless of which account hosts the helper, it scans Account.All and includes each account whose name starts with SimAccount or SimPM. The code has no trading window.
- **Size:** The helper has no order quantity. It reports the quantity and master instrument of the first position whose Quantity != 0, prefixing long quantities with a plus sign and other open quantities with a minus sign.
- **Documented set-up:** The July 25, 2026 instructions say to enable ShowcaseFeed on a one-minute NQ chart on a simulation or demo account. The July 23 source comment permits any chart and asks for one instance. The dashboard refreshes every five minutes and can show closed trades alone if the feed is omitted.
- **Needs:** The helper reads NinjaTrader Account.All, AccountItem.UnrealizedProfitLoss in Currency.UsDollar, and each account’s Positions collection. It has no indicator or secondary series and requests no tick data. It writes showcase_feed.csv under Core.Globals.UserDataDir, where the downstream showcase_build.py uses it for dashboard reporting.
- **Limits:** The dollar figure covers the whole account while the position text describes only the first nonzero position. If a P&L or position read throws, its field keeps its initial value of zero or flat. The write creates a temporary file, deletes the previous CSV if present and moves the temporary file into its place. File-operation exceptions are logged.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:2-4`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:25-28`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:105-107`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:119-130`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs:1-26`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs:28-51`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs:53-76`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs:78-84`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/showcase_build.py:216-236`, `downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/showcase_build.py:645-658`.

**Files.** [`ShowcaseFeed.cs`](../../downloads/gdrive/w4-dashboard-v1__1a-Dmsc80z8CNii0K4WqPUSIBAyETfAaq/src/W4_Dashboard/ShowcaseFeed.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

No optimized version: the class writes a file for the author's showcase website and sends no orders (its own Description says so).
