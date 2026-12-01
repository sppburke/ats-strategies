# Strategy 34: the author's open-source classes

Written 2026-12-01 08:34 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-34.md`](../../strategies/strategy-34.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 34 | NQ | Observe | armed | 4 | 2 | 50 | 0.84 | -$485 | -$121 | -$3,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 126). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy34`

*Version:* the author's release.

Strategy 34 submits a market order when MACD and Double Stochastics cross their respective comparison lines in the same direction and volume confirms that side. It checks these signals on primary bar closes using indicators from a separate 36-range NQ series.

- **Entry rule:** With Calculate=Calculate.OnBarClose, only BarsInProgress 0 processes orders. A long requires CrossAbove(MACD1.Default, MACD1.Avg, 1) and CrossAbove(DoubleStochastics1, RSS1, 1), with secondary-series VOL1[0] strictly greater than VOL1[1] multiplied by Vol7. A short requires the corresponding two CrossBelow calls with lookback 1 and VOL1[0] strictly less than that product. Equality fails both volume tests. Each qualifying branch submits an unnamed managed market entry on the primary instrument at the decision bar close.
- **Exits:** An opposite managed entry can reverse the position. The class sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The NQ result sheet turns the session-close exit off. The class has no explicit exit order, stop or profit target.
- **Filters and limits:** BarsRequiredToTrade=20. The code additionally requires CurrentBars[0] and CurrentBars[1] to be at least 1. Vol7=1 compares the current secondary-bar volume to the immediately preceding secondary-bar volume at its actual size. Vol7 accepts positive integers. Both entries are available throughout the selected session with no coded time or weekday window.
- **Size:** EnterLong and EnterShort each use Convert.ToInt32(DefaultQuantity) with an empty signal name. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit entries in each direction. The source does not assign a contract quantity.
- **Documented set-up:** The October 2021 release specifies NQ with 1,000-tick primary bars, MACD(12,26,9), DoubleStochastics(10), RSS(10,40,5) and a one-bar crossover and volume lookback. The November 2021 GC table used 250 ticks and disabled the session-close exit. The December 2021 ES table used 1,000 ticks and also disabled that exit. In January 2022 the author identified 1,000 ticks for both NQ and ES. For March 1, 2021 through March 1, 2022, the NQ row explicitly disables the session-close exit and gives no entry hours. The ES row also uses 1,000 ticks and carries the sheet's general 5:00 p.m. Eastern autoclose, or 4:00 p.m. Central. The release page updated April 7, 2023 describes replacing the embedded 36-range bars with 3,600-tick bars. The archived download still adds the 36-range series.
- **Needs:** The strategy adds Last data for NQ 09-21 as 36-range bars. MACD, DoubleStochastics, RSS and VOL all take Closes[1]. RSS applies RSI to the difference of two EMAs and takes a five-bar simple average of that RSI. These are bundled NinjaTrader indicators. Both the documented primary tick bars and the secondary range bars require historical tick data.
- **Limits:** The release page says both “EXIT ON CLOSE” and that the strategy does not close at the end of the day. The executable default enables the native exit, while the NQ table row explicitly disables it. The article describes a percentage change in volume. At Vol7=1 even a one-unit volume increase or decrease satisfies the corresponding strict inequality. The forward-test book gives the strategy number and market but does not specify its primary bars, secondary series, entry hours or session-close choice. Strategy 35 uses the same entry logic and 36-range secondary series, so choosing the same primary bars and settings removes the original bar-period distinction.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-34.md:21-32`, `strategies/strategy-34.md:33-50`, `forwardtest/book.csv:1-1`, `forwardtest/book.csv:126-126`, `content/strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md:2-5`, `content/strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md:43-77`, `content/strategy-descriptions/2021-10-04-automated-trading-strategy-34/index.md:118-118`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:42-46`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:58-58`, `content/ats-research/2021-12-22-do-our-strategies-work-on-the-e-mini/index.md:86-92`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `content/ats-research/2022-01-19-automated-trading-strategies-january/index.md:108-114`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:40-41`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:80-80`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs:25-34`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs:38-63`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs:64-74`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs:77-109`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Indicators/@RSS.cs:59-72`, `downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Indicators/@VOL.cs:59-62`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:38-109`, `forwardtest/members.md:1415-1415`.

**Files.** [`Strategy34.cs`](../../downloads/gdrive/copy-of-strategy-34-nt8__1pt19_yOC5WS8ioFAa4WSi9lo2WfofcL8/src/Strategies/Strategy34.cs).

**The author's published back-tests and sheets.**

4 rows of the author's own result sheets and posts name this class (4 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | ES | 1000 tick | 2021-03-01 to 2022-03-01 | $35,550 | 1.25 | -$30,062 | 339 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:41` |
| backtest | NQ | 1000 tick | 2021-03-01 to 2022-03-01 | $34,745 | 1.12 | -$82,020 | 189 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:40` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1000 | 2026-08-13 to 2026-11-13 | 112 | -$12,815 | -0.54 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 09-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); `Vol7=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssRsiPeriod=5`, `MacdCrossLookback=1`, `OscillatorCrossLookback=1`, `VolumeLookback=1`.
- **To know before running it:** Documented on Tick bars. The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: both classes require Last ticks for 36-range secondary bars even on minute primary bars. The earlier test-machine audit found coverage starting in late November 2025. The release post describes a 3,600-tick secondary series, while the downloadable class configures 36-range bars. Compare trade lists on NQ 12-26 with both classes using the same Last ticks and trading hours. The reference hard-codes that secondary contract.
- **Comparison with the author's class:** 25 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.49 against -0.11 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.69 against -0.09). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-11-27 or later:** the delivered version makes 27 on NQ and 22 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy34Optimized.cs`](../optimized-originals/Strategy34Optimized.cs), labeled `Strategy34Optimized`; its defaults are the settings for NQ and MNQ on 36-minute bars. ES and MES: 36-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (27 trades), ES (22 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 6, `MacdSlowPeriod` 26 → 34, `RssFastPeriod` 10 → 6, bar period (minutes) 30 → 36.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 6, `MacdSlowPeriod` 26 → 34, `RssFastPeriod` 10 → 6, bar period (minutes) 30 → 36.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 25 | $7 | 0.04 | 0.07 | 1.02 | $125,415 |
| Optimized (delivered) | NQ | 27 | $151 | 0.95 | 1.58 | 1.58 | $46,437 |
| Reference set-up | MNQ | 25 | −$4 | −0.25 | −0.41 | 0.88 | $11,880 |
| Optimized (delivered) | MNQ | 27 | $5 | 0.29 | 0.46 | 1.15 | $10,501 |
| Reference set-up | ES | 13 | −$15 | −0.22 | −0.36 | 0.90 | $50,832 |
| Optimized (delivered) | ES | 22 | $12 | 0.18 | 0.29 | 1.09 | $29,862 |
| Reference set-up | MES | 16 | $2 | 0.27 | 0.35 | 1.12 | $3,302 |
| Optimized (delivered) | MES | 21 | $2 | 0.24 | 0.31 | 1.10 | $4,711 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $7 → $151 (Sharpe 0.04 → 0.95, since 2024 0.07 → 1.58); MNQ −$4 → $5 (Sharpe −0.25 → 0.29, since 2024 −0.41 → 0.46); ES −$15 → $12 (Sharpe −0.22 → 0.18, since 2024 −0.36 → 0.29); MES $2 → $2 (Sharpe 0.27 → 0.24, since 2024 0.35 → 0.31). **On MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $151 → $150; MNQ $5 → $5; ES $12 → $12; MES $2 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 47%; MNQ 91%; ES 175%; MES 172%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $8,294, 2026 $297,991; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $1,665, 2026 $23,349.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 150 or more (the largest size searched) contracts (capital about $75,175,736, $21,293 a day); two thirds up to 150 or more (the largest size searched) ($75,175,736, $21,293 a day); the net result a day still grows at 150 contracts, the largest size searched ($75,175,736, $21,293 a day); participation limit: not met even by one contract (63.0% of the entries and 59.3% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 132 contracts (capital about $7,083,059, $575 a day); two thirds up to 150 or more (the largest size searched) ($8,048,789, $648 a day); the net result a day still grows at 150 contracts, the largest size searched ($8,048,789, $648 a day); participation limit: not met even by one contract (22.2% of the entries and 22.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 52 contracts (capital about $11,494,304, $576 a day); two thirds up to 150 or more (the largest size searched) ($33,184,882, $1,513 a day); the net result a day still grows at 150 contracts, the largest size searched ($33,184,882, $1,513 a day); participation limit: not met even by one contract (31.8% of the entries and 31.8% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 46 contracts (capital about $1,254,748, $84 a day); two thirds up to 150 or more (the largest size searched) ($4,089,792, $247 a day); the net result a day still grows at 150 contracts, the largest size searched ($4,089,792, $247 a day); participation limit: not met even by one contract (42.9% of the entries and 38.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 10 contracts (the largest size of the tested ladder that still does; 4.2% late there; 73% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 10 ($1,306 a day, Sharpe 1.25), two thirds up to 10 ($1,306 a day, Sharpe 1.25); ES: at least nine tenths of the executed exits on time up to 50 contracts (the largest size of the tested ladder that still does; 10.0% late there; 77% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 15 ($209 a day, Sharpe 0.20), two thirds up to 15 ($209 a day, Sharpe 0.20).

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.49 against −0.11 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.69 and −0.09): on NQ 0.89 over the whole history and 1.47 for 2024-26 (reference set-up: 0.05 and 0.08), on ES 0.15 and 0.24 (−0.19 and −0.32), on MNQ 0.34 and 0.55 (−0.29 and −0.47), on MES 0.14 and 0.18 (0.11 and 0.14). **All of its trades fall after 2025-11-27** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DoubleStochasticsPeriod` 6 (the smallest value tested); `MacdSlowPeriod` 34 (the largest value tested); `RssFastPeriod` 6 (the smallest value tested); `BarMinutes` 36 (the largest value tested).
- Candidate `s1` (delivered) scored 0.49. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.30. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1a` scored −0.11. It was the first study's choice before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- The author ran it on 1,000-tick bars; the study's 30-minute bars are a stand-in (tick bars exist from late November 2025 only).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.11) | $7 (0.04 / 0.07; $125,415; 0.07) | −$4 (−0.25 / −0.41; $11,880; −0.38) | −$15 (−0.22 / −0.36; $50,832; −0.26) | **$2 (0.27 / 0.35; $3,302; 0.13)** |
| `s1` (0.49), delivered | $151 (0.95 / 1.58; $46,437; 1.18) | $5 (0.29 / 0.46; $10,501; 0.44) | $12 (0.18 / 0.29; $29,862; 0.19) | $2 (0.24 / 0.31; $4,711; 0.16) |
| `s1a` (-0.11) | $15 (0.09 / 0.15; $81,079; 0.05) | −$2 (−0.12 / −0.20; $10,419; −0.02) | −$21 (−0.28 / −0.46; $80,851; −0.28) | −$1 (−0.13 / −0.18; $4,067; −0.19) |
| `s1b` (0.30) | $67 (0.41 / 0.67; $71,135; 0.67) | $5 (0.29 / 0.47; $8,840; 0.33) | **$17 (0.24 / 0.40; $26,523; 0.35)** | −$1 (−0.09 / −0.12; $5,855; −0.15) |

- Candidate `s1a`, what differs from the delivered settings: `DoubleStochasticsPeriod` 6 → 14, `MacdFastPeriod` 12 → 8, `MacdSlowPeriod` 34 → 18, `RssRsiPeriod` 5 → 7, bar period (minutes) 36 → 27 (on every market).
- Candidate `s1b`, what differs from the delivered settings: `DoubleStochasticsPeriod` 6 → 10, `RssRsiPeriod` 5 → 3 (on every market).
- **On MES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

- **Independent review** ([b16](../optimized-originals/reviews/b16.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 9; corrected or answered since: 9. The reviewer on the weight of the evidence (figures as they were on that day): Only one of 1,944 sets passed the nominal five-trade annual floor. Its neighborhood scored −0.157. The best two NQ trades supplied 600% of reference net. The final test-end close alone earned $19,370 gross versus $15,075 gross for all 25. Doubled costs leave +$6/day NQ and −$15 ES. All four books fail one-contract participation.
