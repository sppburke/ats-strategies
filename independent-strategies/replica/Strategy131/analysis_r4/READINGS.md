# Fixed readings

Use the panel's periods, thresholds, direction, time and stop settings. Use the
stock EMA, MACD and ADX recurrences from the earlier replay. Five minutes is
the export's bar duration. A zero comparison means strict sign unless stated.

## Engine pass

Start with the Round 3 lagged EMA Force level and slope, MACD line level and
slope, close change and ADX floor. Compare current and previous setup bars,
omitting each agreement term, and substituting MACD histogram, signal line
or Force candle-body input. Compare submission-close eligibility for all
bars inside the enabled window, opening/carry only, and strict start or
inclusive end variants. For boundary exits compare the previous-inside/current-
outside transition, with window precedence and with reversal precedence.

From each forced entry, score strict opposite lagged Force slope, current
Force slope, lagged MACD slope, either lagged slope, loss of full setup,
and a reversal disabled control. Compare stop placement at the execution
price and the submission close, and trailing based on best close or favorable
extreme. Compare excursion rules using full bars versus the standard
three-segment historical fill path, including a completed exit bar only up
to its stop or market fill. Session-close orders are scored at the last
bar's close. Test the natural historical path rules for simultaneous
entry and stop, and report any platform fill ledger exceptions.

## Window-dependent delta pass

The end-time probe replaces some base entries that both open and close well
before either end. The end of the preceding trading window can therefore
affect the next entry. Test that anchor separately from an intraday reset.
With the time switch disabled, all bars are in the time window.

1. Compute one bar's delta as native BarDelta where available. Compare a
   common OHLCV proxy on both feeds against native delta with the proxy as
   its Minute fallback. Proxies are candle-signed volume, close-change-
   signed volume, previous-direction carry on ties, normalized close
   location times volume, normalized body times volume, Force input,
   dollar-independent body times volume, price change, candle body, and
   their unweighted signs. Native comparison includes signs of BarDelta
   and the platform's session cumulative delta.
2. Compare accumulated delta since the prior window end, since session
   open, since calendar midnight, and since the current window opened.
   An outside-only reading assigns zero inside, uses the sign of a lagged
   reading, or compares adjacent readings across the transition. Compare
   stopping the outside sum at the first in-window bar against including
   the submission bar in the same accumulation.
3. Score strict opposition and same-sign sign-convention controls. Compare
   lagged readings at submission, setup and preceding setup. Compare
   an explicit opening/carry gate against a gate that arises from assigning
   zero during the window. A contiguous outside bar is required for the
   explicit opening/carry reading.
4. Compare no delta restriction and strict zero controls, including the
   Round 3 current Volumetric intrabar extreme with a Minute bypass. Score
   all valid probes and four recorded runs for each delta reading.

### Risk follow-up

When a stop fills on the entry bar, every exported MFE is zero. For all
later stop fills in the long all-session probe, MFE comes from prior fully
held bars. Test that stop-bar excursion convention. The trailing stop
prices frequently imply a high/low anchor, while several full-bar
excursions cross the trigger without producing the high/low-based stop.
Compare a close-based trigger with an extreme-based anchor, a trigger
that latches versus one that uses each current close, and best extreme
versus current extreme. Include previous-bar timing controls.

### Earlier-window context follow-up

Measure the delta or net price move over the preceding active window, over
the outside interval before the current opening, over the current CME
session before the opening, and over the time since the preceding window
opened. Include each segment's first and last signed bar. Use a strict
opposite sign on the selected segment and test agreement with, or a flip
against, the immediately measured delta. Include the signed one-minute
constituents of the primary bar as a separate Minute-data diagnostic.
Test whether session or window open is the baseline for signing each
bar's volume, and whether recording the running upper or lower excursion
of the accumulated series supplies the opposite sign.

### Boundary snapshot follow-up

The previous active window's final bar has the strongest simple price
agreement. Test whether the relevant snapshot is the final eligible bar,
the adjacent setup bar, the first ineligible bar, or a pair drawn from
compressed history across the gap. Compare raw price change and body, their
volume forms, Force and MACD levels and slopes, and the native delta
observations. Apply the opposition check to the first two submission
slots. Include the readings that compare an opposing boundary snapshot
with the sign or magnitude of current or previous setup activity.

### Time-filtered close history

The previous active window's final close-to-close change classifies every
first-slot Minute setup correctly, including ADX 0 and shifted windows.
Test the same lagged delta with a single rule: on each inside bar, compare
the two most recent earlier **inside** closes to the trading side. The
first submission sees the prior window's final two closes. The carry
submission sees the difference between the first close of this window
and the final close of the prior window. Later, the two inside closes
are the setup bar and its preceding bar, so opposition contradicts the
core setup. The same applies to a fully enabled all-session clock and to
a primary series with no outside labels. Compare close, open, midpoint
and typical-price snapshots, and two native Volumetric substitutions.

### Residual engine checks

Repeat the prior either-slope reversal with the selected close-trigger
trail and stop excursion rules. For the all-session extras, check a
flat/re-entry delay through the first exit-bar callback and test whether
a trailing-armed trade blocks subsequent same-side entries until reset
by the next session, an opposite Force level, an opposite MACD level
or an opposite eligible setup. Compare arming from the held closes, the
held extremes, and the final exit fill. Use the panel's trail trigger.
These are controls for the observed clustering after a same-side trade.
