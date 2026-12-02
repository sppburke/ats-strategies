# Strategy 36: the author's open-source classes

Written 2026-12-01 20:34 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-36.md`](../../strategies/strategy-36.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy36`

*Version:* the author's release.

A VWMA cross above on the primary bars can trigger a long limit order, and a VWMA cross below on the secondary bars can trigger a short limit order. The ordering of two EMAs on the corresponding series determines whether each cross submits an entry or an exit.

- **Entry rule:** Calculate=Calculate.OnBarClose. On primary updates, when primary EMA(Close,365)[0] < EMA(Close,180)[0] and VWMA(Close,45) crosses above VWMA(Close,90) within one bar, submit EnterLongLimit. When secondary EMA(Closes[1],365)[0] > EMA(Closes[1],180)[0] and secondary VWMA(40) crosses below VWMA(90) within one bar, submit EnterShortLimit. Both orders use the previous completed primary close, Close[1], as the limit price and an empty signal name.
- **Exits:** On a primary update, secondary EMA(365)[0] < EMA(180)[0] and secondary VWMA(40) crossing below VWMA(90) within one bar submit ExitLong at market. Primary EMA(365)[0] > EMA(180)[0] and primary VWMA(45) crossing above VWMA(90) within one bar submit ExitShort at market. Both exit calls specify DefaultQuantity. The four order conditions run independently. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. It has no price stop or profit target.
- **Filters and limits:** BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and IsFillLimitOnTouch=false. The script returns on secondary updates and requires CurrentBars[0] and CurrentBars[1] each to be at least 1. Equality of the EMAs satisfies neither directional filter. There is no intraday entry window, weekday filter or P&L threshold.
- **Size:** Every entry and signal exit passes Convert.ToInt32(DefaultQuantity). There is no custom quantity setting or dynamic position sizing.
- **Documented set-up:** The October 2021 release specifies NQ, a 5-minute primary chart, a 15-minute secondary series and session-close exits disabled. The March 2022 sheet repeats the 5-minute no-close instruction. The July 2023 portfolio listed ES and YM at 35 minutes and HG at 59. The September 2023 sheet listed ES, MES and MNQ at 49 minutes, HG at 59, NQ at 48 and RTY at 57. The Q1 2024 sheet, published December 30, 2023, lists NQ 84, 49 and 55 minutes, each with VMA1period=45, VMA2period=180, EMA365=365 and EMA180=180. It specifies no time window or session-close override.
- **Needs:** The package contains NinjaTrader EMA and VWMA. The source adds Last bars for NQ 03-22 at a fixed 15-minute interval. Only the primary series submits orders. The strategy reads ordinary minute closes and volumes. The author specifies Standard fill resolution for strategies with multiple series.
- **Limits:** The release text describes the long exit as a cross above and the short exit as a cross below. The source implements CrossBelow for the long exit and CrossAbove for the short exit. The source description calls for disabling session-close exits on the 5-minute setup, while SetDefaults enables them. The release update describes a switch from 36-range bars to 3,600-tick bars. The March 2022 chart heading describes a one-tick secondary series without identifying a fill-resolution setting for Strategy 36. The downloaded class adds a 15-minute Last series. The four public panel settings have no effect because the indicators use numeric literals. The source selects High one-minute fills, although the two-series strategy requires Standard fills.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:26-38`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:42-69`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:71-88`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:92-126`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs:131-155`, `downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Indicators/@VWMA.cs:94-103`, `strategies/strategy-36.md:20-32`, `content/strategy-descriptions/2021-10-25-automated-trading-strategy-36/index.md:2-5`, `content/strategy-descriptions/2021-10-25-automated-trading-strategy-36/index.md:43-77`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:43-43`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:164-164`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:66-71`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:2-5`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:27-31`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:31-33`, `content/ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md:190-196`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `forwardtest/README.md:2-6`, `forwardtest/README.md:54-318`.

**Files.** [`Strategy36.cs`](../../downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Strategies/Strategy36.cs), [`@EMA.cs`](../../downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Indicators/@EMA.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-36-update__1tnivawn6H0hQG7Hg852F9bx3Ev7sBMN1/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

71 rows of the author's own result sheets and posts name this class (48 forward test, 23 backtest), in 15 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 55 minute | 2022-12-22 to 2023-12-22 | $24,570 | 2.15 | -$6,170 | 34 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 33; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 33 |
| backtest | NQ | 49 minute | 2022-12-22 to 2023-12-22 | $18,925 | 2.25 | -$8,250 | 33 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 32 |
| backtest | NQ | 84 minute | 2022-12-22 to 2023-12-22 | $13,775 | 2.66 | -$4,415 | 16 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 31 |
| backtest | NQ | 48 minute | 2022-09-08 to 2023-09-08 | $16,935 | 1.96 | -$7,475 | 29 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 49 minute | 2022-09-08 to 2023-09-08 | $15,500 | 1.99 | -$3,525 | 38 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | HG | 59 minute | 2022-09-08 to 2023-09-08 | $8,725 | 1.98 | -$2,375 | 29 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 49).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 1,481 | -$55,975 | -0.19 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 03-22`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 55-minute bars; `VMA1period=45`, `VMA2period=180`, `EMA365=365`, `EMA180=180`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PrimarySlowEmaPeriod=365`, `PrimaryFastEmaPeriod=180`, `PrimaryFastVwmaPeriod=45`, `PrimarySlowVwmaPeriod=90`, `SecondarySlowEmaPeriod=365`, `SecondaryFastEmaPeriod=180`, `SecondaryFastVwmaPeriod=40`, `SecondarySlowVwmaPeriod=90`, `PrimaryCrossLookback=1`, `SecondaryCrossLookback=1`, `EntryLimitBarsAgo=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Q1 session-close behavior is inferred from the native default. The original 5-minute setup explicitly disabled it. Multi-series Analyzer runs require Standard fills although the source assigns OrderFillResolution.High. The four original panel settings are unused by the strategy logic. Compare trade lists on NQ 12-26 with matching histories. On ES, MNQ and MES the replica still reads NQ 12-26, while the Optimized class reads the primary instrument. The March 2022 sheet heading mentions a one-tick secondary series, and the release update mentions a 3,600-tick series. The distributed class adds only a 15-minute series.
- **Comparison with the author's class:** 224 identical trades on NQ, 55-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.38 against -0.23 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.32 against -0.28). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy36Optimized.cs`](../optimized-originals/Strategy36Optimized.cs), labeled `Strategy36Optimized`; its defaults are the settings for NQ and MNQ on 84-minute bars. ES and MES: 84-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (167 trades), ES (199 trades).
- **First search:** 1 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 960 of the 960 parameter sets of the 5 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `PrimaryFastVwmaPeriod` 45 → 30, `PrimarySlowVwmaPeriod` 90 → 110, `SecondaryCrossLookback` 1 → 2, `SecondaryFastVwmaPeriod` 40 → 18, bar period (minutes) 55 → 84.
- **Changed from the reference set-up, ES and MES:** `PrimaryFastVwmaPeriod` 45 → 30, `PrimarySlowVwmaPeriod` 90 → 110, `SecondaryCrossLookback` 1 → 2, `SecondaryFastVwmaPeriod` 40 → 18, bar period (minutes) 55 → 84.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 195 | −$15 | −0.23 | −0.60 | 0.88 | $46,075 |
| Optimized (delivered) | NQ | 149 | $12 | 0.18 | −0.45 | 1.13 | $35,495 |
| Reference set-up | MNQ | 182 | −$2 | −0.30 | −0.33 | 0.83 | $4,854 |
| Optimized (delivered) | MNQ | 147 | $2 | 0.31 | 0.54 | 1.22 | $2,115 |
| Reference set-up | ES | 245 | −$10 | −0.25 | −0.16 | 0.87 | $46,708 |
| Optimized (delivered) | ES | 197 | $13 | 0.37 | 0.95 | 1.24 | $15,078 |
| Reference set-up | MES | 147 | $1 | 0.18 | −0.02 | 1.10 | $2,460 |
| Optimized (delivered) | MES | 117 | $2 | 0.37 | 0.49 | 1.23 | $1,310 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$15 → $12 (Sharpe −0.23 → 0.18, since 2024 −0.60 → −0.45); MNQ −$2 → $2 (Sharpe −0.30 → 0.31, since 2024 −0.33 → 0.54); ES −$10 → $13 (Sharpe −0.25 → 0.37, since 2024 −0.16 → 0.95); MES $1 → $2 (Sharpe 0.18 → 0.37, since 2024 −0.02 → 0.49).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $12 → $10; MNQ $2 → $2; ES $13 → $11; MES $2 → $1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 307%; MNQ 199%; ES 187%; MES 163%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $6,025, 2020 $15,325, 2021 −$1,535, 2022 $18,480, 2023 $11,210, 2024 −$14,840, 2025 −$11,205, 2026 $35; ES 2019 $2,545, 2020 −$5,428, 2021 −$4,996, 2022 $8,482, 2023 −$5,083, 2024 $11,796, 2025 −$2,990, 2026 $22,465.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $204,802, $12 a day); two thirds up to 1 ($204,802, $12 a day); most net result a day at 6 contracts ($686,021, $14 a day); participation limit: not met even by one contract (0.0% of the entries and 69.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $36,432, $3 a day); two thirds up to 2 ($36,432, $3 a day); most net result a day at 2 contracts ($36,432, $3 a day); participation limit: not met even by one contract (0.0% of the entries and 65.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $321,907, $34 a day); two thirds up to 5 ($495,642, $38 a day); most net result a day at 6 contracts ($573,017, $39 a day); participation limit: up to 2 contracts (0.0% of the entries and 1.5% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $14,074, $2 a day); two thirds up to 1 ($14,074, $2 a day); most net result a day at 57 contracts ($329,190, $28 a day); participation limit: not met even by one contract (0.0% of the entries and 11.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.5% late there; 90% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($29 a day, Sharpe 0.21), two thirds up to 5 ($56 a day, Sharpe 0.17); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.6% late there; 90% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 20 ($272 a day, Sharpe 0.39), two thirds up to 30 ($345 a day, Sharpe 0.34).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.38 against −0.23 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.32 and −0.28): on NQ 0.33 over the whole history and −0.55 for 2024-26 (reference set-up: −0.11 and −0.69), on ES 0.44 and 1.04 (−0.08 and −0.24), on MNQ 0.23 and 0.29 (−0.30 and −0.46), on MES 0.53 and 0.73 (0.11 and −0.11). **On NQ this candidate earned its result in the earlier years:** 2019 to 2022 net $38,295 together and 2023 to 2026 net −$14,800. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$671 together and 2023 to 2026 net $4,242. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.18 on NQ and 0.23 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.12 and 0.47 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.19. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.02. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.38. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.33 (the study's final choice, `s2`, on the same days 0.12, the reference set-up −0.17); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.18 (the study's final choice, `s2`, on the same days 0.12, the reference set-up −0.17); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.32 (the study's final choice, `s2`, on the same days 0.47, the reference set-up −0.26); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.23 (the study's final choice, `s2`, on the same days 0.47, the reference set-up −0.26). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.23) | −$15 (−0.23 / −0.60; $46,075; −0.40) | −$2 (−0.30 / −0.33; $4,854; −0.38) | −$10 (−0.25 / −0.16; $46,708; −0.16) | $1 (0.18 / −0.02; $2,460; 0.00) |
| `s1` (0.19) | −$31 (−0.56 / −0.61; $68,865; −0.50) | −$0.4 (−0.06 / 0.38; $5,206; 0.14) | −$1 (−0.03 / 1.03; $40,945; 0.57) | $0.4 (0.09 / 0.65; $1,983; 0.56) |
| `s1b` (0.02) | −$16 (−0.29 / −0.59; $36,835; −0.39) | $1 (0.11 / 0.27; $3,174; 0.23) | −$7 (−0.19 / 0.62; $38,463; 0.21) | −$1 (−0.32 / 0.16; $2,632; 0.01) |
| `s2` (0.38), delivered | $12 (0.18 / −0.45; $35,495; −0.11) | $2 (0.31 / 0.54; $2,115; 0.26) | $13 (0.37 / 0.95; $15,078; 0.74) | $2 (0.37 / 0.49; $1,310; 0.63) |

- Candidate `s1`, what differs from the delivered settings: `SecondaryFastVwmaPeriod` 18 → 24 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `PrimaryCrossLookback` 1 → 2, `PrimarySlowVwmaPeriod` 110 → 130, `SecondaryFastVwmaPeriod` 18 → 24 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 576 sets per market.

First-grid choice: PrimaryCrossLookback=1, PrimaryFastVwmaPeriod=30, PrimarySlowVwmaPeriod=110, SecondaryCrossLookback=2, SecondaryFastVwmaPeriod=24, SecondarySlowVwmaPeriod=90, BarMinutes=84 (NQ); PrimaryCrossLookback=1, PrimaryFastVwmaPeriod=30, PrimarySlowVwmaPeriod=110, SecondaryCrossLookback=2, SecondaryFastVwmaPeriod=24, SecondarySlowVwmaPeriod=90, BarMinutes=84 (ES).
Bars: [5, 55, 84] -> [55, 84, 105, 126] (upper edge, beyond it).

- PrimaryCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- PrimaryFastVwmaPeriod: NQ [14, 22, 30], ES [14, 22, 30] (lower edge, beyond it)
- PrimarySlowVwmaPeriod: NQ [100, 110, 120], ES [100, 110, 120] (refined: half-gaps)
- SecondaryCrossLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- SecondaryFastVwmaPeriod: NQ [12, 18, 24], ES [12, 18, 24] (lower edge, beyond it)
- SecondarySlowVwmaPeriod: NQ [90, 112, 134], ES [90, 112, 134] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b10](../optimized-originals/reviews/b10.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 3, 9; corrected or answered since: 2, 3, 9. The reviewer on the weight of the evidence (figures as they were on that day): Of 576 sets, 501 qualified. Neighborhood −0.07, walk-forward −0.08/−0.51, overfitting 165/252. Only one NQ year made money. The model priced 138 of 167 NQ trades, canceling 27 passive entries and excluding two for missing history. Gross fell from −$27,820 raw to −$59,690 priced, before explicit costs. Doubling those costs leaves −$32/−$3. MES’s best 5% supplied 662% of its small net profit.
