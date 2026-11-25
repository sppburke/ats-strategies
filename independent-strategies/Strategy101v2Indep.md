# Strategy101v2Indep

Independent NinjaTrader 8 source for the May 2026 Strategy 101v2 release, rebuilt from the
author's open `Strategy101.cs` plus the six documented v2 changes. It uses the standard NT8
EMA and RSI and the author's open VWAP indicator from the Strategy 101 package (`VWAPx.cs`, which
declares the class `VWAP`) — no keyed add-on. The class is new code; the author's
archived files are untouched.

## What is documented and what is chosen

| # | v2 change (2026-05-12 post, lines 93–112) | Status |
|---|---|---|
| 1 | Point value pulled live from `Instrument.MasterInstrument.PointValue` (NQ 20, MNQ 2, GC 100) instead of the hardcoded 20.0 field | **Documented verbatim.** Drives all three P&L-based controls: daily loss limit, consistency target, consecutive-loss counter. |
| 2 | `TradeDirection` parameter (Both / LongsOnly / ShortsOnly), default Both | **Documented.** |
| 3 | Short-trade P&L sign fix: v1 read the order name; auto stop/target names contain no Long/Short word, so shorts took the long-side math | **Documented.** v2 tracks the entry side at the entry fill. |
| 4 | `RiskPerTradePoints` applied as **points**, not ticks (v1's 10 on NQ was a 2.5-point stop) | **Documented.** At the defaults the stop is now 10 price points and the target 20 (reward-to-risk 2) from the signal bar's close, where the class places them when it submits the entry; the fill can differ from that close. |
| 5 | Trailing stop only tightens: compare against the tracked stop, not the entry price | **Documented.** v1 could loosen the trail on a pullback after a profitable run. |
| 6 | Risk halts work in backtest: internal strategy P&L + running peak replace the live account balance; trailing drawdown becomes the `TrailingDrawdownLimit` parameter, range $500–$10,000, default $2000 | **Documented.** |
| — | Entry confirmation itself (EMA 8/21/55 alignment, Close vs VWAP, RSI 40–70/30–60 band, volume > 1.2× prior bar, price up/down) | **Unchanged from v1** — the post describes v2 as a patch to v1's risk layer, and v1's original source is what defines the confirmation. |

### Assumptions I made (flagged, each testable)

- **Trigger math units.** v1's breakeven trigger `profitPoints >= RiskPerTradePoints *
  TrailingStopTrigger` divided by TickSize; v2's stop is in price points. I kept the trigger
  as `profit price >= RiskPerTradePoints * TrailingStopTrigger` (i.e. at defaults, breakeven
  fires at +10 points), which is the natural translation of v1's intent now that the parameter
  means points. A different reading (trigger in ticks) would fire breakeven at +2.5 points on NQ
  instead of +10.
- **P&L booking point.** A trade is booked when any closing execution leaves the position
  flat (stop, target, session-close exit or halt flatten). The quantity used is the
  execution's filled quantity.
- **Consistency target denominator.** The post says the check "prevents one outsized winning
  day from skewing the account profile"; v1's formula was `dailyPnL / (currentBalance -
  sessionStartBalance)`. v2 substitutes the strategy's cumulative P&L since session start. On
  a fresh backtest session the first winning trade yields a 100% ratio and halts the rest of
  the day (default ConsistencyTarget 40%); this is the faithful consequence of the formula,
  not a change I chose to soften. Live behaviour with a running balance was not compared.
- **`TradeDirection` gating** is applied after the signal checks, before order placement; it
  never affects an already-open position.
- The 9:30–15:50 **platform-time** entry gate is v1 behavior, unchanged. On a US-Central
  platform clock that is 10:30–16:50 ET; the author's published runs were on Central time.
- Recommended instruments per the post: NQ, ES, MNQ, MES, GC. Not built for HG.

## Compile and run

1. Copy `Strategy101v2Indep.cs` into `Documents\NinjaTrader 8\bin\Custom\Strategies\`.
2. Also copy the archive's open [`VWAPx.cs`](../downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/src/Indicators/VWAPx.cs)
   into `bin\Custom\Indicators\` (NinjaTrader 8 has no standard VWAP), then NinjaScript Editor → F5. Do not
   install it beside the keyed 101v2 package, whose own VWAP uses the same class name.
3. Set the platform time zone to **US Central** (portfolio convention) or Eastern and read
   the entry gate accordingly. Add it in Strategy Analyzer with Minute bars; the original
   backtests in the post optimized the bar period from 1–90 minutes on NQ.
4. Defaults reproduce v1's configuration plus the v2 fixes; `RiskPerTradePoints` is now in
   points, so a v1-era setting of 10 on NQ changes from a 2.5-point stop to a 10-point stop.
   That is the documented correction, not a regression.

## Independent test cases (specify expected outcomes)

Run each as a focused replay or a unit-style replay on a few bars; compare against the
expected column before comparing P&L.

| # | Test | Setup | Expected |
|---|---|---|---|
| T1 | Point value, long | GC (PointValue 100), long entry at 2000, stop hit at 1985 | Booked trade P&L = −1500 (15 points × 100). Daily loss limit 600 halts after this trade. On NQ the same 15 points would book −300 and would **not** halt. |
| T2 | Point value, short | MNQ (PointValue 2), short entry at 1000, target hit at 995 | Booked +10 (5 × 2). With the v1 bug this would have booked +100; with the v1 short-sign bug it would have booked −100. |
| T3 | Short sign | Any instrument, short entry at 100, stop hit at 103 (losing short) | Books negative P&L and increments the consecutive-loss counter. Under v1 the order name lacks "Short", the long-side math books (103−100)×qv×pointValue as a **win**. |
| T4 | Points vs ticks | NQ (tick 0.25), RiskPerTradePoints = 10 | Stop distance = 10 price points = 40 ticks, not 2.5 points. Target at R:R 2 = 20 points. |
| T5 | Trail tightens, long | Defaults (risk 10 points, trigger 1.0, distance 0.75). Long entry 100, stop 90; a close at 110 moves the stop to breakeven (100); a close at 115 trails it to 115 − 7.5 = 107.5; the next close pulls back to 112 | Tracked stop stays 107.5. Comparing against the entry price instead of the tracked stop (v1's rule, applied here with this class's 7.5-point distance) would move it back to 112 − 7.5 = 104.5: looser, though still above the entry. |
| T6 | Trail never loosens, short | Mirror of T5 for a short. | Tracked stop stays at the tightest level. |
| T7 | Trailing drawdown in backtest | No account balance available (historical processing); sequence of trades taking internal P&L from +$1500 peak to −$600 | Halt fires at peak − P&L ≥ 2000 (1500 → −500). The halt is observable in the trade log; v1's balance-based check never fires in a backtest. |
| T8 | Consistency target | Fresh session; one winning trade of +$500 on day 1 | dailyPnL/cumPnL = 100% > 40% → halt for the rest of day 1. Day 2 starts fresh: daily resets, cumulative does not. |
| T9 | Daily loss limit | Three losing trades totaling −$650 | Halt after the third; no new entries on that day; existing position flattened. |
| T10 | TradeDirection | Mode ShortsOnly on a long setup bar | No long entry; a short setup on the same bar still trades. |
| T11 | No reversal while in a position | Long open; a short setup forms (EMAs aligned down, close below VWAP, RSI in its short band, volume above 1.2× the prior bar, close down) | No short entry. While a position is open the class only manages it (breakeven, trail, stop and target); entries are checked only when flat. |
| T12 | Flat instrument state | VWAP flat and Close == VWAP (aboveVWAP false) | No entry: `Close[0] > vwap[0]` is a strict comparison. |

Verification status: **source inspection + specification + native compile (N) + historical replay (R).**
Compiled on NinjaTrader 8.1.7.2 (a7-max) and replayed on NQ 12-26, 01/01/2023–11/13/2026: the `trades.csv`
is **SHA-256-identical** to the keyed `Strategy101v2_LIC` at both Minute-30 (612 trades, −$9,485) and
Minute-90 (391 trades, +$9,150) — a trade-for-trade match. It was the first class in this folder to
reproduce its keyed build exactly (2026-11-23); it works because v2's entries are the open v1 source unchanged and its
exits are the six documented fixes. On these runs (both directions, one contract, historical fills) the
class matches the keyed build with the flagged readings of the trigger units and the consistency-target formula.
The direction gate's placement, partial-execution booking, other settings and live behaviour were not exercised. See [replay/RESULTS.md](replay/RESULTS.md).

**The 2025–2026 runs (2026-11-24).** On NQ 31- and 90-minute bars over 11/01/2025–11/13/2026 this class gives
160 and 120 trades, byte-identical to the keyed build re-run the same day on the Central clock. The keyed build's
2026-11-17 exports for those settings (224 and 81 trades) were taken amid the audit's Eastern-clock runs; their
readbacks do not record the time zone, so the Eastern clock is inferred from the timing and a one-hour shift in
the trades ([replay/RESULTS.md](replay/RESULTS.md)).

**The VWAP it was verified with (2026-11-24).** On the NinjaTrader box the name `VWAP` belongs to the keyed
101v2 package's own indicator (the audit renamed the open one to `VWAPx` so the keyed build could install), so
the native runs above bound to it. A test copy of this class calling the open indicator instead gives
byte-identical trades on all four settings: NQ 30 and 90 minutes over 2023–2026, and 31 and 90 minutes over
2025–2026. With the open `VWAPx.cs` installed as in step 2, the class is key-free and gives the same trades.
