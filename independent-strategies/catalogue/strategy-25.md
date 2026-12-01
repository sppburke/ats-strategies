# Strategy 25: the author's open-source classes

Written 2026-12-01 06:03 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-25.md`](../../strategies/strategy-25.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 25 | NQ | Observe | live | 4 | 2 | 50 | 1.78 | $3,140 | $785 | -$4,035 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 76). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy25`

*Version:* the author's release.

The strategy uses volume-weighted moving-average crosses on two NQ time frames. It checks the 15-minute input for short entries and the 5-minute input for long entries whenever the primary bar closes.

- **Entry rule:** Calculate=Calculate.OnBarClose. After the series guards pass, CrossBelow(VWMA1, VWMA2, 1) on 15-minute closes requests a short market entry when the 90-bar VWMA crosses below the 180-bar VWMA over a one-bar lookback. A separate CrossAbove(VWMA3, VWMA4, 1) on 5-minute closes then requests a long market entry when the 90-bar VWMA crosses above the 180-bar VWMA over a one-bar lookback. Both calls use an empty signal name. If both crosses qualify on one primary update, the short call comes first.
- **Exits:** An opposite managed market entry can reverse the open position. The class contains no separate exit, stop-loss or profit-target order. Its native defaults are IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The class description and release post instruct the operator to disable that exit.
- **Filters and limits:** Only BarsInProgress=0 reaches the entry logic. All three CurrentBars indexes must be at least 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. There is no time-of-day or weekday gate. The two public parameters default to VMA1period=45 and VMA2period=180, but neither is read by an indicator or signal.
- **Size:** EnterShort and EnterLong both pass Convert.ToInt32(DefaultQuantity). The class has no sizing formula. The June 2024 portfolio announcement specifies one contract. The July update allows up to five successive one-contract entries in the same direction.
- **Documented set-up:** The 2021 release gives NQ, a 5-minute long input and a 15-minute short input with 90/180 VWMAs and no exit at 5 p.m. Eastern (4 p.m. Central). A March 2022 results sheet lists 5-minute NQ for both legs and no exit on close, while the downloaded code fixes the short input at 15 minutes. The sheet ending December 2022 lists 46-minute NQ at 45/180 under a 5 p.m. Eastern autoclose header. The sheet ending September 2023 lists 32-minute NQ and ES at 45/180. The Q1 2024 table lists 70-, 66- and 65-minute NQ charts at 45/180. The Q3 2024 portfolio, scheduled to start July 7, lists 15- and 66-minute NQ and 61-minute ES at VMA1period=45 and VMA2period=180. Its sheet gives no per-strategy session window. On July 15 the author reported that each Q3 strategy could take up to five entries per direction.
- **Needs:** The NinjaTrader VWMA uses close and volume data. The archive includes the NinjaTrader VWMA source. The strategy adds 5-minute and 15-minute Last-price series for NQ 06-23. The signal runs on minute-bar inputs and has no added tick series.
- **Limits:** The downloaded strategy always draws the two indicator inputs from its named NQ contract, including when a different primary market submits orders. Its code declares OrderFillResolution=OrderFillResolution.High even though the class adds two series. The 2026 forward-test listing does not establish which settings that deployment used.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-25.md:7-13`, `strategies/strategy-25.md:20-31`, `strategies/strategy-25.md:33-39`, `content/strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md:45-65`, `content/strategy-descriptions/2021-08-04-automated-trading-strategy-25/index.md:96-107`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs:26-35`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs:38-75`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs:79-115`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Indicators/@VWMA.cs:29-38`, `downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Indicators/@VWMA.cs:55-89`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:30-30`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:45-45`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:1-2`, `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.txt:48-49`, `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/sheets/01-sheet1.csv:22-24`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:52-55`, `content/the-mudder-report/2024-06-30-q3-2024-ats-forward-test-portfolio/index.md:63-67`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:1-1`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:96-96`, `downloads/gsheet/ats-q3-2024-forward-test__1dCqpeiRSG014QdWqWfdqU5MN4tbOU4nUAZRTTVbV4HE/sheets/01-v1.csv:102-103`, `content/ats-research/2024-09-15-2024-q4-forward-test-update/index.md:217-220`, `content/the-mudder-report/2024-07-15-mudder-report-live-test-strategies/index.md:95-97`.

**Files.** [`Strategy25.cs`](../../downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Strategies/Strategy25.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-25-nt8__1u1iK4laV28KcmeMuEOY5s6CaRBEhBTdQ/src/Indicators/@VWMA.cs).

**The author's published back-tests and sheets.**

67 rows of the author's own result sheets and posts name this class (43 forward test, 24 backtest), in 17 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 70 minute | 2022-12-22 to 2023-12-22 | $56,895 | 5.74 | -$5,500 | 40 | `downloads/gsheet/ats-q1-2024-backtest-public__1cWD4kultA2fHq3V27b2VE4LvYNYl9hhFeBLtjxoAJSM/ATS Q1 2024 Backtest (Public).xlsx`, sheet "Sheet1", row 22; the same result in `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 22 |
| backtest | NQ | 66 minute | 2022-12-22 to 2023-12-22 | $30,815 | 3.70 | -$3,050 | 34 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 23 |
| backtest | NQ | 65 minute | 2022-12-22 to 2023-12-22 | $30,770 | 3.50 | -$7,955 | 33 | `downloads/gsheet/ats-q1-2024-backtest-subscribers__1tDAh1SRoR1FDTwUUm5_PzLb3nojRgRkpI9WvoRF0NBw/ATS Q1 2024 Backtest (Subscribers).xlsx`, sheet "Sheet1", row 24 |
| backtest | NQ | 32 minute | 2022-09-08 to 2023-09-08 | $49,615 | 2.41 | -$7,165 | 58 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart-public-version__1KU_Q5AUl2omeytIEuGFYO5wjzdIPg24u/ATS Mudder Report, Q3 Backtest Performance Chart_Public Version.pdf`; the same result in `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | ES | 32 minute | 2022-09-08 to 2023-09-08 | $28,987 | 2.37 | -$5,950 | 58 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |
| backtest | YM | 32 minute | 2022-09-08 to 2023-09-08 | $21,335 | 2.69 | -$3,910 | 32 | `downloads/gdrive/ats-mudder-report-q3-backtest-performance-chart__1o5pZxehVi4Nus13EAGipxuz2Ks2BHNoL/ATS Mudder Report, Q3 Backtest Performance Chart.pdf` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 45).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 30 | 2019-01-01 to 2026-11-13 | 606 | $38,035 | 0.15 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do (the file as downloaded makes 0 trades there), on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 66-minute bars; `VMA1period=45`, `VMA2period=180`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `ShortFastPeriod=90`, `ShortSlowPeriod=180`, `LongFastPeriod=90`, `LongSlowPeriod=180`, `ShortCrossLookback=1`, `LongCrossLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). The original VMA1period and VMA2period properties are unused. The reference names NQ 12-26 even on other primaries. Use NQ 12-26 for trade-list parity. Use Standard fill resolution for the multi-series strategy despite its native High default. Q3 2024 permits up to five one-contract entries in the same direction.
- **Comparison with the author's class:** 288 identical trades on NQ, 66-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False, `EntriesPerDirection` 5 in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.69 against -0.17 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.80 against -0.09). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy25Optimized.cs`](../optimized-originals/Strategy25Optimized.cs), labeled `Strategy25Optimized`; its defaults are the settings for NQ and MNQ on 88-minute bars. ES and MES: 88-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (334 trades), ES (436 trades).
- **Changed from the reference set-up, NQ and MNQ:** `LongCrossLookback` 1 → 4, `LongFastPeriod` 90 → 122, `LongSlowPeriod` 180 → 126, `ShortSlowPeriod` 180 → 292, bar period (minutes) 66 → 88.
- **Changed from the reference set-up, ES and MES:** `LongCrossLookback` 1 → 4, `LongFastPeriod` 90 → 122, `LongSlowPeriod` 180 → 126, `ShortSlowPeriod` 180 → 292, bar period (minutes) 66 → 88.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 284 | −$74 | −0.12 | 0.08 | 0.98 | $519,643 |
| Optimized (delivered) | NQ | 323 | $868 | 0.64 | 0.62 | 1.13 | $495,423 |
| Reference set-up | MNQ | 257 | −$12 | −0.18 | −0.82 | 0.96 | $77,321 |
| Optimized (delivered) | MNQ | 359 | $79 | 0.60 | 0.61 | 1.12 | $60,710 |
| Reference set-up | ES | 306 | $10 | 0.03 | 0.09 | 1.01 | $290,928 |
| Optimized (delivered) | ES | 430 | $496 | 0.69 | 1.20 | 1.14 | $265,368 |
| Reference set-up | MES | 178 | −$13 | −0.36 | −0.11 | 0.93 | $27,519 |
| Optimized (delivered) | MES | 200 | $46 | 0.61 | 0.87 | 1.12 | $26,096 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **More than one contract at once:** every entry is one contract, but entries add up: the delivered settings held up to 5 on NQ, 5 on MNQ, 5 on ES, 5 on MES at the same time. The results below (and the sizes of the capacity tables) count every entry as one contract, so the exposure and the margin are that many times larger than "one contract" says.
- **Net result a day at one contract, reference set-up → delivered:** NQ −$74 → $868 (Sharpe −0.12 → 0.64, since 2024 0.08 → 0.62); MNQ −$12 → $79 (Sharpe −0.18 → 0.60, since 2024 −0.82 → 0.61); ES $10 → $496 (Sharpe 0.03 → 0.69, since 2024 0.09 → 1.20); MES −$13 → $46 (Sharpe −0.36 → 0.61, since 2024 −0.11 → 0.87).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $868 → $860; MNQ $79 → $78; ES $496 → $488; MES $46 → $45.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 47%; MNQ 72%; ES 48%; MES 59%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $140,192, 2020 $461,128, 2021 $343,717, 2022 −$452,138, 2023 $459,826, 2024 $65,647, 2025 $439,431, 2026 $308,088; ES 2019 $130,812, 2020 −$51,452, 2021 $240,022, 2022 −$190,706, 2023 $152,651, 2024 $264,993, 2025 $189,185, 2026 $273,351.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 82: 0.66, 85: 0.72, **88: 0.67**, 91: 0.87, 94: 0.50 (mean 0.68; the five side by side 0.71, mean correlation of their daily results 0.90; 1% of their entries and 2% of their exits fall on the same time and side as one on another of the five charts); ES 82: 0.88, 85: 0.64, **88: 0.92**, 91: 0.68, 94: 0.73 (mean 0.77; the five side by side 0.81, mean correlation of their daily results 0.87; 2% of their entries and 3% of their exits fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 150 or more (the largest size searched) contracts (capital about $648,421,694, $118,137 a day); two thirds up to 150 or more (the largest size searched) ($648,421,694, $118,137 a day); the net result a day still grows at 150 contracts, the largest size searched ($648,421,694, $118,137 a day); participation limit: not met even by one contract (66.6% of the entries and 51.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 150 or more (the largest size searched) contracts (capital about $63,002,205, $10,831 a day); two thirds up to 150 or more (the largest size searched) ($63,002,205, $10,831 a day); the net result a day still grows at 150 contracts, the largest size searched ($63,002,205, $10,831 a day); participation limit: not met even by one contract (53.2% of the entries and 50.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 150 or more (the largest size searched) contracts (capital about $341,716,355, $68,514 a day); two thirds up to 150 or more (the largest size searched) ($341,716,355, $68,514 a day); the net result a day still grows at 150 contracts, the largest size searched ($341,716,355, $68,514 a day); participation limit: not met even by one contract (40.2% of the entries and 39.8% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 150 or more (the largest size searched) contracts (capital about $35,755,708, $6,231 a day); two thirds up to 150 or more (the largest size searched) ($35,755,708, $6,231 a day); the net result a day still grows at 150 contracts, the largest size searched ($35,755,708, $6,231 a day); participation limit: not met even by one contract (47.0% of the entries and 40.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 3 contracts (the largest size of the tested ladder that still does; 9.2% late there; 85% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 3 ($2,312 a day, Sharpe 0.61), two thirds up to 3 ($2,312 a day, Sharpe 0.61); ES: at least nine tenths of the executed exits on time up to 4 contracts (the largest size of the tested ladder that still does; 1.4% late there; 99% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 4 ($1,974 a day, Sharpe 0.69), two thirds up to 4 ($1,974 a day, Sharpe 0.69).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.69 against −0.17 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.80 and −0.09): on NQ 0.79 over the whole history and 0.56 for 2024-26 (reference set-up: −0.16 and 0.11), on ES 0.69 and 1.15 (−0.13 and −0.17), on MNQ 0.75 and 0.53 (0.01 and −0.74), on MES 0.47 and 0.61 (−0.26 and −0.05). In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 1.00 on NQ and 1.03 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.99 and 1.30 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.54. In 54% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Candidate `s1` scored 0.67. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.55. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.69. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: Standard fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.97 (the study's final choice, `s2`, on the same days 0.99, the reference set-up −0.15); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 1.00 (the study's final choice, `s2`, on the same days 0.99, the reference set-up −0.15); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.72 (the study's final choice, `s2`, on the same days 1.30, the reference set-up −0.35); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 1.03 (the study's final choice, `s2`, on the same days 1.30, the reference set-up −0.35). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.17) | −$74 (−0.12 / 0.08; $519,643; −0.03) | −$12 (−0.18 / −0.82; $77,321; −0.36) | $10 (0.03 / 0.09; $290,928; −0.15) | −$13 (−0.36 / −0.11; $27,519; −0.16) |
| `s1` (0.67) | $740 (0.67 / 0.88; $497,379; 0.94) | $62 (0.50 / 0.57; $58,778; 0.67) | $369 (0.57 / 0.87; $245,181; 0.72) | $26 (0.37 / 0.49; $32,007; 0.33) |
| `s1b` (0.55) | $476 (0.39 / 0.46; $676,664; 0.54) | $61 (0.45 / 0.31; $62,964; 0.58) | $341 (0.49 / 0.73; $263,358; 0.62) | $37 (0.50 / 0.75; $21,212; 0.48) |
| `s2` (0.69), delivered | $868 (0.64 / 0.62; $495,423; 0.67) | $79 (0.60 / 0.61; $60,710; 0.64) | $496 (0.69 / 1.20; $265,368; 0.92) | $46 (0.61 / 0.87; $26,096; 0.54) |

- Candidate `s1`, what differs from the delivered settings: `LongCrossLookback` 4 → 3, `LongFastPeriod` 122 → 120, `ShortSlowPeriod` 292 → 234 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `LongCrossLookback` 4 → 3, `LongFastPeriod` 122 → 120, `ShortFastPeriod` 90 → 60, `ShortSlowPeriod` 292 → 234, bar period (minutes) 88 → 110 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1944 sets per market.

First-grid choice: LongCrossLookback=3, LongFastPeriod=120, LongSlowPeriod=126, ShortCrossLookback=1, ShortFastPeriod=90, ShortSlowPeriod=234, BarMinutes=88 (NQ); LongCrossLookback=3, LongFastPeriod=120, LongSlowPeriod=126, ShortCrossLookback=1, ShortFastPeriod=90, ShortSlowPeriod=234, BarMinutes=88 (ES).
Bars: [44, 66, 88, 110] -> [66, 77, 88, 99, 110] (refined: half-gaps (neighbours and midpoints)).

- LongCrossLookback: NQ [3, 4, 5], ES [3, 4, 5] (upper edge, beyond it)
- LongFastPeriod: NQ [120, 122, 124], ES [120, 122, 124] (upper edge, beyond it)
- LongSlowPeriod: NQ [122, 124, 126], ES [122, 124, 126] (lower edge, beyond it)
- ShortCrossLookback: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- ShortFastPeriod: NQ [75, 90, 105], ES [75, 90, 105] (refined: half-gaps)
- ShortSlowPeriod: NQ [234, 292, 350], ES [234, 292, 350] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 1215.

</details>

- **Independent review** ([b05](../optimized-originals/reviews/b05.md), 2026-11-30 23:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 6, 8, 9, 13; corrected or answered since: 5, 8, 13. The reviewer on the weight of the evidence (figures as they were on that day): Across 1,944/810 settings, the final neighborhood scored 1.26 and PBO was 54%. The five neighboring bars averaged 0.69/0.77. Seven/six years were positive, the best 5% supplied 47%/48%, and doubled costs leave $866/$491 per day. Those dollars required as many as five open contracts. Daily marked drawdowns were **$494,425/$265,252**. Funding the position through those drawdowns and changing settings while positions are open are material to interpreting the result.
