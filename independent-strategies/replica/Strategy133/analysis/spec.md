# Fixed candidate readings

The release post withholds mechanics. Panel language supplies the features, named signals constrain the mechanics, and bar comparisons score structural interpretations. Parameters originate in the supplied panel, including the target's only available 40 input. All arithmetic is in exchange ticks except the time gate.

## Round 1

- Bollinger = close SMA(20) ± 1.5 population standard deviations. Test outer band penetration by close or by wick, either as a level or a fresh crossing, and optionally as a return inside or whole bar outside. A downside event is long; an upside event is short. Where one bar touches both bands, score both deterministic priorities, if relevant.
- Ice bandwidth candidates: full window minimum-to-maximum percentage, width versus lookback maximum, width versus lookback average, and per-bar ranks. Record ungated as the 100% always-ice baseline. Test absolute width or relative width (bandwidth / middle) for the average interpretation. Panel floor is one qualifying bar.
- Limit candidates: offset four ticks from close, triggering band, triggering extreme, or prior close. The offset may improve price or make the limit marketable. Test rounded tick, floor/ceil for the winning source if necessary. Limit orders require strict trade-through. Baseline lifetime is one bar, matching managed-order expiry if unrenewed. ReentryBars may be entry validity or exit cooldown; score these as separate meanings.
- TradingStartTime = 21:45 and TradingEndTime = 00:00. Test exact HHMMSS crossing-midnight interval or an inclusive HHMM end minute. Evaluate the time on submission. Also test the initial schedule boundary with minute bars labeled at exactly 21:45 and 00:00.
- Stops 16 ticks from fill; target alternatives are 40 ticks from fill or Target1Pct of the distance to the middle/opposite band. Use the fixed tick brackets for the primary conditional exit model, with open improvement/gap handling. Score alternative stop/target priority policies and whether bracket orders are active on entry-bar fills.
- Short mid-band exit if low or close reaches the center (long if high or close reaches it). Evaluate at bar close and fill next open. Explicit Flatten may apply if outside the permitted night window as well as when reaching the 15:00 time. Test exact midnight and inclusive minute, comparing exit signal bars.

## Round 2

An entry can follow a bar whose wick falls just inside the Bollinger band. The panel's LimitOffsetTicks can also be read as the distance from the band that counts as reaching the band. Test raw Bollinger levels plus four-tick proximity, rounded-band proximity, and band levels one bar back. Apply the proximity to the outer-band close or wick, with level and crossing versions. Include a next-open market fill baseline because most observed entries fill at that price, and distinguish the fill from the independent question of whether the offset defines proximity. A two-bar lifetime tests the reading that ReentryBars names the permitted pause between placing a limit order and returning to entry evaluation.

## Conditional exit readings

- Use the standard fill model with a virtual path toward the closer extreme first, or its reverse. Also test always stop first, always target first, and close direction as a proxy for path. Test whether a bracket is active on the fill bar and whether a limit target must trade through. Market orders submitted on the previous close fill at the open. Test market orders before and after the standing bracket when signals coincide, and Flatten before or after the mid-band close test. The same entry and exit stamp can disambiguate bracket order without waiting for the next bar. If a limit entry fills inside the bar, the virtual path begins bracket evaluation at the fill location.

## Round 3

In both oracles the leading trigger is the current wick within four ticks of the raw band and the next-open fill. Its early predictions occur immediately after the preceding exit and the examples checked are MidBandExit fills. Test allowing entries on all exit bars versus resuming on the next bar after MidBandExit, either named market exit, or following a two-bar discretionary pause. Keep immediate re-entry after bracket fills. Treat duplicate timestamps by price compatibility and trade order rather than always using the first matching bar.

Known Standard fill semantics allow price improvement through a standing limit. For open gaps through the standing profit target, test the next open, the target outright, and clipping the target to the bar's price range. Also compare a target crossed at the open taking priority over a queued market close, and a stop gap taking priority or yielding to the queued close. These are alternative order-processing readings.

For excursion fields, test fill/exit prices and completed-bar extremes from the entry bar through the bar before exit. Compare including the exit bar or excluding the entry bar as controls.

## Round 4

Test whether leading-trigger misses are resolved by (a) true exit-fill re-entry state, such as blocking a reversal on the exit bar or for ReentryBars, (b) the prior-only rolling maximum bandwidth, or (c) requiring that the bar close remains on the origin side of the middle. Report which predictors hold on hits as well as misses to avoid assuming a diagnostic correlation is a rule.

## Round 5

If a bar falls within four ticks of both outer Bollinger bands, its two directions conflict. Score ignoring the conflicting bar versus either priority. Examine whether a reversal signal just after a winning exit was already armed on the prior bar, and test blocking a continuously active reversal until its band is clear. Also test suppression when the prior trade's exit was a target that preempted a market-exit instruction. All are state interpretations of ReentryBars and the competing band signals.

## Round 6

With dual-band bars skipped, the remaining early candidates often run in the opposite direction until an entry in the previous direction or the next evening window. A discretionary exit can share its execution bar with a standing target or stop that the bar range reaches. Test whether this overlap causes a persistent side restriction, clearing on an entry in the original direction or when the trading window closes. Test target overlap, stop overlap, either bracket, and unconditional discretionary exit. Distinguish one-bar suppression and persistence. A queued mid exit displaced by a target gap qualifies as a competing exit for this test.

## Round 7

A target overlap alone delays some otherwise matching entries. Test arming the direction restriction only when the overlap bar also presents an opposite one-sided entry signal. This is the specific reading that an attempted opposing entry during the exit-order conflict creates the restriction. Compare arming on either opposite signal (including dual touches), or on any sole signal, and measure both datasets.

## End-to-end replay

Run the exact conditional candidate without feeding in any oracle positions. Verify excursion fields with completed bars and compare emitted 16-column exports, including hashes. Also run the baseline, dual-band skip alone, and unconditional target-overlap restriction so the effect of each chosen structural reading is visible in free replay.
