# 1Enh: second grid (automatic rule), 1Enh

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5760 sets per market.

First-grid choice: AllowShorts=False, LinRegPeriod=14, SessionStartTime=23000, UseAdaptiveDirection=False, UseHMMFilter=True, UseSessionFilter=True, UseStopLoss=True, UseTakeProfit=False, VWMAPeriod=20, BarMinutes=28 (NQ); AllowShorts=False, LinRegPeriod=14, SessionStartTime=23000, UseAdaptiveDirection=False, UseHMMFilter=True, UseSessionFilter=True, UseStopLoss=True, UseTakeProfit=False, VWMAPeriod=20, BarMinutes=28 (ES).
Bars: [21, 28, 35, 42, 49] -> [21, 24, 28, 32, 35] (refined: half-gaps (neighbours and midpoints)).

- LinRegPeriod: NQ [11, 14, 17], ES [11, 14, 17] (refined: half-gaps)
- SessionStartTime: NQ [23000], ES [23000] (lower edge, beyond it, by the list's step)
- VWMAPeriod: NQ [20, 25, 30], ES [20, 25, 30] (upper edge, beyond it)

Sets per market per bar period: 9; per market: 45.
