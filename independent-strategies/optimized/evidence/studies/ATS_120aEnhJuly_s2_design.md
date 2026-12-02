# 120aEnhJuly: second grid (automatic rule), 120aEnhJuly

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 540 sets per market.

First-grid choice: AtrPeriod=8.0, EntryHour=8.0, StopAtrMult=4.0, TargetAtrMult=2.25, BarMinutes=60.0 (NQ); AtrPeriod=8.0, EntryHour=8.0, StopAtrMult=4.0, TargetAtrMult=2.25, BarMinutes=60.0 (ES).
Bars: [40, 60, 80, 100] -> [40, 50, 60, 70, 80] (refined: half-gaps (neighbours and midpoints)).

- AtrPeriod: NQ [4, 6, 8], ES [4, 6, 8] (lower edge, beyond it)
- EntryHour: NQ [7, 8, 9], ES [7, 8, 9] (refined: half-gaps)
- StopAtrMult: NQ [3.5, 4.0, 4.5], ES [3.5, 4.0, 4.5] (refined: half-gaps)
- TargetAtrMult: NQ [2.25, 2.8125, 3.375], ES [2.25, 2.8125, 3.375] (upper edge, beyond it)

Sets per market per bar period: 81; per market: 405.
