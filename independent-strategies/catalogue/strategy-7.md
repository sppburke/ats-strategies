# Strategy 7: the author's open-source classes

Written 2026-11-30 22:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-7.md`](../../strategies/strategy-7.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 7 | NQ | Core | live | 50 | 200 | 36 | 1.11 | $34,630 | $693 | -$64,750 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 20). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy7202122`

*Version:* the author's release.

Strategy 7 enters when two crossovers agree at a primary bar close. An opposite pair of crossovers reverses the position, and session-close handling can flatten it.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the class evaluates MACD on Close with fast 12, slow 26 and smoothing 9. It also evaluates Double Stochastics on Close with period 10 and RSS on Close with EMA periods 10 and 40 and length 5. Both CrossAbove calls must be true with a one-bar lookback on the closing bar. The MACD default plot must cross above its average while the Double Stochastics K plot crosses above RSS. The strategy then calls EnterLong. If both plots cross below their respective comparison plots, it calls EnterShort. Each call submits a market entry.
- **Exits:** A qualifying opposite market entry reverses an open position. Native session-close handling uses IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class submits no explicit stop, target or other exit order.
- **Filters and limits:** BarsRequiredToTrade=20 and EntriesPerDirection=1. The update returns if BarsInProgress is nonzero or CurrentBars[0] is less than one. There is no custom time window, weekday selection, direction switch or profit or loss limit.
- **Size:** Each market entry uses Convert.ToInt32(DefaultQuantity). The Q3 2024 portfolio specifies one contract for each strategy.
- **Documented set-up:** The equity-futures minute table ending December 2022 lists MES and ES at 14 minutes, NQ and MNQ at 35 minutes and EMD at 16 minutes. These rows list no strategy parameters. The table specifies a 5 p.m. Eastern autoclose (4 p.m. Central). In August 2023 the author announced ES 48-minute, NQ 29-minute, RTY 48-minute and YM 44-minute setups. By the September 2023 backtest the chart listed NQ 18-minute and ES 58-minute bars. The December 2023 backtest used NQ 73 and 48 minutes. The backtest ending March 2024 listed BTC 81-minute and MBT 67-minute bars. The Q3 2024 forward-test sheet names this class on NQ 09-24 with 48-, 73- and 18-minute bars, one contract and an empty parameters column. It gives no intraday window. The release specifies MACD 12/26/9, Double Stochastics 10 and RSS 10/40/5.
- **Needs:** NinjaTrader MACD, Double Stochastics and Relative Spread Strength use the primary series. The strategy adds no data series and requires no tick-by-tick signal processing.
- **Limits:** The December 2022 table describes a secondary one-tick series. The author instructs backtesters to set High tick-based order fill resolution in Strategy Analyzer. The class defaults to OrderFillResolution=OrderFillResolution.Standard and has no AddDataSeries call. The 2026 book identifies the NQ deployment by strategy number. The source does not say which class file or bar period that deployment used.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-7.md:7-13`, `strategies/strategy-7.md:29-46`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-7/index.md:47-61`, `downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Strategies/Strategy7202122.cs:25-67`, `downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Strategies/Strategy7202122.cs:70-94`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:25-29`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-157`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:35-36`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:14-15`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:19-20`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:59-67`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1-1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:50-52`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:20-20`.

**Files.** [`Strategy7202122.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Strategies/Strategy7202122.cs), [`@DoubleStochastics.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Indicators/@DoubleStochastics.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Indicators/@EMA.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Indicators/@MACD.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Indicators/@MIN.cs), [`@RSI.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Indicators/@RSI.cs), [`@RSS.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Indicators/@RSS.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy-7-nt8__1X8Ei9fbsDpghH_7NY4T2yfgL-qX74VGw/src/Indicators/@SMA.cs).

**The author's published back-tests and sheets.**

139 rows of the author's own result sheets and posts name this class (97 forward test, 31 backtest, 11 optimization), in 28 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | BTC | 81 minute | 2024-01-01 to 2024-03-22 | $65,475 | 5.75 | -$2,825 | 29 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 20; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 20, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 20 |
| backtest | MBT | 67 minute | 2024-01-01 to 2024-03-22 | $1,731 | 4.68 | -$135 | 42 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 21; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 21, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 21 |
| backtest | NQ | 48 minute | 2022-12-22 to 2023-12-22 | $31,025 | 2.03 | -$13,605 | 47 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 15; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 15 |
| backtest | NQ | 73 minute | 2022-12-22 to 2023-12-22 | $26,645 | 2.09 | -$6,012 | 33 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 14 |
| backtest | NQ | 18 minute | 2022-09-08 to 2023-09-08 | $69,660 | 1.85 | -$13,605 | 115 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | EMD | 24 minute | 2022-09-08 to 2023-09-08 | $49,620 | 2.07 | -$5,880 | 83 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 83).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 3,116 | $8,330 | 0.02 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MES 14-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastEmaPeriod=10`, `RssSlowEmaPeriod=40`, `RssLength=5`, `MacdCrossLookbackBars=1`, `OscillatorCrossLookbackBars=1`.
- **To know before running it:** Documented on MES. Author's fills: the published tests used High order-fill resolution on one-tick data; this study fills on one-minute data, because tick history exists from late November 2025 only.
- **Comparison with the author's class:** 1,165 identical trades on NQ, 14-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.52 against -0.24 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.68 against -0.33). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy7202122Optimized.cs`](../optimized-originals/Strategy7202122Optimized.cs), labeled `Strategy7202122Optimized`; its defaults are the settings for NQ and MNQ on 14-minute bars. ES and MES: 14-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2810 trades), ES (2801 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 6, `MacdFastPeriod` 12 → 6, `MacdSlowPeriod` 26 → 20, `MacdSmoothPeriod` 9 → 6, `RssLength` 5 → 3, `RssSlowEmaPeriod` 40 → 12.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 6, `MacdFastPeriod` 12 → 6, `MacdSlowPeriod` 26 → 20, `MacdSmoothPeriod` 9 → 6, `RssLength` 5 → 3, `RssSlowEmaPeriod` 40 → 12.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,153 | −$59 | −0.35 | −0.46 | 0.90 | $152,440 |
| Optimized (delivered) | NQ | 2,776 | $88 | 0.40 | 0.57 | 1.09 | $121,265 |
| Reference set-up | MNQ | 1,094 | −$8 | −0.51 | −0.93 | 0.87 | $20,273 |
| Optimized (delivered) | MNQ | 2,630 | $1 | 0.05 | −0.17 | 1.01 | $15,065 |
| Reference set-up | ES | 1,228 | $28 | 0.32 | −0.51 | 1.09 | $57,929 |
| Optimized (delivered) | ES | 2,776 | $70 | 0.59 | 0.95 | 1.13 | $40,158 |
| Reference set-up | MES | 780 | $8 | 0.80 | 0.22 | 1.24 | $5,374 |
| Optimized (delivered) | MES | 1,769 | $5 | 0.41 | 0.84 | 1.09 | $4,822 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$59 → $88 (Sharpe −0.35 → 0.40, since 2024 −0.46 → 0.57); MNQ −$8 → $1 (Sharpe −0.51 → 0.05, since 2024 −0.93 → −0.17); ES $28 → $70 (Sharpe 0.32 → 0.59, since 2024 −0.51 → 0.95); MES $8 → $5 (Sharpe 0.80 → 0.41, since 2024 0.22 → 0.84). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MES.
- **With the costs doubled** (net result a day at one contract): NQ $88 → $46; MNQ $1 → −$4; ES $70 → $31; MES $5 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 609%; MNQ 4438%; ES 410%; MES 566%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $12,520, 2020 $53,510, 2021 −$13,250, 2022 −$56,035, 2023 $64,130, 2024 $58,125, 2025 −$81,530, 2026 $140,990; ES 2019 −$8,571, 2020 $23,481, 2021 −$19,556, 2022 $44,076, 2023 $4,248, 2024 $25,302, 2025 $64,184, 2026 $8,276.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 12: 0.25, 13: 0.44, **14: 0.61**, 15: −0.02, 16: 0.22 (mean 0.30; the five side by side 0.45, mean correlation of their daily results 0.26; 9% of their entries and 54% of their exits fall on the same time and side as one on another of the five charts); ES 12: −0.10, 13: 0.41, **14: 0.76**, 15: −0.09, 16: 0.09 (mean 0.21; the five side by side 0.35, mean correlation of their daily results 0.23; 9% of their entries and 54% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $688,764, $88 a day); two thirds up to 3 ($2,067,275, $187 a day); most net result a day at 6 contracts ($4,136,734, $223 a day); participation limit: not met even by one contract (59.0% of the entries and 58.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $70,551, $1 a day); two thirds up to 1 ($70,551, $1 a day); most net result a day at 1 contract ($70,551, $1 a day); participation limit: not met even by one contract (41.4% of the entries and 49.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $743,250, $129 a day); two thirds up to 8 ($2,974,179, $374 a day); most net result a day at 19 contracts ($7,067,538, $528 a day); participation limit: not met even by one contract (27.8% of the entries and 7.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $42,640, $5 a day); two thirds up to 3 ($127,955, $12 a day); most net result a day at 7 contracts ($298,676, $17 a day); participation limit: not met even by one contract (44.4% of the entries and 20.3% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 9.1% late there); 90% of the one-contract Sharpe ratio up to 2 ($137 a day, Sharpe 0.33), two thirds up to 3 ($156 a day, Sharpe 0.25); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 9.1% late there); 90% of the one-contract Sharpe ratio up to 3 ($169 a day, Sharpe 0.49), two thirds up to 12 ($488 a day, Sharpe 0.36).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.52 against −0.24 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.68 and −0.33): on NQ 0.48 over the whole history and 0.74 for 2024-26 (reference set-up: −0.33 and −0.44), on ES 0.46 and 1.07 (0.11 and −0.65), on MNQ 0.16 and 0.04 (−0.44 and −0.74), on MES 0.33 and 0.86 (0.54 and 0.04). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$1,705 together and 2024 to 2026 net $8,682. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.55 on NQ and 0.42 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.39 and 0.80 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MacdFastPeriod` 6 (the smallest value tested); `MacdSlowPeriod` 20 (the smallest value tested); `RssLength` 3 (the smallest value tested); `RssSlowEmaPeriod` 12 (the smallest value tested).
- Candidate `s1` scored −0.16. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.22. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.52. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.07 (the study's final choice, `s2`, on the same days 0.39, the reference set-up −0.33); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.55 (the study's final choice, `s2`, on the same days 0.39, the reference set-up −0.33); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.45 (the study's final choice, `s2`, on the same days 0.80, the reference set-up 0.06); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.42 (the study's final choice, `s2`, on the same days 0.80, the reference set-up 0.06). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.24) | −$59 (−0.35 / −0.46; $152,440; −0.38) | −$8 (−0.51 / −0.93; $20,273; −0.59) | $28 (0.32 / −0.51; $57,929; −0.27) | $8 (0.80 / 0.22; $5,374; 0.29) |
| `s1` (-0.16) | $25 (0.11 / −0.17; $125,485; −0.14) | $2 (0.08 / −0.49; $18,674; −0.28) | −$23 (−0.20 / 0.76; $164,813; 0.07) | −$4 (−0.27 / 0.04; $9,181; −0.28) |
| `s1b` (0.22) | −$3 (−0.01 / −0.21; $139,945; −0.21) | −$3 (−0.14 / −0.13; $18,230; −0.29) | **$79 (0.79 / 1.00; $37,279; 0.96)** | $3 (0.21 / 0.29; $10,009; 0.42) |
| `s2` (0.52), delivered | $88 (0.40 / 0.57; $121,265; 0.61) | $1 (0.05 / −0.17; $15,065; 0.10) | $70 (0.59 / 0.95; $40,158; 0.76) | $5 (0.41 / 0.84; $4,822; 0.60) |

- Candidate `s1`, what differs from the delivered settings: `MacdFastPeriod` 6 → 8, `MacdSlowPeriod` 20 → 26, `RssLength` 3 → 5, `RssSlowEmaPeriod` 12 → 24, bar period (minutes) 14 → 10 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `DoubleStochasticsPeriod` 6 → 10, `MacdFastPeriod` 6 → 12, `MacdSlowPeriod` 20 → 34, `MacdSmoothPeriod` 6 → 9, `RssLength` 3 → 5, `RssSlowEmaPeriod` 12 → 24, bar period (minutes) 14 → 10 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 576 sets per market.

First-grid choice: DoubleStochasticsPeriod=6, MacdFastPeriod=8, MacdSlowPeriod=26, MacdSmoothPeriod=6, RssFastEmaPeriod=10, RssLength=5, RssSlowEmaPeriod=24, BarMinutes=10 (NQ); DoubleStochasticsPeriod=6, MacdFastPeriod=8, MacdSlowPeriod=26, MacdSmoothPeriod=6, RssFastEmaPeriod=10, RssLength=5, RssSlowEmaPeriod=24, BarMinutes=10 (ES).
Bars: [10, 14, 18] -> [6, 8, 10, 14] (lower edge, beyond it).

- DoubleStochasticsPeriod: NQ [4, 6], ES [4, 6] (lower edge, beyond it (values dropped: grid cap))
- MacdFastPeriod: NQ [6, 8], ES [6, 8] (lower edge, beyond it (values dropped: grid cap))
- MacdSlowPeriod: NQ [20, 26], ES [20, 26] (lower edge, beyond it (values dropped: grid cap))
- MacdSmoothPeriod: NQ [4, 6], ES [4, 6] (lower edge, beyond it (values dropped: grid cap))
- RssFastEmaPeriod: NQ [6, 8, 10], ES [6, 8, 10] (lower edge, beyond it)
- RssLength: NQ [3, 4, 5], ES [3, 4, 5] (lower edge, beyond it)
- RssSlowEmaPeriod: NQ [12, 18, 24], ES [12, 18, 24] (lower edge, beyond it)

Sets per market per bar period: 432; per market: 1728.

</details>

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 8, 10, 12. The reviewer on the weight of the evidence (figures as they were on that day): Across 576/1,728 sets, s2 scored 0.72 with a 0.38 neighborhood and walk-forward −0.55/0.42. NQ lost $81,530 in 2025 and earned $140,990 in 2026. The best 5% supplied 609% of NQ net and 4,438% of MNQ net. Doubled costs leave $46/−$4/$31/−$1 on NQ/MNQ/ES/MES.
