# 3EnhJuly: second grid (automatic rule), 3EnhJuly

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5400 sets per market.

First-grid choice: EndTime=163000, StartTime=90000, StopLossTicks=120, TakeProfitTicks=240, UseStopLoss=False, UseTakeProfit=False, BarMinutes=42 (NQ); EndTime=163000, StartTime=90000, StopLossTicks=24, TakeProfitTicks=48, UseStopLoss=False, UseTakeProfit=False, BarMinutes=42 (ES).
Bars: [20, 26, 32, 42, 53] -> [32, 37, 42, 47, 48, 53] (refined: half-gaps (neighbours and midpoints)).

- EndTime: NQ [113000, 163000, 213000], ES [113000, 163000, 213000] (clock time, the list's step)
- StartTime: NQ [50000, 90000, 130000], ES [50000, 90000, 130000] (clock time, the list's step)
- StopLossTicks: NQ [80, 120, 160], ES [16, 24, 32] (refined: half-gaps)
- TakeProfitTicks: NQ [160, 240, 320], ES [32, 48, 64] (refined: half-gaps)

Sets per market per bar period: 81; per market: 486.
