# 131: second grid (automatic rule), 131

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1152 sets per market.

First-grid choice: EndTime=153000, FlattenAtWindowEnd=False, ForceChangeBars=2, InitialStopTicks=200, SlopeComparisonBarsAgo=3, StartTime=83000, TrailDistanceTicks=100, TrailTriggerTicks=200, BarMinutes=5 (NQ); EndTime=153000, FlattenAtWindowEnd=False, ForceChangeBars=2, InitialStopTicks=40, SlopeComparisonBarsAgo=3, StartTime=83000, TrailDistanceTicks=20, TrailTriggerTicks=40, BarMinutes=5 (ES).
Bars: [5, 8] -> [3, 4, 5, 8] (lower edge, beyond it).

- EndTime: NQ [153000, 223000], ES [153000, 223000] (upper edge, beyond it, by the list's step)
- ForceChangeBars: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- InitialStopTicks: NQ [150, 200, 250], ES [30, 40, 50] (refined: half-gaps)
- SlopeComparisonBarsAgo: NQ [3, 4, 5], ES [3, 4, 5] (upper edge, beyond it)
- StartTime: NQ [83000], ES [83000] (lower edge, beyond it, by the list's step)
- TrailDistanceTicks: NQ [50, 75, 100], ES [10, 15, 20] (lower edge, beyond it)
- TrailTriggerTicks: NQ [200, 250, 300], ES [40, 50, 60] (upper edge, beyond it)

Sets per market per bar period: 486; per market: 1944.

Extension (2026-12-01 14:54 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (8 minutes), so the bar periods [9, 11, 13, 16] are added with the same sets; the study and the choice are made again on the whole second grid (8 bar periods, 3888 sets per market).
