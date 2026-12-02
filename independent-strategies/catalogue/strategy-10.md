# Strategy 10: the author's open-source classes

Written 2026-12-01 20:35 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-10.md`](../../strategies/strategy-10.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 10 | NQ | Core | live | 50 | 1,518 | 34.8 | 0.79 | -$67,160 | -$1,343 | -$72,550 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 249). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy10`

*Version:* the author's release.

Strategy10 looks for a turn in the Fisher Transform of closing prices, buying above an adjustable level and selling short below it. Longs exit when the indicator falls, and shorts exit when it is flat or rising.

- **Entry rule:** Calculate=Calculate.OnBarClose. The class constructs FisherTransform(Close, 10). A long market entry requires the value two bars ago to exceed the previous value, the previous value to be at or below the current value, and the current value to exceed Variable. A short market entry requires the value two bars ago to be below the previous value, the previous value to be at or above the current value, and the current value to be below Variable. The source evaluates these conditions independently on the primary bar close.
- **Exits:** A falling Fisher Transform submits ExitLong. When IsFalling is false, including an unchanged reading, the strategy submits ExitShort. Both are market exits. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable native session-close flattening. The class sets no price stop or profit target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBars[0] must be at least 2. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Variable=0 is the shared integer threshold. The class uses no clock, weekday or P&L filter.
- **Size:** Each entry and exit passes Convert.ToInt32(DefaultQuantity). The class does not assign a value to DefaultQuantity or resize trades after a gain or loss.
- **Documented set-up:** The May 2021 post names NQ, a Fisher period of 10 and a zero threshold. In December 2021 the author described an ES test on 18-range bars with one contract. The March 2021 to March 2022 results sheet lists NQ 36-range and GC 9-range bars, both directions, with a 17:00 Eastern autoclose (16:00 Central) and one-tick secondary data for High-resolution historical fills. The September 2022 master list gives ES 95-minute and NQ 104-minute setups with Variable=0. The author later described switching from range bars to minutes. The Q2 2025 Incubator lists enabled 52- and 88-minute rows with NQ in the instrument column and Variable=0. The November 2026 forward-test book names NQ and gives no chart period or clock window.
- **Needs:** The strategy uses the built-in FisherTransform and IsFalling on the primary bars. The download includes the platform sources for FisherTransform and the MAX and MIN indicators it uses. The released strategy has no AddDataSeries call and requests no separate tick feed.
- **Limits:** The release post describes a strict move away from the previous reading and a rising-only short exit. The source accepts a flat final leg on entry and exits shorts on a flat reading. The order of the four checks is long entry, long exit, short entry, short exit, so a single close can trigger both an entry condition and an exit test. The 88-minute Incubator row has conflicting market labels. Its instrument column says NQ and the separate display-name field indicates 6B.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md:1-5`, `content/strategy-descriptions/2021-05-19-automated-trading-strategy-10/index.md:45-73`, `strategies/strategy-10.md:20-41`, `downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Strategies/Strategy10.cs:26-65`, `downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Strategies/Strategy10.cs:67-111`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:19-20`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:107-107`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:113-113`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:72-72`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-4`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:51-51`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:249-249`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:2-5`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:22-24`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:59-61`, `content/ats-research/2021-12-22-do-our-strategies-work-on-the-e-mini/index.md:84-93`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Indicators/@FisherTransform.cs:40-55`, `content/newsletter/2026-11-05-the-first-100-days-of-the-ats-forward/index.md:4-4`, `content/newsletter/2026-11-05-the-first-100-days-of-the-ats-forward/index.md:48-48`.

**Files.** [`Strategy10.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Strategies/Strategy10.cs), [`@FisherTransform.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Indicators/@FisherTransform.cs), [`@MAX.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Indicators/@MAX.cs), [`@MIN.cs`](../../downloads/gdrive/copy-of-strategy-10-nt8__1ty1TNOcaaNBl2f8KNwort0RbcMBL2NO6/src/Indicators/@MIN.cs).

**The author's published back-tests and sheets.**

26 rows of the author's own result sheets and posts name this class (21 optimization, 3 backtest, 2 forward test), in 4 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $229,865 | 1.18 | -$7,980 | 17,082 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:20` |
| backtest | GC | 9 range | 2021-03-01 to 2022-03-01 | $93,620 | 1.23 | -$4,970 | 10,129 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:19` |
| optimization | FDAX | 70 Minute | 2021-09-01 to 2022-09-02 | $110,275 | 2.24 | -$10,600 | 179 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 151 |
| optimization | NQ | 104 Minute | 2021-09-01 to 2022-09-02 | $52,085 | 1.32 | -$23,365 | 244 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 113 |
| optimization | ES | 95 Minute | 2021-09-01 to 2022-09-02 | $45,575 | 1.51 | -$10,338 | 251 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 107 |
| optimization | HG | 113 Minute | 2021-09-01 to 2022-09-02 | $33,788 | 1.59 | -$6,363 | 222 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 128 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 23).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 14,713 | -$84,330 | -5.79 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 52-minute bars; `Variable=0`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `FisherPeriod=10`, `PreTurnBarsAgo=2`, `TurnBarsAgo=1`.
- **To know before running it:** The author used High one-tick fills in the historical range-bar backtest. The study uses High one-minute fills.
- **Comparison with the author's class:** 3,769 identical trades on NQ, 52-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1h`): score 0.26 against -0.03 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.45 against 0.06). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy10Optimized.cs`](../optimized-originals/Strategy10Optimized.cs), labeled `Strategy10Optimized`; its defaults are the settings for NQ and MNQ on 52-minute bars. ES and MES: 52-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (3816 trades), ES (3932 trades).
- **First search:** 7 of its 10 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 1,188 of the 1,188 parameter sets of the 3 runs NinjaTrader had made of the class by then. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `FisherPeriod` 10 → 16, `PreTurnBarsAgo` 2 → 4, `Variable` 0 → -2.
- **Changed from the reference set-up, ES and MES:** `FisherPeriod` 10 → 16, `PreTurnBarsAgo` 2 → 4, `Variable` 0 → -2.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 3,745 | $23 | 0.15 | 0.24 | 1.03 | $114,715 |
| Optimized (delivered) | NQ | 3,786 | $79 | 0.50 | 0.35 | 1.10 | $100,400 |
| Reference set-up | MNQ | 3,592 | $3 | 0.19 | 0.32 | 1.04 | $11,195 |
| Optimized (delivered) | MNQ | 3,631 | $6 | 0.38 | 0.24 | 1.08 | $11,257 |
| Reference set-up | ES | 3,839 | −$26 | −0.32 | −0.25 | 0.93 | $71,780 |
| Optimized (delivered) | ES | 3,902 | $17 | 0.20 | 0.39 | 1.04 | $64,775 |
| Reference set-up | MES | 2,401 | −$6 | −0.67 | −0.48 | 0.86 | $8,965 |
| Optimized (delivered) | MES | 2,413 | −$5 | −0.54 | 0.07 | 0.90 | $8,606 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $23 → $79 (Sharpe 0.15 → 0.50, since 2024 0.24 → 0.35); MNQ $3 → $6 (Sharpe 0.19 → 0.38, since 2024 0.32 → 0.24); ES −$26 → $17 (Sharpe −0.32 → 0.20, since 2024 −0.25 → 0.39); MES −$6 → −$5 (Sharpe −0.67 → −0.54, since 2024 −0.48 → 0.07).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $79 → $26; MNQ $6 → −$1; ES $17 → −$34; MES −$5 → −$13.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 660%; MNQ 856%; ES 1608%; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $332, 2020 $30,840, 2021 $57,342, 2022 −$34,065, 2023 $54,218, 2024 $63,506, 2025 $45,139, 2026 −$56,820; ES 2019 $3,121, 2020 $26,299, 2021 $30,589, 2022 −$50,542, 2023 −$4,188, 2024 $27,618, 2025 $17,234, 2026 −$14,930.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $503,654, $79 a day); two thirds up to 2 ($1,008,114, $118 a day); most net result a day at 3 contracts ($1,513,144, $131 a day); participation limit: not met even by one contract (55.9% of the entries and 55.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $51,651, $6 a day); two thirds up to 2 ($103,360, $9 a day); most net result a day at 3 contracts ($155,110, $10 a day); participation limit: not met even by one contract (41.3% of the entries and 42.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $269,356, $17 a day); two thirds up to 1 ($269,356, $17 a day); most net result a day at 2 contracts ($538,837, $20 a day); participation limit: not met even by one contract (26.0% of the entries and 14.6% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (38.3% of the entries and 29.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.9% late there; 90% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 3 ($205 a day, Sharpe 0.44), two thirds up to 5 ($264 a day, Sharpe 0.34); ES: at least nine tenths of the executed exits on time up to 30 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.1% late there; 92% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($73 a day, Sharpe 0.22), two thirds up to 6 ($89 a day, Sharpe 0.18).

**Delivered: optimized settings (candidate `s1h`).** On the final comparison it scores 0.26 against −0.03 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.45 and 0.06): on NQ 0.73 over the whole history and 0.61 for 2024-26 (reference set-up: 0.37 and 0.55), on ES 0.25 and 0.22 (−0.32 and −0.34), on MNQ 0.60 and 0.52 (0.38 and 0.57), on MES −0.69 and −0.13 (−0.77 and −0.67). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$6,710 on MES, against $160,492 on NQ, $12,035 on MNQ and $35,203 on ES. In the walk-forward check of its study (the holding family of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.56 on NQ and −0.43 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.73 and 0.08 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that scores higher is not the default, because it carries trades overnight and the reference set-up does not:** `s2` scores 0.74, and 15% of its NQ trades and 15% of its ES trades are held more than ten hours (reference set-up: 1% and 1%), 456 of those 839 trades into the next calendar day. Its settings and results are under "Alternative" below.

How the choice was made and tested:

- Of candidate `s1h`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `FisherPeriod` 16 (the largest value tested).
- Candidate `s1` scored 0.72. It is the study's choice over the whole grid. It carries trades overnight where the reference set-up does not: 15% of its NQ trades and 15% of its ES trades are held more than ten hours (reference set-up: 1% and 1%), 453 of those 832 trades into the next calendar day. So it cannot be the default ("The holding rule").
- Candidate `s1b` scored 0.64. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It carries trades overnight where the reference set-up does not: 14% of its NQ trades and 15% of its ES trades are held more than ten hours (reference set-up: 1% and 1%), 421 of those 776 trades into the next calendar day. So it cannot be the default ("The holding rule").
- Candidate `s2` (the alternative) scored 0.74. It is the choice of a second grid (the note written before its runs is under "Second grid" below). It carries trades overnight where the reference set-up does not: 15% of its NQ trades and 15% of its ES trades are held more than ten hours (reference set-up: 1% and 1%), 456 of those 839 trades into the next calendar day. So it cannot be the default ("The holding rule").
- Candidate `s1h` (delivered) scored 0.26. It is the choice of a second study of the same grid, kept to the sets of which at most 5% of the trades are held longer than ten hours on NQ and on ES. The class has no switch that closes a position at the end of a window; the long trades were counted set by set by a local simulator that reproduces every line of NinjaTrader's logs of the first grid.
- Candidate `s2h` scored 0.35. It is the choice of a second grid around candidate `s1h` (2026-12-01), kept to the sets of which at most 5% of the trades are held longer than ten hours on NQ and on ES. The class has no switch that closes a position at the end of a window; the long trades were counted set by set by a local simulator that reproduces every line of NinjaTrader's logs of the first grid. It carries trades overnight where the reference set-up does not: 5% of its NQ trades and 5% of its ES trades are held more than ten hours (reference set-up: 1% and 1%), 319 of those 448 trades into the next calendar day. So it cannot be the default ("The holding rule").
- Walk-forward inside the holding family of the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.18 (the study's final choice, `s1h`, on the same days 0.73, the reference set-up 0.43); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.56 (the study's final choice, `s1h`, on the same days 0.73, the reference set-up 0.43); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.80 (the study's final choice, `s1h`, on the same days 0.08, the reference set-up −0.32); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.43 (the study's final choice, `s1h`, on the same days 0.08, the reference set-up −0.32). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.03) | $23 (0.15 / 0.24; $114,715; 0.46) | $3 (0.19 / 0.32; $11,195; 0.48) | −$26 (−0.32 / −0.25; $71,780; −0.33) | −$6 (−0.67 / −0.48; $8,965; −0.72) |
| `s1` (0.72) | **$182 (1.01 / 1.23; $57,590; 1.07)** | **$18 (1.00 / 1.13; $6,204; 1.01)** | **$47 (0.48 / 0.73; $29,599; 0.59)** | **$2 (0.22 / 0.52; $3,623; 0.22)** |
| `s1b` (0.64) | **$149 (0.86 / 1.11; $48,605; 1.09)** | **$14 (0.79 / 1.03; $4,904; 0.97)** | **$35 (0.36 / 0.59; $45,167; 0.45)** | **$1 (0.08 / 0.39; $4,913; 0.06)** |
| `s1h` (0.26), delivered | $79 (0.50 / 0.35; $100,400; 0.67) | $6 (0.38 / 0.24; $11,257; 0.56) | $17 (0.20 / 0.39; $64,775; 0.23) | −$5 (−0.54 / 0.07; $8,606; −0.41) |
| `s2` (0.74) | **$181 (1.01 / 1.23; $57,590; 1.08)** | **$18 (0.98 / 1.13; $6,204; 1.01)** | **$46 (0.47 / 0.79; $30,571; 0.61)** | **$3 (0.23 / 0.58; $3,923; 0.26)** |
| `s2h` (0.35) | $57 (0.33 / 0.46; $113,474; 0.60) | $3 (0.17 / 0.36; $12,306; 0.49) | $15 (0.16 / 0.79; $71,942; 0.33) | **−$1 (−0.14 / 0.58; $8,786; −0.02)** |

- Candidate `s1`, what differs from the delivered settings: `FisherPeriod` 16 → 15, `PreTurnBarsAgo` 4 → 2, `Variable` -2 → -4, bar period (minutes) 52 → 95 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `PreTurnBarsAgo` 4 → 2, `Variable` -2 → -3, bar period (minutes) 52 → 95 (on every market).
- Candidate `s2h`, what differs from the delivered settings: `PreTurnBarsAgo` 4 → 3, `Variable` -2 → -3 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1980 sets per market.

First-grid choice: FisherPeriod=15, PreTurnBarsAgo=2, Variable=-4, BarMinutes=95 (NQ); FisherPeriod=15, PreTurnBarsAgo=2, Variable=-4, BarMinutes=95 (ES).
Bars: [32, 52, 88, 95, 104] -> [88, 91, 92, 95, 99, 100, 104] (refined: half-gaps (neighbours and midpoints)).

- FisherPeriod: NQ [14, 15, 16], ES [14, 15, 16] (refined: half-gaps)
- PreTurnBarsAgo: NQ [2], ES [2] (fixed at the chosen value: there is no valid value beyond the edge)
- Variable: NQ [-6, -5, -4], ES [-6, -5, -4] (lower edge, beyond it)

Sets per market per bar period: 9; per market: 63.

</details>

**Second grid inside the holding family.** The note written before its runs:

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first and the second grid's 2043 sets per market.

First grid's best set that keeps the holding rule: FisherPeriod=16, PreTurnBarsAgo=4, Variable=-2, BarMinutes=52 (NQ); FisherPeriod=16, PreTurnBarsAgo=4, Variable=-2, BarMinutes=52 (ES).
Bars: [32, 52, 88, 95, 104] -> [32, 42, 52, 62, 70, 88] (refined: half-gaps (neighbours and midpoints)).

- FisherPeriod: NQ [16, 20, 24], ES [16, 20, 24] (upper edge, beyond it)
- PreTurnBarsAgo: NQ [3, 4, 5], ES [3, 4, 5] (refined: half-gaps)
- Variable: NQ [-3, -2, -1], ES [-3, -2, -1] (refined: half-gaps)

Sets per market per bar period: 27; per market: 162.

The family of this class (written before any run of this grid): it has no switch that closes a position at the end of a trading window, so the sets counted in are those with at most 5% of their trades held longer than ten hours on NQ and on ES (the limit of the holding rule), counted set by set by a local simulator that reproduces NinjaTrader's logs of this class's first grid line by line.

</details>

**Alternative** (candidate `s2`, score 0.74; not the class's defaults). It scores higher than the delivered version and is not the default because of the holding rule.

- **To get it from the delivered settings, NQ and MNQ:** `FisherPeriod` 16 → 15, `PreTurnBarsAgo` 4 → 2, `Variable` -2 → -5, bar period (minutes) 52 → 95.
- **To get it from the delivered settings, ES and MES:** `FisherPeriod` 16 → 15, `PreTurnBarsAgo` 4 → 2, `Variable` -2 → -5, bar period (minutes) 52 → 95.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 3,786 | $79 | 0.50 | 0.35 | 1.10 | $100,400 |
| Alternative | NQ | 2,702 | $181 | 1.01 | 1.23 | 1.23 | $57,590 |
| Delivered | MNQ | 3,631 | $6 | 0.38 | 0.24 | 1.08 | $11,257 |
| Alternative | MNQ | 2,596 | $18 | 0.98 | 1.13 | 1.22 | $6,204 |
| Delivered | ES | 3,902 | $17 | 0.20 | 0.39 | 1.04 | $64,775 |
| Alternative | ES | 2,792 | $46 | 0.47 | 0.79 | 1.10 | $30,571 |
| Delivered | MES | 2,413 | −$5 | −0.54 | 0.07 | 0.90 | $8,606 |
| Alternative | MES | 1,733 | $3 | 0.23 | 0.58 | 1.05 | $3,923 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,144,391, $334 a day); two thirds up to 7 ($4,012,969, $877 a day); most net result a day at 18 contracts ($10,347,137, $1,279 a day); participation limit: not met even by one contract (49.0% of the entries and 48.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $116,862, $34 a day); two thirds up to 9 ($526,981, $110 a day); most net result a day at 23 contracts ($1,350,205, $162 a day); participation limit: not met even by one contract (36.0% of the entries and 39.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $310,915, $46 a day); two thirds up to 4 ($1,244,806, $133 a day); most net result a day at 10 contracts ($3,115,522, $190 a day); participation limit: not met even by one contract (23.9% of the entries and 7.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $34,917, $3 a day); two thirds up to 2 ($69,864, $4 a day); most net result a day at 3 contracts ($104,830, $4 a day); participation limit: not met even by one contract (35.0% of the entries and 17.3% of those exits exceed it at one contract).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.82 (the study's final choice, `s2`, on the same days 1.08, the reference set-up 0.43); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.85 (the study's final choice, `s2`, on the same days 1.08, the reference set-up 0.43); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.20 (the study's final choice, `s2`, on the same days 0.59, the reference set-up −0.32); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.31 (the study's final choice, `s2`, on the same days 0.59, the reference set-up −0.32). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

- **Independent review** ([b12](../optimized-originals/reviews/b12.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 9, 10; corrected or answered since: 5, 9, 10.
