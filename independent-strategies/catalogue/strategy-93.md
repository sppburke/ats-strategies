# Strategy 93: the author's open-source classes

Written 2026-12-02 12:15 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-93.md`](../../strategies/strategy-93.md).

The classes on this page were written and published by the author of Automated Trading Strategies as open source. The descriptions are written from their source files. Figures marked as the author's are the author's back-tests or simulated forward tests, not runs made here and not live results; nothing on this page is advice.

## The author's forward test of this strategy

| Deployment | Market | Evidence stage | State | Days | Closed trades | Win % | Profit factor | Net | Net a day | Worst stretch |
|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| Strategy 93 | NQ | Incubator | live | 44 | 25 | 56 | 2.36 | $58,240 | $1,324 | -$14,675 |

The author's simulation on live market data, before costs, as saved on 2026-11-17 (`forwardtest/book.csv`, line 11). The evidence stage says how much evidence there is, not how good a strategy is. "Auto Strategy" rows are the AI Generate numbering. Deployments are matched to classes by the strategy number only: the site does not say which version ran, with which settings, or how many copies.

## Classes

### `Strategy93`

*Version:* the author's release.

When flat, Strategy93 goes long on rising Polarized Fractal Efficiency and short on flat or falling efficiency. It filters entries by the bar's day and hour, skips one eligible bar after a qualifying loss streak, and changes order size after winning streaks.

- **Entry rule:** With Calculate=Calculate.OnBarClose, the strategy evaluates only primary bars and only when the zero-based CurrentBars[0] >= BarsRequiredToTrade. On a permitted close while flat, it compares PFE(Close, 14, 10) with its preceding bar value using IsRising. A strict rise submits a market order named Long Entry. An equal or lower value submits a market order named Short Entry. A position already open receives no new signal order.
- **Exits:** OnExecutionUpdate calls SetStopLoss only when execution.IsEntry is true and execution.Order.OrderState == OrderState.Filled. It requests a currency stop with MaeStopThreshold=2392.00 and isSimulatedStop=false. IsExitOnSessionCloseStrategy=true and ExitOnSessionCloseSeconds=30 enable the platform's session-close exit. The class has no profit target, opposite-signal exit or clock-filter exit.
- **Filters and limits:** BarsRequiredToTrade=20 and EntriesPerDirection=1. While flat, if AllTrades.Count has increased, the strategy reads only the newest closed trade. ProfitCurrency > 0 increments wins and resets losses. ProfitCurrency <= 0 increments losses and resets wins. Losses >= SkipLossThreshold set a skip flag, with SkipLossThreshold=3. The strategy then excludes Thursday and bar timestamps from 13:00 inclusive to 15:00 exclusive on every day. The next close outside those exclusions consumes the flag and skips entry for that bar. The loss count persists until a winning trade.
- **Size:** Start with DefaultQuantity. Exactly two consecutive wins multiply it by SizeMultiplierWin2=3. Exactly three multiply it by SizeMultiplierWin3=2. Zero, one, or at least four consecutive wins use DefaultQuantity. The class leaves the base quantity to the platform.
- **Documented set-up:** The April 2025 release describes NQ, the 13:00–15:00 and Thursday exclusions, a $2,392 stop derived from the 70th percentile of forward-tested maximum adverse excursion, the three-loss skip threshold and the two winning-streak multipliers. The Q2 Week 7 sheet records 59-minute NQ bars for the earlier Scenario 1 variant. The April release and November 2026 NQ deployment page leave the final class's bar type, period, time zone for the exclusions and trading-hours template unspecified. The source uses Time[0] and defaults to OrderFillResolution=OrderFillResolution.Standard and Slippage=0.
- **Needs:** NinjaTrader 8 supplies PFE, evaluated on primary Close with period 14 and smoothing 10, and SystemPerformance.AllTrades for closed-trade results. The class adds no secondary data series and requests no tick stream.
- **Limits:** The stop call passes the filled order name plus _Stop as its entry signal, yielding Long Entry_Stop or Short Entry_Stop. The actual entry names are Long Entry and Short Entry. The source does not establish that this stop attaches to either entry. The forward-test page identifies the deployment by strategy number and market without specifying its class or parameter values.
- **Written from** (file and lines, as they stood when the entry was written, 2026-11-29 or 11-30): `strategies/strategy-93.md:2-15`, `strategies/strategy-93.md:18-33`, `downloads/gdrive/strategy-93__19M8pZqkT3EpsuHKbfrWfcdUOns9Fru23/Strategy 93.txt:86-95`, `content/strategy-descriptions/2025-04-20-automated-trading-strategy-93-set/index.md:2-5`, `content/strategy-descriptions/2025-04-20-automated-trading-strategy-93-set/index.md:69-75`, `content/strategy-descriptions/2025-04-20-automated-trading-strategy-93-set/index.md:145-177`, `content/strategy-descriptions/2025-04-20-automated-trading-strategy-93-set/index.md:183-189`, `downloads/gsheet/q2-2025-forward-test-portfolio-week-7__1JXmM2fVTVyFpQkVSqwGf4qK6xoqF5KoKbXwOurQV7D4/sheets/01-q2-2025-forward-test.csv:9-9`, `forwardtest/strategy/strategy-93.md:2-9`, `forwardtest/strategy/strategy-93.md:20-22`, `downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs:25-47`, `downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs:50-85`, `downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs:88-112`, `downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs:115-119`, `downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs:121-156`.

**Files.** [`Strategy93.cs`](../../downloads/gdrive/strategy93__1jfkF4Ov3O9KNS01-poGXdELW2RBHiXCN/Strategy93.cs), [`Strategy 93.txt`](../../downloads/gdrive/strategy-93__19M8pZqkT3EpsuHKbfrWfcdUOns9Fru23/Strategy%2093.txt).

**The author's published back-tests and sheets.**

No row of the author's result sheets or posts was matched to this class name. (The matching reads tables and sheets; figures that stand only in a post's running text or in an image are not in it: see the posts named above.)

**Optimized version.**

- **Reference set-up** (the author's documented settings, the starting point): NQ 30-minute bars; `MaeStopThreshold=2392.0`, `SkipLossThreshold=3`, `SizeMultiplierWin2=3`, `SizeMultiplierWin3=2`.
- **Settings the Optimized copy adds** (each replaces a number that is fixed in the author's code, with that number as default): `PfePeriod=14`, `PfeSmooth=10`, `FirstSizingWinCount=2`, `SecondSizingWinCount=3`.
- **To know before running it:** Sizes itself: exactly two wins triple the base order and exactly three wins double it at parity. Both multipliers are one in the study. The released class's bar period is unpublished. The 30-minute reference is the study fallback. The 59-minute grid point comes from the earlier Scenario1 deployment and Strategy3 baseline. The fixed exclusions use bar timestamps on the platform clock: hours 13 and 14 and all of Thursday. The release gives no time zone for these exclusions. Check stop attachment in the order trace. The currency-stop call supplies Long Entry_Stop or Short Entry_Stop as its from-entry signal, while the entry names are Long Entry and Short Entry.
- **Comparison with the author's class:** 2,033 identical trades on NQ, 30-minute bars, 01/02/2019 to 11/13/2026, at the settings of the first line above, with NinjaTrader's Standard fills and the class's own slippage setting (0 ticks). It shows that the copy is the author's class; the study's figures below come from other runs (one-minute fills, slippage 0, modeled costs, the reference set-up of the study).
- **State:** decided.
- **Result:** optimized settings delivered (candidate `s2`): score 0.50 against -0.44 for the reference set-up. The score is a range-normalized Sharpe ratio of daily results after modeled costs, averaged over NQ, MNQ, ES and MES and over the whole history and 2024 to 2026 (over NQ and ES alone, the two markets of the searches: 0.57 against -0.42). The settings were chosen on the same history the figures show, so they are not out-of-sample results.
- **Delivered class:** [`Strategy93Optimized.cs`](../optimized-originals/Strategy93Optimized.cs), labeled `Strategy93Optimized`; its defaults are the settings for NQ and MNQ on 30-minute bars. ES and MES: 30-minute bars, and set `MaeStopThreshold=179.4`. **On the micros the settings in account currency are one tenth:** MNQ `MaeStopThreshold=89.7`; MES `MaeStopThreshold=17.94` (set them; nothing is converted by itself).
- **Checked in NinjaTrader:** the delivered file, compiled and run with its own defaults on NQ and on ES (there with the ES values of `MaeStopThreshold` given above), in the Analyzer set-up of the study's runs, gives exactly the trades of the study's final runs: NQ (2033 trades), ES (2035 trades).
- **Changed from the reference set-up, NQ and MNQ:** `MaeStopThreshold` 2392 → 897, `PfePeriod` 14 → 4, `PfeSmooth` 10 → 2, `SkipLossThreshold` 3 → 1. On MNQ the settings in account currency are a tenth: `MaeStopThreshold` 239.2 → 89.7.
- **Changed from the reference set-up, ES and MES:** `MaeStopThreshold` 2392 → 179.4, `PfePeriod` 14 → 4, `PfeSmooth` 10 → 2, `SkipLossThreshold` 3 → 1. On MES the settings in account currency are a tenth: `MaeStopThreshold` 239.2 → 17.94.
- **On the micros** these settings are in account currency and are divided by ten: `MaeStopThreshold`.

Back-tests on historical bars with one contract (one base unit for a class that sizes itself), after modeled costs:

| Version | Instr. | Trades | Net $ a day | Sharpe | Sharpe since 2024 | Profit factor | Largest drawdown |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,012 | −$148 | −0.52 | −0.16 | 0.91 | $441,195 |
| Optimized (delivered) | NQ | 2,012 | $170 | 0.60 | 0.71 | 1.12 | $98,050 |
| Reference set-up | MNQ | 1,917 | −$16 | −0.56 | −0.22 | 0.90 | $46,020 |
| Optimized (delivered) | MNQ | 1,919 | $20 | 0.70 | 0.88 | 1.14 | $10,052 |
| Reference set-up | ES | 2,014 | −$68 | −0.44 | −0.09 | 0.92 | $158,080 |
| Optimized (delivered) | ES | 2,014 | $67 | 0.44 | 0.89 | 1.08 | $68,903 |
| Reference set-up | MES | 1,252 | −$8 | −0.45 | −0.02 | 0.92 | $12,696 |
| Optimized (delivered) | MES | 1,254 | $3 | 0.20 | 0.47 | 1.04 | $7,587 |

Periods: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01 (where their data start here), all to 2026-11-13. *Trades* are those the cost model can price (an entry needs 20 earlier sessions of volume history, and a resting entry must find room in the minutes it waits; the runs of classes that trade from 2019 on hold a few more). *Net $ a day* is per session day of the period, idle days included. *Profit factor* is the result of the winning days divided by that of the losing days, *largest drawdown* is measured on daily closing balances (intraday lows are not in it). Nothing here is an out-of-sample result.

- **Net result a day at one contract, reference set-up → delivered:** NQ −$148 → $170 (Sharpe −0.52 → 0.60, since 2024 −0.16 → 0.71); MNQ −$16 → $20 (Sharpe −0.56 → 0.70, since 2024 −0.22 → 0.88); ES −$68 → $67 (Sharpe −0.44 → 0.44, since 2024 −0.09 → 0.89); MES −$8 → $3 (Sharpe −0.45 → 0.20, since 2024 −0.02 → 0.47).
- **With the costs doubled** (net result a day at one contract; the whole difference between the booked and the modeled result of the priced trades is counted twice: fees, spread, slippage of stops, and targets that the model fills later or at the market, which can also be a gain): NQ $170 → $136; MNQ $20 → $16; ES $67 → $38; MES $3 → −$1.
- **Concentration:** share of the net result that the best 5% of the trades bring (over 100% means that the other trades lose money together): NQ 313%; MNQ 269%; ES 415%; MES 899%.
- **Net result by year** (one contract, after modeled costs): NQ 2019 −$21,025, 2020 $3,555, 2021 −$8,170, 2022 $62,270, 2023 $115,325, 2024 $71,330, 2025 $4,315, 2026 $119,355; ES 2019 −$2,048, 2020 −$9,570, 2021 $19,005, 2022 −$4,065, 2023 $16,472, 2024 $53,342, 2025 $1,797, 2026 $62,057.
- **Size in the cost model** (the study's model of fees, half-spread and market impact, not measurements of real fills; capital = the account size at which the position's modeled daily standard deviation is 0.5% of it). The first three sizes of a line ignore the model's participation limit; its end says what that limit allows (at most 10% of the entries and at most 10% of the market and stop exits may be larger than the model's share of the minute's forecast volume):
  - NQ: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $1,799,689, $318 a day); two thirds up to 9 ($8,098,281, $1,037 a day); most net result a day at 23 contracts ($20,695,401, $1,509 a day); participation limit: not met even by one contract (94.5% of the entries and 71.6% of those exits exceed it at one contract).
  - MNQ: 90% of the one-contract Sharpe ratio kept up to 3 contracts (capital about $275,372, $55 a day); two thirds up to 14 ($1,285,117, $191 a day); most net result a day at 39 contracts ($3,580,334, $297 a day); participation limit: not met even by one contract (64.9% of the entries and 65.2% of those exits exceed it at one contract).
  - ES: 90% of the one-contract Sharpe ratio kept up to 2 contracts (capital about $966,464, $126 a day); two thirds up to 10 ($4,832,185, $452 a day); most net result a day at 25 contracts ($12,080,315, $658 a day); participation limit: not met even by one contract (40.0% of the entries and 1.6% of those exits exceed it at one contract).
  - MES: 90% of the one-contract Sharpe ratio kept up to 1 contract (capital about $53,000, $3 a day); two thirds up to 3 ($158,993, $7 a day); most net result a day at 5 contracts ($264,982, $8 a day); participation limit: not met even by one contract (50.8% of the entries and 12.1% of those exits exceed it at one contract).
- **Size with every order worked over 10 minutes inside the model's volume limits** (a replay of an execution program; the class has no setting for it; explained in [BOOK.md](../optimized-originals/BOOK.md)): NQ: at least nine tenths of the executed exits on time up to 8 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 9.6% late there; 63% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 2 ($258 a day, Sharpe 0.48), two thirds up to 8 ($663 a day, Sharpe 0.34); ES: at least nine tenths of the executed exits on time up to 100 contracts (the last step of the tested ladder before one that is late or cannot be priced in full; 4.8% late there; 31% of the entry contracts that can be priced were filled); 90% of the one-contract Sharpe ratio up to 30 ($1,599 a day, Sharpe 0.41), two thirds up to 40 ($1,619 a day, Sharpe 0.34).

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.50 against −0.44 for the reference set-up (mean over NQ, MNQ, ES and MES; over NQ and ES alone 0.57 and −0.42): on NQ 0.48 over the whole history and 0.54 for 2024-26 (reference set-up: −0.72 and −0.20), on ES 0.34 and 0.91 (−0.60 and −0.19), on MNQ 0.56 and 0.64 (−0.78 and −0.26), on MES 0.11 and 0.45 (−0.59 and −0.16). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,038 together and 2024 to 2026 net $6,283. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.06 on NQ and 0.23 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.77 and 0.61 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give the walk-forward figures of the grid the candidate comes from). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.65. In 65% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half).

How the choice was made and tested:

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PfePeriod` 4 (the smallest value tested); `PfeSmooth` 2 (the smallest value tested).
- Candidate `s1` scored −0.03. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.03. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.50. It is the choice of a second grid (the note written before its runs is under "Second grid" below).
- Walk-forward inside the second grid against the reference set-up on the same days (its run of the final comparison on that market: one-minute fills, modeled costs of every fill) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.71 (the study's final choice, `s2`, on the same days 0.77, the reference set-up −0.74); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.06 (the study's final choice, `s2`, on the same days 0.77, the reference set-up −0.74); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.24 (the study's final choice, `s2`, on the same days 0.61, the reference set-up −0.48); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.23 (the study's final choice, `s2`, on the same days 0.61, the reference set-up −0.48). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**Every candidate on every market** (net result a day at one contract after modeled costs; in parentheses the Sharpe ratio over the whole history / since 2024, the largest drawdown and the score on that market: the mean of the two range-normalized Sharpe ratios). The delivered candidate is the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows (the mean of the two indices, an index being the mean of its mini and its micro); a figure in bold is better than the delivered one's in the net result and in both Sharpe ratios on that market.

| Candidate (score) | NQ | MNQ | ES | MES |
|---|---:|---:|---:|---:|
| reference set-up (-0.44) | −$148 (−0.52 / −0.16; $441,195; −0.46) | −$16 (−0.56 / −0.22; $46,020; −0.52) | −$68 (−0.44 / −0.09; $158,080; −0.39) | −$8 (−0.45 / −0.02; $12,696; −0.37) |
| `s1` (-0.03) | $29 (0.10 / 0.54; $190,850; 0.23) | $6 (0.22 / 0.83; $18,924; 0.52) | −$53 (−0.35 / −0.32; $169,508; −0.37) | −$9 (−0.56 / −0.36; $16,393; −0.50) |
| `s1b` (0.03) | $62 (0.22 / 0.33; $90,910; 0.29) | $10 (0.36 / 0.52; $8,794; 0.49) | −$28 (−0.18 / −0.34; $125,850; −0.28) | −$7 (−0.39 / −0.35; $11,638; −0.38) |
| `s2` (0.50), delivered | $170 (0.60 / 0.71; $98,050; 0.51) | $20 (0.70 / 0.88; $10,052; 0.60) | $67 (0.44 / 0.89; $68,903; 0.62) | $3 (0.20 / 0.47; $7,587; 0.28) |

- Candidate `s1`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `MaeStopThreshold` 897 → 1196, `PfePeriod` 4 → 8, `PfeSmooth` 2 → 6, `SkipLossThreshold` 1 → 2, bar period (minutes) 30 → 18; ES and MES: `MaeStopThreshold` 179.4 → 239.2, `PfePeriod` 4 → 8, `PfeSmooth` 2 → 6, `SkipLossThreshold` 1 → 2, bar period (minutes) 30 → 18. **On the micros the settings in account currency are one tenth of the amounts above:** MNQ `MaeStopThreshold=119.6`; MES `MaeStopThreshold=23.92`.
- Candidate `s1b`, what differs from the delivered settings (on ES and MES: after the ES settings of the class file's header are entered): NQ and MNQ: `MaeStopThreshold` 897 → 2990, `PfePeriod` 4 → 8, `PfeSmooth` 2 → 6, `SkipLossThreshold` 1 → 5, bar period (minutes) 30 → 18; ES and MES: `MaeStopThreshold` 179.4 → 598, `PfePeriod` 4 → 8, `PfeSmooth` 2 → 6, `SkipLossThreshold` 1 → 5, bar period (minutes) 30 → 18. **On the micros the settings in account currency are one tenth of the amounts above:** MNQ `MaeStopThreshold=299`; MES `MaeStopThreshold=59.8`.

**Second grid.** The note written before its runs (a correction made later is marked as one):

<details><summary>show the note</summary>


Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 540 sets per market.

First-grid choice: MaeStopThreshold=1196, PfePeriod=8, PfeSmooth=6, SkipLossThreshold=2, BarMinutes=18 (NQ); MaeStopThreshold=239.2, PfePeriod=8.0, PfeSmooth=6.0, SkipLossThreshold=2.0, BarMinutes=18.0 (ES).
Bars: [18, 30, 59] -> [10, 14, 18, 30] (lower edge, beyond it).

- MaeStopThreshold: NQ [598.0, 897.0, 1196.0], ES [119.6, 179.4, 239.2] (lower edge, beyond it)
- PfePeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- PfeSmooth: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- SkipLossThreshold: NQ [1, 2], ES [1, 2] (lower edge, beyond it (a level between 0 and 100))

Sets per market per bar period: 54; per market: 216.

</details>
