# Fixed Round 2 readings

The first-round readings and audit panel set the periods, stop and trail
distances, entry frame, and timing convention. The bar indices below are
relative to the order-submission close. Only zero, the panel ADX floor, the
panel time boundaries and adjacent-bar comparisons enter these tests.

- Reproduce the source on native bars with its original opening and carry
  gate, lagged Force/MACD/ADX setup, neutral Minute bypass and lagged
  Force-slope exit. Confirm native fidelity before grading a change.
- Compare a strict opposite test on an unavailable delta initialized to zero
  with the existing neutral bypass. Test signed volume from candle body,
  close-to-close movement, and close location in the high-low range, with
  strict opposition and a permissive neutral tie. The natural sample bars
  are the submission, setup and immediately preceding setup observation.
- Test price direction/Force slope at submission as a side agreement or
  opposition. Test setup onset, continuation, prior Force and MACD slope onset,
  ADX rising, and the panel ADX floor on both setup and submission. Test the
  standard MACD line vs its signal line and directional movement sign.
- Compare one-entry caps for the exchange session, calendar date and the
  overnight window, with the exit model unchanged. Check a required gap of
  one session and last win/loss gates. Check previous-session win/loss gating
  separately from the last-trade outcome. The session date follows the CME
  evening open, and the overnight date follows the panel start.
- Check each entry slot separately and 16:00, midnight and evening reset
  interpretations through session/date counts. Examine dates, weekday,
  gaps, shortened sessions, and prior outcomes descriptively. Date-specific
  or outcome-derived labels are never used as live trading inputs.
- Compare forced exits on all keyed fills to check the carried reversal model.
  Re-test the Round 1 tied opposite-slope and setup-loss readings if the
  selected exit diverges on the full export.

## Additional volume and state readings

- Compare inferred signed-volume changes between the submission and setup bars.
  Compare signed Force input as another price-weighted volume difference.
  During the setup bar, compare volume with its EMA using the panel Force
  period. Re-test the ADX floor on the observation before setup.
- Compare cumulative signed candle-volume, close-change volume and
  close-location-weighted volume. Use fixed reset conventions at the CME
  session, calendar midnight and the overnight-window start, and the
  panel Force period as a rolling alternative. A neutral tie is accepted
  in one reading and rejected in the other.
- On the covered period, use the sum of signed one-minute candle volumes
  inside each native five-minute bar as an auxiliary delta proxy. The 1-minute
  file supplies only the proxy. All five-minute prices, timestamps, indicator
  inputs and fill calculations remain from the NinjaTrader dump.
- Check requiring or forbidding consecutive trades in the same direction
  and the inverse of each prior-session win/loss condition. Flat outcomes
  do not qualify as either a win or a loss.
- Check directional price agreement with the MACD slow EMA price and
  a zero crossing of Force or MACD inside its own panel period. No
  traded prices, dates, indicator values or thresholds are calibrated.

## Full-window cap controls

The opening/carry baseline never opens twice in a session on either export.
To distinguish an explicit opening gate from a whole-window strategy with a
cap, also test flat re-entry across the full panel window and a full-window
scan capped at one trade per CME trade date, calendar day or overnight
window. The same lagged setup and exit are used in each control.
