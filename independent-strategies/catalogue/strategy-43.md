# Strategy 43: the author's open-source classes

Written 2026-11-30 17:36 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-43.md`](../../strategies/strategy-43.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 43 | NQ | Core | live | 49 | 309 | 48.5 | 1.04 | $8,205 | $167 | -$29,365 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 53). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy43`

*Version:* the author's release.

This strategy uses crosses of the primary MACD and its average to compare the bid and MACD value with integer readings saved at crosses. It buys on qualifying upward crosses and sells short on qualifying downward crosses, with a tick stop, a tick target and a session-close exit.

- **Entry rule:** At the primary bar close, MACD(Close, 12, 26, 9) supplies the current MACD and average. On a one-bar cross above or below, the strategy first records the current bid and MACD for that direction using Convert.ToInt32. Every entry requires the average strictly above MACDbottom and strictly below MACDtop. Each price comparison uses the current bid plus Limitlong times TickSize. On a cross above, four independent tests can each submit a long market order. Against the stored down-cross pair, a long requires the adjusted bid above its bid and MACD below its MACD, or the adjusted bid below its bid and MACD above its MACD. Against the up-cross pair just refreshed, a long requires the adjusted bid below its bid and MACD above its MACD, or the adjusted bid at or above its bid and MACD below its MACD. On a cross below, two independent conditions submit short market orders. Both require the adjusted bid strictly above the stored up-cross bid. One requires current MACD below the stored up-cross MACD and the other requires it above, so equality submits neither.
- **Exits:** In State.DataLoaded, SetProfitTarget and SetStopLoss configure a limit target TP ticks from entry and a non-simulated stop-market order SL ticks from entry for each entry execution. Both use an empty entry signal name and StopTargetHandling=StopTargetHandling.PerEntryExecution. An opposite managed market entry can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose. Updates on secondary bars and on primary bar indices below 3 return immediately. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The defaults are SL=1000, TP=1000, Limitlong=-10, Limitshort=10, MACDtop=20 and MACDbottom=-20. There is no user-defined entry window or weekday test.
- **Size:** Each managed market entry requests Convert.ToInt32(DefaultQuantity). The release describes its test on one NQ contract. The source assigns no separate contract count.
- **Documented set-up:** The February 2022 release specifies NQ 30-minute bars, zero bid offsets and unlimited stops, targets and MACD bounds. Variation 43a sets the upper and lower MACD bounds to 40 and -40. The March 2021 to March 2022 results sheet lists NQ 30-minute bars, a one-tick secondary series for the backtest and an autoclose at 17:00 Eastern (16:00 Central). The October 2022 report added MCL 39-minute bars. The December 2022 master sheet lists NQ 60-minute and YM 22-minute bars, a 100,000-tick stop, a 10,000-tick target, zero bid offsets and upper and lower MACD bounds of 20,000 and -100. It also specifies the 16:00 Central autoclose. The sheet for the year ending April 1, 2023 lists FDAX 60-minute, ES 20-minute, RTY 57-minute and YM 29-minute bars with those same six inputs. Its workbook again specifies a 17:00 Eastern (16:00 Central) autoclose and a one-tick secondary series for the table. In the Q2 2025 Incubator, NQ 55, ES 76 and YM 26 minutes use zero bid offsets. NQ 81 and 86 and ES 83 minutes use the source-default offsets. All six use the source-default exits and MACD bounds. The Q2 Week 7 portfolio lists NQ 86-minute and ES 83-minute bars with all six source defaults and gives no entry window or weekday filter. The September 2025 report includes ES and YM in a Friday team, the October alert names NQ variants, and the December post discusses trading on Tuesdays. Those later mentions give no new bar period or six-input configuration.
- **Needs:** The class uses NinjaTrader’s built-in MACD and GetCurrentBid(0). It adds NQ 03-22 Last data as a 36-range series and a 24-minute series. The range series needs historical ticks. Signals, stored values and order submissions use only the primary series.
- **Limits:** The source description gives a 30-minute example with unlimited stops and targets, zero offsets and a ±40 MACD band. Its executable defaults use the six values listed under filters and limits. Limitlong drives both directions and Limitshort is never read by the entry code. Up-cross comparisons can use the current bar’s newly rounded bid and MACD. The four bid and MACD records start at 1, so an early entry can compare against that value before the first opposite cross. PreviouscrossaboveMACDbid also starts at 1 and is never read.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-43.md:22-39`, `forwardtest/README.md:6-11`, `content/strategy-descriptions/2022-02-15-automated-trading-strategy-43-and/index.md:75-85`, `content/strategy-descriptions/2022-02-15-automated-trading-strategy-43-and/index.md:202-212`, `content/strategy-descriptions/2022-02-15-automated-trading-strategy-43-and/index.md:264-272`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:61-61`, `content/the-mudder-report/2022-10-24-the-mudder-report-20-101622-102122/index.md:34-34`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:22-28`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-5`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:75-78`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-4`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:58-61`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:57-63`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:1-2`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:14-15`, `forwardtest/book.csv:52-54`, `content/the-mudder-report/2025-09-19-the-mudder-report-q3-ended-up-154k/index.md:178-205`, `content/ats-research/2025-10-05-ats-strategy-alerts-october-5-october/index.md:132-144`, `content/the-mudder-report/2025-12-07-the-mudder-report-and-eoy-project/index.md:219-225`, `downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Indicators/@MACD.cs:79-100`, `downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs:25-36`, `downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs:38-73`, `downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs:74-88`, `downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs:91-122`, `downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs:124-162`, `downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs:164-184`, `downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs:186-222`.

**Files.** [`Strategy43.cs`](../../downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Strategies/Strategy43.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-43__12ZlJgNLJ4ro4cct6l-AcjJwplRye4oAq/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

81 rows of the author's own result sheets and posts name this class (62 forward test, 19 backtest), in 18 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | ES | 20 minute | 2022-04-01 to 2023-04-01 | $106,537 | 1.43 | -$14,975 | 502 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:57`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 58 |
| backtest | FDAX | 60 minute | 2022-04-01 to 2023-04-01 | $81,775 | 1.91 | -$17,700 | 131 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:58`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 59 |
| backtest | YM | 29 minute | 2022-04-01 to 2023-04-01 | $60,570 | 1.49 | -$15,485 | 337 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:60`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 61 |
| backtest | RTY | 57 minute | 2022-04-01 to 2023-04-01 | $28,330 | 1.35 | -$8,140 | 212 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:59`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 60 |
| backtest | NQ | 60 minute | 2021-12-01 to 2022-12-01 | $103,155 | 1.39 | -$45,230 | 183 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:76` |
| backtest | YM | 22 minute | 2021-12-01 to 2022-12-01 | $78,155 | 1.49 | -$12,915 | 452 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:75` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 38).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 1,617 | $121,790 | 0.45 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 1,617 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): FDAX 60-minute bars; `SL=100000`, `TP=10000`, `Limitlong=0`, `Limitshort=0`, `MACDtop=20000`, `MACDbottom=-100`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookbackBars=1`, `FirstSignalBarIndex=3`.
- **To know before running it:** The author's recipe is for FDAX; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Adds another instrument: NQ 12-26. Needs tick data: historical NQ ticks build the added 36-range series. The April table lists a 16:00 Central autoclose and one-tick secondary data. The replica uses the instrument session close and loads the two NQ series in its source.
- **Comparison with the author's class:** 1,652 identical trades on NQ, 60-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.68 against 0.19 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.49 against 0.47). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy43Optimized.cs`](../optimized-originals/Strategy43Optimized.cs), labeled `Strategy43Optimized`; its defaults are the settings for NQ and MNQ on 86-minute bars. ES and MES: 86-minute bars, and set `SL=200`, `TP=2000`, `Limitlong=2`, `MACDtop=4000`, `MACDbottom=-20`.
- **Changed from the reference set-up, NQ and MNQ:** `Limitlong` 0 → 10, `MacdFastPeriod` 12 → 14, `MacdSlowPeriod` 26 → 16, `SL` 100000 → 1000, bar period (minutes) 60 → 86.
- **Changed from the reference set-up, ES and MES:** `MACDbottom` -100 → -20, `MACDtop` 20000 → 4000, `TP` 10000 → 2000, `Limitlong` 0 → 2, `MacdFastPeriod` 12 → 14, `MacdSlowPeriod` 26 → 16, `SL` 100000 → 200, bar period (minutes) 60 → 86.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,639 | $42 | 0.26 | −0.28 | 1.06 | $108,345 |
| Optimized (delivered) | NQ | 1,404 | $59 | 0.39 | −0.18 | 1.10 | $189,347 |
| Reference set-up | MNQ | 1,564 | −$4 | −0.20 | −0.48 | 0.95 | $20,882 |
| Optimized (delivered) | MNQ | 1,327 | $19 | 1.09 | 1.46 | 1.30 | $4,647 |
| Reference set-up | ES | 1,729 | $73 | 0.62 | 0.60 | 1.15 | $53,002 |
| Optimized (delivered) | ES | 1,375 | $34 | 0.37 | 0.68 | 1.09 | $50,535 |
| Reference set-up | MES | 1,062 | $0.1 | 0.01 | 0.36 | 1.00 | $5,722 |
| Optimized (delivered) | MES | 854 | $3 | 0.25 | 0.56 | 1.06 | $5,015 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $42 → $59 (Sharpe 0.26 → 0.39, since 2024 −0.28 → −0.18); MNQ −$4 → $19 (Sharpe −0.20 → 1.09, since 2024 −0.48 → 1.46); ES $73 → $34 (Sharpe 0.62 → 0.37, since 2024 0.60 → 0.68); MES $0.1 → $3 (Sharpe 0.01 → 0.25, since 2024 0.36 → 0.56). **On ES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on ES.
- **With the costs doubled** (net result a day at one contract): NQ $59 → $37; MNQ $19 → $16; ES $34 → $14; MES $3 → −$0.4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 416%; MNQ 162%; ES 458%; MES 670%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$9,960, 2020 $77,020, 2021 $28,690, 2022 $33,593, 2023 $14,520, 2024 $106,316, 2025 $48,336, 2026 −$178,348; ES 2019 $5,148, 2020 $10,469, 2021 $10,727, 2022 −$18,274, 2023 $6,930, 2024 $10,062, 2025 $5,950, 2026 $38,700.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $482,833, $59 a day); two thirds up to 5 ($2,416,093, $205 a day); most net result a day at 11 contracts ($5,319,517, $279 a day); participation limit: not met even by one contract (58.3% of the entries and 67.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $273,014, $84 a day); two thirds up to 26 ($1,421,282, $328 a day); most net result a day at 82 contracts ($4,492,281, $552 a day); participation limit: not met even by one contract (43.7% of the entries and 56.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $585,579, $64 a day); two thirds up to 8 ($2,344,626, $188 a day); most net result a day at 21 contracts ($6,162,682, $275 a day); participation limit: not met even by one contract (26.0% of the entries and 1.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $33,274, $3 a day); two thirds up to 3 ($99,901, $6 a day); most net result a day at 7 contracts ($233,345, $8 a day); participation limit: not met even by one contract (43.3% of the entries and 9.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1 not priced); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 8.6% late there); 90% of the one-contract Sharpe ratio up to 50 ($1,314 a day, Sharpe 0.33), two thirds up to 50 ($1,314 a day, Sharpe 0.33).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.68 against 0.19 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.49 and 0.47): on NQ 0.53 over the whole history and 0.19 for 2024-26 (reference set-up: 0.47 and 0.05), on ES 0.42 and 0.82 (0.67 and 0.68), on MNQ 0.96 and 1.44 (−0.18 and −0.60), on MES 0.41 and 0.69 (0.01 and 0.44). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$1,133 together and 2024 to 2026 net $4,456. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.24 on NQ and −0.22 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.11 and 0.50 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `Limitlong` 10 (the largest value tested).
- Candidate `s1` scored 0.49. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.59. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.68. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.50 (the study's final choice, `s2`, on the same days 1.11, the reference set-up 0.14); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.24 (the study's final choice, `s2`, on the same days 1.11, the reference set-up 0.14); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.41 (the study's final choice, `s2`, on the same days 0.50, the reference set-up 0.76); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.22 (the study's final choice, `s2`, on the same days 0.50, the reference set-up 0.76). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.19) | $42 (0.26 / −0.28; $108,345; 0.26) | −$4 (−0.20 / −0.48; $20,882; −0.39) | $73 (0.62 / 0.60; $53,002; 0.68) | $0.1 (0.01 / 0.36; $5,722; 0.22) |
| `s1` (0.49) | −$16 (−0.11 / −1.10; $223,872; −0.14) | $11 (0.61 / 0.83; $7,342; 0.71) | **$35 (0.38 / 0.88; $41,580; 0.74)** | $1 (0.12 / 0.75; $5,487; 0.66) |
| `s1b` (0.59) | $21 (0.27 / 0.70; $44,377; 0.63) | $5 (0.67 / 0.88; $3,200; 0.79) | $34 (0.78 / 0.55; $12,244; 0.53) | $3 (0.52 / 0.36; $1,493; 0.43) |
| `s2` (0.68), delivered | $59 (0.39 / −0.18; $189,347; 0.36) | $19 (1.09 / 1.46; $4,647; 1.20) | $34 (0.37 / 0.68; $50,535; 0.62) | $3 (0.25 / 0.56; $5,015; 0.55) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `Limitlong` 10 → 0, `MacdFastPeriod` 14 → 12, `MacdSlowPeriod` 16 → 18; ES and MES: `Limitlong` 2 → 0, `MacdFastPeriod` 14 → 12, `MacdSlowPeriod` 16 → 18.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `MACDtop` 20000 → 20, `Limitlong` 10 → 0, `MacdFastPeriod` 14 → 12, `MacdSlowPeriod` 16 → 34; ES and MES: `MACDtop` 4000 → 4, `Limitlong` 2 → 0, `MacdFastPeriod` 14 → 12, `MacdSlowPeriod` 16 → 34.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: Limitlong=0, MACDbottom=-100, MACDtop=20000, MacdFastPeriod=12, MacdSlowPeriod=18, SL=1000, TP=10000, BarMinutes=86 (NQ); Limitlong=0, MACDbottom=-20, MACDtop=4000, MacdFastPeriod=12, MacdSlowPeriod=18, SL=200, TP=2000, BarMinutes=86 (ES).
Bars: [34, 60, 86] -> [60, 86, 108, 130] (upper edge, beyond it).

- Limitlong: NQ [0, 5, 10], ES [0, 1, 2] (upper edge, beyond it)
- MACDbottom: NQ [-100], ES [-20] (kept: the two markets' lists came out of different length)
- MACDtop: NQ [20000], ES [4000] (upper edge is an 'off' value: kept)
- MacdFastPeriod: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- MacdSlowPeriod: NQ [14, 16, 18], ES [14, 16, 18] (lower edge, beyond it)
- SL: NQ [500, 750, 1000], ES [100, 150, 200] (lower edge, beyond it)
- TP: NQ [10000], ES [2000] (upper edge is an 'off' value: kept)

Sets per market per bar period: 81; per market: 324.

</details>
