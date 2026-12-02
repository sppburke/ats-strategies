# Strategy 93: the author's open-source classes

Written 2026-12-02 11:06 Central by the study's generator (`catalogue_orig.py`). Part of the [catalogue of the open-source ATS strategies](../CATALOGUE.md). The archive's page for this number, with every post and file: [`strategies/strategy-93.md`](../../strategies/strategy-93.md).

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
- **State:** installed; the trade-list comparison with the author's class is queued.
