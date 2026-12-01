# Strategy 1: the author's open-source classes

Written 2026-11-30 23:54 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-1.md`](../../strategies/strategy-1.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 1 | GC | Qualified | armed | 113 | 60 | 48.3 | 0.96 | -$3,020 | -$27 | -$37,750 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 163). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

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
- **Result:** optimized settings delivered (candidate `s1`): score 0.34 against -0.54 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.32 against -0.47). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy1Optimized.cs`](../optimized-originals/Strategy1Optimized.cs), labeled `Strategy1Optimized`; its defaults are the settings for NQ and MNQ on 102-minute bars. ES and MES: 102-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1880 trades), ES (1855 trades).
- **Changed from the reference set-up, NQ and MNQ:** `LinRegres` 14 → 11, `VMARes` 14 → 15, bar period (minutes) 60 → 102.
- **Changed from the reference set-up, ES and MES:** `LinRegres` 14 → 11, `VMARes` 14 → 15, bar period (minutes) 60 → 102.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 4,136 | $30 | 0.13 | 0.08 | 1.02 | $121,315 |
| Optimized (delivered) | NQ | 1,868 | $168 | 0.93 | 1.05 | 1.25 | $71,410 |
| Reference set-up | MNQ | 3,790 | $0.4 | 0.02 | 0.25 | 1.00 | $13,510 |
| Optimized (delivered) | MNQ | 1,801 | $17 | 0.90 | 1.08 | 1.25 | $6,140 |
| Reference set-up | ES | 4,305 | −$75 | −0.57 | −0.73 | 0.89 | $184,267 |
| Optimized (delivered) | ES | 1,840 | −$21 | −0.21 | −0.22 | 0.95 | $115,615 |
| Reference set-up | MES | 2,674 | −$11 | −0.80 | −0.86 | 0.86 | $15,336 |
| Optimized (delivered) | MES | 1,170 | −$3 | −0.25 | −0.11 | 0.94 | $6,595 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $30 → $168 (Sharpe 0.13 → 0.93, since 2024 0.08 → 1.05); MNQ $0.4 → $17 (Sharpe 0.02 → 0.90, since 2024 0.25 → 1.08); ES −$75 → −$21 (Sharpe −0.57 → −0.21, since 2024 −0.73 → −0.22); MES −$11 → −$3 (Sharpe −0.80 → −0.25, since 2024 −0.86 → −0.11).
- **With the costs doubled** (net result a day at one contract): NQ $168 → $140; MNQ $17 → $13; ES −$21 → −$46; MES −$3 → −$7.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 224%; MNQ 230%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$1,405, 2020 $45,160, 2021 $29,335, 2022 $53,475, 2023 $25,625, 2024 $85,410, 2025 $21,020, 2026 $82,925; ES 2019 $5,847, 2020 −$19,958, 2021 $5,086, 2022 −$2,919, 2023 −$12,143, 2024 −$9,952, 2025 −$21,491, 2026 $13,392.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 96: 0.93, 99: 0.30, **102: 0.98**, 105: 0.96, 108: 0.73 (mean 0.78; the five side by side 0.88, mean correlation of their daily results 0.73; 3% of their entries and 70% of their exits fall on the same time and side as one on another of the five charts); ES 96: −0.31, 99: −0.37, **102: −0.33**, 105: −0.59, 108: −0.27 (mean −0.37; the five side by side −0.41, mean correlation of their daily results 0.77; 3% of their entries and 69% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,715,824, $455 a day); two thirds up to 12 ($6,885,818, $1,367 a day); most net result a day at 33 contracts ($19,025,085, $2,112 a day); participation limit: not met even by one contract (46.8% of the entries and 58.2% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $181,087, $47 a day); two thirds up to 15 ($908,370, $173 a day); most net result a day at 42 contracts ($2,554,301, $270 a day); participation limit: not met even by one contract (32.5% of the entries and 50.7% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (23.6% of the entries and 2.8% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (31.9% of the entries and 11.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 8.0% late there); 90% of the one-contract Sharpe ratio up to 6 ($712 a day, Sharpe 0.70), two thirds up to 6 ($712 a day, Sharpe 0.70); ES: no size with a positive result.

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.34 against −0.54 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.32 and −0.47): on NQ 0.88 over the whole history and 1.07 for 2024-26 (reference set-up: −0.01 and −0.05), on ES −0.22 and −0.43 (−0.75 and −1.07), on MNQ 0.87 and 1.11 (−0.15 and 0.16), on MES −0.33 and −0.25 (−1.16 and −1.25). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$42,139 on ES and −$3,429 on MES, against $341,545 on NQ and $33,438 on MNQ. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.62 on NQ and −0.63 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.01 and −0.21 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Where candidate `s1`'s settings sit in the two grids: In the first grid the bar period 102 was the largest value tested. The second grid tested 88, 102, 128 and 154 and its choice has 102 again. No setting of it is on the same edge of both grids.
- Candidate `s1` (delivered) scored 0.34. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` scored 0.31. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the first grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.58 (the study's final choice, `s1`, on the same days 1.01, the reference set-up 0.00); NQ, chosen from both instruments' earlier years: 0.62 (the study's final choice, `s1`, on the same days 1.01, the reference set-up 0.00); ES, chosen from the instrument's own earlier years: −0.79 (the study's final choice, `s1`, on the same days −0.21, the reference set-up −0.80); ES, chosen from both instruments' earlier years: −0.63 (the study's final choice, `s1`, on the same days −0.21, the reference set-up −0.80). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.55 (the study's final choice, `s1`, on the same days 1.01); NQ, chosen from both instruments' earlier years: 0.44 (the study's final choice, `s1`, on the same days 1.01); ES, chosen from the instrument's own earlier years: −0.45 (the study's final choice, `s1`, on the same days −0.21); ES, chosen from both instruments' earlier years: −0.41 (the study's final choice, `s1`, on the same days −0.21). The reference set-up is not a set of this grid, so it has no figure here.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.54) | $30 (0.13 / 0.08; $121,315; −0.03) | $0.4 (0.02 / 0.25; $13,510; 0.00) | −$75 (−0.57 / −0.73; $184,267; −0.91) | −$11 (−0.80 / −0.86; $15,336; −1.21) |
| `s1` (0.34), delivered | $168 (0.93 / 1.05; $71,410; 0.98) | $17 (0.90 / 1.08; $6,140; 0.99) | −$21 (−0.21 / −0.22; $115,615; −0.33) | −$3 (−0.25 / −0.11; $6,595; −0.29) |
| `s1b` (0.31) | $140 (0.73 / 1.08; $77,190; 0.83) | $13 (0.67 / 1.00; $6,554; 0.77) | **−$13 (−0.12 / 0.33; $101,299; 0.03)** | −$4 (−0.37 / −0.12; $7,566; −0.40) |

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
- **Result:** optimized settings delivered (candidate `s1`): score 0.85 against -0.03 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.74 against -0.08). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy1_EnhancedOptimized.cs`](../optimized-originals/Strategy1_EnhancedOptimized.cs), labeled `Strategy1_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 56-minute bars. ES and MES: 56-minute bars, the same settings.
- **Changed from the reference set-up, NQ and MNQ:** `CrossLookbackBars` 1 → 3, `FlattenAtWindowEnd` true → false, `LinRegres` 14 → 20, `StartTime` 91500 → 81500, `VMARes` 14 → 20, bar period (minutes) 88 → 56.
- **Changed from the reference set-up, ES and MES:** `CrossLookbackBars` 1 → 3, `FlattenAtWindowEnd` true → false, `LinRegres` 14 → 20, `StartTime` 91500 → 81500, `VMARes` 14 → 20, bar period (minutes) 88 → 56.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 451 | −$17 | −0.27 | 0.10 | 0.87 | $59,365 |
| Optimized (delivered) | NQ | 1,167 | $84 | 0.67 | 1.33 | 1.23 | $123,950 |
| Reference set-up | MNQ | 466 | −$2 | −0.26 | 0.31 | 0.87 | $6,766 |
| Optimized (delivered) | MNQ | 1,073 | $8 | 0.65 | 1.29 | 1.22 | $11,013 |
| Reference set-up | ES | 429 | −$2 | −0.06 | 0.36 | 0.97 | $25,834 |
| Optimized (delivered) | ES | 1,156 | $26 | 0.35 | 0.68 | 1.12 | $63,597 |
| Reference set-up | MES | 304 | −$0.3 | −0.08 | 0.44 | 0.96 | $2,263 |
| Optimized (delivered) | MES | 796 | $5 | 0.52 | 1.27 | 1.19 | $5,795 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$17 → $84 (Sharpe −0.27 → 0.67, since 2024 0.10 → 1.33); MNQ −$2 → $8 (Sharpe −0.26 → 0.65, since 2024 0.31 → 1.29); ES −$2 → $26 (Sharpe −0.06 → 0.35, since 2024 0.36 → 0.68); MES −$0.3 → $5 (Sharpe −0.08 → 0.52, since 2024 0.44 → 1.27).
- **With the costs doubled** (net result a day at one contract): NQ $84 → $71; MNQ $8 → $6; ES $26 → $12; MES $5 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 214%; MNQ 216%; ES 386%; MES 290%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $5,260, 2020 $43,150, 2021 −$1,290, 2022 −$48,355, 2023 $12,860, 2024 $70,230, 2025 $91,295, 2026 −$2,420; ES 2019 −$2,667, 2020 $17,378, 2021 −$548, 2022 −$17,646, 2023 $9,148, 2024 $14,690, 2025 $27,444, 2026 $5,135.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,193,675, $227 a day); two thirds up to 12 ($4,769,609, $671 a day); most net result a day at 31 contracts ($12,309,872, $995 a day); participation limit: not met even by one contract (2.5% of the entries and 50.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $119,002, $22 a day); two thirds up to 13 ($514,961, $72 a day); most net result a day at 36 contracts ($1,424,085, $111 a day); participation limit: not met even by one contract (3.0% of the entries and 48.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $474,842, $49 a day); two thirds up to 10 ($2,373,385, $178 a day); most net result a day at 27 contracts ($6,406,284, $271 a day); participation limit: up to 2 contracts (1.2% of the entries and 1.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $57,367, $9 a day); two thirds up to 11 ($315,144, $35 a day); most net result a day at 30 contracts ($858,517, $52 a day); participation limit: not met even by one contract (1.4% of the entries and 10.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 7.1% late there); 90% of the one-contract Sharpe ratio up to 6 ($465 a day, Sharpe 0.63), two thirds up to 6 ($465 a day, Sharpe 0.63); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 5.2% late there); 90% of the one-contract Sharpe ratio up to 8 ($177 a day, Sharpe 0.30), two thirds up to 20 ($348 a day, Sharpe 0.24).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.85 against −0.03 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.74 and −0.08): on NQ 0.79 over the whole history and 1.40 for 2024-26 (reference set-up: −0.25 and 0.05), on ES 0.26 and 0.52 (−0.21 and 0.09), on MNQ 0.59 and 1.17 (−0.34 and 0.45), on MES 0.60 and 1.46 (−0.31 and 0.31). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$3,213 together and 2024 to 2026 net $9,146. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.72 on NQ and −0.40 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.62 and 0.25 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.53. In 53% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `CrossLookbackBars` 3 (the largest value tested); `LinRegres` 20 (the largest value tested); `VMARes` 20 (the largest value tested); `BarMinutes` 56 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.85. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.65. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored 0.46. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.04 (the study's final choice, `s1`, on the same days 0.62, the reference set-up −0.21); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.72 (the study's final choice, `s1`, on the same days 0.62, the reference set-up −0.21); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.36 (the study's final choice, `s1`, on the same days 0.25, the reference set-up −0.26); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.40 (the study's final choice, `s1`, on the same days 0.25, the reference set-up −0.26). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.03) | −$17 (−0.27 / 0.10; $59,365; −0.10) | −$2 (−0.26 / 0.31; $6,766; 0.05) | −$2 (−0.06 / 0.36; $25,834; −0.06) | −$0.3 (−0.08 / 0.44; $2,263; −0.00) |
| `s1` (0.85), delivered | $84 (0.67 / 1.33; $123,950; 1.09) | $8 (0.65 / 1.29; $11,013; 0.88) | $26 (0.35 / 0.68; $63,597; 0.39) | $5 (0.52 / 1.27; $5,795; 1.03) |
| `s1b` (0.65) | $61 (0.57 / 1.04; $56,825; 0.80) | $5 (0.46 / 1.06; $6,450; 0.62) | $13 (0.21 / 1.15; $61,210; 0.39) | $5 (0.60 / 1.15; $3,593; 0.79) |
| `s1h` (0.46) | $26 (0.32 / 1.31; $73,600; 0.73) | $1 (0.14 / 1.08; $7,434; 0.43) | −$4 (−0.08 / 0.61; $39,700; 0.17) | $1 (0.18 / 0.74; $2,507; 0.50) |

- Candidate `s1b`, what differs from the delivered settings: `CrossLookbackBars` 3 → 2, `EndTime` 123000 → 133000, `StartTime` 81500 → 91500 (on every market).
- Candidate `s1h`, what differs from the delivered settings: `CrossLookbackBars` 3 → 2, `FlattenAtWindowEnd` false → true, `LinRegres` 20 → 8, `StartTime` 81500 → 91500 (on every market).
