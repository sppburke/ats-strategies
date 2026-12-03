# Strategy 132: search on Market Replay days (written 2026-12-01 13:30 Central, before the search was run)

Seen before this was written: the simulator (`sim132.py`) on a handful of reduced days, which lost money after costs at most settings tried. No grid had been run.

**Data.** Every weekday's Market Replay file of NQ, ES, MNQ and MES that the server still gives on 2026-12-01 (trading days from 2026-09-03 on, contract 09-26 until 09-11, then 12-26), reduced to one line a minute: the quote sizes and prices just before the minute's first trade
and at fixed delays after it. The last day is 2026-11-30. A session with fewer than 700 recorded minutes on NQ or ES (an edge of the record) is left out. NinjaTrader's historical data has no quote sizes, so there is no longer record.

**Rule (unchanged).** At the close of every bar, inside the window: more contracts at the best ask than at the best bid by at least `MinSizeDifference` asks for long, the reverse for short; it enters when flat and reverses on the opposite instruction; the window's end (or the session's end, 16:00) closes the position. New setting:
`MinSizeDifference` (replica: 1). Sizes and prices: just before the trade that closes the bar (the first trade at or after the bar's end); the market order meets the quotes 0.1 s after that trade, plus one adverse tick; $2.50 a contract and side ($0.85 on the micros). Checked besides: the sizes and quotes as Playback hands them over (the first whole second at or after that trade).

**Grid**, the same on NQ and ES (one contract):

| Axis | Levels | Replica |
|---|---|---|
| Bar length (minutes) | 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 30 | 5 |
| StartTime (Central) | 08:30, 08:45, 09:45, 10:45 | 09:45 |
| EndTime | 10:45, 11:45, 12:45, 15:00 | 11:45 |
| MinSizeDifference | 1, 2, 3, 5, 8 | 1 |
| Direction | Both, Long, Short (named modes, no neighbours) | Both |
| Time filter | on (the window), off (named mode: one set for every bar length, difference and direction) | on |

Only windows with EndTime after StartTime. **Score.** F = mean of the NQ and ES annualized Sharpe ratio of the daily net result (population standard deviation, sqrt(252), every session of the record, days without trades as zero). G = the smaller of the two half scores (first 31 sessions, the rest). Neighbours: sets one level away on one
numeric axis (bar length, start, end, difference) with everything else equal. Eligible: at least 30 NQ trades. Choice: the largest neighbourhood mean of G, then own G, then own F, then the lower number. It replaces the replica's settings only when its neighbourhood mean of G, its own G and its own F all beat the replica's. The same on the first half alone,
read in the second, is the half-period check. Reported besides: share of sets with positive F and G, seven bar lengths around the choice (or as many as there are), doubled costs (two adverse ticks, twice the fee and half a spread more), concentration, the micros at the chosen settings (their own quotes), and Playback's hand-over of sizes.

**What it can show.** About 60 sessions of one market regime. Whatever it finds is weak evidence; the class gets the flag for that.

**Evidence note (2026-12-02).** The published figures use `result_132_design.json` (60 sessions from 2026-09-03, split 31 and 29). The matching grid is `sets_132_design.csv.gz` and the script is `study132_design.py`. The earlier `result_132.json`, `sets_132.csv.gz` and `study132.py` record the superseded 61-session run from 2026-09-02, split 30 and 31.
