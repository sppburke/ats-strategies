# Strategy 8: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-8.md`](../../strategies/strategy-8.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 8 | NQ | Core | live | 49 | 167 | 58.7 | 0.93 | -$10,840 | -$221 | -$62,550 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 196). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy8`

*Version:* the author's release.

Strategy8 compares the direction of five indicator series at each primary bar close. Five rising readings can trigger a short during a one-hour morning window, while five flat or falling readings can trigger a long throughout the session.

- **Entry rule:** The strategy computes DoubleStochastics(Close, 10).K, RSS(Close, 10, 40, 5), PFE(Close, 14, 10), and DoubleStochasticsinput with period 10 on each of RSS and PFE. It checks the K plot of both custom indicators. A short market entry requires each current reading to rise from its preceding-bar reading and the current primary bar timestamp to be strictly after 10:30:00 and strictly before 11:30:00 Eastern. The long market entry requires every IsRising test to return false, which includes unchanged readings, and has no clock filter. A mix of rising and non-rising readings produces no order.
- **Exits:** An opposite market entry reverses an open position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class submits no explicit stop, profit target or window-end exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose, BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The update returns for any non-primary series or if the primary bar index is below 1. SL=400 is the only strategy input and accepts integers of at least 1.
- **Size:** Both market entries pass Convert.ToInt32(DefaultQuantity). No strategy-specific sizing input or scale-in rule is present.
- **Documented set-up:** The January 2021 release gives a 10-period price stochastic, RSS periods 10/40/5, PFE periods 14/10 and the 10:30–11:30 Eastern short window. In July 2021, before the move to NT8, the author compared 36 Renko with 36 range bars and reported running Strategy 8 on Renko in simulation. The March 2021–March 2022 table specifies NQ, 36-range bars, both directions, a secondary one-tick series and session autoclose at 17:00 Eastern (16:00 Central). The September 2022 master sheet lists NQ September 2022 on 3-minute bars and ES September 2022 on 2-minute bars for September 1, 2021 through September 2, 2022, both with SL=400. The same sheet gives minute periods for 19 other markets, all with SL=400. They are FDAX 28, ZS 25, GC 51, KC 22, CC 28, ZC 42, 6B 56, ZW 57, HG 68, GE 20, YM 118, SI 109, 6E 110, RTY 102, CL 101, ZN 102, ZB 113, CT 105 and N1U 70. The author recommends the CME US Index Futures ETH session template for reproducing index-futures backtests. The November 2026 forward-test book records NQ. The source does not say which bars or settings that deployment used.
- **Needs:** The strategy calls NinjaTrader DoubleStochastics, RSS and PFE and the separately supplied DoubleStochasticsinput indicator. The latter applies its stochastic calculation to the incoming RSS or PFE series and exposes K. The strategy adds no data series or tick update requirement. The source sets OrderFillResolution=OrderFillResolution.Standard. The author’s general backtest guidance for single-series strategies specifies High fill resolution on tick data.
- **Limits:** The release calls the long condition “falling.” In the code a flat reading satisfies the false IsRising test. Although SL=400 appears in the settings and in the September 2022 result sheet, the trading code never reads SL. The older performance sheet specifies a secondary one-tick series. The author describes how High order fill resolution can supply secondary data in the Analyzer. The downloadable class itself adds no series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-8/index.md:1-7`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-8/index.md:63-81`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-8/index.md:91-93`, `strategies/strategy-8.md:21-40`, `downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/src/Strategies/Strategy8.cs:28-71`, `downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/src/Strategies/Strategy8.cs:75-113`, `downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/src/Indicators/DoubleStochasticsinput.cs:45-69`, `downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/src/Indicators/DoubleStochasticsinput.cs:72-107`, `content/ats-research/2021-07-05-research-question-what-if-we-use/index.md:39-53`, `content/ats-research/2021-07-05-research-question-what-if-we-use/index.md:78-82`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:17-17`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:1-5`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:77-81`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:141-145`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:12-12`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:16-16`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:69-89`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:94-114`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:126-136`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:146-148`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:179-179`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:228-228`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:85-88`, `strategies/strategy-8.md:47-53`, `forwardtest/book.csv:196-196`, `independent-strategies/catalogue/strategy-8.md:19-23`, `content/the-mudder-report/2022-04-04-the-mudder-report-backtest-audit/index.md:105-105`, `content/newsletter/2022-03-26-automated-trading-strategies-march/index.md:100-100`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`.

**Files.** [`Strategy8.cs`](../../downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/src/Strategies/Strategy8.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/copy-of-strategy-8-nt8__1T2YjuWyEU34UPsLx9Sf3SVZJXnd-Ghhj/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`. A Central-time copy is used on the test machine.

**The author's published back-tests and sheets.**

23 rows of the author's own result sheets and posts name this class (21 optimization, 2 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $22,740 | 1.03 | -$51,245 | 2,129 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:17` |
| optimization | FDAX | 28 Minute | 2021-09-01 to 2022-09-02 | $30,850 | 1.09 | -$37,875 | 348 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 69 |
| optimization | KC | 22 Minute | 2021-09-01 to 2022-09-02 | $22,106 | 1.19 | -$17,100 | 316 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 82 |
| optimization | YM | 118 Minute | 2021-09-01 to 2022-09-02 | $18,535 | 1.15 | -$18,415 | 240 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 114 |
| optimization | ZS | 25 Minute | 2021-09-01 to 2022-09-02 | $17,812 | 1.19 | -$10,138 | 326 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 74 |
| optimization | GC | 51 Minute | 2021-09-01 to 2022-09-02 | $17,720 | 1.12 | -$18,290 | 319 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 80 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 22).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 915 | -$47,140 | -1.30 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 3-minute bars; `SL=400`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ShortStartHour=9`, `ShortStartMinute=30`, `ShortStartSecond=0`, `ShortEndHour=10`, `ShortEndMinute=30`, `ShortEndSecond=0`, `PriceStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssLength=5`, `RssStochasticsPeriod=10`, `PfePeriod=14`, `PfeSmooth=10`, `PfeStochasticsPeriod=10`.
- **To know before running it:** The comparison below is made with the Central-time copy of the author's class (its clock times and weekday tests shifted by one hour to the clock of the machine that ran the tests). Uses the author's indicator DoubleStochasticsinput. SL is displayed but never read by the order logic. Author’s High one-tick fill convention; study uses High one-minute fills.
- **State:** installed; the trade-list comparison with the author's class is queued.
