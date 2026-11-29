# Strategy 57: the author's open-source classes

Written 2026-11-29 16:01 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-57.md`](../../strategies/strategy-57.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 57 | NQ | Incubator | live | 49 | 27 | 48.1 | 0.51 | -$10,375 | -$212 | -$16,935 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 195). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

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
- **Written from** (file and lines, as they stood on 2026-11-29): `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs:25-42`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs:43-71`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs:74-116`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs:120-131`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Indicators/@MACD.cs:1-4`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Indicators/@MACD.cs:30-39`, `downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Indicators/@MACD.cs:74-100`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:2-5`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:37-41`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:61-71`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:103-131`, `content/strategy-descriptions/2022-11-16-automated-trading-strategy-57/index.md:167-185`, `data/ocr/67bcf980b78e2ca6fcc47a2ae1e1ef8ed9fa4c76be0d3ec8a408c75a8902f042.txt:2-8`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:110-112`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:45-47`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:139-139`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-6`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:88-91`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-4`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:45-51`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:184-194`, `content/the-mudder-report/2024-02-02-first-mudder-report-of-2024-ats-forward/index.md:129-133`, `content/the-mudder-report/2023-02-20-the-mudder-report-30-21223-021723/index.md:43-46`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:95-98`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:141-144`, `content/the-mudder-report/2023-09-10-the-mudder-report-30-weeks-1-30/index.md:66-69`, `strategies/strategy-57.md:20-35`, `strategies/strategy-57.md:37-39`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:195-195`, `forwardtest/members.md:1438-1438`.

**Files.** [`Strategy57.cs`](../../downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Strategies/Strategy57.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-57__1fV7lK8XfU3_HXGpLzbWydDUyYVgK3ZVA/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

85 rows of the author's own result sheets and posts name this class (60 forward test, 25 backtest), in 17 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest |  |  | 2022-12-22 to 2023-12-22 | $43,935 | 4.17 | -$5,855 | 40 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 45 |
| backtest | NQ | 86 minute | 2022-12-22 to 2023-12-22 | $43,935 | 4.17 | -$5,855 | 40 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 45 |
| backtest | NQ | 85 minute | 2022-12-22 to 2023-12-22 | $33,120 | 6.71 | -$3,335 | 30 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 46 |
| backtest | NQ | 90 minute | 2022-12-22 to 2023-12-22 | $28,850 | 8.12 | -$3,265 | 25 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 47 |
| backtest | NQ | 89 minute | 2022-12-22 to 2023-12-22 | $24,240 | 7.88 | -$3,300 | 20 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 48 |
| backtest | NQ | 79 minute | 2022-12-22 to 2023-12-22 | $21,995 | 6.99 | -$3,215 | 22 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 50 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 48).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 17 | 2019-01-01 to 2026-11-13 | 547 | $118,140 | 0.94 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 17-minute bars; `Stoploss=10000`, `Takeprofit=10000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmooth=9`, `MacdCrossLookback=1`.
- **To know before running it:** needs tick data: Calculate.OnEachTick evaluates the developing bar's gap and MACD, and the quote exits test the current ask or bid for exact equality with the preceding close. High order fill resolution alone does not replay intrabar signals.
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.18 against 0.63 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ and ES and over the whole history and 2024 to 2026. The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy57Optimized.cs`](../optimized-originals/Strategy57Optimized.cs), labeled `Strategy57Optimized`; its defaults are the settings for NQ and MNQ on 31-minute bars. ES and MES: 31-minute bars, the same settings.
- **Variant: bar close.** The author's class acts inside the bar (`Calculate.OnEachTick`); a back-test on bars evaluates it once per bar close, and the tick history starts in late November 2025, so nothing before that can be tested tick by tick. This class therefore evaluates the same rules once per bar close (`Calculate.OnBarClose`), the mode every figure below was measured in. The each-tick variant (`Strategy57OptimizedEachTick`), tuned in Playback on the tick history only, is not delivered yet.
- **Changed from the reference set-up, NQ and MNQ:** `MacdFastPeriod` 12 → 5, `MacdSlowPeriod` 26 → 10, `MacdSmooth` 9 → 5, bar period (minutes) 17 → 31.
- **Changed from the reference set-up, ES and MES:** `MacdFastPeriod` 12 → 5, `MacdSlowPeriod` 26 → 10, `MacdSmooth` 9 → 5, bar period (minutes) 17 → 31.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 535 | $51 | 0.85 | 1.57 | 1.47 | $32,375 |
| Optimized | NQ | 364 | $55 | 0.98 | 2.52 | 1.67 | $47,755 |
| Reference set-up | MNQ | 475 | $4 | 0.61 | 1.42 | 1.33 | $2,955 |
| Optimized | MNQ | 325 | $3 | 0.64 | 1.98 | 1.38 | $4,258 |
| Reference set-up | ES | 449 | $8 | 0.31 | 0.71 | 1.16 | $12,063 |
| Optimized | ES | 314 | $11 | 0.42 | 1.62 | 1.26 | $18,113 |
| Reference set-up | MES | 245 | $1 | 0.39 | 0.59 | 1.21 | $782 |
| Optimized | MES | 184 | $1 | 0.26 | 1.16 | 1.14 | $1,645 |

- **Net result a day at one contract, reference set-up → delivered:** NQ $51 → $55 (Sharpe 0.85 → 0.98, since 2024 1.57 → 2.52); MNQ $4 → $3 (Sharpe 0.61 → 0.64, since 2024 1.42 → 1.98); ES $8 → $11 (Sharpe 0.31 → 0.42, since 2024 0.71 → 1.62); MES $1 → $1 (Sharpe 0.39 → 0.26, since 2024 0.59 → 1.16). **On MNQ, MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score (which counts 2024 to 2026 as heavily as the whole history) is higher. A risk-matched size makes up the difference where the Sharpe ratio is higher and does not where it is lower: it is lower over the whole history on MES.
- **Size in the cost model:** contracts at which at most 10% of the orders exceed the model's participation limit: NQ 0 contracts, most profitable size searched 41; MNQ 0 contracts, most profitable size searched 27; ES 0 contracts, most profitable size searched 16; MES 0 contracts, most profitable size searched 6. These are outputs of the cost model of the study, not measurements of real fills; a profit figure at a size above the limit rests on orders larger than the model can vouch for.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.18 against 0.63 for the reference set-up: on NQ 0.63 over the whole history and 2.51 for 2024-26 (reference set-up: 0.54 and 1.52), on ES 0.03 and 1.55 (−0.08 and 0.53). **On NQ the gain comes from the later years:** 2019 to 2022 net −$35,255 together and 2023 to 2026 net $146,915. **On MNQ the gain comes from the later years:** 2019 to 2022 net −$3,874 together and 2023 to 2026 net $10,034. **On ES the gain comes from the later years:** 2019 to 2022 net −$4,871 together and 2023 to 2026 net $26,888. **On MES the gain comes from the later years:** 2021 to 2023 net −$1,378 together and 2024 to 2026 net $2,220. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.72 on NQ and 0.10 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.99 and 0.38 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.67. In 67% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MacdSlowPeriod` 10 (the smallest value tested); `Stoploss` 10000 (the largest value tested).
- Candidate `s1` scored 0.79. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.67. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 1.18. It is the choice of a second grid (the note written before its runs is quoted above).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.85 (the study's final choice on the same days 0.99); NQ, chosen from both instruments' earlier years: 0.72 (the study's final choice on the same days 0.99); ES, chosen from the instrument's own earlier years: 0.30 (the study's final choice on the same days 0.38); ES, chosen from both instruments' earlier years: 0.10 (the study's final choice on the same days 0.38). The reference set-up is not a set of this grid, so it has no figure here.
