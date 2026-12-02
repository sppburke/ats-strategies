# 133: second grid (automatic rule), 133

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5832 sets per market.

First-grid choice: BollingerStdDev=1.5, FlattenTime=1500, MaxDailyTrades=0, StopOffsetTicks=8, Target1Pct=60, TradingEndTime=1600, TradingStartTime=1345, UseMidBandExit=True, BarMinutes=42 (NQ); BollingerStdDev=1.5, FlattenTime=1500, MaxDailyTrades=0, StopOffsetTicks=2, Target1Pct=12, TradingEndTime=1600, TradingStartTime=1345, UseMidBandExit=True, BarMinutes=42 (ES).
Bars: [18, 27, 42] -> [27, 42, 52, 62] (upper edge, beyond it).

- BollingerStdDev: NQ [1.5, 1.875, 2.25], ES [1.5, 1.875, 2.25] (upper edge, beyond it)
- FlattenTime: NQ [1500, 1800, 2100], ES [1500, 1800, 2100] (upper edge, beyond it, by the list's step)
- MaxDailyTrades: NQ [0], ES [0] (fixed at the chosen value: there is no valid value beyond the edge)
- StopOffsetTicks: NQ [8], ES [2] (kept: the two markets' lists came out of different length)
- Target1Pct: NQ [60, 75, 90], ES [12, 15, 18] (upper edge, beyond it)
- TradingEndTime: NQ [1600, 2400, 3200], ES [1600, 2400, 3200] (upper edge, beyond it, by the list's step)
- TradingStartTime: NQ [945, 1345, 1745], ES [945, 1345, 1745] (refined: half-gaps)

Sets per market per bar period: 243; per market: 972.

Changed by hand before any run: the class's clock settings are HHMM, which the rule does not know. TradingEndTime stays at the chosen 1600 (a step beyond it is no clock time), FlattenTime 1400, 1500, 1545, TradingStartTime 1145, 1345, 1545. Sets per market per bar period: 81.

Extension (2026-12-01 13:22 Central, after the study of the runs above and before any run of the extension): the choice sits on the longest bar period of both grids (62 minutes), so the bar periods [71, 84, 99, 124] are added with the same sets; the study and the choice are made again on the whole second grid (8 bar periods, 648 sets per market).
