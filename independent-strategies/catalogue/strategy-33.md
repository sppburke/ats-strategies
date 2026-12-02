# Strategy 33: the author's open-source classes

Written 2026-12-01 20:33 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-33.md`](../../strategies/strategy-33.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 33 | NQ | Observe | armed | 4 | 2 | 50 | 0.84 | -$485 | -$121 | -$3,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 125). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy33`

*Version:* the author's release.

Strategy33 uses a pair of momentum crosses on an added NQ 3,600-tick series to choose direction. A strict volume comparison confirms each entry, and the primary bar close determines when the strategy checks the signal.

- **Entry rule:** On a primary bar close, CrossAbove(MACD1.Default, MACD1.Avg, 1) and CrossAbove(DoubleStochastics1, RSS1, 1) must both be true, and VOL1[0] must be strictly greater than VOL1[1] times Vol7. The strategy then calls EnterLong at market. For EnterShort at market, both CrossBelow tests must be true over one bar, and the current volume must be strictly less than the same product. Equality blocks either entry. MACD uses 12, 26 and 9, Double Stochastics uses 10 and RSS uses 10, 40 and 5. All are constructed with Closes[1], as is VOL.
- **Exits:** An opposite managed market entry can reverse the position. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30, so native session-close handling can flatten it. It places no protective stops, targets or stand-alone exit orders.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The code returns on secondary callbacks and until both zero-based CurrentBars indices reach 1. BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Vol7=1 is an integer multiplier with a minimum of 1. There is no time-of-day, day-of-week or P&L filter.
- **Size:** Each entry passes Convert.ToInt32(DefaultQuantity) and an empty signal name. The class has no separate sizing control or scaling rule.
- **Documented set-up:** The September 2021 release specifies NQ 36-range primary bars, paired one-bar crosses and a one-bar volume comparison. The December 2021 ES chart used 18-range primary bars with the session-close exit disabled. The March 2021–March 2022 table also gives NQ 36-range bars under its 17:00 Eastern autoclose heading, plus GC 9-range and RTY 36-range bars with the session-close exit disabled. The release page, updated April 7, 2023, says the author stopped using range bars because of discrepancies between backtests and real-time results, and switched the embedded 36-range series to 3,600 ticks. The master table for December 1, 2021 through December 1, 2022 lists NQ 18-minute bars with Vol7=1 and a 17:00 Eastern session close (16:00 Central). The author specifies CME US Index Futures ETH trading hours. The sheet gives no separate entry window.
- **Needs:** The archived source adds NQ 06-23, 3,600-tick Last bars and uses the built-in MACD, DoubleStochastics, RSS and VOL indicators on that series. Historical signals require tick data for the secondary bars. The class selects OrderFillResolution=OrderFillResolution.High, OrderFillResolutionType=BarsPeriodType.Tick and OrderFillResolutionValue=1 in its defaults. The author documents Standard fill resolution for multi-series backtests.
- **Limits:** The source description says “36 range, no exit on close” even though the executable default enables the native session-close exit and the release instructions say to exit on close. The release's hourly-chart caption separately says the strategy holds through the close. The prose describes a 100% volume increase or decrease. At Vol7=1 the code requires only that current volume be strictly above or below the prior volume, respectively. The master sheet mentions a one-tick secondary series in its general header. The released class itself adds one 3,600-tick series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-33.md:19-32`, `strategies/strategy-33.md:42-50`, `forwardtest/book.csv:125-125`, `content/strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md:2-5`, `content/strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md:51-57`, `content/strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md:61-92`, `content/strategy-descriptions/2021-09-28-automated-trading-strategy-33-subscriber/index.md:133-133`, `content/ats-research/2021-12-22-do-our-strategies-work-on-the-e-mini/index.md:86-90`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:37-39`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:72-72`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `content/ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md:192-196`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:69-73`, `downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs:25-34`, `downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs:38-66`, `downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs:68-84`, `downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs:86-110`.

**Files.** [`Strategy33.cs`](../../downloads/gdrive/copy-of-strategy-33-nt8__1W-mDsRejBKzZQSMhPTZlkmDwXgVHXY3b/src/Strategies/Strategy33.cs).

**The author's published back-tests and sheets.**

7 rows of the author's own result sheets and posts name this class (7 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 18 minute | 2021-12-01 to 2022-12-01 | $51,620 | 1.91 | -$18,845 | 45 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:72` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $57,595 | 1.16 | -$61,650 | 503 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:39` |
| backtest | RTY | 36 range | 2021-03-01 to 2022-03-01 | $18,360 | 1.38 | -$6,060 | 134 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:38` |
| backtest | GC | 9 range | 2021-03-01 to 2022-03-01 | -$11,800 | 0.89 | -$24,710 | 127 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:37` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 44 | -$19,025 | -1.29 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 06-23`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 18-minute bars; `Vol7=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssRsiPeriod=5`, `MacdCrossLookback=1`, `OscillatorCrossLookback=1`, `VolumeLookback=1`.
- **To know before running it:** The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: the 3,600-tick secondary drives every signal. Local coverage starts in late November 2025. The original-period replay had no trades and the after-publication replay had trades. Use matching NQ 12-26 Last data for the parity comparison.
- **Comparison with the author's class:** 55 identical trades on NQ, 18-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.49 against 0.02 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.94 against -0.19). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-11-25 or later:** the delivered version makes 71 on NQ and 66 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy33Optimized.cs`](../optimized-originals/Strategy33Optimized.cs), labeled `Strategy33Optimized`; its defaults are the settings for NQ and MNQ on 22-minute bars. ES and MES: 22-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (71 trades), ES (66 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 18, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 26 → 42, `VolumeLookback` 1 → 3, bar period (minutes) 18 → 22.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 18, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 26 → 42, `VolumeLookback` 1 → 3, bar period (minutes) 18 → 22.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 55 | −$5 | −0.07 | −0.11 | 0.92 | $80,862 |
| Optimized (delivered) | NQ | 71 | $22 | 0.28 | 0.46 | 1.39 | $44,074 |
| Reference set-up | MNQ | 56 | −$1 | −0.19 | −0.30 | 0.82 | $2,791 |
| Optimized (delivered) | MNQ | 69 | $1 | 0.18 | 0.30 | 1.24 | $3,916 |
| Reference set-up | ES | 62 | −$3 | −0.12 | −0.20 | 0.87 | $19,935 |
| Optimized (delivered) | ES | 66 | $25 | 1.08 | 1.80 | 3.26 | $7,460 |
| Reference set-up | MES | 61 | $2 | 0.65 | 0.86 | 1.77 | $1,002 |
| Optimized (delivered) | MES | 72 | $0.01 | 0.00 | 0.00 | 1.00 | $2,012 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$5 → $22 (Sharpe −0.07 → 0.28, since 2024 −0.11 → 0.46); MNQ −$1 → $1 (Sharpe −0.19 → 0.18, since 2024 −0.30 → 0.30); ES −$3 → $25 (Sharpe −0.12 → 1.08, since 2024 −0.20 → 1.80); MES $2 → $0.01 (Sharpe 0.65 → 0.00, since 2024 0.86 → 0.00). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $22 → $21; MNQ $1 → $1; ES $25 → $24; MES $0.01 → −$0.2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 184%; MNQ 243%; ES 34%; MES 20936%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $8,968, 2026 $36,691; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $4,219, 2026 $46,858.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 5 contracts (capital about $1,293,504, $102 a day); two thirds up to 31 ($8,061,351, $468 a day); most net result a day at 99 contracts ($25,970,132, $797 a day); participation limit: not met even by one contract (63.4% of the entries and 42.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 6 contracts (capital about $146,127, $8 a day); two thirds up to 39 ($948,676, $37 a day); most net result a day at 126 contracts ($3,061,379, $63 a day); participation limit: up to 1 contract (7.2% of the entries and 2.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 82 contracts (capital about $5,929,582, $1,819 a day); two thirds up to 150 or more (the largest size searched) ($10,773,898, $3,153 a day); the net result a day still grows at 150 contracts, the largest size searched ($10,773,898, $3,153 a day); participation limit: not met even by one contract (12.1% of the entries and 7.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $11,285, $0.01 a day); two thirds up to 1 ($11,285, $0.01 a day); most net result a day at 1 contract ($11,285, $0.01 a day); participation limit: not met even by one contract (29.2% of the entries and 9.7% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-11-25 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 10 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 8.5% late there; 93% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 10 ($278 a day, Sharpe 0.36), two thirds up to 10 ($278 a day, Sharpe 0.36); ES: at least nine tenths of the executed exits on time up to 50 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.7% late there; 88% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 40 ($866 a day, Sharpe 1.01), two thirds up to 50 ($1,006 a day, Sharpe 0.97).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.49 against 0.02 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.94 and −0.19): on NQ 0.21 over the whole history and 0.35 for 2024-26 (reference set-up: −0.22 and −0.36), on ES 1.20 and 2.00 (−0.08 and −0.13), on MNQ 0.19 and 0.31 (−0.17 and −0.27), on MES −0.14 and −0.19 (0.59 and 0.77). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.60. In 60% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half). **All of its trades fall on 2025-11-25 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Candidate `s1` scored 0.38. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.41. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1d` scored 0.20. It was the first study's second candidate before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- Candidate `s2` (delivered) scored 0.49. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- The optimizer's run and the final run of `s1` differ by a few fills on one day (2026-09-11: 1,029 and 1,069 ticks in all).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.02) | −$5 (−0.07 / −0.11; $80,862; −0.29) | −$1 (−0.19 / −0.30; $2,791; −0.22) | −$3 (−0.12 / −0.20; $19,935; −0.10) | **$2 (0.65 / 0.86; $1,002; 0.68)** |
| `s1` (0.38) | $21 (0.37 / 0.62; $32,470; 0.62) | −$1 (−0.13 / −0.21; $4,271; −0.22) | $9 (0.34 / 0.56; $12,664; 0.71) | **$2 (0.34 / 0.45; $2,154; 0.40)** |
| `s1b` (0.41) | **$49 (0.63 / 1.05; $20,547; 0.76)** | **$3 (0.31 / 0.51; $5,574; 0.52)** | $7 (0.20 / 0.33; $16,674; 0.42) | **$0.03 (0.01 / 0.01; $3,686; −0.08)** |
| `s1d` (0.20) | **$42 (0.70 / 1.16; $28,950; 0.91)** | $1 (0.09 / 0.15; $5,244; 0.28) | $4 (0.10 / 0.16; $15,758; 0.10) | −$1 (−0.29 / −0.39; $3,209; −0.47) |
| `s2` (0.49), delivered | $22 (0.28 / 0.46; $44,074; 0.28) | $1 (0.18 / 0.30; $3,916; 0.25) | $25 (1.08 / 1.80; $7,460; 1.60) | $0.01 (0.00 / 0.00; $2,012; −0.16) |

- Candidate `s1`, what differs from the delivered settings: `DoubleStochasticsPeriod` 18 → 14, `MacdSlowPeriod` 42 → 34, `VolumeLookback` 3 → 2, bar period (minutes) 22 → 18 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `DoubleStochasticsPeriod` 18 → 10, `MacdFastPeriod` 8 → 12, `MacdSlowPeriod` 42 → 18, `RssRsiPeriod` 5 → 7, `VolumeLookback` 3 → 2, bar period (minutes) 22 → 11 (on every market).
- Candidate `s1d`, what differs from the delivered settings: `DoubleStochasticsPeriod` 18 → 14, `MacdFastPeriod` 8 → 12, `MacdSlowPeriod` 42 → 18, `RssRsiPeriod` 5 → 7, `VolumeLookback` 3 → 2, bar period (minutes) 22 → 11 (on every market).
- **On MES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: DoubleStochasticsPeriod=14, MacdFastPeriod=8, MacdSlowPeriod=34, RssRsiPeriod=5, VolumeLookback=2, BarMinutes=18 (NQ); DoubleStochasticsPeriod=14, MacdFastPeriod=8, MacdSlowPeriod=34, RssRsiPeriod=5, VolumeLookback=2, BarMinutes=18 (ES).
Bars: [11, 18, 25] -> [11, 14, 18, 22, 25] (refined: half-gaps (neighbours and midpoints)).

- DoubleStochasticsPeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- MacdFastPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- MacdSlowPeriod: NQ [34, 42, 50], ES [34, 42, 50] (upper edge, beyond it)
- RssRsiPeriod: NQ [4, 5, 6], ES [4, 5, 6] (refined: half-gaps)
- VolumeLookback: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)

Sets per market per bar period: 243; per market: 1215.

</details>

- **Independent review** ([b15](../optimized-originals/reviews/b15.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 2; corrected or answered since: 1, 2. The reviewer on the weight of the evidence (figures as they were on that day): The 486-set grid selected a neighborhood averaging 0.331, with neighbors from 0.126 to 0.447. Its 2026 gains follow six zero years. The best 5% supplied 122%/115% of mini net. Doubled costs leave $20/$8 per day on NQ/ES and **−$1.17 on MNQ**. The near-total absence of shared mini/micro entries matters more than the nominal four-market sample size.
- **Independent review** ([b19](../optimized-originals/reviews/b19.md), 2026-12-01 08:50; another model recomputed the choice and the figures from the raw run records): no finding concerns this class alone. The reviewer on the weight of the evidence (figures as they were on that day): All 486 sets qualified, but 181/252 splits ranked the training winner below midpoint. Delivered runner-up s1b’s neighborhood averaged 0.69 and included −0.60. Only two NQ/MNQ entries and zero ES/MES entries matched time and side. The best 5% supplied 205% of ES and 8,717% of MES net. Doubled costs leave $47.31/$5.16 on the minis and −$0.34 on MES.
