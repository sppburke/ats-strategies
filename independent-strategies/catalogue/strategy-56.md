# Strategy 56: the author's open-source classes

Written 2026-11-30 11:56 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-56.md`](../../strategies/strategy-56.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 56 | NQ | Core | live | 49 | 155 | 47.7 | 0.88 | -$15,310 | -$312 | -$43,260 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 208). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy56`

*Version:* the author's release.

Strategy56 takes long signals from the Fisher transform of a 90-bar volume-weighted moving average of closing prices and short signals from the transform of a 180-bar average. An upward cross can enter or exit a long, and a downward cross can enter or exit a short, according to four configurable levels.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy checks the primary series at each bar close. CrossAbove(FisherTransform1, EnterLongFischer, 1) submits a market buy when the 10-bar Fisher transform of VWMA(Close, 90) crosses strictly above the long entry level on the current bar. CrossBelow(FisherTransform2, EnterShortFischer, 1) submits a market short when the 10-bar Fisher transform of VWMA(Close, 180) crosses strictly below the short entry level on that bar. The source sets EnterLongFischer=0 and EnterShortFischer=0.
- **Exits:** The same long transform crossing above ExitLongFischer triggers a market exit from a long. The short transform crossing below ExitShortFischer triggers a market exit from a short. An opposite market entry can also reverse the held position. Both tests use a one-bar crossing lookback. Code defaults are ExitLongFischer=0 and ExitShortFischer=0. At State.DataLoaded the strategy also sets a stop-market order with StopLoss=10000 ticks and the simulated-stop flag set to false. It sets a limit order for the profit target with TakeProfit=10000 ticks. StopTargetHandling=StopTargetHandling.PerEntryExecution. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit with a 30-second lead setting.
- **Filters and limits:** BarsInProgress != 0 and CurrentBars[0] < 1 each return immediately. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The four signal tests run independently in long entry, long exit, short entry and short exit order. The code has no clock, weekday or position check on those tests.
- **Size:** Each entry and signal-based exit passes Convert.ToInt32(DefaultQuantity). The published Q2 model used one contract.
- **Documented set-up:** The October 2022 release defines 56 (1) with long/short entries at 0/0 and exits at 3/-3, and 56 (2) with entries at -3/3 and exits at 0/0. For September 1, 2021 through September 1, 2022 its tables show ES 32 minutes for 56 (1) and NQ 39 and ES 33 minutes for 56 (2). The author described the 10000-tick stop and target as unlimited. The master table for December 2021 through December 2022 and the May 2023 sheet for April 2022 through April 2023 both give NQ 30 minutes and ES 32 minutes with both entry levels at 0, the long and short exit levels at 3 and -3 respectively, and both brackets at 1,000 ticks. The July 2023 Q2 chart, corrected July 22, gives ES 44 minutes in data row 54 and NQ 46 minutes in row 55, at the same settings for July 1, 2022 through July 1, 2023. The author specifies the CME US Index Futures ETH template for reproduction. The master and April tables list autoclose at 17:00 Eastern (16:00 Central). The Q2 chart gives no narrower intraday window.
- **Needs:** The class uses NinjaTrader VWMA and FisherTransform indicators on the primary series. It adds no data series, calls no custom indicator and defines no tick callback.
- **Limits:** At the source defaults the long entry and exit test the same cross, as do the short entry and exit. The four independent checks can therefore issue entry and exit calls for one side on the same bar. The 10000-tick protection is finite in the code.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Strategies/Strategy56.cs:26-64`, `downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Strategies/Strategy56.cs:65-86`, `downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Strategies/Strategy56.cs:88-120`, `downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Strategies/Strategy56.cs:122-159`, `strategies/strategy-56.md:7-14`, `strategies/strategy-56.md:25-35`, `strategies/strategy-56.md:43-49`, `content/strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md:109-131`, `content/strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md:139-173`, `content/strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md:209-213`, `data/ocr/160d58db945f7eaa85002d7e2d49084b2595e45a2d017ebda588dfc68e5501d7.txt:5-5`, `data/ocr/dd06b825f3d089db841b4be2c9233406b68cca40a853203373fe2ddde4baacba.txt:5-7`, `content/newsletter/2023-05-13-automated-trading-strategies-q1-2023/index.md:4-4`, `content/newsletter/2023-05-13-automated-trading-strategies-q1-2023/index.md:26-26`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:84-85`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:4-4`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:28-28`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-126`, `content/newsletter/2023-07-22-stop-press-new-q2-backtest-results/index.md:4-4`, `content/newsletter/2023-07-22-stop-press-new-q2-backtest-results/index.md:67-67`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:142-142`, `strategies/strategy-56.md:30-35`, `content/the-mudder-report/2022-11-06-the-mudder-report-20-103022-110422/index.md:176-176`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:107-108`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`.

**Files.** [`Strategy56.cs`](../../downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Strategies/Strategy56.cs), [`@FisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Indicators/@FisherTransform.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Indicators/@MIN.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-56__1v1PDIWbA_kyVp6fRZ35V4TXptYZHI_Pi/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

68 rows of the author's own result sheets and posts name this class (53 forward test, 15 backtest), in 14 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 46 minute | 2022-07-01 to 2023-07-01 | $33,570 | 1.56 | -$21,945 | 101 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 44 minute | 2022-07-01 to 2023-07-01 | $29,825 | 1.65 | -$7,300 | 152 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | RTY | 50 minute | 2022-07-01 to 2023-07-01 | $17,370 | 1.66 | -$4,855 | 137 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 30 minute | 2022-04-01 to 2023-04-01 | $81,010 | 1.92 | -$13,745 | 162 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:85`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 86 |
| backtest | ES | 32 minute | 2022-04-01 to 2023-04-01 | $44,863 | 1.78 | -$11,462 | 157 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:84`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 85 |
| backtest | RTY | 17 minute | 2022-04-01 to 2023-04-01 | $25,540 | 1.60 | -$5,095 | 274 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:86`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 87 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 38).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 39 | 2019-01-01 to 2026-11-13 | 1,151 | $75,930 | 0.23 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 46-minute bars; `EnterLongFischer=0`, `EnterShortFischer=0`, `ExitLongFischer=3`, `ExitShortFischer=-3`, `StopLoss=1000`, `TakeProfit=1000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `LongVwmaPeriod=90`, `ShortVwmaPeriod=180`, `LongFisherPeriod=10`, `ShortFisherPeriod=10`, `CrossLookbackBars=1`.
- **Comparison with the author's class:** 752 identical trades on NQ, 46-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.

### `Strategy56c`

*Version:* the author's release.

Strategy56c applies a Fisher transform to a 90-bar volume-weighted moving average of closing prices for longs and a 180-bar average for shorts. Two sets of crossings let the strategy trade at both the middle and outer levels of each transform.

- **Entry rule:** On a primary bar close, FisherTransform(VWMA(Close, 90), 10) crossing strictly above EnterLongFischer or EnterLongFischer2 over one bar calls EnterLong. FisherTransform(VWMA(Close, 180), 10) crossing strictly below EnterShortFischer or EnterShortFischer2 over one bar calls EnterShort. Each condition is a separate one-bar CrossAbove or CrossBelow check ending at the current bar. The entries are market orders with empty signal names.
- **Exits:** The long transform crossing above ExitLongFischer or ExitrLongFischer2 calls ExitLong. The short transform crossing below ExitShortFischer or ExitShortFischer2 calls ExitShort. Each tests a one-bar cross on the closing bar and submits a market exit. SetStopLoss places a stop-market order with the simulated-stop flag false, and SetProfitTarget places a limit order. Both apply to all entries with tick distances of StopLoss=10000 and TakeProfit=10000. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. OnBarUpdate returns when BarsInProgress != 0 or CurrentBars[0] < 1. The strategy contains no clock, weekday or position gate in the eight crossing conditions. The source defaults are EnterLongFischer=0, EnterShortFischer=0, ExitLongFischer=0, ExitShortFischer=0, EnterLongFischer2=0, EnterShortFischer2=0, ExitrLongFischer2=0 and ExitShortFischer2=0.
- **Size:** Every market entry and every signal-driven market exit passes Convert.ToInt32(DefaultQuantity). The strategy defines no quantity input of its own.
- **Documented set-up:** The October 2022 combined-strategy table covers September 1, 2021 through September 1, 2022 and lists NQ 12-22 on 21-minute bars and ES 12-22 on 33-minute bars. In both rows the first group enters at 0 on either side and exits longs at 3 and shorts at -3. The second group enters longs at -3 and shorts at 3 and exits either side at 0. The stop and target are each 10,000 ticks. The table gives no intraday window. The author’s November 2022 Strategy Analyzer replication guide specifies the CME US Index Futures ETH session template.
- **Needs:** NinjaTrader VWMA and FisherTransform use the primary bar series. FisherTransform uses MAX and MIN internally. The download includes the four indicator sources. The strategy adds no data series and requests no tick data.
- **Limits:** The eight conditions run independently. Each group checks long entry, long exit, short entry and short exit in that order. At the code defaults all eight thresholds are zero, so both groups can make the same entry and exit calls. With the release settings, an upward long-side zero cross or a downward short-side zero cross still calls the first group’s entry and then the second group’s exit for that side on the same bar. The post calls the 10,000-tick brackets unlimited. The source submits finite orders.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-56.md:25-25`, `strategies/strategy-56.md:36-41`, `content/strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md:2-5`, `content/strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md:109-117`, `content/strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md:131-135`, `content/strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md:175-213`, `content/strategy-descriptions/2022-10-23-automated-trading-strategy-56/index.md:255-259`, `data/ocr/c2cfdebed86f1dfbc088f51808c790e7d8aaa2d2d7c5a7a90a50fcfec90f27a9.txt:1-6`, `downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Strategies/Strategy56c.cs:26-33`, `downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Strategies/Strategy56c.cs:35-69`, `downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Strategies/Strategy56c.cs:70-89`, `downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Strategies/Strategy56c.cs:92-122`, `downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Strategies/Strategy56c.cs:124-148`, `downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Strategies/Strategy56c.cs:150-209`, `downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Indicators/@FisherTransform.cs:47-55`, `content/the-mudder-report/2023-07-13-the-mudder-report-30-61123-7723-week/index.md:59-59`, `downloads/gsheet/forward-test-update-3-7-2024-subscriber-only__1jUrDBdky73N2osysc7dNijDInU7cDjefyYcjI-3Xqbk/sheets/03-2024-forward-test-nq-only.csv:2-2`, `downloads/gsheet/forward-test-update-3-7-2024-subscriber-only__1jUrDBdky73N2osysc7dNijDInU7cDjefyYcjI-3Xqbk/sheets/03-2024-forward-test-nq-only.csv:24-24`, `forwardtest/README.md:266-266`, `content/the-mudder-report/2022-11-06-the-mudder-report-20-103022-110422/index.md:173-176`, `content/ats-research/2024-05-28-mudder-report-ats-forward-test-update/index.md:71-79`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:176-181`, `strategies/strategy-56.md:45-49`.

**Files.** [`Strategy56c.cs`](../../downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Strategies/Strategy56c.cs), [`@FisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Indicators/@FisherTransform.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Indicators/@MIN.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-56c__1Jw3ya0gU_-Fmoy8dmwZ4NCO5-vLRK-1F/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

49 rows of the author's own result sheets and posts name this class (49 forward test), in 13 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ |  |  | $34,650 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 143 |
| forward test | NQ |  |  | $34,650 |  |  |  | `downloads/gsheet/ats-forward-test-ending-9-29__1JoYpoTSyp9cJ9kwzVs4YU3FB_uzY38q_RKKg3UfBmas/ATS Forward Test Ending 9_29.xlsx`, sheet "TPS", row 30 |
| forward test | NQ |  |  | $34,650 |  |  |  | `downloads/gsheet/ats-forward-test__1FLyATcq5iwCl_sDm4iwr2lzGOFWINnY1BFzd3aI5y04/ATS Forward Test.xlsx`, sheet "Sheet2", row 29 |
| forward test |  |  | 2023-01-03 | $6,130 |  |  |  | `downloads/gsheet/ats-forward-test__1FLyATcq5iwCl_sDm4iwr2lzGOFWINnY1BFzd3aI5y04/ATS Forward Test.xlsx`, sheet "Sheet2", row 28 |
| forward test | NQ |  | 2024-01-01 | $3,015 |  |  | 72 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf`; the same result in `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test |  |  |  | -$3,910 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 18 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 14).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 39 | 2019-01-01 to 2026-11-13 | 1,151 | $75,930 | 0.23 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 21-minute bars; `EnterLongFischer=0`, `EnterShortFischer=0`, `ExitLongFischer=3`, `ExitShortFischer=-3`, `StopLoss=10000`, `TakeProfit=10000`, `EnterLongFischer2=-3`, `EnterShortFischer2=3`, `ExitrLongFischer2=0`, `ExitShortFischer2=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `LongVwmaPeriod=90`, `LongFisherPeriod=10`, `ShortVwmaPeriod=180`, `ShortFisherPeriod=10`, `CrossLookbackBars=1`.
- **Comparison with the author's class:** 2,703 identical trades on NQ, 21-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
