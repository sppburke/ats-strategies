# Fixed Round 3 readings

The four panels and the July deployment give the primary series, time window,
indicator periods, risk distances and delta switch. Import the Round 2
indicator and next-open execution model. A reference trade never supplies a
live input. Adjacent observations and zero are structural, and there are no
estimated parameters. `[0]` is the submission close, `[1]` the setup close
and `[2]` the immediately preceding close.

## Timing and controls

- Recheck the Round 2 Minute baseline against the two native replica exports.
- Keep the opening/carry gate on both Minute and minute-based Volumetric.
  Compare the old class, which scans the whole window on Volumetric and uses
  strict opposite setup-bar delta, and a whole-window no-delta control.
- Run the existing lagged Force exit from reference entries separately to
  distinguish entry selection from exit discrepancies. Also compare the
  previously tied lagged Force-or-MACD reversal and loss of setup.
- Grade orders by forward simulation and also count reference entries that
  pass the proposed gate in isolation. A qualifying first slot can displace
  a qualifying reference entry in the second slot.

## Opposite delta

- Compare bypass with unavailable-delta-as-zero, both strict and inclusive.
- For Volumetric, compare strict and inclusive opposite native bar delta at
  the submission, setup and immediately preceding setup observation. A same
  sign control at each offset checks the sign convention.
- Test an opposite change in native bar delta between adjacent bars, and
  opposite two-bar sum, on the submission and setup observations. Test the
  sign of session cumulative delta, delta since high/low, ask minus bid at
  the close and at POC, and the sign of the intrabar extremum with greater
  absolute delta. The intrabar extreme comparison uses max plus min.
- Compare any versus all opposite signs on submission and setup, and an
  agreeing-to-opposing delta flip (strict, at zero).
- Run each native feature without a Minute input (bypass). For native bar
  delta, also test the written Minute substitutions below under the same
  timing and polarity. No Volumetric values feed the standalone Minute
  prediction.

## Minute fallback and common selectors

- Use signed candle-body volume, signed close-change volume, close location
  weighted by volume and raw Force input as OHLCV substitutes. Use signed
  buying-minus-selling volume estimated by signed one-minute candle volumes
  within the five-minute bar as a diagnostic comparison. For missing
  one-minute constituents use no delta test on that bar.
- For candle, close-change and close-location substitutes score strict and
  inclusive opposition at each of the three positions, both as a common
  selector on both feeds and as a fallback for native Volumetric bar delta.
- For those three substitutes also test strict opposite two-bar sums,
  strict opposite adjacent changes, any/all opposite adjacent signs and
  agreeing-to-opposing flips. Include one-minute candle-signed volume and
  raw Force as strict current-bar controls.
- Test directional extension or failure to extend the previous extreme,
  directional closes through the previous high/low (or back inside), a
  sweep of the opposite extreme followed by a directional candle, inside
  and outside bars, and dominance of the directional rejection wick.
  Evaluate on submission and setup. Compare volume rising or falling
  from the preceding bar and the sign of the directional body relative to
  the preceding directional body on the same observations.
- Compare same-side lagged setup with a loss of that setup on submission,
  and an opposite submission Force slope, including the written control in
  which an agreeing submission slope is allowed only when native or proxy
  delta opposes it. These test reversal and absorption interpretations
  without adding a new threshold. For the latter use the same candle,
  close-change and close-location substitutions defined above.

## Follow-up after resolving the January bar-history difference

These readings concern the effect of intrabar rather than terminal delta and
state carry. They were specified before their own scores were calculated.

- A bar may have printed opposite running delta before reversing to its
  closing sign. Require a negative MinSeenDelta for longs or positive
  MaxSeenDelta for shorts at the submission or setup, with a Minute bypass
  and with two OHLC fallbacks. The price excursions use the directional
  shadow relative to the bar open or to the previous close. Also test those
  excursions as common selectors on both bar types.
- Test delta since the opposite extreme using DeltaSl for longs and DeltaSh
  for shorts, and the complementary DeltaSh-for-long and DeltaSl-for-short
  reading. Test opposing delta relative to the contemporaneous candle body
  or close change, separately from delta opposite to entry direction.
- Compare the trend setup with indicators initialized at each CME session
  open. Substitute session-local Force, MACD, ADX or all three into the
  entry setup, leaving the continuous lagged Force exit unchanged.
- Compare an EMA of candle-body times volume for Force, keeping the same
  period, lag, sign and slope requirements and the continuous reversal. The
  alternative removes the gap movement component of the Force input.
