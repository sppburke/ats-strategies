# Strategy 52: the author's open-source classes

Written 2026-11-30 17:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-52.md`](../../strategies/strategy-52.md).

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
- **State:** identical to the author's class at the reference set-up; the search is running.
