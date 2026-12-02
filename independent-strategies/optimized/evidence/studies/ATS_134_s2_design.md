# 134: second grid (automatic rule), 134

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5760 sets per market.

First-grid choice: EndTime=204500, FlattenAtWindowEnd=False, PriorCloseBarsAgo=2, StartTime=143000, SwingStrength=7, BarMinutes=27 (NQ); EndTime=204500, FlattenAtWindowEnd=False, PriorCloseBarsAgo=2, StartTime=143000, SwingStrength=7, BarMinutes=27 (ES).
Bars: [21, 27, 34, 44, 56] -> [21, 24, 27, 30, 34] (refined: half-gaps (neighbours and midpoints)).

- EndTime: NQ [184500, 204500, 224500], ES [184500, 204500, 224500] (clock time, the list's step)
- PriorCloseBarsAgo: NQ [2, 3, 4], ES [2, 3, 4] (upper edge, beyond it)
- StartTime: NQ [113000, 143000, 173000], ES [113000, 143000, 173000] (clock time, the list's step)
- SwingStrength: NQ [7, 9, 11], ES [7, 9, 11] (upper edge, beyond it)

Sets per market per bar period: 81; per market: 405.
