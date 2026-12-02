# 4455: second grid (automatic rule), 4455

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 6912 sets per market.

First-grid choice: AdxRiseBars=3, ExitCrossoverBars=2, MaxDailyTrades=10, StopLossTicks=40, TakeProfitTicks=80, UseMACDExit=False, UseSessionFilter=True, UseStopLoss=False, UseTakeProfit=False, UseTrailingStop=True, BarMinutes=22 (NQ); AdxRiseBars=3, ExitCrossoverBars=2, MaxDailyTrades=10, StopLossTicks=8, TakeProfitTicks=16, UseMACDExit=False, UseSessionFilter=True, UseStopLoss=False, UseTakeProfit=False, UseTrailingStop=True, BarMinutes=22 (ES).
Bars: [22, 33, 44] -> [10, 16, 22, 33] (lower edge, beyond it).

- AdxRiseBars: NQ [3, 4, 5], ES [3, 4, 5] (upper edge, beyond it)
- ExitCrossoverBars: NQ [1, 2, 3], ES [1, 2, 3] (refined: half-gaps)
- MaxDailyTrades: NQ [10], ES [10] (upper edge is an 'off' value: kept)
- StopLossTicks: NQ [20, 30, 40], ES [4, 6, 8] (lower edge, beyond it)
- TakeProfitTicks: NQ [40, 60, 80], ES [8, 12, 16] (lower edge, beyond it)

Sets per market per bar period: 81; per market: 324.
