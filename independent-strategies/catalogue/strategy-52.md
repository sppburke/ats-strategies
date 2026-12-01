# Strategy 52: the author's open-source classes

Written 2026-11-30 21:54 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-52.md`](../../strategies/strategy-52.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 52 | NQ | Core | live | 50 | 520 | 27.9 | 0.67 | -$42,175 | -$844 | -$42,955 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 238). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy52aRevised`

*Version:* the author's release.

The strategy trades a breakout above or below a Bollinger band when the middle band slopes in the same direction. It exits a long on a close below the upper band or a short on a close above the lower band, and sizes its orders from cumulative realized profit.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy checks the primary series. A current bid strictly above the current upper band and a middle band strictly higher than one bar ago trigger a long market entry. A current ask strictly below the current lower band and a middle band strictly lower than one bar ago trigger a short market entry. Both entries pass the current tier quantity.
- **Exits:** On a bar close strictly below the current upper band, ExitLong submits a market exit for the tier quantity. On a close strictly above the current lower band, ExitShort does the same for a short. The class evaluates the four entry and exit conditions independently in long-entry, long-exit, short-entry, short-exit order. It has no price stop or profit target. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** BarsRequiredToTrade=20 and EntriesPerDirection=1 are native defaults. The class requires CurrentBars[0] to be at least 1 before evaluating entries and exits. It has no clock window, weekday switch or crossover requirement. Equality with the relevant band or equality of the two middle-band values does not satisfy the corresponding strict comparison.
- **Size:** OrderQuantity=1 initially. With the shipped defaults Two_Contract_Minimum=500, Three_Contract_Minimum=1000, Four_Contract_Minimum=1500 and Five_Contract_Minimum=2000, realized cumulative strategy profit at or below 500 selects one contract. Profit above 500 through 1000 selects two, above 1000 through 1500 selects three, above 1500 through 2000 selects four, and strictly above 2000 selects five. Each upper bound belongs to the lower quantity tier. The tests run on each primary bar, so size can decrease as well as increase. Both entries and exits use the recalculated quantity.
- **Documented set-up:** The August 2022 release listed ten futures contracts, including NQ on 60-minute bars and ES on 49-minute bars. Its written specification used a 150-period Bollinger average, three standard deviations and illustrative two- through five-contract profit thresholds of 200, 300, 400 and 500. The downloaded code defaults to Bolingerpar=140 and Standev=2. On August 8 the author also used ES on 60-minute bars as an example of a possible portfolio. In September 2022 the Strategy 54 master list reported NQ 75-minute and ES 105-minute bars, both with the 150-period, three-deviation bands. The portfolio description specifies one contract per instrument. The published rows give no intraday session window or profit thresholds. The September portfolio update describes High tick-based fills for single-series tests. The master sheet gives no row-specific fill setting.
- **Needs:** The strategy requests two identical built-in Bollinger calculations on Close. The indicator computes the middle band with SMA and adds or subtracts Standev times StdDev for the outer bands. The strategy reads the primary bid and ask at bar close and adds no secondary data or tick series.
- **Limits:** The September sheet labels its rows by strategy number. It does not identify the implementation revision or describe how the portfolio held quantity at one. The August release suggests a high two-contract minimum to keep sizing at one. In the downloaded code the independent higher-tier tests still apply their own thresholds. On September 23, 2022 the author corrected the short-exit description to use the current closing price, as the source does.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-52.md:7-13`, `strategies/strategy-52.md:24-33`, `strategies/strategy-52.md:35-41`, `downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Strategies/Strategy52aRevised.cs:26-33`, `downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Strategies/Strategy52aRevised.cs:39-65`, `downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Strategies/Strategy52aRevised.cs:67-84`, `downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Strategies/Strategy52aRevised.cs:86-119`, `downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Strategies/Strategy52aRevised.cs:122-149`, `downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Strategies/Strategy52aRevised.cs:151-186`, `downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Indicators/@Bollinger.cs:55-69`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/index.md:67-84`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/index.md:116-150`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:4-5`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:22-24`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:61-79`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:1-1`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:324-326`, `content/strategy-descriptions/2022-08-02-automated-trading-strategy-52/comments.md:37-51`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:62-65`, `content/newsletter/2022-09-14-automated-trading-strategies-september-5fb/index.md:149-151`, `content/the-mudder-report/2022-08-08-the-mudder-report-20/index.md:93-93`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`.

**Files.** [`Strategy52aRevised.cs`](../../downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Strategies/Strategy52aRevised.cs), [`@Bollinger.cs`](../../downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Indicators/@Bollinger.cs), [`@SMA.cs`](../../downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Indicators/@SMA.cs), [`@StdDev.cs`](../../downloads/gdrive/copy-of-strategy52__1AxXHmeM5uUHbtaNPbLzrJx_E9FGAwX9w/src/Indicators/@StdDev.cs).

**The author's published back-tests and sheets.**

11 rows of the author's own result sheets and posts name this class (11 optimization), in 1 document. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| optimization | NQ | 75 Minute | 2021-09-01 to 2022-09-02 | $14,820 | 3.79 | -$2,535 | 21 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 326 |
| optimization | ES | 105 Minute | 2021-09-01 to 2022-09-02 | $9,362 | 3.74 | -$1,438 | 21 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 324 |
| optimization | YM | 68 Minute | 2021-09-01 to 2022-09-02 | $7,780 | 2.75 | -$985 | 33 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 294 |
| optimization | HG | 118 Minute | 2021-09-01 to 2022-09-02 | $7,538 | 2.74 | -$1,588 | 22 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 320 |
| optimization | CT | 70 Minute | 2021-09-01 to 2022-09-02 | $3,720 | 2.15 | -$1,095 | 38 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 286 |
| optimization | SI | 69 Minute | 2021-09-01 to 2022-09-02 | $3,550 | 1.43 | -$5,125 | 32 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 299 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 11).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 44 | 2019-01-01 to 2026-11-13 | 1,671 | -$53,370 | -0.19 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 75-minute bars; `Bolingerpar=150`, `Standev=3`, `Two_Contract_Minimum=500`, `Three_Contract_Minimum=1000`, `Four_Contract_Minimum=1500`, `Five_Contract_Minimum=2000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MiddleBandLookback=1`, `SecondTierQuantity=2`, `ThirdTierQuantity=3`, `FourthTierQuantity=4`, `FifthTierQuantity=5`.
- **To know before running it:** Sizes itself: realized cumulative strategy profit selects one of five quantity tiers. The author describes tick-based High fills for single-series backtests. The study uses one-minute fills. Study set-up differs from the comparison set-up: the September portfolio used one contract. The study pins each tier to one through one_contract. The parity comparison uses the reference class’s original tier sizes and default thresholds.
- **Comparison with the author's class:** 170 identical trades on NQ, 75-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.82 against 0.26 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.79 against 0.26). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy52aRevisedOptimized.cs`](../optimized-originals/Strategy52aRevisedOptimized.cs), labeled `Strategy52aRevisedOptimized`; its defaults are the settings for NQ and MNQ on 44-minute bars. ES and MES: 44-minute bars, the same settings. **On the micros the settings in account currency are one tenth:** MNQ `Two_Contract_Minimum=50`, `Three_Contract_Minimum=100`, `Four_Contract_Minimum=150`, `Five_Contract_Minimum=200`; MES `Two_Contract_Minimum=50`, `Three_Contract_Minimum=100`, `Four_Contract_Minimum=150`, `Five_Contract_Minimum=200` (set them; nothing is converted by itself).
- **Changed from the reference set-up, NQ and MNQ:** `Bolingerpar` 150 → 90, `MiddleBandLookback` 1 → 2, bar period (minutes) 75 → 44.
- **Changed from the reference set-up, ES and MES:** `Bolingerpar` 150 → 90, `MiddleBandLookback` 1 → 2, bar period (minutes) 75 → 44.
- **On the micros** these settings are in account currency and are divided by ten: `Two_Contract_Minimum`, `Three_Contract_Minimum`, `Four_Contract_Minimum`, `Five_Contract_Minimum`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 169 | $5 | 0.15 | 0.18 | 1.12 | $18,705 |
| Optimized (delivered) | NQ | 449 | $46 | 0.77 | 1.27 | 1.53 | $23,725 |
| Reference set-up | MNQ | 158 | $1 | 0.14 | 0.11 | 1.12 | $1,949 |
| Optimized (delivered) | MNQ | 425 | $5 | 0.75 | 1.24 | 1.51 | $2,468 |
| Reference set-up | ES | 186 | $5 | 0.20 | 0.32 | 1.16 | $12,145 |
| Optimized (delivered) | ES | 449 | $15 | 0.56 | 0.98 | 1.33 | $11,893 |
| Reference set-up | MES | 121 | $0.5 | 0.15 | 0.29 | 1.12 | $1,246 |
| Optimized (delivered) | MES | 283 | $3 | 0.80 | 0.88 | 1.49 | $934 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $5 → $46 (Sharpe 0.15 → 0.77, since 2024 0.18 → 1.27); MNQ $1 → $5 (Sharpe 0.14 → 0.75, since 2024 0.11 → 1.24); ES $5 → $15 (Sharpe 0.20 → 0.56, since 2024 0.32 → 0.98); MES $0.5 → $3 (Sharpe 0.15 → 0.80, since 2024 0.29 → 0.88).
- **With the costs doubled** (net result a day at one contract): NQ $46 → $41; MNQ $5 → $4; ES $15 → $9; MES $3 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 159%; MNQ 162%; ES 223%; MES 159%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$2,485, 2020 $3,920, 2021 −$9,605, 2022 $5,755, 2023 $10,800, 2024 $25,310, 2025 $14,030, 2026 $46,680; ES 2019 −$1,753, 2020 −$2,364, 2021 −$2,338, 2022 $2,689, 2023 $6,024, 2024 $15,852, 2025 $10,120, 2026 $1,947.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $574,391, $127 a day); two thirds up to 13 ($2,484,800, $410 a day); most net result a day at 37 contracts ($7,068,320, $645 a day); participation limit: not met even by one contract (33.2% of the entries and 45.0% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $58,612, $13 a day); two thirds up to 17 ($331,711, $53 a day); most net result a day at 48 contracts ($936,587, $83 a day); participation limit: not met even by one contract (26.8% of the entries and 37.4% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $253,868, $40 a day); two thirds up to 11 ($928,052, $111 a day); most net result a day at 30 contracts ($2,522,837, $169 a day); participation limit: not met even by one contract (17.6% of the entries and 13.1% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $30,072, $7 a day); two thirds up to 15 ($149,655, $25 a day); most net result a day at 42 contracts ($417,281, $39 a day); participation limit: not met even by one contract (18.4% of the entries and 20.8% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the largest size of the tested ladder that still does; 8.1% late there); 90% of the one-contract Sharpe ratio up to 6 ($234 a day, Sharpe 0.67), two thirds up to 8 ($303 a day, Sharpe 0.65); ES: at least nine tenths of the executed exits on time up to 30 contracts (the largest size of the tested ladder that still does; 8.5% late there); 90% of the one-contract Sharpe ratio up to 5 ($63 a day, Sharpe 0.48), two thirds up to 20 ($192 a day, Sharpe 0.37).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.82 against 0.26 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.79 and 0.26): on NQ 0.57 over the whole history and 1.16 for 2024-26 (reference set-up: 0.11 and 0.27), on ES 0.46 and 0.97 (0.25 and 0.44), on MNQ 0.59 and 1.14 (0.21 and 0.20), on MES 0.81 and 0.88 (0.22 and 0.40). **On ES this candidate earned its result in the later years:** 2019 to 2022 net −$3,766 together and 2023 to 2026 net $33,943. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.28 on NQ and 0.12 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.75 and 0.77 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `Bolingerpar` 90 (the smallest value tested); `BarMinutes` 44 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.82. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.73. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.28 (the study's final choice, `s1`, on the same days 0.75, the reference set-up 0.27); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.28 (the study's final choice, `s1`, on the same days 0.75, the reference set-up 0.27); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.33 (the study's final choice, `s1`, on the same days 0.77, the reference set-up 0.28); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.12 (the study's final choice, `s1`, on the same days 0.77, the reference set-up 0.28). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.26) | $5 (0.15 / 0.18; $18,705; 0.19) | $1 (0.14 / 0.11; $1,949; 0.21) | $5 (0.20 / 0.32; $12,145; 0.34) | $0.5 (0.15 / 0.29; $1,246; 0.31) |
| `s1` (0.82), delivered | $46 (0.77 / 1.27; $23,725; 0.87) | $5 (0.75 / 1.24; $2,468; 0.86) | $15 (0.56 / 0.98; $11,893; 0.71) | $3 (0.80 / 0.88; $934; 0.84) |
| `s1b` (0.73) | $32 (0.56 / 1.07; $19,650; 0.76) | $3 (0.58 / 1.04; $1,874; 0.80) | $8 (0.32 / 0.91; $11,605; 0.61) | $2 (0.52 / 0.80; $929; 0.74) |

- Candidate `s1b`, what differs from the delivered settings: `MiddleBandLookback` 2 → 1, bar period (minutes) 44 → 49 (on every market).
