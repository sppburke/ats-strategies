# Strategy 62: the author's open-source classes

Written 2026-11-30 23:57 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-62.md`](../../strategies/strategy-62.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 62 | NQ | Core | live | 50 | 507 | 50.3 | 1.14 | $19,610 | $392 | -$9,885 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 31). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy62`

*Version:* the author's release.

Strategy 62 looks for a local peak in the standard deviation of closing prices and uses a recent MACD crossover to select direction. The same peak also triggers market exit instructions after the entry tests.

- **Entry rule:** On each primary bar close, require StdDev(Close, 14)[3] < StdDev(Close, 14)[2] and StdDev(Close, 14)[2] > StdDev(Close, 14)[1]. Under that condition, submit EnterLong at market if MACD(Close, 12, 26, 9).Default crosses above Avg within three bars. Independently test the same peak and submit EnterShort at market for a cross below within three bars. The strategy tests long first.
- **Exits:** After the two entry tests, the same strict standard-deviation peak calls ExitLong and then ExitShort for DefaultQuantity at market, regardless of a crossover. At data load the strategy calls SetProfitTarget twice in CalculationMode.Currency for the empty entry signal, first with Stoploss and then with Takeprofit. These are managed limit-target instructions. The code defaults are Stoploss=10000 and Takeprofit=10000. It defines no protective stop. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The strategy returns immediately for BarsInProgress != 0 or CurrentBars[0] < 3. The unlettered class has no clock, weekday or explicit flat-position filter.
- **Size:** The release describes one contract per instrument. Market entries and signal exits use Convert.ToInt32(DefaultQuantity), with no separate sizing property or scaling logic.
- **Documented set-up:** The February 2023 release covers a one-contract basket of EMD, ES, NQ, RTY and YM. Its unfiltered results table lists period 43 for NQ, and the article describes testing periods in minutes. The sheet for April 1, 2022 through April 1, 2023 shows EMD 54-minute, ES 53-minute, NQ 46-minute and YM 55-minute bars with Stoploss=10000 and Takeprofit=10000. The August 2023 update selected ES 59 minutes and RTY 55 minutes. The Q3 sheet through September 8, 2023 lists RTY 55 minutes and EMD 52 minutes with 1000 for Stoploss and 10000 for Takeprofit. The Q1 2024 sheet reports NQ 63 minutes with 798 for Stoploss and 93 for Takeprofit over December 22, 2022 through December 22, 2023. The July 2024 post shows that configuration in the January/February live portfolio. The October 5, 2025 alert table names NQ for one Strategy 62 row without giving its period or parameters. The October 12 recap lists 90- and 53-minute variants without an instrument or parameters on either row. The 2026 book lists NQ without a period, settings or session window.
- **Needs:** The class instantiates NinjaTrader StdDev and MACD on the primary Close and adds both indicators to the chart. The archive includes their standard sources. It also requests one-tick Last data for NQ 03-23. The primary signal does not read the tick series. OrderFillResolution=OrderFillResolution.Standard.
- **Limits:** The release text describes the MACD directions in reverse. The downloaded code buys the upward cross and sells short the downward cross. The name Stoploss describes an input that the source passes to a profit-target call.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Strategies/Strategy62.cs:26-62`, `downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Strategies/Strategy62.cs:64-76`, `downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Strategies/Strategy62.cs:79-109`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:193`, `downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Strategies/Strategy62.cs:113-124`, `strategies/strategy-62.md:21-36`, `strategies/strategy-62.md:39-45`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:86-90`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:100-121`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:95-98`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:94-95`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:147-149`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:52`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:51-57`, `data/ocr/21c0a021f77179567afce089d67841bfef26068a296093c850aab6839d5c2cd5.txt:14`, `content/ats-research/2025-10-05-ats-strategy-alerts-october-5-october/index.md:114-118`, `data/ocr/a226fdcbdb4c439ec8db765ff1e9e40557985ce0c25ee12a83f812c34b6677b6.txt:12`, `content/the-mudder-report/2025-10-12-mudder-report-and-ats-alerts-update/index.md:60-62`, `data/ocr/fd7daf30b626eeb3d8fed1ddb156f0ea10aee2ff720d317ff5df5907c1af3482.txt:11-12`, `forwardtest/book.csv:31`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:72-72`, `data/ocr/960bcce7a89484ca48974f0e0c87c47b188ab318e0d0e3136a502051d90f3f4f.txt:4-4`.

**Files.** [`Strategy62.cs`](../../downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Strategies/Strategy62.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Indicators/@MACD.cs), [`@StdDev.cs`](../../downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Indicators/@StdDev.cs).

**The author's published back-tests and sheets.**

84 rows of the author's own result sheets and posts name this class (68 forward test, 16 backtest), in 20 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 63 minute | 2022-12-22 to 2023-12-22 | $7,850 | 6.03 | -$5,060 | 105 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 52; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 52 |
| backtest | EMD | 52 minute | 2022-09-08 to 2023-09-08 | $38,330 | 1.78 | -$7,330 | 119 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | RTY | 55 minute | 2022-09-08 to 2023-09-08 | $23,790 | 2.56 | -$5,060 | 113 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 59 minute | 2022-07-01 to 2023-07-01 | $40,075 | 2.00 | -$8,212 | 125 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | RTY | 55 minute | 2022-07-01 to 2023-07-01 | $28,800 | 2.57 | -$4,845 | 124 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 46 minute | 2022-04-01 to 2023-04-01 | $54,775 | 1.71 | -$14,045 | 144 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:97`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 99 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 45).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 43 | 2019-01-01 to 2026-11-13 | 1,299 | -$36,030 | -0.17 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 1,299 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): EMD 54-minute bars; `Stoploss=10000`, `Takeprofit=10000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `StdDevPeriod=14`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `MacdCrossLookback=3`.
- **To know before running it:** Documented on EMD. Adds another instrument: NQ 12-26. Needs tick data: every run loads the fixed NQ 12-26 one-tick Last series. Signals and orders use only the primary series. Stoploss is passed to SetProfitTarget before Takeprofit for the same signal. The reference defines no protective stop.
- **Comparison with the author's class:** 985 identical trades on NQ, 54-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.28 against -0.87 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.46 against -0.71). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy62Optimized.cs`](../optimized-originals/Strategy62Optimized.cs), labeled `Strategy62Optimized`; its defaults are the settings for NQ and MNQ on 63-minute bars. ES and MES: 63-minute bars, and set `Stoploss=2000`. **On the micros the settings in account currency are one tenth:** MNQ `Stoploss=1000`, `Takeprofit=1000`; MES `Stoploss=200`, `Takeprofit=1000` (set them; nothing is converted by itself).
- **Changed from the reference set-up, NQ and MNQ:** `MacdCrossLookback` 3 → 2, `MacdFastPeriod` 12 → 16, `MacdSignalPeriod` 9 → 5, `MacdSlowPeriod` 26 → 34, `StdDevPeriod` 14 → 20, bar period (minutes) 54 → 63.
- **Changed from the reference set-up, ES and MES:** `Stoploss` 10000 → 2000, `MacdCrossLookback` 3 → 2, `MacdFastPeriod` 12 → 16, `MacdSignalPeriod` 9 → 5, `MacdSlowPeriod` 26 → 34, `StdDevPeriod` 14 → 20, bar period (minutes) 54 → 63.
- **On the micros** these settings are in account currency and are divided by ten: `Stoploss`, `Takeprofit`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 977 | −$49 | −0.45 | −0.65 | 0.86 | $127,185 |
| Optimized (delivered) | NQ | 836 | $54 | 0.53 | 1.73 | 1.19 | $79,820 |
| Reference set-up | MNQ | 948 | −$8 | −0.73 | −0.94 | 0.79 | $17,402 |
| Optimized (delivered) | MNQ | 792 | $5 | 0.46 | 1.76 | 1.16 | $9,508 |
| Reference set-up | ES | 978 | −$52 | −0.82 | −1.16 | 0.76 | $110,340 |
| Optimized (delivered) | ES | 806 | −$28 | −0.53 | −0.45 | 0.84 | $72,195 |
| Reference set-up | MES | 607 | −$8 | −1.14 | −1.36 | 0.68 | $11,100 |
| Optimized (delivered) | MES | 511 | −$8 | −1.15 | −1.13 | 0.68 | $10,564 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$49 → $54 (Sharpe −0.45 → 0.53, since 2024 −0.65 → 1.73); MNQ −$8 → $5 (Sharpe −0.73 → 0.46, since 2024 −0.94 → 1.76); ES −$52 → −$28 (Sharpe −0.82 → −0.53, since 2024 −1.16 → −0.45); MES −$8 → −$8 (Sharpe −1.14 → −1.15, since 2024 −1.36 → −1.13).
- **With the costs doubled** (net result a day at one contract): NQ $54 → $42; MNQ $5 → $3; ES −$28 → −$39; MES −$8 → −$9.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 268%; MNQ 308%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $8,560, 2020 −$8,730, 2021 $1,160, 2022 −$34,605, 2023 −$19,865, 2024 $90,070, 2025 $50,490, 2026 $22,920; ES 2019 $4,511, 2020 −$7,797, 2021 −$5,615, 2022 −$18,762, 2023 −$11,551, 2024 −$914, 2025 −$4,034, 2026 −$13,504.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $646,409, $100 a day); two thirds up to 8 ($2,597,983, $295 a day); most net result a day at 17 contracts ($5,540,750, $390 a day); participation limit: not met even by one contract (52.5% of the entries and 54.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $65,773, $9 a day); two thirds up to 8 ($263,514, $25 a day); most net result a day at 18 contracts ($595,795, $36 a day); participation limit: not met even by one contract (37.1% of the entries and 45.6% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (22.6% of the entries and 5.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (34.6% of the entries and 14.1% of those exits exceed it at one contract).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.28 against −0.87 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.46 and −0.71): on NQ 0.54 over the whole history and 1.82 for 2024-26 (reference set-up: −0.57 and −0.46), on ES −0.29 and −0.23 (−0.76 and −1.06), on MNQ 0.43 and 1.86 (−0.80 and −0.84), on MES −0.99 and −0.92 (−1.15 and −1.28). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$57,666 on ES and −$9,884 on MES, against $110,000 on NQ and $9,180 on MNQ. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$33,615 together and 2023 to 2026 net $143,615. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$4,880 together and 2023 to 2026 net $14,060. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.43 on NQ and −0.23 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.31 and −0.30 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MacdFastPeriod` 16 (the largest value tested); `MacdSignalPeriod` 5 (the smallest value tested); `MacdSlowPeriod` 34 (the largest value tested); `StdDevPeriod` 20 (the largest value tested); `Takeprofit` 10000 (the largest value tested); `BarMinutes` 63 (the largest value tested).
- Candidate `s1` scored 0.04. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.28. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.42 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.31, the reference set-up −0.24); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.43 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.31, the reference set-up −0.24); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.35 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.30, the reference set-up −0.84); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.23 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.30, the reference set-up −0.84). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.87) | −$49 (−0.45 / −0.65; $127,185; −0.52) | −$8 (−0.73 / −0.94; $17,402; −0.82) | −$52 (−0.82 / −1.16; $110,340; −0.91) | −$8 (−1.14 / −1.36; $11,100; −1.21) |
| `s1` (0.04) | $23 (0.27 / 0.83; $57,955; 0.58) | $1 (0.17 / 0.89; $5,982; 0.55) | −$16 (−0.34 / −0.54; $50,576; −0.22) | **−$6 (−1.04 / −0.90; $8,717; −0.74)** |
| `s1b` (0.28), delivered | $54 (0.53 / 1.73; $79,820; 1.18) | $5 (0.46 / 1.76; $9,508; 1.15) | −$28 (−0.53 / −0.45; $72,195; −0.26) | −$8 (−1.15 / −1.13; $10,564; −0.95) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `MacdSignalPeriod` 5 → 13, `MacdSlowPeriod` 34 → 18 (on every market).


### `Strategy62a`

*Version:* the author's release.

On Thursdays, Strategy62a uses a peak in the standard deviation of closes to qualify recent MACD crossovers. An upward crossover selects a long early in the day and a short later in the day, while the same volatility peak independently triggers position exits.

- **Entry rule:** On a primary bar close, StdDev(Close, 14)[3] must be strictly below its value two bars ago, which must strictly exceed its value one bar ago. CrossAbove or CrossBelow tests the main line of MACD(Close, 12, 26, 9) against its Avg signal line with a lookback of three bars. On Thursday, strictly after 00:00 and before 06:30, CrossAbove submits a long market entry and CrossBelow a short. Strictly after 08:00 and before 16:00, CrossBelow submits a long market entry and CrossAbove a short. The code tests both directions separately using the platform timestamp of the current bar.
- **Exits:** After testing all four entries, the same three-bar standard deviation peak causes both ExitLong and ExitShort market calls, including on bars that signaled entry. This exit has no clock, weekday or MACD requirement. SetStopLoss configures a stop-market order at a currency distance with StopLoss=10000 and simulated-stop flag false. SetProfitTarget configures a limit target at a currency distance with TakeProfit=10000. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. OnBarUpdate returns for nonprimary series or when the primary current-bar index is less than 3. All four entries test DayOfWeek.Thursday. There is no separate exit at either window boundary.
- **Size:** Each entry and explicit market exit requests Convert.ToInt32(DefaultQuantity). The class leaves the platform quantity in control. The release describes one contract per market.
- **Documented set-up:** The February 16, 2023 release discusses testing in minutes. Its time-filtered table lists 57 for NQ and 29 for ES under the parameter label Period. It does not explicitly identify the primary bar type or give the unit of Period. The release text gives Thursday windows of 00:00–06:30 and 08:00–16:00 Eastern. In Central time these span Wednesday 23:00 to Thursday 05:30 and Thursday 07:00 to 15:00. The class sets StopLoss=10000 and TakeProfit=10000. The release does not state a different value for either exit.
- **Needs:** NinjaTrader StdDev and MACD both use the primary Close series. The download bundles the platform indicator sources. The strategy adds no secondary series and requests no tick input for its signal. Its fill default is OrderFillResolution=OrderFillResolution.Standard.
- **Limits:** The time boundaries and Thursday test are hard-coded in the original class. On a Central platform the same numerical windows execute an hour later than the Eastern times in the release. The code issues both exit calls together and can do so on a bar that also signals an entry. The source does not say which order fills in that case. The article describes the unfiltered strategy as short on an upward MACD cross and long on a downward cross. Its downloaded class goes long on an upward cross and short on a downward cross. Strategy62a follows those downloaded directions early on Thursday and reverses them in the later window.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Strategies/Strategy62a.cs:26-58`, `downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Strategies/Strategy62a.cs:63-75`, `downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Strategies/Strategy62a.cs:78-105`, `downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Strategies/Strategy62a.cs:108-136`, `downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Strategies/Strategy62a.cs:140-151`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:27-31`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:72`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:86-96`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:100-104`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:106-116`, `downloads/gdrive/copy-of-strategy-62__1KN-z09k_PPw-aRd0leug1qUJZ1oANWa_/src/Strategies/Strategy62.cs:87-101`, `content/strategy-descriptions/2023-02-16-automated-trading-strategy-62/index.md:133-156`, `data/manifests/images.json:12621-12629`, `data/ocr/5e2edb3799f9d799d978e2b44ba7985d5e0b1dba776594397cd198ea4fc9c99f.txt:1-4`, `strategies/strategy-62.md:19-25`, `strategies/strategy-62.md:34-45`.

**Files.** [`Strategy62a.cs`](../../downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Strategies/Strategy62a.cs), [`@StdDev.cs`](../../downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Indicators/@StdDev.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-62a__1ZUAkyAiIsKbONG-Qj9E4HIfZRH3TzGVP/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 43 | 2019-01-01 to 2026-11-13 | 190 | $17,345 | 0.20 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 57-minute bars; `StopLoss=10000`, `TakeProfit=10000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `StdDevPeriod=14`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `MacdCrossLookback=3`, `EarlyStartHour=0`, `EarlyStartMinute=0`, `EarlyEndHour=6`, `EarlyEndMinute=30`, `DayStartHour=8`, `DayStartMinute=0`, `DayEndHour=16`, `DayEndMinute=0`.
- **To know before running it:** The reference uses platform time without Eastern-to-Central conversion. Thursday's published early window starts on Wednesday in Central time. Use the original clock literals for parity.
- **Comparison with the author's class:** 147 identical trades on NQ, 57-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** search finished; the final comparison runs are queued.
