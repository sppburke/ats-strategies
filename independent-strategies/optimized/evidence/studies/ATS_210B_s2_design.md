Second stage for Strategy 210B, laid out at 2026-11-29 07:00:49 Central, before any optimizer run of 210B: neither its
first grid nor this one had started. The runs of 210B that existed were the replication's and the check against the
replica, all at the reference set-up on one-minute bars.

Why. 210B's class is 210A's with three additions (a cap on a pyramided position, a switch that reverses the signal, a
filter by weekday and hour), and its reference set-up leaves all three off: `MaxPyramidContracts` 1, `ReverseSignals`
off, `CalendarCells` empty. With those values the two classes run the same bar logic (compared line by line in the
research classes), so 210B's reference set-up is 210A's rule with a stop of 1.5 and a target of 6 times ATR in place
of 1 and 4. 210A's first grid, on the author's one-minute bars, has no set that pays after costs on NQ or on ES, and
its sets with a stop of 1.5 and a target of 6 times ATR are sets of 210B's first grid too. I therefore expect 210B's
first grid, which is laid out on one-minute bars only, to end the same way, and I lay out the longer bar periods for it
now instead of after its results. The note written for 210A's second grid gives the reasoning and the figures of the
rough replay I looked at first (`evidence/studies/ATS_210A_s2_design.md` in the delivered folder); the replay's settings,
a stop of 1.5 and a target of 6 times ATR with two entries a day in the session 09:35 to 15:55, are a set of 210B's
grid.

What is tested. 210B's first grid again, unchanged, on NQ and on ES, on bars of 5, 10, 15, 30 and 60 minutes:

- StopAtrMult 0.75, 1.5, 2.25. TargetAtrMult 3, 6, 9. MaxTradesPerDay 2, 4, 6.
- StartTime 02:00, 09:35. EndTime 15:55, 22:00. AtrPeriod 8, 14, 20.

That is 324 sets on each of five bar periods, 1,620 sets per instrument. Everything else stays at the first grid's fixed
values: `MaxPyramidContracts` 1, `ReverseSignals` off, `CalendarCells` empty, DailyLossLimit out of reach. Earlier
trials counted in this study's deflated Sharpe ratio: 210B's own first grid of 324 sets and the fourteen replays, 338.
210A's two grids are not counted here, though they test the same rule: read 210B's figures with that in mind.

Candidates, fixed now. `s2`: the choice of the selection rule over the whole second grid. `s2c`: the rule's choice
among the sets that enter only in the reference set-up's session, StartTime 09:35 and EndTime 15:55, when `s2` is not
one of them. Both go to the final comparison against the first grid's candidates and the reference set-up under the
same rule as for every strategy: the highest final score is delivered if it beats the reference set-up.

What would count against it. As for 210A: a choice that scores above zero on NQ only, or only before 2024, or that sits at
the 60-minute edge of the grid, is weak evidence, and the README will say which of these applies. 210A and 210B are one
rule; if both deliver a version, they are one bet and not two.
