# Fixed readings for the first comparison

The July post gives a 90-minute midday window and withholds the mechanics. Periods, thresholds,
sizing and clock come from the Analyzer panel. The standard MACD line is EMA(fast) − EMA(slow),
Avg is its smoothed signal and Diff = line − Avg. The open Strategy40 uses its MACD plots,
one-bar crossings and a separate threshold to qualify a crossing. That strategy is only an
example of what the panel terminology can mean.

## Entry

Each oscillator reading is tested with the close above/below EMA(TrendFilterPeriod),
above/below SMA(TrendFilterPeriod), or with the filter omitted as a diagnostic control.
Mirror long conditions for shorts. In the first pass use a flat-position requirement, both
directions, an inclusive bar-close window, and allow entry while closed calendar-date P&L
in ticks is strictly between the daily floor and ceiling. One-bar crossing includes equality
on the preceding bar and requires strict inequality on the current bar.

- Diff or main line in directional territory beyond the panel threshold, either as a state
  or on crossing into that territory.
- Diff crosses zero (the MACD line crosses its signal), qualified by the directional main
  line or directional Avg beyond the panel threshold.
- Directional Diff crosses zero with no further oscillator test, a diagnostic control.
- Diff or line moving in the trade direction while beyond the panel threshold.
- A Strategy40-style contrarian MACD/signal cross with Avg already beyond the panel
  threshold in the trade direction.

For the best oscillator/trend pair on conditional primary hits, score alternative readings
of the clock and daily gate: inclusive end, exclusive end, exclusive start, half-open;
closed P&L with inclusive/exclusive bounds, closed P&L over calendar day or CME session,
one entry per active date, or no daily gate. Score both same-bar submission after the
previous exit and waiting for the following bar. Conditional score starts with the first
trade as well as consecutive pairs. Also count expected signal bars that meet the oscillator
and trend without requiring the signal to be first.

## Exit

- Initial stop: 50 ticks from entry fill or from signal close. A gap through a working stop
  fills at the bar open. Otherwise a touch fills at the stop. Stop valid from the fill bar.
- Trailing watermark: best favorable high/low, or best favorable close. Each combination
  also tests activation on the high/low or on the close, with 100 ticks from entry and a
  60-tick trail. New stops become effective on the next bar and can tighten only.
- With a proposed stop already at or past the bar close, test a next-open
  `TrailCatchup` exit, a next-open exit only if strictly past, or no catchup market exit.
  The original stop remains working in the model until an exit fills. Test stop versus
  market priority if both may fill at the next open.
- Test a pure fixed stop and no local window-end flatten, and compare the observed
  post-window holds to the interpretation that the end is an entry cutoff only.

## Follow-up readings for daily risk

On the first pass, only one earlier extra signal survives the SMA/MACD rule and net-P&L
gate. Test the following conventional readings of a loss floor without changing either
daily threshold. Every candidate uses realized, completed trades only.

- Gross losses: close entry permission once losing trades sum to the floor, even after a
  profitable trade. Profit ceiling remains based on net closed ticks.
- Realized drawdown: measure distance from the highest net closed P&L of the day.
- Last trade: stop entering after a completed trade loses at least the floor.
- Closed net excluding catchup exits: count only closed stop orders for the net gate. This
  tests whether both exit paths feed the daily ledger.
- Hold the floor test fixed and compare gross versus net under the same default ceiling
  to surface any observed distinction. All tested dates have nonnegative P&L before the
  first loss, so some loss/ceiling readings may be observationally equivalent.

## Free-running and secondary checks

Replay the shortlisted oscillator and trend reading with the daily, clock and exit models
above. Use the primary native tick bars first. For a second check, reconstruct end-labelled
five-minute OHLC from the provided minute data for the secondary Analyzer window. This
checks entry clock boundaries and whether stops remain active past the window on another
bar type. Native five-minute fills can only be proved by the Analyzer rerun.

For the separate MAE/MFE audit, compare these fixed readings of the historical exit bar:
exclude its favorable extreme, include it on every intrabar stop, include it when OHLC
visits the closest extreme first, include it when OHLC visits the farthest extreme first.
In all four, an open exit uses the open only and adverse excursion is capped at the fill
on the final bar. MAE is reported as a positive dollar amount.
