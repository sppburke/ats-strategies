<!-- report of session a: 5 Enhanced, 210B, 130, 4 Enhanced -->

### 5Enh

**Registry text checked.** The long statement holds. The MACD line crosses its average upward within two bars, and the double stochastic of RSS is at least 90 **on the bar being evaluated** (lines 79–88, 136–137, 157–161). The short statement holds with a downward cross and a current reading at most 10 (lines 164–168). Either cross can occur one bar before the qualifying stochastic reading. The class delegates the treatment of a MACD touch to `CrossAbove` and `CrossBelow`. [Strategy5EnhancedOptimized.cs](</tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy5EnhancedOptimized.cs:154>)

**Entry rule.** With `BarsRequiredToTrade` (50) earlier bars, the class checks each 33-minute close. MACD uses closes with `MACDFast` (12), `MACDSlow` (26) and `MACDSmooth` (9). The double stochastic uses `DSPeriod` (10) on close-based RSS with `RSSPeriod` (10), `RSSSmooth` (40) and `RSSSignal` (5). With `AllowLongs` (true), a long needs an upward MACD cross through its average on this or the previous bar, `CrossoverBars` (2), and a stochastic reading now at or above `DSUpperThreshold` (90). With `AllowShorts` (true), a short needs a downward cross in that window and a reading now at or below `DSLowerThreshold` (10). `UseSessionFilter` (true) admits platform times from `SessionStartTime` (73000), 07:30 inclusive, to `SessionEndTime` (140000), 14:00 exclusive. `UseWeekFilter` (false) bypasses `TradeWeek1` (true), `TradeWeek2` (true), `TradeWeek3` (true), `TradeWeek4` (true) and `TradeWeek5` (true). No weekday or back-test-only entry rule applies. `UseMaxDailyTrades` (false), `UseDailyProfitTarget` (false), `UseDailyStopLoss` (false) and `UseDrawdownLimit` (false) leave `MaxDailyTrades` (10), `DailyProfitTarget` ($2,000), `DailyStopLoss` ($1,000) and `MaxDrawdownPercent` (5) inactive. A qualifying close sends a market order for `DefaultQuantity` (1) contract from flat or to reverse an opposite position. `UseStopLoss` (false), `UseTakeProfit` (false) and `UseTrailingStop` (false) disable `StopLossTicks` (40), `TakeProfitTicks` (80) and the trail’s `TrailActivationTicks` (30), `TrailStepTicks` (10) and `MinimumTrailGapTicks` (1). A qualifying reversal takes priority, otherwise `UseMACDExit` (true) exits on an opposite cross on the current bar, `ExitCrossoverBars` (1), even outside entry hours. The platform also closes the trade at session end with `ExitOnSessionCloseSeconds` (30).

**Line evidence.**

- Reference bar size, `BarMinutes` (33), and settings — registry lines 8–48. The reference enables entry hours and disables the fixed stop and target, overriding the class defaults at source lines 91–104. [registry.json](</tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/registry.json:8>)
- Primary bar close and 50 earlier bars — lines 60, 74, 146–149.
- Close-based indicators, two-bar crosses and inclusive current stochastic thresholds — lines 79–90, 136–137, 154–169.
- Platform clock, entry endpoints, week-of-month switches and optional risk gates — lines 216–244, 400–408. The entry path has no weekday or historical-only test — lines 146–169, 191–232.
- One-contract market order, opposite-position reversal and same-side exclusion — lines 61–62, 75, 154–169, 191–213.
- Fixed exits and trail disabled — lines 49–52, 120–132, 187–188, 298–305, 308–329.
- Reversal checked before the independent MACD exit, plus session-close exit — lines 63–64, 154–185.

**Settings the first grid varies, and what each one moves.**

- `SessionStartTime` changes which signals can enter or reverse. The clock test includes the start, varied across 02:30, 07:30 and 12:30, and wraps overnight when the start is later than the end (lines 154–169, 218–225).
- `SessionEndTime` changes which signals can enter or reverse. The clock test excludes the end, varied across 10:00, 14:00 and 18:00. The independent MACD exit still runs outside the window (lines 154–185, 218–225).
- `UseStopLoss` affects both exits and reversal entries. It enables the initial stop. With trailing enabled, switching the initial stop off can make an opposite signal flatten first when a target is enabled or a trail has been placed (lines 49–52, 122–131, 191–208, 323–329).
- `StopLossTicks` changes only the initial stop distance when enabled, including its reset for a new entry with trailing. NQ tests 40 or 160 ticks and ES tests 8 or 32 (lines 122–125, 205–208).
- `UseTakeProfit` affects both exits and reversal entries. It enables a target. When trailing without an initial stop, an enabled target also makes an opposite signal flatten first (lines 128–131, 193–202, 298–305).
- `TakeProfitTicks` changes only the enabled target distance, whether the class sets the target at configuration or places a limit order from the fill price. NQ tests 80 or 320 ticks and ES tests 16 or 64 (lines 128–131, 298–305).
- `UseTrailingStop` affects both exits and reversal entries. It enables a stepped, close-based trail. Without an initial stop, an enabled target or an already-placed trail makes the opposite signal close the position and leaves entry to a later evaluation (lines 49–52, 187–208, 308–329).
- `UseMaxDailyTrades` changes which signals can enter or reverse. The grid switches on or off a cap of one distinct executed entry order per platform trading day. Multiple fills of one order share its ID (lines 44–47, 228–232, 247–255, 283–296).
- `ExitCrossoverBars` changes only the independent MACD exit. It looks back 1, 2 or 3 bars for an opposing cross after the entry checks finish (lines 154–185).

### 210B

**Registry text checked.** The first statement holds with positive current ATR and `ReverseSignals` (false). The numerator is the mean of eight absolute one-bar close changes, the denominator is ATR(14), and both band endpoints qualify (lines 72–81, 89, 98, 127–129, 149–156, 164–176). The zero-change statement holds. The class returns before it counts an attempt or sends an entry (lines 138–139, 159–176). [Strategy210BOptimized.cs](</tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy210BOptimized.cs:127>)

**Entry rule.** On each one-minute close with `BarsRequiredToTrade` (40) earlier bars, the class compares the close with `Window` (8) bars ago. With `ReverseSignals` (false), higher signals long, lower signals short and equality skips. The mean absolute one-bar close change over those eight bars, divided by positive current ATR with `AtrPeriod` (14), must lie between `MinFlowAtr` (0.55) and `MaxFlowAtr` (1.5) inclusive. `MaxPyramidContracts` (1) requires a flat position. `StartTime` (93500) through `EndTime` (155500) includes both 09:35 and 15:55 on the Central platform clock. `CalendarCells` (empty) allows every weekday within those hours. The calendar date needs fewer than `MaxTradesPerDay` (6) qualifying attempts and realized P&L strictly above minus `DailyLossLimit` ($1,000) since its first processed bar, with no profit cap. Back-tests skip the session’s last bar. Each qualifying attempt consumes a slot before the historical check. On the bar after a flow-exit signal, a prior long blocks entry if the open exceeds its stop and the high exceeds its target. A prior short blocks entry if the open is below its stop and the low below its target. After a block, opening strictly beyond that target blocks the next bar’s retry on the same date. The qualifying close sends a one-contract market entry with a stop of `StopAtrMult` (1.5) times ATR floored at `MinimumStopPoints` (1.0), and a target of `TargetAtrMult` (6) times ATR, rounded to ticks with floors of `MinimumStopTicks` (1) and `MinimumTargetTicks` (1). Either order can exit, as can session close with `ExitOnSessionCloseSeconds` (30), or an opposing eight-bar change, which sends a market exit before entry tests. The bar logic never reads `LaminarRe` (99) or `TurbulentRe` (198).

**Line evidence.**

- Reference bar size, `BarMinutes` (1), and settings — registry lines 199–218. [registry.json](</tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/registry.json:199>)
- Primary bar close, 40 earlier bars, eight-bar direction and zero-change return — lines 53–54, 69–89, 112–115, 127–139.
- Positive ATR and inclusive activity band — lines 98, 149–157.
- Flat at the one-contract cap, inclusive Central hours, empty weekday/hour filter and no week filter — lines 53, 85–90, 104–108, 138–147, 304–306.
- Calendar-date baseline, realized-loss gate, attempt cap and counting before the historical veto — lines 117–125, 143–147, 159–162.
- Historical last-bar exclusion, old stop and target, strict next-bar comparisons and retry — lines 124, 140–141, 179–188, 195–217. The first veto can apply even if the bar never touches the old stop.
- One-contract market order and bracket — lines 164–176. Both distances round to the nearest tick, with halfway values rounded away from zero (lines 167–169).
- Opposing change exits before hours, limits or activity are checked and ends processing for that bar. The other exits are the bracket and session close — lines 57–58, 127–147, 167–171, 189–192.
- Unused Reynolds settings — lines 17–18, 77–81, 112–176, 245–253. Their descriptions call their effect undetermined, but neither setting enters this class’s calculation.

**Settings the first grid varies, and what each one moves.**

- `StopAtrMult` affects both exits and historical entries. Values of 0.75, 1.5 or 2.25 change the stop distance. The historical veto also compares the next open with that stored stop (lines 167–170, 181–187, 202–209).
- `TargetAtrMult` affects both exits and historical entries. Values of 3, 6 or 9 change the target distance and the target used in both historical entry checks (lines 169–171, 181–187, 202–217).
- `MaxTradesPerDay` changes which signals become entries by capping qualifying attempts at 2, 4 or 6 per calendar date, including attempts vetoed afterward (lines 119–124, 143–147, 159–162).
- `StartTime` changes the inclusive opening boundary for entries to 02:00 or 09:35. A flow exit is processed before this test (lines 127–145).
- `EndTime` changes the inclusive closing boundary for entries to 15:55 or 22:00. Reaching it does not send an exit (lines 127–147).
- `AtrPeriod` affects both entries and exits. Periods of 8, 14 or 20 change the activity denominator, both bracket distances and, through those distances, the historical entry veto (lines 98, 149–156, 167–171, 181–187, 202–217).

### 130

**Registry text checked.** The long statement holds if “above +2” describes the **current MACD line**. The code tests that line against +2, accepts equality between MACD and its average on the prior bar, and requires the current close strictly above SMA(200) (lines 80–84, 95, 105–106, 138–145). The short statement holds with the same qualification. The current MACD line must be strictly below −2, the prior line can equal its average, and the current close must be strictly below the SMA (lines 138–139, 147–152). Neither side tests the level at which the two lines intersect. [Strategy130Optimized.cs](</tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy130Optimized.cs:138>)

**Entry rule.** The class checks five-minute closes with `BarsRequiredToTrade` (200) earlier bars. With `Direction` (Both), either side can enter from flat. MACD uses closes with `MACDFast` (12), `MACDSlow` (26) and `MACDSmooth` (9). For a long, the MACD line is at or below its average `CrossoverLookbackBars` (1) bar ago, then strictly above its average and above `MACDThreshold` (2.0 points) now. The current close must exceed the close-based SMA with `TrendFilterPeriod` (200). A short requires the line at or above its average one bar ago, strictly below its average and below −2 now, and the close below the SMA. Eligible bar timestamps run from 12:00:00 through 13:30:00 inclusive, using `SessionStartHour` (12), `SessionStartMinute` (0), `SessionStartSecond` (0), `SessionEndHour` (13), `SessionEndMinute` (30) and `SessionEndSecond` (0). Losing trades closed that calendar date must total less than `DailyLossFloorTicks` (50) ticks in gross losses, and net closed ticks must be below `DailyProfitCeilingTicks` (100). No trade-count, weekday, week or back-test-only entry rule applies. The qualifying close sends a market order for `Quantity` (1) contract. The initial `StopLossTicks` (50) stop tightens to `TrailDistanceTicks` (60) ticks behind the best high for a long or low for a short once that extreme reaches `TrailActivationTicks` (100) favorable ticks from entry. If the close has already reached or passed the tighter stop, the class sends a market exit. Stop management continues past 13:30, with no profit target or opposite-signal exit and a session-close exit configured with `ExitOnSessionCloseSeconds` (30).

**Line evidence.**

- Reference bar size, `BarMinutes` (5), and settings — registry lines 308–328. [registry.json](</tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/registry.json:308>)
- Bar close, 200 earlier bars and flat-only entry — lines 60–67, 115–124.
- Both directions, indicator periods, prior equality, strict current comparisons and one-contract market entry — lines 78–84, 95, 105–106, 138–152.
- Inclusive entry hours use the bar timestamp. The class specifies no time-zone conversion — lines 85–88, 95–97, 129–132.
- Daily limits gate entries only. The class rounds each closed trade’s signed price change to ticks, weights by quantity and assigns it to the exit date. Winners offset losses in the net total only — lines 120–136, 197–218.
- No daily count, weekday, week or historical-only entry test — lines 115–153.
- Initial stop, favorable high or low, inclusive activation, improving tick-rounded stop and catch-up market exit — lines 144–152, 156–194.
- Stop management precedes the hours test. The session-close exit is enabled, and the position-management path has no target or MACD exit — lines 63–64, 120–132, 156–195.

**Settings the first grid varies, and what each one moves.**

- `SessionStartHour` changes which signals can enter by moving the inclusive start to 02:00, 07:00 or 12:00 (lines 129–132).
- `SessionEndHour` changes which signals can enter by moving the inclusive end to 13:30 or 19:30. An open trade continues under stop management (lines 120–132).
- `StopLossTicks` changes only exit management. It sets the initial stop and the starting price against which a tighter stop is judged. NQ tests 25, 50 or 75 ticks and ES tests 5, 10 or 15 (lines 144–152, 166–171, 178–181).
- `TrailActivationTicks` changes only exits by setting the favorable excursion needed to start trailing. NQ tests 50 or 100 ticks and ES tests 10 or 20 (lines 173–176).
- `TrailDistanceTicks` changes only exits by setting the distance behind the favorable extreme, including the price used for a catch-up market exit. NQ tests 30 or 60 ticks and ES tests 6 or 12 (lines 178–194).
- `DailyLossFloorTicks` changes which signals become entries. Accumulated gross losing ticks block entry at equality or above. NQ tests 50 or 100 ticks and ES tests 10 or 20 (lines 134–136, 197–217).
- `DailyProfitCeilingTicks` changes which signals become entries. Net closed ticks block entry at equality or above. NQ tests 100 or 200 ticks and ES tests 20 or 40 (lines 134–136, 197–215).
- `CrossoverLookbackBars` changes which signals become entries. The class compares the two lines now with their relationship **exactly** 1 or 2 bars ago. It also reads this setting in the warm-up test, where the 200-bar requirement dominates either grid value (lines 67, 117–118, 138–149).

### 4Enh

**Registry text checked.** The first statement holds for the one-bar reference lookback. The close-based MACD line crosses its average upward for a long or downward for a short on the just-closed bar (lines 55, 76–78, 109, 126, 155–165). The second statement holds. Both directions require current ADX(14) strictly above 25 and strictly above its reading two bars ago. The intervening ADX reading is unrestricted (lines 79–80, 108, 127, 152–165). As in 5Enh, the class calls `CrossAbove` and `CrossBelow` without defining how they handle a MACD touch. [Strategy4EnhancedOptimized.cs](</tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy4EnhancedOptimized.cs:152>)

**Entry rule.** With `BarsRequiredToTrade` (30) earlier bars, the class evaluates each primary 33-minute close. MACD uses closes with `MACDFast` (12), `MACDSlow` (26) and `MACDSmooth` (9). A long needs the MACD line to cross above its average on the just-closed bar, and a short needs a cross below, with `CrossoverBars` (1). Both need current ADX with `ADXPeriod` (14) strictly above `ADXThreshold` (25.0) and strictly above its reading `AdxRiseBars` (2) bars ago. `AllowLongs` (true) and `AllowShorts` (true) permit a market order for `DefaultQuantity` (1) contract on the qualifying close, from flat or to reverse the opposite position. `UseSessionFilter` (false) leaves all session hours eligible, bypassing the inclusive `SessionStartTime` (08:30:00) and exclusive `SessionEndTime` (15:00:00). `UseWeekFilter` (false) bypasses `TradeWeek1` (true), `TradeWeek2` (true), `TradeWeek3` (true), `TradeWeek4` (true) and `TradeWeek5` (true). No weekday or back-test-only entry rule applies. `UseMaxDailyTrades` (false), `UseDailyStopLoss` (false), `UseDailyProfitTarget` (false) and `UseDrawdownLimit` (false) leave `MaxDailyTrades` (10), `DailyStopLoss` ($1,000), `DailyProfitTarget` ($2,000) and `MaxDrawdownPercent` (5) inactive. `UseStopLoss` (false), `UseTakeProfit` (false) and `UseTrailingStop` (false) disable `StopLossTicks` (40), `TakeProfitTicks` (80) and the trail’s `TrailActivationTicks` (30) and `TrailStepTicks` (10). A trade ends on a qualifying reversal or the platform’s session-close exit, configured with `ExitOnSessionCloseSeconds` (30). An opposite cross that fails either ADX test leaves the position open.

**Line evidence.**

- Reference bar size, `BarMinutes` (33), and settings — registry lines 429–463. The reference switches off the fixed stop and target that the class enables by default at source lines 92–95. [registry.json](</tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/registry.json:429>)
- Primary bar close and 30 earlier bars — lines 55–56, 139–142.
- Indicator periods, one-bar directional crosses and two strict ADX comparisons — lines 76–82, 108–109, 126–127, 152–165.
- One-contract market entry from flat or against the held side, with no same-side addition — lines 61–66, 144, 155–165.
- Optional entry hours, included start, excluded end and week-of-month switches — lines 148–150, 169–190. The entry path has no weekday or historical-only test — lines 139–166, 169–219.
- Disabled daily trade, realized-loss, realized-profit and drawdown limits — lines 193–219.
- Fixed exits and trail disabled, qualifying reversal and session-close exit — lines 63–64, 113–122, 144–166, 222–254.

**Settings the first grid varies, and what each one moves.**

- `UseSessionFilter` changes which signals can enter or reverse. Switching it on restricts bar timestamps to 02:00 inclusive through 08:30 exclusive. The hours gate sends no flattening order (lines 144–150, 169–179).
- `StopLossTicks` changes only exit management. It sets the enabled initial stop, resets it on entry with trailing, and supplies the baseline a trailing stop must improve. NQ tests 40, 160 or 280 ticks and ES tests 8, 32 or 56 (lines 113–116, 155–165, 236–243).
- `TakeProfitTicks` changes only the enabled target distance. NQ tests 80, 320 or 560 ticks and ES tests 16, 64 or 112 (lines 118–122).
- `UseTrailingStop` changes only exit management in this grid. A favorable close activates the stepped trail. NQ first protects 20 ticks after a 30-tick gain and advances in 10-tick steps. ES first protects 4 ticks after a 6-tick gain and advances in 2-tick steps (lines 144–146, 155–165, 222–245, 267–271).
- `MaxDailyTrades` changes which signals can enter or reverse. The gate blocks both once 1, 3 or 5 distinct entry orders have executions that platform trading day. Multiple fills of one order share its ID (lines 148–150, 195–199, 215–219, 263–282).
- `AdxRiseBars` changes which signals can enter or reverse by comparing current ADX with its reading exactly 1, 2 or 3 bars ago. The class also reads the lag in its warm-up test, where 30 bars dominate all three choices (lines 55–56, 139–142, 152–165).
- `CrossoverBars` changes which signals can enter or reverse by accepting a directional MACD cross within the last 1, 2 or 3 bars. The ADX tests still use the current bar (lines 152–165).

<!-- report of session b: 4455, 133, 101v2, 120a Enhanced (July) -->

### 4455

**Registry text checked.** The first sentence holds for the reference setup. The MACD line crosses its average upward for a long or downward for a short. The class checks both confirmations on the bar just closed, even when the cross occurred one bar earlier (lines 70–95, 131–135, 153–168, 186–192). The second sentence holds. Both directions use the same ADX test, which compares two readings and does not require a rise on each intervening bar. [Strategy4455Optimized.cs, lines 153–168](/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy4455Optimized.cs:153)

**Entry rule.** On the 33-minute chart, the class checks the primary bar at its close once `BarsRequiredToTrade` (50) bars precede it. With `AllowLongs` (true) and `AllowShorts` (true), the MACD line must cross its average within `CrossoverBars` (2) bars, upward for longs or downward for shorts, using `MACDFast` (12), `MACDSlow` (26) and `MACDSmooth` (9). `UseADXFilter` (true), `UseDoubleStochFilter` (true) and `RequireAllFilters` (true) require both confirmations on the bar just closed. On either side, ADX with `ADXPeriod` (14) must exceed `ADXThreshold` (25) and its value `AdxRiseBars` (2) bars ago. Double stochastic with `DSPeriod` (10), applied to close-based RSS with `RSSPeriod` (10), `RSSSmooth` (40) and `RSSSignal` (5), must be at least `DSUpperThreshold` (90) for longs or at most `DSLowerThreshold` (10) for shorts. `UseSessionFilter` (false) leaves all session hours eligible despite `SessionStartTime` (08:30:00) and `SessionEndTime` (15:00:00). `UseWeekFilter` (false) bypasses `TradeWeek1` (true), `TradeWeek2` (true), `TradeWeek3` (true), `TradeWeek4` (true) and `TradeWeek5` (true). No weekday or back-test-only gate applies. `UseMaxDailyTrades` (false), `UseDailyProfitTarget` (false), `UseDailyStopLoss` (false) and `UseDrawdownLimit` (false) disable `MaxDailyTrades` (10), `DailyProfitTarget` ($2,000), `DailyStopLoss` ($1,000) and `MaxDrawdownPercent` (5). At the signal close a market order for `DefaultQuantity` (1) opens from flat or reverses an opposite position, with no addition on the side held. A reversal takes priority over `UseMACDExit` (true), which otherwise exits on an opposite cross within `ExitCrossoverBars` (1) bar. The session-close exit is set 30 seconds early, while `UseStopLoss` (false), `UseTakeProfit` (false) and `UseTrailingStop` (false) leave `StopLossTicks` (40), `TakeProfitTicks` (80), `TrailActivationTicks` (30) and `TrailStepTicks` (10) inactive.

**Line evidence.**

- Reference chart and settings — `registry.json` lines 594–641. Primary bar close, quantity and warm-up — source lines 50–68, 141–144.
- MACD periods, average-line crosses and lookback — lines 70–74, 131, 157–168. The class delegates crossover detection to `CrossAbove` and `CrossBelow` without defining how those helpers treat a tie.
- Current ADX versus threshold and earlier ADX, current double stochastic of RSS, inclusive thresholds and both filters required — lines 83–93, 113, 132–135, 155–168, 186–192.
- Hours, weeks and absence of a weekday or historical-only entry test — lines 96–104, 141–175, 195–216. When enabled, the hours test includes both endpoints.
- Inactive risk limits and trading-day accounting — lines 75–82, 136–137, 219–259.
- One-contract market entry, same-side exclusion and reversal before standalone MACD exit — lines 67–68, 146–181. The standalone exit sits outside the entry gates.
- Session close and protection — lines 53–54, 105–127, 178–183, 262–279. The source defaults enable the fixed stop and target at lines 105–108. The reference switches them off in `registry.json` lines 632–635.

**Settings the first grid varies, and what each one moves.**

- `UseMACDExit` (false, true) — exit only. Enables the standalone adverse-cross exit after any eligible reversal has taken priority, lines 157–181.
- `MaxDailyTrades` (1, 3, 5) — entries, including reversals. The grid enables the cap. Executions of distinct named entry orders use slots in the trading day, and reaching the cap blocks another entry, lines 136–137, 153, 228–233, 239–259.
- `UseSessionFilter` (false, true) — entries, including reversals. Switches the grid’s 17:00–22:00 window on or off, both ends inclusive. The standalone exit remains eligible outside it, lines 153–181, 195–205.
- `StopLossTicks` (NQ 40, 160, 280 ticks, ES 8, 32, 56) — exit only. Sets the enabled fixed stop distance and restores it for a new entry when trailing is enabled, lines 118–121, 161–163, 170–172.
- `TakeProfitTicks` (NQ 80, 320, 560 ticks, ES 16, 64, 112) — exit only. Sets the enabled profit target’s distance for both sides, lines 123–126.
- `UseTrailingStop` (false, true) — exit only. Enables a bar-close stop that moves to breakeven at activation and tightens in completed steps as the close moves farther in favor, lines 147–151, 182–183, 262–279.
- `AdxRiseBars` (1, 2, 3) — entries, including reversals. Selects the older ADX reading that current ADX must exceed. All grid values fall below the 50-bar warm-up, lines 63, 143–144, 155–168.
- `ExitCrossoverBars` (1, 2, 3) — exit only. Changes how far back the standalone MACD exit looks when enabled. The entry cross retains its two-bar lookback, lines 157–168, 177–181.

### 133

**Registry text checked.** The first sentence overstates the bandwidth and wick requirements. The reference bypasses the bandwidth test because its two thresholds are equal. A low can extend arbitrarily far below the lower band, or a high above the upper band, and still qualify. The code tests the extremes without requiring a wick of any particular shape or a close back inside the band (lines 78–86, 125, 165–169, 192–198, 284–292). The second sentence holds. Both sides qualifying and neither side qualifying each cause the class to skip the entry. [Strategy133Optimized.cs, lines 189–198](/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy133Optimized.cs:189)

**Entry rule.** The first eligible 27-minute close has 118 prior bars (`BarsRequiredToTrade` (50), `BollingerPeriod` (20), `BandwidthLookback` (100)). `IceThresholdPct` (100) equals `IceBypassThresholdPct` (100), so bandwidth is bypassed and `IceMinBars` (1) passes immediately. With `BollingerStdDev` (1.5) and `Direction` (Both), a low at or below the current lower band plus `LimitOffsetTicks` (4) ticks qualifies long. A high at or above the upper band minus four ticks qualifies short. Exactly one must qualify. From flat, the class sends a market order for `OrderQuantity` (1) at that close between `TradingStartTime` (2145) and `TradingEndTime` (0), 21:45 through midnight inclusive. `FlattenTime` (1500) falls outside. `MaxDailyLoss` (0) and `MaxDailyTrades` (0) disable session limits, with no profit, weekday or week gate. On the bar after a middle-band exit signal, an opposite setup with a high above the former long target or a low below the former short target restricts entries to the old side until its next entry submission, an outside-window bar or a session reset, live or historical. Exits are the `StopOffsetTicks` (16) tick stop, `Target1Pct` (40) tick target, first outside-window close or session-close exit set 30 seconds early. Within hours `UseMidBandExit` (true) also exits longs on a close at or above the middle band and shorts at or below it. `ShowIceBackground` (true), `ShowHoleMarkers` (true), `ShowFillArrows` (true), `ShowBollingerBands` (true) and `EnableAlerts` (true) govern visuals and alerts. Configuration requires `ReentryBars` (2) and rejects enabled optional filters or `UseTrailOnRunner` (false). The bar logic implements no two-bar wait and never reads the optional filters’ numerical settings or `TrailStopTicks` (16).

**Line evidence.**

- Reference chart and settings — `registry.json` lines 800–850. Bar close and first eligible index, the larger of 50 and 20 + 100 − 2 — source lines 58–59, 78–86, 157–159.
- Bollinger bands and bandwidth bypass — lines 125, 137–147, 165–171, 189–190. If reached, the bandwidth test compares the current width with a threshold between the minimum and maximum of the lookback, lines 272–281.
- One-sided, inclusive band comparisons, exactly one side, flat-only market entry and quantity — lines 173–198, 205–219. `LimitOffsetTicks` sets the signal tolerance.
- Inclusive overnight hours on the bar clock and inactive 15:00 cutoff — lines 104–106, 161–163, 253–269. A cutoff inside the window excludes the cutoff itself.
- Session limits, reset and absence of a profit or calendar gate — lines 149–155, 189–211, 222–230, 253–269.
- Next-bar restriction and resets — lines 149–152, 161–163, 178–185, 198–217. The old target is the former average entry price plus or minus the target distance, rounded to a tick. The comment describes a historical overlap, but the test has no historical-state condition.
- Stop and target in ticks despite the name `Target1Pct`, middle-band market exit, outside-window market exit and session close — lines 62–63, 129–133, 173–186, 245–251.
- Chart displays, fill arrows and real-time alerts only — lines 137–140, 170–171, 213–215, 225–242.
- Configuration requires `UseKeltnerSqueeze` (false), `UseKeltnerUpper` (false), `UseKeltnerLower` (false), `UseRSIFilter` (false), `UseDailyBias` (false), `UseFrostDepth` (false), `UseSonar` (false), `UseIceIntegrity` (false), `UseWickFilter` (false), `UseSeasonalFilter` (false), runner trailing off and `ReentryBars` equal to two — lines 83–116, 129, 284–292.
- Unused tuning values are `KeltnerPeriod` (20), `KeltnerMultiplier` (1.5), `RSIPeriod` (14), `RSIOverbought` (70), `RSIOversold` (30), `FrostATRPeriod` (14), `FrostThreshold` (35), `SonarLookback` (20), `SonarMinPings` (2), `IntegrityLookback` (8), `MinWickPct` (40), `SeasonalThresholdPct` (40) and `TrailStopTicks` (16). Their assignments are at lines 83–116 and the complete bar logic is at lines 144–220.

**Settings the first grid varies, and what each one moves.**

- `BollingerStdDev` (1.2, 1.5) — entries. Moves the outer bands used by both extreme-price tests, including whether both sides qualify and cancel the signal, lines 137, 192–198.
- `TradingStartTime` (05:45, 13:45, 21:45) — both. Moves the inclusive window start used to admit entries and flatten an open position outside hours, lines 161–177, 189–190, 253–269.
- `TradingEndTime` (00:00, 08:00, 16:00) — both. Moves the inclusive window end used by the same entry and flatten tests, lines 161–177, 189–190, 253–269.
- `FlattenTime` (12:00, 15:00) — both when the cutoff falls inside the selected window. The cutoff excludes entries from that instant and calls for a market exit on the first disallowed close. A cutoff outside the window has no effect, lines 173–177, 189–190, 253–269.
- `StopOffsetTicks` (NQ 8, 16, 24 ticks, ES 2, 3, 4) — exit only. Sets both sides’ protective stop distance, lines 129–131.
- `Target1Pct` (NQ 20, 40, 60 ticks, ES 4, 8, 12) — both. Sets the target distance and, with middle-band exits enabled, the former target that the next bar must trade strictly beyond to restrict re-entry, lines 132–133, 178–185, 198–211.
- `UseMidBandExit` (false, true) — both. Enables the middle-band market exit and records the bar, side and target that can block a subsequent opposite entry, lines 178–185, 198–211, 245–251.
- `MaxDailyTrades` (0, 3, 6) — entries. Zero disables the cap. A positive value blocks further entries when the session’s counted entry executions reach it, lines 149–155, 205–211, 222–230.

### 101v2

**Registry text checked.** The long statement holds. “Rising” means the close strictly exceeds the preceding close. RSI uses period 14 and smoothing 1, and volume is compared with the preceding bar’s volume (lines 74–80, 118–133, 305–315). The short statement holds, with both RSI endpoints excluded. The short close must be below both current VWAP and the previous close, while volume must still exceed the same multiple. [Strategy101v2Optimized.cs, lines 317–325](/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy101v2Optimized.cs:317)

**Entry rule.** On a 90-minute close with `BarsRequiredToTrade` (60) prior bars, longs need the fast EMA above the medium EMA above the slow EMA, using `EMA8Period` (8), `EMA21Period` (21) and `EMA55Period` (55). The close must exceed current VWAP and the close `MomentumLookbackBars` (1) bar ago. RSI with `RSIPeriod` (14) and `RsiSmooth` (1) must lie strictly between `LongRsiLower` (40) and `LongRsiUpper` (70). Shorts reverse the EMA and close comparisons and require RSI strictly between `ShortRsiLower` (30) and `ShortRsiUpper` (60). Both need volume strictly above `VolumeThreshold` (1.2) times volume `VolumeLookbackBars` (1) bar ago. With `TradeDirection` (Both), the class sends a market order for `DefaultQuantity` (1) at that close if flat and at least `MinTimeBetweenTrades` (15) minutes past any prior entry submission. Platform hours are 09:30:00 through 15:50:00 inclusive, using `SessionStartHour` (9), `SessionStartMinute` (30), `SessionStartSecond` (0), `SessionEndHour` (15), `SessionEndMinute` (50) and `SessionEndSecond` (0). Before checking hours it blocks entries and flattens any position at `MaxDailyTrades` (4) submissions, `MaxConsecutiveLosses` (3) consecutive losses, realized daily loss of at least `DailyLossLimit` ($600), drawdown from peak realized strategy profit of at least `TrailingDrawdownLimit` ($2,000), or positive daily profit exceeding `ConsistencyTarget` (40%) of positive cumulative profit. Daily counts and profit reset by calendar date, with no weekday, week or back-test-only filter. From the signal close, `RiskPerTradePoints` (10) sets a ten-point stop and `RewardToRiskRatio` (2) a 20-point target, with session-close exit set ten minutes early. In hours, a favorable close at least ten points from the fill moves the stop to breakeven (`TrailingStopTrigger` (1)), and beyond ten it can tighten to 7.5 points behind the close (`TrailingStopDistance` (0.75)). The class tracks `largestDailyProfit` without using it in a trading decision.

**Line evidence.**

- Reference chart and settings — `registry.json` lines 1013–1045. Bar close, 60 prior bars and lookback guard — source lines 79–84, 98, 142–157, 283–286. The “first bar” initialization comment at line 148 means the first bar past the warm-up guard.
- EMA order, current VWAP, strict RSI bands, prior close and volume comparisons — lines 74–80, 118–133, 305–325.
- Flat-only entries, permitted directions, cooldown and one-contract market submission — lines 115–124, 180–189, 277–302, 328–342, 348–362. Submission starts the clock and uses a daily slot.
- Inclusive platform hours and absence of weekday, week or historical-only gates — lines 68–73, 142–189, 268–286. Leaving the window suspends stop adjustments and entry checks without itself sending an exit.
- Halt before hours, including flattening if the fourth submitted trade is still open at the next check — lines 166–178, 203–265, 341–342, 361–362, 429–437.
- Calendar-date reset and realized P&L — lines 150–164, 192–198, 443–478. A qualifying filled exit to flat books signed price change × quantity × instrument point value. A breakeven or winning exit resets the losing streak. The strategy peak and cumulative profit persist across dates.
- Initial bracket from the signal close, subsequent breakeven and tightening trail from the actual fill, session-close exit — lines 84–88, 328–357, 380–425, 443–458.
- `largestDailyProfit` is updated on fills but absent from the halt tests. `tradingHalted` suppresses repeat messages while the class reevaluates the conditions — lines 47–48, 203–265, 480–484.

**Settings the first grid varies, and what each one moves.**

- `RiskPerTradePoints` (NQ 10, 25 points, ES fixed at 5) — exit only in the order logic. Scales the initial stop, target, breakeven trigger and trailing distance, lines 330–337, 350–357, 382–400, 407–424.
- `RewardToRiskRatio` (1, 2, 3) — exit only. Multiplies the risk distance to set the target from the signal close, lines 330–337, 350–357.
- `DailyLossLimit` (NQ $400, $600, ES $250, $500) — both. A booked daily loss at or beyond the limit blocks entry and calls for an exit if a position remains open, lines 166–174, 217–226, 460–471.
- `TrailingStopTrigger` (0.5, 1 risk distance) — exit only. Reaching the trigger allows breakeven, and strictly exceeding it allows a tighter trailing stop, lines 382–400, 407–424.
- `TrailingStopDistance` (0.75, 1.25 risk distances) — exit only. Sets the gap behind the close for a trailing adjustment that improves the existing stop, lines 393–401, 417–425.
- `SessionStartHour` (7, 9) — both. Moves the inclusive start to 07:30 or 09:30 for entries and bar-close stop adjustments, lines 68–70, 176–189, 268–275.
- `SessionEndHour` (13, 15) — both. Moves the inclusive end to 13:50 or 15:50 for entries and bar-close stop adjustments, lines 71–73, 176–189, 268–275.
- `LongRsiLower` (25, 40, 55) — entries. Current RSI must strictly exceed this floor for a long, lines 305–315.
- `ShortRsiUpper` (45, 60, 75) — entries. Current RSI must be strictly below this ceiling for a short, lines 317–325.

### 120aEnhJuly

**Registry text checked.** The flat, long-only, same-date crossing rule holds, including the strict previous-time and inclusive current-time comparisons. “Once” means at most one submission per calendar date. The class records the date when it sends the order. The source does not establish “CT.” It compares the two bar timestamps directly and specifies no time zone or conversion. [Strategy120aEnhOptimized.cs, lines 71–101](/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy120aEnhOptimized.cs:71)

**Entry rule.** On the 60-minute chart, the class checks the close once there is one earlier bar, even with `BarsRequiredToTrade` (0). With `EnableLong` (true), it must be flat, and the two consecutive bar timestamps must fall on the same calendar date. The previous timestamp must be strictly before 08:30:00 and the current timestamp at or after it, using `EntryHour` (8), `EntryMinute` (30) and `EntrySecond` (0) on the bar clock. There is no separate end time. A later close qualifies only if its immediate predecessor was before the threshold. If the date is unused, the class sets protection, sends a market buy for `DefaultQuantity` (1) at that close and marks the date used on submission. No weekday, week, loss, profit or back-test-only gate applies. With fewer than `AtrPeriod` (14) prior bars, the stop and target are `FallbackStopTicks` (640) and `FallbackTargetTicks` (240) ticks from entry. From bar index 14 onward, their prices are the signal close minus `StopAtrMult` (4) times current ATR(14) and plus `TargetAtrMult` (1.5) times that ATR, each rounded to a tick, with the session-close exit set 30 seconds early under either bracket. The bar logic never reads `MaxBarsInTrade` (5), `EnableShort` (false), `EnableRegimeFilter` (false) or `RegimeEmaPeriod` (50), so it implements no five-bar exit, short entry or EMA test.

**Line evidence.**

- Reference chart and settings — `registry.json` lines 1155–1171. Bar-close calculation, zero configured warm-up and one required prior bar — source lines 31–32, 71–74.
- Long enabled, flat, unused calendar date, same-date pair and precise clock crossing — lines 27, 55–58, 66–67, 73–84. These gates contain no time-zone conversion, separate end time, weekday, week, P&L or historical-state test.
- Bracket before one-contract market submission, date consumed on submission — lines 19, 38–41, 86–101.
- Early fixed-tick bracket, then current ATR and tick-rounded prices from the signal close — lines 51–53, 59–60, 66, 86–98.
- Session-close exit and no trailing or other in-position bar exit — lines 42–43, 71–76, 86–101.
- Unused time-in-trade, short and regime settings — lines 54–62, 71–101, 125–128, 144–146, 158–165.

**Settings the first grid varies, and what each one moves.**

- `AtrPeriod` (8, 14, 20) — exit only. Changes both the ATR period and the bar index at which ATR prices replace fixed-tick protection. Entries can occur during the fallback period, lines 66, 73–89, 93–100.
- `StopAtrMult` (2, 3, 4, 5, 6) — exit only. Sets how many current ATRs below the signal close the tick-rounded stop sits once ATR protection applies, lines 93–96.
- `TargetAtrMult` (0.75, 1.5, 2.25) — exit only. Sets how many current ATRs above the signal close the tick-rounded target sits once ATR protection applies, lines 93–97.
- `EntryHour` (7, 8, 9) — entries. Moves the same-date crossing threshold to 07:30, 08:30 or 09:30 on the bar clock, lines 27, 55–56, 78–84.
- `FallbackStopTicks` (NQ 320, 640, 960 ticks, ES 64, 128, 192) — exit only. Sets the stop distance for entries before the ATR switch, lines 86–89.
- `FallbackTargetTicks` (NQ 120, 240, 360 ticks, ES 24, 48, 72) — exit only. Sets the target distance for entries before the ATR switch, lines 86–89.

<!-- report of session c: 3 Enhanced (February), 3 Enhanced (July), 120a (June), 131 -->

### 3EnhFeb

**Registry text checked.** The PFE statement holds. The class tests whether close-based PFE(14,10) rises and assigns every other reading to the short side (lines 42, 61–62, 107, 208–215). The session statement holds for the order of the directional windows. Their six boundaries are configurable, and the class tests the bar timestamp directly. Central time therefore requires bars timestamped in Central time. Session permission is also subject to the position, daily limits and historical suppression rule (lines 69, 90–95, 211–243). [Strategy3EnhancedOptimized.cs](/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy3EnhancedOptimized.cs:206)

**Entry rule.** After `BarsRequiredToTrade` (20) prior bars, each 88-minute primary close signals long if close-based PFE, `PFEPeriod` (14) and `PFESmoothing` (10), exceeds its previous value, otherwise short. With `UseSessionFilter` (true), bar time permits longs from `SessionStartTime` (02:00), shorts from `FirstShortStartTime` (04:00), both from `BothDirectionsStartTime` (08:30), longs from `SecondLongStartTime` (12:00), and shorts from `SecondShortStartTime` (14:00) until `SessionEndTime` (16:00), each start included and end excluded. `MaxDailyTrades` (20) caps executed entry orders per calendar date. Realized net P&L at or below minus `DailyLossLimit` ($1,000) halts entries for that date. In real time, `UseWinStreakPause` (true) blocks entries after `WinStreakPauseAfter` (3) consecutive winners. A nonwinner or new date resets the streak. No profit ceiling, weekday or week filter applies. In a back-test, a permitted bar that records a reversal exit and opens and stops the opposite trade can block the current signal side. Price must pass the old target, and either reach the old stop or leave the old target at or beyond the new stop in the old trade’s profit direction. Suppression clears on another side’s entry submission or a new date. From flat or opposite, the qualifying close sends a market order for `DefaultQuantity` (unspecified). Reversal, the `UseStopLoss` (true) stop of `StopLossTicks` (40), the `UseTakeProfit` (true) target of `TakeProfitTicks` (80), or the session exit 30 seconds before close ends the trade, without trailing. Bar logic ignores `UseVolExpansionFilter` (false), `VolExpansionThreshold` (1.3), `UseThinAirFilter` (false), `ThinAirPriceMoveMult` (1.2), `ThinAirVolumeRatio` (0.8), `UseTrendCompression` (false), `TrendCompPFEMin` (0.5), `TrendCompATRMax` (1.0), `UseStopCascade` (false), `CascadeBarRangeMult` (2.0), `CascadeRetracementMin` (0.5), `ShowSessionBackground` (true), `ShowVolRegimeOnBars` (true), `ShowEntryArrows` (true), `ShowStatusOverlay` (true), `ShowColorLegend` (true) and `ShowBarLabels` (true).

**Line evidence.**

- Reference chart interval — `registry.json` lines 1260, 1297. Primary bar close, 20 prior bars, PFE input, periods and direction — source lines 42, 56, 61–62, 107, 206–215.
- Six bar-time boundaries, permitted sides and endpoint comparisons — lines 69, 90–95, 211–218, 231–243.
- Calendar reset and executed-entry count, ignoring repeat executions of the last counted order — lines 22–23, 121–145, 218–222.
- Realized net loss, prior-date baseline adjustment and latched halt — lines 58, 121–131, 148–167, 180–183, 218–222.
- Real-time wins, nonwinner reset and three-win gate — lines 81–82, 129–131, 169–171, 218–222. No profit ceiling, weekday or week gate — lines 180–183, 206–243.
- Historical reversal and opposite same-bar stop, with the target enabled and the current side permitted — lines 148–155, 169–177, 185–192.
- Tick-rounded extremes must pass the old target strictly. The additional test is an old-stop touch or penetration, or an old target at or above the new stop for an old long, at or below for an old short — lines 189–203.
- Current signal side blocked in historical processing and cleared on submission or date change — lines 121–131, 201–203, 218–228.
- Market entry or reversal, same-side skip and unspecified numeric size — lines 42–44, 59, 218–228. Fixed stop, target, session-close exit and no trailing adjustment — lines 45–46, 63–66, 97–103, 206–228.
- Unused regime and chart settings — lines 70–80, 83–88, 299–372. The trade logic is at lines 121–243.

**Settings the first grid varies, and what each one moves.**

- `StopLossTicks` — **Both.** Sets the stop distance and tests whether the old stop was reachable before suppressing a historical entry. NQ 40/80/120 ticks, ES 8/16/24 ticks (lines 100–101, 199–203, 218–222).
- `TakeProfitTicks` — **Both.** Sets the target distance and the old target used in both historical price comparisons. NQ 80/160 ticks, ES 16/32 ticks (lines 102–103, 191–203, 218–222).
- `MaxDailyTrades` — **Entries, including reversals.** Blocks the next order when the executed-entry count reaches 3 or 20 (lines 126–127, 134–145, 218–228).
- `DailyLossLimit` — **Entries, including reversals.** Moves the realized-loss threshold that latches the date’s entry halt. NQ $500/$1,000, ES $250/$500 (lines 126–129, 180–183, 218–228).
- `SessionStartTime` — **Entries, including reversals.** Opens the first long-only interval at 01:00 or 02:00 (lines 215–219, 231–236).
- `FirstShortStartTime` — **Entries, including reversals.** Switches from longs to shorts at 04:00 or 05:00 (lines 215–219, 235–238).
- `BothDirectionsStartTime` — **Entries, including reversals.** Admits longs alongside shorts from 07:30 or 08:30 (lines 215–219, 237–240).
- `SecondLongStartTime` — **Entries, including reversals.** Switches from both sides to longs at 11:00 or 12:00 (lines 215–219, 239–242).
- `SecondShortStartTime` — **Entries, including reversals.** Switches from longs to shorts at 13:00 or 14:00 (lines 215–219, 241–243).
- `SessionEndTime` — **Entries, including reversals.** Blocks both sides starting at 15:00 or 16:00. Reaching this cutoff sends no exit order (lines 215–228, 231–234).

### 3EnhJuly

**Registry text checked.** The first statement holds. The class tests close-based PFE(14,10) on eligible primary bar closes, and equality takes the short branch (lines 28, 42, 56–57, 75, 79–99). The reversal statement also holds. An eligible opposite signal sends a managed entry against the held position. Outside the window, the class returns before either order call, even with `FlattenAtWindowEnd` enabled (lines 84–108, 125–127). [Strategy3EnhJulyOptimized.cs](/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy3EnhJulyOptimized.cs:79)

**Entry rule.** At each 32-minute primary bar close with `BarsRequiredToTrade` (20) prior bars, the class compares close-based PFE, using `PFEPeriod` (14) and `PFESmoothing` (10), with its value one bar earlier. A strictly higher reading signals long. An equal or lower reading signals short. With `EnableTimeFilter` (true), the bar timestamp must fall from `StartTime` (01:00) inclusive to `EndTime` (01:30) exclusive. With `Direction` (Both), the qualifying close sends a market order for `Quantity` (1) contract from flat or reverses an opposite position. A signal on the held side sends no order. There is no daily trade cap, daily loss or profit limit, weekday or week filter, or back-test-only entry test. With `UseStopLoss` (false) and `UseTakeProfit` (false), `StopLossTicks` (40) and `TakeProfitTicks` (80) are inactive. A trade ends by an eligible reversal or the session-close exit configured for 30 seconds before close, with no trailing stop. The bar logic never reads `FlattenAtWindowEnd` (true), so the position can stay open past 01:30, and the entry calls use `Quantity` rather than the separately initialized `DefaultQuantity` (1).

**Line evidence.**

- Reference chart interval — `registry.json` lines 1440, 1455. Primary bar close and warm-up — source lines 28, 42, 79–82.
- PFE input and periods, strict rise versus equal or lower — lines 56–57, 73–75, 91–99.
- Bar timestamp and half-open window — lines 46–49, 84–89, 103–109.
- Both sides, explicit one-contract market orders, same-side skip and reversal — lines 29–30, 50–51, 91–99.
- No daily, calendar or historical entry gate — lines 79–109. Disabled brackets, no trail and independent session-close exit — lines 31–32, 52–55, 59–71, 79–101.
- Window-end flag retained but unread, and quantity actually passed — lines 44–50, 84–99, 125–127.

**Settings the first grid varies, and what each one moves.**

- `StartTime` — **Entries, including reversals.** Moves the inclusive opening to 01:00/05:00/09:00/13:00/17:00/21:00. A start later than the end wraps across midnight (lines 84–99, 103–109).
- `EndTime` — **Entries, including reversals.** Moves the exclusive cutoff to 01:30/06:30/11:30/16:30/21:30. The outside-window branch sends no exit (lines 84–99, 103–109).
- `UseStopLoss` — **Exit only.** False/true controls whether configuration installs a stop for each entry side (lines 59–65).
- `StopLossTicks` — **Exit only.** Sets the enabled stop’s distance. NQ 40/120/200 ticks, ES 8/24/40 ticks (lines 61–65).
- `UseTakeProfit` — **Exit only.** False/true controls whether configuration installs a target for each entry side (lines 67–71).
- `TakeProfitTicks` — **Exit only.** Sets the enabled target’s distance. NQ 80/240/400 ticks, ES 16/48/80 ticks (lines 67–71).

### 120aJune

**Registry text checked.** The first statement holds for the clock threshold, flat position and unused calendar date. The source compares the current bar’s own timestamp with 08:30:00, so the Central designation depends on the bar clock. It records the date on submission (lines 27, 31, 45–55, 63–72, 85–86). The evening statement holds if that calendar date is unused. A new trading session by itself does not renew eligibility, and the class never tests whether an earlier close crossed the threshold (lines 65–72, 85–86). [Strategy120aOptimized.cs](/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy120aOptimized.cs:63)

**Entry rule.** With `BarsRequiredToTrade` (0), the first 60-minute bar can qualify. With `EnableLong` (true), the class buys from flat on the first eligible close at or after 08:30:00 by the bar clock, set by `EntryHour` (8), `EntryMinute` (30) and `EntrySecond` (0). There is no upper time cutoff within that calendar date and no comparison with the previous close. An evening bar qualifies if the date is still unused. The class sets the stop and target, sends the `BuyOpen` market order on that close, and immediately consumes the date’s one entry. The order uses the configured strategy quantity, whose numeric value the source does not specify. There is no short entry, reversal, daily P&L limit, weekday or week filter, or historical-only entry gate. For bar indices 0 through 13, the stop is `FallbackStopTicks` (640) ticks below entry and the target is `FallbackTargetTicks` (240) ticks above entry. From index 14, the class uses signal-bar ATR with `AtrPeriod` (14), placing the stop `StopAtrMult` (4.0) times ATR below the signal close and the target `TargetAtrMult` (1.5) times ATR above it, both rounded to tick prices. Either bracket order or the session-close exit configured for 30 seconds before close ends the trade, with no trailing stop or signal exit.

**Line evidence.**

- Reference chart interval — `registry.json` lines 1546, 1558. Bar-close calculation and zero prior bars required — source lines 31, 45, 63–66.
- Long enabled, flat, inclusive threshold on the current timestamp — lines 27, 48–55, 65–70.
- Unused calendar date, evening eligibility, no prior-bar crossing or upper cutoff — lines 21, 65–72, 85–86.
- Bracket set before market submission, no explicit quantity, date consumed at submission — lines 74–86.
- No short, reversal, additional calendar or P&L gate, or historical-only entry branch — lines 63–87.
- Early fixed-tick bracket and later current-bar ATR prices measured from the signal close — lines 50–54, 57–60, 74–84.
- Session-close exit, no trail or signal exit — lines 34–35, 63–87.

**Settings the first grid varies, and what each one moves.**

- `EntryHour` — **Entries.** Moves the inclusive clock threshold to 07:30, 08:30 or 09:30 (line 69).
- `AtrPeriod` — **Exit only.** Changes the ATR length and the first bar index that uses ATR prices in place of the fixed-tick bracket. Values are 8/14/20, and all three allow entries during warm-up (lines 59, 65–85).
- `StopAtrMult` — **Exit only.** Sets the ATR distance subtracted from the signal close for the stop. Values are 2/3/4/5/6 (lines 79–83).
- `TargetAtrMult` — **Exit only.** Sets the ATR distance added to the signal close for the target. Values are 0.75/1.5/2.25 (lines 79–84).
- `FallbackStopTicks` — **Exit only.** Sets the stop distance before the ATR switch. NQ 320/640/960 ticks, ES 64/128/192 ticks (lines 74–77).
- `FallbackTargetTicks` — **Exit only.** Sets the target distance before the ATR switch. NQ 120/240/360 ticks, ES 24/48/72 ticks (lines 74–78).

### 131

**Registry text checked.** The long statement holds. Force, the MACD line and ADX are read one chart bar back. The slopes and close change compare that bar with two chart bars back. The opposite change comes from the two most recent *earlier in-window* closes and survives gaps between windows and sessions (lines 86–112, 119–158). The short statement holds. All five directional level, slope and close-change tests turn strictly negative, the stored window change must be strictly positive, and the same inclusive ADX gate applies. Either entry requires flat (lines 137–167). [Strategy131Optimized.cs](/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/opt/review/alpha_notes/bundle/src/Strategy131Optimized.cs:117)

**Entry rule.** After `BarsRequiredToTrade` (40) prior bars, a five-minute close can trigger entry from flat. With `EnableTimeFilter` (true), bar time must fall from `StartTime` (21:30) inclusive to `EndTime` (01:30) exclusive across midnight. Force is an EMA with `ForcePeriod` (14) of each bar’s volume times its close change over `ForceChangeBars` (1) bar. MACD uses `MacdFast` (12), `MacdSlow` (26) and `MacdSignal` (9). For a long, previous-bar Force and MACD must exceed `ForceLevelThreshold` (0) and `MacdLevelThreshold` (0), respectively. Their increases from `SlopeComparisonBarsAgo` (2) bars back to the previous bar must exceed `ForceSlopeThreshold` (0) and `MacdSlopeThreshold` (0), and the close’s increase must exceed `ImpulseThresholdPoints` (0). With `RequireOppositeDelta` (true), the newer minus the older of the last two earlier in-window closes must be below minus `OppositeDeltaThresholdPoints` (0). That history carries across sessions. Shorts reverse these strict comparisons. Neither side qualifies when both prior chart bars are in-window. Both need previous-bar ADX, `AdxPeriod` (14), at least `AdxThreshold` (30). With `Direction` (Both), the qualifying close sends a market order for `Quantity` (1) contract, without a daily cap, P&L limit, weekday, week or back-test-only filter. The stop starts `InitialStopTicks` (200) ticks from fill and, once a close gains at least `TrailTriggerTicks` (200) ticks, ratchets `TrailDistanceTicks` (200) ticks behind the best high for longs or low for shorts, rounded to a tick. Either adverse slope beyond `ForceReversalThreshold` (0) or `MacdReversalThreshold` (0), the first outside close following an inside bar with `FlattenAtWindowEnd` (true), or the 30-second session-close exit also closes the trade, without a target or same-bar reversal.

**Line evidence.**

- Reference chart interval — `registry.json` lines 1639, 1668. Bar-close calculation, warm-up and flat requirement — source lines 60, 74, 134–148.
- Overnight window, inclusive start and exclusive end — lines 77–80, 122, 171–179.
- Volume-weighted close change on each bar, Force EMA, MACD and ADX periods — lines 86–95, 105–110, 119–120.
- Prior-bar levels, slopes and close impulse against two bars back, with strict mirrored comparisons — lines 94–101, 137–139, 150–164.
- Earlier in-window change saved before the current close updates it, carried across sessions, initially zero — lines 111–112, 122–132, 155, 164.
- When both prior bars are in-window, the ordinary and stored close changes coincide but must have opposite signs — lines 122–132, 150–155, 160–164.
- Inclusive prior ADX, both directions, one-contract market order, no daily, calendar or historical entry gate — lines 81–92, 134–167, 171–179.
- Initial stop from fill, favorable close arms the trail, best extreme includes bars before arming, rounded stop only tightens — lines 157–158, 166–167, 199–224.
- Either strictly adverse slope exits even outside the window. The inside-to-outside exit takes priority if both fire, and managing an open trade returns before entry — lines 137–147, 182–196. Session-close exit and no target — lines 63–64, 150–168, 182–225.

**Settings the first grid varies, and what each one moves.**

- `StartTime` — **Both.** The 08:30/21:30 start changes current-bar eligibility, which closes feed the stored change, and the inside/outside test used for a window exit. Equal start and end admit all hours (lines 122–132, 146–148, 171–179, 186–196).
- `EndTime` — **Both.** The 01:30/08:30/15:30 end changes the exclusive entry cutoff, accepted close history and first outside bar eligible for a window exit (lines 122–132, 146–148, 171–179, 186–196).
- `FlattenAtWindowEnd` — **Exit only.** False/true controls the market exit on an inside-to-outside transition. The clock still gates entries (lines 146–148, 185–196).
- `InitialStopTicks` — **Exit only.** Sets the entry stop and the starting stop price against which later tightening is measured. NQ 100/200/300 ticks, ES 20/40/60 ticks (lines 157, 166, 199–207, 218–224).
- `TrailTriggerTicks` — **Exit only.** Sets the minimum favorable close-to-fill gain that arms the trail, inclusive. NQ 100/200 ticks, ES 20/40 ticks (lines 199–200, 213–216).
- `TrailDistanceTicks` — **Exit only.** Sets the distance from the best tracked high or low to the proposed stop. NQ 100/200 ticks, ES 20/40 ticks (lines 205–211, 218–224).
- `ForceChangeBars` — **Both.** A lookback of 1 or 2 changes raw Force, its smoothed level and slope for entry, and the Force slope used for reversal exits (lines 107–108, 119–120, 137–142, 151–162, 187–190).
- `SlopeComparisonBarsAgo` — **Both.** Comparing one bar back with 2 or 3 bars back changes the Force slope, MACD slope and close impulse for entry, and both slopes for exit. The warm-up maximum still resolves to 40 at either grid value (lines 74, 134–142, 150–164, 187–190).
