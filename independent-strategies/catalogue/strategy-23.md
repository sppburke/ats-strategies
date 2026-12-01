# Strategy 23: the author's open-source classes

Written 2026-12-01 04:40 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-23.md`](../../strategies/strategy-23.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 23 | NQ | Qualified | live | 48 | 32 | 40.6 | 1.16 | $1,890 | $39 | -$5,115 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 83). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy23`

*Version:* the author's release.

Strategy 23 enters on a cross of the current bid or ask against a 180-bar volume-weighted moving average of closing prices. An opposing cross of the MACD line against its signal line exits the position, and the strategy also enables the native session-close exit.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the long condition calls CrossAbove(GetCurrentBid(0), VWMA1, 1) and submits an EnterLong market order. The short condition calls CrossBelow(GetCurrentAsk(0), VWMA1, 1) and submits an EnterShort market order. Both tests use the current scalar quote for the primary series, VWMA(Close, 180) and a one-bar lookback. The long test requires a strict cross above and the short test a strict cross below. Each call supplies one current bid or ask value and the VWMA history. The strategy does not read a previous quote. The code checks long first and short second in independent conditions, with no flat-position test.
- **Exits:** After checking both entries on the same bar close, the class tests MACD(Close, 12, 26, 9). When the MACD line crosses strictly below its Avg signal line over one bar, ExitLong submits a market exit. A cross strictly above over one bar calls ExitShort. All four order calls use empty signal names. The class sets IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. It sets no stop or profit target.
- **Filters and limits:** BarsInProgress must equal 0 and CurrentBars[0] must be at least 1 for the method to reach the signal checks. Native defaults include BarsRequiredToTrade=20, EntriesPerDirection=1, EntryHandling=EntryHandling.AllEntries and StartBehavior=StartBehavior.WaitUntilFlat. Both directions are available throughout the trading session. The code has no clock, weekday or profit-and-loss gate.
- **Size:** Every entry and explicit exit passes Convert.ToInt32(DefaultQuantity). The release specifies one contract. There is no position-dependent sizing or custom quantity setting.
- **Documented set-up:** The July 2021 release specifies NQ, VWMA period 180 and MACD fast 12, slow 26 and smooth 9. It describes Wednesdays and Fridays from 10:00 to 16:00 Eastern (09:00 to 15:00 Central) as an observation. The class has no corresponding entry filters. A December 2021 comparison covers MNQ and NQ from August 1, 2020 to August 1, 2021. The sheet for the year ending March 1, 2022 lists NQ 36-range bars in both directions from March 1, 2021. The December 2022 equity futures master sheet lists ES 23-minute bars from December 1, 2021 to December 1, 2022 with parameters marked na. Both sheets specify a 17:00 Eastern (16:00 Central) autoclose and a one-tick secondary series. The December report specifies CME US Index Futures ETH.
- **Needs:** The source calls the native VWMA and MACD indicators on Close and adds both to the chart. VWMA weights each bar by its volume. The MACD line is the difference between its fast and slow exponential averages, and Avg is the smoothed MACD line. The class reads the current bid and ask for series zero. It adds no secondary series and requests no tick replay.
- **Limits:** The release describes a bid cross for the short entry. The code tests GetCurrentAsk(0) for the short and GetCurrentBid(0) for the long. Each cross receives the current scalar quote and a VWMA series. The class sets OrderFillResolution=OrderFillResolution.Standard and Slippage=0. The author’s Analyzer instructions specify High resolution on tick data. The one-tick secondary series in the published setup supplies fill data. Strategy23 itself adds no series.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:2-16`, `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:21-31`, `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:45-69`, `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:87-99`, `content/strategy-descriptions/2021-07-23-automated-trading-strategy-23/index.md:120-123`, `strategies/strategy-23.md:27-40`, `forwardtest/book.csv:83-83`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs:25-56`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs:58-80`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs:82-106`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@VWMA.cs:27-36`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@MACD.cs:77-101`, `downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@MACD.cs:104-117`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:28-28`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-8`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:42-42`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:86-87`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `content/ats-research/2021-07-21-july-update-our-automated-trading/index.md:81-83`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:69-73`, `content/ats-research/2022-01-19-automated-trading-strategies-january/index.md:90-92`, `content/ats-research/2021-12-08-which-automated-strategy-is-best/index.md:41-47`, `forwardtest/book.csv:1-1`.

**Files.** [`Strategy23.cs`](../../downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Strategies/Strategy23.cs), [`@VWMA.cs`](../../downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@VWMA.cs), [`@MACD.cs`](../../downloads/gdrive/copy-of-strategy-23__1llCGApwTkmML5pl3RtGCClmwDX3jV4nE/src/Indicators/@MACD.cs).

**The author's published back-tests and sheets.**

3 rows of the author's own result sheets and posts name this class (3 backtest), in 3 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | ES | 23 minute | 2021-12-01 to 2022-12-01 | $18,388 | 8.47 | -$1,075 | 24 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:42` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $3,185 | 1.06 | -$8,590 | 291 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:28` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 239 | -$1,390 | -0.37 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): ES 23-minute bars; no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `VwmaPeriod=180`, `MacdFastPeriod=12`, `MacdSlowPeriod=26`, `MacdSmooth=9`, `EntryCrossLookback=1`, `ExitCrossLookback=1`.
- **To know before running it:** Author's fills: the published tests used High order-fill resolution on one-tick data; this study fills on one-minute data, because tick history exists from late November 2025 only.
- **Comparison with the author's class:** 164 identical trades on NQ, 23-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score -0.06 against -0.19 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.22 against -0.44). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy23Optimized.cs`](../optimized-originals/Strategy23Optimized.cs), labeled `Strategy23Optimized`; its defaults are the settings for NQ and MNQ on 23-minute bars. ES and MES: 23-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (225 trades), ES (241 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MacdFastPeriod` 12 → 16, `VwmaPeriod` 180 → 120.
- **Changed from the reference set-up, ES and MES:** `MacdFastPeriod` 12 → 16, `VwmaPeriod` 180 → 120.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 161 | −$6 | −0.14 | −0.49 | 0.90 | $35,265 |
| Optimized (delivered) | NQ | 222 | $17 | 0.40 | 0.90 | 1.26 | $16,675 |
| Reference set-up | MNQ | 146 | −$0.03 | −0.01 | −0.30 | 0.99 | $3,395 |
| Optimized (delivered) | MNQ | 237 | $0.2 | 0.03 | 0.23 | 1.02 | $4,278 |
| Reference set-up | ES | 167 | $1 | 0.03 | −0.40 | 1.02 | $17,405 |
| Optimized (delivered) | ES | 236 | −$7 | −0.26 | −0.27 | 0.86 | $19,466 |
| Reference set-up | MES | 98 | $2 | 0.69 | 0.21 | 1.64 | $678 |
| Optimized (delivered) | MES | 162 | −$2 | −0.83 | −1.21 | 0.64 | $3,623 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$6 → $17 (Sharpe −0.14 → 0.40, since 2024 −0.49 → 0.90); MNQ −$0.03 → $0.2 (Sharpe −0.01 → 0.03, since 2024 −0.30 → 0.23); ES $1 → −$7 (Sharpe 0.03 → −0.26, since 2024 −0.40 → −0.27); MES $2 → −$2 (Sharpe 0.69 → −0.83, since 2024 0.21 → −1.21). **On ES, MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on ES, MES.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $17 → $15; MNQ $0.2 → −$0.2; ES −$7 → −$10; MES −$2 → −$3.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 199%; MNQ 1809%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $1,260, 2020 −$625, 2021 $13,840, 2022 −$13,565, 2023 −$2,375, 2024 $8,385, 2025 $6,950, 2026 $21,270; ES 2019 −$4,127, 2020 $3,489, 2021 −$1,208, 2022 $2,953, 2023 −$9,229, 2024 $2,801, 2025 −$885, 2026 −$7,618.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $273,210, $32 a day); two thirds up to 10 ($1,365,611, $118 a day); most net result a day at 27 contracts ($3,688,294, $177 a day); participation limit: not met even by one contract (22.1% of the entries and 51.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $23,154, $0.2 a day); two thirds up to 1 ($23,154, $0.2 a day); most net result a day at 2 contracts ($46,312, $0.3 a day); participation limit: not met even by one contract (22.8% of the entries and 37.6% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (8.5% of the entries and 3.4% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (15.4% of the entries and 20.4% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the largest size of the tested ladder that still does; 7.7% late there; 96% of the intended entry contracts were filled); 90% of the one-contract Sharpe ratio up to 6 ($88 a day, Sharpe 0.38), two thirds up to 6 ($88 a day, Sharpe 0.38); ES: no size with a positive result.

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores −0.06 against −0.19 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.22 and −0.44): on NQ 0.32 over the whole history and 1.07 for 2024-26 (reference set-up: −0.21 and −0.73), on ES −0.42 and −0.08 (−0.30 and −0.53), on MNQ −0.03 and 0.43 (−0.17 and −0.39), on MES −0.74 and −1.06 (0.65 and 0.13). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $35,140 on NQ and −$13,823 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.14 on NQ and −0.72 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.43 and −0.21 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.70. In 70% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MacdFastPeriod` 16 (the largest value tested); `VwmaPeriod` 120 (the smallest value tested).
- Candidate `s1` scored −0.08. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored −0.06. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.06 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.43, the reference set-up −0.26); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.14 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.43, the reference set-up −0.26); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.02 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.21, the reference set-up 0.02); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.72 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.21, the reference set-up 0.02). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1, the same as it to two decimals in 1 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.19) | −$6 (−0.14 / −0.49; $35,265; −0.47) | −$0.03 (−0.01 / −0.30; $3,395; −0.28) | $1 (0.03 / −0.40; $17,405; −0.42) | **$2 (0.69 / 0.21; $678; 0.39)** |
| `s1` (-0.08) | $11 (0.27 / 0.69; $16,790; 0.57) | −$0.4 (−0.06 / 0.08; $4,376; 0.10) | **−$4 (−0.16 / −0.17; $16,049; −0.11)** | −$2 (−0.84 / −1.18; $3,581; −0.88) |
| `s1b` (-0.06), delivered | $17 (0.40 / 0.90; $16,675; 0.69) | $0.2 (0.03 / 0.23; $4,278; 0.20) | −$7 (−0.26 / −0.27; $19,466; −0.25) | −$2 (−0.83 / −1.21; $3,623; −0.90) |

- Candidate `s1`, what differs from the delivered settings: `MacdFastPeriod` 16 → 12, `MacdSlowPeriod` 26 → 34 (on every market).
- **On MES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.

- **Independent review** ([b10](../optimized-originals/reviews/b10.md), 2026-12-01 03:00; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5; corrected or answered since: 5. The reviewer on the weight of the evidence (figures as they were on that day): Of 486 sets, 270 qualified. Neighborhood 0.06, walk-forward −0.14/−0.72, overfitting 177/252. NQ earned $36,605 from 2024 against $35,140 over the full run. Its best 5% supplied 199%. Doubled costs leave $15/−$10 and turn MNQ negative. The four-market winning score is itself negative.
