# Strategy 1: the author's open-source classes

Written 2026-12-01 20:29 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-1.md`](../../strategies/strategy-1.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 1 | GC | Qualified | armed | 113 | 60 | 48.3 | 0.96 | -$3,020 | -$27 | -$37,750 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 163). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy1`

*Version:* the author's release.

Strategy1 trades crossovers between a linear regression line and a volume-weighted moving average on closing prices. It enters long on an upward cross and short on a downward cross.

- **Entry rule:** On each primary bar close the class evaluates CrossAbove(LinReg1, VWMA1, 1), then independently evaluates CrossBelow(LinReg1, VWMA1, 1). A cross to strictly above submits a long market entry, and a cross to strictly below submits a short market entry. An equal reading on the current close alone triggers neither. Both indicators use Close and both orders use an empty signal name.
- **Exits:** An opposite market entry reverses an open position. The platform's session-close exit is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class defines no protective stop, profit target, trailing stop or other exit.
- **Filters and limits:** The class skips updates when BarsInProgress differs from zero or CurrentBars[0] is below 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no intraday entry window, weekday filter or daily profit or loss limit in this class.
- **Size:** EnterLong and EnterShort each pass Convert.ToInt32(DefaultQuantity). There is no separate sizing parameter or rule to increase the quantity.
- **Documented set-up:** The source defaults are LinRegres=14 and VMARes=14. For March 2021–March 2022 the author listed NQ 36-range bars, both directions, with a 17:00 Eastern autoclose (16:00 Central). The April 2022–April 2023 sheet listed MGC 60, NQ 56, EMD 58 and FDAX 46-minute bars, each at 14/14. The companion sheet specifies 17:00 Eastern autoclose (16:00 Central) and gives no entry window. The first strategy row of the published Q2 2023 chart lists MNQ 57-minute bars at 14/14 for July 2022–July 2023. The Q2 2025 incubator listed GC 88-minute and NQ 54-minute bars at 14/14. The April 2026 Wave 2 reset guide assigned Strategy 1 to HG, 6B, NQ and ES and changed the chart period from 29 to 33 minutes. From May 17 to June 7, 2026, Wave 3 used the original indicator defaults on HG, 6B and ES at 33 minutes, with one contract on HG and ES and five on 6B. The July 2026 table lists the separate Strategy1_Enhanced deployment on GC 88-minute bars, long and short, from 09:15 to 12:30 Central.
- **Needs:** The class instantiates NinjaTrader's LinReg(Close, Convert.ToInt32(LinRegres)) and VWMA(Close, Convert.ToInt32(VMARes)). It processes the primary series on Calculate.OnBarClose. It adds no secondary series or custom indicator and sets high fill resolution with one-minute data.
- **Limits:** The original class exposes only the two indicator periods, so it cannot set the July deployment's trading window. The 2023 backtest sheet specifies a secondary one-tick series. The original class uses one-minute High fill resolution.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md:43-67`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-1/index.md:73-79`, `strategies/strategy-1.md:35-41`, `strategies/strategy-1.md:82-88`, `content/newsletter/2026-01-30-revisiting-automated-trading-strategy/index.md:2-5`, `content/newsletter/2026-01-30-revisiting-automated-trading-strategy/index.md:41-55`, `content/newsletter/2026-01-30-revisiting-automated-trading-strategy/index.md:69-73`, `downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs:25-60`, `downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs:62-90`, `downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs:94-109`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:10-10`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:2-8`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:43-44`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:4-5`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:30-38`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:293-295`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:52-54`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:2-2`, `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/sheets/01-sheet30.csv:8-8`, `content/newsletter/2023-07-18-automated-trading-strategies-q2-2023/index.md:113-113`, `content/newsletter/2023-07-22-stop-press-new-q2-backtest-results/index.md:67-67`, `content/ats-research/2026-04-04-wave-2-apm-experiment-update-reset/index.md:83-85`, `downloads/gdrive/wave2-experiment-guide-2__1VGqGO7igehELrxzfKRZke1itWr1YHlGr/Wave2_Experiment_Guide(2).txt:53-54`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:143-146`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:225-239`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:276-288`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:14-25`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:61-67`.

**Files.** [`Strategy1.cs`](../../downloads/gdrive/copy-of-strategy-1-nt8__1x2_A0mqrNZ-Ta7jbrvaR7ZgBOkkgJOBi/src/Strategies/Strategy1.cs).

**The author's published back-tests and sheets.**

22 rows of the author's own result sheets and posts name this class (13 backtest, 9 forward test), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | MNQ | 57 minute | 2022-07-01 to 2023-07-01 | $13,323 | 1.37 | -$4,891 | 577 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | NQ | 56 minute | 2022-04-01 to 2023-04-01 | $116,145 | 1.25 | -$27,330 | 569 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:6`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 6 |
| backtest | FDAX | 46 minute | 2022-04-01 to 2023-04-01 | $109,750 | 1.49 | -$18,275 | 337 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:7`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 7 |
| backtest | EMD | 58 minute | 2022-04-01 to 2023-04-01 | $86,540 | 1.22 | -$27,120 | 545 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:5`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 5 |
| backtest | MGC | 60 minute | 2022-04-01 to 2023-04-01 | $3,789 | 1.29 | -$1,364 | 437 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:8`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 8 |
| backtest | NQ | 56 minute | 2021-12-01 to 2022-12-01 | $103,290 | 1.20 | -$45,840 | 535 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:10` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 12).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 12,893 | -$146,035 | -4.35 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MGC 60-minute bars; `LinRegres=14`, `VMARes=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `CrossLookbackBars=1`.
- **To know before running it:** The author's recipe is for MGC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted).
- **Comparison with the author's class:** 4,178 identical trades on NQ, 60-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.32 against -0.58 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.31 against -0.51). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy1Optimized.cs`](../optimized-originals/Strategy1Optimized.cs), labeled `Strategy1Optimized`; its defaults are the settings for NQ and MNQ on 102-minute bars. ES and MES: 102-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1880 trades), ES (1855 trades).
- **Changed from the reference set-up, NQ and MNQ:** `LinRegres` 14 → 11, `VMARes` 14 → 15, bar period (minutes) 60 → 102.
- **Changed from the reference set-up, ES and MES:** `LinRegres` 14 → 11, `VMARes` 14 → 15, bar period (minutes) 60 → 102.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 4,136 | $18 | 0.08 | 0.03 | 1.02 | $125,996 |
| Optimized (delivered) | NQ | 1,868 | $165 | 0.92 | 1.04 | 1.25 | $72,230 |
| Reference set-up | MNQ | 3,790 | −$0.5 | −0.02 | 0.22 | 1.00 | $13,826 |
| Optimized (delivered) | MNQ | 1,801 | $17 | 0.89 | 1.07 | 1.25 | $6,186 |
| Reference set-up | ES | 4,305 | −$79 | −0.60 | −0.76 | 0.89 | $192,052 |
| Optimized (delivered) | ES | 1,840 | −$22 | −0.22 | −0.23 | 0.95 | $116,999 |
| Reference set-up | MES | 2,674 | −$12 | −0.84 | −0.90 | 0.85 | $16,093 |
| Optimized (delivered) | MES | 1,170 | −$3 | −0.26 | −0.12 | 0.94 | $6,740 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $18 → $165 (Sharpe 0.08 → 0.92, since 2024 0.03 → 1.04); MNQ −$0.5 → $17 (Sharpe −0.02 → 0.89, since 2024 0.22 → 1.07); ES −$79 → −$22 (Sharpe −0.60 → −0.22, since 2024 −0.76 → −0.23); MES −$12 → −$3 (Sharpe −0.84 → −0.26, since 2024 −0.90 → −0.12).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $165 → $134; MNQ $17 → $13; ES −$22 → −$48; MES −$3 → −$7.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 227%; MNQ 233%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$1,707, 2020 $44,539, 2021 $28,814, 2022 $52,964, 2023 $25,140, 2024 $84,799, 2025 $20,096, 2026 $81,721; ES 2019 $5,750, 2020 −$20,183, 2021 $4,902, 2022 −$3,121, 2023 −$12,303, 2024 −$10,177, 2025 −$21,766, 2026 $13,076.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 96: 0.91, 99: 0.29, **102: 0.96**, 105: 0.94, 108: 0.72 (mean 0.76; the five side by side 0.86, mean correlation of their daily results 0.73; 3% of their entries and 70% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 96: −0.32, 99: −0.38, **102: −0.34**, 105: −0.60, 108: −0.28 (mean −0.38; the five side by side −0.42, mean correlation of their daily results 0.77; 3% of their entries and 69% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,144,610, $310 a day); two thirds up to 10 ($5,750,960, $1,125 a day); most net result a day at 27 contracts ($15,623,007, $1,695 a day); participation limit: not met even by one contract (50.4% of the entries and 61.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $181,292, $46 a day); two thirds up to 12 ($727,927, $139 a day); most net result a day at 34 contracts ($2,073,911, $219 a day); participation limit: not met even by one contract (38.2% of the entries and 56.4% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (27.2% of the entries and 6.4% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (34.6% of the entries and 14.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.0% late there; 90% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($712 a day, Sharpe 0.70), two thirds up to 6 ($712 a day, Sharpe 0.70); ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.32 against −0.58 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.31 and −0.51): on NQ 0.86 over the whole history and 1.06 for 2024-26 (reference set-up: −0.06 and −0.11), on ES −0.23 and −0.44 (−0.79 and −1.10), on MNQ 0.85 and 1.10 (−0.20 and 0.13), on MES −0.34 and −0.27 (−1.21 and −1.30). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$43,823 on ES and −$3,594 on MES, against $336,367 on NQ and $33,013 on MNQ. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.60 on NQ and −0.64 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.99 and −0.22 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Where candidate `s1`'s settings sit in the two grids: In the first grid the bar period 102 was the largest value tested. The second grid tested 88, 102, 128 and 154 and its choice has 102 again. No setting of it is on the same edge of both grids.
- Candidate `s1` (delivered) scored 0.32. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` scored 0.29. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the first grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.56 (the study's final choice, `s1`, on the same days 0.99, the reference set-up −0.06); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.60 (the study's final choice, `s1`, on the same days 0.99, the reference set-up −0.06); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.80 (the study's final choice, `s1`, on the same days −0.22, the reference set-up −0.84); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.64 (the study's final choice, `s1`, on the same days −0.22, the reference set-up −0.84). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.54 (the study's final choice, `s1`, on the same days 0.99, the reference set-up −0.06); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.43 (the study's final choice, `s1`, on the same days 0.99, the reference set-up −0.06); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.46 (the study's final choice, `s1`, on the same days −0.22, the reference set-up −0.84); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.41 (the study's final choice, `s1`, on the same days −0.22, the reference set-up −0.84). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.58) | $18 (0.08 / 0.03; $125,996; −0.08) | −$0.5 (−0.02 / 0.22; $13,826; −0.04) | −$79 (−0.60 / −0.76; $192,052; −0.94) | −$12 (−0.84 / −0.90; $16,093; −1.25) |
| `s1` (0.32), delivered | $165 (0.92 / 1.04; $72,230; 0.96) | $17 (0.89 / 1.07; $6,186; 0.98) | −$22 (−0.22 / −0.23; $116,999; −0.34) | −$3 (−0.26 / −0.12; $6,740; −0.31) |
| `s1b` (0.29) | $137 (0.71 / 1.06; $77,915; 0.81) | $13 (0.65 / 0.99; $6,606; 0.75) | **−$14 (−0.13 / 0.32; $102,396; 0.02)** | −$4 (−0.38 / −0.13; $7,768; −0.41) |

- Candidate `s1b`, what differs from the delivered settings: `LinRegres` 11 → 10, `VMARes` 15 → 14 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 6498 sets per market.

First-grid choice: CrossLookbackBars=1, LinRegres=11, VMARes=15, BarMinutes=102 (NQ); CrossLookbackBars=1, LinRegres=11, VMARes=15, BarMinutes=102 (ES).
Bars: [32, 46, 60, 74, 88, 102] -> [88, 102, 128, 154] (upper edge, beyond it).

- CrossLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- LinRegres: NQ [10, 11, 12], ES [10, 11, 12] (refined: half-gaps)
- VMARes: NQ [14, 15, 16], ES [14, 15, 16] (refined: half-gaps)

Sets per market per bar period: 9; per market: 36.

</details>

- **Independent review** ([b22](../optimized-originals/reviews/b22.md), 2026-12-01 10:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 5; corrected or answered since: 3, 5. The reviewer on the weight of the evidence (figures as they were on that day): The 6,498/36-set grids chose the same 11/15 settings at 102 minutes. First-grid neighborhood 0.252 and annual selection 0.60/−0.64 show the market split. Positive years were 7/3. NQ concentration was 227%, ES lost money overall, and doubled costs left $134/−$48.


### `Strategy1_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

Strategy 1 trades crosses between a linear regression of closing prices and a volume-weighted moving average of closing prices. The Enhanced build controls when the strategy can enter, which direction it may trade and how many contracts it submits.

- **Entry rule:** With Calculate=Calculate.OnBarClose, each eligible primary bar tests CrossAbove(LinReg1, VWMA1, 1) for a long market entry unless Direction is Short, then independently tests CrossBelow(LinReg1, VWMA1, 1) for a short market entry unless Direction is Long. Both use the current bar’s crossover test with a one-bar lookback. An eligible opposite entry can reverse an existing position.
- **Exits:** With FlattenAtWindowEnd=true, the first bar close outside the allowed window with an open position calls ExitLong() or ExitShort() at market. With the switch off, the strategy holds through the window boundary. Opposite entries can still reverse the position, and IsExitOnSessionCloseStrategy=true with ExitOnSessionCloseSeconds=30 enables the platform’s separate session-close exit. The class submits no stop-loss or profit-target orders.
- **Filters and limits:** EnableTimeFilter=true compares ToTime(Time[0]) to StartTime and EndTime on the Central clock. Start is inclusive and end is exclusive. If start exceeds end, the window spans midnight. Turning the filter off admits all times and bypasses the window flatten. BarsInProgress must equal zero and CurrentBars[0] must be at least one. BarsRequiredToTrade=20 and EntriesPerDirection=1.
- **Size:** Quantity=1 is passed directly to both entry orders. The Quantity property has a minimum of one contract.
- **Documented set-up:** In July 2026 the Q3/Q4 table lists GC on 88-minute bars, long and short, from 09:15 through the 12:30 Central cut-off. The source sets LinRegres=14, VMARes=14, EnableTimeFilter=true, StartTime=91500, EndTime=123000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. It sets OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Minute and OrderFillResolutionValue=1.
- **Needs:** LinReg and VWMA are NinjaTrader indicators applied to Close. The strategy adds no secondary series and uses bar-close logic with one-minute historical fills.
- **Limits:** Applying the class to an instrument other than GC prints a warning and allows trading to continue. Window exits are evaluated at bar closes, so the exit can be submitted after the configured cut-off.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-1.md:26-29`, `strategies/strategy-1.md:44-44`, `strategies/strategy-1.md:57-57`, `strategies/strategy-1.md:82-88`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:44-44`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:60-60`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:103-105`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:52-54`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:14-27`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:34-59`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:61-75`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:78-104`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:106-123`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs:125-149`.

**Files.** [`Strategy1_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy1_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | GC | 88 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Minute 88 | 2019-01-01 to 2026-11-13 | 512 | -$11,170 | -0.18 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): GC 88-minute bars; `LinRegres=14`, `VMARes=14`, `EnableTimeFilter=true`, `StartTime=91500`, `EndTime=123000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `CrossLookbackBars=1`.
- **To know before running it:** The author's recipe is for GC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The source prints an intended-instrument warning on NQ, ES, MNQ and MES. Orders still run on the selected primary instrument.
- **Comparison with the author's class:** 453 identical trades on NQ, 88-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.84 against -0.03 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.73 against -0.08). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy1_EnhancedOptimized.cs`](../optimized-originals/Strategy1_EnhancedOptimized.cs), labeled `Strategy1_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 56-minute bars. ES and MES: 56-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1176 trades), ES (1166 trades).
- **Changed from the reference set-up, NQ and MNQ:** `CrossLookbackBars` 1 → 3, `FlattenAtWindowEnd` true → false, `LinRegres` 14 → 20, `StartTime` 91500 → 81500, `VMARes` 14 → 20, bar period (minutes) 88 → 56.
- **Changed from the reference set-up, ES and MES:** `CrossLookbackBars` 1 → 3, `FlattenAtWindowEnd` true → false, `LinRegres` 14 → 20, `StartTime` 91500 → 81500, `VMARes` 14 → 20, bar period (minutes) 88 → 56.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 451 | −$17 | −0.27 | 0.10 | 0.87 | $59,483 |
| Optimized (delivered) | NQ | 1,167 | $83 | 0.66 | 1.32 | 1.23 | $124,340 |
| Reference set-up | MNQ | 466 | −$2 | −0.26 | 0.31 | 0.87 | $6,779 |
| Optimized (delivered) | MNQ | 1,073 | $8 | 0.64 | 1.28 | 1.22 | $11,037 |
| Reference set-up | ES | 429 | −$2 | −0.06 | 0.36 | 0.97 | $25,920 |
| Optimized (delivered) | ES | 1,156 | $26 | 0.34 | 0.67 | 1.12 | $63,673 |
| Reference set-up | MES | 304 | −$0.4 | −0.08 | 0.44 | 0.96 | $2,272 |
| Optimized (delivered) | MES | 796 | $5 | 0.51 | 1.26 | 1.18 | $5,811 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$17 → $83 (Sharpe −0.27 → 0.66, since 2024 0.10 → 1.32); MNQ −$2 → $8 (Sharpe −0.26 → 0.64, since 2024 0.31 → 1.28); ES −$2 → $26 (Sharpe −0.06 → 0.34, since 2024 0.36 → 0.67); MES −$0.4 → $5 (Sharpe −0.08 → 0.51, since 2024 0.44 → 1.26).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $83 → $69; MNQ $8 → $6; ES $26 → $11; MES $5 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 217%; MNQ 219%; ES 393%; MES 295%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $5,162, 2020 $42,958, 2021 −$1,599, 2022 −$48,838, 2023 $12,588, 2024 $69,773, 2025 $90,770, 2026 −$2,614; ES 2019 −$2,709, 2020 $17,317, 2021 −$636, 2022 −$17,828, 2023 $9,054, 2024 $14,532, 2025 $27,314, 2026 $5,031.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 52: 0.36, 54: 0.40, **56: 1.08**, 58: 0.49, 60: 0.78 (mean 0.62; the five side by side 0.77, mean correlation of their daily results 0.52; 1% of their entries and 59% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 52: 0.50, 54: 0.66, **56: 0.38**, 58: 0.15, 60: 0.65 (mean 0.47; the five side by side 0.59, mean correlation of their daily results 0.48; 1% of their entries and 58% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $795,773, $155 a day); two thirds up to 10 ($3,973,636, $554 a day); most net result a day at 25 contracts ($9,924,432, $808 a day); participation limit: not met even by one contract (3.0% of the entries and 51.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $79,338, $15 a day); two thirds up to 11 ($435,629, $60 a day); most net result a day at 30 contracts ($1,186,382, $92 a day); participation limit: not met even by one contract (4.4% of the entries and 49.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $474,815, $48 a day); two thirds up to 9 ($2,135,915, $154 a day); most net result a day at 22 contracts ($5,219,788, $219 a day); participation limit: up to 2 contracts (1.4% of the entries and 1.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $57,356, $9 a day); two thirds up to 9 ($257,806, $28 a day); most net result a day at 24 contracts ($686,703, $42 a day); participation limit: not met even by one contract (1.4% of the entries and 10.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.1% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($465 a day, Sharpe 0.63), two thirds up to 6 ($465 a day, Sharpe 0.63); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 5.2% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($177 a day, Sharpe 0.30), two thirds up to 20 ($348 a day, Sharpe 0.24).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.84 against −0.03 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.73 and −0.08): on NQ 0.77 over the whole history and 1.39 for 2024-26 (reference set-up: −0.25 and 0.04), on ES 0.25 and 0.51 (−0.21 and 0.09), on MNQ 0.58 and 1.16 (−0.35 and 0.45), on MES 0.59 and 1.45 (−0.32 and 0.31). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$3,252 together and 2024 to 2026 net $9,085. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.35 on NQ and −0.58 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.61 and 0.25 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.53. In 53% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `CrossLookbackBars` 3 (the largest value tested); `LinRegres` 20 (the largest value tested); `VMARes` 20 (the largest value tested); `BarMinutes` 56 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.84. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.64. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored 0.45. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` scored 0.76. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.05 (the study's final choice, `s1`, on the same days 0.61, the reference set-up −0.21); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.35 (the study's final choice, `s1`, on the same days 0.61, the reference set-up −0.21); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.36 (the study's final choice, `s1`, on the same days 0.25, the reference set-up −0.26); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.58 (the study's final choice, `s1`, on the same days 0.25, the reference set-up −0.26). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.03) | −$17 (−0.27 / 0.10; $59,483; −0.10) | −$2 (−0.26 / 0.31; $6,779; 0.05) | −$2 (−0.06 / 0.36; $25,920; −0.06) | −$0.4 (−0.08 / 0.44; $2,272; −0.01) |
| `s1` (0.84), delivered | $83 (0.66 / 1.32; $124,340; 1.08) | $8 (0.64 / 1.28; $11,037; 0.87) | $26 (0.34 / 0.67; $63,673; 0.38) | $5 (0.51 / 1.26; $5,811; 1.02) |
| `s1b` (0.64) | $60 (0.56 / 1.03; $57,317; 0.79) | $5 (0.45 / 1.06; $6,463; 0.61) | $12 (0.20 / 1.15; $61,378; 0.38) | $5 (0.60 / 1.15; $3,596; 0.78) |
| `s1h` (0.45) | $25 (0.31 / 1.30; $74,006; 0.73) | $1 (0.14 / 1.08; $7,473; 0.42) | −$4 (−0.09 / 0.61; $39,861; 0.16) | $1 (0.18 / 0.74; $2,519; 0.49) |
| `s2` (0.76) | $75 (1.19 / 1.37; $18,282; 1.41) | $7 (1.14 / 1.32; $2,107; 1.46) | $19 (0.54 / −0.42; $28,117; 0.12) | $1 (0.30 / −0.40; $3,168; 0.05) |

- Candidate `s1b`, what differs from the delivered settings: `CrossLookbackBars` 3 → 2, `EndTime` 123000 → 133000, `StartTime` 81500 → 91500 (on every market).
- Candidate `s1h`, what differs from the delivered settings: `CrossLookbackBars` 3 → 2, `FlattenAtWindowEnd` false → true, `LinRegres` 20 → 8, `StartTime` 81500 → 91500 (on every market).
- Candidate `s2`, what differs from the delivered settings: `LinRegres` 20 → 25, `StartTime` 81500 → 91500, `VMARes` 20 → 30 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: CrossLookbackBars=3, EndTime=123000, FlattenAtWindowEnd=False, LinRegres=20, StartTime=81500, VMARes=20, BarMinutes=56 (NQ); CrossLookbackBars=3, EndTime=123000, FlattenAtWindowEnd=False, LinRegres=20, StartTime=81500, VMARes=20, BarMinutes=56 (ES).
Bars: [56, 88, 132] -> [28, 42, 56, 88] (lower edge, beyond it).

- CrossLookbackBars: NQ [3, 4, 5], ES [3, 4, 5] (upper edge, beyond it)
- EndTime: NQ [113000, 123000, 133000], ES [113000, 123000, 133000] (clock time, the list's step)
- LinRegres: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- StartTime: NQ [71500, 81500, 91500], ES [71500, 81500, 91500] (clock time, the list's step)
- VMARes: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b08](../optimized-originals/reviews/b08.md), 2026-12-01 01:36; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 13; corrected or answered since: 13. The reviewer on the weight of the evidence (figures as they were on that day): The 1,944 settings produced 1,350 distinct outcomes per mini. Neighborhood 0.51, walk-forward 0.72/−0.40. It alone triggered the delivered weak-evidence flag, with 133/252 half-splits below median. Both minis lost in three years. The best 5% supplied 214%/386%. Doubled costs leave +$71/+$12, against a $123,950 NQ daily-close drawdown.
