# Strategy 58: the author's open-source classes

Written 2026-11-30 15:14 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-58.md`](../../strategies/strategy-58.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Blockbaby2`

*Version:* the author's release.

Blockbaby2 buys when price crosses down through a manually chosen support and sells short when it crosses up through a manually chosen resistance. The trader supplies four fixed price levels, and the strategy manages entries with a currency target and stop.

- **Entry rule:** On each primary-series update, the four conditions run independently and in order. EnterShort issues a market order when Close crosses above ConstantLines.Line2 (Resistance1) within one bar. EnterLong buys when Close crosses below Line1 (Support1), EnterShort sells short when Close crosses above Line4 (Resistance2), then EnterLong buys when Close crosses below Line3 (Support2), each with the same one-bar lookback. A touch alone does not cross the line. The code sets Calculate=Calculate.OnEachTick, so in real time the developing bar can signal before its close.
- **Exits:** At State.DataLoaded, SetProfitTarget and SetStopLoss configure a managed limit target and stop-market loss order for all entry signals, in CalculationMode.Currency. The source defaults are TP=200 and SL=200. The final false argument to SetStopLoss selects a non-simulated stop. Opposite market entries can reverse the position. IsExitOnSessionCloseStrategy=true enables the native session-close exit, with ExitOnSessionCloseSeconds=30 in real time.
- **Filters and limits:** The code accepts only BarsInProgress equal to zero and returns while CurrentBars[0] is below 1. Native settings include BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no separate entry window, weekday, date, flat-position or volume filter. Support1=1000, Support2=1000, Resistance1=1000 and Resistance2=1000 put all four lines at the same price until the user changes them. All six inputs are integers with minimum 1.
- **Size:** All four market entry calls pass Convert.ToInt32(DefaultQuantity) with an empty signal name. The source does not assign a numeric order quantity or increase size after wins or losses.
- **Documented set-up:** The December 3, 2022 release specifies RTY one-minute bars evaluated on each tick. For the November 11 through December 2 example, the first resistance was 1900 and the second was 1911. The first support was 1877 and the second was 1833. The narrative gives a $280 target and a $200 stop, with a stop of about $1,000 for 58b. The command summary reverses the smaller amounts, listing a $200 target with a $280 or $1,000 stop. The author confirmed 280/200 TP/SL on December 16. The 60-minute RTY chart is for selecting levels. Its 6 p.m. to 5 p.m. Eastern session is 5 p.m. to 4 p.m. Central, with no coded entry window. The author’s general session-template instruction was CME US Index Futures ETH.
- **Needs:** NinjaTrader ConstantLines takes Close, Support1, Resistance1, Support2 and Resistance2 in that order, and the strategy adds it to the chart. The download includes NinjaTrader’s own @ConstantLines.cs. It writes each nonzero input to its current-bar plot. The strategy uses only the primary data series. Reproducing intrabar crossings requires the individual ticks as well as the fixed levels for that period.
- **Limits:** The author used about 50 days of hourly data to identify recurrent reversal prices, revisited the levels at the close at most once a day and sometimes reused them for weeks. The source contains neither the manual level-selection process nor a date-by-date level history. The four fixed prices produce entry signals when crossed. A target, stop or session close can then exit the trade. The author specifically cautioned about long backtests with changing levels.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Strategies/Blockbaby2.cs:25-61`, `downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Strategies/Blockbaby2.cs:63-77`, `downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Strategies/Blockbaby2.cs:79-111`, `downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Strategies/Blockbaby2.cs:113-152`, `strategies/strategy-58.md:7-13`, `strategies/strategy-58.md:24-31`, `content/strategy-descriptions/2022-12-03-automated-trading-strategy-58/index.md:97-103`, `content/strategy-descriptions/2022-12-03-automated-trading-strategy-58/index.md:142-159`, `content/strategy-descriptions/2022-12-03-automated-trading-strategy-58/index.md:159-179`, `content/strategy-descriptions/2022-12-03-automated-trading-strategy-58/index.md:197-222`, `content/strategy-descriptions/2022-12-03-automated-trading-strategy-58/index.md:260-268`, `content/strategy-descriptions/2022-12-03-automated-trading-strategy-58/comments.md:29-51`, `content/the-mudder-report/2022-12-19-the-mudder-report-20-121122-121622/index.md:104-113`, `downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Indicators/@ConstantLines.cs:1-3`, `downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Indicators/@ConstantLines.cs:59-65`, `content/newsletter/2022-05-26-frequently-asked-questions/index.md:88`, `content/newsletter/2023-01-02-automated-trading-strategies-january-5bd/index.md:264-266`.

**Files.** [`Blockbaby2.cs`](../../downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Strategies/Blockbaby2.cs), [`@ConstantLines.cs`](../../downloads/gdrive/copy-of-strategy-58__1ckqPbEeq_qfHv1D985rVWVukiUVY0yyD/src/Indicators/@ConstantLines.cs).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| RTY | Minute 1 | 2019-01-01 to 2026-11-13 |  |  |  | no_trades |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): RTY 1-minute bars; `TP=280`, `SL=200`, `Support1=1877`, `Support2=1833`, `Resistance1=1900`, `Resistance2=1911`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `CrossLookbackBars=1`.
- **To know before running it:** The author's recipe is for RTY; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Needs tick data: Live Calculate.OnEachTick can enter on a crossing within the primary bar. The author generally recommended High tick fills. This release specifies tick calculation only. The study uses High one-minute fills and evaluates historical entry signals at bar close. Replaying intrabar updates requires historical ticks and a separate Tick Replay run with Standard fills. The four levels are absolute prices selected manually. Raw RTY parity is expected to give no NQ trades. For a study-market comparison, apply that market’s levels to both classes. Static NQ and ES levels are pre-window study approximations and can remain out of range for years. They cannot reproduce the author’s ongoing manual level selection.
- **Comparison with the author's class:** 362 identical trades on NQ, 1-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
