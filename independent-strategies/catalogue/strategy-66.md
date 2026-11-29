# Strategy 66: the author's open-source classes

Written 2026-11-29 17:02 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-66.md`](../../strategies/strategy-66.md).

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
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-66.md:7-16`, `strategies/strategy-66.md:40-50`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:81-89`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:99-107`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:125-139`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:161-173`, `data/ocr/2232ee82a3c26f00bcfc40112f6b2dfd28a3da86d4bd5fbdd97f55e33753b75a.txt:3-31`, `data/ocr/d03863d0184da54c8e846fdda3327f755d3a695dee4a17a166df587ef3b438b1.txt:26-43`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:1-2`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:32-72`, `downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs:26-76`, `downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs:79-101`, `downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs:103-124`, `downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Indicators/DoubleStochasticsinput.cs:58-94`, `forwardtest/README.md:6-11`, `forwardtest/book.csv:1-257`.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 24-minute bars; `DStop=97`, `DSbottom=3`, `Rsquaredtop=0.97`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RSquaredPeriod=9`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticsPeriod=9`, `CrossLookback=1`.
- **To know before running it:** uses the author's indicator DoubleStochasticsinput.
- **State:** identical to the author's class at the reference set-up; the search is running.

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
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-66.md:7-16`, `strategies/strategy-66.md:51-59`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:37-41`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:81-89`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:99-107`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:141-145`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:159-173`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:1-2`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:73-91`, `data/ocr/2232ee82a3c26f00bcfc40112f6b2dfd28a3da86d4bd5fbdd97f55e33753b75a.txt:18-35`, `data/ocr/d03863d0184da54c8e846fdda3327f755d3a695dee4a17a166df587ef3b438b1.txt:26-47`, `forwardtest/README.md:6-11`, `forwardtest/book.csv:1-257`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs:26-60`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs:62-77`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs:81-113`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs:117-135`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/DoubleStochasticsinput.cs:58-68`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/DoubleStochasticsinput.cs:72-95`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MACD.cs:61-68`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MACD.cs:89-101`, `downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Indicators/@MACD.cs:104-117`.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 60-minute bars; `DStop=97`, `DSbottom=3`, `Rsquaredtop=0.97`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RSquaredPeriod=9`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticsPeriod=9`, `CrossLookback=1`.
- **To know before running it:** added series follows the primary instrument. uses the author's indicator DoubleStochasticsinput. needs tick data: reconstructing the 1000- and 5000-contract Last-volume series requires historical trades even though the signal reads only the primary bar series.
- **State:** installed; the trade-list comparison with the author's class is queued.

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
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-66.md:7-16`, `strategies/strategy-66.md:32-41`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:2-5`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:83-89`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:97-109`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:123-143`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:161-175`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:181-185`, `content/strategy-descriptions/2023-05-04-strategy-66/index.md:195-201`, `downloads/gsheet/strategy-66-parameters-revised__15ZBrjRo-2biVVBN7ye1SQsnjTfX6RAn5s65J-9JVxeg/sheets/01-sheet1.csv:1-31`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs:35-61`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs:63-78`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs:81-104`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs:106-124`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Indicators/DoubleStochasticsinput.cs:58-68`, `downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Indicators/DoubleStochasticsinput.cs:72-95`.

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

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 53-minute bars; `DStop=97`, `DSbottom=3`, `Rsquaredtop=0.97`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `RSquaredPeriod=9`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmoothPeriod=9`, `DoubleStochasticsPeriod=9`, `ShortCrossLookback=1`, `LongCrossLookback=1`.
- **To know before running it:** adds another instrument: NQ 12-26. uses the author's indicator DoubleStochasticsinput. needs tick data: the fixed NQ 1,000-volume Last series is built from NQ trade ticks, including on ES, MNQ and MES runs.
- **State:** installed; the trade-list comparison with the author's class is queued.
