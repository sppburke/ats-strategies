# Strategy 35: the author's open-source classes

Written 2026-12-01 10:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-35.md`](../../strategies/strategy-35.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 35 | NQ | Observe | armed | 4 | 2 | 50 | 0.84 | -$485 | -$121 | -$3,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 127). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy35`

*Version:* the author's release.

At each primary bar close, Strategy35 checks two crossovers and a volume comparison on its added NQ range bars. A long or short market entry requires all three conditions for that side, and an opposing entry reverses the position.

- **Entry rule:** For a long, CrossAbove(MACD1.Default, MACD1.Avg, 1) and CrossAbove(DoubleStochastics1, RSS1, 1) must both be true, and VOL1[0] must be strictly greater than VOL1[1] * Vol7. For a short, both CrossBelow tests must be true with the same one-bar lookback, and VOL1[0] must be strictly less than VOL1[1] * Vol7. Equality in the volume comparison produces neither entry. All four indicators use Closes[1]. The strategy submits EnterLong or EnterShort at the primary bar-close callback.
- **Exits:** An opposite managed market entry can reverse the position. There is no explicit stop, profit target or timed exit. The source sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. The published setup turns the native session-close exit off.
- **Filters and limits:** Calculate=Calculate.OnBarClose. BarsInProgress must be 0, and CurrentBars[0] and CurrentBars[1] must both be at least 1. BarsRequiredToTrade=20. Vol7=1 by default with an integer minimum of 1. No day, time-of-day or P&L filter appears in the signal.
- **Size:** Each market entry passes Convert.ToInt32(DefaultQuantity) with an empty signal name. The class leaves the quantity value to the platform. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit same-direction entries.
- **Documented set-up:** The October 13, 2021 release specifies an NQ 669-tick primary, a 36-range series for the volume condition, one-bar crossover lookbacks, MACD(12, 26, 9), DoubleStochastics(10), RSS(10, 40, 5) and no exit on close. On November 27, 2021 the author also reported optimizing Strategy 35 on GC. Its GC table shows 333-tick bars and disables the session-close exit. The January 19, 2022 portfolio update reaffirmed the 669-tick setup. The NQ row for March 1, 2021 through March 1, 2022 repeats 669 ticks and no exit on close. The post, marked updated April 7, 2023, says embedded 36-range bars changed to 3,600 ticks. The archived class still loads 36-range bars. The 2026 forward-test row gives no bar size or session window.
- **Needs:** The archived strategy adds 36-range Last bars for NQ 09-21 and passes Closes[1] to NinjaTrader MACD, DoubleStochastics, RSS and VOL. RSS uses its first two settings for the EMA spread and its third for the RSI of that spread. The release bundle includes NinjaTrader indicator sources. Historical range bars and the documented tick primary require tick data.
- **Limits:** The author says the unusual 669-tick period was discovered by accident and published the strategy with that qualification. The release mentions 3,600-tick volume in the entry text as well as a 36-range series in the setup. The executable statements use the 36-range series for all four indicators and compare volume directly to the preceding bar times Vol7.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-35.md:19-25`, `strategies/strategy-35.md:30-50`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:2-5`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:43-53`, `content/strategy-descriptions/2021-10-13-automated-trading-strategy-35/index.md:55-79`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:46-50`, `content/ats-research/2022-01-19-automated-trading-strategies-january/index.md:108-114`, `content/ats-research/2021-11-27-how-well-do-our-strategies-work-on/index.md:42-42`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:42-42`, `content/ats-research/2022-02-25-2021-fy-cumulative-net-profit-charts/index.md:190-196`, `forwardtest/book.csv:127-127`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:25-61`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:62-74`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs:77-109`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Indicators/@RSS.cs:49-51`, `downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Indicators/@RSS.cs:57-72`.

**Files.** [`Strategy35.cs`](../../downloads/gdrive/copy-of-strategy-35-nt8__1cnli54VduppcRnuln-OWBOpkOrxx6UI5/src/Strategies/Strategy35.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 backtest), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 669 tick | 2021-03-01 to 2022-03-01 | $51,625 | 1.16 | -$103,190 | 236 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:42` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 669 | 2026-08-13 to 2026-11-13 | 133 | -$31,435 | -1.16 |  |

The class at its code defaults with one change: the contract month written into its code (`NQ 09-21`) replaced by the current one, as the author tells subscribers to do, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); `Vol7=1`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSignalPeriod=9`, `DoubleStochasticsPeriod=10`, `RssFastPeriod=10`, `RssSlowPeriod=40`, `RssRsiPeriod=5`, `MacdCrossLookback=1`, `OscillatorCrossLookback=1`, `VolumeLookback=1`.
- **To know before running it:** Documented on Tick bars. The added data series follows the market on the chart (the author's code fixes one contract). Needs tick data: both the documented 669-tick primary and the added 36-range bars require historical ticks. The November 2026 audit found tick history on the test machine only from late November 2025, so earlier minute-primary study runs also require additional ticks.
- **Comparison with the author's class:** 25 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study, with `IsExitOnSessionCloseStrategy` False in the Analyzer).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1`): score 0.28 against -0.11 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.30 against -0.09). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-11-27 or later:** the delivered version makes 46 on NQ and 25 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy35Optimized.cs`](../optimized-originals/Strategy35Optimized.cs), labeled `Strategy35Optimized`; its defaults are the settings for NQ and MNQ on 18-minute bars. ES and MES: 18-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (46 trades), ES (25 trades).
- **Changed from the reference set-up, NQ and MNQ:** `DoubleStochasticsPeriod` 10 → 6, `MacdSlowPeriod` 26 → 34, `RssRsiPeriod` 5 → 3, bar period (minutes) 30 → 18.
- **Changed from the reference set-up, ES and MES:** `DoubleStochasticsPeriod` 10 → 6, `MacdSlowPeriod` 26 → 34, `RssRsiPeriod` 5 → 3, bar period (minutes) 30 → 18.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 25 | $7 | 0.04 | 0.07 | 1.02 | $125,415 |
| Optimized (delivered) | NQ | 46 | $112 | 0.69 | 1.15 | 1.39 | $74,000 |
| Reference set-up | MNQ | 25 | −$4 | −0.25 | −0.41 | 0.88 | $11,880 |
| Optimized (delivered) | MNQ | 45 | $7 | 0.43 | 0.69 | 1.23 | $14,109 |
| Reference set-up | ES | 13 | −$15 | −0.22 | −0.36 | 0.90 | $50,832 |
| Optimized (delivered) | ES | 25 | −$18 | −0.27 | −0.44 | 0.88 | $72,493 |
| Reference set-up | MES | 16 | $2 | 0.27 | 0.35 | 1.12 | $3,302 |
| Optimized (delivered) | MES | 33 | −$1 | −0.14 | −0.18 | 0.94 | $4,750 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ $7 → $112 (Sharpe 0.04 → 0.69, since 2024 0.07 → 1.15); MNQ −$4 → $7 (Sharpe −0.25 → 0.43, since 2024 −0.41 → 0.69); ES −$15 → −$18 (Sharpe −0.22 → −0.27, since 2024 −0.36 → −0.44); MES $2 → −$1 (Sharpe 0.27 → −0.14, since 2024 0.35 → −0.18). **On ES, MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on ES, MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $112 → $111; MNQ $7 → $7; ES −$18 → −$19; MES −$1 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 59%; MNQ 67%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$10,221, 2026 $237,569; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $2,266, 2026 −$39,606.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 83 contracts (capital about $42,545,573, $8,341 a day); two thirds up to 150 or more (the largest size searched) ($76,891,126, $14,422 a day); the net result a day still grows at 150 contracts, the largest size searched ($76,891,126, $14,422 a day); participation limit: not met even by one contract (73.9% of the entries and 71.7% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 120 contracts (capital about $6,472,893, $784 a day); two thirds up to 150 or more (the largest size searched) ($8,089,914, $966 a day); the net result a day still grows at 150 contracts, the largest size searched ($8,089,914, $966 a day); participation limit: not met even by one contract (33.3% of the entries and 33.3% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (24.0% of the entries and 24.0% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (36.4% of the entries and 33.3% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-11-27 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 10 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.1% late there; 67% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 10 ($1,107 a day, Sharpe 0.94), two thirds up to 10 ($1,107 a day, Sharpe 0.94); ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.28 against −0.11 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.30 and −0.09): on NQ 0.63 over the whole history and 1.04 for 2024-26 (reference set-up: 0.05 and 0.08), on ES −0.17 and −0.29 (−0.19 and −0.32), on MNQ 0.44 and 0.71 (−0.29 and −0.47), on MES −0.04 and −0.05 (0.11 and 0.14). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$37,340 on ES and −$1,559 on MES, against $227,348 on NQ and $14,153 on MNQ. **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.51. In 51% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half). **All of its trades fall on 2025-11-27 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting.

How the choice was made and tested:

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DoubleStochasticsPeriod` 6 (the smallest value tested); `MacdSlowPeriod` 34 (the largest value tested); `RssRsiPeriod` 3 (the smallest value tested); `BarMinutes` 18 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.28. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.07. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- The author ran it on 669-tick bars; the study's 30-minute bars are a stand-in.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.11) | $7 (0.04 / 0.07; $125,415; 0.07) | −$4 (−0.25 / −0.41; $11,880; −0.38) | **−$15 (−0.22 / −0.36; $50,832; −0.26)** | **$2 (0.27 / 0.35; $3,302; 0.13)** |
| `s1` (0.28), delivered | $112 (0.69 / 1.15; $74,000; 0.84) | $7 (0.43 / 0.69; $14,109; 0.57) | −$18 (−0.27 / −0.44; $72,493; −0.23) | −$1 (−0.14 / −0.18; $4,750; −0.05) |
| `s1b` (-0.07) | $41 (0.25 / 0.42; $126,311; 0.28) | −$6 (−0.35 / −0.57; $17,012; −0.57) | **$28 (0.40 / 0.66; $36,184; 0.38)** | −$4 (−0.42 / −0.55; $7,515; −0.38) |

- Candidate `s1b`, what differs from the delivered settings: `MacdFastPeriod` 12 → 16, `RssRsiPeriod` 3 → 7 (on every market).
- **On ES, MES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

- **Independent review** ([b16](../optimized-originals/reviews/b16.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): no finding concerns this class alone. The reviewer on the weight of the evidence (figures as they were on that day): Of 486 sets, 60 qualified at three trades per year. The winning neighborhood scored 0.275. NQ went from −$10,221 in 2025 to +$237,569 in 2026, with 59% of net from the best 5%. Doubled costs leave +$111/day NQ and −$19 ES. Every book fails immediate one-contract participation.
- **Independent review** ([b20](../optimized-originals/reviews/b20.md), 2026-12-01 08:50; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 4, 8, 9; corrected or answered since: 4, 8, 9. The reviewer on the weight of the evidence (figures as they were on that day): Of 486 sets, 116 qualified. Seven neighbors spanned −0.24 to 1.14 and 128/252 splits fell below median. NQ lost $10,221 in 2025 and made $237,569 in 2026. The best 5% supplied 59% of its net. Doubled costs leave $110.64 on NQ and −$18.74 on ES. The 34 and 35 grids both allow rising volume to pass the short filter at `Vol7=2`; both deliveries use 1.
