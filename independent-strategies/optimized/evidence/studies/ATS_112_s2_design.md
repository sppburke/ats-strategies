# 112: second grid (automatic rule), 112

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5760 sets per market.

First-grid choice: DirectionThreshold=0.3, EnableRegimeFilter=True, LongLimitOffsetTicks=12, LongStopTicks=40, MagnitudeThreshold=0.4, ProfitTargetTicks=330, ShortLimitOffsetTicks=6, ShortStopTicks=75, StateSmoothBars=5, BarMinutes=8 (NQ); DirectionThreshold=0.3, EnableRegimeFilter=True, LongLimitOffsetTicks=2, LongStopTicks=8, MagnitudeThreshold=0.4, ProfitTargetTicks=66, ShortLimitOffsetTicks=1, ShortStopTicks=15, StateSmoothBars=5, BarMinutes=8 (ES).
Bars: [1, 2, 3, 5, 8] -> [5, 8, 10, 12] (upper edge, beyond it).

- DirectionThreshold: NQ [0.3, 0.4], ES [0.3, 0.4] (upper edge, beyond it (a level between 0 and 1) (values dropped: grid cap))
- LongLimitOffsetTicks: NQ [12], ES [2] (kept: the two markets' lists came out of different length)
- LongStopTicks: NQ [40, 50, 60], ES [8, 10, 12] (upper edge, beyond it)
- MagnitudeThreshold: NQ [0.4, 0.5, 0.6], ES [0.4, 0.5, 0.6] (upper edge, beyond it (a level between 0 and 1))
- ProfitTargetTicks: NQ [330, 412, 494], ES [66, 82, 98] (upper edge, beyond it)
- ShortLimitOffsetTicks: NQ [6], ES [1] (kept: the two markets' lists came out of different length)
- ShortStopTicks: NQ [75, 94, 113], ES [15, 19, 23] (upper edge, beyond it)
- StateSmoothBars: NQ [5, 6, 7], ES [5, 6, 7] (upper edge, beyond it)

Sets per market per bar period: 486; per market: 1944.
