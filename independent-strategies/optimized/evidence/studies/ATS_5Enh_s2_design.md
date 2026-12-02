# 5Enh: second grid (automatic rule), 5Enh

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5184 sets per market.

First-grid choice: ExitCrossoverBars=2, SessionEndTime=100000, SessionStartTime=23000, StopLossTicks=160, TakeProfitTicks=80, UseMaxDailyTrades=True, UseStopLoss=True, UseTakeProfit=False, UseTrailingStop=False, BarMinutes=22 (NQ); ExitCrossoverBars=2, SessionEndTime=100000, SessionStartTime=23000, StopLossTicks=32, TakeProfitTicks=16, UseMaxDailyTrades=True, UseStopLoss=True, UseTakeProfit=False, UseTrailingStop=False, BarMinutes=22 (ES).
Bars: [22, 33, 44] -> [10, 16, 22, 33] (lower edge, beyond it).

- ExitCrossoverBars: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- SessionEndTime: NQ [20000, 60000, 100000], ES [20000, 60000, 100000] (lower edge, beyond it, by the list's step)
- SessionStartTime: NQ [23000], ES [23000] (lower edge, beyond it, by the list's step)
- StopLossTicks: NQ [160], ES [32] (upper edge is an 'off' value: kept)
- TakeProfitTicks: NQ [40, 60, 80], ES [8, 12, 16] (lower edge, beyond it)

Sets per market per bar period: 27; per market: 108.
