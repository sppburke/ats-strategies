# Strategy 66: the author's open-source classes

Written 2026-11-29 12:38 Central by `optimized/tools/catalogue_orig.py`. Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-66.md`](../../strategies/strategy-66.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy66a`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy66a.cs`](../../downloads/gdrive/strategy-66a__1Mhn5h3HjvChitk1BaUHJ7FLBRVHGqxvB/src/Strategies/Strategy66a.cs). Calls the author's indicator `DoubleStochasticsinput`.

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

- **State:** waiting for its set-up to be written.

### `Strategy66b`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy66b.cs`](../../downloads/gdrive/strategy-66b__1TxUuxf7U3TTJXfb1wb7ViFQnz0oAlsf6/src/Strategies/Strategy66b.cs). Calls the author's indicator `DoubleStochasticsinput`.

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

- **State:** waiting for its set-up to be written.

### `Strategy66`

*Version:* the author's release.

*Description not written yet (the class's set-up is still being prepared).*

**Files.** [`Strategy66.cs`](../../downloads/gdrive/strategy-66__1HKrFhFxjCNUCnWdZKTR6jHSorI62qdbC/src/Strategies/Strategy66.cs). Calls the author's indicator `DoubleStochasticsinput`.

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

- **State:** waiting for its set-up to be written.
