# Strategy 89: the author's open-source classes

Written 2026-12-02 11:04 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-89.md`](../../strategies/strategy-89.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 89 | GC | Core | live | 114 | 3,732 | 61.5 | 0.97 | -$30,770 | -$270 | -$80,280 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 230). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy89`

*Version:* the author's release.

Strategy89 fades primary bars that lie wholly above or below a 21-period EMA calculated on an added 100-tick series. It submits entries at limit prices offset from the current bid or ask and enables the platform session-close exit.

- **Entry rule:** With Calculate=Calculate.OnEachTick, the entry block runs only when BarsInProgress equals 0. When Close[0] and Low[0] are both strictly above emaTrend[0], it calls EnterShortLimit at GetCurrentBid() minus two ticks with signal ShortEntry. Otherwise, when Close[0] and High[0] are both strictly below emaTrend[0], it calls EnterLongLimit at GetCurrentAsk() plus two ticks with signal LongEntry. Equality at the EMA does not qualify. The block can submit an opposite entry while holding a position.
- **Exits:** After the warm-up check, every series update calculates the stop distance as current primary ATR(14) times atrMultiplier=1.0 and the target distance as twice that amount. While long, it calls ExitShortLimit at the average entry price plus the target distance and ExitShortStopMarket at the average price minus the stop distance, both linked to ShortEntry. While short, it calls ExitLongLimit at the average price minus the target distance and ExitLongStopMarket at the average price plus the stop distance, both linked to LongEntry. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the native session-close exit.
- **Filters and limits:** Updates return while the zero-based primary bar index is below 20 or the added 100-tick bar index is below emaPeriod=21. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Both directions are enabled with no clock, weekday or flat-position check.
- **Size:** Each entry and exit passes the literal 0 as its quantity argument. The published December NQ trade list records Qty=1 for every row. There is no quantity setting or size adjustment in the class.
- **Documented set-up:** The December 2024 release specifies NQ futures on 1,000-tick primary bars, EMA(21), ATR(14), two-tick entry offsets, a one-ATR stop, a two-ATR target and a session-close exit. It describes the EMA as a five-minute trend filter. The source binds the EMA to the 100-tick series. The release gives no clock window. The May–June 2026 Wave 3 guide lists Strategy 89 on GC and HG, one contract each on 1,000-tick bars. The guide names the strategy number and specifies a startup behavior for its child strategies that the original source never assigns. The July 2026 GC deployment used 1,000-tick bars from 17:00 to 21:45 US Central. Strategy89_Enhanced adds that window to the original logic.
- **Needs:** The class adds a same-instrument tick series with tickChartInterval=100 at index 1, then a five-minute series at index 2. It uses the built-in EMA on BarsArray[1] and ATR on BarsArray[0]. The five-minute series generates updates, and the code does not read its prices for either indicator. Reproducing the tick series requires tick history. The entry prices use GetCurrentBid() and GetCurrentAsk().
- **Limits:** Each explicit exit method and its entry signal name refer to the side opposite the held position. The stated ATR stop and target therefore should not be assumed to protect the held side. Native session-close handling and opposite-side entries remain in the source. The December trade list labels exits only as Close position or LongEntry.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-89.md:18-35`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:102-120`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:124-150`, `downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Strategies/Strategy89.cs:14-46`, `downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Strategies/Strategy89.cs:50-86`, `downloads/gdrive/strategy89-1000tick__1C-URDGKtl2vYnsxBR0FihFfnpaw01Xh1/Strategy89_1000tick.csv:1-85`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:9-13`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:236-242`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-5`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:43-43`, `strategies/strategy-89.md:74-80`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:227-227`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:17-27`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:41-42`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:53-58`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:592-593`.

**Files.** [`Strategy89.cs`](../../downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Strategies/Strategy89.cs), [`@ATR.cs`](../../downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Indicators/@ATR.cs), [`@EMA.cs`](../../downloads/gdrive/strategy89__1wE8-1Phz_hTlCsUxb8f2u-gmrLn7jpf0/src/Indicators/@EMA.cs).

**The author's published back-tests and sheets.**

3 rows of the author's own result sheets and posts name this class (3 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | NQ | 1000 Tick | 2024-12-05 to 2024-12-06 | $10,095 |  |  | 84 | `downloads/gdrive/strategy89-1000tick__1C-URDGKtl2vYnsxBR0FihFfnpaw01Xh1/Strategy89_1000tick.csv` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| NQ | Tick 1000 | 2026-08-13 to 2026-11-13 | 515 | -$19,905 | -0.79 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars (documented on Tick bars); no settings.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `AtrPeriod=14`, `TargetToStopRatio=2`, `EntryOffsetTicks=2`, `MinPrimaryBarIndex=20`.
- **To know before running it:** Documented on Tick bars. Needs tick data: the added 100-tick series feeds the EMA and the strategy evaluates primary prices and bid/ask on each tick. The long-position branch calls short exits linked to ShortEntry and the short-position branch calls long exits linked to LongEntry.
- **Comparison with the author's class:** 15 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** none of the candidates of the final comparison beat the author's reference set-up (score 0.10; best candidate `s2` 0.05); the delivered class has the author's documented settings as its defaults. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026.
- **All trades fall on 2025-11-26 or later:** the delivered version makes 15 on NQ and 4 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy89Optimized.cs`](../optimized-originals/Strategy89Optimized.cs), labeled `Strategy89Optimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, the same settings.
- **Variant: bar close.** The author's class acts inside the bar (`Calculate.OnEachTick`); a back-test on bars evaluates it once per bar close, and the tick history starts in late November 2025, so nothing before that can be tested tick by tick. This class therefore evaluates the same rules once per bar close (`Calculate.OnBarClose`), the mode every figure of this section was measured in. The each-tick variant is [`Strategy89OptimizedEachTick.cs`](../optimized-originals/Strategy89OptimizedEachTick.cs), its settings searched with a simulator on the tick history (and compared with NinjaTrader's Playback).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES, in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (15 trades), ES (4 trades).

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up (delivered) | NQ | 15 | −$1 | −0.06 | −0.10 | 0.89 | $9,405 |
| Reference set-up (delivered) | MNQ | 2 | −$1 | −0.47 | −0.76 | 0.00 | $1,783 |
| Reference set-up (delivered) | ES | 4 | $2 | 0.37 | 0.60 | 3.64 | $1,280 |
| Reference set-up (delivered) | MES | 4 | $0.3 | 0.44 | 0.58 | 3.38 | $136 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ −$1 → −$1; MNQ −$1 → −$1; ES $2 → $2; MES $0.3 → $0.2.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ no profit; MNQ no profit; ES 68%; MES 70%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 −$5,180, 2026 $3,418; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $507, 2026 $2,872.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: the one-contract result is not positive, so there is no size to keep; participation limit: not met even by one contract (93.3% of the entries and 53.3% of those exits exceed it at one contract).
  - MNQ: the one-contract result is not positive, so there is no size to keep; participation limit: up to 1 contract (0.0% of the entries and 0.0% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 32 contracts (capital about $455,520, $47 a day); two thirds up to 150 or more (the largest size searched) ($2,105,903, $182 a day); the net result a day still grows at 150 contracts, the largest size searched ($2,105,903, $182 a day); participation limit: not met even by one contract (100.0% of the entries and 0.0% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 21 contracts (capital about $37,974, $5 a day); two thirds up to 150 or more (the largest size searched) ($269,939, $25 a day); the net result a day still grows at 150 contracts, the largest size searched ($269,939, $25 a day); participation limit: not met even by one contract (100.0% of the entries and 25.0% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-11-26 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1: 14.3% late); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 0.0% late there; 12% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 40 ($33 a day, Sharpe 0.43), two thirds up to 40 ($33 a day, Sharpe 0.43).

**Delivered: the reference set-up. No candidate taken to the final comparison beat it.** The best one (`s2`) scores 0.05 against 0.10 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.03 and 0.22): on NQ 0.38 over the whole history and 0.63 for 2024-26 (reference set-up: −0.05 and −0.09), on ES −0.34 and −0.56 (0.39 and 0.64), on MNQ 0.00 and 0.00 (−0.45 and −0.74), on MES 0.12 and 0.16 (0.47 and 0.61).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EntryOffsetTicks` 10 (the largest value tested).
- Candidate `s1` scored −0.17. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.13. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` scored 0.05. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- **All trades lie in the last twelve months** (ticks), and 135 of 249 half/half splits rank the search's winner below the median: weak evidence for any setting, the author's stand.
- The author ran it on 1,000-tick bars; the study's minute bars are a stand-in. Limit entries at or through the quote are priced as limit orders in the search and as orders at the market in the final comparison.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (0.10), delivered | −$1 (−0.06 / −0.10; $9,405; −0.07) | −$1 (−0.47 / −0.76; $1,783; −0.60) | $2 (0.37 / 0.60; $1,280; 0.51) | $0.3 (0.44 / 0.58; $136; 0.54) |
| `s1` (-0.17) | **$3 (0.09 / 0.15; $15,935; 0.11)** | no trade | −$3 (−0.21 / −0.35; $9,988; −0.34) | −$0.5 (−0.39 / −0.51; $691; −0.44) |
| `s1b` (-0.13) | −$4 (−0.07 / −0.11; $37,645; 0.03) | **−$1 (−0.36 / −0.58; $1,261; −0.47)** | −$2 (−0.15 / −0.25; $13,035; −0.21) | $0.3 (0.14 / 0.18; $1,302; 0.14) |
| `s2` (0.05) | **$11 (0.39 / 0.64; $11,715; 0.50)** | no trade | −$4 (−0.34 / −0.56; $15,163; −0.45) | $0.2 (0.19 / 0.25; $453; 0.14) |

- Candidate `s1`, what differs from the delivered settings: NQ and MNQ: `EntryOffsetTicks` 2 → 10, bar period (minutes) 30 → 22; ES and MES: bar period (minutes) 30 → 22.
- Candidate `s1b`, what differs from the delivered settings: NQ and MNQ: `EntryOffsetTicks` 2 → 3, bar period (minutes) 30 → 18; ES and MES: `EntryOffsetTicks` 2 → 1, bar period (minutes) 30 → 18.
- Candidate `s2`, what differs from the delivered settings: NQ and MNQ: `EntryOffsetTicks` 2 → 10, bar period (minutes) 30 → 23; ES and MES: bar period (minutes) 30 → 23.

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 132 sets per market.

First-grid choice: EntryOffsetTicks=10, BarMinutes=22 (NQ); EntryOffsetTicks=2.000000002, BarMinutes=22.0 (ES).
Bars: [18, 20, 22, 24, 26, 28, 30, 34, 38, 42, 46, 50] -> [20, 21, 22, 23, 24] (refined: half-gaps (neighbours and midpoints)).

- EntryOffsetTicks: NQ [10], ES [2] (kept: the two markets' lists came out of different length)

Sets per market per bar period: 1; per market: 5.

</details>

- **Independent review** ([b16](../optimized-originals/reviews/b16.md), 2026-12-01 05:45; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 2, 8; corrected or answered since: 2, 8. The reviewer on the weight of the evidence (figures as they were on that day): The grid paired 132 NQ settings with 36 distinct ES settings, 13 of which never traded. The reference produced just 15/2/4/4 trades on NQ/MNQ/ES/MES. Doubled costs leave −$1.14/day NQ and +$1.60 ES. The source’s ATR exits address the opposite position. No reference trade demonstrates that protection. The separate 612-setting tick search found no setting profitable on both minis.
- **Independent review** ([b20](../optimized-originals/reviews/b20.md), 2026-12-01 08:50; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 1, 8, 9, 10, 11; corrected or answered since: 1, 8, 9, 10, 11. The reviewer on the weight of the evidence (figures as they were on that day): Thirty of 132 paired settings qualified. ES had 36 distinct settings and 13 never traded. The best eligible neighborhood scored only 0.047. Four ES reference trades support its $1.60/day at doubled costs. NQ falls to −$1.14. The crossed ATR exit calls provide no demonstrated protection. In the separate 612-set tick study, no set earned money on both minis, and the delivered variant lost $411/$400 per session.

**Each-tick variant.** [`Strategy89OptimizedEachTick.cs`](../optimized-originals/Strategy89OptimizedEachTick.cs): the author's calculation mode, one contract, studied on the tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the next quote plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 42-minute bars on NQ and MNQ, 42 on ES and MES; `MaxEntriesPerBar` 2.
- **NQ:** 4,223 trades, −$411 a day, Sharpe −0.91, largest drawdown $149,060; the author's settings each tick: without a limit on entries 48,806 trades, −$8,687 a day, Sharpe −15.04, largest drawdown $2,180,435; with one entry a bar 48,651 trades, −$8,484 a day, Sharpe −14.97, largest drawdown $2,129,410.
- **ES:** 4,105 trades, −$400 a day, Sharpe −2.03, largest drawdown $135,330; the author's settings each tick: without a limit on entries 97,315 trades, −$27,676 a day, Sharpe −44.28, largest drawdown $6,725,288; with one entry a bar 97,308 trades, −$27,673 a day, Sharpe −44.26, largest drawdown $6,724,640.
- **MNQ** (its own ticks, the settings of NQ, $0.85 a side; not part of any choice): 4,217 trades, −$84 a day, Sharpe −1.80, largest drawdown $35,138.
- **MES** (its own ticks, the settings of ES, $0.85 a side; not part of any choice): 4,121 trades, −$65 a day, Sharpe −3.68, largest drawdown $17,157.
- **Sizes in the cost model** (contracts at which two thirds of one contract's Sharpe ratio are left; in brackets the largest size inside the participation limit, orders at once): NQ –, MNQ –, ES –, MES –.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is −1.47 over the whole period, −2.23 in the first half and −0.93 in the second (split 2026-06-01); the author's settings score −29.66 without a limit on entries and −29.61 with one entry a bar. The same choice made on the first half alone scored −0.85 there and −2.07 in the second half, so the choice does not carry over by itself.
- **Doubled costs:** score −1.81; NQ −$500 a day, ES −$497 a day.
- **Search:** 612 sets a market; 0.0% of them score above zero.
- **Port check:** 13 of 13 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 13 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-23, at the delivered settings (the file's own defaults): 71 of the 76 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds (76 within a minute); the simulation makes 76; 67 of them leave within 3 seconds of it; gross result −$14,580 in Playback and −$15,515 simulated (of the matched ones −$16,460 and −$17,465). **An earlier session:** NQ, 2026-10-19 to 2026-10-30, at the delivered settings: 148 of the 164 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds (161 within a minute); the simulation makes 164; 136 of them leave within 3 seconds of it; gross result −$24,905 in Playback and −$26,700 simulated. A matched entry time is not a matched price: the gross results show the difference.
- **No tested set earns money on both markets: the delivered settings lose less than the author's, and that is all.**
- Entry offset 0 ticks on both markets. The half-period rule was fixed before the second search, after a search over the whole period; the choice on the first half alone is 50 minutes with one entry a bar.


### `Strategy89_Enhanced`

*Version:* "Enhanced" build of the author's 2026 forward-test package (v4).

The strategy fades a primary bar whose close and full range lie on one side of the EMA calculated from the added 100-tick series. It places limit entries relative to the current bid or ask and can flatten a held position outside its Central-time window.

- **Entry rule:** With Calculate=Calculate.OnEachTick, the entry block runs only on a primary update (BarsInProgress == 0) in the permitted window. If Close[0] > emaTrend[0] and Low[0] > emaTrend[0], it submits EnterShortLimit at the current bid minus two ticks, unless Direction is Long. Otherwise, if Close[0] < emaTrend[0] and High[0] < emaTrend[0], it submits EnterLongLimit at the current ask plus two ticks, unless Direction is Short. Equality gives no signal. The code does not require a cross or a flat position.
- **Exits:** After the warm-up check, an exit block runs on every series update. It recalculates the stop distance as the current primary ATR times 1.0 and the target as ATR times (1.0 × 2). When long it calls ExitShortLimit above the average entry price and ExitShortStopMarket below, both linked to ShortEntry. When short it calls ExitLongLimit below the average and ExitLongStopMarket above, both linked to LongEntry. Each passes quantity 0. Outside the window a primary update requests ExitLong() or ExitShort() for the held side when FlattenAtWindowEnd=true. Native session handling uses IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30.
- **Filters and limits:** The guard requires CurrentBars[0] >= 20 and CurrentBars[1] >= 21. The built-in time gate defaults to EnableTimeFilter=true, StartTime=170000 and EndTime=214500. It includes the start, excludes the end and wraps over midnight when start exceeds end. Disabling the gate admits all times and bypasses window flattening. Direction=TradeDir.Both permits either order side. EntriesPerDirection=1 and EntryHandling=EntryHandling.AllEntries. Applying the class to a market other than GC prints a warning and processing continues.
- **Size:** Quantity=1 is passed directly to both managed limit entry calls. The exit calls keyed to an entry signal have a separate literal quantity of zero. The strategy contains no position-sizing calculation.
- **Documented set-up:** The original December 2024 NQ trade export uses 1,000-tick bars. The Wave 3 guide also lists 1,000-tick GC and HG variants. The July 2026 Q3/Q4 roster specifies GC, 1,000-tick primary bars, long and short, and 17:00–21:45 US Central. The Enhanced header gives the equivalent 18:00–22:45 Eastern times. This build enables the time filter and window flatten, allows both sides, and submits one contract per entry.
- **Needs:** NinjaTrader EMA with period 21 on BarsArray[1], the added 100-tick series, and ATR with period 14 on BarsArray[0], the primary bars. A five-minute secondary series is added after the tick series. It can trigger the common exit block, although no indicator uses its bars. Both series follow the primary instrument. The added tick series requires historical ticks for backtesting. The entry calls read GetCurrentBid() and GetCurrentAsk() to price their limits. It calls no custom indicator.
- **Limits:** The release article assigns the trend EMA to the five-minute chart. The Enhanced source binds it to the first added series, which is 100 ticks. The methods and entry names in the ATR exit block address the opposite side of the held position. The source does not say which of these orders the platform accepted. The author also describes different results across data feeds for the original scalper.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:1-5`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:24-31`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:85-92`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:102-126`, `content/strategy-descriptions/2024-12-07-scalping-strategies-501-strategy/index.md:128-146`, `strategies/strategy-89.md:26-36`, `downloads/gdrive/strategy89-1000tick__1C-URDGKtl2vYnsxBR0FihFfnpaw01Xh1/Strategy89_1000tick.csv:1-2`, `downloads/gdrive/w3-experiment-guide-4__1fIE8HIzzrtz8zPZiX9ZewtI_fxcVRGpK/W3_Experiment_Guide-4.txt:240-246`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:1-5`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:22-29`, `content/ats-research/2026-07-16-wave-4-prep-automated-portfolio-managers/index.md:53-55`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:1-5`, `content/strategy-descriptions/2026-07-25-wave-4-week-1-results-q3q4-forward/index.md:22-26`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:1-3`, `downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:43`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:13-23`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:27-35`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:39-71`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:75-91`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:93-123`, `downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs:126-149`, `content/strategy-descriptions/2026-08-16-wave-4-4-weeks-in-the-intermittent/index.md:95-99`, `strategies/strategy-89.md:74-80`, `forwardtest/book.csv:230`.

**Files.** [`Strategy89_Enhanced.cs`](../../downloads/gdrive/w4-forwardtest-package-v4__1xEEZlXv4v8Uo2ByDiTWwRq9euSUsaUg6/src/Strategy89_Enhanced.cs).

**The author's published back-tests and sheets.**

2 rows of the author's own result sheets and posts name this class (2 forward test), in 2 documents. They are the author's back-tests, optimizer rows and earlier simulated forward tests, read from the archived files by a parser; open the cited line before relying on a figure.

| Kind | Market | Bars | Test window | Net | Profit factor | Largest drawdown | Trades | Source |
|---|---|---|---|---:|---:|---:|---:|---|
| forward test | GC | 1000 tick | 2026-07-19 to 2026-07-24 | -$4,320 | 0.62 | $7,470 | 26 | `downloads/gdrive/live-strategy-book__1-1uo4y0HDTX8eQY9GMmZYqAxMwWjqxeK/Live Strategy Book.html:174` |

Shown: for each document, market and bar series the row with the highest net result; back-tests first, then optimizer rows, then forward-test sheets, the latest test window first.

**Back-test here at the code defaults.**

| Market | Bars | Period | Trades | Net after costs | Sharpe | Note |
|---|---|---|---:|---:|---:|---|
| GC | Tick 1000 | 2026-08-13 to 2026-11-13 | 28 | $8,690 | 1.45 |  |

The class as downloaded, at its code defaults, on the market and bars the author documents, in NinjaTrader's Strategy Analyzer on the test machine, one contract as the base size (a class that sizes itself trades the sizes its code computes; report of 2026-11-17, kept outside this repository). Net subtracts $5.00 of commission and fees and one tick of slippage for each contract and round turn; Sharpe is annualized from daily results.

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): GC 30-minute bars (documented on Tick bars); `EnableTimeFilter=true`, `StartTime=170000`, `EndTime=214500`, `FlattenAtWindowEnd=true`, `Quantity=1`, `Direction=Both`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `AtrPeriod=14`, `TargetToStopRatio=2`, `EntryOffsetTicks=2`, `PrimaryWarmupBars=20`.
- **To know before running it:** Documented on Tick bars. The author's recipe is for GC; the study carries it to NQ and ES as the reference there (same bars; distances that depend on the price level are converted). Needs tick data: the EMA and secondary warm-up require 100-tick bars and the strategy processes intrabar updates with Calculate.OnEachTick. The 2019–November 2026 study has tick history only from late November 2025. Crossed exit calls: a long position invokes ExitShort methods linked to ShortEntry and a short position invokes ExitLong methods linked to LongEntry. All four calls pass zero quantity. The grid holds both ATR exit settings at their defaults. Study set-up differs from the comparison set-up: the comparison uses the fixed two-tick GC source literal. The study translates the entry offset to one ES/MES tick and four NQ/MNQ ticks.
- **Comparison with the author's class:** 3 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (Standard fills too, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s1b`): score 0.54 against -0.27 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.72 against -0.55). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **All trades fall on 2025-11-26 or later:** the delivered version makes 20 on NQ and 7 on ES in the whole run, none before (the class needs a series built from ticks, whose history starts in late November 2025 here, or its own list of events starts then). Every year before is idle in the figures, the whole-history and the since-2024 figure are those of these months, spread over all days, and a test by years cannot be made: little evidence for any setting.
- **Delivered class:** [`Strategy89_EnhancedOptimized.cs`](../optimized-originals/Strategy89_EnhancedOptimized.cs), labeled `Strategy89_EnhancedOptimized`; its defaults are the settings for NQ and MNQ on 27-minute bars. ES and MES: 27-minute bars, and set `EntryOffsetTicks=1`.
- **Variant: bar close.** The author's class acts inside the bar (`Calculate.OnEachTick`); a back-test on bars evaluates it once per bar close, and the tick history starts in late November 2025, so nothing before that can be tested tick by tick. This class therefore evaluates the same rules once per bar close (`Calculate.OnBarClose`), the mode every figure of this section was measured in. The each-tick variant is [`Strategy89_EnhancedOptimizedEachTick.cs`](../optimized-originals/Strategy89_EnhancedOptimizedEachTick.cs), its settings searched with a simulator on the tick history (and compared with NinjaTrader's Playback).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `EntryOffsetTicks` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (20 trades), ES (7 trades).
- **Reference set-up of the study:** the author's published set-up, expressed through settings that this copy exposes (`EntryOffsetTicks=1`; clock times in US Central). The author's class as downloaded cannot be set to it; the comparison of trade lists was made at the class's own defaults.
- **Changed from the reference set-up, NQ and MNQ:** `EndTime` 214500 → 34500, `StartTime` 170000 → 180000, bar period (minutes) 30 → 27.
- **Changed from the reference set-up, ES and MES:** `EndTime` 214500 → 34500, `StartTime` 170000 → 180000, bar period (minutes) 30 → 27.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 3 | −$0.1 | −0.50 | −0.83 | 0.00 | $300 |
| Optimized (delivered) | NQ | 20 | $5 | 0.68 | 1.13 | 4.09 | $1,930 |
| Reference set-up | MNQ | 0: ran without a single trade | $0 | 0.00 | 0.00 | n/a | $0 |
| Optimized (delivered) | MNQ | 0: ran without a single trade | $0 | 0.00 | 0.00 | n/a | $0 |
| Reference set-up | ES | 1 | −$0.03 | −0.35 | −0.58 | 0.00 | $55 |
| Optimized (delivered) | ES | 7 | $0.4 | 0.33 | 0.55 | 2.34 | $610 |
| Reference set-up | MES | 0: ran without a single trade | $0 | 0.00 | 0.00 | n/a | $0 |
| Optimized (delivered) | MES | 2 | $0.1 | 0.60 | 0.79 | n/a | $0 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

**Fills: NinjaTrader's Standard resolution** in every run of this class, the comparison with the author's class included: the class adds a data series, and NinjaTrader refuses the one-minute resolution for such a class. A market order fills at the open of the next bar of the chart's period, and stops and targets are judged inside that bar by NinjaTrader's standard rule.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$0.1 → $5 (Sharpe −0.50 → 0.68, since 2024 −0.83 → 1.13); ES −$0.03 → $0.4 (Sharpe −0.35 → 0.33, since 2024 −0.58 → 0.55).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $5 → $4; ES $0.4 → $0.3; MES $0.1 → $0.1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 25%; ES 55%; MES 65%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $3,728, 2026 $5,595; ES 2019 $0, 2020 $0, 2021 $0, 2022 $0, 2023 $0, 2024 $0, 2025 $980, 2026 −$165.
- **Neighbouring bar lengths** (score of one market at that many minutes, the delivered length in bold, same settings, one contract): NQ 25: 0.62, 26: 1.01, **27: 0.88**, 28: 0.78, 29: 0.94 (mean 0.85; the five side by side 1.18, mean correlation of their daily results 0.32; 9% of their entries and 28% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts); ES 25: 0.33, 26: 0.26, **27: 0.55**, 28: −0.39, 29: 0.47 (mean 0.24; the five side by side 0.25, mean correlation of their daily results 0.23; 0% of their entries and 26% of their exits (each time and side once a chart) fall on the same time and side as one on another of the five charts). The mean says more about what to expect than the delivered length alone. The combination of the five measures how much the result depends on the bar length; market impact of orders that fall together is not in its score, which charges each chart as if it traded alone.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 4 contracts (capital about $83,478, $16 a day); two thirds up to 18 ($364,922, $53 a day); most net result a day at 45 contracts ($901,718, $76 a day); participation limit: not met even by one contract (100.0% of the entries and 100.0% of those exits exceed it at one contract).
  - MNQ: not available
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $7,643, $1 a day); two thirds up to 10 ($37,426, $3 a day); most net result a day at 24 contracts ($88,851, $4 a day); participation limit: not met even by one contract (85.7% of the entries and 71.4% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 124 contracts (capital about $45,057, $8 a day); two thirds up to 150 or more (the largest size searched) ($52,961, $9 a day); the net result a day still grows at 150 contracts, the largest size searched ($52,961, $9 a day); participation limit: not met even by one contract (100.0% of the entries and 50.0% of those exits exceed it at one contract).
  - **These capital figures are far too small:** they spread the risk of the months since 2025-11-26 over all sessions since 2019 (MES: 2021-12). On the days on which the class can trade at all the daily standard deviation is larger, and so is the capital a size needs: about 2.8 times on NQ and ES (the square root of 2,035 sessions over about 253).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: not even one contract (1: 11.1% late); ES: at least nine tenths of the executed exits on time up to 4 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 0.0% late there; 86% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 4 ($1 a day, Sharpe 0.22), two thirds up to 4 ($1 a day, Sharpe 0.22).

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.54 against −0.27 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.72 and −0.55): on NQ 0.66 over the whole history and 1.10 for 2024-26 (reference set-up: −0.48 and −0.79), on ES 0.42 and 0.69 (−0.35 and −0.58), on MNQ 0.00 and 0.00 (0.00 and 0.00), on MES 0.63 and 0.82 (0.00 and 0.00). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.54. In 54% of the 201 half/half splits (of 252) in which the rule could choose of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half). **All of its trades fall on 2025-11-26 or later** (the class needs a series built from ticks, whose history starts in late November 2025 here, or its event list starts then). The search counted the sessions from the first trade of any setting on: some twelve months at most, in which the settings were chosen and are shown; a test by years cannot be made, and the half/half splits cut those months in two. That is little evidence for any setting. No set of the grid makes 20 trades in those months on both markets; the choice was made among the sets with at least 5 a year.

How the choice was made and tested:

- Of candidate `s1b`'s settings, these are on the edge of the first grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so that grid did not find where a further step stops helping (the second grid below tests further values of the first grid's own choice): `BarMinutes` 27 (the smallest value tested).
- Candidate `s1` scored 0.40. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before its runs is under "Second grid" below).
- Candidate `s1b` (delivered) scored 0.54. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1a` scored 0.14. It was the first study's choice before that study was made again on 2026-12-01 (it counts the sessions from the first trade of any setting on since then; before, it counted the eight years in which the class cannot trade); its runs had been made, so it stays in the comparison.
- The delivered settings make no trade in the whole run on MNQ.
- Documented on GC with 1,000-tick bars and an offset of two ticks; the study's minute bars on NQ and ES are a stand-in, and the reference uses offsets of four ticks on NQ and one on ES. The search priced its limit entries as resting orders although they are sent at or through the quote; charged as market orders the delivered set's neighbourhood falls from 1.02 to 0.96 and the first one's from 1.12 to 1.05, the order is the same (independent review b18).

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.27) | −$0.1 (−0.50 / −0.83; $300; −0.63) | no trade | −$0.03 (−0.35 / −0.58; $55; −0.47) | no trade |
| `s1` (0.40) | $1 (0.22 / 0.36; $1,710; 0.26) | no trade | **$1 (0.56 / 0.92; $368; 0.73)** | $0.04 (0.56 / 0.74; $0; 0.62) |
| `s1a` (0.14) | −$0.1 (−0.02 / −0.04; $3,530; 0.05) | −$1 (−0.36 / −0.58; $1,261; −0.47) | $0.5 (0.23 / 0.38; $753; 0.38) | $0.04 (0.56 / 0.74; $0; 0.62) |
| `s1b` (0.54), delivered | $5 (0.68 / 1.13; $1,930; 0.88) | no trade | $0.4 (0.33 / 0.55; $610; 0.55) | $0.1 (0.60 / 0.79; $0; 0.72) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `EndTime` 34500 → 4500, `StartTime` 180000 → 170000 (on every market).
- Candidate `s1a`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): `EndTime` 34500 → 4500, `StartTime` 180000 → 40000 (on every market).

**Second grid.** The note written before its runs (a correction made later is marked as one; on that day the study still counted every year since 2019, and the first grid's choice it starts from has changed since):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1920 sets per market.

First-grid choice: EndTime=4500, FlattenAtWindowEnd=True, StartTime=170000, BarMinutes=27 (NQ); EndTime=4500, FlattenAtWindowEnd=True, StartTime=170000, BarMinutes=27 (ES).
Bars: [27, 30, 36, 40, 45] -> [13, 20, 27, 30] (lower edge, beyond it).

- EndTime: NQ [4500], ES [4500] (lower edge, beyond it, by the list's step)
- StartTime: NQ [160000, 170000, 180000], ES [160000, 170000, 180000] (clock time, the list's step)

Sets per market per bar period: 3; per market: 12.

</details>

- **Independent review** ([b18](../optimized-originals/reviews/b18.md), 2026-12-01 08:10; another model recomputed the choice and the figures from the raw run records): findings that concern this class: 8, 9, 11; corrected or answered since: 8, 9, 11. The reviewer on the weight of the evidence (figures as they were on that day): Only 197/1,920 bar settings qualified. Of the legal clock settings, 1,134 made no trades on at least one mini. The two minis produced 317 distinct paired daily outcomes. Ranking the same 201 training winners against settings active on both minis changes overfitting from 53.7% to 66.9%. The delivered neighborhood averaged 1.022. The final had 20/0/7/2 trades across NQ/MNQ/ES/MES. Doubled costs left $4.22 and $0.30 per mini session. In the separate 1,500-set tick search only 70 sets scored above zero. The delivered tick replay earned $157.15/day NQ and lost $44.42/day ES. Five NQ days supplied 125% of net.

**Each-tick variant.** [`Strategy89_EnhancedOptimizedEachTick.cs`](../optimized-originals/Strategy89_EnhancedOptimizedEachTick.cs): the author's calculation mode, one contract, studied on the tick history (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; market and stop orders fill at the next quote plus one adverse tick, $2.50 a side). About twelve months of one market regime: the evidence is weak by its length alone, whatever the figures say.

- **Settings:** chosen by the rule written before the search (the smaller of the two half-period scores, averaged over the neighbouring settings; the holding rule); 60-minute bars on NQ and MNQ, 60 on ES and MES; `MaxEntriesPerBar` 1; on ES and MES set `EntryOffsetTicks=1`.
- **NQ:** 354 trades, $157 a day, Sharpe 0.95, largest drawdown $21,340; the author's settings each tick: without a limit on entries 3,540 trades, −$916 a day, Sharpe −5.59, largest drawdown $230,585; with one entry a bar 3,526 trades, −$870 a day, Sharpe −5.34, largest drawdown $219,035.
- **ES:** 344 trades, −$44 a day, Sharpe −0.68, largest drawdown $21,310; the author's settings each tick: without a limit on entries 4,084 trades, −$1,104 a day, Sharpe −15.57, largest drawdown $268,250; with one entry a bar 4,079 trades, −$1,103 a day, Sharpe −15.53, largest drawdown $268,088.
- **MNQ** (its own ticks, the settings of NQ, $0.85 a side; not part of any choice): 358 trades, −$33 a day, Sharpe −1.96, largest drawdown $8,754.
- **MES** (its own ticks, the settings of ES, $0.85 a side; not part of any choice): 342 trades, −$4 a day, Sharpe −0.54, largest drawdown $2,274.
- **Sizes in the cost model** (contracts at which two thirds of one contract's Sharpe ratio are left; in brackets the largest size inside the participation limit, orders at once): NQ 4 (0), MNQ –, ES –, MES –.
- **Bar length:** score of the same settings at seven neighbouring bar lengths: 57: −0.80, 58: −1.65, 59: 0.71, **60: 0.14**, 61: −0.69, 62: 0.40, 63: 0.97 (mean −0.13, lowest −1.65; the author's settings on average −9.81). **The mean over the bar lengths is a fairer figure than the delivered length's own score (both are in-sample)**; the choice itself was made on the bar-length averages.
- **Half-period check:** the score (mean of the Sharpe ratios on NQ and ES) is 0.14 over the whole period, 0.34 in the first half and −0.01 in the second (split 2026-06-01); the author's settings score −10.58 without a limit on entries and −10.43 with one entry a bar. The same choice made on the first half alone scored 1.42 there and 0.35 in the second half.
- **Doubled costs:** score −0.05; NQ $145 a day, ES −$64 a day.
- **Concentration:** the best five days bring NQ 125% of the net result.
- **Fill delay:** net result a day when the strategy's own market orders fill 0.25 s (1 s) after the time stamp at which the simulation fills them: NQ $157 ($157); ES −$44 (−$44) (replayed with the class's order handling; stops, targets and the session close keep their own clock).
- **Search:** 1,500 sets a market; 4.7% of them score above zero.
- **Port check:** 3 of 3 of NinjaTrader's trades in the comparison run (the author's settings, NQ, evaluated at bar closes, December 2025 to November 2026) are reproduced by the simulator in entry time, side and price, 3 also in the exit time.
- **Playback check:** NQ, 2026-10-19 to 2026-10-23, at the delivered settings (the file's own defaults): 8 of the 8 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds; the simulation makes 8; 8 of them leave within 3 seconds of it; gross result −$3,610 in Playback and −$3,715 simulated. **An earlier session:** NQ, 2026-10-19 to 2026-10-30, at the settings of an earlier choice (not the delivered ones): 48 of the 48 trades NinjaTrader's Playback made are in the simulation with the same side and an entry within 3 seconds; the simulation makes 48; 48 of them leave within 3 seconds of it; gross result −$7,970 in Playback and −$8,955 simulated. A matched entry time is not a matched price: the gross results show the difference.
- The author's class ignores order errors (`RealtimeErrorHandling.IgnoreAllErrors`) and has no handler for a refused order, and some of its exits address a position that is not there (quantity zero). The choice made on the first half alone is a 36-minute set; its +0.35 in the second half at 36 minutes is −0.88 on average over its seven bar lengths. The delivered settings send no market orders of their own (limit reversals and the session close), so the delay test changes nothing; the simulator books limit orders that can trade at once at their submitted price, where the opposite quote was better on 344 of 354 NQ and 297 of 344 ES entries. Entry offsets: four ticks on NQ, one on ES; it acts on bars stamped 14:00 to 15:45 (independent review b18).
