# 101v2: second grid (automatic rule), 101v2

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 2592 sets per market.

First-grid choice: LongRsiLower=55.0, RewardToRiskRatio=3.0, RiskPerTradePoints=10.0, SessionEndHour=13.0, SessionStartHour=9.0, ShortRsiUpper=60.0, TrailingStopDistance=1.25, TrailingStopTrigger=1.0, BarMinutes=90.0 (NQ); LongRsiLower=55.0, RewardToRiskRatio=3.0, RiskPerTradePoints=5.0, SessionEndHour=13.0, SessionStartHour=9.0, ShortRsiUpper=60.0, TrailingStopDistance=1.25, TrailingStopTrigger=1.0, BarMinutes=90.0 (ES).
Bars: [60, 90, 120] -> [60, 75, 90, 105, 120] (refined: half-gaps (neighbours and midpoints)).

- LongRsiLower: NQ [55, 70, 85], ES [55, 70, 85] (upper edge, beyond it (a level between 0 and 100))
- RewardToRiskRatio: NQ [3.0, 3.75, 4.5], ES [3.0, 3.75, 4.5] (upper edge, beyond it)
- SessionEndHour: NQ [11, 12, 13], ES [11, 12, 13] (lower edge, beyond it)
- SessionStartHour: NQ [9, 10, 11], ES [9, 10, 11] (upper edge, beyond it)
- ShortRsiUpper: NQ [52, 60, 68], ES [52, 60, 68] (refined: half-gaps)
- TrailingStopDistance: NQ [1.25], ES [1.25] (fixed at the chosen value: there is no valid value beyond the edge)
- TrailingStopTrigger: NQ [1.0], ES [1.0] (fixed at the chosen value: there is no valid value beyond the edge)

Sets per market per bar period: 243; per market: 1215.
