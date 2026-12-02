# Strategy 81: the author's open-source classes

Written 2026-12-01 20:29 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-81.md`](../../strategies/strategy-81.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 81 | NQ | Incubator | armed | 39 | 14 | 64.3 | 1.9 | $1,495 | $38 | -$805 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 86). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `AutoStrategy93`

*Version:* the author's release.

AutoStrategy93 buys when the current Forecast Oscillator is below a fixed negative threshold on one of four weekdays. A 1% profit target and a 0.5% stop loss manage the long position.

- **Entry rule:** OnBarUpdate first requires CurrentBars[0] to be at least BarsRequiredToTrade. It calls EnterLong() at market when FOSC(14)[0].ApproxCompare(-0.544) is strictly less than zero and the current primary bar's date is a Sunday, Monday, Friday or Saturday. Equality under ApproxCompare does not qualify. The source uses the current reading without checking for a crossing or a flat position. The class leaves Calculate at NinjaTrader's default of OnBarClose.
- **Exits:** In State.Configure the strategy calls SetProfitTarget(CalculationMode.Percent, 0.01) and SetStopLoss(CalculationMode.Percent, 0.005). These request a managed profit-taking limit 1% above the long entry and a protective stop-market order 0.5% below it. An oscillator recovery or a change of weekday does not trigger an explicit exit. The class inherits the platform's session-close handling.
- **Filters and limits:** The weekday test reads Times[0][0].DayOfWeek on the platform clock. The class specifies no intraday window, daily limit or short entry. It sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() omits quantity and uses the strategy's default order quantity. The source does not say how many contracts the author selected in the platform. It has no sizing inputs or scale-in schedule.
- **Documented set-up:** The March 19, 2024 release describes a one-year sweep over 1–90 minute bars. Its AutoStrategy 93 table identifies NQ 03-24 and includes 14 minutes. The earlier Q1 2024 subscriber sheet, published December 30, 2023, lists NQ 14-, 78- and 32-minute bars under “Strategy 75 (AI 16, 93)” for December 22, 2022 through December 22, 2023. The source fixes the FOSC length at 14, the threshold at -0.544, the target at 1% and the stop at 0.5%. Neither source specifies an intraday trading window for this class.
- **Needs:** The strategy plots and reads the built-in Forecast Oscillator (FOSC) on the primary series and compares its current value with ApproxCompare. The bundled FOSC calls TSF with a zero-bar forecast, and TSF uses SUM. The class uses only the primary series and has no explicit tick-data requirement.
- **Limits:** The day filter follows the bar's calendar date, which can change during an overnight futures session. The publisher also catalogues a separate block-trade strategy under number 81. The forward-test page does not establish which class ran.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs:17-25`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs:29-53`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs:57-69`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@FOSC.cs:63-72`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@TSF.cs:70-73`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@SUM.cs:48-51`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:2-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:22-24`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-117`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:123-133`, `data/ocr/1a924ae89006468032d08622d0d98b8eae1305adfa4dcd700148f75c77c4b481.txt:1-12`, `data/manifests/images.json:9115-9118`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:2-4`, `content/newsletter/2023-12-30-q1-2024-backtest-portfolio/index.md:30-30`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:2-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:84-86`, `strategies/strategy-81.md:24-32`, `strategies/strategy-81.md:49-56`, `strategies/strategy-81.md:65-74`, `forwardtest/strategy/strategy-81.md:14-22`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`, `independent-strategies/catalogue/strategy-81.md:41-47`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/comments.md:76-78`.

**Files.** [`AutoStrategy93.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy93.cs), [`@FOSC.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@FOSC.cs), [`@TSF.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@TSF.cs), [`@SUM.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@SUM.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

8 rows of the author's own result sheets and posts name this class (6 backtest, 2 optimization), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 78 minute | 2022-12-22 to 2023-12-22 | $22,980 | 3.04 | -$6,990 | 31 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 85; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 85 |
| backtest | NQ | 32 minute | 2022-12-22 to 2023-12-22 | $18,145 | 2.64 | -$6,990 | 27 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 86 |
| backtest | NQ | 14 minute | 2022-12-22 to 2023-12-22 | $16,315 | 3.49 | -$6,990 | 17 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 84 |
| optimization | NQ 03-24 | 40 minute (one-year back-test, optimizer row) | 2024-03 | $16,100 | 3.60 | -$3,270 | 21 | `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:133` |
| optimization | NQ 03-24 | 14 minute (one-year back-test, optimizer row) | 2024-03 | $9,135 | 6.01 | -$1,825 | 6 | `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:133` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (5 of 6).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 292 | $116,585 | 0.93 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 14-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.01`, `StopLossFraction=0.005`, `FoscPeriod=14`, `FoscThreshold=-0.544`.
- **To know before running it:** The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests).
- **Comparison with the author's class:** 248 identical trades on NQ, 14-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 1.05 against 0.15 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.03 against 0.19). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy93Optimized.cs`](../optimized-originals/AutoStrategy93Optimized.cs), labeled `AutoStrategy93Optimized`; its defaults are the settings for NQ and MNQ on 18-minute bars. ES and MES: 18-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (849 trades), ES (560 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FoscPeriod` 14 → 20, `FoscThreshold` -0.544 → -0.324, `ProfitTargetFraction` 0.01 → 0.0115, `StopLossFraction` 0.005 → 0.007, bar period (minutes) 14 → 18.
- **Changed from the reference set-up, ES and MES:** `FoscPeriod` 14 → 20, `FoscThreshold` -0.544 → -0.324, `ProfitTargetFraction` 0.01 → 0.0115, `StopLossFraction` 0.005 → 0.007, bar period (minutes) 14 → 18.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 246 | $33 | 0.64 | 0.45 | 1.49 | $16,009 |
| Optimized (delivered) | NQ | 845 | $126 | 1.10 | 1.62 | 1.45 | $24,911 |
| Reference set-up | MNQ | 241 | $3 | 0.66 | 0.48 | 1.50 | $1,627 |
| Optimized (delivered) | MNQ | 829 | $14 | 1.17 | 1.63 | 1.48 | $2,517 |
| Reference set-up | ES | 165 | $12 | 0.56 | 0.28 | 1.51 | $9,278 |
| Optimized (delivered) | ES | 558 | $59 | 1.01 | 1.34 | 1.50 | $22,031 |
| Reference set-up | MES | 65 | $1 | 0.32 | 0.24 | 1.29 | $941 |
| Optimized (delivered) | MES | 339 | $6 | 1.05 | 1.27 | 1.50 | $2,297 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $33 → $126 (Sharpe 0.64 → 1.10, since 2024 0.45 → 1.62); MNQ $3 → $14 (Sharpe 0.66 → 1.17, since 2024 0.48 → 1.63); ES $12 → $59 (Sharpe 0.56 → 1.01, since 2024 0.28 → 1.34); MES $1 → $6 (Sharpe 0.32 → 1.05, since 2024 0.24 → 1.27).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $126 → $114; MNQ $14 → $12; ES $59 → $52; MES $6 → $5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 100%; MNQ 95%; ES 84%; MES 78%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$5,828, 2020 $43,371, 2021 $7,021, 2022 $21,225, 2023 $21,107, 2024 $29,764, 2025 $72,620, 2026 $66,262; ES 2019 −$3,050, 2020 $35,392, 2021 $2,885, 2022 $4,660, 2023 $17,245, 2024 −$118, 2025 $48,890, 2026 $14,049.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 16: 0.68, 17: 0.58, **18: 1.08**, 19: 0.62, 20: 0.39 (mean 0.67; the five side by side 0.74, mean correlation of their daily results 0.79; 17% of their entries and 73% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 16: 0.67, 17: 0.85, **18: 0.97**, 19: 0.80, 20: 0.55 (mean 0.77; the five side by side 0.82, mean correlation of their daily results 0.82; 18% of their entries and 76% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,085,330, $347 a day); two thirds up to 14 ($5,066,534, $1,200 a day); most net result a day at 41 contracts ($14,965,500, $1,923 a day); participation limit: not met even by one contract (30.1% of the entries and 46.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $146,287, $49 a day); two thirds up to 25 ($922,158, $229 a day); most net result a day at 64 contracts ($2,370,255, $343 a day); participation limit: not met even by one contract (16.2% of the entries and 39.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 7 contracts (capital about $1,291,359, $372 a day); two thirds up to 39 ($7,126,862, $1,515 a day); most net result a day at 132 contracts ($24,286,301, $2,664 a day); participation limit: up to 1 contract (6.6% of the entries and 1.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $97,421, $29 a day); two thirds up to 28 ($544,113, $121 a day); most net result a day at 83 contracts ($1,624,032, $209 a day); participation limit: not met even by one contract (12.7% of the entries and 11.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.2% late there; 99% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($379 a day, Sharpe 1.13), two thirds up to 3 ($379 a day, Sharpe 1.13); ES: at least nine tenths of the executed exits on time up to 3 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 0.4% late there; 100% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($168 a day, Sharpe 0.96), two thirds up to 3 ($168 a day, Sharpe 0.96).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 1.05 against 0.15 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.03 and 0.19): on NQ 0.84 over the whole history and 1.33 for 2024-26 (reference set-up: 0.46 and −0.13), on ES 0.81 and 1.13 (0.50 and −0.09), on MNQ 0.96 and 1.34 (0.50 and −0.07), on MES 0.96 and 1.05 (0.16 and −0.12). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.47 on NQ and 0.21 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.95 and 0.85 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s2` scores 0.96 on the final comparison (delivered: 1.05). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets nothing on NQ (strict size zero) and $72 a day on ES with 1 contract; the delivered settings net nothing on NQ (strict size zero) and $59 a day on ES with 1 contract. Its settings and results are under "Capacity alternative" below.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `FoscPeriod` 20 (the largest value tested); `FoscThreshold` -0.324 (the largest value tested); `StopLossFraction` 0.007 (the largest value tested).
- Candidate `s1` (delivered) scored 1.05. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.97. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (the capacity alternative) scored 0.96. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.40 (the study's final choice, `s1`, on the same days 0.95, the reference set-up 0.44); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.47 (the study's final choice, `s1`, on the same days 0.95, the reference set-up 0.44); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.21 (the study's final choice, `s1`, on the same days 0.85, the reference set-up 0.54); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.21 (the study's final choice, `s1`, on the same days 0.85, the reference set-up 0.54). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**
- The 22-minute reference is an assumption of the earlier back-test study. The author's March 2024 optimizer chart has ten rows for this class (the table above lists two), among them 11 minutes with 5 trades and $8,695 (independent review b22).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.15) | $33 (0.64 / 0.45; $16,009; 0.17) | $3 (0.66 / 0.48; $1,627; 0.21) | $12 (0.56 / 0.28; $9,278; 0.21) | $1 (0.32 / 0.24; $941; 0.02) |
| `s1` (1.05), delivered | $126 (1.10 / 1.62; $24,911; 1.08) | $14 (1.17 / 1.63; $2,517; 1.15) | $59 (1.01 / 1.34; $22,031; 0.97) | $6 (1.05 / 1.27; $2,297; 1.00) |
| `s1b` (0.97) | $98 (0.85 / 1.42; $36,316; 0.89) | $10 (0.86 / 1.39; $3,300; 0.94) | $59 (1.03 / 1.30; $25,014; 1.02) | $6 (0.97 / 1.28; $2,143; 1.02) |
| `s2` (0.96) | $111 (0.89 / 1.32; $30,638; 0.81) | $11 (0.86 / 1.25; $3,361; 0.78) | **$72 (1.16 / 1.44; $18,193; 1.14)** | **$7 (1.10 / 1.41; $1,681; 1.10)** |

- Candidate `s1b`, what differs from the delivered settings: `ProfitTargetFraction` 0.0115 → 0.013, `StopLossFraction` 0.007 → 0.006 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 4000 sets per market.

First-grid choice: FoscPeriod=20.0, FoscThreshold=-0.324, ProfitTargetFraction=0.0115, StopLossFraction=0.007, BarMinutes=18.0 (NQ); FoscPeriod=20.0, FoscThreshold=-0.324, ProfitTargetFraction=0.0115, StopLossFraction=0.007, BarMinutes=18.0 (ES).
Bars: [10, 14, 18, 22] -> [14, 16, 18, 20, 22] (refined: half-gaps (neighbours and midpoints)).

- FoscPeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- FoscThreshold: NQ [-0.324, -0.214, -0.104], ES [-0.324, -0.214, -0.104] (upper edge, beyond it)
- ProfitTargetFraction: NQ [0.01075, 0.0115, 0.01225], ES [0.01075, 0.0115, 0.01225] (refined: half-gaps)
- StopLossFraction: NQ [0.007, 0.00875, 0.0105], ES [0.007, 0.00875, 0.0105] (upper edge, beyond it)

Sets per market per bar period: 81; per market: 405.

</details>

**Capacity alternative** (candidate `s2`, score 0.96; not the class's defaults). It beats the reference set-up's score and nets more than the delivered version, NQ and ES together, at the size the cost model accepts.

- **To get it from the delivered settings, NQ and MNQ:** `FoscPeriod` 20 → 25, `ProfitTargetFraction` 0.0115 → 0.01075.
- **To get it from the delivered settings, ES and MES:** `FoscPeriod` 20 → 25, `ProfitTargetFraction` 0.0115 → 0.01075.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 845 | $126 | 1.10 | 1.62 | 1.45 | $24,911 |
| Capacity alternative | NQ | 923 | $111 | 0.89 | 1.32 | 1.35 | $30,638 |
| Delivered | MNQ | 829 | $14 | 1.17 | 1.63 | 1.48 | $2,517 |
| Capacity alternative | MNQ | 906 | $11 | 0.86 | 1.25 | 1.33 | $3,361 |
| Delivered | ES | 558 | $59 | 1.01 | 1.34 | 1.50 | $22,031 |
| Capacity alternative | ES | 623 | $72 | 1.16 | 1.44 | 1.55 | $18,193 |
| Delivered | MES | 339 | $6 | 1.05 | 1.27 | 1.50 | $2,297 |
| Capacity alternative | MES | 376 | $7 | 1.10 | 1.41 | 1.51 | $1,681 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,178,050, $301 a day); two thirds up to 14 ($5,471,818, $1,043 a day); most net result a day at 36 contracts ($14,016,949, $1,544 a day); participation limit: not met even by one contract (31.3% of the entries and 46.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $120,446, $30 a day); two thirds up to 17 ($680,259, $123 a day); most net result a day at 50 contracts ($2,001,509, $205 a day); participation limit: not met even by one contract (16.9% of the entries and 37.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 9 contracts (capital about $1,756,199, $578 a day); two thirds up to 54 ($10,334,893, $2,524 a day); the net result a day still grows at 150 contracts, the largest size searched ($28,711,602, $4,328 a day); participation limit: up to 1 contract (7.5% of the entries and 1.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $126,938, $40 a day); two thirds up to 33 ($684,824, $158 a day); most net result a day at 96 contracts ($1,980,959, $262 a day); participation limit: not met even by one contract (13.3% of the entries and 12.3% of those exits exceed it at one contract).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.31 (the study's final choice, `s2`, on the same days 0.63, the reference set-up 0.44); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.68 (the study's final choice, `s2`, on the same days 0.63, the reference set-up 0.44); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 1.08 (the study's final choice, `s2`, on the same days 0.99, the reference set-up 0.54); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 1.20 (the study's final choice, `s2`, on the same days 0.99, the reference set-up 0.54). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

- **Independent review** ([b22](../optimized-originals/reviews/b22.md), 2026-12-01 10:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 10; corrected or answered since: 5, 10. The reviewer on the weight of the evidence (figures as they were on that day): The 4,000/405-set searches yielded a first-winner neighborhood of 0.876 and joint annual scores of 0.47/0.21. Positive years were 7/6, concentration 100/84%, doubled costs $114/$52. The author had already screened a larger strategy batch before publication. ES passed immediate participation only at one contract.


### `AutoStrategy98`

*Version:* the author's release.

AutoStrategy98 buys an upward ADX crossing on Monday, Wednesday or Saturday. It manages the long position with a percentage-based parabolic stop.

- **Entry rule:** At the close of a primary bar, CrossAbove(ADX(14), 40.800000000032, 1) must register a cross above the level within one bar, and Times[0][0].DayOfWeek must equal Monday, Wednesday or Saturday. EnterLong() then submits a managed long market entry. There is no short entry or explicit flat-position check. The class inherits the platform’s default bar-close calculation.
- **Exits:** State.Configure calls SetParabolicStop(CalculationMode.Percent, 0.0125), setting the initial parabolic stop distance to 1.25% of entry price. The class supplies no profit target, explicit market exit, time exit or custom session-close setting.
- **Filters and limits:** CurrentBars[0] must be greater than or equal to BarsRequiredToTrade before the signal is evaluated. The weekday filter reads the current primary bar timestamp. No intraday start or end time is specified. The source sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() supplies no quantity argument. The strategy uses the platform default order quantity, with no position-sizing formula.
- **Documented set-up:** On March 19, 2024 the author reported a one-year test of 1- through 90-minute bars. The AutoStrategy 98 table shows NQ 03-24 with a 90-minute first row and other intervals below it. The post does not specify a trading-hours template or intraday window for this class. The source supplies the ADX length, crossing level and lookback, weekday selection and parabolic stop directly.
- **Needs:** NinjaTrader ADX(14) supplies the entry signal. The class adds both ADX(14) and ADL() to the chart, but the entry reads only ADX. It uses only the primary bars and declares no additional series or tick-data dependency.
- **Limits:** The April 3, 2024 “Block Trades Rock” article and its Strategy81Long download describe a separate strategy under the same catalogue number. The March release presents several bar periods without designating a preferred one for this class. The class reads the platform weekday. From 23:00 up to midnight Central, the equivalent Eastern timestamp falls on the following weekday and can change entry eligibility.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:1-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:22-24`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-125`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:139-141`, `data/manifests/images.json:20363-20370`, `data/ocr/9dcf96f3877a541540670af0e88d189ef9a708b2d3d22f1a260bd4d41ca88e96.txt:2-13`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:175-179`, `strategies/strategy-81.md:24-32`, `strategies/strategy-81.md:49-56`, `strategies/strategy-81.md:65-74`, `forwardtest/strategy/strategy-81.md:20-22`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy98.cs:28-55`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy98.cs:57-69`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:101-105`, `strategies/strategy-81.md:33-34`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/comments.md:76-78`.

**Files.** [`AutoStrategy98.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy98.cs), [`@ADL.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@ADL.cs), [`@ADX.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@ADX.cs).

**The author's published back-tests and sheets.**

3 rows of the author's own result sheets and posts name this class (3 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | NQ 03-24 | 38 minute (one-year back-test, optimizer row) | 2024-03 | $17,585 | 2.96 | -$2,655 | 21 | `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:141` |
| optimization | NQ 03-24 | 41 minute (one-year back-test, optimizer row) | 2024-03 | $17,435 | 3.02 | -$2,525 | 18 | `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:141` |
| optimization | NQ 03-24 | 90 minute (one-year back-test, optimizer row) | 2024-03 | $11,560 | 3.22 | -$4,400 | 9 | `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:141` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 340 | $69,620 | 0.58 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 90-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0125`, `AdxPeriod=14`, `AdxThreshold=40.800000000032`, `CrossLookbackBars=1`.
- **To know before running it:** Both the replica and Optimized class read the Central platform weekday. From 23:00 up to midnight Central, an Eastern timestamp falls on the next weekday and can change entry eligibility.
- **Comparison with the author's class:** 90 identical trades on NQ, 90-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 1.08 against -0.22 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.03 against -0.31). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy98Optimized.cs`](../optimized-originals/AutoStrategy98Optimized.cs), labeled `AutoStrategy98Optimized`; its defaults are the settings for NQ and MNQ on 22-minute bars. ES and MES: 22-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (440 trades), ES (412 trades).
- **Changed from the reference set-up, NQ and MNQ:** `AdxPeriod` 14 → 8, `AdxThreshold` 40.800000000032 → 55.800000000032, `CrossLookbackBars` 1 → 3, `ParabolicStopFraction` 0.0125 → 0.0145, bar period (minutes) 90 → 22.
- **Changed from the reference set-up, ES and MES:** `AdxPeriod` 14 → 8, `AdxThreshold` 40.800000000032 → 55.800000000032, `CrossLookbackBars` 1 → 3, `ParabolicStopFraction` 0.0125 → 0.0145, bar period (minutes) 90 → 22.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 90 | −$12 | −0.34 | −0.68 | 0.77 | $48,980 |
| Optimized (delivered) | NQ | 437 | $63 | 0.94 | 1.91 | 1.46 | $31,627 |
| Reference set-up | MNQ | 91 | −$2 | −0.46 | −0.36 | 0.70 | $6,081 |
| Optimized (delivered) | MNQ | 419 | $7 | 1.03 | 1.94 | 1.51 | $2,926 |
| Reference set-up | ES | 92 | −$6 | −0.26 | 0.47 | 0.80 | $21,550 |
| Optimized (delivered) | ES | 409 | $23 | 0.67 | 1.55 | 1.32 | $27,107 |
| Reference set-up | MES | 55 | $0.2 | 0.09 | 0.55 | 1.08 | $1,751 |
| Optimized (delivered) | MES | 240 | $3 | 0.87 | 1.25 | 1.45 | $1,260 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$12 → $63 (Sharpe −0.34 → 0.94, since 2024 −0.68 → 1.91); MNQ −$2 → $7 (Sharpe −0.46 → 1.03, since 2024 −0.36 → 1.94); ES −$6 → $23 (Sharpe −0.26 → 0.67, since 2024 0.47 → 1.55); MES $0.2 → $3 (Sharpe 0.09 → 0.87, since 2024 0.55 → 1.25).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $63 → $55; MNQ $7 → $6; ES $23 → $17; MES $3 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 113%; MNQ 106%; ES 143%; MES 108%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$7,875, 2020 −$266, 2021 $1,775, 2022 −$13,222, 2023 $33,081, 2024 $16,028, 2025 $42,463, 2026 $55,563; ES 2019 −$4,725, 2020 $8,998, 2021 −$3,509, 2022 −$12,145, 2023 $10,447, 2024 −$197, 2025 $31,152, 2026 $17,725.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 20: 0.65, 21: 1.08, **22: 1.34**, 23: 0.98, 24: 0.62 (mean 0.93; the five side by side 1.05, mean correlation of their daily results 0.68; 6% of their entries and 53% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 20: 0.31, 21: 0.72, **22: 0.71**, 23: 0.11, 24: −0.01 (mean 0.37; the five side by side 0.45, mean correlation of their daily results 0.67; 4% of their entries and 53% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $848,067, $230 a day); two thirds up to 25 ($5,288,703, $1,046 a day); most net result a day at 75 contracts ($15,850,716, $1,705 a day); participation limit: not met even by one contract (53.1% of the entries and 42.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $125,744, $37 a day); two thirds up to 36 ($753,364, $165 a day); most net result a day at 116 contracts ($2,427,890, $282 a day); participation limit: not met even by one contract (35.6% of the entries and 35.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $551,850, $107 a day); two thirds up to 30 ($3,312,623, $470 a day); most net result a day at 93 contracts ($10,287,101, $781 a day); participation limit: not met even by one contract (21.5% of the entries and 2.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $59,515, $15 a day); two thirds up to 29 ($345,763, $63 a day); most net result a day at 90 contracts ($1,077,250, $106 a day); participation limit: not met even by one contract (37.1% of the entries and 12.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.9% late there; 95% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($184 a day, Sharpe 0.95), two thirds up to 3 ($184 a day, Sharpe 0.95); ES: at least nine tenths of the executed exits on time up to 12 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.5% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 12 ($261 a day, Sharpe 0.64), two thirds up to 12 ($261 a day, Sharpe 0.64).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 1.08 against −0.22 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.03 and −0.31): on NQ 0.72 over the whole history and 1.96 for 2024-26 (reference set-up: −0.34 and −0.86), on ES 0.29 and 1.13 (−0.43 and 0.39), on MNQ 0.89 and 1.96 (−0.51 and −0.67), on MES 0.74 and 0.97 (0.21 and 0.48). **It runs on 22-minute bars, where the reference set-up runs on 90-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 4.09 times less clock time; one that was changed as well covers its new number of the new bars. The delivered version is the same rule on another clock, and its trade list differs from the reference set-up's; the "Changed from the reference set-up" lines above list the bar period with the other settings. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$19,587 together and 2023 to 2026 net $147,136. **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$11,382 together and 2023 to 2026 net $59,127. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.25 on NQ and 0.16 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 1.11 and 0.43 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `AdxPeriod` 8 (the smallest value tested); `AdxThreshold` 55.8 (the largest value tested); `CrossLookbackBars` 3 (the largest value tested); `BarMinutes` 22 (the smallest value tested).
- Candidate `s1` scored 1.08. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 1.08. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.71. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.45 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.11, the reference set-up −0.65); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.25 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 1.11, the reference set-up −0.65); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.14 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.43, the reference set-up −0.09); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.16 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.43, the reference set-up −0.09). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.
- **Clock:** the class asks for the weekday on the Central clock. 12 of its 440 NQ entries and 12 of 412 on ES (13 on MNQ, 8 on MES) fall on an allowed Central weekday whose Eastern day is the next one, which is not allowed; those mini trades grossed −$6,240 and −$6,462 (independent review b22).
- The 22-minute reference is an assumption of the earlier back-test study (the screenshot cited for it shows a block-volume rule). The author's March 2024 optimizer chart has ten rows for this class (the table above lists three), among them 89 minutes with 10 trades and $11,545. `s1b` beats `s1` by 1.0829 to 1.0764 only; 85 of 3,825 first-grid sets make no trade on NQ.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.22) | −$12 (−0.34 / −0.68; $48,980; −0.60) | −$2 (−0.46 / −0.36; $6,081; −0.59) | −$6 (−0.26 / 0.47; $21,550; −0.02) | $0.2 (0.09 / 0.55; $1,751; 0.34) |
| `s1` (1.08) | $58 (0.88 / 1.75; $32,775; 1.28) | $6 (0.90 / 1.71; $3,228; 1.29) | $21 (0.61 / 1.53; $28,552; 0.75) | **$3 (0.91 / 1.37; $1,374; 0.97)** |
| `s1b` (1.08), delivered | $63 (0.94 / 1.91; $31,627; 1.34) | $7 (1.03 / 1.94; $2,926; 1.42) | $23 (0.67 / 1.55; $27,107; 0.71) | $3 (0.87 / 1.25; $1,260; 0.85) |
| `s2` (0.71) | $67 (0.71 / 1.33; $24,886; 0.85) | $7 (0.77 / 1.29; $2,452; 0.89) | $8 (0.17 / 1.24; $53,324; 0.44) | $2 (0.32 / 1.14; $3,156; 0.66) |

- Candidate `s1`, what differs from the delivered settings: `CrossLookbackBars` 3 → 2, `ParabolicStopFraction` 0.0145 → 0.0155 (on every market).
- Candidate `s2`, what differs from the delivered settings: `AdxPeriod` 8 → 6, `AdxThreshold` 55.800000000032 → 55.8, `CrossLookbackBars` 3 → 1, `ParabolicStopFraction` 0.0145 → 0.0155 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 3825 sets per market.

First-grid choice: AdxPeriod=8.0, AdxThreshold=55.800000000032, CrossLookbackBars=2.0, ParabolicStopFraction=0.0155, BarMinutes=22.0 (NQ); AdxPeriod=8.0, AdxThreshold=55.800000000032, CrossLookbackBars=2.0, ParabolicStopFraction=0.0155, BarMinutes=22.0 (ES).
Bars: [22, 56, 90, 124, 158] -> [10, 16, 22, 56] (lower edge, beyond it).

- AdxPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- AdxThreshold: NQ [55.8, 70.8, 85.8], ES [55.8, 70.8, 85.8] (upper edge, beyond it (a level between 0 and 100))
- CrossLookbackBars: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- ParabolicStopFraction: NQ [0.015, 0.0155, 0.016], ES [0.015, 0.0155, 0.016] (refined: half-gaps)

Sets per market per bar period: 81; per market: 324.

</details>

- **Independent review** ([b22](../optimized-originals/reviews/b22.md), 2026-12-01 10:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 9, 10, 12; corrected or answered since: 9, 10, 12. The reviewer on the weight of the evidence (figures as they were on that day): Across 3,825/324 sets, s1b beat s1 by just **1.0829 to 1.0764**. The first-grid annual scores of 0.25/0.16 describe that grid's selection rule. Positive years were 5/4, concentration 113/143%, doubled costs $55/$17. The narrow margin and observed weekday differences matter to replication. One-minute fill bars cannot establish the sequence of every update and hit of the parabolic stop.


### `AutoStrategy79`

*Version:* the author's release.

AutoStrategy79 buys when the Chaikin oscillator crosses below a fixed positive level. Each entry has a percentage profit target and a percentage trailing stop.

- **Entry rule:** At a primary bar close under the inherited default Calculate mode, CurrentBars[0] must be at least BarsRequiredToTrade. CrossBelow(ChaikinOscillator(3, 10), 17200, 1) tests whether the oscillator crossed strictly below 17200 on the current bar. Remaining below 17200 on subsequent bars does not produce another crossing. When the condition is true, EnterLong() submits a long market order.
- **Exits:** State.Configure specifies the exits that NinjaTrader manages for a filled long entry. SetProfitTarget(CalculationMode.Percent, 0.0125) specifies a limit order 1.25% above entry. SetTrailStop(CalculationMode.Percent, 0.01) specifies a trailing stop-market order with a 1% distance. The source defines no signal exit and leaves session-close handling at the platform default.
- **Filters and limits:** The primary-bar warm-up is the only explicit gate. There is no clock, weekday, direction switch or position test. The source assigns IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() omits the quantity and uses the strategy order quantity. The class has no sizing parameter or scaling rule.
- **Documented set-up:** In March 2024 the author tested NQ 03-24 over one year using bar intervals from 1 through 90 minutes. The class-specific results include 4, 5 and 7 minutes. The post specifies no single required interval or trading-hours window. The signal and percentage exits are hard-coded in the published class.
- **Needs:** The strategy uses the built-in ChaikinOscillator on the primary data series. It plots both ChaikinOscillator(3, 10) and ChaikinOscillator(4, 12), and reads only the first in the entry rule. It adds no secondary series and requests no tick series or custom indicator.
- **Limits:** The numbered forward-test listings cannot establish which implementation was deployed. The session template and exact dates of the one-year result table are unspecified.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy79.cs:24-54`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy79.cs:58-69`, `downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy79.cs:29-69`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/comments.md:76-78`, `strategies/strategy-75.md:23-32`, `strategies/strategy-75.md:49-51`, `strategies/strategy-75.md:58-64`, `strategies/strategy-81.md:29-32`, `strategies/strategy-81.md:49-52`, `strategies/strategy-81.md:68-74`, `content/newsletter/2023-11-16-automated-trading-strategy-75-development/index.md:128-139`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:2-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-119`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:123-137`, `data/manifests/images.json:10435-10438`, `data/ocr/bd7c7ad1a83221b7d3f9123e5433008facde1b3683392590817b6938cbf472b2.txt:1-11`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:188-192`.

**Files.** [`AutoStrategy79.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy79.cs), [`AutoStrategy79.cs`](../../downloads/gdrive/ai-generate-batch3__1a51lTUCIi4cfATrkJkjfgeLwhJ9oqbpb/src/Strategies/AutoStrategy79.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 5 | 2019-01-01 to 2026-11-13 | 73 | $21,495 | 0.30 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 5-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.0125`, `TrailStopFraction=0.01`, `FastPeriod=3`, `SlowPeriod=10`, `CrossBelowThreshold=17200`, `CrossLookbackBars=1`.
- **Comparison with the author's class:** 73 identical trades on NQ, 5-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.25 against -0.16 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.48 against -0.10). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy79Optimized.cs`](../optimized-originals/AutoStrategy79Optimized.cs), labeled `AutoStrategy79Optimized`; its defaults are the settings for NQ and MNQ on 6-minute bars. ES and MES: 6-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (594 trades), ES (2011 trades).
- **Changed from the reference set-up, NQ and MNQ:** `CrossBelowThreshold` 17200 → 10320, `FastPeriod` 3 → 5, `ProfitTargetFraction` 0.0125 → 0.0075, `SlowPeriod` 10 → 14, `TrailStopFraction` 0.01 → 0.014, bar period (minutes) 5 → 6.
- **Changed from the reference set-up, ES and MES:** `CrossBelowThreshold` 17200 → 10320, `FastPeriod` 3 → 5, `ProfitTargetFraction` 0.0125 → 0.0075, `SlowPeriod` 10 → 14, `TrailStopFraction` 0.01 → 0.014, bar period (minutes) 5 → 6.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 72 | $7 | 0.22 | −0.16 | 1.20 | $14,102 |
| Optimized (delivered) | NQ | 588 | $42 | 0.55 | 0.31 | 1.19 | $34,331 |
| Reference set-up | MNQ | 828 | $0.1 | 0.01 | −0.64 | 1.00 | $10,002 |
| Optimized (delivered) | MNQ | 1,447 | $1 | 0.07 | −0.17 | 1.02 | $6,981 |
| Reference set-up | ES | 1,462 | $21 | 0.32 | −0.37 | 1.08 | $29,011 |
| Optimized (delivered) | ES | 1,990 | $26 | 0.30 | 0.17 | 1.06 | $37,577 |
| Reference set-up | MES | 472 | −$1 | −0.10 | −0.57 | 0.97 | $3,328 |
| Optimized (delivered) | MES | 963 | $1 | 0.06 | 0.00 | 1.01 | $2,972 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $7 → $42 (Sharpe 0.22 → 0.55, since 2024 −0.16 → 0.31); MNQ $0.1 → $1 (Sharpe 0.01 → 0.07, since 2024 −0.64 → −0.17); ES $21 → $26 (Sharpe 0.32 → 0.30, since 2024 −0.37 → 0.17); MES −$1 → $1 (Sharpe −0.10 → 0.06, since 2024 −0.57 → 0.00).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $42 → $35; MNQ $1 → −$2; ES $26 → $1; MES $1 → −$2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 136%; MNQ 1650%; ES 451%; MES 1887%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$787, 2020 −$2,402, 2021 $19,460, 2022 $20,309, 2023 $26,850, 2024 $392, 2025 $12,496, 2026 $8,650; ES 2019 $18,605, 2020 $5,713, 2021 $21,032, 2022 −$18,023, 2023 $12,897, 2024 $24,397, 2025 −$648, 2026 −$11,393.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $721,413, $113 a day); two thirds up to 11 ($2,645,222, $313 a day); most net result a day at 22 contracts ($5,270,748, $418 a day); participation limit: not met even by one contract (9.2% of the entries and 55.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $44,401, $1 a day); two thirds up to 1 ($44,401, $1 a day); most net result a day at 1 contract ($44,401, $1 a day); participation limit: not met even by one contract (4.8% of the entries and 43.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $277,180, $26 a day); two thirds up to 4 ($1,109,418, $74 a day); most net result a day at 9 contracts ($2,497,843, $100 a day); participation limit: not met even by one contract (17.4% of the entries and 0.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $25,238, $1 a day); two thirds up to 1 ($25,238, $1 a day); most net result a day at 1 contract ($25,238, $1 a day); participation limit: up to 1 contract (5.3% of the entries and 8.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.9% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($311 a day, Sharpe 0.52), two thirds up to 8 ($311 a day, Sharpe 0.52); ES: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 0.9% late there; 98% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 5 ($124 a day, Sharpe 0.29), two thirds up to 8 ($187 a day, Sharpe 0.27).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.25 against −0.16 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.48 and −0.10): on NQ 0.72 over the whole history and 0.57 for 2024-26 (reference set-up: 0.12 and −0.19), on ES 0.48 and 0.13 (0.23 and −0.57), on MNQ 0.19 and −0.17 (0.30 and −0.36), on MES 0.12 and −0.02 (−0.08 and −0.75). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.47 on NQ and 0.08 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.02 and 0.19 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.25. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.15. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.25. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.32 (the study's final choice, `s2`, on the same days 1.02, the reference set-up 0.32); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.47 (the study's final choice, `s2`, on the same days 1.02, the reference set-up 0.32); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.38 (the study's final choice, `s2`, on the same days 0.19, the reference set-up −0.12); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.08 (the study's final choice, `s2`, on the same days 0.19, the reference set-up −0.12). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored the same as it to two decimals in 1 and above it in 3.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.16) | $7 (0.22 / −0.16; $14,102; −0.04) | $0.1 (0.01 / −0.64; $10,002; −0.03) | $21 (0.32 / −0.37; $29,011; −0.17) | −$1 (−0.10 / −0.57; $3,328; −0.41) |
| `s1` (0.25) | $43 (0.46 / 0.49; $25,951; 0.58) | **$5 (0.35 / 0.58; $5,811; 0.43)** | $11 (0.12 / 0.42; $51,477; 0.22) | −$0.4 (−0.05 / 0.14; $4,059; −0.25) |
| `s1b` (0.15) | $49 (0.53 / 0.36; $31,993; 0.79) | **$6 (0.37 / 0.09; $9,568; 0.29)** | $5 (0.05 / −0.36; $57,720; 0.01) | −$3 (−0.31 / −0.60; $5,376; −0.48) |
| `s2` (0.25), delivered | $42 (0.55 / 0.31; $34,331; 0.65) | $1 (0.07 / −0.17; $6,981; 0.01) | $26 (0.30 / 0.17; $37,577; 0.31) | $1 (0.06 / 0.00; $2,972; 0.05) |

- Candidate `s1`, what differs from the delivered settings: `FastPeriod` 5 → 4, bar period (minutes) 6 → 7 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `FastPeriod` 5 → 4, `ProfitTargetFraction` 0.0075 → 0.0125 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: CrossBelowThreshold=10320.0, FastPeriod=4.0, ProfitTargetFraction=0.0075, SlowPeriod=14.0, TrailStopFraction=0.014, BarMinutes=7.0 (NQ); CrossBelowThreshold=10320.0, FastPeriod=4.0, ProfitTargetFraction=0.0075, SlowPeriod=14.0, TrailStopFraction=0.014, BarMinutes=7.0 (ES).
Bars: [5, 6, 7] -> [6, 7, 9, 11] (upper edge, beyond it).

- CrossBelowThreshold: NQ [5160, 7740, 10320], ES [5160, 7740, 10320] (lower edge, beyond it)
- FastPeriod: NQ [4, 5, 6], ES [4, 5, 6] (upper edge, beyond it)
- ProfitTargetFraction: NQ [0.00375, 0.005625, 0.0075], ES [0.00375, 0.005625, 0.0075] (lower edge, beyond it)
- SlowPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- TrailStopFraction: NQ [0.014, 0.018, 0.022], ES [0.014, 0.018, 0.022] (upper edge, beyond it (a level between 0 and 1))

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b03](../optimized-originals/reviews/b03.md), 2026-11-30 20:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 8, 10. The reviewer on the weight of the evidence (figures as they were on that day): 486/972 settings, neighbourhood 0.52. The winner led 0.2525 to 0.2450. On shared NQ/MNQ history only 20 of 578 mini entries matched any of the 1,447 micro entries. The same 10,320-contract Chaikin level acts differently on the two volume series. Top shares are 136%/451%. Doubled costs leave $35/$1 on the minis and losses on both micros.


### `AutoStrategy97`

*Version:* the author's release.

The long rule accepts eligible weekdays unless ADX has just crossed down through its threshold. On the same days, either an upward Bollinger-to-pivot cross or an upward ADL threshold cross can trigger a short, with a percentage profit target and trailing stop on entries.

- **Entry rule:** On each primary bar update after the bar-count gate, use the weekday of Times[0][0]. On Monday, Tuesday, Wednesday, Thursday or Saturday, submit EnterLong() at market whenever CrossBelow(ADX(14), 35.400000000041, 1) is false. ADX can already be below the threshold and still qualify. Next, on the same weekdays, submit EnterShort() at market if the upper band of Bollinger(2, 14) crosses above the R2 resistance level from the preceding trading day’s intraday high, low and close within one bar, or if ADL() crosses above 11980 within one bar. Each short trigger requires a cross. The independent if statements allow both entry calls on one update in that order. The Q3 template evaluates at bar close.
- **Exits:** During State.Configure, the strategy sets a managed profit-target limit at 3.5% and a managed trailing stop-market order at 1.75% using CalculationMode.Percent. Opposite market entries can reverse an existing position. The common Q3 portfolio template enables the native session-close exit and sets its offset to 1,800 seconds.
- **Filters and limits:** Return while CurrentBars[0] < BarsRequiredToTrade. Friday and Sunday trigger neither entry. There is no test of intraday clock time, account profit or loss, or current position. The source sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() and EnterShort() use the strategy quantity with no quantity argument. The Q3 portfolio specifies one contract per entry. Its general template permits up to five entries per direction.
- **Documented set-up:** The March 19, 2024 release optimized one year of NQ data over 1–90 minute bars. Its AutoStrategy97 table includes 42 minutes. The Q2 sheet for January 1 through March 22, 2024 lists AutoStrategy97 under Strategy 75 (AI 18) on NQ 57-, 51- and 84-minute bars and MNQ 57-, 51- and 49-minute bars. The Q3 2024 forward test, officially starting July 7, lists the class on NQ 09-24 at 57 and 51 minutes. Those rows give no class inputs or clock window. The general June 30 template uses instrument trading hours, bar-close calculation, Standard historical fills, one bar required to trade, five entries per direction and the native session-close exit configured at 1,800 seconds. The class rows give no overrides.
- **Needs:** Uses NinjaTrader ADX(14), Bollinger(2, 14), ADL() and daily Pivots. Pivots uses high, low and close from the primary intraday series. Its three zero arguments apply only to user-defined input values, and 20 sets the drawing width. ATR(14) appears on the chart only. The class uses the primary series and requires no custom indicator, secondary series or tick subscription for its bar-close rules.
- **Limits:** The March release discusses restricting entries to particular hours as a possible modification. The distributed source filters weekdays only. ADL adds each bar’s volume contribution to the preceding ADL value, starting from zero before the first bar. The amount of history loaded can change its threshold crossings.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy97.cs:29-49`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy97.cs:51-78`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Bollinger.cs:48-53`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Bollinger.cs:99-102`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Pivots.cs:90-98`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Pivots.cs:178-205`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Pivots.cs:311-321`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@ADL.cs:55-62`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@Pivots.cs:377-381`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:2-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:115-125`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:143-149`, `data/manifests/images.json:16589-16592`, `data/ocr/e53dfa8eadab292b87042d16400200e222bebea5f044bc938a7365f2f226031b.txt:3-8`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:188-192`, `strategies/strategy-81.md:24-32`, `strategies/strategy-81.md:49-56`, `strategies/strategy-81.md:65-74`, `content/ats-research/2024-07-26-the-future-of-automated-trading-is/index.md:217-222`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:98-103`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1-1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:122-123`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:53-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-67`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:103-105`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:220-220`, `forwardtest/strategy/strategy-81.md:14-22`, `independent-strategies/catalogue/strategy-81.md:106-112`.

**Files.** [`AutoStrategy97.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy97.cs). A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

28 rows of the author's own result sheets and posts name this class (18 backtest, 10 forward test), in 8 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 57 minute | 2024-01-01 to 2024-03-22 | $31,720 | 1.56 | -$8,720 | 70 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 99; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 99, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 99 |
| backtest | NQ | 51 minute | 2024-01-01 to 2024-03-22 | $30,255 | 1.53 | -$8,950 | 69 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 100; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 100, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 100 |
| backtest | NQ | 84 minute | 2024-01-01 to 2024-03-22 | $25,515 | 1.44 | -$8,905 | 63 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 101; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 101, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 101 |
| backtest | MNQ | 57 minute | 2024-01-01 to 2024-03-22 | $3,181 | 1.56 | -$876 | 70 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 102; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 102, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 102 |
| backtest | MNQ | 51 minute | 2024-01-01 to 2024-03-22 | $2,907 | 1.51 | -$894 | 69 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 103; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 103, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 103 |
| backtest | MNQ | 49 minute | 2024-01-01 to 2024-03-22 | $2,609 | 1.44 | -$878 | 70 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 104; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 104, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 104 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 21).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 3,271 | $256,980 | 0.46 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 57-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ProfitTargetFraction=0.035`, `TrailingStopFraction=0.0175`, `AdxPeriod=14`, `AdxThreshold=35.400000000041`, `AdxCrossLookback=1`, `BollingerStdDevs=2`, `BollingerPeriod=14`, `BollingerPivotCrossLookback=1`, `AdlThreshold=11980`, `AdlCrossLookback=1`.
- **To know before running it:** The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests). The Q3 portfolio template permits up to five entries per direction at one contract per entry.
- **Comparison with the author's class:** 13,055 identical trades on NQ, 57-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `BarsRequiredToTrade` 1, `EntriesPerDirection` 5 in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.33 against -0.06 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.41 against 0.03). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy97Optimized.cs`](../optimized-originals/AutoStrategy97Optimized.cs), labeled `AutoStrategy97Optimized`; its defaults are the settings for NQ and MNQ on 42-minute bars. ES and MES: 42-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (12230 trades), ES (11986 trades).
- **Changed from the reference set-up, NQ and MNQ:** `AdlThreshold` 11980 → 5985, `AdxThreshold` 35.400000000041 → 12.2, `BollingerPeriod` 14 → 7, `ProfitTargetFraction` 0.035 → 0.0625, `TrailingStopFraction` 0.0175 → 0.0325, bar period (minutes) 57 → 42.
- **Changed from the reference set-up, ES and MES:** `AdlThreshold` 11980 → 5985, `AdxThreshold` 35.400000000041 → 12.2, `BollingerPeriod` 14 → 7, `ProfitTargetFraction` 0.035 → 0.0625, `TrailingStopFraction` 0.0175 → 0.0325, bar period (minutes) 57 → 42.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 13,032 | $105 | 0.09 | −0.19 | 1.02 | $706,786 |
| Optimized (delivered) | NQ | 12,108 | $478 | 0.36 | 0.44 | 1.07 | $575,009 |
| Reference set-up | MNQ | 12,549 | $6 | 0.05 | −0.22 | 1.01 | $72,424 |
| Optimized (delivered) | MNQ | 11,592 | $42 | 0.31 | 0.42 | 1.06 | $59,627 |
| Reference set-up | ES | 12,261 | $69 | 0.11 | −0.08 | 1.02 | $380,560 |
| Optimized (delivered) | ES | 11,851 | $298 | 0.41 | 0.61 | 1.08 | $314,815 |
| Reference set-up | MES | 7,579 | −$17 | −0.24 | −0.23 | 0.96 | $39,122 |
| Optimized (delivered) | MES | 7,370 | $15 | 0.19 | 0.50 | 1.03 | $25,815 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **More than one contract at once:** every entry is one contract, but entries add up: the delivered settings held up to 12 on NQ, 12 on MNQ, 9 on ES, 13 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **Net result a day at one contract, reference set-up → delivered:** NQ $105 → $478 (Sharpe 0.09 → 0.36, since 2024 −0.19 → 0.44); MNQ $6 → $42 (Sharpe 0.05 → 0.31, since 2024 −0.22 → 0.42); ES $69 → $298 (Sharpe 0.11 → 0.41, since 2024 −0.08 → 0.61); MES −$17 → $15 (Sharpe −0.24 → 0.19, since 2024 −0.23 → 0.50).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $478 → $201; MNQ $42 → $8; ES $298 → $102; MES $15 → −$15.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 524%; MNQ 600%; ES 454%; MES 988%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $133,600, 2020 $145,655, 2021 $133,230, 2022 −$524,595, 2023 $533,862, 2024 $77,736, 2025 $354,492, 2026 $118,380; ES 2019 $97,815, 2020 −$18,260, 2021 $184,901, 2022 −$207,789, 2023 $161,583, 2024 $108,748, 2025 $250,788, 2026 $29,090.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $4,206,020, $478 a day); two thirds up to 2 ($8,410,271, $758 a day); most net result a day at 4 contracts ($16,815,829, $956 a day); participation limit: not met even by one contract (83.3% of the entries and 89.9% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $427,826, $42 a day); two thirds up to 2 ($855,643, $66 a day); most net result a day at 4 contracts ($1,711,302, $81 a day); participation limit: not met even by one contract (62.6% of the entries and 88.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $2,296,734, $298 a day); two thirds up to 4 ($9,184,095, $863 a day); most net result a day at 9 contracts ($20,658,306, $1,200 a day); participation limit: not met even by one contract (46.8% of the entries and 65.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $254,304, $15 a day); two thirds up to 1 ($254,304, $15 a day); most net result a day at 2 contracts ($508,461, $20 a day); participation limit: not met even by one contract (63.2% of the entries and 87.4% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1 not priced); ES: not even one contract (1 not priced).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.33 against −0.06 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.41 and 0.03): on NQ 0.53 over the whole history and 0.43 for 2024-26 (reference set-up: 0.30 and −0.14), on ES 0.32 and 0.37 (0.09 and −0.14), on MNQ 0.40 and 0.41 (0.20 and −0.16), on MES −0.02 and 0.22 (−0.30 and −0.31). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$112,111 together and 2023 to 2026 net $1,084,470. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$21,048 together and 2023 to 2026 net $103,533. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$12,536 together and 2024 to 2026 net $31,493. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.32 on NQ and 0.10 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.38 and 0.29 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.76. In 76% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Candidate `s1` scored 0.22. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.22. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.33. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.30 (the study's final choice, `s2`, on the same days 0.38, the reference set-up 0.06); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.32 (the study's final choice, `s2`, on the same days 0.38, the reference set-up 0.06); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.10 (the study's final choice, `s2`, on the same days 0.29, the reference set-up 0.00); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.10 (the study's final choice, `s2`, on the same days 0.29, the reference set-up 0.00). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.06) | $105 (0.09 / −0.19; $706,786; 0.08) | $6 (0.05 / −0.22; $72,424; 0.02) | $69 (0.11 / −0.08; $380,560; −0.02) | −$17 (−0.24 / −0.23; $39,122; −0.30) |
| `s1` (0.22) | $360 (0.28 / 0.32; $493,019; 0.39) | $34 (0.26 / 0.31; $51,437; 0.34) | $186 (0.26 / 0.34; $320,846; 0.18) | $3 (0.03 / 0.23; $24,810; −0.04) |
| `s1b` (0.22) | $345 (0.27 / 0.30; $491,412; 0.38) | $32 (0.25 / 0.29; $51,297; 0.33) | $194 (0.28 / 0.34; $318,788; 0.19) | $4 (0.05 / 0.23; $24,950; −0.02) |
| `s2` (0.33), delivered | $478 (0.36 / 0.44; $575,009; 0.48) | $42 (0.31 / 0.42; $59,627; 0.40) | $298 (0.41 / 0.61; $314,815; 0.34) | $15 (0.19 / 0.50; $25,815; 0.10) |

- Candidate `s1`, what differs from the delivered settings: `AdlThreshold` 5985 → 7980, `AdxThreshold` 12.2 → 23.800000000041, `BollingerPeriod` 7 → 9, `ProfitTargetFraction` 0.0625 → 0.05, `TrailingStopFraction` 0.0325 → 0.025 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `AdxPeriod` 14 → 9, `AdlThreshold` 5985 → 7980, `AdxThreshold` 12.2 → 35.400000000041, `BollingerPeriod` 7 → 9, `ProfitTargetFraction` 0.0625 → 0.05, `TrailingStopFraction` 0.0325 → 0.025 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: AdlThreshold=7980.0, AdxPeriod=14.0, AdxThreshold=23.800000000041, BollingerPeriod=9.0, ProfitTargetFraction=0.05, TrailingStopFraction=0.025, BarMinutes=42.0 (NQ); AdlThreshold=7980.0, AdxPeriod=14.0, AdxThreshold=23.800000000041, BollingerPeriod=9.0, ProfitTargetFraction=0.05, TrailingStopFraction=0.025, BarMinutes=42.0 (ES).
Bars: [42, 57, 72, 87] -> [22, 32, 42, 57] (lower edge, beyond it).

- AdlThreshold: NQ [3990, 5985, 7980], ES [3990, 5985, 7980] (lower edge, beyond it)
- AdxPeriod: NQ [14.0], ES [14.0] (refined: half-gaps (dropped: grid cap))
- AdxThreshold: NQ [0.6, 12.2, 23.8], ES [0.6, 12.2, 23.8] (lower edge, beyond it (a level between 0 and 100))
- BollingerPeriod: NQ [5, 7, 9], ES [5, 7, 9] (lower edge, beyond it)
- ProfitTargetFraction: NQ [0.05, 0.0625, 0.075], ES [0.05, 0.0625, 0.075] (upper edge, beyond it)
- TrailingStopFraction: NQ [0.025, 0.0325, 0.04], ES [0.025, 0.0325, 0.04] (upper edge, beyond it (a level between 0 and 1))

Sets per market per bar period: 243; per market: 972.

</details>

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 8, 9, 11, 12, 13, 14; corrected or answered since: 1, 14. The reviewer on the weight of the evidence (figures as they were on that day): Of 1,944/972 settings, the second grid had 648 distinct joint outcomes. ADL thresholds 3,990, 5,985 and 7,980 gave identical outcomes at the winner. Its neighborhood scored 0.47, overfitting was 76.6% and walk-forward 0.37/0.13. NQ lost $503,221 in 2022. Its best 5% supplied 448% of net. Doubled costs leave $365/$155 per mini day under separate exit pricing. Its percentage target and trailing stop also depend on a price sequence that one-minute bars cannot establish.


### `AutoStrategy101`

*Version:* the author's release.

AutoStrategy101 enters long when the previous bar’s running trading-day high is at or below an older double exponential moving average under NinjaTrader’s approximate comparison. It configures a parabolic stop at 0.75% of price.

- **Entry rule:** OnBarUpdate returns while CurrentBars[0] < BarsRequiredToTrade. Once the primary bar index reaches that threshold, an ApproxCompare result of zero or less for CurrentDayOHL().Values[1][1] against DEMA(14)[2] triggers the managed market entry EnterLong(). The high is the running high for the trading day of the bar one primary bar ago. The average is read two bars ago. The condition is tested on each eligible update without an explicit crossover or flat-position check. The class inherits its Calculate mode.
- **Exits:** In State.Configure, SetParabolicStop(CalculationMode.Percent, 0.0075) configures the managed parabolic stop for entries. The source specifies no profit target, explicit exit order, acceleration settings or session-close override.
- **Filters and limits:** The only explicit trading guard is CurrentBars[0] < BarsRequiredToTrade. The source has no clock window, weekday, direction switch or daily P&L limit. SetDefaults assigns IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() takes no quantity argument and delegates sizing to the strategy order quantity. The source sets no quantity and has no custom sizing rule.
- **Documented set-up:** On March 19, 2024 the author described a one-year Batch 3 optimization over bar periods of 1 to 90 minutes. The AutoStrategy 101 table shows NQ 03-24 and lists a 57-minute period first. The source hard-codes DEMA(14) and a 0.0075 parabolic-stop fraction. The post suggests researching the 8 p.m. and 2 a.m. entry hours without specifying a time zone or implementing an entry window.
- **Needs:** The class calls NinjaTrader’s CurrentDayOHL and DEMA indicators on the primary series and adds both to the chart. CurrentDayOHL accumulates the high for the trading day on intraday bars. It uses ApproxCompare and the managed parabolic stop. It adds no data series and makes no tick-data request.
- **Limits:** The 57-minute value is a displayed test row. The post does not designate a single production period or publish a session template for this class. Order acceptance and session-close behavior depend on inherited NinjaTrader settings.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-81.md:18-32`, `strategies/strategy-81.md:49-56`, `strategies/strategy-81.md:65-74`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:2-5`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-125`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:153-161`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:188-194`, `data/ocr/69ebc41d41a3bb9371d615ff76727848cc45436da6240516404f2033a2036efb.txt:1-11`, `forwardtest/strategy/strategy-81.md:2-9`, `forwardtest/strategy/strategy-81.md:18-22`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs:17-31`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs:34-54`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs:57-68`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@CurrentDayOHL.cs:83-104`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@CurrentDayOHL.cs:118-123`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@DEMA.cs:30-36`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@DEMA.cs:50-59`.

**Files.** [`AutoStrategy101.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy101.cs), [`@CurrentDayOHL.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@CurrentDayOHL.cs), [`@DEMA.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@DEMA.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 818 | $28,940 | 0.23 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 57-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ParabolicStopFraction=0.0075`, `DemaPeriod=14`, `DayHighBarsAgo=1`, `DemaBarsAgo=2`.
- **Comparison with the author's class:** 787 identical trades on NQ, 57-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.78 against 0.05 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.84 against 0.06). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy101Optimized.cs`](../optimized-originals/AutoStrategy101Optimized.cs), labeled `AutoStrategy101Optimized`; its defaults are the settings for NQ and MNQ on 68-minute bars. ES and MES: 68-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (1127 trades), ES (1064 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DayHighBarsAgo` 1 → 0, `DemaBarsAgo` 2 → 4, `DemaPeriod` 14 → 30, `ParabolicStopFraction` 0.0075 → 0.0069, bar period (minutes) 57 → 68.
- **Changed from the reference set-up, ES and MES:** `DayHighBarsAgo` 1 → 0, `DemaBarsAgo` 2 → 4, `DemaPeriod` 14 → 30, `ParabolicStopFraction` 0.0075 → 0.0069, bar period (minutes) 57 → 68.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 780 | $50 | 0.48 | 0.02 | 1.16 | $44,975 |
| Optimized (delivered) | NQ | 1,118 | $141 | 0.94 | 1.18 | 1.33 | $41,509 |
| Reference set-up | MNQ | 735 | $6 | 0.57 | 0.13 | 1.19 | $4,119 |
| Optimized (delivered) | MNQ | 1,059 | $13 | 0.87 | 1.18 | 1.30 | $5,023 |
| Reference set-up | ES | 782 | $14 | 0.23 | −0.15 | 1.07 | $42,185 |
| Optimized (delivered) | ES | 1,055 | $56 | 0.67 | 1.33 | 1.22 | $43,818 |
| Reference set-up | MES | 515 | −$0.2 | −0.03 | −0.22 | 0.99 | $3,958 |
| Optimized (delivered) | MES | 683 | $5 | 0.55 | 1.23 | 1.18 | $4,795 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $50 → $141 (Sharpe 0.48 → 0.94, since 2024 0.02 → 1.18); MNQ $6 → $13 (Sharpe 0.57 → 0.87, since 2024 0.13 → 1.18); ES $14 → $56 (Sharpe 0.23 → 0.67, since 2024 −0.15 → 1.33); MES −$0.2 → $5 (Sharpe −0.03 → 0.55, since 2024 −0.22 → 1.23).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $141 → $118; MNQ $13 → $10; ES $56 → $39; MES $5 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 198%; MNQ 212%; ES 269%; MES 341%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $13,503, 2020 $54,526, 2021 $13,855, 2022 $4,825, 2023 $18,128, 2024 $36,716, 2025 $80,943, 2026 $63,635; ES 2019 $5,932, 2020 $19,651, 2021 $2,212, 2022 −$10,215, 2023 −$13,232, 2024 $17,164, 2025 $49,716, 2026 $42,684.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 64: 0.60, 66: 0.65, **68: 0.96**, 70: 0.92, 72: 0.67 (mean 0.76; the five side by side 0.80, mean correlation of their daily results 0.89; 1% of their entries and 70% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 64: 0.67, 66: 0.66, **68: 0.73**, 70: 0.62, 72: 0.64 (mean 0.66; the five side by side 0.70, mean correlation of their daily results 0.89; 1% of their entries and 71% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $1,425,828, $380 a day); two thirds up to 11 ($5,228,643, $1,058 a day); most net result a day at 31 contracts ($14,752,878, $1,644 a day); participation limit: not met even by one contract (91.7% of the entries and 48.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $144,561, $37 a day); two thirds up to 16 ($771,085, $142 a day); most net result a day at 46 contracts ($2,219,067, $224 a day); participation limit: not met even by one contract (71.4% of the entries and 31.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $799,932, $153 a day); two thirds up to 13 ($3,462,458, $495 a day); most net result a day at 37 contracts ($9,845,256, $780 a day); participation limit: not met even by one contract (62.3% of the entries and 5.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $61,229, $10 a day); two thirds up to 8 ($244,616, $29 a day); most net result a day at 20 contracts ($610,882, $41 a day); participation limit: not met even by one contract (72.6% of the entries and 14.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 1 contract (the last step of the tested ladder before one that is late or cannot be priced in full; 1.4% late there; 82% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($138 a day, Sharpe 0.95), two thirds up to 1 ($138 a day, Sharpe 0.95); ES: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.1% late there; 96% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($202 a day, Sharpe 0.61), two thirds up to 6 ($295 a day, Sharpe 0.60).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.78 against 0.05 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.84 and 0.06): on NQ 0.88 over the whole history and 1.03 for 2024-26 (reference set-up: 0.51 and −0.15), on ES 0.43 and 1.03 (0.30 and −0.42), on MNQ 0.77 and 1.00 (0.63 and 0.01), on MES 0.17 and 0.91 (−0.01 and −0.47). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$3,283 together and 2024 to 2026 net $10,072. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.54 on NQ and 0.27 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.87 and 0.42 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.82. In 82% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DemaPeriod` 30 (the largest value tested).
- Candidate `s1` scored 0.56. It is the study's choice over the whole grid.
- Candidate `s2` (delivered) scored 0.78. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.62 (the study's final choice, `s2`, on the same days 0.87, the reference set-up 0.38); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.54 (the study's final choice, `s2`, on the same days 0.87, the reference set-up 0.38); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.40 (the study's final choice, `s2`, on the same days 0.42, the reference set-up −0.01); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.27 (the study's final choice, `s2`, on the same days 0.42, the reference set-up −0.01). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.05) | $50 (0.48 / 0.02; $44,975; 0.18) | $6 (0.57 / 0.13; $4,119; 0.32) | $14 (0.23 / −0.15; $42,185; −0.06) | −$0.2 (−0.03 / −0.22; $3,958; −0.24) |
| `s1` (0.56) | $105 (0.75 / 1.23; $62,441; 0.86) | $11 (0.80 / 1.30; $5,360; 0.90) | $27 (0.36 / 1.00; $62,801; 0.43) | $0.2 (0.02 / 0.78; $6,742; 0.06) |
| `s2` (0.78), delivered | $141 (0.94 / 1.18; $41,509; 0.96) | $13 (0.87 / 1.18; $5,023; 0.88) | $56 (0.67 / 1.33; $43,818; 0.73) | $5 (0.55 / 1.23; $4,795; 0.54) |

- Candidate `s1`, what differs from the delivered settings: `DemaPeriod` 30 → 20, bar period (minutes) 68 → 79 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1890 sets per market.

First-grid choice: DayHighBarsAgo=0.0, DemaBarsAgo=4.0, DemaPeriod=20.0, ParabolicStopFraction=0.0069, BarMinutes=79.0 (NQ); DayHighBarsAgo=0.0, DemaBarsAgo=4.0, DemaPeriod=20.0, ParabolicStopFraction=0.0069, BarMinutes=79.0 (ES).
Bars: [35, 46, 57, 68, 79] -> [68, 79, 99, 119] (upper edge, beyond it).

- DayHighBarsAgo: NQ [0], ES [0] (fixed at the chosen value: there is no valid value beyond the edge)
- DemaBarsAgo: NQ [4, 5, 6], ES [4, 5, 6] (upper edge, beyond it)
- DemaPeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)
- ParabolicStopFraction: NQ [0.00675, 0.0069, 0.00705], ES [0.00675, 0.0069, 0.00705] (refined: half-gaps)

Sets per market per bar period: 27; per market: 108.

</details>

- **Independent review** ([b06](../optimized-originals/reviews/b06.md), 2026-11-30 23:20; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 12, 14; corrected or answered since: 14. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,890 settings the neighborhood scores 0.74 and annual selection +0.51/+0.15. Seven/six years were profitable. Concentration is 237%/468% and doubled costs leave $84/$11. The long-only rule held 69%/77% of trades over ten hours. No market passes one-contract participation.


### `AutoStrategy94`

*Version:* the author's release.

AutoStrategy94 buys when the current 14-bar Forecast Oscillator is at or below 0.016 on four specified weekdays. A profit target, a trailing stop and an exit window measured from the session end manage the long position.

- **Entry rule:** On a primary bar update, once CurrentBars[0] is at least BarsRequiredToTrade, the strategy compares FOSC(14)[0] with 0.016 using ApproxCompare. A comparison result at or below zero on Monday, Tuesday, Thursday or Friday calls EnterLong() for a market entry. The condition can fire on successive qualifying bars. The published Q3 template calculates on bar close.
- **Exits:** SetProfitTarget(CalculationMode.Percent, 0.03) configures a 3% profit-target limit order and SetTrailStop(CalculationMode.Percent, 0.015) configures a trailing stop-market order at a distance of 1.5%. On initialization of the session iterator and on each first bar of a session, the strategy sets the timed exit start 105 minutes before the actual session end and the end 60 minutes after the start. On Tuesday, Wednesday, Thursday or Friday, a bar timestamp strictly after the start and at or before the end calls ExitLong() for a market exit. The entry check precedes this independent exit check, so both may issue calls on the same bar. The Q3 template also enables NinjaTrader’s session-close exit.
- **Filters and limits:** The weekday tests use the calendar date of Times[0][0]. Monday permits an entry without a timed exit, and Wednesday permits a timed exit without an entry. The class sets IncludeTradeHistoryInBacktest=false, IsInstantiatedOnEachOptimizationIteration=true, MaximumBarsLookBack=MaximumBarsLookBack.TwoHundredFiftySix and SupportsOptimizationGraph=false.
- **Size:** EnterLong() supplies no explicit quantity. The Q3 2024 portfolio used one contract per entry and its common template allowed five entries per direction. A position could accumulate more than one contract under that template.
- **Documented set-up:** The March 19, 2024 release reports a one-year backtest varying the bar period from 1 through 90 minutes. For the July 7 start of Q3 forward testing, the sheet lists NQ 09-24 on 75-minute, 81-minute and 750-tick bars with no class parameter or fixed clock window specified. On August 26 the author discussed all three. The June 30 portfolio template required one bar, allowed five entries per direction and enabled the session-close exit with a setting of 1,800 seconds. The example used the instrument’s trading hours, bar-close calculation and Standard historical fills. The timed exit in the class always depends on the selected trading-hours session.
- **Needs:** The strategy uses NinjaTrader’s Forecast Oscillator (FOSC) and SessionIterator on the primary series. FOSC calls the platform’s Time Series Forecast (TSF) indicator. The minute setups use only minute bars. The separate 750-tick setup requires tick data.
- **Limits:** A bar must land inside the timed exit window for the market-exit call to occur. The code reads the session end from the primary series. Changing the trading-hours template can move the exit window. The Q3 post presents the native settings as a portfolio default, using Strategy83c as the example. On the Central-time test machine, bars from 23:00 to midnight have the previous calendar date relative to Eastern time.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy94.cs:28-56`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy94.cs:60-88`, `downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Indicators/@FOSC.cs:46-72`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:22-31`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:113-129`, `content/newsletter/2024-03-19-is-there-a-day-trading-escape-velocity/index.md:188-192`, `content/ats-research/2024-07-26-the-future-of-automated-trading-is/index.md:217-222`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:124-126`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:53-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-67`, `content/the-mudder-report/2024-08-26-the-mudder-report-q3-forward-test-cc2/index.md:63-69`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:217-219`, `strategies/strategy-81.md:20-32`, `strategies/strategy-81.md:49-56`, `forwardtest/strategy/strategy-81.md:12-22`.

**Files.** [`AutoStrategy94.cs`](../../downloads/gdrive/strategy-81-aibactch3__1dHqzwpKC10AVYwh0oo6uJpTh2baJ-qEN/src/Strategies/AutoStrategy94.cs).

**The author's published back-tests and sheets.**

11 rows of the author's own result sheets and posts name this class (11 forward test), in 5 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ |  |  | $39,230 |  |  | 296 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf`; the same result in `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ |  | 2023-01-01 to 2024-05-24 | $30,590 |  |  | 160 | `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx`, sheet "Sheet1", row 342 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (2 of 3).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 4,039 | $55,565 | 0.10 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 81-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ExitStartOffsetMinutes=-105`, `ExitWindowMinutes=60`, `ProfitTargetFraction=0.03`, `TrailStopFraction=0.015`, `FoscPeriod=14`, `FoscThreshold=0.016`.
- **To know before running it:** Q3 2024 common template allows five entries per direction, one contract per entry. Timed exits use the active trading-hours template. The start is exclusive and the end is inclusive.
- **Comparison with the author's class:** 9,869 identical trades on NQ, 81-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `BarsRequiredToTrade` 1, `EntriesPerDirection` 5, `ExitOnSessionCloseSeconds` 1800 in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.10 against -0.46 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.17 against -0.35). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`AutoStrategy94Optimized.cs`](../optimized-originals/AutoStrategy94Optimized.cs), labeled `AutoStrategy94Optimized`; its defaults are the settings for NQ and MNQ on 72-minute bars. ES and MES: 72-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (9633 trades), ES (9531 trades).
- **Changed from the reference set-up, NQ and MNQ:** `ExitStartOffsetMinutes` -105 → -75, `ExitWindowMinutes` 60 → 75, `FoscPeriod` 14 → 7, `ProfitTargetFraction` 0.03 → 0.025, `TrailStopFraction` 0.015 → 0.025, bar period (minutes) 81 → 72.
- **Changed from the reference set-up, ES and MES:** `ExitStartOffsetMinutes` -105 → -75, `ExitWindowMinutes` 60 → 75, `FoscPeriod` 14 → 7, `ProfitTargetFraction` 0.03 → 0.025, `TrailStopFraction` 0.015 → 0.025, bar period (minutes) 81 → 72.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 9,840 | −$197 | −0.24 | −0.59 | 0.96 | $763,125 |
| Optimized (delivered) | NQ | 9,539 | $243 | 0.23 | 0.09 | 1.04 | $459,478 |
| Reference set-up | MNQ | 9,406 | −$26 | −0.31 | −0.66 | 0.95 | $80,798 |
| Optimized (delivered) | MNQ | 9,115 | $21 | 0.20 | 0.07 | 1.04 | $48,238 |
| Reference set-up | ES | 9,597 | $45 | 0.10 | −0.23 | 1.02 | $266,403 |
| Optimized (delivered) | ES | 9,440 | $214 | 0.37 | 0.37 | 1.07 | $245,473 |
| Reference set-up | MES | 5,959 | −$17 | −0.32 | −0.41 | 0.95 | $34,098 |
| Optimized (delivered) | MES | 5,879 | $6 | 0.09 | 0.25 | 1.02 | $23,569 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **More than one contract at once:** every entry is one contract, but entries add up: the delivered settings held up to 5 on NQ, 5 on MNQ, 5 on ES, 5 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **Net result a day at one contract, reference set-up → delivered:** NQ −$197 → $243 (Sharpe −0.24 → 0.23, since 2024 −0.59 → 0.09); MNQ −$26 → $21 (Sharpe −0.31 → 0.20, since 2024 −0.66 → 0.07); ES $45 → $214 (Sharpe 0.10 → 0.37, since 2024 −0.23 → 0.37); MES −$17 → $6 (Sharpe −0.32 → 0.09, since 2024 −0.41 → 0.25).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $243 → $23; MNQ $21 → −$5; ES $214 → $56; MES $6 → −$18.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 777%; MNQ 891%; ES 485%; MES 1867%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $39,792, 2020 $137,198, 2021 $178,677, 2022 −$392,479, 2023 $439,102, 2024 $98,123, 2025 −$50,288, 2026 $43,609; ES 2019 $41,951, 2020 $31,295, 2021 $168,549, 2022 −$150,192, 2023 $164,601, 2024 $112,803, 2025 −$31,777, 2026 $99,006.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $3,375,291, $243 a day); two thirds up to 2 ($6,753,021, $337 a day); most net result a day at 2 contracts ($6,753,021, $337 a day); participation limit: not met even by one contract (82.0% of the entries and 94.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $343,077, $21 a day); two thirds up to 2 ($686,330, $30 a day); most net result a day at 2 contracts ($686,330, $30 a day); participation limit: not met even by one contract (58.1% of the entries and 94.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $1,839,452, $214 a day); two thirds up to 4 ($7,360,203, $602 a day); most net result a day at 8 contracts ($14,724,412, $780 a day); participation limit: not met even by one contract (42.2% of the entries and 90.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $206,768, $6 a day); two thirds up to 1 ($206,768, $6 a day); most net result a day at 1 contract ($206,768, $6 a day); participation limit: not met even by one contract (61.4% of the entries and 96.6% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 1 contract (the last step of the tested ladder before one that is late or cannot be priced in full; 4.0% late there; 89% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($297 a day, Sharpe 0.30), two thirds up to 1 ($297 a day, Sharpe 0.30); ES: at least nine tenths of the executed exits on time up to 10 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.8% late there; 96% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 8 ($1,682 a day, Sharpe 0.37), two thirds up to 10 ($2,007 a day, Sharpe 0.35).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.10 against −0.46 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.17 and −0.35): on NQ 0.33 over the whole history and 0.00 for 2024-26 (reference set-up: −0.08 and −0.76), on ES 0.25 and 0.11 (0.02 and −0.57), on MNQ 0.24 and −0.01 (−0.21 and −0.83), on MES −0.11 and −0.04 (−0.52 and −0.75). **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$8,416 together and 2023 to 2026 net $50,034. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$4,534 together and 2024 to 2026 net $12,341. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.05 on NQ and 0.06 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.21 and 0.21 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `ExitStartOffsetMinutes` -75 (the largest value tested).
- Candidate `s1` scored −0.18. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.18. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.10. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.05 (the study's final choice, `s2`, on the same days 0.21, the reference set-up −0.24); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.05 (the study's final choice, `s2`, on the same days 0.21, the reference set-up −0.24); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.18 (the study's final choice, `s2`, on the same days 0.21, the reference set-up −0.06); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.06 (the study's final choice, `s2`, on the same days 0.21, the reference set-up −0.06). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.46) | −$197 (−0.24 / −0.59; $763,125; −0.42) | −$26 (−0.31 / −0.66; $80,798; −0.52) | $45 (0.10 / −0.23; $266,403; −0.28) | −$17 (−0.32 / −0.41; $34,098; −0.64) |
| `s1` (-0.18) | −$152 (−0.15 / −0.43; $759,156; −0.25) | −$21 (−0.21 / −0.46; $80,208; −0.33) | $166 (0.31 / 0.25; $222,031; 0.08) | $1 (0.01 / 0.09; $23,814; −0.23) |
| `s1b` (-0.18) | −$175 (−0.18 / −0.47; $777,686; −0.28) | −$22 (−0.22 / −0.49; $81,062; −0.35) | $183 (0.34 / 0.26; $216,751; 0.11) | $3 (0.05 / 0.12; $23,117; −0.19) |
| `s2` (0.10), delivered | $243 (0.23 / 0.09; $459,478; 0.17) | $21 (0.20 / 0.07; $48,238; 0.11) | $214 (0.37 / 0.37; $245,473; 0.18) | $6 (0.09 / 0.25; $23,569; −0.08) |

- Candidate `s1`, what differs from the delivered settings: `FoscPeriod` 7 → 9, `ProfitTargetFraction` 0.025 → 0.03, `TrailStopFraction` 0.025 → 0.02, bar period (minutes) 72 → 75 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `ExitWindowMinutes` 75 → 60, `FoscPeriod` 7 → 9, `FoscThreshold` 0.016 → 0.01, `ProfitTargetFraction` 0.025 → 0.03, `TrailStopFraction` 0.025 → 0.02, bar period (minutes) 72 → 75 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: ExitStartOffsetMinutes=-75.0, ExitWindowMinutes=75.0, FoscPeriod=9.0, FoscThreshold=0.016, ProfitTargetFraction=0.03, TrailStopFraction=0.02, BarMinutes=75.0 (NQ); ExitStartOffsetMinutes=-75.0, ExitWindowMinutes=75.0, FoscPeriod=9.0, FoscThreshold=0.016, ProfitTargetFraction=0.03, TrailStopFraction=0.02, BarMinutes=75.0 (ES).
Bars: [69, 75, 81, 87] -> [69, 72, 75, 78, 81] (refined: half-gaps (neighbours and midpoints)).

- ExitStartOffsetMinutes: NQ [-75], ES [-75] (fixed at the chosen value: there is no valid value beyond the edge)
- ExitWindowMinutes: NQ [75], ES [75] (fixed at the chosen value: there is no valid value beyond the edge)
- FoscPeriod: NQ [5, 7, 9], ES [5, 7, 9] (lower edge, beyond it)
- FoscThreshold: NQ [0.013, 0.016, 0.019], ES [0.013, 0.016, 0.019] (refined: half-gaps)
- ProfitTargetFraction: NQ [0.025, 0.03, 0.035], ES [0.025, 0.03, 0.035] (refined: half-gaps)
- TrailStopFraction: NQ [0.02, 0.025, 0.03], ES [0.02, 0.025, 0.03] (upper edge, beyond it (a level between 0 and 1))

Sets per market per bar period: 81; per market: 405.

</details>

- **Independent review** ([b08](../optimized-originals/reviews/b08.md), 2026-12-01 01:36; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 6, 8, 11, 12, 13; corrected or answered since: 3, 6, 13. The reviewer on the weight of the evidence (figures as they were on that day): The 1,944 settings yielded 1,539 distinct outcomes per mini. Delivered s1b’s neighborhood scored −0.011, walk-forward −0.33/−0.21. Its four-market lead over s1 was **0.00359**. NQ lost in all three years since 2024. ES’s best 5% supplied 476%. Only ES remains positive at doubled costs, +$76/day before grouping simultaneous orders.


### `Strategy81Long`

*Version:* the author's release.

The strategy buys when block volume qualifies, the MACD-line double stochastic is low and the stochastic for the applicable entry signal is rising. The four named long signals use different ages of block volume and share three crossover exits.

- **Entry rule:** On a primary bar close before 11:30:00 platform time, every entry requires the current double stochastic of MACD.Default to be strictly below DSLong. Long0 requires block volume on the just-closed bar to be at least BlockVolumeLong and the K line of the double stochastic of MACD.Diff to be rising. Long1, Long2 and Long3 each require the K line of the double stochastic of MACD.Default to be rising and block volume at least BlockVolumeLong on the bar one, two or three bars ago, respectively. Each qualifying branch submits its own EnterLong market order with the corresponding signal name.
- **Exits:** On a primary bar close, any one of three CrossAbove tests with a one-bar lookback triggers an ExitLong market order for each matching entry name and its configured quantity. The crosses are MACD.Default above MACD.Avg, LinReg above VWMA, and the double stochastic of MACD.Default above 10. The exit tests have no time restriction. Long0’s exit is evaluated after its entry and before the other entries. The three other exits follow the other entries. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class places no fixed stop or profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The strategy returns on secondary-series updates and while CurrentBars[0] < 3, in addition to BarsRequiredToTrade=1. Entries are eligible from midnight up to the exclusive 11:30 cutoff wherever the trading-hours template supplies bars. The code has no weekday or minimum start-hour filter.
- **Size:** QuantityLong0=1, QuantityLong1=1, QuantityLong2=1 and QuantityLong3=1. Each entry and its associated exit use the relevant quantity. EntriesPerDirection=20 and EntryHandling=EntryHandling.AllEntries permit repeated long entries. The source has no flat-position requirement.
- **Documented set-up:** The April 3 release illustrates block volume on a 30-minute NQ chart and gives a weighted example allocating five contracts to Long2. Its Analyzer screen shows NQ 06-24 Last, a 22-minute selection, DSLong at 20 and BlockVolumeLong at 101 for March 19, 2023 through April 3, 2024. The screen labels the strategy Strategy82Long. The May 6, 2024 Q2 portfolio sheet lists this class on 7-, 17-, 18-, 26-, 61- and 64-minute NQ bars for January 1 through March 22, 2024. All listed rows use DSLong=20, BlockVolumeLong=100, QuantityLong0=1, QuantityLong1=1, QuantityLong2=1 and QuantityLong3=1. The May 17 trade-statistics workbook repeats those rows, including two for 26 minutes. The September 15 update links the same Q2 setup. No separate session window is given for those rows. On the author's Eastern backtest clock, the source permits entries from midnight up to 11:30. In Central time that interval starts at 23:00 the previous day and ends just before 10:30.
- **Needs:** The downloaded strategy configures an NQ 06-24 one-tick Last series. The bundled BlockVolume sums Last-tick volume from transactions of at least 100 contracts. MACD uses periods of 12, 26 and 9. Two instances of the bundled DoubleStochasticsinput use period 10 on MACD.Diff and MACD.Default, respectively. LinReg and VWMA both use 14 periods on Close. Historical runs need tick data for the added series.
- **Limits:** The source evaluates each branch independently, so several signals can submit on one bar. The entry cutoff does not flatten positions. On a Central platform the reference applies its cutoff at 11:30 Central. The two 26-minute sheet rows list the same six inputs and different results. The source does not say what explains that difference.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:2-5`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:93-103`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:115-128`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:158-164`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:184-190`, `strategies/strategy-81.md:54-66`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:39-70`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:72-94`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:97-121`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:122-147`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:149-173`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs:175-210`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/DoubleStochasticsinput.cs:33-69`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/DoubleStochasticsinput.cs:72-108`, `content/newsletter/2024-05-06-q2-2024-backtest-portfolio/index.md:139-143`, `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/sheets/01-3-m.csv:122-128`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:103-106`, `forwardtest/strategy/strategy-81.md:20-23`, `content/strategy-descriptions/2024-04-03-automated-trading-strategy-81/index.md:154-158`, `data/ocr/01df26b7dcd0805e4fb1d6bc8a4b94aaf6e20ca1f45a8e8389a05e478e7405a5.txt:3-19`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:2-5`, `content/ats-research/2024-05-17-strategies-with-the-best-entry-and/index.md:134-134`, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/sheets/01-3-m.csv:122-128`, `downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@BlockVolume.cs:49-65`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:230-230`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:127-128`.

**Files.** [`Strategy81Long.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Strategies/Strategy81Long.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/DoubleStochasticsinput.cs), [`@BlockVolume.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@BlockVolume.cs), [`@EMA.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@EMA.cs), [`@LinReg.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@LinReg.cs), [`@MACD.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@MACD.cs), [`@MAX.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@MIN.cs), [`@SUM.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@SUM.cs), [`@VWMA.cs`](../../downloads/gdrive/strategy81-long__1UYyto8la1i5EIERAfzPIKl0C123dQGNq/src/Indicators/@VWMA.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

21 rows of the author's own result sheets and posts name this class (21 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 7 minute | 2024-01-01 to 2024-03-22 | $16,760 | 10.21 | -$1,820 | 38 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 124; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 124, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 124 |
| backtest | NQ | 26 minute | 2024-01-01 to 2024-03-22 | $14,200 | 5.11 | -$3,455 | 20 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 129; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 129, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 129 |
| backtest | NQ | 64 minute | 2024-01-01 to 2024-03-22 | $12,480 | 6.21 | -$2,395 | 12 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 126; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 126, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 126 |
| backtest | NQ | 61 minute | 2024-01-01 to 2024-03-22 | $12,060 | 87.14 | -$140 | 8 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 123; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 123, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 123 |
| backtest | NQ | 18 minute | 2024-01-01 to 2024-03-22 | $10,025 | 9.08 | -$1,240 | 21 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 125; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 125, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 125 |
| backtest | NQ | 17 minute | 2024-01-01 to 2024-03-22 | $7,060 | 6.06 | -$1,395 | 22 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 127; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 127, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 127 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 18).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 22 | 2019-01-01 to 2026-11-13 | 146 | -$44,595 | -0.36 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-24`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 26-minute bars; `DSLong=20`, `BlockVolumeLong=100`, `QuantityLong0=1`, `QuantityLong1=1`, `QuantityLong2=1`, `QuantityLong3=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `EntryCutoffHour=11`, `EntryCutoffMinute=30`, `EntryCutoffSecond=0`, `ExitCrossLookback=1`, `ExitStochLevel=10`, `BlockTradeMinimumSize=100`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `MacdDiffStochPeriod=10`, `MacdLineStochPeriod=10`, `LinRegPeriod=14`, `VwmaPeriod=14`, `Long0BlockBarsAgo=0`, `Long1BlockBarsAgo=1`, `Long2BlockBarsAgo=2`, `Long3BlockBarsAgo=3`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: BlockVolume requires a same-instrument one-tick Last series. Uses the author's indicator DoubleStochasticsinput. The replica uses 00:00–11:30 Central. The author's Eastern rule converts to 23:00–10:30 Central across midnight. Multiple one-contract entries can accumulate under EntriesPerDirection=20.
- **Comparison with the author's class:** 135 identical trades on NQ, 26-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.85 against -0.23 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.40 against -0.31). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-11-26 or later:** the delivered version makes 57 on NQ and 301 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy81LongOptimized.cs`](../optimized-originals/Strategy81LongOptimized.cs), labeled `Strategy81LongOptimized`; its defaults are the settings for NQ and MNQ on 35-minute bars. ES and MES: 35-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (57 trades), ES (301 trades).
- **Changed from the reference set-up, NQ and MNQ:** `BlockTradeMinimumSize` 100 → 140, `EntryCutoffHour` 11 → 9, `MacdLineStochPeriod` 10 → 18, bar period (minutes) 26 → 35.
- **Changed from the reference set-up, ES and MES:** `BlockTradeMinimumSize` 100 → 140, `EntryCutoffHour` 11 → 9, `MacdLineStochPeriod` 10 → 18, bar period (minutes) 26 → 35.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 135 | −$30 | −0.50 | −0.83 | 0.56 | $65,100 |
| Optimized (delivered) | NQ | 57 | $34 | 1.18 | 1.96 | 11.81 | $2,795 |
| Reference set-up | MNQ | 196 | −$4 | −0.33 | −0.53 | 0.67 | $9,723 |
| Optimized (delivered) | MNQ | 74 | $1 | 0.32 | 0.52 | 1.57 | $1,145 |
| Reference set-up | ES | 423 | $2 | 0.05 | 0.08 | 1.04 | $36,684 |
| Optimized (delivered) | ES | 301 | $36 | 0.86 | 1.43 | 2.31 | $18,157 |
| Reference set-up | MES | 176 | $1 | 0.16 | 0.21 | 1.14 | $2,184 |
| Optimized (delivered) | MES | 88 | $1 | 0.29 | 0.37 | 1.34 | $682 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **More than one contract at once:** every entry is one contract, but entries add up: the delivered settings held up to 6 on NQ, 5 on MNQ, 10 on ES, 6 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **Net result a day at one contract, reference set-up → delivered:** NQ −$30 → $34 (Sharpe −0.50 → 1.18, since 2024 −0.83 → 1.96); MNQ −$4 → $1 (Sharpe −0.33 → 0.32, since 2024 −0.53 → 0.52); ES $2 → $36 (Sharpe 0.05 → 0.86, since 2024 0.08 → 1.43); MES $1 → $1 (Sharpe 0.16 → 0.29, since 2024 0.21 → 0.37).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $34 → $33; MNQ $1 → $1; ES $36 → $31; MES $1 → $0.3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 19%; MNQ 91%; ES 49%; MES 116%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $0, 2026 $69,377; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $318, 2026 $72,331.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 33: 1.13, 34: 1.16, **35: 1.49**, 36: 1.42, 37: 1.34 (mean 1.31; the five side by side 1.50, mean correlation of their daily results 0.70; 0% of their entries and 2% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 33: 0.87, 34: 0.49, **35: 1.30**, 36: 1.39, 37: 1.37 (mean 1.08; the five side by side 1.21, mean correlation of their daily results 0.69; 3% of their entries and 12% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 35 contracts (capital about $2,897,660, $969 a day); two thirds up to 150 or more (the largest size searched) ($11,050,280, $2,912 a day); the net result a day still grows at 150 contracts, the largest size searched ($11,050,280, $2,912 a day); participation limit: not met even by one contract (57.9% of the entries and 52.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $29,688, $3 a day); two thirds up to 17 ($167,616, $12 a day); most net result a day at 50 contracts ($492,153, $18 a day); participation limit: up to 1 contract (2.7% of the entries and 9.5% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $780,207, $193 a day); two thirds up to 38 ($4,818,660, $878 a day); most net result a day at 109 contracts ($13,552,600, $1,382 a day); participation limit: not met even by one contract (17.9% of the entries and 22.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $13,308, $1 a day); two thirds up to 7 ($46,666, $3 a day); most net result a day at 16 contracts ($107,007, $4 a day); participation limit: not met even by one contract (13.6% of the entries and 14.8% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-11-26 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.1% late there; 96% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 6 ($187 a day, Sharpe 1.23), two thirds up to 6 ($187 a day, Sharpe 1.23); ES: at least nine tenths of the executed exits on time up to 25 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.2% late there; 94% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 20 ($604 a day, Sharpe 0.78), two thirds up to 25 ($723 a day, Sharpe 0.75).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.85 against −0.23 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.40 and −0.31): on NQ 1.12 over the whole history and 1.87 for 2024-26 (reference set-up: −0.54 and −0.90), on ES 0.98 and 1.63 (0.07 and 0.12), on MNQ 0.29 and 0.47 (−0.32 and −0.52), on MES 0.20 and 0.26 (0.11 and 0.14). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.56. In 56% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half). **All of its trades fall on 2025-11-26 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Candidate `s1` scored 0.52. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.62. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1a` scored 0.33. It was the first study's choice before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s1d` scored 0.12. It was the first study's second candidate before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s2` (delivered) scored 0.85. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- The author's window in Eastern time is 23:00 to 10:30 Central across midnight; the reference set-up allows 00:00 to 11:30, and no setting of the grid begins before midnight. The comparison of the faster study copy with the class covers 162 of 162 sets on NQ and 96 of 162 on ES: daily results, fills and trades equal, holding minutes (by at most 1.6) and excursion totals not. The 22-minute period of the earlier test is borrowed from the author's screen of Strategy82Long (block threshold 101).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.23) | −$30 (−0.50 / −0.83; $65,100; −0.72) | −$4 (−0.33 / −0.53; $9,723; −0.42) | $2 (0.05 / 0.08; $36,684; 0.10) | $1 (0.16 / 0.21; $2,184; 0.12) |
| `s1` (0.52) | $22 (1.03 / 1.70; $4,365; 1.31) | −$0.3 (−0.10 / −0.15; $1,555; −0.11) | $22 (0.51 / 0.85; $17,839; 0.84) | $0.4 (0.14 / 0.19; $714; 0.04) |
| `s1a` (0.33) | $13 (0.25 / 0.42; $33,776; 0.26) | −$2 (−0.15 / −0.25; $10,340; −0.05) | $44 (0.77 / 1.27; $17,714; 1.03) | $0.5 (0.10 / 0.13; $2,112; 0.10) |
| `s1b` (0.62) | $19 (1.02 / 1.69; $4,365; 1.38) | $0.1 (0.03 / 0.04; $1,188; 0.16) | $26 (0.76 / 1.27; $14,976; 1.10) | −$0.2 (−0.09 / −0.12; $796; −0.15) |
| `s1d` (0.12) | $16 (0.23 / 0.38; $35,053; 0.46) | −$1 (−0.13 / −0.22; $7,420; −0.10) | $19 (0.21 / 0.35; $65,938; 0.48) | −$3 (−0.35 / −0.45; $6,053; −0.33) |
| `s2` (0.85), delivered | $34 (1.18 / 1.96; $2,795; 1.49) | $1 (0.32 / 0.52; $1,145; 0.38) | $36 (0.86 / 1.43; $18,157; 1.30) | $1 (0.29 / 0.37; $682; 0.23) |

- Candidate `s1`, what differs from the delivered settings: `EntryCutoffHour` 9 → 10, `MacdLineStochPeriod` 18 → 14 (on every market).
- Candidate `s1a`, what differs from the delivered settings: `BlockTradeMinimumSize` 140 → 60, `EntryCutoffHour` 9 → 10, `MacdLineStochPeriod` 18 → 14, bar period (minutes) 35 → 26 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `ExitCrossLookback` 1 → 2, `EntryCutoffHour` 9 → 10, `ExitStochLevel` 10 → 6, `MacdLineStochPeriod` 18 → 14 (on every market).
- Candidate `s1d`, what differs from the delivered settings: `BlockTradeMinimumSize` 140 → 100, `EntryCutoffHour` 9 → 12, `MacdLineStochPeriod` 18 → 14 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: BlockTradeMinimumSize=140, EntryCutoffHour=10, ExitCrossLookback=1, ExitStochLevel=10, MacdLineStochPeriod=14, BarMinutes=35 (NQ); BlockTradeMinimumSize=140, EntryCutoffHour=10, ExitCrossLookback=1, ExitStochLevel=10, MacdLineStochPeriod=14, BarMinutes=35 (ES).
Bars: [17, 26, 35] -> [26, 35, 44, 53] (upper edge, beyond it).

- BlockTradeMinimumSize: NQ [140, 175, 210], ES [140, 175, 210] (upper edge, beyond it)
- EntryCutoffHour: NQ [8, 9, 10], ES [8, 9, 10] (lower edge, beyond it)
- ExitCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- ExitStochLevel: NQ [8, 10, 12], ES [8, 10, 12] (refined: half-gaps)
- MacdLineStochPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)

Sets per market per bar period: 81; per market: 324.

</details>

- **Independent review** ([b16](../optimized-originals/reviews/b16.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 4, 10, 14; corrected or answered since: 3, 4, 10. The reviewer on the weight of the evidence (figures as they were on that day): The winning neighborhood scored 0.444 across 486 sets. NQ’s best 5% supplied 165% of net. ES earned $85,460 in 2026 and $3,638 in 2025. Doubled costs leave +$11/day NQ and +$35 ES, with losses on both micros. Peak ES exposure was 11 contracts and all four books fail immediate one-contract participation.
- **Independent review** ([b18](../optimized-originals/reviews/b18.md), 2026-12-01 08:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 11, 12; corrected or answered since: 11, 12. The reviewer on the weight of the evidence (figures as they were on that day): Of 486 settings, 474 qualified. Six neighbors of the delivery scored 0.895–2.546, and 50/252 half-splits ranked the training winner below midpoint. Five delivered settings sat at grid edges. ES made $53,300 of its $53,609 net in 2026 and held up to 14 contracts. Doubled costs left $17.91/$22.32 per day on NQ/ES and losses on both micros. MNQ’s best 5% supplied 827% of its net.
