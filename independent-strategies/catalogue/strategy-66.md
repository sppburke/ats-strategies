# Strategy 66: the author's open-source classes

Written 2026-12-02 10:10 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-66.md`](../../strategies/strategy-66.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy66a`

*Version:* the author's release.

Strategy 66a uses a high R-squared reading on closing prices to qualify a crossing in the double stochastic of the MACD line. On a qualifying bar close it buys an upward crossing of the upper threshold and sells short a downward crossing of the lower threshold.

- **Entry rule:** With Calculate=Calculate.OnBarClose, test RSquared(Close, 9)[0] > Rsquaredtop on the primary series. First, CrossBelow of DoubleStochasticsinput(MACD(Close, 12, 26, 9).Default, 9) through DSbottom with a one-bar lookback submits a short market entry. A separate test of the same R-squared condition and CrossAbove of that oscillator through DStop with a one-bar lookback submits a long market entry. Equality to Rsquaredtop does not pass the filter.
- **Exits:** An eligible opposite market entry reverses the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform's session-close exit. The class defines no explicit exit order, price stop or profit target.
- **Filters and limits:** The source sets DStop=90, DSbottom=10 and Rsquaredtop=0.9. BarsRequiredToTrade=20, and the bar handler also returns when BarsInProgress differs from 0 or CurrentBars[0] is less than 1. There is no clock or weekday filter.
- **Size:** Both market entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit entries in each direction. The class has no sizing parameter of its own.
- **Documented set-up:** For April 1, 2022 through April 1, 2023 the May 2023 revised portfolio sheet gives 97, 3 and 0.97 for DStop, DSbottom and Rsquaredtop, respectively. For 66a it lists NQ at 20, 22, 23, 24, 25, 26, 28, 30, 32, 33, 34, 38, 41, 47, 49, 50 and 53 minutes and ES at 21, 22, 26, 29, 35, 41, 43, 47, 51, 54 and 60 minutes. HG, MHG, MNQ, RTY and SI also have rows. The author gives 9 as both the R-squared period and the double-stochastic period. The sheet does not specify an intraday window. The release post's Strategy 66 Analyzer example uses last-trade prices, optimizes minute periods from 1 to 60 in steps of one, uses instrument trading hours and Standard fills, and enables exit on session close.
- **Needs:** Built-in RSquared and MACD use Close. The bundled DoubleStochasticsinput takes MACD1.Default, normalizes its input twice over the requested period and smooths each stage with a three-bar EMA. The strategy uses only its primary series and requires no intrabar tick series.
- **Limits:** The release post describes a generic buy above 3 and sell below 97. With the revised sheet applied to Strategy66a, the source tests the long crossing above 97 and the short crossing below 3. The sheet's first parameter is the bar duration in minutes.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-66.md:7-16`, `strategies/strategy-66.md:40-50`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:81-89`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:99-107`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:125-139`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:161-173`, `data/ocr/2232ee82a3c26f00bcfc40112f6b2dfd28a3da86d4bd5fbdd97f55e33753b75a.txt:3-31`, `data/ocr/d03863d0184da54c8e846fdda3327f755d3a695dee4a17a166df587ef3b438b1.txt:26-43`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:1-2`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:32-72`, `downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs:26-76`, `downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs:79-101`, `downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs:103-124`, `downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Indicators/DoubleStochasticsinput.cs:58-94`, `forwardtest/README.md:6-11`, `forwardtest/book.csv:1-257`.

**Files.** [`Strategy66a.cs`](../../downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

90 rows of the author's own result sheets and posts name this class (90 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | NQ | 22 Minute | 2022-04-01 to 2023-04-01 | $10,085 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 35 |
| optimization | NQ | 34 Minute | 2022-04-01 to 2023-04-01 | $8,205 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 47 |
| optimization | NQ | 20 Minute | 2022-04-01 to 2023-04-01 | $8,115 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 33 |
| optimization | ES | 22 Minute | 2022-04-01 to 2023-04-01 | $7,688 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 35 |
| optimization | NQ | 25 Minute | 2022-04-01 to 2023-04-01 | $6,155 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 38 |
| optimization | SI | 29 Minute | 2022-04-01 to 2023-04-01 | $5,825 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 42 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 90).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| HG | Minute 24 | 2019-01-01 to 2026-11-13 | 337 | $77,715 | 0.84 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 24-minute bars; `DStop=97`, `DSbottom=3`, `Rsquaredtop=0.97`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RSquaredPeriod=9`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticsPeriod=9`, `CrossLookback=1`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput.
- **Comparison with the author's class:** 28 identical trades on NQ, 24-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.07 against 0.53 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.16 against 0.50). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy66aOptimized.cs`](../optimized-originals/Strategy66aOptimized.cs), labeled `Strategy66aOptimized`; its defaults are the settings for NQ and MNQ on 40-minute bars. ES and MES: 40-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (459 trades), ES (493 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DSbottom` 3 → 2, `DoubleStochasticsPeriod` 9 → 5, `MacdFastPeriod` 12 → 17, `MacdSlowPeriod` 26 → 34, `RSquaredPeriod` 9 → 13, `Rsquaredtop` 0.97 → 0.76, bar period (minutes) 24 → 40.
- **Changed from the reference set-up, ES and MES:** `DSbottom` 3 → 2, `DoubleStochasticsPeriod` 9 → 5, `MacdFastPeriod` 12 → 17, `MacdSlowPeriod` 26 → 34, `RSquaredPeriod` 9 → 13, `Rsquaredtop` 0.97 → 0.76, bar period (minutes) 24 → 40.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 28 | $14 | 0.47 | 0.82 | 2.20 | $10,020 |
| Optimized (delivered) | NQ | 456 | $92 | 0.92 | 1.39 | 1.45 | $31,493 |
| Reference set-up | MNQ | 27 | $2 | 0.56 | 0.73 | 2.46 | $906 |
| Optimized (delivered) | MNQ | 443 | $8 | 0.76 | 1.17 | 1.35 | $3,798 |
| Reference set-up | ES | 26 | $6 | 0.30 | 0.40 | 1.86 | $3,898 |
| Optimized (delivered) | ES | 489 | $51 | 0.86 | 1.46 | 1.43 | $26,445 |
| Reference set-up | MES | 15 | $1 | 0.49 | 0.39 | 2.93 | $262 |
| Optimized (delivered) | MES | 312 | $5 | 0.78 | 1.34 | 1.37 | $2,319 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $14 → $92 (Sharpe 0.47 → 0.92, since 2024 0.82 → 1.39); MNQ $2 → $8 (Sharpe 0.56 → 0.76, since 2024 0.73 → 1.17); ES $6 → $51 (Sharpe 0.30 → 0.86, since 2024 0.40 → 1.46); MES $1 → $5 (Sharpe 0.49 → 0.78, since 2024 0.39 → 1.34).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $92 → $85; MNQ $8 → $7; ES $51 → $44; MES $5 → $4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 109%; MNQ 133%; ES 116%; MES 132%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $5,925, 2020 −$4,245, 2021 $1,535, 2022 $51,617, 2023 −$5,157, 2024 $52,590, 2025 $49,325, 2026 $36,452; ES 2019 $7,696, 2020 −$13,388, 2021 $20,693, 2022 $5,361, 2023 −$1,574, 2024 $17,459, 2025 $38,049, 2026 $29,878.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 38: 0.84, 39: 1.26, **40: 1.12**, 41: 0.76, 42: 0.36 (mean 0.87; the five side by side 1.06, mean correlation of their daily results 0.57; 3% of their entries and 84% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 38: 0.61, 39: 0.65, **40: 1.21**, 41: 0.26, 42: 0.65 (mean 0.67; the five side by side 0.84, mean correlation of their daily results 0.55; 3% of their entries and 84% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $2,234,926, $583 a day); two thirds up to 43 ($13,721,036, $2,656 a day); most net result a day at 140 contracts ($44,716,071, $4,578 a day); participation limit: not met even by one contract (52.9% of the entries and 70.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $199,493, $43 a day); two thirds up to 35 ($1,165,811, $186 a day); most net result a day at 113 contracts ($3,780,318, $319 a day); participation limit: not met even by one contract (40.2% of the entries and 63.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 12 contracts (capital about $2,264,674, $553 a day); two thirds up to 87 ($16,374,604, $2,962 a day); the net result a day still grows at 150 contracts, the largest size searched ($28,201,747, $4,205 a day); participation limit: not met even by one contract (25.2% of the entries and 1.2% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $152,919, $34 a day); two thirds up to 44 ($959,341, $157 a day); most net result a day at 144 contracts ($3,134,019, $272 a day); participation limit: not met even by one contract (34.6% of the entries and 11.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.2% late there; 85% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($508 a day, Sharpe 0.90), two thirds up to 6 ($508 a day, Sharpe 0.90); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.5% late there; 81% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 12 ($547 a day, Sharpe 0.78), two thirds up to 50 ($1,648 a day, Sharpe 0.66).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.07 against 0.53 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.16 and 0.50): on NQ 0.80 over the whole history and 1.44 for 2024-26 (reference set-up: 0.39 and 0.74), on ES 0.99 and 1.42 (0.32 and 0.56), on MNQ 0.58 and 1.28 (0.52 and 0.69), on MES 0.74 and 1.27 (0.50 and 0.48). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$948 together and 2024 to 2026 net $7,759. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.08 on NQ and −0.14 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.93 and 1.21 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.60. In 60% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DSbottom` 2 (the smallest value tested).
- Candidate `s1` scored 0.59. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.76. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 1.07. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.22 (the study's final choice, `s2`, on the same days 0.93, the reference set-up 0.50); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.08 (the study's final choice, `s2`, on the same days 0.93, the reference set-up 0.50); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.13 (the study's final choice, `s2`, on the same days 1.21, the reference set-up 0.43); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.14 (the study's final choice, `s2`, on the same days 1.21, the reference set-up 0.43). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**
- The author's revised sheet has 24 minutes for NQ and no ES figure there; none of its eleven ES intervals is 24, so the ES reference is a transfer. 239 of the 3,888 first-grid sets make no trade on one of the minis; without them the choice is the same and the overfitting figure 156 of 252 instead of 154 (independent review b22).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.53) | $14 (0.47 / 0.82; $10,020; 0.57) | $2 (0.56 / 0.73; $906; 0.61) | $6 (0.30 / 0.40; $3,898; 0.44) | $1 (0.49 / 0.39; $262; 0.49) |
| `s1` (0.59) | $48 (0.73 / 0.82; $26,235; 0.76) | $5 (0.73 / 0.88; $2,620; 0.74) | $13 (0.44 / 0.77; $11,471; 0.51) | $1 (0.25 / 0.61; $1,295; 0.35) |
| `s1b` (0.76) | $125 (0.58 / 1.29; $161,292; 1.09) | $10 (0.46 / 1.12; $18,081; 0.93) | $52 (0.44 / 0.59; $35,869; 0.68) | $1 (0.06 / 0.17; $5,020; 0.34) |
| `s2` (1.07), delivered | $92 (0.92 / 1.39; $31,493; 1.12) | $8 (0.76 / 1.17; $3,798; 0.93) | $51 (0.86 / 1.46; $26,445; 1.21) | $5 (0.78 / 1.34; $2,319; 1.00) |

- Candidate `s1`, what differs from the delivered settings: `DSbottom` 2 → 3, `Rsquaredtop` 0.76 → 0.83 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `DSbottom` 2 → 10, `DStop` 97 → 90, `MacdFastPeriod` 17 → 12, `RSquaredPeriod` 13 → 5, `Rsquaredtop` 0.76 → 0.83, bar period (minutes) 40 → 24 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; the other settings keep the chosen value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 3888 sets per market.

First-grid choice: DSbottom=3.0, DStop=97.0, DoubleStochasticsPeriod=5.0, MacdFastPeriod=17.0, MacdSlowPeriod=34.0, RSquaredPeriod=13.0, Rsquaredtop=0.83, BarMinutes=40.0 (NQ); DSbottom=3.0, DStop=97.0, DoubleStochasticsPeriod=5.0, MacdFastPeriod=17.0, MacdSlowPeriod=34.0, RSquaredPeriod=13.0, Rsquaredtop=0.83, BarMinutes=40.0 (ES).
Bars: [16, 24, 32, 40] -> [32, 40, 50, 60] (upper edge, beyond it).

- DSbottom: NQ [2, 3], ES [2, 3] (lower edge, beyond it (a level between 0 and 100) (values dropped: grid cap))
- DStop: NQ [97, 98], ES [97, 98] (upper edge, beyond it (a level between 0 and 100) (values dropped: grid cap))
- DoubleStochasticsPeriod: NQ [4, 5], ES [4, 5] (lower edge, beyond it (values dropped: grid cap))
- MacdFastPeriod: NQ [17, 21], ES [17, 21] (upper edge, beyond it (values dropped: grid cap))
- MacdSlowPeriod: NQ [34, 42, 50], ES [34, 42, 50] (upper edge, beyond it)
- RSquaredPeriod: NQ [13, 16, 19], ES [13, 16, 19] (upper edge, beyond it)
- Rsquaredtop: NQ [0.69, 0.76, 0.83], ES [0.69, 0.76, 0.83] (lower edge, beyond it (a level between 0 and 1))

Sets per market per bar period: 432; per market: 1728.

</details>

- **Independent review** ([b22](../optimized-originals/reviews/b22.md), 2026-12-01 10:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 5, 7, 12; corrected or answered since: 3, 5, 7, 12. The reviewer on the weight of the evidence (figures as they were on that day): Of 1,728 second-grid settings, 1,112 met selection eligibility. The winning neighborhood scored 0.731, with 151/252 unfavorable splits and annual selection −0.08/−0.14. Six years paid on each mini, concentration was 109/116%, and doubled costs left $85/$44. The positive fixed-setting result has weak support from annual reselection.


### `Strategy66b`

*Version:* the author's release.

Strategy 66b uses R-squared to qualify entries when the double stochastic of MACD crosses out of an extreme. The same crossing can exit an opposing position even when R-squared falls short of the entry threshold.

- **Entry rule:** On each primary bar close, the strategy reads the current nine-bar R-squared of Close. If it is strictly above Rsquaredtop, a one-bar CrossAbove of the nine-bar double stochastic of MACD(12, 26, 9).Default over DSbottom submits a long market entry. With the same R-squared test, a one-bar CrossBelow of that oscillator under DStop submits a short market entry. The source assigns DStop=90, DSbottom=10 and Rsquaredtop=0.9.
- **Exits:** After the two entry checks, a crossing above DSbottom submits a short market exit and a crossing below DStop submits a long market exit, each with the same one-bar lookback. Both exit conditions run independently of the R-squared test. The platform handles session-close exits with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The source submits no price stop or profit target.
- **Filters and limits:** The handler returns for every secondary update and while the primary current bar index is below 1. Native settings include BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class defines no intraday clock or day-of-week filter.
- **Size:** All four market order methods pass DefaultQuantity converted to an integer and use empty signal names. The published Strategy Analyzer example selects Strategy order quantity.
- **Documented set-up:** The May 2023 revised portfolio sheet gives NQ 06-23 at 60 minutes and ES 06-23 at 37, 41, 50 and 60 minutes for April 1, 2022 through April 1, 2023. Every 66b row uses DStop=97, DSbottom=3 and Rsquaredtop=0.97. The sheet also lists HG, MHG, MNQ, RTY and SI. The release specifies nine bars for both R-squared and the double stochastic. The Strategy 66 family Analyzer example uses Last prices, instrument trading hours, Standard fill resolution and session-close exits. The 66b sheet gives no separate intraday window.
- **Needs:** The class uses native RSquared and MACD on the primary Close. The supplied DoubleStochasticsinput reads the main MACD line and uses MIN, MAX and EMA. The archive adds NQ 06-23 Last-volume series of 1000 and 5000 contracts. Building these bars requires historical trade ticks, although the strategy ignores their bar updates and reads neither series in its order conditions.
- **Limits:** The first number in the sheet is the primary bar duration in minutes. The nine-bar indicator periods are separate. The strategy reads the MACD Default plot, whose value uses the fast and slow averages. The smoothing period affects the Avg and Diff plots.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-66.md:7-16`, `strategies/strategy-66.md:51-59`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:37-41`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:81-89`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:99-107`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:141-145`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:159-173`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:1-2`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:73-91`, `data/ocr/2232ee82a3c26f00bcfc40112f6b2dfd28a3da86d4bd5fbdd97f55e33753b75a.txt:18-35`, `data/ocr/d03863d0184da54c8e846fdda3327f755d3a695dee4a17a166df587ef3b438b1.txt:26-47`, `forwardtest/README.md:6-11`, `forwardtest/book.csv:1-257`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs:26-60`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs:62-77`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs:81-113`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs:117-135`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/DoubleStochasticsinput.cs:58-68`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/DoubleStochasticsinput.cs:72-95`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MACD.cs:61-68`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MACD.cs:89-101`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MACD.cs:104-117`.

**Files.** [`Strategy66b.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs), [`@EMA.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@EMA.cs), [`@MACD.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MACD.cs), [`@MAX.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MIN.cs), [`@RSquared.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@RSquared.cs), [`@SUM.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@SUM.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

30 rows of the author's own result sheets and posts name this class (30 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | HG | 33 Minute | 2022-04-01 to 2023-04-01 | $6,600 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 79 |
| optimization | SI | 40 Minute | 2022-04-01 to 2023-04-01 | $3,750 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 83 |
| optimization | HG | 30 Minute | 2022-04-01 to 2023-04-01 | $3,400 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 77 |
| optimization | SI | 23 Minute | 2022-04-01 to 2023-04-01 | $2,775 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 73 |
| optimization | HG | 45 Minute | 2022-04-01 to 2023-04-01 | $2,488 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 87 |
| optimization | NQ | 60 Minute | 2022-04-01 to 2023-04-01 | $2,485 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 90 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 30).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| HG | Minute 24 | 2019-01-01 to 2026-11-13 | 34 | -$4,032 | -0.37 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 60-minute bars; `DStop=97`, `DSbottom=3`, `Rsquaredtop=0.97`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RSquaredPeriod=9`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticsPeriod=9`, `CrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Uses the author's indicator DoubleStochasticsinput. Needs tick data: reconstructing the 1000- and 5000-contract Last-volume series requires historical trades even though the signal reads only the primary bar series.
- **Price series left out:** the author's class also loads `AddDataSeries(Data.BarsPeriodType.Volume, 1000)`, `AddDataSeries(Data.BarsPeriodType.Volume, 5000)`, which its rules never read. The delivered copy does not load it (the trade lists of the two were compared and agree), so a remark above that the class needs tick or range data concerns the author's file.
- **Comparison with the author's class:** at the settings of the first line above 1 identical trade on NQ, which shows little; at looser settings, chosen for this comparison alone, 998 identical trades, with NinjaTrader's Standard fills. It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.76 against 0.23 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.86 against 0.23). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy66bOptimized.cs`](../optimized-originals/Strategy66bOptimized.cs), labeled `Strategy66bOptimized`; its defaults are the settings for NQ and MNQ on 60-minute bars. ES and MES: 60-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2483 trades), ES (2474 trades).
- **First search:** 6 of its 8 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 972 of the 972 parameter sets of the 2 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `DSbottom` 3 → 24, `DStop` 97 → 94, `DoubleStochasticsPeriod` 9 → 18, `RSquaredPeriod` 9 → 2, `Rsquaredtop` 0.97 → 0.865.
- **Changed from the reference set-up, ES and MES:** `DSbottom` 3 → 24, `DStop` 97 → 94, `DoubleStochasticsPeriod` 9 → 18, `RSquaredPeriod` 9 → 2, `Rsquaredtop` 0.97 → 0.865.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1 | $0.4 | 0.35 | 0.58 | n/a | $0 |
| Optimized (delivered) | NQ | 2,460 | $182 | 0.73 | 1.57 | 1.16 | $80,087 |
| Reference set-up | MNQ | 1 | $0.04 | 0.36 | 0.58 | n/a | $0 |
| Optimized (delivered) | MNQ | 2,363 | $19 | 0.75 | 1.61 | 1.16 | $8,203 |
| Reference set-up | ES | 0: ran without a single trade | $0 | 0.00 | 0.00 | n/a | $0 |
| Optimized (delivered) | ES | 2,446 | $46 | 0.34 | 0.83 | 1.07 | $71,811 |
| Reference set-up | MES | 0: ran without a single trade | $0 | 0.00 | 0.00 | n/a | $0 |
| Optimized (delivered) | MES | 1,545 | $1 | 0.06 | 0.58 | 1.01 | $8,502 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $0.4 → $182 (Sharpe 0.35 → 0.73, since 2024 0.58 → 1.57); MNQ $0.04 → $19 (Sharpe 0.36 → 0.75, since 2024 0.58 → 1.61).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $182 → $142; MNQ $19 → $14; ES $46 → $11; MES $1 → −$5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 318%; MNQ 310%; ES 648%; MES 3882%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$10,227, 2020 −$40,452, 2021 $30,694, 2022 $37,126, 2023 −$24,892, 2024 $69,028, 2025 $114,289, 2026 $194,962; ES 2019 $4,426, 2020 $1,272, 2021 $32,603, 2022 −$17,604, 2023 −$24,787, 2024 $34,523, 2025 $26,908, 2026 $36,684.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 56: 0.49, 58: 0.82, **60: 1.04**, 62: 0.96, 64: 1.08 (mean 0.88; the five side by side 0.94, mean correlation of their daily results 0.81; 5% of their entries and 76% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 56: 0.44, 58: 0.26, **60: 0.68**, 62: 0.55, 64: 0.56 (mean 0.50; the five side by side 0.55, mean correlation of their daily results 0.78; 5% of their entries and 76% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,586,029, $337 a day); two thirds up to 7 ($5,558,033, $890 a day); most net result a day at 19 contracts ($15,114,156, $1,331 a day); participation limit: not met even by one contract (42.9% of the entries and 59.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $162,247, $36 a day); two thirds up to 9 ($731,252, $118 a day); most net result a day at 25 contracts ($2,035,487, $180 a day); participation limit: not met even by one contract (27.5% of the entries and 53.3% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $425,989, $46 a day); two thirds up to 5 ($2,132,009, $159 a day); most net result a day at 11 contracts ($4,694,505, $211 a day); participation limit: not met even by one contract (11.4% of the entries and 1.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $47,634, $1 a day); two thirds up to 1 ($47,634, $1 a day); most net result a day at 1 contract ($47,634, $1 a day); participation limit: not met even by one contract (19.7% of the entries and 10.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.2% late there; 91% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($1,030 a day, Sharpe 0.72), two thirds up to 6 ($1,030 a day, Sharpe 0.72); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.0% late there; 87% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 5 ($196 a day, Sharpe 0.30), two thirds up to 15 ($462 a day, Sharpe 0.23).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.76 against 0.23 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.86 and 0.23): on NQ 0.56 over the whole history and 1.52 for 2024-26 (reference set-up: 0.35 and 0.58), on ES 0.51 and 0.85 (0.00 and 0.00), on MNQ 0.57 and 1.58 (0.36 and 0.58), on MES −0.03 and 0.53 (0.00 and 0.00). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$5,725 together and 2024 to 2026 net $6,841. **The reference set-up stops trading in the back-test; the delivered version does not:** the reference set-up enters its last trade on NQ on 2025-10-27 and has no trade on ES; the delivered version enters its last trade on NQ on 2026-11-13 and on ES on 2026-11-13 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.15 on NQ and −0.17 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.86 and 0.48 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.86. In 86% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DoubleStochasticsPeriod` 18 (the largest value tested); `RSquaredPeriod` 2 (the smallest value tested).
- Candidate `s1` scored 0.63. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.62. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.76. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.20 (the study's final choice, `s2`, on the same days 0.86, the reference set-up 0.41); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.15 (the study's final choice, `s2`, on the same days 0.86, the reference set-up 0.41); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.34 (the study's final choice, `s2`, on the same days 0.48, the reference set-up 0.00); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.17 (the study's final choice, `s2`, on the same days 0.48, the reference set-up 0.00). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.23) | $0.4 (0.35 / 0.58; $0; 0.47) | $0.04 (0.36 / 0.58; $0; 0.47) | no trade | no trade |
| `s1` (0.63) | $46 (0.79 / 1.07; $28,730; 0.75) | $5 (0.78 / 1.08; $2,941; 0.70) | $13 (0.36 / 0.67; $20,435; 0.48) | **$1 (0.30 / 0.96; $1,859; 0.60)** |
| `s1b` (0.62) | $34 (0.45 / 1.33; $61,435; 0.63) | $5 (0.59 / 1.52; $5,550; 0.80) | $10 (0.23 / 0.78; $31,508; 0.56) | $1 (0.11 / 0.90; $3,127; 0.50) |
| `s2` (0.76), delivered | $182 (0.73 / 1.57; $80,087; 1.04) | $19 (0.75 / 1.61; $8,203; 1.07) | $46 (0.34 / 0.83; $71,811; 0.68) | $1 (0.06 / 0.58; $8,502; 0.25) |

- Candidate `s1`, what differs from the delivered settings: `DSbottom` 24 → 17, `DStop` 94 → 90, `DoubleStochasticsPeriod` 18 → 12, `RSquaredPeriod` 2 → 6, `Rsquaredtop` 0.865 → 0.9 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `DSbottom` 24 → 17, `DStop` 94 → 97, `DoubleStochasticsPeriod` 18 → 12, `RSquaredPeriod` 2 → 6, `Rsquaredtop` 0.865 → 0.83 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: CrossLookback=1.0, DSbottom=17.0, DStop=90.0, DoubleStochasticsPeriod=12.0, RSquaredPeriod=6.0, Rsquaredtop=0.9, BarMinutes=60.0 (NQ); CrossLookback=1.0, DSbottom=17.0, DStop=90.0, DoubleStochasticsPeriod=12.0, RSquaredPeriod=6.0, Rsquaredtop=0.9, BarMinutes=60.0 (ES).
Bars: [37, 41, 50, 60] -> [50, 60, 75, 90] (upper edge, beyond it).

- CrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- DSbottom: NQ [17, 24, 31], ES [17, 24, 31] (upper edge, beyond it (a level between 0 and 100))
- DStop: NQ [86, 90, 94], ES [86, 90, 94] (refined: half-gaps)
- DoubleStochasticsPeriod: NQ [12, 15, 18], ES [12, 15, 18] (upper edge, beyond it)
- RSquaredPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- Rsquaredtop: NQ [0.865, 0.9, 0.935], ES [0.865, 0.9, 0.935] (refined: half-gaps)

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b09](../optimized-originals/reviews/b09.md), 2026-12-01 01:39; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 5, 9, 12, 13, 14; corrected or answered since: 3, 5, 9, 13. The reviewer on the weight of the evidence (figures as they were on that day): Of 1,944 sets, 311 made zero trades on at least one mini. Keeping only sets that traded on both leaves the 0.45 neighborhood winner and walk-forward 0.17/−0.42 unchanged, but overfitting falls from **139/252 (55%) to 124/252 (49%)**, crossing the weak-evidence threshold. The best 5% supplied 91%/212%. Doubled costs left $43/$11 with 7/4 positive years at ordinary costs.


### `Strategy66`

*Version:* the author's release.

Strategy66 uses R-squared on NQ volume bars to identify a strong directional move. The double stochastic of MACD on the primary bars determines which direction to enter when it crosses back from an extreme.

- **Entry rule:** Calculate.OnBarClose processes the primary bar. RSquared(Closes[1], 9)[0] must be strictly greater than Rsquaredtop for each entry. First, CrossBelow of DoubleStochasticsinput(MACD(Close, 12, 26, 9).Default, 9) through DStop over one primary bar submits EnterShort. A separate CrossAbove test of the same indicator through DSbottom over one primary bar submits EnterLong. Both calls submit market orders with an empty signal name.
- **Exits:** A managed opposite-side entry reverses an open position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform session-close exit. The unlettered class has no separate exit order, stop or profit target.
- **Filters and limits:** BarsInProgress must equal 0, CurrentBars[0] must be at least 1 and CurrentBars[1] at least 0. BarsRequiredToTrade=20. The source defaults are DStop=90, DSbottom=10 and Rsquaredtop=0.9. Both directional tests run without a clock or weekday restriction.
- **Size:** Both market orders pass Convert.ToInt32(DefaultQuantity). EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit entries on the same side. The release describes one NQ contract.
- **Documented set-up:** The May 2023 post covers April 1, 2022 through April 1, 2023. For the published runs, the revised table sets DStop to 97, DSbottom to 3 and Rsquaredtop to 0.97. Its first Period is the primary bar interval in minutes. The separate R-squared and double stochastic indicator periods are both 9. The unlettered NQ rows list 34, 49, 50, 51, 53, 55 and 60 minutes. The ES rows list 26, 28, 37, 41, 44, 53 and 60. The table also covers HG, MHG, MNQ, RTY and SI. The published Analyzer setup searches Last-price minute bars from 1 to 60 using instrument trading hours with Break at EOD on. Tick Replay and commissions are off. It uses Standard fills, zero slippage, exit on session close and Strategy order quantity. The source specifies no additional trading window.
- **Needs:** The platform supplies RSquared and MACD. The supplied DoubleStochasticsinput indicator takes the MACD line as input. The archive adds NQ 06-23 Last in 1,000-volume bars for R-squared, requiring NQ trade tick history to form those bars. All orders go to the primary instrument.
- **Limits:** On an ES primary, R-squared measures NQ while MACD uses ES. A complete minute-bar series for the primary does not provide the NQ volume bars. The author distinguishes 66a, which uses the default series, and 66b, which adds explicit exit commands.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-66.md:7-16`, `strategies/strategy-66.md:32-41`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:2-5`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:83-89`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:97-109`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:123-143`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:161-175`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:181-185`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:195-201`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:1-31`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs:35-61`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs:63-78`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs:81-104`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs:106-124`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Indicators/DoubleStochasticsinput.cs:58-68`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Indicators/DoubleStochasticsinput.cs:72-95`.

**Files.** [`Strategy66.cs`](../../downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

57 rows of the author's own result sheets and posts name this class (57 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | NQ | 53 Minute | 2022-04-01 to 2023-04-01 | $11,465 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 25 |
| optimization | ES | 26 Minute | 2022-04-01 to 2023-04-01 | $10,800 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 7 |
| optimization | NQ | 49 Minute | 2022-04-01 to 2023-04-01 | $7,600 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 22 |
| optimization | ES | 53 Minute | 2022-04-01 to 2023-04-01 | $7,362 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 25 |
| optimization | SI | 17 Minute | 2022-04-01 to 2023-04-01 | $7,200 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 3 |
| optimization | RTY | 53 Minute | 2022-04-01 to 2023-04-01 | $6,595 |  |  |  | `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/Strategy 66 Parameters_revised.xlsx`, sheet "Sheet1", row 25 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 57).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| HG | Minute 24 | 2019-01-01 to 2026-11-13 | 70 | -$13,638 | -0.32 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 53-minute bars; `DStop=97`, `DSbottom=3`, `Rsquaredtop=0.97`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RSquaredPeriod=9`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticsPeriod=9`, `ShortCrossLookback=1`, `LongCrossLookback=1`.
- **To know before running it:** Adds another instrument: NQ (the chart's contract month in the delivered class; 12-26 in the study's copy). Uses the author's indicator DoubleStochasticsinput. Needs tick data: the fixed NQ 1,000-volume Last series is built from NQ trade ticks, including on ES, MNQ and MES runs.
- **Comparison with the author's class:** at the settings of the first line above 1 identical trade on NQ, which shows little; at looser settings, chosen for this comparison alone, 266 identical trades, with NinjaTrader's Standard fills. It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 1.21 against 0.09 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.25 against 0.10). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-12-01 or later:** the delivered version makes 133 on NQ and 124 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy66Optimized.cs`](../optimized-originals/Strategy66Optimized.cs), labeled `Strategy66Optimized`; its defaults are the settings for NQ and MNQ on 24-minute bars. ES and MES: 24-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (133 trades), ES (124 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 9 → 6, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 26 → 34, `Rsquaredtop` 0.97 → 0.83, bar period (minutes) 53 → 24.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 9 → 6, `MacdFastPeriod` 12 → 16, `MacdSlowPeriod` 26 → 34, `Rsquaredtop` 0.97 → 0.83, bar period (minutes) 53 → 24.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1 | $2 | 0.35 | 0.58 | n/a | $0 |
| Optimized (delivered) | NQ | 133 | $96 | 0.93 | 1.55 | 2.25 | $29,429 |
| Reference set-up | MNQ | 1 | $0.2 | 0.36 | 0.58 | n/a | $0 |
| Optimized (delivered) | MNQ | 132 | $10 | 0.90 | 1.45 | 2.12 | $2,810 |
| Reference set-up | ES | 2 | −$0.2 | −0.19 | −0.32 | 0.41 | $568 |
| Optimized (delivered) | ES | 124 | $49 | 1.09 | 1.82 | 2.85 | $8,634 |
| Reference set-up | MES | 2 | −$0.03 | −0.26 | −0.34 | 0.38 | $57 |
| Optimized (delivered) | MES | 122 | $7 | 1.25 | 1.65 | 2.52 | $882 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $2 → $96 (Sharpe 0.35 → 0.93, since 2024 0.58 → 1.55); MNQ $0.2 → $10 (Sharpe 0.36 → 0.90, since 2024 0.58 → 1.45); ES −$0.2 → $49 (Sharpe −0.19 → 1.09, since 2024 −0.32 → 1.82); MES −$0.03 → $7 (Sharpe −0.26 → 1.25, since 2024 −0.34 → 1.65).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $96 → $94; MNQ $10 → $9; ES $49 → $48; MES $7 → $7.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 61%; MNQ 64%; ES 61%; MES 67%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $13,450, 2026 $182,646; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $6,397, 2026 $94,267.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 22: −0.22, 23: −0.06, **24: 1.14**, 25: 0.56, 26: 0.23 (mean 0.33; the five side by side 0.44, mean correlation of their daily results 0.50; 9% of their entries and 72% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 22: −0.61, 23: −0.10, **24: 1.36**, 25: 0.22, 26: 0.76 (mean 0.33; the five side by side 0.54, mean correlation of their daily results 0.34; 6% of their entries and 70% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 22 contracts (capital about $7,152,802, $1,896 a day); two thirds up to 150 or more (the largest size searched) ($48,263,830, $9,811 a day); the net result a day still grows at 150 contracts, the largest size searched ($48,263,830, $9,811 a day); participation limit: not met even by one contract (48.9% of the entries and 23.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 46 contracts (capital about $1,545,219, $392 a day); two thirds up to 150 or more (the largest size searched) ($5,013,838, $1,137 a day); the net result a day still grows at 150 contracts, the largest size searched ($5,013,838, $1,137 a day); participation limit: up to 1 contract (1.5% of the entries and 1.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 60 contracts (capital about $8,547,523, $2,649 a day); two thirds up to 150 or more (the largest size searched) ($21,261,063, $6,092 a day); the net result a day still grows at 150 contracts, the largest size searched ($21,261,063, $6,092 a day); participation limit: not met even by one contract (24.2% of the entries and 3.2% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 37 contracts (capital about $670,397, $239 a day); two thirds up to 150 or more (the largest size searched) ($2,698,099, $829 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,698,099, $829 a day); participation limit: not met even by one contract (23.8% of the entries and 4.9% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-12-01 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 12 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.1% late there; 96% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 12 ($1,061 a day, Sharpe 0.88), two thirds up to 12 ($1,061 a day, Sharpe 0.88); ES: at least nine tenths of the executed exits on time up to 75 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 2.4% late there; 79% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 75 ($3,000 a day, Sharpe 0.99), two thirds up to 75 ($3,000 a day, Sharpe 0.99).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 1.21 against 0.09 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.25 and 0.10): on NQ 0.86 over the whole history and 1.42 for 2024-26 (reference set-up: 0.35 and 0.58), on ES 1.02 and 1.70 (−0.20 and −0.32), on MNQ 0.79 and 1.28 (0.36 and 0.58), on MES 1.12 and 1.47 (−0.26 and −0.34). **All of its trades fall on 2025-12-01 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Candidate `s1` scored 1.11. It is the study's choice over the whole grid.
- Candidate `s1b` scored 1.03. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1a` scored 0.59. It was the first study's choice before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s1d` scored 0.31. It was the first study's second candidate before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s2` (delivered) scored 1.21. It is the choice of a second grid (the note written before its runs is under "Second grid" below).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.09) | $2 (0.35 / 0.58; $0; 0.47) | $0.2 (0.36 / 0.58; $0; 0.47) | −$0.2 (−0.19 / −0.32; $568; −0.26) | −$0.03 (−0.26 / −0.34; $57; −0.30) |
| `s1` (1.11) | $80 (1.03 / 1.70; $14,570; 1.33) | $8 (1.04 / 1.69; $1,453; 1.33) | $33 (0.83 / 1.37; $8,605; 0.93) | $5 (0.93 / 1.21; $1,069; 0.86) |
| `s1a` (0.59) | $55 (0.66 / 1.10; $21,360; 0.88) | $6 (0.67 / 1.09; $2,145; 0.87) | $10 (0.23 / 0.39; $24,416; 0.35) | $1 (0.20 / 0.26; $2,533; 0.24) |
| `s1b` (1.03) | $54 (0.73 / 1.22; $18,074; 0.95) | $6 (0.77 / 1.25; $1,614; 0.99) | $34 (0.87 / 1.44; $13,488; 1.07) | $5 (1.05 / 1.37; $1,354; 1.10) |
| `s1d` (0.31) | $29 (0.34 / 0.56; $37,940; 0.43) | $3 (0.32 / 0.52; $3,571; 0.37) | $8 (0.19 / 0.31; $27,583; 0.23) | $1 (0.22 / 0.29; $2,557; 0.22) |
| `s2` (1.21), delivered | $96 (0.93 / 1.55; $29,429; 1.14) | $10 (0.90 / 1.45; $2,810; 1.03) | $49 (1.09 / 1.82; $8,634; 1.36) | $7 (1.25 / 1.65; $882; 1.30) |

- Candidate `s1`, what differs from the delivered settings: `Rsquaredtop` 0.83 → 0.9 (on every market).
- Candidate `s1a`, what differs from the delivered settings: `DoubleStochasticsPeriod` 6 → 9, `RSquaredPeriod` 9 → 6, `Rsquaredtop` 0.83 → 0.9 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `DoubleStochasticsPeriod` 6 → 9, `MacdSlowPeriod` 34 → 26, `Rsquaredtop` 0.83 → 0.9 (on every market).
- Candidate `s1d`, what differs from the delivered settings: `MacdSlowPeriod` 34 → 26, `RSquaredPeriod` 9 → 6, `Rsquaredtop` 0.83 → 0.9 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: DoubleStochasticsPeriod=6.0, MacdFastPeriod=16.0, MacdSlowPeriod=34.0, RSquaredPeriod=9.0, Rsquaredtop=0.9, BarMinutes=24.0 (NQ); DoubleStochasticsPeriod=6.0, MacdFastPeriod=16.0, MacdSlowPeriod=34.0, RSquaredPeriod=9.0, Rsquaredtop=0.9, BarMinutes=24.0 (ES).
Bars: [24, 53, 60] -> [12, 18, 24, 53] (lower edge, beyond it).

- DoubleStochasticsPeriod: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- MacdFastPeriod: NQ [16, 20, 24], ES [16, 20, 24] (upper edge, beyond it)
- MacdSlowPeriod: NQ [34, 42, 50], ES [34, 42, 50] (upper edge, beyond it)
- RSquaredPeriod: NQ [7, 9, 11], ES [7, 9, 11] (refined: half-gaps)
- Rsquaredtop: NQ [0.76, 0.83, 0.9], ES [0.76, 0.83, 0.9] (lower edge, beyond it (a level between 0 and 1))

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b15](../optimized-originals/reviews/b15.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 2, 7, 12; corrected or answered since: 1, 2, 7, 12. The reviewer on the weight of the evidence (figures as they were on that day): Only 25 of 486 sets qualified. Removing the 23 that never trade on at least one mini preserves the 0.446 neighborhood and 98/126 overfitting result. The reference has just one NQ and two ES trades. Doubled costs leave $54/$9 per day. The best 5% supplied 77%/232% of mini net. The later ES check gives **0.35 at 24 minutes and −0.24 at 25**.
- **Independent review** ([b19](../optimized-originals/reviews/b19.md), 2026-12-01 08:50; another model recomputed the choice and the figures from the raw run records): no finding concerns this class alone. The reviewer on the weight of the evidence (figures as they were on that day): Only 242/486 sets qualified, with 85/252 overfitting splits. At the 0.97 R-squared threshold, 22 settings made zero NQ trades and eight made zero ES trades. The reference has one NQ and two ES trades. All seven delivered neighbors scored positively, 0.66–2.27. The best 5% supplied 51%/64% of mini net. Doubled costs leave $78.55/$32.28 per day, with over 99% of original mini net in 2026.
