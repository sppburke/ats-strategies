# Round 2 readings

The C# parameters and indicators stay fixed. The usable data for NG are the supplied end-labelled NinjaTrader bars. All clocks below are Central. The November 13 terminal session in the dumps ends before 16:00, so the free-running comparison stops on November 12. The native export comparison covers the full run.

| ID | Reading |
|---|---|
| Current | Both strategies process the supplied NG feed exactly as in Round 1. |
| Gap veto | Suppress new entries and reversals after an in-session timestamp step exceeds the bar period. Keep all bars in the indicators. The threshold is the configured period. |
| Short close | Suppress entries on sessions with an observed shortened daytime close. This is an offline calendar control using the native bar stamps. |
| No session | Omit the entire affected exchange session in a feed counterfactual. |
| No daytime | Retain the evening prefix and omit every bar on the following calendar date, including the close. |
| Terminal OHLC | Retain the evening prefix and the existing 16:00 bar. Omit intervening bars. |
| Terminal print | Retain the evening prefix and a flat bar at the observed 16:00 close. Omit intervening bars. The print price is the supplied bar's close. The isolated closing print in the old open Strategy 3 trade and flat terminal bars in the independent dumps for other markets motivate this reading. |

The latter four readings are input counterfactuals for one identified session. They do not assert a portable strategy calendar or feed-cleaning rule. The data in the supplied series after the overnight gap are valid inputs to both candidates. A retrospective date veto would suppress entries on those inputs without recreating the original indicator history.

The auxiliary ATR sensitivity checks use the published 08:30 trigger, the configured next-bar fill, and the observed timestamps and session close. They test which portions of this session feed the January 26 ATR. The prefix matrix tests both evening bars, neither, the first, and the last. The daytime matrix tests all bars, none, the closing print, the closing OHLC, and suffixes of the last one, two or three full hours plus the close. The clock-cutoff probes separately retain bars through the last pre-trigger bar or the trigger bar. They are diagnostics for data provenance and do not add strategy parameters.
