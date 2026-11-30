# Strategy 25: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-25.md`](../../strategies/strategy-25.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 25 | NQ | Observe | live | 4 | 2 | 50 | 1.78 | $3,140 | $785 | -$4,035 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 76). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy25`

*Version:* the author's release.

The strategy uses volume-weighted moving-average crosses on two NQ time frames. It checks the 15-minute input for short entries and the 5-minute input for long entries whenever the primary bar closes.

- **Entry rule:** Calculate=Calculate.OnBarClose. After the series guards pass, CrossBelow(VWMA1, VWMA2, 1) on 15-minute closes requests a short market entry when the 90-bar VWMA crosses below the 180-bar VWMA over a one-bar lookback. A separate CrossAbove(VWMA3, VWMA4, 1) on 5-minute closes then requests a long market entry when the 90-bar VWMA crosses above the 180-bar VWMA over a one-bar lookback. Both calls use an empty signal name. If both crosses qualify on one primary update, the short call comes first.
- **Exits:** An opposite managed market entry can reverse the open position. The class contains no separate exit, stop-loss or profit-target order. Its native defaults are IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class description and release post instruct the operator to disable that exit.
- **Filters and limits:** Only BarsInProgress=0 reaches the entry logic. All three CurrentBars indexes must be at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no time-of-day or weekday gate. The two public parameters default to VMA1period=45 and VMA2period=180, but neither is read by an indicator or signal.
- **Size:** EnterShort and EnterLong both pass Convert.ToInt32(DefaultQuantity). The class has no sizing formula. The June 2024 portfolio announcement specifies one contract. The July update allows up to five successive one-contract entries in the same direction.
- **Documented set-up:** The 2021 release gives NQ, a 5-minute long input and a 15-minute short input with 90/180 VWMAs and no exit at 5 p.m. Eastern (4 p.m. Central). A March 2022 results sheet lists 5-minute NQ for both legs and no exit on close, while the downloaded code fixes the short input at 15 minutes. The sheet ending December 2022 lists 46-minute NQ at 45/180 under a 5 p.m. Eastern autoclose header. The sheet ending September 2023 lists 32-minute NQ and ES at 45/180. The Q1 2024 table lists 70-, 66- and 65-minute NQ charts at 45/180. The Q3 2024 portfolio, scheduled to start July 7, lists 15- and 66-minute NQ and 61-minute ES at VMA1period=45 and VMA2period=180. Its sheet gives no per-strategy session window. On July 15 the author reported that each Q3 strategy could take up to five entries per direction.
- **Needs:** The NinjaTrader VWMA uses close and volume data. The archive includes the NinjaTrader VWMA source. The strategy adds 5-minute and 15-minute Last-price series for NQ 06-23. The signal runs on minute-bar inputs and has no added tick series.
- **Limits:** The downloaded strategy always draws the two indicator inputs from its named NQ contract, including when a different primary market submits orders. Its code declares OrderFillResolution=OrderFillResolution.High even though the class adds two series. The 2026 forward-test listing does not establish which settings that deployment used.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-25.md:7-13`, `strategies/strategy-25.md:20-31`, `strategies/strategy-25.md:33-39`, `content/strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md:45-65`, `content/strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md:96-107`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs:26-35`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs:38-75`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs:79-115`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Indicators/@VWMA.cs:29-38`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Indicators/@VWMA.cs:55-89`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:30-30`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:45-45`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:48-49`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:22-24`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:52-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-67`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1-1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:96-96`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:102-103`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:217-220`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:95-97`.

**Files.** [`Strategy25.cs`](../../downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

67 rows of the author's own result sheets and posts name this class (43 forward test, 24 backtest), in 17 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 70 minute | 2022-12-22 to 2023-12-22 | $56,895 | 5.74 | -$5,500 | 40 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 22; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 22 |
| backtest | NQ | 66 minute | 2022-12-22 to 2023-12-22 | $30,815 | 3.70 | -$3,050 | 34 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 23 |
| backtest | NQ | 65 minute | 2022-12-22 to 2023-12-22 | $30,770 | 3.50 | -$7,955 | 33 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 24 |
| backtest | NQ | 32 minute | 2022-09-08 to 2023-09-08 | $49,615 | 2.41 | -$7,165 | 58 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 32 minute | 2022-09-08 to 2023-09-08 | $28,987 | 2.37 | -$5,950 | 58 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | YM | 32 minute | 2022-09-08 to 2023-09-08 | $21,335 | 2.69 | -$3,910 | 32 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 45).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 606 | $38,035 | 0.15 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 66-minute bars; `VMA1period=45`, `VMA2period=180`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ShortFastPeriod=90`, `ShortSlowPeriod=180`, `LongFastPeriod=90`, `LongSlowPeriod=180`, `ShortCrossLookback=1`, `LongCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). The original VMA1period and VMA2period properties are unused. The reference names NQ 12-26 even on other primaries. Use NQ 12-26 for trade-list parity. Use Standard fill resolution for the multi-series strategy despite its native High default. Q3 2024 permits up to five one-contract entries in the same direction.
- **Comparison with the author's class:** 288 identical trades on NQ, 66-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False, `EntriesPerDirection` 5 in the Analyzer).
- **State:** identical to the author's class at the reference set-up; the search is running.
