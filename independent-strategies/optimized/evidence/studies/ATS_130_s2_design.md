# 130: second grid (automatic rule), 130

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 1152 sets per market.

First-grid choice: CrossoverLookbackBars=1, DailyLossFloorTicks=50, DailyProfitCeilingTicks=200, SessionEndHour=13, SessionStartHour=12, StopLossTicks=75, TrailActivationTicks=100, TrailDistanceTicks=60, BarMinutes=5 (NQ); CrossoverLookbackBars=1, DailyLossFloorTicks=10, DailyProfitCeilingTicks=40, SessionEndHour=13, SessionStartHour=12, StopLossTicks=15, TrailActivationTicks=20, TrailDistanceTicks=12, BarMinutes=5 (ES).
Bars: [3, 5] -> [3, 5, 6, 7] (upper edge, beyond it).

- CrossoverLookbackBars: NQ [1], ES [1] (fixed at the chosen value: there is no valid value beyond the edge)
- DailyLossFloorTicks: NQ [38, 50], ES [8, 10] (lower edge, beyond it (values dropped: grid cap))
- DailyProfitCeilingTicks: NQ [200, 250], ES [40, 50] (upper edge, beyond it (values dropped: grid cap))
- SessionEndHour: NQ [12, 13], ES [12, 13] (lower edge, beyond it (values dropped: grid cap))
- SessionStartHour: NQ [12, 13], ES [12, 13] (upper edge, beyond it (values dropped: grid cap))
- StopLossTicks: NQ [75, 94, 113], ES [15, 19, 23] (upper edge, beyond it)
- TrailActivationTicks: NQ [100, 125, 150], ES [20, 25, 30] (upper edge, beyond it)
- TrailDistanceTicks: NQ [60, 75, 90], ES [12, 15, 18] (upper edge, beyond it)

Sets per market per bar period: 432; per market: 1728.

Extension (2026-12-01 13:55 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (7 minutes), so the bar periods [8, 9, 11, 14] are added with the same sets; the study and the choice are made again on the whole second grid (8 bar periods, 3456 sets per market).
