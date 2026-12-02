# 2Enh: second grid (automatic rule), 2Enh

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 5832 sets per market.

First-grid choice: ADXPeriod=19, ADXRLag=6, MACDFast=12, MaxDailyTrades=3, StopLossTicks=280, TakeProfitTicks=80, UseSessionFilter=True, BarMinutes=60 (NQ); ADXPeriod=19, ADXRLag=6, MACDFast=12, MaxDailyTrades=3, StopLossTicks=56, TakeProfitTicks=16, UseSessionFilter=True, BarMinutes=60 (ES).
Bars: [24, 36, 48, 60] -> [48, 60, 75, 90] (upper edge, beyond it).

- ADXPeriod: NQ [19, 24, 29], ES [19, 24, 29] (upper edge, beyond it)
- ADXRLag: NQ [2, 4, 6], ES [2, 4, 6] (lower edge, beyond it)
- MACDFast: NQ [10, 12, 14], ES [10, 12, 14] (refined: half-gaps)
- MaxDailyTrades: NQ [3], ES [3] (refined: half-gaps (dropped: grid cap))
- StopLossTicks: NQ [280, 350, 420], ES [56, 70, 84] (upper edge, beyond it)
- TakeProfitTicks: NQ [40, 60, 80], ES [8, 12, 16] (lower edge, beyond it)

Sets per market per bar period: 243; per market: 972.
