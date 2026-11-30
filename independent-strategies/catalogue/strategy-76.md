# Strategy 76: the author's open-source classes

Written 2026-11-29 21:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-76.md`](../../strategies/strategy-76.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

The forward-test table saved on 2026-11-17 has no deployment of this strategy number.

## Classes

### `Strategy76`

*Version:* the author's release.

Strategy 76 buys a bullish MACD crossover on the primary chart when the NQ tick-series net change meets either of two thresholds. A percentage stop, a percentage target and the session close govern the exit.

- **Entry rule:** At each eligible primary close, CrossAbove(MACD1.Default, MACD1.Avg, 1) tests the current crossover of the 12/26 MACD on primary Close above its nine-bar EMA. The first branch requires the latest NetChangeOnBarClose1[0] on Closes[1] to be strictly above NetChangemax. A separate branch tests the same crossover and accepts values at or below Netchangemin. Each qualifying branch submits an EnterLong market order.
- **Exits:** The managed stop-market and profit-target limit orders use CalculationMode.Percent from the entry price. Their defaults are SL=0.02 and TP=0.15. The stop is submitted with simulated handling disabled. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose. Only BarsInProgress index 0 processes entries. CurrentBars[0] must be at least 1 and CurrentBars[1] at least 0. BarsRequiredToTrade=1, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The strategy has no intraday time filter.
- **Size:** Both market orders pass Convert.ToInt32(DefaultQuantity). The release describes one contract per instrument.
- **Documented set-up:** In December 2023 the author showed NQ and MNQ at 74 minutes, ES and MES at 79 and EMD at 55. The listed inputs were 1 for SL, 3 for TP, 1 for NetChangemax and -1 for Netchangemin. The proposed NQ forward-test charts were 74, 45 and 79 minutes. The Q1 2024 sheet lists NQ 40 minutes for December 22, 2022 through December 22, 2023. Both exit inputs were 100, with upper and lower net-change thresholds of 0.1969 and -0.06. The Q2 sheet covers January 1 through March 22, 2024 and keeps both exit inputs at 100. The upper and lower thresholds were 0.9 and -2.82 on NQ 13-minute bars and 2.63 and -1.1 on NQ 4- and 5-minute bars. The sheet gives no intraday window for these rows. On July 15 the author published the March 20 live portfolio showing Strategy76 on NQ 06-24, 40-minute bars with the Q1 inputs.
- **Needs:** The primary Close series supplies NinjaTrader's MACD. NetChangeOnBarClose uses Closes[1] from the added NQ 12-23 150-tick Last series, which needs NQ tick history. The author describes its output as the percentage price change since the open, credits Larry Kann and instructs users to install the Net Change Indicator package before the strategy. For other primary markets the release tells users to change the embedded instrument.
- **Limits:** The equal defaults NetChangemax=0.05 and Netchangemin=0.05 cover every finite net-change value, making the crossover sufficient once the bar checks pass. The lower branch includes equality, which the December prose omits. Overlapping thresholds can reach both entry calls on the same close. The release suggests delaying the start by one hour, which would require a time filter. SL and TP pass directly into CalculationMode.Percent without a conversion from whole percentage points.
- **Written from** (file and lines, as they stood on 2026-11-29): `strategies/strategy-76.md:24-37`, `content/strategy-descriptions/2023-12-13-automated-trading-strategy-76-irrational/index.md:124-140`, `content/strategy-descriptions/2023-12-13-automated-trading-strategy-76-irrational/index.md:144-169`, `content/strategy-descriptions/2023-12-13-automated-trading-strategy-76-irrational/index.md:194-202`, `content/strategy-descriptions/2023-12-13-automated-trading-strategy-76-irrational/index.md:214-218`, `data/ocr/24d58de387d41810dc7fc76bf12821c5d8641954988d93b7a340fb577758b389.txt:1-9`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:87`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:104-106`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs:28-65`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs:67-76`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs:80-103`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs:105-128`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:293-294`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Indicators/@MACD.cs:61-69`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Indicators/@MACD.cs:77-100`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Indicators/@MACD.cs:104-116`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:57-59`, `data/ocr/518f77bcff6970ef89f99b232e17d901d4f0d07fed1d05426813cdc615f52acd.txt:22`.

**Files.** [`Strategy76.cs`](../../downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs), [`@MACD.cs`](../../downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

19 rows of the author's own result sheets and posts name this class (11 backtest, 8 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 5 minute | 2024-01-01 to 2024-03-22 | $6,559 | 6,560.00 | -$1 | 8 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 107; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 107, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 107 |
| backtest | NQ | 13 minute | 2024-01-01 to 2024-03-22 | $6,009 | 6,010.00 | -$1 | 5 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 105; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 105, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 105 |
| backtest | NQ | 4 minute | 2024-01-01 to 2024-03-22 | $5,565 | 140.13 | -$40 | 8 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 106; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 106, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 106 |
| backtest |  |  | 2022-12-22 to 2023-12-22 | $11,510 | 7.47 | -$1,510 | 12 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 87 |
| backtest | NQ | 40 minute | 2022-12-22 to 2023-12-22 | $11,510 | 7.47 | -$1,510 | 12 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 87 |
| forward test | NQ |  |  | $3,980 |  |  | 4 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 15).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| EMD | Minute 55 | 2019-01-01 to 2026-11-13 | 199 | $15,615 | 0.13 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract (report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 40-minute bars; `SL=100`, `TP=100`, `NetChangemax=0.1969`, `Netchangemin=-0.06`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookbackBars=1`.
- **To know before running it:** added series follows the primary instrument. needs tick data: the 150-tick Last series requires tick history for each tested primary contract. The earlier test machine had coverage from late November 2025. Earlier periods need additional tick history. uses the author's indicator NetChangeOnBarClose (written by Larry Kann and supplied separately with the release). For trade-list parity use NQ 12-26 with matching Last history and session settings. The reference always reads NQ 12-26. The optimized class reads the primary contract, including on other NQ expiries, ES, MNQ and MES. The published SL=100 and TP=100 pass distances of 100 times the entry price to CalculationMode.Percent. That implies a negative long stop price for a positive entry price. Check order acceptance and exits on the parity run.
- **State:** installed; the trade-list comparison with the author's class is queued (offline compile check bypassed by hand (2026-11-29): the class uses the third-party indicator NetChangeOnBarClose, which is a compiled DLL installed on the test machine (NetChangeIndicator.dll) and not referenced by the offline check; NinjaTrader compiles it at the install).
