# Readings registered before replay

All bar signals use Close as the MACD input and standard NT8 OHLC-based Wilder ADX. Periods and threshold come from the panel and 2021 post. The primary clock reading follows the Enhanced filter toggle, which is off in all three recorded runs. The old clock gate is a separate reading of the 2021 post.

## Entry and position

| ID | Fixed reading | Basis |
|---|---|---|
| E1 | MACD crosses Avg on the just-closed bar. ADX is strictly above 25 and strictly above its value two bars earlier. All hours. Managed opposing signal reverses. | 2021 description lines 49–67, June 2026 lines 84–86 and 125–149, and panel. Reversal is the existing Mode4 interpretation and matches the observed close-position/opposite-entry pairing. |
| E2 | Same as E1, with a cross within the last two bars, including a cross on the preceding bar even if the other direction crosses on the current bar. Long condition is evaluated first as in Mode4. | Open Strategy5 uses native CrossAbove/CrossBelow with lookback 2 for family entries. |
| E3 | Same as E1, with the existing Mode4 comparison of current and two-bars-ago MACD-minus-Avg signs. | Existing Mode4 source lines 151–167. |
| E4 | Same as E1, with ADX above the immediately previous bar's ADX. | June post lines 125–149 says “rising”. A one-bar rise is a plain alternate reading. |
| E5 | Same as E1, with ADX higher on each of the last two comparisons. | Alternate reading of a rising ADX over two bars. |
| E6 | Same as E1, with ADX threshold only. | Ablation to isolate the published ADX rising condition. |
| E7 | Same as E1, restricting signal close to 02:00 inclusive–15:00 exclusive on the platform clock. | Original post lines 55 and 63, with the same window policy as Mode4. |
| E8 | Same as E1, requiring a flat position before either entry. | Alternate position policy to verify the role of managed reversals. |
| E9 | Same as E1, with the immediately preceding MACD vs Avg equality qualifying as a cross into a strict current sign. | Alternate crossing convention for ties. |
| E10 | A two-bar cross lookback and ADX above the immediately previous bar's ADX. Other logic from E1. | Joint ambiguity in “crosses” and “rising”. |

Signal scoring uses the last exit bar as the start of the next search. At a Close position exit, a reversal candidate can use the signal bar just before that exit while the old position is still open. Additional scoring checks the raw signal hit at each keyed entry and scans the entire preceding trade for premature opposite signals. The first 300 local bars are excluded from conditional tests so that indicator seed and window boundary transients cannot drive the choice.

## Fill and bracket

The panel applies 2-tick slippage to market and stop market orders, requires penetration for target limits and enables exit on session close. The supplied method gives next-bar open execution at the bar's end stamp, and supports brackets on the entry bar. Evaluate prices in integer NQ ticks.

| Axis | Fixed readings |
|---|---|
| Bracket base | Executed entry price (CalculationMode.Ticks) or signal bar close (CalculationMode.Price). |
| Both bracket sides reachable | Stop first, target first, open nearer low/high first with a tie resolved stop first, or candle direction (open-low-high on up bars, open-high-low on down bars) as a competing OHLC path. Open gaps take priority before intrabar tests. |
| Stop slippage | Full two ticks or two ticks clipped to the bar's available extreme. Test on gaps as well. |
| Limits | Strict penetration from the panel or touch as an ablation. |
| Session-close liquidation | Last bar close with adverse slippage (provided method) or with slippage clipped to the bar extreme as for market orders. |
| Reversal liquidation | Separate market leg at next bar open with adverse slippage, or at the opposite entry's execution price if both use the same open-side market fill. |
| Existing bracket on a reversal fill bar | Pending reversal market order wins at the open, or an already marketable bracket wins at the open. An intrabar touch away from the open occurs after the reversal. |
| Re-entry on a protective exit bar | The protective order has already closed the position when OnBarUpdate evaluates the bar, or a new signal skips the entire exit bar. |

Use the oracle's recorded entries and score predicted exit bar, name and price jointly. Free-running replay applies the chosen combination with the recorded defaults and no oracle position state.

## Follow-up to the bracket replay

The two simulated-only 5-minute entries are both immediately after a managed reversal and a protective exit of the replacement position on that same reversal-fill bar. Before rescoring, fix these interpretations against X8, the clipped session-close model:

| ID | Fixed reading |
|---|---|
| X12 | Skip sending a new entry from a bar on which a managed reversal opened a new position and that replacement closed on the same bar. |
| X13 | Skip sending an entry from every reversal-fill bar, even when the replacement position is still open. |
| X14 | Same as X12, for a same-bar stop loss specifically. |

For performance excursions, test the loss/gain from the two fills plus the full high/low of bars during the position, with these choices for the terminal bar: never include its high/low (M1), include it for every exit (M2), include it only on the session close (M3), or include it only for an exit after the entry bar (M4). These are reporting calculations and never affect entry, exit or P&L.
