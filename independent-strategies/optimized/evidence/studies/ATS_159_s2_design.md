Second stage for Strategy 159, laid out at 2026-11-29 06:24:48 Central, before any run of it.

Why. Every version of the first grid stops trading long before the end of the history, so its study compared versions on
their first two to six years only. With one-minute fills the reference set-up (5-minute bars, window 02:00 to 05:00
Central) makes 250 trades on NQ, the last entered on 2022-04-19, and 101 on ES, the last on 2020-01-02; the runs end on
2026-11-13. Candidate `s1` enters its last trade on NQ on 2021-06-04 and on ES on 2023-01-18; candidate `s1b` on
2021-04-27 and 2024-12-18.

The cause is the class's regime switch, and the first grid held it at the reference set-up's value. The class keeps the
results of its last closed trades in four lists and from them works out a weight for its trend playbook
(`UpdateRegime`, lines 258 to 300 of the research class). When that weight is above `TrendThreshold` (0.6 in the reference
set-up) and RSI is above 65 or below 35, the regime becomes Bullish or Bearish. In those two regimes the only entry
asks for a close above the highest high of the last nine bars, or below their lowest low (lines 208 to 215). NinjaTrader's
MAX and MIN indicators include the current bar (`@MAX.cs` and `@MIN.cs` on the test machine, lines 78 to 89), and a bar's
close is never above its own high or below its own low, so that entry cannot trigger. The lists change only when a trade
closes (`RecordClosedTrades`, lines 302 to 325). The entries of the Range regime ask for RSI below 20 or above 80 (lines
216 to 220), and with the weight above the threshold the regime has turned Bearish or Bullish by the time RSI has passed
35 or 65. So once the weight is above the threshold in the Range regime and in the Bullish and Bearish regimes at once,
the class moves between those three without entering, nothing closes, and the weight does not change again. That account
is my reading of the code; what the runs below test is its conclusion, that the switch is what stops the trading.

I tested that reading with eight runs before laying out this grid (run ids `aprobe_159_*`, one-minute fills, whole
history, 5-minute bars, one contract; they are not candidates). With `TrendThreshold` 1 the reference set-up makes 772
trades on NQ, the last entered on 2026-11-09, and 744 on ES, the last on 2026-11-04. It loses: $8,450 on NQ and $10,700
on ES before costs, $35,549 and $32,815 after the per-fill costs of the final comparison. At `s1`'s settings with the
threshold at 1 the class makes 1,911 trades on NQ and loses $72,395 before costs; on ES 1,652 trades and a gain of $1,125
before costs. At `s1b`'s settings: 1,876 trades and a loss of $990 on NQ, 1,609 trades and a gain of $13,200 on ES,
both before costs and both losses after them ($36,800 and $21,382). At `s1b`'s settings with the threshold at 0.8 the
class still stops on NQ (last entry 2023-01-23).

What is tested. The first grid again, on NQ and on ES, on 5- and 8-minute bars, with `TrendThreshold` at 1.0:

- StartTime 02:00, 08:30. EndTime 05:00, 15:00. FlattenAtWindowEnd off, on.
- ATRStopMultiplierRange 3, 5, 7. ATRStopMultiplierTrend 3, 5, 7.
- MACDFast 7, 12, 17. MixedRSIOffset 6, 10, 14.

That is 1,296 sets per instrument. The first grid's 1,296 sets count as earlier trials in this study's deflated Sharpe
ratio. Everything else stays at the first grid's fixed values (ES: VolatilityThreshold 3.6).

Why 1.0 and no value between. The weight is the trend playbook's profit factor divided by the sum of the two playbooks'
profit factors, and the class replaces a profit factor that is not positive by 0.1 (lines 273 to 277), so the weight is
always below 1 and a threshold of 1 is never passed. The two regimes that cannot enter are then never reached. No trade
the class could make is removed: all of its trades, in the first grid too, come from the Range and Mixed regimes, whose
rules are untouched. The weight still decides which playbook gets the contract when both signal at once. A value between
0.6 and 1 keeps the state in which the class goes silent and only makes it rarer, as the run at 0.8 shows.

Candidates, fixed now:

- s2: the choice of the same selection rule on this grid.
- s2c: the choice of the same rule among the sets that trade the cash hours and close at the window's end (StartTime
  08:30, EndTime 15:00, FlattenAtWindowEnd on), when s2 is not one of them.

Both go to the final comparison with one-minute fills beside the first grid's candidates, and the delivery rule stays what
it was: the highest final score among the candidates the holding rule allows, if it beats the reference set-up. A period
without a trade scores zero in that comparison (set at 06:20 Central today, before this grid was laid out), so the first
grid's candidates score zero for 2024-26 and a version that trades through is scored on what it did there.

What I expect. The probe runs lose after costs at all three sets of settings I tried, so I expect the best of this grid to
be small after costs and the evidence for it to be weak. If no candidate of either grid has a final score above zero, the
section will say so.

Only 115 and 159 get a second stage. 115's reason is in its own note. 159's is that its first grid could not measure
what it was built to measure.

Addendum, 2026-11-29 06:37:40 Central, written while the stage's first run was still going and before any result of the stage was
fetched or read. Bar periods of 15, 30, 60, 120 and 240 minutes are added, with the same settings and `TrendThreshold`
at 1.0: 648 sets each, 4,536 sets per instrument in all with the 5- and 8-minute bars.

Why. The author does not publish the data series 159 runs on. The post's install step still holds an unfilled
placeholder: "set the instrument and data series to **[ CHART SPEC: e.g. NQ, 88-minute — this is the data series used in
the chart above]**" (`content/strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md:135`). The
5-minute series of the reference set-up comes from the replication's own runs of the keyed build. The author's forward
test on NQ shows 13 closed trades in 109 days with a median trade of $1,335 (`forwardtest/strategy/strategy-159.md:22-44`;
simulated, before costs, saved 2026-11-17). The reference set-up on 5-minute bars made 250 trades and $5,490 before costs
between 2019-01-02 and 2022-04-19, about 76 trades a year at $22 a trade. A longer bar period is the setting that gives
fewer and larger trades, and the first grid had only 5 and 8 minutes. The bar period is a setting in this folder's method
for every strategy.

Candidate s2c is then chosen among the sets with the 08:30 to 15:00 window and FlattenAtWindowEnd on whose bars close at
15:00: bar periods of 5, 8, 15, 30, 60 and 120 minutes. The 240-minute bars are left out of that family, because none of
them closes at 15:00 (the bars are counted from the session's start at 17:00). Everything else in the note above stands,
including the count of earlier trials (the first grid's 1,296 sets).
