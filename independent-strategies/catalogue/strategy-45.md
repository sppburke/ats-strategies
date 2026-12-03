# Strategy 45: the author's open-source classes

Written 2026-12-02 20:52 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-45.md`](../../strategies/strategy-45.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy45`

*Version:* the author's release.

Strategy 45 uses Monday crossings of a 30-minute MACD line and its average to buy or sell short on the primary chart. It compares the current bid and MACD with observations saved at crossings and adjusts the next order size according to realized strategy profit.

- **Entry rule:** On every eligible primary bar close, including other weekdays, an up-cross or down-cross within one bar first saves the secondary bid and current MACD line as integers using Convert.ToInt32. Each entry also requires Monday on the primary timestamp and MACD_Min < current MACD average < MACD_Max. The bid used for comparison is GetCurrentBid(1) + Limitlong × TickSize. Four independent up-cross rules submit long market orders. They require the adjusted bid below the up-cross bid and MACD above the up-cross MACD, or the bid above the down-cross bid and MACD below the down-cross MACD, or the bid at or above the up-cross bid and MACD below the up-cross MACD, or the bid below the down-cross bid and MACD above the down-cross MACD. Two independent down-cross rules submit short market orders when the adjusted bid is strictly above the up-cross bid and MACD is strictly below or strictly above the up-cross MACD. Each comparison uses the current unrounded MACD line against the stored integer.
- **Exits:** In State.DataLoaded, SetProfitTarget requests a limit target and SetStopLoss requests a stop-market order, both at tick distances for all entry signals. Defaults are Take_profit=1000000 and Stop_loss=1000000. The stop has its simulated-stop option set to false. An accepted opposite market entry can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 request a flatten 30 seconds before the session ends. The weekday test applies only to entry orders.
- **Filters and limits:** Calculate=Calculate.OnBarClose. Only primary-series updates run the logic, after the primary bar index reaches 1 and the secondary index reaches 3. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Defaults are Limitlong=-10, MACD_Max=100 and MACD_Min=-100. All six entries require Monday and a strictly interior MACD average. The source sets no further intraday window.
- **Size:** Order_Quantity starts at 1. After processing all six entry rules, four independent strict comparisons of cumulative realized strategy profit apply in order. Two_Contract_Minimum=1500 assigns 2, Three_Contract_Minimum=2000 assigns 3, Four_Contract_Minimum=4000 assigns 4 and Five_Contract_Minimum=8000 assigns 5. The last qualifying assignment sets the quantity for a subsequent entry. A decline can return the size to a lower qualifying tier. When no threshold qualifies, the stored quantity persists.
- **Documented set-up:** The March 2022 release describes the original 36-range NQ chart and the 45.1 variation on one-minute NQ. For 45.1 it specifies one contract, Limitlong=-10, MACD bounds of ±50 and unlimited stops and targets. The 45e variation traded one-minute NQ with profit thresholds of 1000, 1500, 4000 and 8000. The 45g variation used one-minute MNQ. In the master list for the year ending December 1, 2022, unlettered Strategy 45 runs on 51-minute NQ with bid offset -10, profit thresholds 1500000, 200000, 400000 and 800000 in the printed order, MACD bounds of ±100 and both exits at 100000 ticks. The 45c and 45d rows use 52-minute NQ. Both 2022 sheets specify an automatic session close at 17:00 Eastern (16:00 Central). The revised July 2023 Q2 chart, rows 41 and 42, lists Strategy 45 on 48-minute ES and NQ with bid offset -10, thresholds of 1500, 2000, 4000 and 8000, MACD bounds of ±50 and unlimited exits. The August 2 report confirms both 48-minute deployments. The Eastern Monday entry day runs from Sunday 23:00 inclusive to Monday 23:00 exclusive on a Central clock.
- **Needs:** The archive includes NinjaTrader's MACD. The strategy passes closes of the added 30-minute NQ 06-23 Last series to MACD with fast 12, slow 26 and smoothing 9. It reads the secondary bid with GetCurrentBid(1). The source adds no tick series.
- **Limits:** The stored fields start at 1 and a crossover updates its own side before the entry checks on the same primary close. A same-direction comparison can therefore use a just-rounded value from that close. The release summarizes one bid comparison as strictly greater, while the source's third long condition accepts equality. The author cautions that the multiple series can affect backtest accuracy. The published class sets OrderFillResolution=OrderFillResolution.High with one-minute fills while adding a secondary series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-45.md:21-33`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs:26-43`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs:44-84`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs:86-105`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs:107-129`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs:131-173`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs:175-195`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs:197-219`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs:223-277`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Indicators/@MACD.cs:34-68`, `downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Indicators/@MACD.cs:89-100`, `content/strategy-descriptions/2022-03-16-automated-trading-strategy-45/index.md:2-5`, `content/strategy-descriptions/2022-03-16-automated-trading-strategy-45/index.md:77-91`, `content/strategy-descriptions/2022-03-16-automated-trading-strategy-45/index.md:118-135`, `content/strategy-descriptions/2022-03-16-automated-trading-strategy-45/index.md:145-170`, `content/strategy-descriptions/2022-03-16-automated-trading-strategy-45/index.md:190-208`, `content/strategy-descriptions/2022-03-16-automated-trading-strategy-45/index.md:215-223`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-2`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:85-92`, `content/newsletter/2023-07-22-stop-press-new-q2-backtest-results/index.md:19-22`, `content/newsletter/2023-07-22-stop-press-new-q2-backtest-results/index.md:65-67`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:155-175`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:103-105`, `forwardtest/README.md:9-13`, `forwardtest/book.csv:1-257`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:66-70`.

**Files.** [`Strategy45.cs`](../../downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Strategies/Strategy45.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-45__1iOALQ0-D9NncyaH6T6QDaDk3Q_iCOl1r/src/Indicators/@MACD.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

14 rows of the author's own result sheets and posts name this class (14 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 48 minute | 2022-07-01 to 2023-07-01 | $129,180 | 2.79 | -$32,475 | 36 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | ES | 48 minute | 2022-07-01 to 2023-07-01 | $52,238 | 1.95 | -$31,625 | 35 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 52 minute | 2021-12-01 to 2022-12-01 | $195,705 | 4.64 | -$13,650 | 28 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:91` |
| backtest | RTY | 51 minute | 2021-12-01 to 2022-12-01 | $72,735 | 4.64 | -$8,625 | 28 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:92` |
| backtest | NQ | 51 minute | 2021-12-01 to 2022-12-01 | $49,735 | 1.32 | -$9,560 | 484 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:85` |
| backtest | EMD | 51 minute | 2021-12-01 to 2022-12-01 | $31,460 | 2.82 | -$5,100 | 31 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:89` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 11).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 1 | 2019-01-01 to 2026-11-13 | 638 | $998,105 | 0.91 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 48-minute bars; `Limitlong=-10`, `Two_Contract_Minimum=1500`, `Three_Contract_Minimum=2000`, `Four_Contract_Minimum=4000`, `Five_Contract_Minimum=8000`, `MACD_Max=50`, `MACD_Min=-50`, `Stop_loss=1000000`, `Take_profit=1000000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `CrossLookbackBars=1`, `TwoContractTierQuantity=2`, `ThreeContractTierQuantity=3`, `FourContractTierQuantity=4`, `FiveContractTierQuantity=5`.
- **To know before running it:** The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests). The added data series follows the market on the chart (the author's code fixes one contract). Sizes itself: cumulative realized strategy profit selects quantities 2 through 5 after entry checks; all four tiers are pinned to one for the study. The remote stop represents the published unlimited setting. The earlier one-minute NQ run logged a nonpositive stop price and skipped the stop order.
- **Comparison with the author's class:** 361 identical trades on NQ, 48-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.78 against 0.64 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.81 against 0.78). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy45Optimized.cs`](../optimized-originals/Strategy45Optimized.cs), labeled `Strategy45Optimized`; its defaults are the settings for NQ and MNQ on 55-minute bars. ES and MES: 55-minute bars, and set `Limitlong=-2`, `MACD_Max=10`, `MACD_Min=-10`, `Stop_loss=200000`, `Take_profit=200000`. **On the micros the settings in account currency are one tenth:** MNQ `Two_Contract_Minimum=150`, `Three_Contract_Minimum=200`, `Four_Contract_Minimum=400`, `Five_Contract_Minimum=800`; MES `Two_Contract_Minimum=150`, `Three_Contract_Minimum=200`, `Four_Contract_Minimum=400`, `Five_Contract_Minimum=800` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `Limitlong`, `MACD_Max`, `MACD_Min`, `Stop_loss`, `Take_profit` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (348 trades), ES (329 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MacdSmoothPeriod` 9 → 8, bar period (minutes) 48 → 55.
- **Changed from the reference set-up, ES and MES:** `Limitlong` -10 → -2, `MACD_Max` 50 → 10, `MACD_Min` -50 → -10, `Stop_loss` 1000000 → 200000, `Take_profit` 1000000 → 200000, `MacdSmoothPeriod` 9 → 8, bar period (minutes) 48 → 55.
- **On the micros** these settings are in account currency and are divided by ten: `Two_Contract_Minimum`, `Three_Contract_Minimum`, `Four_Contract_Minimum`, `Five_Contract_Minimum`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 358 | $64 | 0.90 | 1.27 | 1.49 | $17,279 |
| Optimized (delivered) | NQ | 345 | $17 | 0.23 | 0.63 | 1.12 | $38,087 |
| Reference set-up | MNQ | 340 | $5 | 0.67 | 0.85 | 1.35 | $2,715 |
| Optimized (delivered) | MNQ | 328 | $2 | 0.32 | 0.60 | 1.17 | $2,678 |
| Reference set-up | ES | 399 | $26 | 0.56 | 0.70 | 1.29 | $26,091 |
| Optimized (delivered) | ES | 325 | $36 | 1.09 | 1.89 | 1.80 | $11,832 |
| Reference set-up | MES | 256 | $0.2 | 0.04 | 0.64 | 1.02 | $2,781 |
| Optimized (delivered) | MES | 183 | $3 | 0.99 | 1.68 | 1.65 | $776 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $64 → $17 (Sharpe 0.90 → 0.23, since 2024 1.27 → 0.63); MNQ $5 → $2 (Sharpe 0.67 → 0.32, since 2024 0.85 → 0.60); ES $26 → $36 (Sharpe 0.56 → 1.09, since 2024 0.70 → 1.89); MES $0.2 → $3 (Sharpe 0.04 → 0.99, since 2024 0.64 → 1.68). **On NQ, MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ, MNQ.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $17 → $12; MNQ $2 → $2; ES $36 → $32; MES $3 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 373%; MNQ 266%; ES 88%; MES 88%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$5,116, 2020 $10,080, 2021 −$4,152, 2022 −$17,832, 2023 $4,732, 2024 $8,222, 2025 −$4,382, 2026 $43,677; ES 2019 −$9,083, 2020 $28,309, 2021 $4,816, 2022 −$66, 2023 $372, 2024 $5,373, 2025 $18,662, 2026 $25,476.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 51: 0.48, 53: 0.23, **55: 0.26**, 57: 0.23, 59: −0.20 (mean 0.20; the five side by side 0.30, mean correlation of their daily results 0.34; 5% of their entries and 82% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 51: 0.66, 53: 0.01, **55: 1.36**, 57: 0.87, 59: 1.02 (mean 0.78; the five side by side 1.12, mean correlation of their daily results 0.40; 8% of their entries and 80% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $485,244, $31 a day); two thirds up to 5 ($1,213,239, $61 a day); most net result a day at 12 contracts ($2,912,608, $87 a day); participation limit: not met even by one contract (58.8% of the entries and 71.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $48,826, $5 a day); two thirds up to 9 ($219,768, $15 a day); most net result a day at 24 contracts ($586,391, $23 a day); participation limit: not met even by one contract (43.3% of the entries and 64.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 14 contracts (capital about $1,473,019, $457 a day); two thirds up to 105 ($10,986,795, $2,520 a day); the net result a day still grows at 150 contracts, the largest size searched ($15,676,854, $3,201 a day); participation limit: not met even by one contract (27.4% of the entries and 6.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 8 contracts (capital about $82,875, $23 a day); two thirds up to 51 ($526,214, $109 a day); the net result a day still grows at 150 contracts, the largest size searched ($1,544,091, $185 a day); participation limit: not met even by one contract (38.8% of the entries and 18.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.2% late there; 84% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 5 ($85 a day, Sharpe 0.23), two thirds up to 5 ($85 a day, Sharpe 0.23); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.3% late there; 74% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 50 ($1,610 a day, Sharpe 1.07), two thirds up to 50 ($1,610 a day, Sharpe 1.07).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.78 against 0.64 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.81 and 0.78): on NQ 0.03 over the whole history and 0.48 for 2024-26 (reference set-up: 0.80 and 1.31), on ES 0.87 and 1.85 (0.40 and 0.61), on MNQ 0.18 and 0.44 (0.63 and 0.96), on MES 0.81 and 1.54 (−0.05 and 0.47). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$17,020 together and 2023 to 2026 net $52,249. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$614 together and 2023 to 2026 net $5,364. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.70 on NQ and −0.12 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.03 and 1.09 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.60. In 60% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Candidate `s1` scored 0.74. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.69. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.78. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.66 (the study's final choice, `s2`, on the same days 0.03, the reference set-up 0.78); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.70 (the study's final choice, `s2`, on the same days 0.03, the reference set-up 0.78); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.08 (the study's final choice, `s2`, on the same days 1.09, the reference set-up 0.04); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.12 (the study's final choice, `s2`, on the same days 1.09, the reference set-up 0.04). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.64) | **$64 (0.90 / 1.27; $17,279; 1.06)** | **$5 (0.67 / 0.85; $2,715; 0.79)** | $26 (0.56 / 0.70; $26,091; 0.50) | $0.2 (0.04 / 0.64; $2,781; 0.21) |
| `s1` (0.74) | **$64 (0.90 / 1.27; $17,279; 1.06)** | **$5 (0.67 / 0.85; $2,715; 0.79)** | $24 (0.67 / 0.93; $12,540; 0.52) | $2 (0.51 / 1.16; $1,991; 0.59) |
| `s1b` (0.69) | **$62 (0.83 / 1.12; $25,473; 0.72)** | **$5 (0.62 / 0.80; $2,478; 0.48)** | $20 (0.55 / 1.66; $19,005; 0.86) | $3 (0.73 / 1.26; $1,383; 0.70) |
| `s2` (0.78), delivered | $17 (0.23 / 0.63; $38,087; 0.26) | $2 (0.32 / 0.60; $2,678; 0.31) | $36 (1.09 / 1.89; $11,832; 1.36) | $3 (0.99 / 1.68; $776; 1.18) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `MacdSmoothPeriod` 8 → 9, bar period (minutes) 55 → 48 (on every market).
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `Take_profit` 1000000 → 800, `MacdSmoothPeriod` 8 → 13, bar period (minutes) 55 → 1; ES and MES: `Take_profit` 200000 → 160, `MacdSmoothPeriod` 8 → 13, bar period (minutes) 55 → 1.
- **On NQ, MNQ the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 360 sets per market.

First-grid choice: MacdFastPeriod=12, MacdSlowPeriod=26, MacdSmoothPeriod=9, Stop_loss=1000000, Take_profit=1000000, BarMinutes=48 (NQ); MacdFastPeriod=12, MacdSlowPeriod=26, MacdSmoothPeriod=9, Stop_loss=200000, Take_profit=200000, BarMinutes=48 (ES).
Bars: [1, 48] -> [1, 48] (upper edge is an 'off' value: kept).

- MacdFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- MacdSlowPeriod: NQ [22, 26, 30], ES [22, 26, 30] (refined: half-gaps)
- MacdSmoothPeriod: NQ [8, 9, 10], ES [8, 9, 10] (refined: half-gaps)
- Stop_loss: NQ [1000000], ES [200000] (upper edge is an 'off' value: kept)
- Take_profit: NQ [1000000], ES [200000] (upper edge is an 'off' value: kept)

Sets per market per bar period: 27; per market: 54.

Extension (2026-11-30 09:45 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (48 minutes), so the bar periods [55, 65, 77, 96] are added with the same sets; the study and the choice are made again on the whole second grid (6 bar periods, 162 sets per market).

</details>

- **Independent review** ([b01](../optimized-originals/reviews/b01.md), 2026-11-30 14:24; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 4, 5, 7, 8, 9, 10, 11, 13; corrected or answered since: 3, 5, 7, 8. The reviewer on the weight of the evidence (figures as they were on that day): Across 360/162 settings, walk-forward scored 0.70/−0.12 and overfitting was 60%. NQ lost money in four years. Its five-length mean was 0.20, ES’s 0.79. The best 5% supplied 369%/87% and double costs leave $12/$32. Bar-close bid snapshots and absent bracket legs matter more than the precision of those dollar estimates.


### Strategy 45 with the author's NQ feed

[`Strategy45OptimizedNQFeed.cs`](../optimized-originals/Strategy45OptimizedNQFeed.cs) uses the MACD on NQ's 30-minute series and the bid from that series for the chart's contract month and sends orders to the chart instrument. [Review b01, finding 3](../optimized-originals/reviews/b01.md)

The reference uses the study's saved set-up. Strategy 45 uses one contract at every profit tier in this comparison. Exact settings for each market and feed are in `S/opt/review/f2445/queue_nq_feed.json`, in the rows keyed by the run IDs cited below.

**Defaults of the class.** The author's settings (the study's reference set-up with one contract at every profit tier): with the NQ feed they score F 1.10 against 0.14 for the delivered settings (`s2`), and the owner chose on 2026-12-02 that the higher-scoring preset is this class's default; the chart-feed class `Strategy45Optimized` keeps its own. Run at these defaults on the test machine on 2026-12-02 on NQ and ES (runs `chk_nqf_Strategy45_NQ` and `chk_nqf_Strategy45_ES`, no setting applied), the class gave every trade of the reference set-up's author's-NQ-feed runs below (`afin1_oStrategy45_f2445_nqfeed_reference_NQ` and `_ES`), row for row (`S/opt/orig/identity_2026-12-02_nqfeed_defaults.json`).

F on NQ, MNQ, ES, MES. Both feeds and both presets use the same scoring markets. The first line in each market cell shows full / recent range-normalized Sharpe and their mean (market score). The second line gives trades priced, net dollars per session at one contract, plain Sharpe (full, then recent), daily profit factor and largest daily-closing drawdown in dollars. The recent window starts in 2024. F averages the mini and micro scores within each eligible index, then averages the indices. Sources are the fresh Analyzer rows in the study scratchpad (S). Calculations use `S/opt/lib/finals.py` lines 65–96, `S/opt/lib/mkreport.py` lines 86–110 and `S/opt/deliver/build_ats.py` lines 170–198.

**Delivered settings (`s2`).** F on NQ, MNQ, ES, MES, chart feed **0.78**, author’s NQ feed **0.14**.

NQ identity · Identical (348 ordered trades). `S/results/afin1_oStrategy45_f2445_chart_s2_NQ/trades.csv` rows 1–348 and `S/results/afin1_oStrategy45_f2445_nqfeed_s2_NQ/trades.csv` rows 1–348

| Traded market | Chart feed | Author’s NQ feed | Chart and NQ feed sources |
|---|---|---|---|
| NQ | 0.03 / 0.48 · 0.26<br>345 · $17 · 0.23 · 0.63 · 1.12 · $38,087 | 0.03 / 0.48 · 0.26<br>345 · $17 · 0.23 · 0.63 · 1.12 · $38,087 | `S/results/afin1_oStrategy45_f2445_chart_s2_NQ/trades.csv` rows 1–348; `S/results/afin1_oStrategy45_f2445_nqfeed_s2_NQ/trades.csv` rows 1–348 |
| MNQ | 0.18 / 0.44 · 0.31<br>328 · $2 · 0.32 · 0.60 · 1.17 · $2,678 | 0.06 / 0.46 · 0.26<br>327 · $2 · 0.23 · 0.62 · 1.12 · $3,870 | `S/results/afin1_oStrategy45_f2445_chart_s2_MNQ/trades.csv` rows 1–331; `S/results/afin1_oStrategy45_f2445_nqfeed_s2_MNQ/trades.csv` rows 1–330 |
| ES | 0.87 / 1.85 · 1.36<br>325 · $36 · 1.09 · 1.89 · 1.80 · $11,832 | −0.21 / 0.22 · 0.01<br>136 · −$3 · −0.19 · 0.20 · 0.86 · $16,062 | `S/results/afin1_oStrategy45_f2445_chart_s2_ES/trades.csv` rows 1–329; `S/results/afin1_oStrategy45_f2445_nqfeed_s2_ES/trades.csv` rows 1–137 |
| MES | 0.81 / 1.54 · 1.18<br>183 · $3 · 0.99 · 1.68 · 1.65 · $776 | −0.12 / 0.17 · 0.03<br>78 · −$0.4 · −0.22 · 0.15 · 0.84 · $1,197 | `S/results/afin1_oStrategy45_f2445_chart_s2_MES/trades.csv` rows 1–184; `S/results/afin1_oStrategy45_f2445_nqfeed_s2_MES/trades.csv` rows 1–78 |

**Strategy 45 bracket orders**

- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_chart_s2_NQ/ntlog.txt` at line 1 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_nqfeed_s2_NQ/ntlog.txt` at line 1 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_chart_s2_MNQ/ntlog.txt` at line 2 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_nqfeed_s2_MNQ/ntlog.txt` at line 2 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_chart_s2_ES/ntlog.txt` at line 1 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_nqfeed_s2_ES/ntlog.txt` at line 1 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_chart_s2_MES/ntlog.txt` at line 1 (target)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_nqfeed_s2_MES/ntlog.txt` at line 1 (stop)

**Reference set-up.** F on NQ, MNQ, ES, MES, chart feed **0.64**, author’s NQ feed **1.10**.

NQ identity · Identical (361 ordered trades). `S/results/afin1_oStrategy45_f2445_chart_reference_NQ/trades.csv` rows 1–361 and `S/results/afin1_oStrategy45_f2445_nqfeed_reference_NQ/trades.csv` rows 1–361

| Traded market | Chart feed | Author’s NQ feed | Chart and NQ feed sources |
|---|---|---|---|
| NQ | 0.80 / 1.31 · 1.06<br>358 · $64 · 0.90 · 1.27 · 1.49 · $17,279 | 0.80 / 1.31 · 1.06<br>358 · $64 · 0.90 · 1.27 · 1.49 · $17,279 | `S/results/afin1_oStrategy45_f2445_chart_reference_NQ/trades.csv` rows 1–361; `S/results/afin1_oStrategy45_f2445_nqfeed_reference_NQ/trades.csv` rows 1–361 |
| MNQ | 0.63 / 0.96 · 0.79<br>340 · $5 · 0.67 · 0.85 · 1.35 · $2,715 | 0.78 / 1.29 · 1.03<br>338 · $6 · 0.88 · 1.25 · 1.48 · $1,746 | `S/results/afin1_oStrategy45_f2445_chart_reference_MNQ/trades.csv` rows 1–342; `S/results/afin1_oStrategy45_f2445_nqfeed_reference_MNQ/trades.csv` rows 1–340 |
| ES | 0.40 / 0.61 · 0.50<br>399 · $26 · 0.56 · 0.70 · 1.29 · $26,091 | 0.91 / 1.44 · 1.18<br>358 · $38 · 1.07 · 1.46 · 1.62 · $9,676 | `S/results/afin1_oStrategy45_f2445_chart_reference_ES/trades.csv` rows 1–402; `S/results/afin1_oStrategy45_f2445_nqfeed_reference_ES/trades.csv` rows 1–361 |
| MES | −0.05 / 0.47 · 0.21<br>256 · $0.2 · 0.04 · 0.64 · 1.02 · $2,781 | 0.91 / 1.39 · 1.15<br>201 · $3 · 0.93 · 1.40 · 1.52 · $854 | `S/results/afin1_oStrategy45_f2445_chart_reference_MES/trades.csv` rows 1–261; `S/results/afin1_oStrategy45_f2445_nqfeed_reference_MES/trades.csv` rows 1–203 |

**Strategy 45 bracket orders**

- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_chart_reference_NQ/ntlog.txt` at line 1 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_nqfeed_reference_NQ/ntlog.txt` at line 1 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_chart_reference_MNQ/ntlog.txt` at line 2 (target)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_nqfeed_reference_MNQ/ntlog.txt` at line 2 (target)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_chart_reference_ES/ntlog.txt` at line 1 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_nqfeed_reference_ES/ntlog.txt` at line 1 (stop)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_chart_reference_MES/ntlog.txt` at line 1 (target)
- Skipped bracket legs in `S/results/afin1_oStrategy45_f2445_nqfeed_reference_MES/ntlog.txt` at line 1 (target)
