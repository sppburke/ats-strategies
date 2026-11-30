# Strategy 7: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-7.md`](../../strategies/strategy-7.md).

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
- **State:** identical to the author's class at the reference set-up; the search is running.
