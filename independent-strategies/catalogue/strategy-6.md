# Strategy 6: the author's open-source classes

Written 2026-11-30 21:13 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-6.md`](../../strategies/strategy-6.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 6 B | NQ | Core | live | 114 | 442 | 13.6 | 0.94 | -$11,035 | -$97 | -$38,485 |
| Strategy 6 A | NQ | Core | armed | 114 | 315 | 9.8 | 0.75 | -$42,905 | -$376 | -$48,820 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, lines 198, 239). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering.

## Classes

### `Strategy6_B_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment B.

The strategy checks where Polarized Fractal Efficiency (PFE) falls within its recent range and uses a second stochastic on price to confirm direction. A Central-time window controls entry, and a currency stop protects the position.

- **Entry rule:** On a primary bar close inside the window, the first condition reads DoubleStochasticsinput(PFE(Close, 14, 10), 10)[0]. A value >= DStop with IsRising(DoubleStochastics(Close, 10).K) == true and Direction != TradeDir.Short submits EnterLong(Quantity, ""). Independently, a value <= Dsbottom with the same IsRising test == false and Direction != TradeDir.Long submits EnterShort(Quantity, ""). These are market entries. Price K must rise from the previous bar for a long. Equal or lower K qualifies for a short.
- **Exits:** SetStopLoss(CalculationMode.Currency, StopLossAmount) installs a currency stop with StopLossAmount=500. With FlattenAtWindowEnd=true, an outside-window primary bar close submits ExitLong() or ExitShort() for the held side and returns. An allowed opposite market entry can reverse the position. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit. The class defines no profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose and BarsRequiredToTrade=20. The update returns if BarsInProgress != 0 or CurrentBars[0] < 1. With EnableTimeFilter=true, ToTime(Time[0]) must be >= StartTime and < EndTime for same-day windows. If StartTime > EndTime, either bound suffices. Equal endpoints admit no bars. Disabling the filter admits all bar times. The defaults are StartTime=170000, EndTime=191500, Direction=TradeDir.Both, DStop=90 and Dsbottom=10. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries.
- **Size:** Quantity=1 supplies the contract count for each long and short market entry. The setting accepts positive integers.
- **Documented set-up:** The July 2026 Q3/Q4 Satellite row and the B class header specify NQ, 33-minute bars and 17:00–19:15 US Central. The author specifies a US Central platform clock. The 59-minute NQ deployment at 14:30–16:00 is the other Strategy 6 row. The B source uses the 90 and 10 thresholds, 14-period PFE with smoothing 10, two stochastic periods of 10 and a 500-unit currency stop.
- **Needs:** The sole primary series supplies Close to NinjaTrader PFE and DoubleStochastics. The package's DoubleStochasticsinput accepts PFE as its input and exposes its K plot as Values[0]. The strategy adds no secondary series and performs its signal calculation at bar close.
- **Limits:** The published Period=14 strategy property is unused. The PFE call fixes its period at 14 and smoothing at 10. Both stochastic calls fix their period at 10. The original January 2021 prose describes strict thresholds and falling K on the short side. The Enhanced source includes equality at both thresholds and uses a false IsRising result for shorts. Applying the class to a different instrument prints a warning and still permits entries.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:2-4`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:61-77`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-4`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:44-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-4`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:23-23`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:105-105`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:15-15`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:44-44`, `forwardtest/README.md:256-256`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:10-30`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:32-79`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:83-126`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:129-169`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:45-68`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:72-108`.

**Files.** [`Strategy6_B_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 33 minute | 2026-07-19 to 2026-07-24 | -$1,030 | 0.00 | $1,030 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 33 | 2019-01-01 to 2026-11-13 | 1,195 | $35,510 | 0.49 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 33-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`, `StopLossAmount=500`, `EnableTimeFilter=true`, `StartTime=170000`, `EndTime=191500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `PfeStochPeriod=10`, `PriceStochPeriod=10`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput.
- **Comparison with the author's class:** 1,195 identical trades on NQ, 33-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1h`): score 0.44 against -0.27 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.54 against -0.16). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy6_B_EnhancedOptimized.cs`](../optimized-originals/Strategy6_B_EnhancedOptimized.cs), labeled `Strategy6_B_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 45-minute bars. ES and MES: 45-minute bars, and set `StopLossAmount=500`.
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults, gives exactly the trades of the study's final runs: NQ (1877 trades), ES (2302 trades).
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 191500 → 151500, `PriceStochPeriod` 10 → 16, `StartTime` 170000 → 90000, `StopLossAmount` 500 → 2500, bar period (minutes) 33 → 45.
- **Changed from the reference set-up, ES and MES:** `EndTime` 191500 → 151500, `PriceStochPeriod` 10 → 16, `StartTime` 170000 → 90000, bar period (minutes) 33 → 45.
- **On the micros** these settings are in account currency and are divided by ten: `StopLossAmount`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,184 | $2 | 0.05 | 0.86 | 1.02 | $30,146 |
| Optimized (delivered) | NQ | 1,860 | $95 | 0.71 | 0.53 | 1.16 | $69,146 |
| Reference set-up | MNQ | 1,134 | −$0.4 | −0.12 | 0.59 | 0.97 | $3,283 |
| Optimized (delivered) | MNQ | 1,785 | $8 | 0.62 | 0.43 | 1.14 | $7,674 |
| Reference set-up | ES | 1,149 | −$19 | −1.09 | −0.75 | 0.77 | $40,068 |
| Optimized (delivered) | ES | 2,281 | $16 | 0.26 | −0.02 | 1.05 | $27,864 |
| Reference set-up | MES | 721 | −$3 | −1.32 | −0.71 | 0.71 | $3,947 |
| Optimized (delivered) | MES | 1,507 | $0.2 | 0.03 | −0.37 | 1.01 | $3,547 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ $2 → $95 (Sharpe 0.05 → 0.71, since 2024 0.86 → 0.53); MNQ −$0.4 → $8 (Sharpe −0.12 → 0.62, since 2024 0.59 → 0.43); ES −$19 → $16 (Sharpe −1.09 → 0.26, since 2024 −0.75 → −0.02); MES −$3 → $0.2 (Sharpe −1.32 → 0.03, since 2024 −0.71 → −0.37).
- **With the costs doubled** (net result a day at one contract): NQ $95 → $71; MNQ $8 → $5; ES $16 → −$14; MES $0.2 → −$5.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 287%; MNQ 331%; ES 1006%; MES 8675%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $4,898, 2020 $3,112, 2021 $40,070, 2022 $78,234, 2023 −$858, 2024 $42,569, 2025 $35,880, 2026 −$10,926; ES 2019 $1,297, 2020 $1,498, 2021 $604, 2022 $35,690, 2023 −$6,499, 2024 $8,192, 2025 $3,223, 2026 −$12,374.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $422,191, $95 a day); two thirds up to 4 ($1,688,479, $271 a day); most net result a day at 9 contracts ($3,798,843, $367 a day); participation limit: not met even by one contract (1.9% of the entries and 71.8% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $42,841, $8 a day); two thirds up to 4 ($171,390, $24 a day); most net result a day at 9 contracts ($385,709, $33 a day); participation limit: not met even by one contract (3.1% of the entries and 51.7% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $188,384, $16 a day); two thirds up to 2 ($376,915, $24 a day); most net result a day at 3 contracts ($565,548, $27 a day); participation limit: up to 2 contracts (0.3% of the entries and 0.9% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $21,205, $0.2 a day); two thirds up to 1 ($21,205, $0.2 a day); most net result a day at 1 contract ($21,205, $0.2 a day); participation limit: up to 1 contract (0.6% of the entries and 7.0% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 5 contracts (the largest size of the tested ladder that still does; 7.8% late there); 90% of the one-contract Sharpe ratio up to 3 ($241 a day, Sharpe 0.61), two thirds up to 5 ($359 a day, Sharpe 0.55); ES: not even one contract (1 not priced).

**Delivered: optimized settings (candidate `s1h`).** On the final comparison it scores 0.44 against −0.27 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.54 and −0.16): on NQ 0.82 over the whole history and 0.59 for 2024-26 (reference set-up: −0.08 and 1.15), on ES 0.40 and 0.34 (−1.09 and −0.62), on MNQ 0.68 and 0.51 (−0.28 and 0.81), on MES 0.17 and 0.02 (−1.37 and −0.70). **On ES the gain comes from the earlier years:** 2019 to 2022 net $39,089 together and 2023 to 2026 net −$7,459. **On MES the gain comes from the earlier years:** 2021 to 2023 net $2,186 together and 2024 to 2026 net −$1,924. In the walk-forward check of its study (the holding family of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.58 on NQ and −0.09 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1h`), made with the whole history in view, scored 0.94 and 0.41 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **A candidate that scores higher is not the default, because it carries trades overnight and the reference set-up does not:** `s1b` scores 0.88, and 60% of its NQ trades and 23% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day. Its settings and results are under "Alternative" below.

How the choice was made and tested:

- Of candidate `s1h`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `StartTime` 90000 (the smallest value tested); `StopLossAmount` 2500 (the largest value tested); `BarMinutes` 45 (the largest value tested).
- Candidate `s1` scored 0.67. It is the study's choice over the whole grid. It carries trades overnight where the reference set-up does not: 32% of its NQ trades and 15% of its ES trades are held more than ten hours (reference set-up: none and none), 1,384 of those 1,385 trades into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1b` (the alternative) scored 0.88. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It carries trades overnight where the reference set-up does not: 60% of its NQ trades and 23% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1h` (delivered) scored 0.44. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s1c` scored 0.09. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES ("Capacity alternatives" in [how the optimization was done](../optimized/README.md#how-the-optimization-was-done)).
- Candidate `s2` scored 0.68. It is the choice of a second grid (the note written before its runs is under "Second grid" below). It carries trades overnight where the reference set-up does not: 33% of its NQ trades and 19% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Walk-forward inside the holding family of the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.63 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.94, the reference set-up 0.45); NQ, chosen from both instruments' earlier years: 0.58 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.94, the reference set-up 0.45); ES, chosen from the instrument's own earlier years: 0.10 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.41, the reference set-up −2.12); ES, chosen from both instruments' earlier years: −0.09 (the grid's own choice, candidate `s1`, not `s1h`, on the same days 0.41, the reference set-up −2.12). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4. On ES the set of the grid that stands for the reference has the values the grid scales for ES: `StopLossAmount` 100 (the reference run on ES uses 500), so the ES figures named reference in this paragraph are not those of the reference run on ES.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.27) | $2 (0.05 / 0.86; $30,146; 0.53) | −$0.4 (−0.12 / 0.59; $3,283; 0.27) | −$19 (−1.09 / −0.75; $40,068; −0.86) | −$3 (−1.32 / −0.71; $3,947; −1.03) |
| `s1` (0.67) | **$166 (0.88 / 0.95; $69,193; 1.04)** | **$16 (0.82 / 0.82; $8,838; 0.91)** | **$28 (0.34 / 0.45; $32,776; 0.52)** | **$1 (0.09 / 0.08; $3,997; 0.21)** |
| `s1b` (0.88) | $88 (0.66 / 1.55; $52,396; 1.02) | $8 (0.61 / 1.48; $6,483; 0.97) | **$17 (0.37 / 1.40; $49,782; 0.92)** | **$1 (0.16 / 0.83; $3,567; 0.59)** |
| `s1c` (0.09) | $22 (0.16 / 0.07; $79,369; 0.27) | $1 (0.08 / 0.01; $7,692; 0.22) | −$6 (−0.10 / −0.22; $46,189; −0.02) | −$1 (−0.17 / −0.50; $6,314; −0.09) |
| `s1h` (0.44), delivered | $95 (0.71 / 0.53; $69,146; 0.71) | $8 (0.62 / 0.43; $7,674; 0.60) | $16 (0.26 / −0.02; $27,864; 0.37) | $0.2 (0.03 / −0.37; $3,547; 0.10) |
| `s2` (0.68) | **$153 (0.82 / 0.86; $67,389; 0.95)** | **$14 (0.73 / 0.78; $6,675; 0.80)** | **$46 (0.55 / 0.68; $36,350; 0.69)** | **$1 (0.09 / 0.18; $4,555; 0.27)** |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `EndTime` 151500 → 191500, `FlattenAtWindowEnd` true → false (on every market).
- Candidate `s1c`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `PriceStochPeriod` 16 → 10, bar period (minutes) 45 → 27 (on every market).
- Candidate `s2`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `EndTime` 151500 → 191500, `FlattenAtWindowEnd` true → false, `PfePeriod` 14 → 22, `StopLossAmount` 2500 → 3125; ES and MES: `EndTime` 151500 → 191500, `FlattenAtWindowEnd` true → false, `PfePeriod` 14 → 22, `StopLossAmount` 500 → 625.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1920 sets per market.

First-grid choice: EndTime=191500, FlattenAtWindowEnd=False, PfePeriod=14, PriceStochPeriod=16, StartTime=90000, StopLossAmount=2500, BarMinutes=45 (NQ); EndTime=191500, FlattenAtWindowEnd=False, PfePeriod=14, PriceStochPeriod=16, StartTime=90000, StopLossAmount=500, BarMinutes=45 (ES).
Bars: [27, 33, 39, 45] -> [39, 45, 56, 67] (upper edge, beyond it).

- EndTime: NQ [191500, 231500], ES [191500, 231500] (clock time, the list's step)
- PfePeriod: NQ [14, 18, 22], ES [14, 18, 22] (upper edge, beyond it)
- PriceStochPeriod: NQ [16, 20, 24], ES [16, 20, 24] (upper edge, beyond it)
- StartTime: NQ [10000, 50000, 90000], ES [10000, 50000, 90000] (clock time, the list's step)
- StopLossAmount: NQ [2500, 3125, 3750], ES [500, 625, 750] (upper edge, beyond it)

Sets per market per bar period: 162; per market: 648.

</details>

**Alternative** (candidate `s1b`, score 0.88; not the class's defaults). It scores higher than the delivered version and is not the default because of the holding rule.

- **To get it from the delivered settings, NQ and MNQ:** `EndTime` 151500 → 191500, `FlattenAtWindowEnd` true → false, `PfePeriod` 14 → 8, `PriceStochPeriod` 16 → 10, `StartTime` 90000 → 170000, `StopLossAmount` 2500 → 1000, bar period (minutes) 45 → 27.
- **To get it from the delivered settings, ES and MES (after the ES settings of the class file's header are entered):** `EndTime` 151500 → 191500, `FlattenAtWindowEnd` true → false, `PfePeriod` 14 → 8, `PriceStochPeriod` 16 → 10, `StartTime` 90000 → 170000, `StopLossAmount` 500 → 200, bar period (minutes) 45 → 27.

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | 1,860 | $95 | 0.71 | 0.53 | 1.16 | $69,146 |
| Alternative | NQ | 1,088 | $88 | 0.66 | 1.55 | 1.22 | $52,396 |
| Delivered | MNQ | 1,785 | $8 | 0.62 | 0.43 | 1.14 | $7,674 |
| Alternative | MNQ | 1,031 | $8 | 0.61 | 1.48 | 1.20 | $6,483 |
| Delivered | ES | 2,281 | $16 | 0.26 | −0.02 | 1.05 | $27,864 |
| Alternative | ES | 1,230 | $17 | 0.37 | 1.40 | 1.14 | $49,782 |
| Delivered | MES | 1,507 | $0.2 | 0.03 | −0.37 | 1.01 | $3,547 |
| Alternative | MES | 808 | $1 | 0.16 | 0.83 | 1.06 | $3,567 |

- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $847,262, $162 a day); two thirds up to 7 ($2,966,209, $415 a day); most net result a day at 16 contracts ($6,783,342, $565 a day); participation limit: not met even by one contract (100.0% of the entries and 64.1% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $85,927, $15 a day); two thirds up to 8 ($343,751, $46 a day); most net result a day at 22 contracts ($945,670, $69 a day); participation limit: not met even by one contract (83.5% of the entries and 43.6% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $147,906, $17 a day); two thirds up to 2 ($295,960, $27 a day); most net result a day at 4 contracts ($592,393, $34 a day); participation limit: not met even by one contract (84.5% of the entries and 38.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $15,869, $1 a day); two thirds up to 1 ($15,869, $1 a day); most net result a day at 1 contract ($15,869, $1 a day); participation limit: not met even by one contract (81.9% of the entries and 51.0% of those exits exceed it at one contract).
- Of the alternative's settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `StartTime` 170000 (the largest value tested); `BarMinutes` 27 (the smallest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years: 0.78 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.95, the reference set-up 0.45); NQ, chosen from both instruments' earlier years: 1.01 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.95, the reference set-up 0.45); ES, chosen from the instrument's own earlier years: 0.49 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.34, the reference set-up −2.12); ES, chosen from both instruments' earlier years: 0.23 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.34, the reference set-up −2.12). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4. On ES the set of the grid that stands for the reference has the values the grid scales for ES: `StopLossAmount` 100 (the reference run on ES uses 500), so the ES figures named reference in this paragraph are not those of the reference run on ES.


### `Strategy6_A_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4), deployment A.

Strategy 6 A trades afternoon momentum by combining the level of a double stochastic of PFE with the direction of a second double stochastic on price. It uses a currency stop and can close a position when its trading window ends.

- **Entry rule:** At data load the strategy creates PFE(Close, 14, 10), DoubleStochasticsinput(PFE1, 10) and DoubleStochastics(Close, 10). On each eligible primary bar close, submit EnterLong(Quantity, "") when the current first stochastic is at or above DStop=90, the second stochastic’s K has risen from its previous bar, and Direction permits longs. Submit EnterShort(Quantity, "") when the first is at or below Dsbottom=10, K is flat or falling, and Direction permits shorts. Both orders are market entries. The code checks levels on every eligible close and permits an opposite entry while holding.
- **Exits:** During configuration the strategy calls SetStopLoss with StopLossAmount=500 in account currency for the protective stop-market order on entry execution. FlattenAtWindowEnd=true submits a market exit through ExitLong() or ExitShort() at an outside-window bar close if a position remains. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 also enable the platform session exit. An opposite entry can reverse the position. The source sets no profit target.
- **Filters and limits:** Calculate=Calculate.OnBarClose. EnableTimeFilter=true admits bar timestamps from StartTime=143000 inclusive through EndTime=160000 exclusive, using the US Central platform clock. A window crossing midnight accepts either side of midnight. If start equals end the enabled window admits no bar. Disabling the filter admits every timestamp and bypasses the window exit. Direction=TradeDir.Both permits both sides. BarsRequiredToTrade=20 and a guard for CurrentBars[0] below 1 apply. A different primary instrument produces a warning and remains eligible to trade.
- **Size:** Quantity=1 supplies the contract count to both entry calls. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries cap entries on each side. The strategy has no size progression.
- **Documented set-up:** For the 2026 Q3/Q4 deployment, use NQ 59-minute bars with the 14:30–16:00 Central window and both directions. The A file sets DStop=90, Dsbottom=10, Period=14, StopLossAmount=500, EnableTimeFilter=true, StartTime=143000, EndTime=160000, FlattenAtWindowEnd=true, Quantity=1 and Direction=TradeDir.Both. The January 2021 post gave PFE period 14, smoothing 10 and stochastic period 10 and referred readers to the latest performance chart for bars.
- **Needs:** PFE and DoubleStochastics run on the primary series. The package supplies DoubleStochasticsinput.cs to apply a stochastic to the PFE series. Its K value is the first plot. The strategy adds no other data series and uses no tick-specific logic.
- **Limits:** The strategy declares Period=14, but the signal calls PFE with a literal 14. Changing Period in this class has no effect. The January 2021 post describes strict thresholds and a falling stochastic for shorts. The enhanced source includes equality at both thresholds and treats an unchanged price K as eligible for a short. A window boundary between two bar closes is only evaluated when the next bar closes.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:61-77`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:2-5`, `content/strategy-descriptions/2026-07-11-the-best-of-the-best-the-licensed/index.md:38-44`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:2-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-24`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:115-115`, `strategies/strategy-6.md:44-46`, `strategies/strategy-6.md:74-75`, `forwardtest/book.csv:239-239`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:5-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:15-15`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:10-26`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:28-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:71-92`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:94-129`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:131-171`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:60-69`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs:72-107`.

**Files.** [`Strategy6_A_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 59 minute | 2026-07-19 to 2026-07-24 | -$1,005 | 0.00 | $1,005 | 2 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Minute 59 | 2019-01-01 to 2026-11-13 | 1,073 | $1,765 | 0.03 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 59-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`, `StopLossAmount=500`, `EnableTimeFilter=true`, `StartTime=143000`, `EndTime=160000`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `PfeStochasticPeriod=10`, `PriceStochasticPeriod=10`.
- **To know before running it:** Uses the author's indicator DoubleStochasticsinput. ES, MNQ and MES print the intended-instrument warning at data load and continue trading.
- **Comparison with the author's class:** 1,073 identical trades on NQ, 59-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score -0.01 against -0.35 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the score of the searches: 0.15 against -0.21). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy6_A_EnhancedOptimized.cs`](../optimized-originals/Strategy6_A_EnhancedOptimized.cs), labeled `Strategy6_A_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 65-minute bars. ES and MES: 65-minute bars, and set `StopLossAmount=150`.
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 160000 → 153000, `FlattenAtWindowEnd` true → false, `PfeSmooth` 10 → 6, `PriceStochasticPeriod` 10 → 6, `StartTime` 143000 → 133000, `StopLossAmount` 500 → 750, bar period (minutes) 59 → 65.
- **Changed from the reference set-up, ES and MES:** `EndTime` 160000 → 153000, `FlattenAtWindowEnd` true → false, `PfeSmooth` 10 → 6, `PriceStochasticPeriod` 10 → 6, `StartTime` 143000 → 133000, `StopLossAmount` 500 → 150, bar period (minutes) 59 → 65.
- **On the micros** these settings are in account currency and are divided by ten: `StopLossAmount`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,068 | −$9 | −0.32 | −0.19 | 0.92 | $34,012 |
| Optimized (delivered) | NQ | 995 | $12 | 0.25 | 0.01 | 1.07 | $22,832 |
| Reference set-up | MNQ | 1,017 | −$2 | −0.55 | −0.51 | 0.86 | $4,614 |
| Optimized (delivered) | MNQ | 948 | $1 | 0.15 | −0.11 | 1.04 | $2,373 |
| Reference set-up | ES | 918 | −$6 | −0.31 | −0.36 | 0.91 | $18,182 |
| Optimized (delivered) | ES | 1,100 | −$7 | −0.37 | −0.24 | 0.90 | $23,250 |
| Reference set-up | MES | 583 | −$1 | −0.62 | −0.37 | 0.84 | $2,067 |
| Optimized (delivered) | MES | 711 | −$2 | −1.00 | −0.77 | 0.74 | $3,112 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history; most runs hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$9 → $12 (Sharpe −0.32 → 0.25, since 2024 −0.19 → 0.01); MNQ −$2 → $1 (Sharpe −0.55 → 0.15, since 2024 −0.51 → −0.11); ES −$6 → −$7 (Sharpe −0.31 → −0.37, since 2024 −0.36 → −0.24); MES −$1 → −$2 (Sharpe −0.62 → −1.00, since 2024 −0.37 → −0.77). **On ES, MES the delivered settings earn less a day than the reference set-up;** they were chosen because the risk-adjusted score over NQ, MNQ, ES and MES together (which counts 2024 to 2026 as heavily as the whole history) is higher. A larger size with the same daily risk would make up the difference only where the Sharpe ratio is higher and the market carries that size; the Sharpe ratio is lower over the whole history on ES, MES.
- **With the costs doubled** (net result a day at one contract): NQ $12 → −$1; MNQ $1 → −$1; ES −$7 → −$22; MES −$2 → −$4.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 689%; MNQ 1150%; ES no profit; MES no profit.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$410, 2020 $1,859, 2021 −$1,205, 2022 $25,611, 2023 −$857, 2024 $9,430, 2025 −$6,121, 2026 −$2,940; ES 2019 $776, 2020 $1,880, 2021 −$4,759, 2022 $132, 2023 −$8,695, 2024 $2,995, 2025 −$7,417, 2026 $262.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $161,406, $12 a day); two thirds up to 1 ($161,406, $12 a day); most net result a day at 2 contracts ($322,915, $16 a day); participation limit: not met even by one contract (0.5% of the entries and 44.2% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $16,433, $1 a day); two thirds up to 1 ($16,433, $1 a day); most net result a day at 1 contract ($16,433, $1 a day); participation limit: not met even by one contract (6.5% of the entries and 40.4% of those exits exceed it at one contract).
  - ES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 3 contracts (0.0% of the entries and 0.2% of those exits exceed it at one contract).
  - MES: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (0.3% of the entries and 1.7% of those exits exceed it at one contract).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores −0.01 against −0.35 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.15 and −0.21): on NQ 0.38 over the whole history and 0.16 for 2024-26 (reference set-up: −0.18 and −0.42), on ES −0.07 and 0.12 (−0.14 and −0.09), on MNQ 0.27 and 0.05 (−0.46 and −0.76), on MES −0.73 and −0.29 (−0.57 and −0.17). **Its final score is not above zero.** The score is the average of eight risk-adjusted figures (NQ, MNQ, ES and MES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $25,367 on NQ and −$14,825 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −1.06 on NQ and −1.45 on ES in the years that followed. The grid's own choice (candidate `s1`, not `s1b`), made with the whole history in view, scored 0.32 and −0.26 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from).

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `StopLossAmount` 750 (the largest value tested); `BarMinutes` 65 (the largest value tested).
- Candidate `s1` scored −0.02. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored −0.01. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored −0.17. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Walk-forward inside the grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.47 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.32, the reference set-up −0.46); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.06 (the grid's own choice, candidate `s1`, not `s1b`, on the same days 0.32, the reference set-up −0.46); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −1.07 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.26, the reference set-up −0.32); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.45 (the grid's own choice, candidate `s1`, not `s1b`, on the same days −0.26, the reference set-up −0.32). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 4.**

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.35) | −$9 (−0.32 / −0.19; $34,012; −0.30) | −$2 (−0.55 / −0.51; $4,614; −0.61) | −$6 (−0.31 / −0.36; $18,182; −0.11) | **−$1 (−0.62 / −0.37; $2,067; −0.37)** |
| `s1` (-0.02) | $9 (0.21 / 0.05; $20,135; 0.25) | $0.5 (0.11 / −0.03; $2,785; 0.15) | −$7 (−0.41 / −0.46; $14,973; −0.20) | **−$1 (−0.51 / −0.59; $1,637; −0.29)** |
| `s1b` (-0.01), delivered | $12 (0.25 / 0.01; $22,832; 0.27) | $1 (0.15 / −0.11; $2,373; 0.16) | −$7 (−0.37 / −0.24; $23,250; 0.03) | −$2 (−1.00 / −0.77; $3,112; −0.51) |
| `s1h` (-0.17) | $5 (0.12 / 0.02; $22,430; 0.23) | $0 (−0.00 / −0.08; $3,090; 0.10) | −$10 (−0.60 / −0.76; $22,022; −0.41) | −$2 (−0.85 / −0.95; $2,304; −0.60) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `PfePeriod` 14 → 8, `PfeStochasticPeriod` 10 → 14, bar period (minutes) 65 → 59 (on every market).
- Candidate `s1h`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `EndTime` 153000 → 160000, `FlattenAtWindowEnd` false → true, `PfePeriod` 14 → 8, `PfeStochasticPeriod` 10 → 14, bar period (minutes) 65 → 59 (on every market).
- **On MES the reference set-up is better than the delivered settings** in the net result and in both Sharpe ratios.


### `Strategy6`

*Version:* the author's release.

Strategy6 takes long and short market entries when double stochastics on Polarized Fractal Efficiency reaches an extreme and a second oscillator on price confirms the direction. An opposing entry can reverse the position, and the platform can flatten it at the session close.

- **Entry rule:** When data loads, construct PFE(Close, 14, 10), DoubleStochasticsinput(PFE, 10) and DoubleStochastics(Close, 10). At each eligible primary bar close, submit EnterLong when the current K of the PFE-based oscillator is at least DStop=90 and the current price K is rising from the previous bar. In a separate check, submit EnterShort when the PFE-based K is at most Dsbottom=10 and the price K is flat or falling. Both calls submit market orders. A qualifying level suffices without a fresh threshold crossing.
- **Exits:** An opposite managed entry reverses the position. The platform handles the session-close exit with IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30. No separate exit order, profit target, protective stop or trailing stop appears in the source.
- **Filters and limits:** Calculate=Calculate.OnBarClose. The callback returns for any nonprimary series or when CurrentBars[0] is below 1. The native defaults include BarsRequiredToTrade=20, EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. The class has no date, weekday, intraday entry window or P&L filter.
- **Size:** Both entries use Convert.ToInt32(DefaultQuantity) and an empty signal name. The strategy itself assigns no fixed quantity and contains no position-sizing formula.
- **Documented set-up:** The release specifies a PFE period of 14 and smoothing of 10, with Double Stochastics period 10 and plot K. A March 2021–March 2022 sheet lists NQ 36-range bars in both directions. The November 2022 Mudder Report lists Strategy 6 on NQ 31-minute and NG 51-minute bars. For December 1, 2021 through December 1, 2022 the master sheet lists MNQ 30-minute, NQ 31-minute and ES 29-minute bars, each with DStop=90, Dsbottom=10 and Period=14. The master sheet reports a 17:00 Eastern auto-close (16:00 Central) and a one-tick secondary series for fills. The author’s single-series testing instructions specify High tick-based fills. The linking post specifies CME US Index Futures ETH. The December 2022 Strategy 59 post describes a 35-minute NQ chart for its Strategy 6 component, and the April 2022–April 2023 sheet lists NKD 36-minute bars. The Q2 2025 incubator used NQ 33-minute bars with the same three settings, and the May–June 2026 Wave 3 guide kept 33 minutes and class defaults. In July 2026 the Wave 4 A deployment specified NQ 59-minute bars from 14:30 to 16:00 Central and B specified NQ 33-minute bars from 17:00 to 19:15 Central.
- **Needs:** The strategy instantiates NinjaTrader PFE and DoubleStochastics and the supplied DoubleStochasticsinput indicator. The supplied indicator computes its K plot from the PFE input using rolling minima and maxima and two three-period EMAs. The strategy has a single primary series and calculates at bar close. Its signal requires no tick series.
- **Limits:** Period=14 appears in the settings panel. The three indicator constructors use literal arguments, so changing Period has no effect on the signal. The release text describes strict thresholds and falling K for shorts. The source includes threshold equality on both sides and allows a flat price K on shorts. The A and B trading windows belong to separate Enhanced classes.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:2-5`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:61-77`, `content/strategy-descriptions/2021-01-14-automated-trading-strategy-6/index.md:85-89`, `strategies/strategy-6.md:22-26`, `strategies/strategy-6.md:31-39`, `strategies/strategy-6.md:74-75`, `strategies/strategy-6.md:82-89`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs:28-60`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs:61-95`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs:97-115`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Indicators/DoubleStochasticsinput.cs:48-68`, `downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Indicators/DoubleStochasticsinput.cs:72-102`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:1-2`, `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:22-24`, `content/the-mudder-report/2022-12-12-the-mudder-report-20-120422-121022/index.md:136-139`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:1-2`, `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:15-15`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:1-4`, `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:18-18`, `content/strategy-descriptions/2022-12-16-automated-trading-strategy-59/index.md:117-123`, `downloads/gsheet/q2-2025-incubator__16qevUj5QwEMpkOSgrFfztHydvg_d9tZPjoDz8PneK08/sheets/01-q2-2025-incubator.csv:1-2`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-11`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:260-260`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:284-288`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:15-15`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:44-44`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_A_Enhanced.cs:19-20`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy6_B_Enhanced.cs:18-19`, `content/the-mudder-report/2022-11-14-the-mudder-report-20-110622-111122/index.md:28-31`, `content/the-mudder-report/2021-11-14-the-mudder-report-weekly-update-1172021/index.md:73-73`.

**Files.** [`Strategy6.cs`](../../downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Strategies/Strategy6.cs), [`DoubleStochasticsinput.cs`](../../downloads/gdrive/copy-of-strategy-6-nt8__1-ZOxwomkGavBCZdLjWSbLkE_W4zJlm47/src/Indicators/DoubleStochasticsinput.cs). Calls the author's indicator `DoubleStochasticsinput`.

**The author's published back-tests and sheets.**

29 rows of the author's own result sheets and posts name this class (18 optimization, 7 backtest, 4 forward test), in 9 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| backtest | NKD | 36 minute | 2022-04-01 to 2023-04-01 | $16,700 | 1.32 | -$8,225 | 255 | `downloads/gdrive/ats-april-1-2022-april-1-2023-backtest__1E7PkW78hijgT2RQt1UrcZn-q9_YQGavX/ATS - April 1, 2022 - April 1, 2023_ Backtest.txt:18`; the same result in `downloads/gsheet/23__1R9BGYZ0ViObLU2tt7JF4GvYA4PROiiBuAeX_yZntwhw/23).xlsx`, sheet "Sheet30", row 19 |
| backtest | NQ | 31 minute | 2021-12-01 to 2022-12-01 | $252,865 | 1.45 | -$24,660 | 654 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:23` |
| backtest | ES | 29 minute | 2021-12-01 to 2022-12-01 | $120,838 | 1.33 | -$18,700 | 710 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:24` |
| backtest | MNQ | 30 minute | 2021-12-01 to 2022-12-01 | $21,769 | 1.48 | -$2,546 | 520 | `downloads/gdrive/atsmasterstrategylist-equityfutures__1AzK24xztu6UxPp5pUHVZ-nHq4B7rG8AY/ATSMasterStrategyList_EquityFutures.txt:22` |
| backtest | NQ | 36 range | 2021-03-01 to 2022-03-01 | $109,190 | 1.05 | -$40,435 | 10,295 | `downloads/gdrive/2022-ats-strategyperformance__1wB0zh4pdHBs8QQBzDOwUUgxNMqJF3VxV/2022_ATS StrategyPerformance.txt:15` |
| optimization | NQ | 31 Minute | 2021-09-01 to 2022-09-02 | $253,505 | 1.47 | -$24,660 | 669 | `downloads/gsheet/strategy-54-master-strategy-list__18XNrMXwHIs7EFbklpJkXyRRbJscK5LvR57jCw0PcQ70/Strategy 54 - Master Strategy List.xlsx`, sheet "Sheet1", row 28 |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first (6 of 24).

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Range 36 | 2026-08-13 to 2026-11-13 | 9,039 | -$167,075 | -4.97 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): MNQ 30-minute bars; `DStop=90`, `Dsbottom=10`, `Period=14`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `PfeStochPeriod=10`, `PriceStochPeriod=10`.
- **To know before running it:** Documented on MNQ. Uses the author's indicator DoubleStochasticsinput. Needs tick data: reproducing the author’s one-tick fills requires tick history. The study uses High one-minute fills, and the single-series signal evaluates at bar close.
- **Comparison with the author's class:** 5,617 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** identical to the author's class at the reference set-up; the search is running.
