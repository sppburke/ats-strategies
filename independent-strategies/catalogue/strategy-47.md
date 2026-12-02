# Strategy 47: the author's open-source classes

Written 2026-12-02 11:00 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-47.md`](../../strategies/strategy-47.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 47 A | CL | Qualified | armed | 113 | 37 | 94.6 | 999 | $3,470 | $31 | $0 |
| Strategy 47 B Event Gate | RTY | Observe | armed | 5 | 2 | 50 | 10 | $45 | $9 | -$5 |
| Strategy 47 B | RTY | Incubator | armed | 104 | 14 | 71.4 | 0.55 | -$450 | -$4 | -$700 |
| Strategy 47 C | NQ | Observe | armed | 114 | 5 | 40 | 0.15 | -$5,100 | -$45 | -$5,100 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 74, 109, 123, 174). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy47_C_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment C.

Strategy 47 C looks for a pullback while two earlier bars show the same moving-average trend. It trades long and short through the session, using a protective stop and a market exit on a favorable close.

- **Entry rule:** Evaluate at each primary bar close. Brackets give bars ago, with [0] the current bar. VWMA1=VWMA(Close,180), EMA1=EMA(Close,180), EMA2=EMA(Close,360), VWMA2=VWMA(Close,14), SMA1 and SMA2 both equal SMA(Close,90), and VWMA3=VWMA(Close,90). For a short, require VWMA1 < EMA1 < EMA2 at both [2] and [5], High[0] > VWMA1[0], Close[1] < VWMA1[0], Close[1] < Close[0], Close[1] < VWMA2[0], High[2] < VWMA1[1], Close[1] < SMA1[0], SMA2[0] < VWMA1[0], and Direction other than Long. Submit an EnterShort market order for Quantity. For a long, require VWMA1 > EMA1 > EMA2 at both [2] and [5], Low[0] < VWMA1[0], Close[1] > VWMA1[0], Close[1] > Close[0], Close[1] > VWMA2[0], Low[2] > VWMA1[1], Close[1] > SMA1[0], SMA2[0] > VWMA3[0], EMA1[1] < EMA1[0], and Direction other than Short. Submit an EnterLong market order for Quantity. Neither entry checks the held side before submission.
- **Exits:** SetStopLoss uses CalculationMode.Ticks for all entry signals, with SL=400 and a non-simulated stop. On a bar close, ExitShort requests Quantity at market if Close[0] < Position.AveragePrice, and ExitLong requests Quantity at market if Close[0] > Position.AveragePrice. Equality triggers neither profit exit. The method checks short entry, short exit, long entry and long exit in that order as independent conditions. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native close-of-session exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The method returns unless BarsInProgress equals zero and CurrentBars[0] is at least 5. BarsRequiredToTrade=20 is the platform trading minimum. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries limit same-direction entries. Direction=TradeDir.Both allows both sides, with Long and Short available. There is no intraday time gate. Applying the strategy off NQ prints a warning without blocking entry.
- **Size:** Quantity=1 supplies both market entry sizes and the integer quantity passed to each market exit. The parameter accepts whole numbers of at least one.
- **Documented set-up:** The April 2022 release used 36-range bars for the original Strategy 47. The July 2026 Wave 4 C build specifies NQ on 16-minute bars, all session, with the platform clock on US Central. The Tactical row lists long and short. The source does not name a trading-hours template. Source defaults are SL=400 ticks, Quantity=1 and Direction=TradeDir.Both.
- **Needs:** The strategy uses NinjaTrader VWMA, EMA and SMA on the close series of the primary chart. VWMA uses bar volume. The source adds no secondary series or tick-data input and evaluates on bar close.
- **Limits:** All-session governs eligibility for entry within the instrument’s trading session. The native session-close exit still applies. The favorable-close checks submit market exits, so their comparison with average entry price does not specify the eventual fill price.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:2-5`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:98-106`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:171-173`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:47-55`, `strategies/strategy-47.md:37-37`, `strategies/strategy-47.md:62-62`, `strategies/strategy-47.md:75-84`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:66-66`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:71-73`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:14-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:26-34`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:36-65`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:66-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:95-126`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:128-150`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs:153-166`, `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Indicators/@VWMA.cs:31-34`.

**Files.** [`Strategy47_C_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_C_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 16 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 16 | 2019-01-01 to 2026-11-13 | 114 | $6,740 | 0.27 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 16-minute bars; `SL=400`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `SmaPeriod=90`, `AlignmentVwmaPeriod=90`, `NearAlignmentBarsAgo=2`, `FarAlignmentBarsAgo=5`, `PullbackCloseBarsAgo=1`, `PriorExtremeBarsAgo=2`, `ExtremeVwmaBarsAgo=1`, `EmaSlopeBarsAgo=1`.
- **To know before running it:** The source prints a warning on instruments other than NQ and continues trading.
- **Comparison with the author's class:** 114 identical trades on NQ, 16-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.40 against 0.30 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.48 against 0.41). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy47_C_EnhancedOptimized.cs`](../optimized-originals/Strategy47_C_EnhancedOptimized.cs), labeled `Strategy47_C_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 16-minute bars. ES and MES: 16-minute bars, and set `SL=112`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `SL` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (311 trades), ES (335 trades).
- **Changed from the reference set-up, NQ and MNQ:** `FastVwmaPeriod` 14 → 6, `SL` 400 → 560, `TrendVwmaPeriod` 180 → 108.
- **Changed from the reference set-up, ES and MES:** `FastVwmaPeriod` 14 → 6, `SL` 400 → 112, `TrendVwmaPeriod` 180 → 108.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 113 | $2 | 0.20 | 0.31 | 1.19 | $8,070 |
| Optimized (delivered) | NQ | 311 | $4 | 0.15 | −0.02 | 1.10 | $10,569 |
| Reference set-up | MNQ | 123 | −$0.1 | −0.08 | 0.03 | 0.93 | $1,038 |
| Optimized (delivered) | MNQ | 340 | −$0.1 | −0.05 | 0.12 | 0.97 | $1,518 |
| Reference set-up | ES | 142 | $0.2 | 0.02 | 0.39 | 1.02 | $6,961 |
| Optimized (delivered) | ES | 334 | $6 | 0.44 | 0.97 | 1.29 | $6,756 |
| Reference set-up | MES | 71 | $0.1 | 0.11 | 0.32 | 1.14 | $549 |
| Optimized (delivered) | MES | 200 | $1 | 0.38 | 0.71 | 1.25 | $351 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $2 → $4 (Sharpe 0.20 → 0.15, since 2024 0.31 → −0.02); MNQ −$0.1 → −$0.1 (Sharpe −0.08 → −0.05, since 2024 0.03 → 0.12); ES $0.2 → $6 (Sharpe 0.02 → 0.44, since 2024 0.39 → 0.97); MES $0.1 → $1 (Sharpe 0.11 → 0.38, since 2024 0.32 → 0.71). **On MNQ the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on NQ.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $4 → $0.2; MNQ −$0.1 → −$1; ES $6 → $1; MES $1 → −$0.1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 438%; MNQ no profit; ES 165%; MES 181%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$660, 2020 $216, 2021 −$2,872, 2022 $8,299, 2023 $4,226, 2024 $5,748, 2025 −$5,285, 2026 −$939; ES 2019 −$669, 2020 −$2,194, 2021 $2,277, 2022 $314, 2023 $1,948, 2024 $2,327, 2025 $4,213, 2026 $3,669.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $89,692, $4 a day); two thirds up to 1 ($89,692, $4 a day); most net result a day at 2 contracts ($179,168, $5 a day); participation limit: not met even by one contract (31.8% of the entries and 37.0% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (18.8% of the entries and 25.9% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $42,431, $6 a day); two thirds up to 4 ($169,116, $17 a day); most net result a day at 9 contracts ($379,453, $23 a day); participation limit: up to 1 contract (8.7% of the entries and 9.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $4,698, $1 a day); two thirds up to 3 ($14,060, $1 a day); most net result a day at 5 contracts ($23,403, $1 a day); participation limit: not met even by one contract (18.5% of the entries and 24.5% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 6 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 7.2% late there; 97% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 1 ($3 a day, Sharpe 0.09), two thirds up to 1 ($3 a day, Sharpe 0.09); ES: at least nine tenths of the executed exits on time up to 30 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.0% late there; 96% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 10 ($59 a day, Sharpe 0.48), two thirds up to 25 ($113 a day, Sharpe 0.37).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.40 against 0.30 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.48 and 0.41): on NQ 0.29 over the whole history and 0.14 for 2024-26 (reference set-up: 0.37 and 0.68), on ES 0.49 and 1.01 (0.02 and 0.59), on MNQ 0.07 and 0.26 (−0.02 and 0.33), on MES 0.37 and 0.54 (0.08 and 0.35). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$266 on MNQ, against $8,734 on NQ, $11,885 on ES and $723 on MES. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.14 on NQ and 0.16 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.26 and 0.79 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.33. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.11. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.40. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.02 (the study's final choice, `s2`, on the same days 0.26, the reference set-up 0.33); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.14 (the study's final choice, `s2`, on the same days 0.26, the reference set-up 0.33); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.15 (the study's final choice, `s2`, on the same days 0.79, the reference set-up −0.00); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.16 (the study's final choice, `s2`, on the same days 0.79, the reference set-up −0.00). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.30) | $2 (0.20 / 0.31; $8,070; 0.52) | −$0.1 (−0.08 / 0.03; $1,038; 0.16) | $0.2 (0.02 / 0.39; $6,961; 0.30) | $0.1 (0.11 / 0.32; $549; 0.22) |
| `s1` (0.33) | **$7 (0.25 / 0.14; $9,678; 0.25)** | **$0.1 (0.03 / 0.18; $1,165; 0.16)** | $5 (0.38 / 0.69; $5,333; 0.41) | **$1 (0.52 / 0.87; $571; 0.50)** |
| `s1b` (0.11) | $3 (0.12 / −0.19; $13,447; 0.07) | −$0.2 (−0.06 / −0.00; $1,292; 0.03) | $1 (0.09 / 0.70; $11,367; 0.24) | $0.4 (0.27 / 0.39; $579; 0.08) |
| `s2` (0.40), delivered | $4 (0.15 / −0.02; $10,569; 0.21) | −$0.1 (−0.05 / 0.12; $1,518; 0.16) | $6 (0.44 / 0.97; $6,756; 0.75) | $1 (0.38 / 0.71; $351; 0.46) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `FastVwmaPeriod` 6 → 8 (on every market).
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `FastVwmaPeriod` 6 → 14, `SlowEmaPeriod` 360 → 480 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 567 sets per market.

First-grid choice: FastVwmaPeriod=8, SL=560, SlowEmaPeriod=360, TrendVwmaPeriod=108, BarMinutes=16 (NQ); FastVwmaPeriod=8, SL=112, SlowEmaPeriod=360, TrendVwmaPeriod=108, BarMinutes=16 (ES).
Bars: [10, 16, 22] -> [10, 13, 16, 19, 22] (refined: half-gaps (neighbours and midpoints)).

- FastVwmaPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- SL: NQ [520, 560, 600], ES [104, 112, 120] (refined: half-gaps)
- SlowEmaPeriod: NQ [300, 360, 420], ES [300, 360, 420] (refined: half-gaps)
- TrendVwmaPeriod: NQ [54, 81, 108], ES [54, 81, 108] (lower edge, beyond it)

Sets per market per bar period: 81; per market: 405.

</details>

- **Independent review** ([b04](../optimized-originals/reviews/b04.md), 2026-11-30 21:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 6, 8, 9, 12. The reviewer on the weight of the evidence (figures as they were on that day): In 567/405 sets, the second winner scored 0.50 with a 0.21 neighborhood, 8.7% overfitting and walk-forward 0.14/0.16. NQ lost in four years. Its best 5% supplied 438% of net. All 27 delivered NQ stop exits lost exactly $2,800 gross. Doubled costs leave $0.21/day NQ and $1.49 ES. Additional stop slippage could consume that margin.


### `Strategy47_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

During an early-morning Central window, Strategy 47 A sells a bounce into a bearish moving-average alignment or buys a dip into a bullish alignment. It submits an exit on a favorable bar close and uses a fixed tick stop.

- **Entry rule:** On each eligible primary bar close, the short requires VWMA(180) below EMA(180) below EMA(360) both two and five bars ago. The current high must exceed the current VWMA(180). The prior close must be below the current VWMA(180), close, VWMA(14) and SMA(90). The high two bars ago must be below the VWMA(180) one bar ago, and the current SMA(90) must be below the current VWMA(180). If shorts are allowed, the strategy submits a market sell-short order. The long requires VWMA(180) above EMA(180) above EMA(360) both two and five bars ago. The current low must be below the current VWMA(180). The prior close must exceed the current VWMA(180), close, VWMA(14) and SMA(90). The low two bars ago must exceed the VWMA(180) one bar ago. The current SMA(90) must exceed the current VWMA(90), and the current EMA(180) must exceed its prior value. If longs are allowed, the strategy submits a market buy order.
- **Exits:** The strategy sets a managed, non-simulated stop loss at SL=100 ticks. Inside the window it submits a market buy-to-cover when the current close is strictly below Position.AveragePrice and a market sell exit when the close is strictly above it. Equality triggers neither profit exit. It checks the short entry, short exit, long entry and long exit in that order. Outside the window, FlattenAtWindowEnd=true submits a market exit for the held side at the first eligible outside-window close and repeats on subsequent closes if still holding. The native session-close exit is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The strategy skips nonprimary updates and primary bar indices below five. EnableTimeFilter=true restricts signal processing to StartTime=50000 inclusive through EndTime=64500 exclusive on the Central platform clock. A start later than the end wraps through midnight. Equal times produce an empty window. Direction=TradeDir.Both permits both sides. Long and Short each limit entries to the named side.
- **Size:** Quantity=1 supplies the fixed contract count for entries and explicit exits. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries are the source defaults.
- **Documented set-up:** The original 2022 Strategy 47 post describes 36-range bars. For the July 2026 Q3/Q4 deployment, Strategy 47 A uses CL 3-minute bars with long and short entries from 05:00 inclusive to 06:45 exclusive, US Central. The package header identifies SL=100 ticks for this deployment and 400 ticks as the earlier base-code default. The package sets Quantity=1 and FlattenAtWindowEnd=true.
- **Needs:** The strategy applies NinjaTrader VWMA, EMA and SMA to primary-series closes. It adds no secondary series and contains no tick-by-tick callback.
- **Limits:** Applying it to another primary instrument prints a CL warning and continues. With the time filter enabled and window flattening disabled, the bar-close profit exits are skipped outside the window. The protective stop and native session-close handling are configured independently. An exit decision uses the bar close, while the order itself is a market order.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:2-5`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:22-24`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:100-106`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:2-5`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:117-120`, `strategies/strategy-47.md:36-38`, `strategies/strategy-47.md:60-60`, `forwardtest/strategy/strategy-47-a.md:2-9`, `forwardtest/strategy/strategy-47-a.md:20-22`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:30-30`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:12-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:26-34`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:36-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:70-96`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:98-124`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:126-148`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:150-173`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs:175-204`.

**Files.** [`Strategy47_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_A_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | CL | 3 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| CL | Minute 3 | 2019-01-01 to 2026-11-13 | 118 | -$2,040 | -0.32 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): CL 3-minute bars; `SL=100`, `EnableTimeFilter=true`, `StartTime=50000`, `EndTime=64500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `PriceFilterSmaPeriod=90`, `AlignmentSmaPeriod=90`, `AlignmentVwmaPeriod=90`, `RecentAlignmentBarsAgo=2`, `OlderAlignmentBarsAgo=5`, `PriorCloseBarsAgo=1`, `PullbackExtremeBarsAgo=2`, `PullbackVwmaBarsAgo=1`, `EmaSlopeBarsAgo=1`.
- **To know before running it:** The author's recipe is for CL; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The source logs its intended CL instrument when applied to other markets and continues processing.
- **Comparison with the author's class:** 144 identical trades on NQ, 3-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score -0.29 against -0.58 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: -0.24 against -0.43). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy47_A_EnhancedOptimized.cs`](../optimized-originals/Strategy47_A_EnhancedOptimized.cs), labeled `Strategy47_A_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 3-minute bars. ES and MES: 3-minute bars, and set `SL=70`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `SL` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (184 trades), ES (176 trades).
- **First search:** 2 of its 4 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 192 of the 192 parameter sets of the 2 runs NinjaTrader had made of the class by then. 2 of them were repeated in NinjaTrader afterwards: 192 of 192 parameter sets identical. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `FlattenAtWindowEnd` true → false, `EndTime` 64500 → 61500, `SL` 100 → 350, `StartTime` 50000 → 33000.
- **Changed from the reference set-up, ES and MES:** `FlattenAtWindowEnd` true → false, `EndTime` 64500 → 61500, `SL` 100 → 70, `StartTime` 50000 → 33000.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 143 | −$1 | −0.29 | 0.14 | 0.79 | $4,347 |
| Optimized (delivered) | NQ | 181 | $1 | 0.03 | −0.36 | 1.04 | $9,125 |
| Reference set-up | MNQ | 121 | −$0.2 | −0.69 | −0.46 | 0.52 | $546 |
| Optimized (delivered) | MNQ | 156 | −$0.3 | −0.13 | −0.60 | 0.86 | $1,456 |
| Reference set-up | ES | 128 | −$2 | −0.45 | −0.59 | 0.57 | $4,368 |
| Optimized (delivered) | ES | 174 | −$2 | −0.21 | −0.71 | 0.80 | $5,980 |
| Reference set-up | MES | 83 | −$0.3 | −0.68 | −0.82 | 0.43 | $424 |
| Optimized (delivered) | MES | 109 | −$0.4 | −0.58 | −0.82 | 0.58 | $659 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$1 → $1 (Sharpe −0.29 → 0.03, since 2024 0.14 → −0.36); MNQ −$0.2 → −$0.3 (Sharpe −0.69 → −0.13, since 2024 −0.46 → −0.60); ES −$2 → −$2 (Sharpe −0.45 → −0.21, since 2024 −0.59 → −0.71); MES −$0.3 → −$0.4 (Sharpe −0.68 → −0.58, since 2024 −0.82 → −0.82). **On MNQ, MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size.
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $1 → −$2; MNQ −$0.3 → −$1; ES −$2 → −$4; MES −$0.4 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 2020%; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $1,085, 2020 −$6,663, 2021 $580, 2022 $12,408, 2023 $266, 2024 −$471, 2025 −$5,073, 2026 −$631; ES 2019 −$671, 2020 −$2,067, 2021 −$95, 2022 $1,583, 2023 $1,875, 2024 −$1,622, 2025 −$3,067, 2026 $922.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $67,005, $1 a day); two thirds up to 1 ($67,005, $1 a day); most net result a day at 1 contract ($67,005, $1 a day); participation limit: not met even by one contract (90.1% of the entries and 80.7% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (52.6% of the entries and 46.2% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (11.5% of the entries and 5.7% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (55.0% of the entries and 47.7% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: no fully priced tested size with a positive result.

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores −0.29 against −0.58 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone −0.24 and −0.43): on NQ 0.06 over the whole history and −0.39 for 2024-26 (reference set-up: −0.62 and 0.03), on ES −0.12 and −0.51 (−0.53 and −0.60), on MNQ −0.03 and −0.48 (−0.84 and −0.49), on MES −0.35 and −0.47 (−0.78 and −0.84). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $1,502 on NQ and −$3,142 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.57 on NQ and 0.08 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.22 and 0.06 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.65. In 65% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EndTime` 61500 (the smallest value tested); `StartTime` 33000 (the smallest value tested).
- Candidate `s1` scored −0.65. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.68. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored −0.68. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (delivered) scored −0.29. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.50 (the study's final choice, `s2`, on the same days 0.22, the reference set-up −0.27); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.57 (the study's final choice, `s2`, on the same days 0.22, the reference set-up −0.27); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.49 (the study's final choice, `s2`, on the same days 0.06, the reference set-up −0.59); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.08 (the study's final choice, `s2`, on the same days 0.06, the reference set-up −0.59). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.58) | −$1 (−0.29 / 0.14; $4,347; −0.29) | −$0.2 (−0.69 / −0.46; $546; −0.67) | −$2 (−0.45 / −0.59; $4,368; −0.57) | −$0.3 (−0.68 / −0.82; $424; −0.81) |
| `s1` (-0.65) | −$2 (−0.16 / −1.18; $10,124; −0.75) | −$0.3 (−0.18 / −1.34; $1,029; −0.73) | $2 (0.22 / −0.87; $4,605; −0.30) | −$0.2 (−0.34 / −1.37; $575; −0.82) |
| `s1b` (-0.68) | −$1 (−0.23 / −0.08; $4,985; −0.36) | −$0.3 (−0.58 / −0.67; $665; −0.68) | −$3 (−0.62 / −0.74; $6,648; −0.78) | −$0.3 (−0.73 / −0.90; $484; −0.90) |
| `s1h` (-0.68) | −$1 (−0.23 / −0.08; $4,985; −0.36) | −$0.3 (−0.58 / −0.67; $665; −0.68) | −$3 (−0.62 / −0.74; $6,648; −0.78) | −$0.3 (−0.73 / −0.90; $484; −0.90) |
| `s2` (-0.29), delivered | $1 (0.03 / −0.36; $9,125; −0.17) | −$0.3 (−0.13 / −0.60; $1,456; −0.25) | −$2 (−0.21 / −0.71; $5,980; −0.32) | −$0.4 (−0.58 / −0.82; $659; −0.41) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `EndTime` 61500 → 64500, `SL` 350 → 300, `StartTime` 33000 → 43000; ES and MES: `EndTime` 61500 → 64500, `SL` 70 → 60, `StartTime` 33000 → 43000.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `FlattenAtWindowEnd` false → true, `EndTime` 61500 → 64500, `SL` 350 → 600, `StartTime` 33000 → 43000; ES and MES: `FlattenAtWindowEnd` false → true, `EndTime` 61500 → 64500, `SL` 70 → 120, `StartTime` 33000 → 43000.
- Candidate `s1h`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `FlattenAtWindowEnd` false → true, `EndTime` 61500 → 64500, `SL` 350 → 600, `StartTime` 33000 → 43000; ES and MES: `FlattenAtWindowEnd` false → true, `EndTime` 61500 → 64500, `SL` 70 → 120, `StartTime` 33000 → 43000.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 192 sets per market.

First-grid choice: EndTime=64500, FlattenAtWindowEnd=False, SL=300, StartTime=43000, TrendVwmaPeriod=180, BarMinutes=3 (NQ); EndTime=64500, FlattenAtWindowEnd=False, SL=60, StartTime=43000, TrendVwmaPeriod=180, BarMinutes=3 (ES).
Bars: [3, 5] -> [1, 2, 3, 5] (lower edge, beyond it).

- EndTime: NQ [61500, 63000, 64500], ES [61500, 63000, 64500] (lower edge, beyond it, by the list's step)
- SL: NQ [250, 300, 350], ES [50, 60, 70] (refined: half-gaps)
- StartTime: NQ [33000, 40000, 43000], ES [33000, 40000, 43000] (lower edge, beyond it, by the list's step)
- TrendVwmaPeriod: NQ [180, 225, 270], ES [180, 225, 270] (upper edge, beyond it)

Sets per market per bar period: 81; per market: 324.

</details>

- **Independent review** ([b09](../optimized-originals/reviews/b09.md), 2026-12-01 01:39; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 8, 12, 13, 14; corrected or answered since: 8, 13. The reviewer on the weight of the evidence (figures as they were on that day): The reference lost on all four markets. There were 143/128 priced mini trades and only 3/2 positive years. Across 192 sets the best neighborhood was −0.46, or −0.48 in the 96-set restricted search. Overfitting was 68%/85%, walk-forward −0.22/0.01, and doubled-cost net −$3.62/−$3.50. Neither mini meets base participation.


### `Strategy47`

*Version:* the author's release.

Strategy47 trades a pullback through a 180-bar volume-weighted moving average after three averages have aligned at two earlier points. It enters with a market order and can exit on a favorable closing price, a tick stop or the session close.

- **Entry rule:** All moving averages use Close. For a short, VWMA(180) < EMA(180) < EMA(360) both two and five bars ago. The current high must exceed the current VWMA(180), and the previous close must be below the current VWMA(180), close, VWMA(14) and SMA(90). The high two bars ago must be below VWMA(180) one bar ago, and the current SMA(90) must be below the current VWMA(180). For a long, VWMA(180) > EMA(180) > EMA(360) both two and five bars ago. The current low must be below the current VWMA(180), and the previous close must be above the current VWMA(180), close, VWMA(14) and SMA(90). The low two bars ago must exceed VWMA(180) one bar ago. The current SMA(90) must exceed the current VWMA(90), and the current EMA(180) must exceed its value one bar ago. Qualifying primary-bar closes submit EnterShort or EnterLong market orders.
- **Exits:** At each primary-bar close, the strategy submits ExitShort when Close[0] < Position.AveragePrice and ExitLong when Close[0] > Position.AveragePrice. Both are market exit calls. The code checks short entry, short exit, long entry and long exit in that order. SetStopLoss applies a non-simulated stop measured in ticks, with SL=400 by default. Native session-close handling is enabled with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. OnBarUpdate also returns when BarsInProgress differs from zero or the primary bar index is below five. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class has no intraday-window, weekday or cumulative-profit filter.
- **Size:** Each entry and explicit market exit passes Convert.ToInt32(DefaultQuantity). The strategy leaves quantity to the platform and has no position-sizing setting of its own.
- **Documented set-up:** The April 2022 release specified 36-range bars, an unlimited stop and exit on session close. The September 2022 master list records ES on nine-minute and HG on 12-minute bars with a 40,000,000-tick stop. A December 2022 equity-futures sheet lists 13-minute EMD and six-minute MYM with a 100,000-tick stop and a study-wide 4 p.m. Central autoclose (5 p.m. Eastern). The August 2, 2023 update listed NQ on three-minute bars with two contracts. The Q2 incubator sheet linked March 2, 2025 also records YM on 14-minute bars, ZB on nine-minute bars, and 6B on one-, seven- and 16-minute bars, all with a 100-tick stop. On March 30, 2025, the author proposed increasing the three-minute CL deployment with a 100-tick stop from three to eight contracts. The May 14, 2025 Week 7 sheet lists ES 06-25 on 16-minute bars with a 100-tick stop and also lists RTY on five, GC on four, CL on three and 6B on seven-minute bars, each with the same 100-tick stop. The sheet gives no entry window for these rows. A June 8, 2025 report describes a test on one full-size CL contract and gives no chart interval or stop for it. The September 19, 2025 Q4 proposal lists Strategy 47 on NQ without a bar period or stop setting.
- **Needs:** NinjaTrader VWMA, EMA and SMA use only the primary close series. The source adds no secondary series and requests no intrabar tick updates.
- **Limits:** The release calls the stop unlimited, while the code default is SL=400. The release compares the high or low two bars ago to the current VWMA(180), while the code compares it to VWMA(180) one bar ago. The release describes the short-side SMA(90) comparison against VWMA(90). The code uses VWMA(180) there. The December equity-futures sheet says the tests added a secondary one-tick series. The published class has no AddDataSeries call.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs:25-62`, `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs:64-89`, `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs:92-120`, `downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs:122-153`, `strategies/strategy-47.md:20-36`, `strategies/strategy-47.md:60-62`, `strategies/strategy-47.md:75-84`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:102-123`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:125-151`, `content/the-mudder-report/2023-08-02-the-mudder-report-30-7923-72823-week/index.md:166-171`, `content/the-mudder-report/2025-05-14-q2-2025-forward-test-results/index.md:2-5`, `content/the-mudder-report/2025-05-14-q2-2025-forward-test-results/index.md:26-29`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:16-20`, `content/the-mudder-report/2025-09-19-the-mudder-report-q3-ended-up-154k/index.md:166-176`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:23-23`, `content/strategy-descriptions/2022-09-16-automated-trading-strategy-54/index.md:79-79`, `content/strategy-descriptions/2022-10-01-automated-trading-strategy-55/index.md:53-53`, `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/sheets/01-sheet1.csv:311-313`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:20-21`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-1`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:93-94`, `content/the-mudder-report/2025-03-30-nasdaq-futures-violate-multi-year/index.md:142-147`, `content/the-mudder-report/2025-05-14-q2-2025-forward-test-results/index.md:138-143`, `content/ats-research/2025-06-08-using-ai-to-develop-prop-firm-strategies-86f/index.md:141-148`, `content/the-mudder-report/2025-03-02-using-machine-learning-to-accelerate/index.md:2-4`, `content/the-mudder-report/2025-03-02-using-machine-learning-to-accelerate/index.md:24-24`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:16-21`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:69-71`.

**Files.** [`Strategy47.cs`](../../downloads/gdrive/copy-of-strategy-47__1P08YgW77MfSplspbGovA2_zX0L2AI3Bk/src/Strategies/Strategy47.cs).

**The author's published back-tests and sheets.**

65 rows of the author's own result sheets and posts name this class (60 forward test, 3 backtest, 2 optimization), in 12 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NQ | 3 minute | 2022-07-01 to 2023-07-01 | $15,685 | 2.93 | -$5,700 | 131 | `downloads/gdrive/q2-ats-performance-update__1tTC16OWJuhHAu0NDjK_7vedhUNvDbg3t/Q2 ATS Performance Update.png` |
| backtest | EMD | 13 minute | 2021-12-01 to 2022-12-01 | $6,970 | 117.17 | -$40 | 21 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:93` |
| backtest | MYM | 6 minute | 2021-12-01 to 2022-12-01 | $642 | 643.00 | -$1 | 50 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:94` |
| optimization | ES | 9 Minute | 2021-09-01 to 2022-09-02 | $4,375 | 99.00 | $0 | 24 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 313 |
| optimization | HG | 12 Minute | 2021-09-01 to 2022-09-02 | $2,763 | 99.00 | $0 | 25 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 311 |
| forward test |  |  |  | -$300 |  |  |  | `downloads/gsheet/mudder-report-11-27__1jSWk3LdPbtzOQM_hr3x1JfAoBvSg23i8KQJg7LwKpQ8/Mudder Report 11_27.xlsx`, sheet "Copy of Copy of Pivot Table 1", row 23 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 27).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 83 | $4,160 | 3.25 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MYM 6-minute bars; `SL=100000`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `PriceFilterSmaPeriod=90`, `AlignmentSmaPeriod=90`, `AlignmentVwmaPeriod=90`, `RecentAlignmentBarsAgo=2`, `OlderAlignmentBarsAgo=5`, `PriorCloseBarsAgo=1`, `PullbackExtremeBarsAgo=2`, `PullbackVwmaBarsAgo=1`, `EmaSlopeBarsAgo=1`.
- **To know before running it:** The author's recipe is for MYM; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The master sheet reports secondary one-tick data. The archived class uses only its primary series.
- **Comparison with the author's class:** 361 identical trades on NQ, 6-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.73 against -0.04 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.73 against 0.05). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy47Optimized.cs`](../optimized-originals/Strategy47Optimized.cs), labeled `Strategy47Optimized`; its defaults are the settings for NQ and MNQ on 16-minute bars. ES and MES: 16-minute bars, and set `SL=20000`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `SL` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (355 trades), ES (369 trades).
- **First search:** 1 of its 6 optimizer runs were computed by an exact simulator of this class on the development machine, the others by NinjaTrader's optimizer. The simulator was used only because it equals NinjaTrader's own log field by field (the excursion totals aside) on 810 of the 810 parameter sets of the 5 runs NinjaTrader had made of the class by then. 1 of them was repeated in NinjaTrader afterwards: 162 of 162 parameter sets identical. Every final run of the candidates was made in NinjaTrader.
- **Changed from the reference set-up, NQ and MNQ:** `FastVwmaPeriod` 14 → 6, `TrendEmaPeriod` 180 → 240, `TrendVwmaPeriod` 180 → 108, bar period (minutes) 6 → 16.
- **Changed from the reference set-up, ES and MES:** `SL` 100000 → 20000, `FastVwmaPeriod` 14 → 6, `TrendEmaPeriod` 180 → 240, `TrendVwmaPeriod` 180 → 108, bar period (minutes) 6 → 16.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 357 | −$1 | −0.04 | 0.20 | 0.97 | $17,125 |
| Optimized (delivered) | NQ | 354 | −$1 | −0.01 | 0.21 | 0.99 | $19,395 |
| Reference set-up | MNQ | 358 | $0.2 | 0.07 | 0.01 | 1.05 | $1,775 |
| Optimized (delivered) | MNQ | 367 | $0.3 | 0.07 | 0.43 | 1.05 | $1,883 |
| Reference set-up | ES | 352 | −$1 | −0.06 | 0.26 | 0.96 | $10,565 |
| Optimized (delivered) | ES | 368 | $17 | 0.90 | 1.72 | 1.96 | $5,393 |
| Reference set-up | MES | 237 | −$0.05 | −0.04 | −0.40 | 0.97 | $724 |
| Optimized (delivered) | MES | 218 | $3 | 1.27 | 1.47 | 2.61 | $333 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$1 → −$1 (Sharpe −0.04 → −0.01, since 2024 0.20 → 0.21); MNQ $0.2 → $0.3 (Sharpe 0.07 → 0.07, since 2024 0.01 → 0.43); ES −$1 → $17 (Sharpe −0.06 → 0.90, since 2024 0.26 → 1.72); MES −$0.05 → $3 (Sharpe −0.04 → 1.27, since 2024 −0.40 → 1.47).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$1 → −$5; MNQ $0.3 → −$0.4; ES $17 → $13; MES $3 → $2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ 762%; ES 85%; MES 69%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$970, 2020 −$480, 2021 −$8,895, 2022 −$6,125, 2023 $8,545, 2024 $6,130, 2025 $4,000, 2026 −$3,405; ES 2019 −$926, 2020 $3,352, 2021 $4,569, 2022 −$1,449, 2023 $290, 2024 $6,626, 2025 $19,903, 2026 $2,930.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 14: 0.39, 15: 0.47, **16: 0.05**, 17: 0.16, 18: 0.35 (mean 0.28; the five side by side 0.40, mean correlation of their daily results 0.36; 12% of their entries and 17% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 14: −0.44, 15: −0.27, **16: 1.41**, 17: −0.32, 18: −0.27 (mean 0.02; the five side by side −0.09, mean correlation of their daily results 0.36; 15% of their entries and 18% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (31.1% of the entries and 40.4% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $13,084, $0.3 a day); two thirds up to 1 ($13,084, $0.3 a day); most net result a day at 1 contract ($13,084, $0.3 a day); participation limit: not met even by one contract (18.8% of the entries and 28.1% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $242,250, $63 a day); two thirds up to 20 ($1,190,665, $228 a day); most net result a day at 55 contracts ($3,216,514, $349 a day); participation limit: up to 1 contract (8.2% of the entries and 8.7% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $25,040, $9 a day); two thirds up to 22 ($133,431, $36 a day); most net result a day at 58 contracts ($341,158, $54 a day); participation limit: not met even by one contract (18.3% of the entries and 26.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: at least nine tenths of the executed exits on time up to 40 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.8% late there; 95% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 20 ($312 a day, Sharpe 0.85), two thirds up to 40 ($548 a day, Sharpe 0.75).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.73 against −0.04 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.73 and 0.05): on NQ −0.01 over the whole history and 0.10 for 2024-26 (reference set-up: −0.21 and 0.12), on ES 0.92 and 1.91 (−0.21 and 0.50), on MNQ 0.00 and 0.35 (0.01 and 0.04), on MES 1.15 and 1.44 (−0.16 and −0.43). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$1,200 on NQ, against $597 on MNQ, $35,294 on ES and $3,232 on MES. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$1,395 together and 2023 to 2026 net $1,992. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.40 on NQ and 0.74 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.09 and 1.03 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Candidate `s1` scored 0.55. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.58. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.73. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.58 (the study's final choice, `s2`, on the same days −0.09, the reference set-up 0.10); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.40 (the study's final choice, `s2`, on the same days −0.09, the reference set-up 0.10); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.88 (the study's final choice, `s2`, on the same days 1.03, the reference set-up 0.43); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.74 (the study's final choice, `s2`, on the same days 1.03, the reference set-up 0.43). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.04) | −$1 (−0.04 / 0.20; $17,125; −0.04) | $0.2 (0.07 / 0.01; $1,775; 0.03) | −$1 (−0.06 / 0.26; $10,565; 0.15) | −$0.05 (−0.04 / −0.40; $724; −0.30) |
| `s1` (0.55) | −$1 (−0.03 / 0.20; $20,530; 0.03) | −$1 (−0.13 / 0.18; $2,602; −0.02) | $15 (0.80 / 1.43; $5,393; 1.03) | $2 (1.10 / 1.41; $374; 1.17) |
| `s1b` (0.58) | $3 (0.09 / −0.07; $14,190; 0.08) | −$0.05 (−0.01 / 0.19; $1,456; 0.15) | $16 (0.97 / 1.20; $4,243; 0.99) | $2 (1.01 / 1.17; $348; 1.09) |
| `s2` (0.73), delivered | −$1 (−0.01 / 0.21; $19,395; 0.05) | $0.3 (0.07 / 0.43; $1,883; 0.18) | $17 (0.90 / 1.72; $5,393; 1.41) | $3 (1.27 / 1.47; $333; 1.30) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `FastVwmaPeriod` 6 → 8 (on every market).
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `FastVwmaPeriod` 6 → 8, `SlowEmaPeriod` 360 → 468, `TrendEmaPeriod` 240 → 180 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 486 sets per market.

First-grid choice: FastVwmaPeriod=8, SL=100000, SlowEmaPeriod=360, TrendEmaPeriod=240, TrendVwmaPeriod=108, BarMinutes=16 (NQ); FastVwmaPeriod=8, SL=20000, SlowEmaPeriod=360, TrendEmaPeriod=240, TrendVwmaPeriod=108, BarMinutes=16 (ES).
Bars: [6, 11, 16] -> [11, 16, 20, 24] (upper edge, beyond it).

- FastVwmaPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- SL: NQ [100000], ES [20000] (upper edge is an 'off' value: kept)
- SlowEmaPeriod: NQ [306, 360, 414], ES [306, 360, 414] (refined: half-gaps)
- TrendEmaPeriod: NQ [240, 300, 360], ES [240, 300, 360] (upper edge, beyond it)
- TrendVwmaPeriod: NQ [54, 81, 108], ES [54, 81, 108] (lower edge, beyond it)

Sets per market per bar period: 81; per market: 324.

Extension (2026-12-01 13:34 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (24 minutes), so the bar periods [28, 32, 38, 48] are added with the same sets; the study and the choice are made again on the whole second grid (8 bar periods, 648 sets per market).

</details>

- **Independent review** ([b09](../optimized-originals/reviews/b09.md), 2026-12-01 01:39; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 5, 12, 13, 14; corrected or answered since: 5, 13. The reviewer on the weight of the evidence (figures as they were on that day): Among 486 sets the selected neighborhood scored 0.30, with 22% overfitting and walk-forward −0.35/0.38. The best 5% supplied 539%/78%, with 5/7 positive years. Base net of $3.33/$16.29 falls to −$0.18/$12.35 at doubled costs. The selected ES stop of 20,000 ticks offers little protection.


### `Strategy47_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

Strategy 47 B trades a pullback to a volume-weighted moving average after two earlier bars confirm the ordering of three trend averages. It enters both directions during its overnight RTY window and submits a market exit when a bar closes on the profitable side of the average entry price.

- **Entry rule:** All averages use Close. On a primary bar close, a short requires VWMA(180) < EMA(180) < EMA(360) both two and five bars ago. The current high must exceed the current VWMA(180). The prior close must be below the current VWMA(180), close, VWMA(14) and SMA(90). The high two bars ago must be below the VWMA(180) one bar ago, and the current SMA(90) must be below VWMA(180). For a long, both earlier stacks require VWMA(180) > EMA(180) > EMA(360). The current low must be below the current VWMA(180). The prior close must exceed the current VWMA(180), close, VWMA(14) and SMA(90). The low two bars ago must exceed the VWMA(180) one bar ago. The current SMA(90) must exceed VWMA(90), and the current EMA(180) must exceed its previous value. A permitted setup submits a market entry for Quantity on that bar-close evaluation.
- **Exits:** SetStopLoss places a non-simulated stop-market order at SL=100 ticks from entry. When the time gate permits trading, a close strictly below Position.AveragePrice submits a short market exit, and a close strictly above submits a long market exit. An allowed opposite market entry can reverse an open position because neither entry requires the strategy to be flat. There is no fixed profit target. With the time filter enabled, FlattenAtWindowEnd=true submits a market exit for the held side on each eligible bar close outside the window until flat. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the native session-close exit.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update also requires BarsInProgress equal to zero and CurrentBars[0] at least five. EnableTimeFilter=true uses StartTime=1500 inclusive and EndTime=31500 exclusive on the Central clock. A start later than the end wraps through midnight. Outside the window the method returns after its flatten check, skipping both signal entries and close-based profit exits. Direction=TradeDir.Both allows both sides, while Long and Short restrict the entry side. A different primary instrument triggers a warning at data load and still runs the logic.
- **Size:** Quantity=1 sets the entry, close-based exit and window exit order size. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries apply. The source has no automatic size changes.
- **Documented set-up:** The April 2022 description used 36-range bars for the original Strategy 47. The July 2026 Q3/Q4 roster lists the RTY deployment on 5-minute bars from 00:15 to 03:15 US Central in both directions. The B class header identifies the stop as 100 ticks and gives the earlier base-code default as 400 ticks. Its defaults are SL=100, EnableTimeFilter=true, StartTime=1500, EndTime=31500, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both.
- **Needs:** Uses the primary instrument’s bars and volume with NinjaTrader VWMA, EMA and SMA. The source declares no added data series, external indicator or tick-by-tick signal processing.
- **Limits:** A profitable close triggers a market exit and does not specify its fill price. The long side compares SMA(90) with VWMA(90) and checks the EMA slope. The short side compares SMA(90) with VWMA(180) and has no slope condition. With the time filter active and window flattening disabled, close-based profit exits resume when the window reopens.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:1-5`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:98-106`, `content/strategy-descriptions/2022-04-30-automated-trading-strategy-47/index.md:171-173`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:1-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:30-31`, `strategies/strategy-47.md:36-37`, `strategies/strategy-47.md:60-62`, `strategies/strategy-47.md:75-84`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:12-24`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:28-68`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:70-95`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:98-124`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:126-148`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:150-172`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs:175-203`.

**Files.** [`Strategy47_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy47_B_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | RTY | 5 minute | 2026-07-19 to 2026-07-24 | $0 | — | $0 | 0 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| RTY | Minute 5 | 2019-01-01 to 2026-11-13 | 43 | -$1,440 | -0.47 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): RTY 5-minute bars; `SL=100`, `EnableTimeFilter=true`, `StartTime=1500`, `EndTime=31500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `TrendVwmaPeriod=180`, `TrendEmaPeriod=180`, `SlowEmaPeriod=360`, `FastVwmaPeriod=14`, `SmaPeriod=90`, `MiddleVwmaPeriod=90`, `ComparisonBarsAgo=1`, `RecentAlignmentBarsAgo=2`, `EarlierAlignmentBarsAgo=5`.
- **To know before running it:** The author's recipe is for RTY; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). The class prints an instrument warning on NQ, ES and their micros and continues evaluating signals.
- **Comparison with the author's class:** 42 identical trades on NQ, 5-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** none of the candidates of the final comparison beat the author's reference set-up (score -0.12; best candidate `s1` -0.16); the delivered class has the author's documented settings as its defaults. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026.
- **Delivered class:** [`Strategy47_B_EnhancedOptimized.cs`](../optimized-originals/Strategy47_B_EnhancedOptimized.cs), labeled `Strategy47_B_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 5-minute bars. ES and MES: 5-minute bars, the same settings.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (42 trades), ES (42 trades).

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up (delivered) | NQ | 42 | −$0.4 | −0.21 | 0.86 | 0.71 | $1,630 |
| Reference set-up (delivered) | MNQ | 44 | −$0.1 | −0.31 | 0.20 | 0.65 | $174 |
| Reference set-up (delivered) | ES | 42 | −$0.2 | −0.11 | 0.60 | 0.86 | $1,175 |
| Reference set-up (delivered) | MES | 31 | −$0.1 | −0.42 | −0.57 | 0.56 | $126 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$0.4 → −$1; MNQ −$0.1 → −$0.2; ES −$0.2 → −$1; MES −$0.1 → −$0.2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$235, 2020 −$339, 2021 $0, 2022 −$856, 2023 −$5, 2024 $70, 2025 $195, 2026 $375; ES 2019 −$183, 2020 $445, 2021 −$220, 2022 −$690, 2023 −$235, 2024 $300, 2025 $260, 2026 $12.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (78.6% of the entries and 69.0% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (47.7% of the entries and 50.0% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (23.8% of the entries and 21.4% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (54.8% of the entries and 45.2% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: no fully priced tested size with a positive result; ES: no fully priced tested size with a positive result.

**Delivered: the reference set-up. No candidate taken to the final comparison beat it.** The best one (`s1`) scores −0.16 against −0.12 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.18 and 0.14): on NQ −0.22 over the whole history and 0.83 for 2024-26 (reference set-up: −0.28 and 0.62), on ES −0.34 and 0.43 (−0.26 and 0.48), on MNQ −0.28 and −0.33 (−0.32 and −0.12), on MES −0.65 and −0.72 (−0.46 and −0.61). **The class trades rarely.** No set of the grid makes 20 trades a year on both markets, the study's usual floor (lowered to 10, 5 or 3 a year for classes that trade rarely); here the choice was made among the sets with at least 5 a year, some 40 trades in the eight years of history. That is little evidence for any setting.

How the choice was made and tested:

- Where candidate `s1`'s settings sit in the two grids: In the first grid `FastVwmaPeriod` 9 was the smallest value tested. The second grid tested 5, 7 and 9 and its choice has 9 again. In the first grid the bar period 5 was the smallest value tested. The second grid tested 3, 4, 5 and 6 and its choice has 5 again. No setting of it is on the same edge of both grids.
- Candidate `s1` scored −0.16. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` scored −0.22. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the first grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.40 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.06, the reference set-up −0.08); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.15 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.06, the reference set-up −0.08); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.36 (the grid's own choice, candidate `s1`, not `reference`, on the same days −0.34, the reference set-up −0.26); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.04 (the grid's own choice, candidate `s1`, not `reference`, on the same days −0.34, the reference set-up −0.26). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2 and above it in 2.**
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.33 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.06, the reference set-up −0.08); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.79 (the grid's own choice, candidate `s1`, not `reference`, on the same days 0.06, the reference set-up −0.08); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −1.00 (the grid's own choice, candidate `s1`, not `reference`, on the same days −0.34, the reference set-up −0.26); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.68 (the grid's own choice, candidate `s1`, not `reference`, on the same days −0.34, the reference set-up −0.26). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.12), delivered | −$0.4 (−0.21 / 0.86; $1,630; 0.17) | −$0.1 (−0.31 / 0.20; $174; −0.22) | −$0.2 (−0.11 / 0.60; $1,175; 0.11) | −$0.1 (−0.42 / −0.57; $126; −0.53) |
| `s1` (-0.16) | **−$0.3 (−0.15 / 1.04; $1,590; 0.31)** | −$0.1 (−0.34 / −0.20; $219; −0.30) | −$0.3 (−0.20 / 0.44; $1,294; 0.05) | −$0.1 (−0.67 / −0.73; $132; −0.68) |
| `s1b` (-0.22) | −$0.4 (−0.21 / 0.86; $1,630; 0.17) | −$0.1 (−0.31 / 0.20; $174; −0.22) | −$0.3 (−0.25 / 0.34; $1,266; −0.03) | −$0.1 (−0.72 / −0.94; $140; −0.82) |

- Candidate `s1`, what differs from the delivered settings: NQ and MNQ: `StartTime` 1500 → 0, `FastVwmaPeriod` 14 → 9; ES and MES: `SL` 100 → 20, `StartTime` 1500 → 0, `FastVwmaPeriod` 14 → 9.
- Candidate `s1b`, what differs from the delivered settings: NQ and MNQ: nothing differs; ES and MES: `SL` 100 → 20.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 540 sets per market.

First-grid choice: EndTime=31500, FastVwmaPeriod=9, FlattenAtWindowEnd=True, SL=100, StartTime=0, BarMinutes=5 (NQ); EndTime=31500, FastVwmaPeriod=9, FlattenAtWindowEnd=True, SL=20, StartTime=0, BarMinutes=5 (ES).
Bars: [5, 6, 7] -> [3, 4, 5, 6] (lower edge, beyond it).

- EndTime: NQ [21500, 24500, 31500], ES [21500, 24500, 31500] (lower edge, beyond it, by the list's step)
- FastVwmaPeriod: NQ [5, 7, 9], ES [5, 7, 9] (lower edge, beyond it)
- SL: NQ [88, 100, 112], ES [18, 20, 22] (refined: half-gaps)
- StartTime: NQ [0], ES [0] (lower edge, beyond it, by the list's step)

Sets per market per bar period: 27; per market: 108.

</details>

- **Independent review** ([b09](../optimized-originals/reviews/b09.md), 2026-12-01 01:39; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 12, 13; corrected or answered since: 13. The reviewer on the weight of the evidence (figures as they were on that day): Of 540 sets, 130 cleared the five-trade annual floor. The best neighborhood scored −0.01, overfitting was 32% and walk-forward 0.15/−0.04. Both minis had only 42 priced reference trades, MES 31. No market earned a positive total. Doubled costs gave −$1.13/−$0.77. Including micros reversed the mini-only preference for s1, 0.18 versus 0.14, to −0.16 versus −0.12 for the reference.
