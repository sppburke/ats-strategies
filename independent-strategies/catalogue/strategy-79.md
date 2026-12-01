# Strategy 79: the author's open-source classes

Written 2026-12-01 09:57 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-79.md`](../../strategies/strategy-79.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 79 — Reversed | NQ | Incubator | live | 5 | 192 | 56.2 | 0.8 | -$15,795 | -$3,159 | -$18,875 |
| Strategy 79 | NQ | Core | armed | 50 | 2,271 | 35 | 0.85 | -$103,140 | -$2,063 | -$116,020 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 210, 255). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy79`

*Version:* the author's release.

Strategy79 tests the direction of a double stochastic of the closing-price MACD on each eligible bar. The author backtested it on a daily NQ chart and proposed using its long signals to choose days to run other systems.

- **Entry rule:** At the close of each primary bar after bar zero, both K series use the default line of MACD(Close, 12, 26, 9). If the current long K is strictly above its previous value, EnterLong submits a market entry. A separate condition then calls EnterShort at market if the current short K is flat or lower than its previous value. Parameterlong=12 and Parametershort=12 set the respective stochastic periods by default.
- **Exits:** An accepted opposite-side entry reverses the position. The source defaults enable the platform session-close exit with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The strategy submits no separate price stop, target or timed exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The strategy tests BarsInProgress != 0 and CurrentBars[0] < 1 before it evaluates the signals. BarsRequiredToTrade=0, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries in the source. No clock, weekday or P&L filter restricts entries.
- **Size:** Both market entries pass Convert.ToInt32(DefaultQuantity) and an empty signal name. The published Analyzer uses Strategy order quantity. The class defines no quantity setting of its own.
- **Documented set-up:** The January 2024 example used NQ 12-23 daily Last bars, January 24, 2023 through January 24, 2024, with the long and short stochastic periods both set to 14. The Analyzer used instrument trading hours, a 20-bar warm-up, Standard fill resolution, zero slippage, zero commission charged, and the session-close exit unchecked. A second example used a long period of 14 and a short period of 89 after testing both periods from 1 to 99 in steps of one. The 2026 forward-test rows give the market only, without bar size, session window or periods.
- **Needs:** The strategy calls NinjaTrader MACD and requests DoubleStochasticsinput for each side. Both calls use the same MACD input, so equal periods return the same cached indicator. On the MACD input, the indicator normalizes by rolling minima and maxima twice, applying a three-bar EMA at each stage. The strategy adds no secondary series and uses completed primary bars without an intrabar tick requirement.
- **Limits:** With unequal stochastic periods both conditions can hold on one bar, or neither can hold. The source tests the long condition first and lets NinjaTrader handle the resulting managed orders. The published Analyzer screenshot labels the strategy BigCyclesWeekly. The forward-test book identifies deployments by strategy number and gives no class-level settings.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs:25-59`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs:61-100`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs:104-116`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs:47-68`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs:72-103`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs:125-132`, `downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs:161-164`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:2-5`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:95-99`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:109-123`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:131-137`, `content/strategy-descriptions/2024-01-26-automated-trading-strategy-79-cycles/index.md:170-176`, `data/ocr/5aae0edfd8ef4a087ac9e405bfd46bee94fca692629c4cc518a96dac7265c6e3.txt:3-21`, `data/ocr/5aae0edfd8ef4a087ac9e405bfd46bee94fca692629c4cc518a96dac7265c6e3.txt:21-43`, `data/ocr/0965b7a0331e8ca8a593a52e47407e032ec4fddb758b4796c8bda35ab163cc02.txt:3-3`, `data/ocr/7827573f4b27401da43c355e470bba65c864825dd54c6311288f1b214e29afbb.txt:3-16`, `data/ocr/7827573f4b27401da43c355e470bba65c864825dd54c6311288f1b214e29afbb.txt:18-23`, `strategies/strategy-79.md:30-50`, `forwardtest/members.md:1454-1455`.

**Files.** [`Strategy79.cs`](../../downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Strategies/Strategy79.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/strategy79__1Hh6PYGdqLX8pgq9dMfGa093BsrLFN12i/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Day 1 | 2019-01-01 to 2026-11-13 | 274 | -$2,945 | -0.01 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Day bars); `Parameterlong=14`, `Parametershort=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`.
- **To know before running it:** Documented on Day bars. Day bars. Uses the author's indicator DoubleStochasticsinput.
- **Comparison with the author's class:** 10,994 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study, with `BarsRequiredToTrade` 20, `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.23 against -0.63 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.35 against -0.47). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy79Optimized.cs`](../optimized-originals/Strategy79Optimized.cs), labeled `Strategy79Optimized`; its defaults are the settings for NQ and MNQ on 50-minute bars. ES and MES: 50-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (7818 trades), ES (7882 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MacdFastPeriod` 12 → 17, `Parameterlong` 14 → 8, `Parametershort` 14 → 64, bar period (minutes) 30 → 50.
- **Changed from the reference set-up, ES and MES:** `MacdFastPeriod` 12 → 17, `Parameterlong` 14 → 8, `Parametershort` 14 → 64, bar period (minutes) 30 → 50.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 10,882 | −$130 | −0.45 | 0.34 | 0.92 | $390,446 |
| Optimized (delivered) | NQ | 7,743 | $28 | 0.10 | 0.69 | 1.02 | $213,531 |
| Reference set-up | MNQ | 10,453 | −$17 | −0.59 | 0.18 | 0.90 | $45,098 |
| Optimized (delivered) | MNQ | 7,406 | $1 | 0.02 | 0.68 | 1.00 | $23,452 |
| Reference set-up | ES | 11,154 | −$160 | −0.99 | −0.70 | 0.83 | $355,277 |
| Optimized (delivered) | ES | 7,813 | −$100 | −0.65 | 0.46 | 0.89 | $291,358 |
| Reference set-up | MES | 6,950 | −$25 | −1.39 | −1.33 | 0.78 | $37,703 |
| Optimized (delivered) | MES | 4,825 | −$15 | −0.90 | 0.06 | 0.85 | $24,812 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$130 → $28 (Sharpe −0.45 → 0.10, since 2024 0.34 → 0.69); MNQ −$17 → $1 (Sharpe −0.59 → 0.02, since 2024 0.18 → 0.68); ES −$160 → −$100 (Sharpe −0.99 → −0.65, since 2024 −0.70 → 0.46); MES −$25 → −$15 (Sharpe −1.39 → −0.90, since 2024 −1.33 → 0.06).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $28 → −$127; MNQ $1 → −$18; ES −$100 → −$221; MES −$15 → −$34.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 4905%; MNQ 27246%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$13,015, 2020 −$13,932, 2021 $70,434, 2022 −$119,866, 2023 −$57,033, 2024 $54,420, 2025 $83,455, 2026 $52,209; ES 2019 −$6,226, 2020 −$76,021, 2021 −$5,334, 2022 −$126,929, 2023 −$48,662, 2024 $5,954, 2025 $21,208, 2026 $32,083.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $919,322, $28 a day); two thirds up to 1 ($919,322, $28 a day); most net result a day at 1 contract ($919,322, $28 a day); participation limit: not met even by one contract (63.5% of the entries and 63.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $93,831, $1 a day); two thirds up to 1 ($93,831, $1 a day); most net result a day at 1 contract ($93,831, $1 a day); participation limit: not met even by one contract (56.5% of the entries and 56.5% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (41.3% of the entries and 41.3% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (55.2% of the entries and 55.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.2% late there; 86% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($38 a day, Sharpe 0.14), two thirds up to 3 ($82 a day, Sharpe 0.10); ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.23 against −0.63 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.35 and −0.47): on NQ 0.22 over the whole history and 0.99 for 2024-26 (reference set-up: −0.49 and 0.37), on ES −0.43 and 0.62 (−1.03 and −0.72), on MNQ 0.12 and 0.96 (−0.62 and 0.18), on MES −0.78 and 0.17 (−1.33 and −1.38). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$203,927 on ES and −$19,673 on MES, against $56,673 on NQ and $992 on MNQ. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$76,380 together and 2023 to 2026 net $133,052. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$10,760 together and 2023 to 2026 net $11,752. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.21 on NQ and −0.37 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.33 and −0.32 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MacdFastPeriod` 17 (the largest value tested); `Parameterlong` 8 (the smallest value tested); `BarMinutes` 50 (the largest value tested).
- Candidate `s1` (delivered) scored 0.23. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.08. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1d` scored 0.11. It was the first study's second candidate before that study was made again on 2026-12-01 (orders that go out together priced as one order; the second candidate measured from the chosen set itself); its runs had been made, so it stays in the comparison.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.07 (the study's final choice, `s1`, on the same days 0.33, the reference set-up −0.16); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.21 (the study's final choice, `s1`, on the same days 0.33, the reference set-up −0.16); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.46 (the study's final choice, `s1`, on the same days −0.32, the reference set-up −0.78); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.37 (the study's final choice, `s1`, on the same days −0.32, the reference set-up −0.78). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.63) | −$130 (−0.45 / 0.34; $390,446; −0.06) | −$17 (−0.59 / 0.18; $45,098; −0.22) | −$160 (−0.99 / −0.70; $355,277; −0.88) | −$25 (−1.39 / −1.33; $37,703; −1.36) |
| `s1` (0.23), delivered | $28 (0.10 / 0.69; $213,531; 0.61) | $1 (0.02 / 0.68; $23,452; 0.54) | −$100 (−0.65 / 0.46; $291,358; 0.10) | −$15 (−0.90 / 0.06; $24,812; −0.30) |
| `s1b` (0.08) | $38 (0.13 / 0.66; $184,783; 0.56) | $2 (0.06 / 0.62; $18,356; 0.49) | −$110 (−0.68 / 0.15; $265,978; −0.18) | −$17 (−0.94 / −0.14; $25,045; −0.55) |
| `s1d` (0.11) | $9 (0.03 / 0.68; $237,025; 0.49) | −$3 (−0.10 / 0.53; $27,573; 0.35) | −$96 (−0.62 / 0.28; $263,102; 0.02) | −$16 (−0.94 / −0.08; $26,090; −0.43) |

- Candidate `s1b`, what differs from the delivered settings: `MacdSlowPeriod` 26 → 34, `Parameterlong` 8 → 10 (on every market).
- Candidate `s1d`, what differs from the delivered settings: `MacdFastPeriod` 17 → 12, `MacdSlowPeriod` 26 → 34 (on every market).

- **Independent review** ([b08](../optimized-originals/reviews/b08.md), 2026-12-01 01:36; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 3, 6, 8, 12; corrected or answered since: 3, 6. The reviewer on the weight of the evidence (figures as they were on that day): All 540 settings gave distinct outcomes. Neighborhood 0.20, walk-forward 0.31/−0.30. The final three years supplied $234,873 of NQ’s $148,685 total. The best 5% supplied 1,874% on NQ and 3,352% on MNQ. Doubled costs turn NQ from +$73 to −$37. Reversals concentrate execution into the same minute.
