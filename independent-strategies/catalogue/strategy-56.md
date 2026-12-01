# Strategy 56: the author's open-source classes

Written 2026-12-01 08:31 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-56.md`](../../strategies/strategy-56.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 56 | NQ | Core | live | 49 | 155 | 47.7 | 0.88 | -$15,310 | -$312 | -$43,260 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 208). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 46-minute bars; `EnterLongFischer=0`, `EnterShortFischer=0`, `ExitLongFischer=3`, `ExitShortFischer=-3`, `StopLoss=1000`, `TakeProfit=1000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `LongVwmaPeriod=90`, `ShortVwmaPeriod=180`, `LongFisherPeriod=10`, `ShortFisherPeriod=10`, `CrossLookbackBars=1`.
- **Comparison with the author's class:** 752 identical trades on NQ, 46-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.75 against 0.09 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.83 against 0.19). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy56Optimized.cs`](../optimized-originals/Strategy56Optimized.cs), labeled `Strategy56Optimized`; its defaults are the settings for NQ and MNQ on 53-minute bars. ES and MES: 53-minute bars, and set `StopLoss=50`, `TakeProfit=1000`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `StopLoss`, `TakeProfit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1084 trades), ES (1145 trades).
- **Changed from the reference set-up, NQ and MNQ:** `TakeProfit` 1000 → 10000, `EnterShortFischer` 0 → -3, `ExitLongFischer` 3 → 6, `LongVwmaPeriod` 90 → 45, `StopLoss` 1000 → 250, bar period (minutes) 46 → 53.
- **Changed from the reference set-up, ES and MES:** `EnterShortFischer` 0 → -3, `ExitLongFischer` 3 → 6, `LongVwmaPeriod` 90 → 45, `StopLoss` 1000 → 50, bar period (minutes) 46 → 53.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 742 | $45 | 0.56 | 0.42 | 1.20 | $38,211 |
| Optimized (delivered) | NQ | 1,075 | $49 | 0.55 | 1.02 | 1.16 | $24,642 |
| Reference set-up | MNQ | 698 | $3 | 0.36 | 0.37 | 1.12 | $3,220 |
| Optimized (delivered) | MNQ | 1,005 | $3 | 0.36 | 0.39 | 1.10 | $2,704 |
| Reference set-up | ES | 787 | −$10 | −0.17 | 0.23 | 0.94 | $40,529 |
| Optimized (delivered) | ES | 1,135 | $40 | 0.73 | 1.32 | 1.22 | $30,538 |
| Reference set-up | MES | 491 | −$1 | −0.17 | 0.13 | 0.94 | $3,885 |
| Optimized (delivered) | MES | 703 | $6 | 0.91 | 0.86 | 1.29 | $1,320 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $45 → $49 (Sharpe 0.56 → 0.55, since 2024 0.42 → 1.02); MNQ $3 → $3 (Sharpe 0.36 → 0.36, since 2024 0.37 → 0.39); ES −$10 → $40 (Sharpe −0.17 → 0.73, since 2024 0.23 → 1.32); MES −$1 → $6 (Sharpe −0.17 → 0.91, since 2024 0.13 → 0.86).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $49 → $31; MNQ $3 → $1; ES $40 → $23; MES $6 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 341%; MNQ 519%; ES 261%; MES 210%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$763, 2020 $21, 2021 $184, 2022 $31,963, 2023 −$10,919, 2024 $22,340, 2025 $29,077, 2026 $28,749; ES 2019 $7,379, 2020 −$12,758, 2021 −$1,119, 2022 $22,774, 2023 $1,913, 2024 $24,025, 2025 $22,186, 2026 $17,534.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 49: 0.11, 51: 0.30, **53: 0.68**, 55: 0.32, 57: 0.24 (mean 0.33; the five side by side 0.46, mean correlation of their daily results 0.47; 0% of their entries and 50% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 49: −0.03, 51: 0.23, **53: 0.99**, 55: −0.17, 57: 0.12 (mean 0.23; the five side by side 0.35, mean correlation of their daily results 0.44; 0% of their entries and 49% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $287,706, $49 a day); two thirds up to 5 ($1,440,055, $167 a day); most net result a day at 10 contracts ($2,882,926, $213 a day); participation limit: not met even by one contract (60.2% of the entries and 48.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $28,786, $3 a day); two thirds up to 3 ($86,398, $7 a day); most net result a day at 7 contracts ($201,728, $10 a day); participation limit: not met even by one contract (46.6% of the entries and 38.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $522,039, $109 a day); two thirds up to 12 ($2,089,774, $328 a day); most net result a day at 33 contracts ($5,754,959, $506 a day); participation limit: not met even by one contract (25.9% of the entries and 5.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $58,075, $15 a day); two thirds up to 11 ($213,119, $42 a day); most net result a day at 31 contracts ($601,708, $66 a day); participation limit: not met even by one contract (42.7% of the entries and 15.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the largest size of the tested ladder that still does; 8.0% late there; 88% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 3 ($162 a day, Sharpe 0.62), two thirds up to 3 ($162 a day, Sharpe 0.62); ES: at least nine tenths of the executed exits on time up to 10 contracts (the largest size of the tested ladder that still does; 9.9% late there; 92% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 3 ($111 a day, Sharpe 0.68), two thirds up to 10 ($320 a day, Sharpe 0.59).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.75 against 0.09 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.83 and 0.19): on NQ 0.37 over the whole history and 1.00 for 2024-26 (reference set-up: 0.82 and 0.38), on ES 0.61 and 1.36 (−0.26 and −0.16), on MNQ 0.29 and 0.44 (0.40 and 0.26), on MES 0.96 and 0.96 (−0.48 and −0.26). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.03 on NQ and −0.51 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.51 and 0.92 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.59. In 59% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EnterShortFischer` -3 (the smallest value tested); `ExitLongFischer` 6 (the largest value tested); `LongVwmaPeriod` 45 (the smallest value tested); `StopLoss` 250 (the smallest value tested); `TakeProfit` 10000 (the largest value tested).
- Candidate `s1` scored 0.71. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.55. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.75. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.09 (the study's final choice, `s2`, on the same days 0.51, the reference set-up 0.81); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.03 (the study's final choice, `s2`, on the same days 0.51, the reference set-up 0.81); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.18 (the study's final choice, `s2`, on the same days 0.92, the reference set-up −0.35); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.51 (the study's final choice, `s2`, on the same days 0.92, the reference set-up −0.35). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.09) | $45 (0.56 / 0.42; $38,211; 0.60) | $3 (0.36 / 0.37; $3,220; 0.33) | −$10 (−0.17 / 0.23; $40,529; −0.21) | −$1 (−0.17 / 0.13; $3,885; −0.37) |
| `s1` (0.71) | $40 (0.52 / 0.15; $29,064; 0.34) | $3 (0.34 / 0.28; $3,601; 0.36) | $32 (0.69 / 1.45; $17,565; 1.01) | $5 (0.97 / 1.43; $966; 1.13) |
| `s1b` (0.55) | $29 (0.39 / 0.28; $23,599; 0.33) | $1 (0.09 / 0.09; $2,819; 0.17) | $18 (0.46 / 1.32; $21,838; 0.84) | $3 (0.68 / 1.16; $2,133; 0.84) |
| `s2` (0.75), delivered | $49 (0.55 / 1.02; $24,642; 0.68) | $3 (0.36 / 0.39; $2,704; 0.36) | $40 (0.73 / 1.32; $30,538; 0.99) | $6 (0.91 / 0.86; $1,320; 0.96) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `EnterShortFischer` -3 → 0, `ExitLongFischer` 6 → 3, `LongVwmaPeriod` 45 → 60, `StopLoss` 250 → 500, bar period (minutes) 53 → 46; ES and MES: `EnterShortFischer` -3 → 0, `ExitLongFischer` 6 → 3, `LongVwmaPeriod` 45 → 60, `StopLoss` 50 → 100, bar period (minutes) 53 → 46.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `TakeProfit` 10000 → 1000, `EnterShortFischer` -3 → 0, `ExitLongFischer` 6 → 3, `LongVwmaPeriod` 45 → 60, `ShortVwmaPeriod` 180 → 120, `StopLoss` 250 → 500, bar period (minutes) 53 → 46; ES and MES: `TakeProfit` 1000 → 200, `EnterShortFischer` -3 → 0, `ExitLongFischer` 6 → 3, `LongVwmaPeriod` 45 → 60, `ShortVwmaPeriod` 180 → 120, `StopLoss` 50 → 100, bar period (minutes) 53 → 46.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5760 sets per market.

First-grid choice: CrossLookbackBars=1, EnterLongFischer=0, EnterShortFischer=0, ExitLongFischer=3, ExitShortFischer=-3, LongVwmaPeriod=60, ShortVwmaPeriod=180, StopLoss=500, TakeProfit=10000, BarMinutes=46 (NQ); CrossLookbackBars=1, EnterLongFischer=0, EnterShortFischer=0, ExitLongFischer=3, ExitShortFischer=-3, LongVwmaPeriod=60, ShortVwmaPeriod=180, StopLoss=100, TakeProfit=1000, BarMinutes=46 (ES).
Bars: [32, 39, 46, 53, 60] -> [39, 42, 46, 50, 53] (refined: half-gaps (neighbours and midpoints)).

- CrossLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- EnterLongFischer: NQ [0, 3], ES [0, 3] (upper edge, beyond it (values dropped: grid cap))
- EnterShortFischer: NQ [-3, 0], ES [-3, 0] (lower edge, beyond it (values dropped: grid cap))
- ExitLongFischer: NQ [3, 6], ES [3, 6] (upper edge, beyond it (values dropped: grid cap))
- ExitShortFischer: NQ [-6, -3], ES [-6, -3] (lower edge, beyond it (values dropped: grid cap))
- LongVwmaPeriod: NQ [45, 60], ES [45, 60] (lower edge, beyond it (values dropped: grid cap))
- ShortVwmaPeriod: NQ [180, 225, 270], ES [180, 225, 270] (upper edge, beyond it)
- StopLoss: NQ [250, 375, 500], ES [50, 75, 100] (lower edge, beyond it)
- TakeProfit: NQ [10000], ES [1000] (upper edge is an 'off' value: kept)

Sets per market per bar period: 288; per market: 1440.

</details>

- **Independent review** ([b02](../optimized-originals/reviews/b02.md), 2026-11-30; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 3, 4, 7, 9, 10, 11; corrected or answered since: 2, 11. The reviewer on the weight of the evidence (figures as they were on that day): Across 5,760/1,440 settings the lower-half counts were 116/252 and 148/252. The second winner scored 0.854, or 0.566 averaged with its eight neighbors. Annual joint selection scored −0.03/−0.51. The last three years supplied $80,335 of roughly $100,000 NQ net. Best-5% shares were 339%/261% on the minis. Doubled costs leave $32/$23 per day. Both the calendar and the treatment of coincident crosses affect which settings win.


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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 21-minute bars; `EnterLongFischer=0`, `EnterShortFischer=0`, `ExitLongFischer=3`, `ExitShortFischer=-3`, `StopLoss=10000`, `TakeProfit=10000`, `EnterLongFischer2=-3`, `EnterShortFischer2=3`, `ExitrLongFischer2=0`, `ExitShortFischer2=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `LongVwmaPeriod=90`, `LongFisherPeriod=10`, `ShortVwmaPeriod=180`, `ShortFisherPeriod=10`, `CrossLookbackBars=1`.
- **Comparison with the author's class:** 2,703 identical trades on NQ, 21-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.31 against -0.42 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.40 against -0.45). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy56cOptimized.cs`](../optimized-originals/Strategy56cOptimized.cs), labeled `Strategy56cOptimized`; its defaults are the settings for NQ and MNQ on 21-minute bars. ES and MES: 21-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2547 trades), ES (2691 trades).
- **Changed from the reference set-up, NQ and MNQ:** `ExitLongFischer` 3 → 4, `ExitShortFischer` -3 → -4, `ShortVwmaPeriod` 180 → 252.
- **Changed from the reference set-up, ES and MES:** `ExitLongFischer` 3 → 4, `ExitShortFischer` -3 → -4, `ShortVwmaPeriod` 180 → 252.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,678 | $1 | 0.01 | −0.68 | 1.00 | $85,269 |
| Optimized (delivered) | NQ | 2,521 | $45 | 0.39 | 0.92 | 1.10 | $65,389 |
| Reference set-up | MNQ | 2,514 | −$1 | −0.10 | 0.11 | 0.98 | $8,693 |
| Optimized (delivered) | MNQ | 2,371 | $7 | 0.58 | 1.25 | 1.15 | $5,502 |
| Reference set-up | ES | 2,846 | −$29 | −0.48 | −0.05 | 0.90 | $95,861 |
| Optimized (delivered) | ES | 2,664 | −$8 | −0.12 | 0.60 | 0.97 | $64,938 |
| Reference set-up | MES | 1,744 | −$3 | −0.50 | −0.15 | 0.89 | $6,115 |
| Optimized (delivered) | MES | 1,616 | −$4 | −0.48 | −0.14 | 0.90 | $7,661 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $1 → $45 (Sharpe 0.01 → 0.39, since 2024 −0.68 → 0.92); MNQ −$1 → $7 (Sharpe −0.10 → 0.58, since 2024 0.11 → 1.25); ES −$29 → −$8 (Sharpe −0.48 → −0.12, since 2024 −0.05 → 0.60); MES −$3 → −$4 (Sharpe −0.50 → −0.48, since 2024 −0.15 → −0.14). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $45 → $8; MNQ $7 → $2; ES −$8 → −$44; MES −$4 → −$9.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 581%; MNQ 394%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $5,097, 2020 −$17,814, 2021 −$13,042, 2022 −$2,168, 2023 $20,349, 2024 $30,982, 2025 $42,033, 2026 $25,435; ES 2019 −$4,469, 2020 −$2,661, 2021 −$16,317, 2022 $7,134, 2023 −$34,098, 2024 −$1,247, 2025 $30,552, 2026 $4,237.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $365,442, $45 a day); two thirds up to 2 ($731,107, $62 a day); most net result a day at 2 contracts ($731,107, $62 a day); participation limit: not met even by one contract (58.6% of the entries and 55.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $35,979, $7 a day); two thirds up to 3 ($108,033, $14 a day); most net result a day at 5 contracts ($180,179, $17 a day); participation limit: not met even by one contract (45.6% of the entries and 43.5% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (29.4% of the entries and 23.1% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (41.4% of the entries and 37.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1 not priced); ES: no size with a positive result.

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.31 against −0.42 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.40 and −0.45): on NQ 0.40 over the whole history and 0.77 for 2024-26 (reference set-up: −0.04 and −0.94), on ES −0.20 and 0.63 (−0.64 and −0.17), on MNQ 0.55 and 0.96 (−0.35 and −0.26), on MES −0.47 and −0.14 (−0.66 and −0.29). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$16,868 on ES and −$4,572 on MES, against $90,873 on NQ and $12,829 on MNQ. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$27,927 together and 2023 to 2026 net $118,800. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.69 on NQ and −0.76 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.45 and −0.08 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.58. In 58% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `ExitLongFischer` 4 (the largest value tested); `ExitShortFischer` -4 (the smallest value tested); `ShortVwmaPeriod` 252 (the largest value tested); `StopLoss` 10000 (the largest value tested); `BarMinutes` 21 (the smallest value tested).
- Candidate `s1` scored 0.16. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` (delivered) scored 0.31. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.26 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.45, the reference set-up −0.16); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.69 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.45, the reference set-up −0.16); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.27 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.08, the reference set-up −0.77); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.76 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.08, the reference set-up −0.77). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.42) | $1 (0.01 / −0.68; $85,269; −0.49) | −$1 (−0.10 / 0.11; $8,693; −0.30) | −$29 (−0.48 / −0.05; $95,861; −0.41) | −$3 (−0.50 / −0.15; $6,115; −0.47) |
| `s1` (0.16) | $31 (0.31 / 0.24; $50,345; 0.31) | −$3 (−0.31 / −0.64; $8,174; −0.41) | **$3 (0.06 / 0.85; $57,212; 0.29)** | **$1 (0.17 / 0.76; $3,642; 0.47)** |
| `s1b` (0.31), delivered | $45 (0.39 / 0.92; $65,389; 0.58) | $7 (0.58 / 1.25; $5,502; 0.75) | −$8 (−0.12 / 0.60; $64,938; 0.22) | −$4 (−0.48 / −0.14; $7,661; −0.31) |

- Candidate `s1`, what differs from the delivered settings: NQ and MNQ: `ExitLongFischer` 4 → 3, `LongVwmaPeriod` 90 → 54, `StopLoss` 10000 → 500, bar period (minutes) 21 → 39; ES and MES: `ExitLongFischer` 4 → 3, `LongVwmaPeriod` 90 → 54, `StopLoss` 10000 → 100, bar period (minutes) 21 → 39.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1458 sets per market.

First-grid choice: ExitLongFischer=3, ExitShortFischer=-4, LongVwmaPeriod=54, ShortVwmaPeriod=252, StopLoss=500, TakeProfit=10000, BarMinutes=39 (NQ); ExitLongFischer=3, ExitShortFischer=-4, LongVwmaPeriod=54, ShortVwmaPeriod=252, StopLoss=100, TakeProfit=10000, BarMinutes=39 (ES).
Bars: [21, 30, 39] -> [30, 39, 49, 59] (upper edge, beyond it).

- ExitLongFischer: NQ [2, 3, 4], ES [2, 3, 4] (refined: half-gaps)
- ExitShortFischer: NQ [-6, -5, -4], ES [-6, -5, -4] (lower edge, beyond it)
- LongVwmaPeriod: NQ [26, 40, 54], ES [26, 40, 54] (lower edge, beyond it)
- ShortVwmaPeriod: NQ [252, 315, 378], ES [252, 315, 378] (upper edge, beyond it)
- StopLoss: NQ [375, 500], ES [75, 100] (refined: half-gaps)
- TakeProfit: NQ [10000], ES [10000] (upper edge is an 'off' value: kept)

Sets per market per bar period: 162; per market: 648.

</details>

- **Independent review** ([b02](../optimized-originals/reviews/b02.md), 2026-11-30; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 9, 10, 11; corrected or answered since: 11. The reviewer on the weight of the evidence (figures as they were on that day): The 1,458/648 settings gave lower-half counts of 146/252 and 134/252. Delivered s1b scored 0.390, falling to 0.053 with its eight neighbors. Annual joint selection scored −0.69/−0.76. NQ went from −$26,840 in 2019–22 to +$120,325 thereafter. The best 5% supplied 565%. Doubled costs leave +$10/−$43 daily on the minis and +$2/−$9 on the micros. Alternative s1 made money on both S&P contracts.
