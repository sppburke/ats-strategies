# Strategy 79: the author's open-source classes

Written 2026-11-30 23:57 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-79.md`](../../strategies/strategy-79.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 79 — Reversed | NQ | Incubator | live | 5 | 192 | 56.2 | 0.8 | -$15,795 | -$3,159 | -$18,875 |
| Strategy 79 | NQ | Core | armed | 50 | 2,271 | 35 | 0.85 | -$103,140 | -$2,063 | -$116,020 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 210, 255). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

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

No row of the author's result sheets or posts was matched to this class name.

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
- **Result:** optimized settings delivered (candidate `s1`): score 0.38 against -0.43 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.50 against -0.26). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy79Optimized.cs`](../optimized-originals/Strategy79Optimized.cs), labeled `Strategy79Optimized`; its defaults are the settings for NQ and MNQ on 50-minute bars. ES and MES: 50-minute bars, the same settings.
- **Changed from the reference set-up, NQ and MNQ:** `MacdFastPeriod` 12 → 17, `Parameterlong` 14 → 8, `Parametershort` 14 → 64, bar period (minutes) 30 → 50.
- **Changed from the reference set-up, ES and MES:** `MacdFastPeriod` 12 → 17, `Parameterlong` 14 → 8, `Parametershort` 14 → 64, bar period (minutes) 30 → 50.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 10,882 | −$63 | −0.22 | 0.58 | 0.96 | $320,790 |
| Optimized (delivered) | NQ | 7,743 | $73 | 0.25 | 0.86 | 1.05 | $189,605 |
| Reference set-up | MNQ | 10,453 | −$12 | −0.41 | 0.34 | 0.93 | $37,900 |
| Optimized (delivered) | MNQ | 7,406 | $4 | 0.14 | 0.78 | 1.03 | $21,555 |
| Reference set-up | ES | 11,154 | −$135 | −0.84 | −0.54 | 0.86 | $306,029 |
| Optimized (delivered) | ES | 7,813 | −$84 | −0.54 | 0.57 | 0.90 | $266,896 |
| Reference set-up | MES | 6,950 | −$22 | −1.21 | −1.14 | 0.81 | $33,433 |
| Optimized (delivered) | MES | 4,825 | −$13 | −0.77 | 0.20 | 0.87 | $22,849 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$63 → $73 (Sharpe −0.22 → 0.25, since 2024 0.58 → 0.86); MNQ −$12 → $4 (Sharpe −0.41 → 0.14, since 2024 0.34 → 0.78); ES −$135 → −$84 (Sharpe −0.84 → −0.54, since 2024 −0.54 → 0.57); MES −$22 → −$13 (Sharpe −1.21 → −0.77, since 2024 −1.14 → 0.20).
- **With the costs doubled** (net result a day at one contract): NQ $73 → −$37; MNQ $4 → −$11; ES −$84 → −$188; MES −$13 → −$29.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 1874%; MNQ 3352%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$8,242, 2020 −$2,050, 2021 $79,585, 2022 −$106,550, 2023 −$48,930, 2024 $64,475, 2025 $100,410, 2026 $69,988; ES 2019 −$4,126, 2020 −$71,346, 2021 −$1,688, 2022 −$121,578, 2023 −$45,724, 2024 $9,626, 2025 $27,387, 2026 $37,140.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $916,828, $73 a day); two thirds up to 1 ($916,828, $73 a day); most net result a day at 1 contract ($916,828, $73 a day); participation limit: not met even by one contract (52.6% of the entries and 52.5% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $93,642, $4 a day); two thirds up to 1 ($93,642, $4 a day); most net result a day at 1 contract ($93,642, $4 a day); participation limit: not met even by one contract (37.7% of the entries and 37.7% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (20.9% of the entries and 20.9% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (33.9% of the entries and 33.9% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the largest size of the tested ladder that still does; 9.2% late there); 90% of the one-contract Sharpe ratio up to 1 ($38 a day, Sharpe 0.14), two thirds up to 3 ($82 a day, Sharpe 0.10); ES: no size with a positive result.

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.38 against −0.43 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.50 and −0.26): on NQ 0.40 over the whole history and 1.16 for 2024-26 (reference set-up: −0.24 and 0.61), on ES −0.31 and 0.74 (−0.87 and −0.55), on MNQ 0.27 and 1.07 (−0.40 and 0.34), on MES −0.64 and 0.31 (−1.13 and −1.18). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$170,309 on ES and −$16,782 on MES, against $148,685 on NQ and $8,076 on MNQ. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$37,258 together and 2023 to 2026 net $185,942. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$7,145 together and 2023 to 2026 net $15,221. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.31 on NQ and −0.30 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.45 and −0.24 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MacdFastPeriod` 17 (the largest value tested); `Parameterlong` 8 (the smallest value tested); `BarMinutes` 50 (the largest value tested).
- Candidate `s1` (delivered) scored 0.38. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.26. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.05 (the study's final choice, `s1`, on the same days 0.45, the reference set-up 0.08); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.31 (the study's final choice, `s1`, on the same days 0.45, the reference set-up 0.08); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.40 (the study's final choice, `s1`, on the same days −0.24, the reference set-up −0.62); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.30 (the study's final choice, `s1`, on the same days −0.24, the reference set-up −0.62). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.43) | −$63 (−0.22 / 0.58; $320,790; 0.19) | −$12 (−0.41 / 0.34; $37,900; −0.03) | −$135 (−0.84 / −0.54; $306,029; −0.71) | −$22 (−1.21 / −1.14; $33,433; −1.15) |
| `s1` (0.38), delivered | $73 (0.25 / 0.86; $189,605; 0.78) | $4 (0.14 / 0.78; $21,555; 0.67) | −$84 (−0.54 / 0.57; $266,896; 0.22) | −$13 (−0.77 / 0.20; $22,849; −0.16) |
| `s1b` (0.26) | $57 (0.20 / 0.85; $214,305; 0.67) | $1 (0.03 / 0.64; $25,616; 0.49) | −$78 (−0.50 / 0.41; $237,701; 0.15) | −$14 (−0.80 / 0.07; $24,014; −0.28) |

- Candidate `s1b`, what differs from the delivered settings: `MacdFastPeriod` 17 → 12, `MacdSlowPeriod` 26 → 34 (on every market).
