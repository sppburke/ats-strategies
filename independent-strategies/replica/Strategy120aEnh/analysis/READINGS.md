# Fixed strategy readings

## Entry

The June post gives one trade per day, 60-minute bars and a platform-clock cash
open. The UI supplies the clock, side and risk controls. The following discrete
readings use those inputs without tuning the clock, ATR or risk multipliers.

| ID | Signal predicate at bar close, while flat and enabled |
|---|---|
| E1 | Solved June rule. Clock at or beyond entry time, one submission per calendar date. A submission on the last bar consumes that date. |
| E2 | Clock at or beyond entry time, one submission per exchange trading day. A submission on the last bar consumes that day. |
| E3 | First clock crossing. Previous bar's clock is strictly before the entry time and current clock is at or beyond it. One submission per calendar date. |
| E4 | As E3, but the previous bar must also belong to the current calendar date. |
| E5 | First crossing of today's absolute entry timestamp. Compare each bar's full timestamp with the entry time on the current bar's date. One submission per calendar date. |
| E6 | Clock at or beyond entry time, before the exchange's next session opens. One submission per calendar date. On the local 17:00–16:00 template, this admits the after-entry-time day segment. |
| E7 | Clock at or beyond entry time only when the current calendar date is the exchange trading date. One submission per exchange trading day. |
| E8 | Exact equality of bar clock and entry parameter. One submission per calendar date. |

E3 uses adjacent bar clocks even across session breaks. E4 adds a calendar-date
check. E5 allows an evening entry if it is the first bar of that calendar date
and the earlier bar is on a prior date. E6 and E7 are compared as alternate
readings of an intraday entry, using exchange session boundaries supplied by the
data specification. E8 checks the literal clock interpretation on end-labeled bars.

## Exit

All readings use the published-panel numbers, standard ATR from the comparison
bar data, session close with two ticks of market slippage, and the June fallback
for CurrentBar < AtrPeriod.

| ID | Fixed interpretation |
|---|---|
| X1 | June prior. Stop and target from the signal close, rounded to tick. Stop first on a double hit. Gaps after the fill bar at open. Limit can fill on touch. |
| X2 | As X1, using fill price as the absolute bracket base (equivalently, tick distances from the fill at ordinary positive prices). |
| X3 | As X1, using entry fill bar open as the bracket base. |
| X4 | As X1, requiring price to trade through the limit, consistent with IsFillLimitOnTouch=false. |
| X5 | As X4, target first when both orders qualify within the same bar. |
| X6 | As X4, submit a market exit at the close of the fifth bar after the fill bar if still open, with fill on the following bar. |
| X7 | As X4, submit a market exit at the close of the fifth held bar, counting the fill bar as the first. |
| X8 | As X4, without session-close slippage. |
| X9 | As X4, using only the stop and target prices even on opening gaps. |
| X10 | As X4, using fill price as the bracket base. |

Entry price is next bar's open plus Analyzer slippage. Exit fidelity requires
the name, stamp and price to match simultaneously. MaxBarsInTrade readings X6
and X7 use the panel value. The timed exit name is unspecified and neither
reading can gain a match by assigning it a stop, target or session-close name.

## Follow-up before scoring

The first replay found that the entry differences were always one or two ticks
in the direction of less slippage. It also found a few stop/target double hits
in the fit runs. The following readings test standard historical fill mechanics
without changing the strategy's parameter values.

| ID | Fixed interpretation |
|---|---|
| E9 | The entry clock falls in the bar's nominal 60-minute span, with its end included. One submission per calendar date. |
| E10 | E4 with the threshold placed at the beginning of its first eligible interval. Previous clock at or before entry, current clock strictly after. |
| X11 | X4 with market and stop-market slippage bounded by the 60-minute fill bar's high/low. |
| X12 | X11, with the stop/target tie resolved by NinjaTrader's Standard fill approximation of visiting the extreme closest to the open first. |

Keep the terminal date in the main score even though the exported minute data
ends one minute before the normal close. Also score complete primary sessions
through the previous calendar date as a coverage check.

## Cross-instrument follow-up before scoring

The ES and YM replays each have a target price below the entire entry bar's
range during a gap. The unbounded limit model reports an execution price at
which that bar did not trade. The YM file also has a session with a partial
last printed hour, where the nearest scheduled hourly bar label and the
last printed minute differ.

| ID | Fixed interpretation |
|---|---|
| X13 | X12, bounding target executions below the fill bar's low to that low. The favorable gap-at-open rule for brackets already working stays in place. |
| G1 | The solved June aggregation, inferring observed minute-offset early closes from each instrument's own data. |
| G2 | When an index future has a partial last hour but the common CME index template's NQ series continues later that session, use the nominal hour-end stamp. Keep the shorter bar OHLC. Use each source's ordinary early-close handling elsewhere. |

G2 reuses instrument-template information from the local NQ minute bars.
Neither reading substitutes an oracle exit time or changes any OHLC value.

The NQ feed shares the 13:03 truncation in the YM feed, so G2 cannot distinguish
that interruption from an exchange close. The ES file continues through the
afternoon. One additional bar-label reading uses both available reference feeds.

| ID | Fixed interpretation |
|---|---|
| G3 | As G2, using the latest available same-session minute from NQ and ES when rebuilding YM and RTY. Those index futures share the session schedule. |
