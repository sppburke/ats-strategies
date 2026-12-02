# Strategy 72: the author's open-source classes

Written 2026-12-02 10:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-72.md`](../../strategies/strategy-72.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 72 Equities | ES | Incubator | armed | 111 | 10 | 30 | 0.4 | -$1,838 | -$17 | -$2,475 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 154). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy72Equities`

*Version:* the author's release.

The strategy trades the primary market long when two signals agree on NQ, a recent upward MACD crossover on tick bars and a bullish engulfing pattern on minute bars. The same crossover can close the long independently of the candlestick pattern.

- **Entry rule:** With Calculate=Calculate.OnBarClose, OnBarUpdate evaluates the entry and crossover exit only on a primary bar close. CrossAbove tests whether the MACD line on Closes[1], calculated with periods 12, 26 and 9, crossed above its average within the last 10 bars. The strategy also requires CandlestickPattern1[0] == 1 on the latest NQ 15-minute bar. In a downtrend, the indicator requires the previous bar to close below its open, the current bar to close above its own open, the current close to exceed the previous open, and the current open to be below the previous close. It suppresses a new match if it found one on either of the preceding two bars. When both signals agree, EnterLong requests a market entry on the primary instrument.
- **Exits:** After testing the entry, the strategy independently tests the identical 10-bar upward crossover and calls ExitLong at market for DefaultQuantity. That call can occur on the same update as EnterLong. IsExitOnSessionCloseStrategy=true with ExitOnSessionCloseSeconds=30. The class defines no stop loss, profit target or short order.
- **Filters and limits:** BarsInProgress must equal 0. The code returns if CurrentBars[0] < 1, CurrentBars[1] < 10 or CurrentBars[2] < 0. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The sole strategy input is Trendstregnth=4, with a minimum of 1. The class contains no separate intraday window or P&L gate.
- **Size:** Both order calls convert NinjaTrader's DefaultQuantity to an integer. The release reports a one-contract NQ test. The September 29 follow-up used 100 shares for tests on NASDAQ-100 stocks.
- **Documented set-up:** The September 16, 2023 release shows NQ 51-minute and ES 46-minute primary bars for its September 13, 2022 through September 12, 2023 test. The Analyzer used Last prices, instrument trading hours, Standard fills and Trendstregnth=20. The author used NQ for both signal series across equities. The September 26 Q3 chart covers September 8, 2022 through September 8, 2023 and lists ES 58-minute and NQ 46-minute primary bars, both with trend strength 20 and no stop or target. The November 2026 ES deployment listing gives neither a primary period nor an intraday window.
- **Needs:** The built-in MACD reads closes from the added NQ 5,000-tick Last series and CandlestickPattern reads the NQ 15-minute Last series. Historical tick data is needed to form the 5,000-tick bars.
- **Limits:** The author explicitly describes the cross-up exit. The entry and exit conditions can be true on the same primary close, and the source does not say how overlapping order submissions fill in live trading.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs:25-32`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs:36-59`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs:60-69`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs:72-103`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Indicators/@CandlestickPattern.cs:86-90`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Indicators/@CandlestickPattern.cs:476-487`, `downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Indicators/@CandlestickPattern.cs:519-521`, `content/strategy-descriptions/2023-09-16-automated-trading-strategy-72/index.md:29-33`, `content/strategy-descriptions/2023-09-16-automated-trading-strategy-72/index.md:70-76`, `content/strategy-descriptions/2023-09-16-automated-trading-strategy-72/index.md:105-122`, `content/strategy-descriptions/2023-09-16-automated-trading-strategy-72/index.md:138-144`, `data/ocr/7de80338e9b3315c84f97cb5d4070b62ef2cd9622aad700abdae4891feea7563.txt:6-7`, `data/ocr/39bea226a29f42767f6ef2a339f6659c1d304c800fe311cecbb75c76dd33a30c.txt:4-24`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:2-5`, `content/newsletter/2023-09-26-automated-trading-strategies-q3-2023/index.md:39-45`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:135-137`, `content/newsletter/2023-09-29-strategy-72-follow-up-nasdaq-100/index.md:37-47`, `strategies/strategy-72.md:31-39`, `strategies/strategy-72.md:41-47`, `forwardtest/book.csv:154-154`.

**Files.** [`Strategy72Equities.cs`](../../downloads/gdrive/strategy72__1l8ExvdTa8O83aG8WBxzDfu-AHu1VmUBq/src/Strategies/Strategy72Equities.cs).

**The author's published back-tests and sheets.**

1066 rows of the author's own result sheets and posts name this class (1040 optimization, 14 backtest, 11 forward test, 1 other), in 6 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 46 minute | 2022-09-08 to 2023-09-08 | $16,050 | 4.21 | -$1,386 | 49 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 58 minute | 2022-09-08 to 2023-09-08 | $10,600 | 4.39 | -$737 | 49 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | EMD | 60 minute | 2022-09-08 to 2023-09-08 | $7,970 | 3.90 | -$910 | 35 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | YM | 46 minute | 2022-09-08 to 2023-09-08 | $7,020 | 4.42 | -$395 | 49 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | RTY | 60 minute | 2022-09-08 to 2023-09-08 | $4,200 | 4.23 | -$380 | 37 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | NKD | 58 minute | 2022-09-08 to 2023-09-08 | $2,325 | 8.15 | -$200 | 11 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 1056).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| ES | Minute 44 | 2019-01-01 to 2026-11-13 | 69 | $3,730 | 0.19 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 12-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 58-minute bars; `Trendstregnth=20`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `CrossLookbackBars=10`.
- **To know before running it:** Adds another instrument: NQ (the chart's contract month in the delivered class; 12-26 in the study's copy). Needs tick data: every primary market requires NQ Last tick history to build the 5,000-tick MACD bars. The earlier test machine’s tick history began in late November 2025, so verify coverage for the requested study period.
- **Comparison with the author's class:** 41 identical trades on NQ, 58-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 1.02 against 0.38 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.02 against 0.39). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-12-15 or later:** the delivered version makes 54 on NQ and 54 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy72EquitiesOptimized.cs`](../optimized-originals/Strategy72EquitiesOptimized.cs), labeled `Strategy72EquitiesOptimized`; its defaults are the settings for NQ and MNQ on 72-minute bars. ES and MES: 72-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (54 trades), ES (54 trades).
- **Changed from the reference set-up, NQ and MNQ:** `CrossLookbackBars` 10 → 14, `MacdSlowPeriod` 26 → 18, `Trendstregnth` 20 → 28, bar period (minutes) 58 → 72.
- **Changed from the reference set-up, ES and MES:** `CrossLookbackBars` 10 → 14, `MacdSlowPeriod` 26 → 18, `Trendstregnth` 20 → 28, bar period (minutes) 58 → 72.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 41 | $2 | 0.12 | 0.20 | 1.17 | $15,305 |
| Optimized (delivered) | NQ | 54 | $19 | 0.79 | 1.31 | 3.63 | $8,070 |
| Reference set-up | MNQ | 41 | $0.1 | 0.10 | 0.17 | 1.14 | $1,572 |
| Optimized (delivered) | MNQ | 54 | $2 | 0.80 | 1.29 | 3.56 | $809 |
| Reference set-up | ES | 41 | $2 | 0.32 | 0.53 | 1.55 | $4,503 |
| Optimized (delivered) | ES | 54 | $7 | 0.69 | 1.15 | 3.12 | $4,101 |
| Reference set-up | MES | 41 | $0.3 | 0.33 | 0.44 | 1.43 | $493 |
| Optimized (delivered) | MES | 54 | $1 | 0.82 | 1.08 | 2.91 | $420 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $2 → $19 (Sharpe 0.12 → 0.79, since 2024 0.20 → 1.31); MNQ $0.1 → $2 (Sharpe 0.10 → 0.80, since 2024 0.17 → 1.29); ES $2 → $7 (Sharpe 0.32 → 0.69, since 2024 0.53 → 1.15); MES $0.3 → $1 (Sharpe 0.33 → 0.82, since 2024 0.44 → 1.08).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $19 → $18; MNQ $2 → $2; ES $7 → $6; MES $1 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 53%; MNQ 54%; ES 58%; MES 62%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $275, 2026 $37,400; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$5, 2026 $13,251.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 68: 0.39, 70: −0.04, **72: 1.16**, 74: −0.09, 76: −0.73 (mean 0.14; the five side by side 0.26, mean correlation of their daily results 0.17; 12% of their entries and 17% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 68: 0.31, 70: −0.17, **72: 0.88**, 74: −0.23, 76: −0.83 (mean −0.01; the five side by side −0.05, mean correlation of their daily results 0.20; 12% of their entries and 17% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $515,864, $117 a day); two thirds up to 47 ($3,407,613, $567 a day); most net result a day at 141 contracts ($10,147,369, $919 a day); participation limit: not met even by one contract (57.4% of the entries and 50.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 18 contracts (capital about $135,120, $31 a day); two thirds up to 135 ($994,231, $167 a day); the net result a day still grows at 150 contracts, the largest size searched ($1,103,287, $179 a day); participation limit: up to 1 contract (3.7% of the entries and 0.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 10 contracts (capital about $295,338, $58 a day); two thirds up to 66 ($1,916,265, $279 a day); the net result a day still grows at 150 contracts, the largest size searched ($4,315,362, $436 a day); participation limit: not met even by one contract (9.3% of the entries and 11.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $26,042, $6 a day); two thirds up to 43 ($157,422, $27 a day); most net result a day at 129 contracts ($466,607, $44 a day); participation limit: not met even by one contract (14.8% of the entries and 16.7% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-12-15 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 10 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.3% late there; 89% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 10 ($176 a day, Sharpe 0.78), two thirds up to 10 ($176 a day, Sharpe 0.78); ES: at least nine tenths of the executed exits on time up to 30 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 3.7% late there; 91% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 30 ($178 a day, Sharpe 0.63), two thirds up to 30 ($178 a day, Sharpe 0.63).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 1.02 against 0.38 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.02 and 0.39): on NQ 0.87 over the whole history and 1.45 for 2024-26 (reference set-up: 0.27 and 0.44), on ES 0.66 and 1.09 (0.32 and 0.53), on MNQ 0.88 and 1.43 (0.25 and 0.41), on MES 0.78 and 1.03 (0.34 and 0.44). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.66. In 66% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half). **All of its trades fall on 2025-12-15 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `CrossLookbackBars` 14 (the largest value tested); `MacdSlowPeriod` 18 (the smallest value tested); `Trendstregnth` 28 (the largest value tested); `BarMinutes` 72 (the largest value tested).
- Candidate `s1` (delivered) scored 1.02. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.74. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.81. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Candidate `s1a` scored 0.51. It was the first study's choice before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s1d` scored 0.81. It was the first study's second candidate before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.38) | $2 (0.12 / 0.20; $15,305; 0.36) | $0.1 (0.10 / 0.17; $1,572; 0.33) | $2 (0.32 / 0.53; $4,503; 0.43) | $0.3 (0.33 / 0.44; $493; 0.39) |
| `s1` (1.02), delivered | $19 (0.79 / 1.31; $8,070; 1.16) | $2 (0.80 / 1.29; $809; 1.16) | $7 (0.69 / 1.15; $4,101; 0.88) | $1 (0.82 / 1.08; $420; 0.90) |
| `s1a` (0.51) | $10 (0.35 / 0.57; $14,430; 0.62) | $1 (0.34 / 0.55; $1,464; 0.60) | $3 (0.25 / 0.41; $6,016; 0.43) | $0.3 (0.24 / 0.32; $618; 0.40) |
| `s1b` (0.74) | $12 (0.56 / 0.93; $8,070; 0.89) | $1 (0.56 / 0.91; $809; 0.88) | $4 (0.44 / 0.73; $4,101; 0.60) | $1 (0.49 / 0.65; $420; 0.59) |
| `s1d` (0.81) | $19 (0.63 / 1.05; $11,335; 0.93) | $2 (0.63 / 1.02; $1,152; 0.91) | $5 (0.41 / 0.68; $6,685; 0.71) | $1 (0.44 / 0.58; $697; 0.69) |
| `s2` (0.81) | $17 (0.64 / 1.06; $5,540; 1.00) | $2 (0.63 / 1.02; $559; 0.98) | $4 (0.42 / 0.70; $2,439; 0.65) | $1 (0.42 / 0.54; $263; 0.59) |

- Candidate `s1a`, what differs from the delivered settings: `MacdFastPeriod` 12 → 7, `MacdSmoothPeriod` 9 → 5, `Trendstregnth` 28 → 20 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `MacdFastPeriod` 12 → 7, `MacdSmoothPeriod` 9 → 13 (on every market).
- Candidate `s1d`, what differs from the delivered settings: `MacdFastPeriod` 12 → 7, `MacdSlowPeriod` 18 → 26, `MacdSmoothPeriod` 9 → 5, `Trendstregnth` 28 → 20, bar period (minutes) 72 → 65 (on every market).
- Candidate `s2`, what differs from the delivered settings: `MacdFastPeriod` 12 → 5, `MacdSlowPeriod` 18 → 10, `MacdSmoothPeriod` 9 → 4, `Trendstregnth` 28 → 20, bar period (minutes) 72 → 65 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1620 sets per market.

First-grid choice: CrossLookbackBars=14, MacdFastPeriod=7, MacdSlowPeriod=18, MacdSmoothPeriod=5, Trendstregnth=20, BarMinutes=72 (NQ); CrossLookbackBars=14, MacdFastPeriod=7, MacdSlowPeriod=18, MacdSmoothPeriod=5, Trendstregnth=20, BarMinutes=72 (ES).
Bars: [44, 51, 58, 65, 72] -> [65, 72, 90, 108] (upper edge, beyond it).

- CrossLookbackBars: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- MacdFastPeriod: NQ [3, 5, 7], ES [3, 5, 7] (lower edge, beyond it)
- MacdSlowPeriod: NQ [10, 14, 18], ES [10, 14, 18] (lower edge, beyond it)
- MacdSmoothPeriod: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)
- Trendstregnth: NQ [16, 20, 24], ES [16, 20, 24] (refined: half-gaps)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b15](../optimized-originals/reviews/b15.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 2, 7, 12; corrected or answered since: 1, 2, 7, 12. The reviewer on the weight of the evidence (figures as they were on that day): The grids tried 1,620 and 972 sets per mini. The delivered neighborhood averaged 0.514, with neighbors from −0.155 to 0.847. Its four-market lead over s2 was only **0.8112 to 0.8062**. There were 81 trades per market, beginning December 12, 2025. Doubled costs leave $18/$4 per day on NQ/ES, with 89%/117% of net from the best 5%. Later bar-length runs move the NQ/ES scores from 0.93/0.71 at 65 minutes to **−0.26/−0.28 at 67**. The same upward crossover can submit both entry and exit.
- **Independent review** ([b19](../optimized-originals/reviews/b19.md), 2026-12-01 08:50; another model recomputed the choice and the figures from the raw run records): no finding concerns this class alone. The reviewer on the weight of the evidence (figures as they were on that day): Of 1,620 first-grid sets, 1,606 qualified. All 972 second-grid sets qualified. The training winner ranked below midpoint in 167/252 and 156/252 splits. Its delivered neighborhood ranged from −0.70 to 2.03. All four markets shared all 54 entry times and sides. Excluding the selected length, the four neighboring bar lengths averaged −0.12 NQ and −0.23 ES. The best 5% supplied 53%/58% of mini net. Doubled costs leave $17.73/$5.78 per full-calendar day.
