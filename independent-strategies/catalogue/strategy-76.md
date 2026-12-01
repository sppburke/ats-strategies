# Strategy 76: the author's open-source classes

Written 2026-12-01 09:53 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-76.md`](../../strategies/strategy-76.md).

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
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-76.md:24-37`, `content/strategy-descriptions/2023-12-13-automated-trading-strategy-76-irrational/index.md:124-140`, `content/strategy-descriptions/2023-12-13-automated-trading-strategy-76-irrational/index.md:144-169`, `content/strategy-descriptions/2023-12-13-automated-trading-strategy-76-irrational/index.md:194-202`, `content/strategy-descriptions/2023-12-13-automated-trading-strategy-76-irrational/index.md:214-218`, `data/ocr/24d58de387d41810dc7fc76bf12821c5d8641954988d93b7a340fb577758b389.txt:1-9`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:1-3`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:87`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:1-3`, `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/sheets/01-3-m.csv:104-106`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs:28-65`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs:67-76`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs:80-103`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs:105-128`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:1`, `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/sheets/01-sheet1.csv:293-294`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Indicators/@MACD.cs:61-69`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Indicators/@MACD.cs:77-100`, `downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Indicators/@MACD.cs:104-116`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:57-59`, `data/ocr/518f77bcff6970ef89f99b232e17d901d4f0d07fed1d05426813cdc615f52acd.txt:22`.

**Files.** [`Strategy76.cs`](../../downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Strategies/Strategy76.cs), [`@MACD.cs`](../../downloads/gdrive/strategy-76__1_Zr0vGNZZMBThL2VP6Qbfe6e2dUlK_MI/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

19 rows of the author's own result sheets and posts name this class (11 backtest, 8 forward test), in 10 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 5 minute | 2024-01-01 to 2024-03-22 | $6,559 | 6,560.00 | -$1 | 8 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 107; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 107, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 107 |
| backtest | NQ | 13 minute | 2024-01-01 to 2024-03-22 | $6,009 | 6,010.00 | -$1 | 5 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 105; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 105, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 105 |
| backtest | NQ | 4 minute | 2024-01-01 to 2024-03-22 | $5,565 | 140.13 | -$40 | 8 | `downloads/gsheet/ats-q2-backtest-public__1IPKusuLBGqpJDg57qnxQ4fWpjFkl-qbq41HrPB6aUaE/ATS Q2 Backtest (Public).xlsx`, sheet "3 M", row 106; the same result in `downloads/gsheet/ats-q2-backtest-subscribers__1A5rbdHyNuqoMe-ZJ-fa2tqexx1zBJwmvI5u8eqjg0Dc/ATS Q2 Backtest (Subscribers).xlsx`, sheet "3 M", row 106, `downloads/gsheet/ats-research-trade-stats__1sTJDe_hNP9OqSJ5FUsYcTfH4TmcF9-iwHzMRCOAYW_k/ATS Research Trade Stats.xlsx`, sheet "3 M", row 106 |
| backtest | NQ | 40 minute | 2022-12-22 to 2023-12-22 | $11,510 | 7.47 | -$1,510 | 12 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 87; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 87 |
| forward test | NQ |  |  | $3,980 |  |  | 4 | `downloads/gslides/the-mudder-report-6-21-24__1xNJFTugra_IHrwE122_hUI6u3ohJT8z3hBEN89bSPHE/THe Mudder Report 6_21_24.pdf` |
| forward test | NQ |  | 2023-01-01 to 2024-05-24 | -$1,520 |  |  | 19 | `downloads/gsheet/24-subscribers__1TH6zsM8gpFaLhxUAWUFaCy6ubFN-PXKNahNa0K8ItDY/24_Subscribers.xlsx`, sheet "Sheet1", row 293 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 15).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| EMD | Minute 55 | 2019-01-01 to 2026-11-13 | 199 | $15,615 | 0.13 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 12-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 40-minute bars; `SL=100`, `TP=100`, `NetChangemax=0.1969`, `Netchangemin=-0.06`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `CrossLookbackBars=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: the 150-tick Last series requires tick history for each tested primary contract. The earlier test machine had coverage from late November 2025. Earlier periods need additional tick history. Uses the author's indicator NetChangeOnBarClose (written by Larry Kann and supplied separately with the release). For trade-list parity use NQ 12-26 with matching Last history and session settings. The reference always reads NQ 12-26. The optimized class reads the primary contract, including on other NQ expiries, ES, MNQ and MES. The published SL=100 and TP=100 pass distances of 100 times the entry price to CalculationMode.Percent. That implies a negative long stop price for a positive entry price. Check order acceptance and exits on the parity run.
- **Comparison with the author's class:** 178 identical trades on NQ, 40-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 1.00 against 0.30 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 1.07 against 0.31). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-11-23 or later:** the delivered version makes 116 on NQ and 98 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy76Optimized.cs`](../optimized-originals/Strategy76Optimized.cs), labeled `Strategy76Optimized`; its defaults are the settings for NQ and MNQ on 25-minute bars. ES and MES: 25-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (116 trades), ES (98 trades).
- **Changed from the reference set-up, NQ and MNQ:** `Netchangemin` -0.06 → -2.82, bar period (minutes) 40 → 25.
- **Changed from the reference set-up, ES and MES:** `Netchangemin` -0.06 → -2.82, bar period (minutes) 40 → 25.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 178 | $20 | 0.17 | 0.28 | 1.11 | $72,205 |
| Optimized (delivered) | NQ | 116 | $73 | 0.76 | 1.27 | 1.75 | $36,670 |
| Reference set-up | MNQ | 174 | $2 | 0.18 | 0.29 | 1.11 | $7,471 |
| Optimized (delivered) | MNQ | 113 | $7 | 0.69 | 1.12 | 1.65 | $3,668 |
| Reference set-up | ES | 167 | $12 | 0.25 | 0.41 | 1.17 | $27,717 |
| Optimized (delivered) | ES | 98 | $31 | 0.87 | 1.44 | 2.08 | $11,952 |
| Reference set-up | MES | 163 | $2 | 0.27 | 0.36 | 1.15 | $2,827 |
| Optimized (delivered) | MES | 95 | $4 | 0.83 | 1.09 | 1.73 | $1,208 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $20 → $73 (Sharpe 0.17 → 0.76, since 2024 0.28 → 1.27); MNQ $2 → $7 (Sharpe 0.18 → 0.69, since 2024 0.29 → 1.12); ES $12 → $31 (Sharpe 0.25 → 0.87, since 2024 0.41 → 1.44); MES $2 → $4 (Sharpe 0.27 → 0.83, since 2024 0.36 → 1.09).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $73 → $71; MNQ $7 → $6; ES $31 → $30; MES $4 → $3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 61%; MNQ 70%; ES 54%; MES 72%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $695, 2026 $148,010; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $3,059, 2026 $59,820.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 23: 0.73, 24: 0.63, **25: 1.08**, 26: 0.86, 27: 0.87 (mean 0.83; the five side by side 0.87, mean correlation of their daily results 0.90; 10% of their entries and 98% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 23: 0.46, 24: 0.47, **25: 1.06**, 26: 0.86, 27: 0.90 (mean 0.75; the five side by side 0.79, mean correlation of their daily results 0.86; 9% of their entries and 98% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 17 contracts (capital about $5,144,889, $1,115 a day); two thirds up to 130 ($39,074,402, $6,269 a day); the net result a day still grows at 150 contracts, the largest size searched ($45,057,229, $6,930 a day); participation limit: not met even by one contract (60.3% of the entries and 27.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 33 contracts (capital about $1,015,134, $199 a day); two thirds up to 150 or more (the largest size searched) ($4,597,634, $763 a day); the net result a day still grows at 150 contracts, the largest size searched ($4,597,634, $763 a day); participation limit: up to 1 contract (0.9% of the entries and 1.8% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 37 contracts (capital about $4,151,161, $1,024 a day); two thirds up to 150 or more (the largest size searched) ($16,722,950, $3,562 a day); the net result a day still grows at 150 contracts, the largest size searched ($16,722,950, $3,562 a day); participation limit: not met even by one contract (13.3% of the entries and 1.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 15 contracts (capital about $202,297, $48 a day); two thirds up to 116 ($1,557,820, $272 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,013,334, $324 a day); participation limit: not met even by one contract (15.8% of the entries and 2.1% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-11-23 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 10 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 6.1% late there; 91% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 10 ($732 a day, Sharpe 0.80), two thirds up to 10 ($732 a day, Sharpe 0.80); ES: at least nine tenths of the executed exits on time up to 75 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.3% late there; 81% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 50 ($1,337 a day, Sharpe 0.82), two thirds up to 75 ($1,526 a day, Sharpe 0.69).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 1.00 against 0.30 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 1.07 and 0.31): on NQ 0.81 over the whole history and 1.35 for 2024-26 (reference set-up: 0.19 and 0.32), on ES 0.80 and 1.33 (0.28 and 0.46), on MNQ 0.73 and 1.18 (0.21 and 0.33), on MES 0.77 and 1.01 (0.26 and 0.34). **All of its trades fall on 2025-11-23 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `BarMinutes` 25 (the smallest value tested).
- Candidate `s1` (delivered) scored 1.00. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.88. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.50. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Candidate `s1a` scored 0.37. It was the first study's choice before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s1d` scored 0.52. It was the first study's second candidate before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s2a` scored 0.43. It was the second grid's choice before its study was made again on 2026-12-01 on the sessions from the first trade of any setting on; its runs had been made, so it stays in the comparison.
- The optimizer's run and the final run of `s2` differ by a few fills on one day (2026-09-11: 1,136 and 1,069 ticks in all).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.30) | $20 (0.17 / 0.28; $72,205; 0.26) | $2 (0.18 / 0.29; $7,471; 0.27) | $12 (0.25 / 0.41; $27,717; 0.37) | $2 (0.27 / 0.36; $2,827; 0.30) |
| `s1` (1.00), delivered | $73 (0.76 / 1.27; $36,670; 1.08) | $7 (0.69 / 1.12; $3,668; 0.96) | $31 (0.87 / 1.44; $11,952; 1.06) | $4 (0.83 / 1.09; $1,208; 0.89) |
| `s1a` (0.37) | $16 (0.15 / 0.26; $76,747; 0.19) | $2 (0.16 / 0.26; $7,999; 0.20) | $18 (0.42 / 0.70; $17,522; 0.61) | $2 (0.41 / 0.54; $1,848; 0.50) |
| `s1b` (0.88) | $70 (0.75 / 1.24; $36,670; 1.07) | **$7 (0.74 / 1.19; $3,668; 1.03)** | $22 (0.59 / 0.97; $14,307; 0.72) | $3 (0.67 / 0.88; $1,380; 0.70) |
| `s1d` (0.52) | $33 (0.32 / 0.53; $54,409; 0.42) | $3 (0.29 / 0.47; $5,456; 0.37) | $18 (0.43 / 0.71; $14,431; 0.57) | $3 (0.60 / 0.79; $1,145; 0.70) |
| `s2` (0.50) | $62 (0.65 / 1.07; $30,607; 0.81) | $6 (0.60 / 0.97; $3,088; 0.74) | $7 (0.19 / 0.31; $16,518; 0.29) | $1 (0.12 / 0.16; $1,338; 0.16) |
| `s2a` (0.43) | $27 (0.25 / 0.41; $80,461; 0.47) | $0.3 (0.03 / 0.04; $9,300; 0.19) | $15 (0.33 / 0.55; $25,048; 0.43) | $3 (0.57 / 0.75; $2,244; 0.63) |

- Candidate `s1a`, what differs from the delivered settings: `Netchangemin` -2.82 → -0.06, `SL` 100 → 0.01, bar period (minutes) 25 → 40 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `MacdFastPeriod` 12 → 16, `MacdSignalPeriod` 9 → 6, `MacdSlowPeriod` 26 → 38 (on every market).
- Candidate `s1d`, what differs from the delivered settings: `MacdFastPeriod` 12 → 16, `MacdSignalPeriod` 9 → 6, `MacdSlowPeriod` 26 → 38, `Netchangemin` -2.82 → -0.06, `SL` 100 → 0.01, bar period (minutes) 25 → 40 (on every market).
- Candidate `s2`, what differs from the delivered settings: `NetChangemax` 0.1969 → 0.147675, `Netchangemin` -2.82 → -0.06, `SL` 100 → 0.01, bar period (minutes) 25 → 55 (on every market).
- Candidate `s2a`, what differs from the delivered settings: `MacdSignalPeriod` 9 → 11, `MacdSlowPeriod` 26 → 20, `Netchangemin` -2.82 → -0.06, `SL` 100 → 0.01, bar period (minutes) 25 → 32 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 576 sets per market.

First-grid choice: MacdFastPeriod=12.0, MacdSignalPeriod=9.0, MacdSlowPeriod=26.0, NetChangemax=0.1969, Netchangemin=-0.0600000000000001, SL=0.01, TP=100.0, BarMinutes=40.0 (NQ); MacdFastPeriod=12.0, MacdSignalPeriod=9.0, MacdSlowPeriod=26.0, NetChangemax=0.1969, Netchangemin=-0.0600000000000001, SL=0.01, TP=100.0, BarMinutes=40.0 (ES).
Bars: [25, 40, 55] -> [25, 32, 40, 48, 55] (refined: half-gaps (neighbours and midpoints)).

- MacdFastPeriod: NQ [12.0], ES [12.0] (refined: half-gaps (dropped: grid cap))
- MacdSignalPeriod: NQ [9, 11, 13], ES [9, 11, 13] (upper edge, beyond it)
- MacdSlowPeriod: NQ [14, 20, 26], ES [14, 20, 26] (lower edge, beyond it)
- NetChangemax: NQ [0.09845, 0.147675, 0.1969], ES [0.09845, 0.147675, 0.1969] (lower edge, beyond it)
- Netchangemin: NQ [-0.06, 2.7, 5.46], ES [-0.06, 2.7, 5.46] (upper edge, beyond it)
- SL: NQ [0.005, 0.0075, 0.01], ES [0.005, 0.0075, 0.01] (lower edge, beyond it)
- TP: NQ [100.0], ES [100.0] (upper edge is an 'off' value: kept)

Sets per market per bar period: 243; per market: 1215.

</details>

- **Independent review** ([b15](../optimized-originals/reviews/b15.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 2, 3, 10, 11, 12; corrected or answered since: 1, 2, 3, 10, 11, 12. The reviewer on the weight of the evidence (figures as they were on that day): Across 576 and 1,215 sets, the delivered neighborhood averaged 0.368, with neighbors from −0.006 to 0.886. Doubled costs leave $29/$15 per day on NQ/ES, but the best 5% supply 200%/153% of net. All 682 reference exits were session closes. Its percent inputs of 100 imply a long target at 101 times entry and a negative stop price at positive entry prices. The selected 1% stop fired 48/15 times on the minis. The later five-bar scores average 0.26/0.46.
- **Independent review** ([b19](../optimized-originals/reviews/b19.md), 2026-12-01 08:50; another model recomputed the choice and the figures from the raw run records): no finding concerns this class alone. The reviewer on the weight of the evidence (figures as they were on that day): The grids admitted 436/576 and 1,215/1,215 sets, with 53/252 and 131/252 overfitting splits. All nine immediate neighbors of the delivery scored positively, from 0.77 to 2.29. All 116 NQ and 98 ES trades exited at session close. The published percent brackets of 100 provided no observed protection. The best 5% supplied 61%/54% of mini net. Doubled costs leave $71.20/$29.52 per day, almost entirely from 2026.
