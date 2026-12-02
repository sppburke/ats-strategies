# 3EnhFeb: second grid (automatic rule), 3EnhFeb

Written by auto_s2.py before any run of this grid. Rule (a decision made unasked, see the running list): settings whose first-grid choice sits on the edge of their list get two further values beyond it (spaced by about a quarter of the chosen value; clock times by the list's step), unless the list's last value works as "off" (three times the value before it, or more); settings whose choice is inside their list get the chosen value with half the smaller gap to its neighbours on each side; bar periods likewise, plus the neighbours and the midpoints to them; a level of a bounded indicator (0 to 1, 0 to 100) goes beyond its edge by the list's own step and never over the bound; the other settings keep the chosen value and every setting the first grid holds fixed keeps that value. Settings marked dropped stay at the chosen value because the grid is capped at 2000 sets per market. The form of the entry rule is not touched; the reference set-up is not part of the grid. Earlier trials counted against this grid's choice: the first grid's 4608 sets per market.

First-grid choice: BothDirectionsStartTime=83000, DailyLossLimit=500, FirstShortStartTime=50000, MaxDailyTrades=3, SecondLongStartTime=110000, SecondShortStartTime=140000, SessionEndTime=150000, SessionStartTime=10000, StopLossTicks=120, TakeProfitTicks=160, BarMinutes=135 (NQ); BothDirectionsStartTime=83000, DailyLossLimit=250, FirstShortStartTime=50000, MaxDailyTrades=3, SecondLongStartTime=110000, SecondShortStartTime=140000, SessionEndTime=150000, SessionStartTime=10000, StopLossTicks=24, TakeProfitTicks=32, BarMinutes=135 (ES).
Bars: [55, 88, 135] -> [88, 135, 169, 203] (upper edge, beyond it).

- BothDirectionsStartTime: NQ [83000], ES [83000] (upper edge, beyond it, by the list's step (values dropped: grid cap))
- DailyLossLimit: NQ [500], ES [250] (lower edge, beyond it (values dropped: grid cap))
- FirstShortStartTime: NQ [50000, 60000], ES [50000, 60000] (upper edge, beyond it, by the list's step (values dropped: grid cap))
- MaxDailyTrades: NQ [2, 3], ES [2, 3] (lower edge, beyond it (values dropped: grid cap))
- SecondLongStartTime: NQ [100000, 110000], ES [100000, 110000] (lower edge, beyond it, by the list's step (values dropped: grid cap))
- SecondShortStartTime: NQ [140000, 150000], ES [140000, 150000] (upper edge, beyond it, by the list's step (values dropped: grid cap))
- SessionEndTime: NQ [140000, 150000], ES [140000, 150000] (lower edge, beyond it, by the list's step (values dropped: grid cap))
- SessionStartTime: NQ [0, 10000], ES [0, 10000] (lower edge, beyond it, by the list's step)
- StopLossTicks: NQ [120, 150], ES [24, 30] (upper edge, beyond it (values dropped: grid cap))
- TakeProfitTicks: NQ [160, 200], ES [32, 40] (upper edge, beyond it (values dropped: grid cap))

Sets per market per bar period: 256; per market: 1024.
