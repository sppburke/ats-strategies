Second stage for Strategy 115, laid out at 2026-11-29 04:25:31 Central, before any run of it.

Why. The first-stage choice (60-minute bars, window 08:30 to 16:00 Central, close at the window's end on, PfePeriod 20,
PfeSmooth 10) has two weaknesses that the first grid could not look at. Its PfePeriod of 20 is the largest value that grid
tested. And 1,955 of its 3,968 NQ trades end at 16:00 Central, when NinjaTrader closes the position at the end of the
futures session. That minute is thin: in the cost model the version's participation-limit size on NQ is zero, while its
entries, which fill at 09:01 to 15:01, fall in liquid minutes.

What is tested. One grid on NQ and on ES, on bars of 60, 90 and 120 minutes (three of the five bar periods of the first
grid, the ones between which its results hardly differed):

- StartTime 07:30, 08:30, 09:30 (the first grid stepped by two hours: 06:30, 08:30, 10:30).
- EndTime 14:00, 15:00, 16:00 (the first grid stepped by four hours: 12:00, 16:00, 20:00).
- FlattenAtWindowEnd on (the reference set-up's value and the first stage's choice).
- PfePeriod 14, 20, 26, 32, 40 (the first grid: 8, 14, 20).
- PfeSmooth 6, 10, 14 (as in the first grid).

That is 405 sets per instrument. The first grid's 5,940 sets count as earlier trials in this study's deflated Sharpe ratio.

What the window end does. The class treats a bar as inside the window when its closing time is at or after StartTime and
before EndTime, and on the first bar outside the window it closes the position at the open of the next bar. On 60-minute
bars an EndTime of 15:00 therefore closes the day's last position at about 15:00 Central, the close of the cash market
(the fill is stamped 15:01), and takes its last entry at 14:01. An EndTime of 14:00 closes at about 14:00. An EndTime of
16:00 is the first stage's choice and leaves the last position to the session close. On 120-minute bars, whose bars close
on the odd hours, EndTime 14:00 and 15:00 both close at about 15:00. On 90-minute bars EndTime 15:00 closes at about 15:30.

Candidates, fixed now:

- s2: the choice of the same selection rule on this grid.
- s2c: the choice of the same rule among the sets whose last position of the day is closed at the cash close (EndTime
  15:00 on 60- or 120-minute bars, and EndTime 14:00 on 120-minute bars, which is the same set), when s2 is not one of them.

Both go to the final comparison with one-minute fills beside the first stage's candidates, and the delivery rule stays
what it was: the highest final score among the candidates the holding rule allows, if it beats the reference set-up. If
s2c is not the delivered version and its participation-limit size on NQ or on ES is larger than the delivered version's,
its section shows it as a labeled capacity alternative. I expect the cash-close exit to raise the participation-limit
size; whether it costs return is what the runs are for.

Only 115 gets a second stage. It is the first strategy of the order of work and the one with the largest profit, and
the box's queue for the other strategies is long.
