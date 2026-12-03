# Strategy 57: the author's open-source classes

Written 2026-12-01 20:28 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-57.md`](../../strategies/strategy-57.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 57 | NQ | Incubator | live | 49 | 27 | 48.1 | 0.51 | -$10,375 | -$212 | -$16,935 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 195). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy57`

*Version:* the author's release.

Strategy57 buys an upward gap between consecutive bars and sells short on a downward gap. It exits on an exact quote match with the prior close, a directional MACD cross, a protective order, or the configured session-close exit.

- **Entry rule:** With Calculate=Calculate.OnEachTick, each real-time tick updates the gap test on the developing primary bar. It submits a long market entry when Low[0] > High[1] and a short market entry when High[0] < Low[1]. In both comparisons equality leaves the entry condition false. An opposite entry can reverse an existing position.
- **Exits:** After both entry checks, the strategy checks four independent market exits on the same update. It calls ExitLong when the current primary ask equals Close[1] exactly and ExitShort when the current primary bid equals Close[1] exactly. It also calls ExitLong when the MACD line crosses above its signal average within one bar and ExitShort when it crosses below within one bar. SetProfitTarget places a limit target at Takeprofit=10000 ticks and SetStopLoss sets a nonsimulated stop-market order at Stoploss=10000 ticks. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 configure the platform to exit 30 seconds before the session ends in real time.
- **Filters and limits:** Only the primary series is processed. The update returns when CurrentBars[0] < 1, and BarsRequiredToTrade=20 sets the native trading minimum. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit entries in each direction. The code has no entry-hour, weekday, or flat-position check.
- **Size:** Each market entry and explicit market exit uses Convert.ToInt32(DefaultQuantity). The class does not assign a quantity or vary size with results. In the February 2, 2024 forward report, the author ran six variations at three contracts each, up to 18 contracts if all triggered.
- **Documented set-up:** The November 2022 release tested November 1, 2021 through November 2, 2022 with Stoploss=10000 and Takeprofit=10000. Its minute periods were 14 for CL and ES, 17 for NQ, 60 for RTY, and 54 for YM. The portfolio also included GC, whose period appears as 42 in the archived chart transcription. The December 1, 2021 through December 1, 2022 equity-futures sheet lists YM 54, EMD 58 and NQ 17 minutes with the same exits. Its test header specifies a 5 p.m. Eastern (4 p.m. Central) autoclose and a secondary one-tick series. The December 12, 2022 report that published the sheet specifies the CME US Index Futures ETH session template and also mentions one-minute NQ. The September 8, 2022 through September 8, 2023 backtest lists MNQ 41, HG 29, ES 56 and NQ 60 minutes with the 10,000-tick exits. The Q1 2024 sheet covers December 22, 2022 through December 22, 2023. On NQ it lists a 999-tick stop and 994-tick target at 86 minutes, a 998-tick stop and 995-tick target at 85 minutes, and the 10,000-tick exits at 78, 79, 83, 89 and 90 minutes. The 2023–24 forward sheet records ES, NQ, RTY, BTC, HG and MNQ. For the 2026 NQ deployment, the source does not say which bar period, intraday window, or exit settings were used.
- **Needs:** The only indicator call is the NinjaTrader MACD on the primary Close, with fast period 12, slow period 26 and signal smoothing 9. The download includes NinjaTrader’s MACD source. The class adds no data series. Tick updates and current bid and ask quotes are needed to reproduce its intrabar decisions.
- **Limits:** The author calls the 10,000-tick stop and target unlimited. Both are finite orders in the code. A gap that closes within a bar can disappear from the completed bar’s high and low comparison. Minute OHLC data also cannot establish whether the ask or bid exactly equaled the preceding close. The one-tick series described in the master sheet belongs to the test configuration. The class itself adds no series and uses NinjaTrader’s session-close exit.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs:25-42`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs:43-71`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs:74-116`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs:120-131`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Indicators/@MACD.cs:1-4`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Indicators/@MACD.cs:30-39`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Indicators/@MACD.cs:74-100`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:2-5`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:37-41`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:61-71`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:103-131`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:167-185`, `data/ocr/67bcf980b78e2ca6fcc47a2ae1e1ef8ed9fa4c76be0d3ec8a408c75a8902f042.txt:2-8`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:110-112`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:45-47`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:139-139`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:88-91`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-4`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:45-51`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:184-194`, `content/the-mudder-report/2024-02-02-first-mudder-report-of-2024-ats-forward/index.md:129-133`, `content/the-mudder-report/2023-02-20-the-mudder-report-30-21223-021723/index.md:43-46`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:95-98`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:141-144`, `content/the-mudder-report/2023-09-10-the-mudder-report-30-weeks-1-30/index.md:66-69`, `strategies/strategy-57.md:20-35`, `strategies/strategy-57.md:37-39`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:195-195`, `forwardtest/members.md:1438-1438`.

**Files.** [`Strategy57.cs`](../../downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

85 rows of the author's own result sheets and posts name this class (60 forward test, 25 backtest), in 17 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 86 minute | 2022-12-22 to 2023-12-22 | $43,935 | 4.17 | -$5,855 | 40 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 45; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 45 |
| backtest | NQ | 85 minute | 2022-12-22 to 2023-12-22 | $33,120 | 6.71 | -$3,335 | 30 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 46 |
| backtest | NQ | 90 minute | 2022-12-22 to 2023-12-22 | $28,850 | 8.12 | -$3,265 | 25 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 47 |
| backtest | NQ | 89 minute | 2022-12-22 to 2023-12-22 | $24,240 | 7.88 | -$3,300 | 20 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 48 |
| backtest | NQ | 79 minute | 2022-12-22 to 2023-12-22 | $21,995 | 6.99 | -$3,215 | 22 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 50 |
| backtest | NQ | 83 minute | 2022-12-22 to 2023-12-22 | $21,175 | 7.00 | -$3,320 | 27 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 49 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 48).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 17 | 2019-01-01 to 2026-11-13 | 547 | $118,140 | 0.94 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 17-minute bars; `Stoploss=10000`, `Takeprofit=10000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmooth=9`, `MacdCrossLookback=1`.
- **To know before running it:** Needs tick data: Calculate.OnEachTick evaluates the developing bar's gap and MACD, and the quote exits test the current ask or bid for exact equality with the preceding close. High order fill resolution alone does not replay intrabar signals.
- **Comparison with the author's class:** 546 identical trades on NQ, 17-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.02 against 0.57 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.18 against 0.63). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy57Optimized.cs`](../optimized-originals/Strategy57Optimized.cs), labeled `Strategy57Optimized`; its defaults are the settings for NQ and MNQ on 31-minute bars. ES and MES: 31-minute bars, the same settings.
- **Variant: bar close.** The author's class acts inside the bar (`Calculate.OnEachTick`); a back-test on bars evaluates it once per bar close, and the tick history starts in late November 2025, so nothing before that can be tested tick by tick. This class therefore evaluates the same rules once per bar close (`Calculate.OnBarClose`), the mode every figure of this section was measured in. The each-tick variant is [`Strategy57OptimizedEachTick.cs`](../optimized-originals/Strategy57OptimizedEachTick.cs), its settings searched with a simulator on the tick history (and compared with NinjaTrader's Playback).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (370 trades), ES (319 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MacdFastPeriod` 12 → 5, `MacdSlowPeriod` 26 → 10, `MacdSmooth` 9 → 5, bar period (minutes) 17 → 31.
- **Changed from the reference set-up, ES and MES:** `MacdFastPeriod` 12 → 5, `MacdSlowPeriod` 26 → 10, `MacdSmooth` 9 → 5, bar period (minutes) 17 → 31.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 535 | $51 | 0.85 | 1.57 | 1.47 | $32,375 |
| Optimized (delivered) | NQ | 364 | $55 | 0.98 | 2.52 | 1.67 | $47,762 |
| Reference set-up | MNQ | 475 | $4 | 0.60 | 1.42 | 1.33 | $2,984 |
| Optimized (delivered) | MNQ | 325 | $3 | 0.64 | 1.98 | 1.38 | $4,265 |
| Reference set-up | ES | 449 | $8 | 0.31 | 0.71 | 1.16 | $12,063 |
| Optimized (delivered) | ES | 314 | $11 | 0.42 | 1.62 | 1.26 | $18,113 |
| Reference set-up | MES | 245 | $1 | 0.39 | 0.59 | 1.21 | $782 |
| Optimized (delivered) | MES | 184 | $1 | 0.26 | 1.16 | 1.14 | $1,645 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $51 → $55 (Sharpe 0.85 → 0.98, since 2024 1.57 → 2.52); MNQ $4 → $3 (Sharpe 0.60 → 0.64, since 2024 1.42 → 1.98); ES $8 → $11 (Sharpe 0.31 → 0.42, since 2024 0.71 → 1.62); MES $1 → $1 (Sharpe 0.39 → 0.26, since 2024 0.59 → 1.16). **On MNQ, MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $55 → $49; MNQ $3 → $2; ES $11 → $6; MES $1 → −$0.01.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 106%; MNQ 148%; ES 197%; MES 289%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$5,830, 2020 $5,089, 2021 −$19,495, 2022 −$15,082, 2023 $3,320, 2024 $15,570, 2025 $58,570, 2026 $69,455; ES 2019 −$5,133, 2020 $6,132, 2021 −$4,770, 2022 −$1,104, 2023 −$5,443, 2024 $6,300, 2025 $13,102, 2026 $12,930.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 29: 1.12, 30: 0.87, **31: 1.57**, 32: 1.44, 33: 0.81 (mean 1.16; the five side by side 1.34, mean correlation of their daily results 0.77; 1% of their entries and 3% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 29: 0.35, 30: 0.74, **31: 0.79**, 32: 0.62, 33: 0.46 (mean 0.59; the five side by side 0.68, mean correlation of their daily results 0.70; 1% of their entries and 3% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $531,204, $151 a day); two thirds up to 15 ($2,639,403, $548 a day); most net result a day at 41 contracts ($7,176,742, $838 a day); participation limit: not met even by one contract (99.7% of the entries and 89.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $31,502, $6 a day); two thirds up to 10 ($157,319, $22 a day); most net result a day at 27 contracts ($424,702, $33 a day); participation limit: not met even by one contract (72.3% of the entries and 64.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $162,558, $20 a day); two thirds up to 7 ($567,700, $50 a day); most net result a day at 16 contracts ($1,294,955, $68 a day); participation limit: not met even by one contract (50.3% of the entries and 47.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $8,195, $1 a day); two thirds up to 3 ($24,568, $1 a day); most net result a day at 6 contracts ($49,113, $2 a day); participation limit: not met even by one contract (56.0% of the entries and 67.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 1 contract (the last step of the tested ladder before one that is late or cannot be priced in full; 8.3% late there; 89% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($50 a day, Sharpe 0.92), two thirds up to 1 ($50 a day, Sharpe 0.92); ES: at least nine tenths of the executed exits on time up to 10 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.9% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($38 a day, Sharpe 0.38), two thirds up to 10 ($79 a day, Sharpe 0.32).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.02 against 0.57 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.18 and 0.63): on NQ 0.63 over the whole history and 2.51 for 2024-26 (reference set-up: 0.54 and 1.52), on ES 0.03 and 1.55 (−0.08 and 0.53), on MNQ 0.28 and 1.89 (0.19 and 1.28), on MES 0.18 and 1.06 (0.20 and 0.37). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$35,318 together and 2023 to 2026 net $146,915. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$3,880 together and 2023 to 2026 net $10,034. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$4,875 together and 2023 to 2026 net $26,888. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$1,379 together and 2024 to 2026 net $2,220. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.72 on NQ and 0.10 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.99 and 0.38 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.67. In 67% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MacdSlowPeriod` 10 (the smallest value tested); `Stoploss` 10000 (the largest value tested).
- Candidate `s1` scored 0.61. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.52. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 1.02. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.85 (the study's final choice, `s2`, on the same days 0.99, the reference set-up 0.85); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.72 (the study's final choice, `s2`, on the same days 0.99, the reference set-up 0.85); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.30 (the study's final choice, `s2`, on the same days 0.38, the reference set-up 0.21); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.10 (the study's final choice, `s2`, on the same days 0.38, the reference set-up 0.21). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2, the same as it to two decimals in 1 and above it in 1.**
- The author's release names 14 minutes for ES; the study's reference uses NQ's 17 on both (at otherwise default settings the optimizer's run on ES has 435 trades and $20,812 at 14 minutes, 455 and $29,862 at 17; independent review b22).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.57) | $51 (0.85 / 1.57; $32,375; 1.03) | $4 (0.60 / 1.42; $2,984; 0.73) | $8 (0.31 / 0.71; $12,063; 0.23) | $1 (0.39 / 0.59; $782; 0.28) |
| `s1` (0.61) | $39 (0.74 / 1.89; $37,364; 1.16) | $2 (0.48 / 1.40; $3,243; 0.75) | $7 (0.32 / 0.87; $10,993; 0.43) | $0.3 (0.13 / 0.27; $1,317; 0.08) |
| `s1b` (0.52) | $39 (0.73 / 1.95; $38,973; 1.28) | $1 (0.17 / 1.30; $5,328; 0.60) | −$2 (−0.11 / 0.65; $17,463; 0.07) | −$0.2 (−0.09 / 0.47; $1,317; 0.13) |
| `s2` (1.02), delivered | $55 (0.98 / 2.52; $47,762; 1.57) | $3 (0.64 / 1.98; $4,265; 1.09) | $11 (0.42 / 1.62; $18,113; 0.79) | $1 (0.26 / 1.16; $1,645; 0.62) |

- Candidate `s1`, what differs from the delivered settings: NQ and MNQ: `MacdFastPeriod` 5 → 7, `MacdSlowPeriod` 10 → 18, `Stoploss` 10000 → 400, bar period (minutes) 31 → 29; ES and MES: `MacdFastPeriod` 5 → 7, `MacdSlowPeriod` 10 → 18, `Stoploss` 10000 → 80, bar period (minutes) 31 → 29.
- Candidate `s1b`, what differs from the delivered settings: `MacdFastPeriod` 5 → 7, `MacdSlowPeriod` 10 → 18, bar period (minutes) 31 → 23 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written 2026-11-29 14:50 Central, before any run of this grid.

**What the first grid showed (2,430 sets per market, NQ and ES, 2019-01-02 to 2026-11-13, bar-close evaluation, modeled costs)**

- Choice of the first grid: MACD 7/18/5, stop 400 ticks (ES 80), target off, 29-minute bars (set #1802, plateau score 0.72).
  On the final runs (one-minute fills) it scores 0.79 against 0.63 for the reference set-up (MACD 12/26/9, stop and
  target off, 17-minute bars), but it earns less a day than the reference set-up on all four markets (NQ $39 against
  $51) and its whole-history Sharpe ratio on NQ is lower (0.74 against 0.85); its score is higher because 2024 to 2026
  is better (NQ 1.89 against 1.57, ES 0.87 against 0.71). That is not a result to deliver without a closer look.
- Bar period, mean plateau score: 11: -0.26, 13: -0.06, 14: -0.06, 15: 0.09, 16: -0.07, 17: 0.20, 18: 0.21, 19: 0.18,
  20: 0.05, 21: 0.24, 23: 0.28, 29: 0.31, 41: 0.05, 60: -0.13, 86: 0.14. The best region is 17 to 29 minutes and the
  first grid has nothing between 29 and 41.
- MACD periods: the best value of each is the smallest one tested (fast 7, slow 18, smoothing 5), with a mild slope
  (fast 0.09 / 0.08 / 0.06, slow 0.11 / 0.08 / 0.04, smoothing 0.09 / 0.08 / 0.06). The MACD cross is the class's exit,
  so a faster MACD is an earlier exit.
- Stop: off scores best on average (0.16; 400 ticks 0.07; 800 ticks 0.01), yet the single best neighbourhood has 400.
- Target: no difference between 1,600 ticks and off (0.08 both).

**The second grid**

Purpose: find where a further step stops helping for the bar period (upward from 21) and the MACD periods (downward
from 7/18/5), and settle the stop. The form of the entry rule is not touched.

- Bar periods (18): 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 38, 40.
- MacdFastPeriod 3, 5, 7, 9; MacdSlowPeriod 10, 14, 18, 22; MacdSmooth 3, 5, 7 (48 combinations; the fast period is
  always below the slow one).
- Stoploss NQ 200, 400, 600 and 10000 (off); ES 40, 80, 120 and 10000.
- Takeprofit 10000 (off) and MacdCrossLookback 1: fixed.
- 192 sets per bar period, 3,456 per market.

The reference set-up is not a set of this grid (17-minute bars); it stays in the comparison through its final runs.
Earlier trials counted against this grid's choice: the first grid's 2,430 sets per market.

**How the result will be used**

The grid's choice (`s2`) goes to final runs with one-minute fills on NQ, ES, MNQ and MES and is compared with the
reference set-up and with the first grid's candidates by the same score. Because the first choice earned less a day
than the reference set-up, the comparison printed for the owner will show net result a day and whole-history Sharpe
ratio beside the score, per market. If no candidate is better than the reference set-up on the score, the author's
settings stand.

Strategy 57 is written to act on every tick; this grid, like the first, measures the bar-close variant. The each-tick
variant is studied separately in Playback (owner's decision of 2026-11-29).

**Corrections (2026-11-29 18:50 Central, after an independent review)**

- The time given above is wrong: this file was saved at 14:37:40 Central; the first run of the grid started at 14:41:21.
- "Off" above means a stop or target of 10,000 ticks: the orders are placed, at a distance that was never reached.
- A shorter MACD period does not guarantee an earlier exit; the sentence above says what was expected, not what was measured.

</details>

- **Independent review** ([b22](../optimized-originals/reviews/b22.md), 2026-12-01 10:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 3, 5, 6, 7; corrected or answered since: 2, 3, 5, 6, 7. The reviewer on the weight of the evidence (figures as they were on that day): The 2,430/3,456-set grids give the second winner a 0.996 neighborhood mean but 170/252 unfavorable half-splits. Joint annual selection scored 0.72/0.10. Only 5/4 years were profitable, concentration was 106/197%, and doubled costs left $49/$6. NQ earned $128,025 in 2025–26 against $111,597 over the full history. Bar closes cannot recover the developing gap or the exact bid/ask equality used for exits. In the distinct tick test, 44/48 and 39/44 entries occurred in the opening minute.

**Each-tick variant.** [`Strategy57OptimizedEachTick.cs`](../optimized-originals/Strategy57OptimizedEachTick.cs): the author's calculation mode, one contract, studied on the tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the quote 250 ms after the signal (stops: at the next print) plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 115-minute bars on NQ and MNQ, 115 on ES and MES; `MaxEntriesPerBar` 1; on ES and MES set `Stoploss=40`, `Takeprofit=100`.
- **NQ:** 48 trades, $53 a day, Sharpe 1.43, largest drawdown $4,010; the author's settings each tick: without a limit on entries 7,918 trades, −$1,757 a day, Sharpe −3.65, largest drawdown $443,655; with one entry a bar 311 trades, −$66 a day, Sharpe −1.27, largest drawdown $19,315.
- **ES:** 44 trades, −$5 a day, Sharpe −0.42, largest drawdown $4,095; the author's settings each tick: without a limit on entries 7,944 trades, −$1,587 a day, Sharpe −3.59, largest drawdown $385,868; with one entry a bar 246 trades, −$44 a day, Sharpe −2.23, largest drawdown $11,150.
- **MNQ** (its own ticks, the settings of NQ, $0.85 a side; not part of any choice): 41 trades, $2 a day, Sharpe 0.69, largest drawdown $460.
- **MES** (its own ticks, the settings of ES, $0.85 a side; not part of any choice): 42 trades, −$1 a day, Sharpe −0.86, largest drawdown $410.
- **Sizes in the cost model** (contracts at which two thirds of one contract's Sharpe ratio are left; in brackets the largest size inside the participation limit, orders at once): NQ 4 (0), MNQ 4 (1), ES –, MES –.
- **Bar length:** score of the same settings at seven neighbouring bar lengths (each with the fill delay): 109: 0.80, 111: 0.56, 113: 0.20, **115: 0.51**, 117: 0.24, 119: 0.71, 121: 0.13 (mean 0.45, lowest 0.13; the author's settings with one entry a bar on average −1.58). **The mean over the bar lengths is a fairer figure than the delivered length's own score (both are in-sample)**; the choice itself was made on the bar-length averages.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is 0.51 over the whole period, −0.04 in the first half and 1.25 in the second (split 2026-06-01); the author's settings score −3.62 without a limit on entries and −1.75 with one entry a bar. The same choice made on the first half alone scored 1.11 there and −0.09 in the second half, so the choice does not carry over by itself.
- **Fees and adverse tick doubled:** score 0.27; NQ $50 a day, ES −$11 a day.
- **Fill delay:** **Nearly all entries come in the first minute after the 17:00 Central open (NQ 44 of 48 entries, ES 39 of 44 entries), and the result depends on when they fill.** Net result a day at the delivered settings when the strategy's market orders fill that long after the signal: NQ 0 s $76, 0.1 s $41, 0.25 s $53, 0.5 s $20, 1 s $45, 5 s $44; ES 0 s −$1, 0.1 s −$11, 0.25 s −$5, 0.5 s −$20, 1 s −$16, 5 s −$6.
- **Search:** 4,480 sets a market; 12.4% of them score above zero, 3.6% in both halves.
- **Port check:** 65 of 66 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 64 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-23, at the delivered settings (the file's own defaults): 1 of the 1 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds; the simulation makes 1; 0 of them leave within 3 seconds of it; gross result −$1,000 in Playback and −$1,000 simulated. **An earlier session:** NQ, 2026-10-19 to 2026-10-30, 8 set-ups with one entry a bar (17 to 138-minute bars; the choice of the search without a delay, 138 minutes, MACD 26/52/9, 250/300, is one of them; the delivered settings were chosen after the session and were not run in it), simulator without a delay: 37 of the 37 trades NinjaTrader's Playback made are in the simulation (same side, entry within 3 seconds; the simulation makes 37), 20 of them leave within 3 seconds of it; gross result −$2,325 in Playback and $290 simulated. Playback filled the entries 21 ticks worse on average than the simulator without a delay (nearly all of them come at the 17:00 open, where Playback's fills are stamped one to two seconds after it).
- **What is doubled above:** the fee and the adverse tick; the bid/ask spread already paid stays as it is. With a second half-spread on the market and stop fills the result is $35 a day on NQ and −$16 on ES, score −0.14 instead of 0.27 (independent review b22).
- The simulator charges the adverse tick after the fill and sets the bracket from the quote itself; set from the price after the tick, 8 of 48 exits on NQ and 7 of 44 on ES come at another time, and the result is $51 and −$5 a day.
- Dates: the defaults of the file were first chosen on 2026-11-29; on 11-30 the bar length went from 108 to 115 minutes, after an earlier choice of 138. The rule was written before the last pass. The last pass compared 115 finalists of the 4,480 sets; 14 finalists of the first half had neighbours admitted by the ranking of the whole period (without them the first-half choice is 130 minutes: 1.12, then −0.09).
- Playback: the delivered settings make one entry in that week; the simulated −$1,000 has no delay (with 250 ms −$1,010, the exit 11 seconds later). The earlier 37 of 37 are ten different entries on eight days. Without a limit on entries Playback made 1,498 trades and the simulation 754 (680 exits alike, −$100,050 and −$54,940 before costs up to the end of the comparison): the class's unlimited each-tick behaviour is not reproduced, which is why the variant has a limit.
- The Sharpe ratios of the tick study use the population standard deviation, those of the bar study the sample's; the difference is at most 0.01.
