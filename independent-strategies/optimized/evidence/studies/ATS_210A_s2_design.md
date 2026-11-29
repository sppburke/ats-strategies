Second stage for Strategy 210A, laid out at 2026-11-29 06:56:28 Central, before any run of it.

Why. No set of the first grid pays after costs. The first grid ran the class on one-minute bars, the author's data
series, with 324 sets per instrument (stop 0.5, 1 or 1.5 times ATR; target 2, 4 or 6 times ATR; 2, 4 or 6 entries a day;
start 02:00 or 09:35 Central; end 15:55 or 22:00; ATR period 8, 14 or 20). Its study finds a positive net result after
costs in 0% of the sets on NQ and in 0% on ES (`evidence/studies/ATS_210A_s1.txt` in the delivered folder). In the final comparison the two candidates
it produced score -1.46 (`s1b`) and -1.48 (`s1`) against -4.17 for the reference set-up. With one-minute fills `s1` makes
4,056 trades on NQ for $33,715 before costs, about $8 a trade, and 4,060 on ES for $7,875, about $2 a trade. A round
trip costs more than that on either instrument: in those runs the cost model charges 3.5 ticks, about $17.50, a round
trip on NQ and 1.8 ticks, about $22, on ES. The rule finds a direction; on one-minute bars the move it catches is
smaller than the cost of trading it.

The lever left that does not touch the form of the entry rule is the bar period: the rule (follow the sign of the
eight-bar net change of the close when the mean absolute one-bar change divided by ATR lies between 0.55 and 1.5), the
stop and the target are all stated in bars and in multiples of ATR, so on a longer bar period the same rule trades a
larger move against the same cost.

What I looked at before laying this out. A rough replay of the rule off the test machine (`tools/sim210.py` in the delivered folder: the local
one-minute bars, market orders filled at the next one-minute open, stop before target inside one minute, the class's
rule that a target can block an entry left out, a flat cost of $15 a round trip on NQ and $18.75 on ES in place of the
cost model). On one-minute bars at `s1`'s settings it makes 4,056 trades and $33,680 before costs on NQ, where the test
machine's run makes 4,056 and $33,715; on ES 4,060 trades and $10,113 where the run makes 4,060 and $7,875. At the same
settings on other bar periods (trades, profit per trade before costs, Sharpe ratio of the daily result after the flat
cost, whole history and since 2024):

| Bars | NQ trades | NQ $/trade | NQ Sharpe | NQ since 2024 | ES trades | ES $/trade | ES Sharpe | ES since 2024 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 min | 4,056 | 8.30 | -0.31 | -0.29 | 4,060 | 2.49 | -1.46 | -1.39 |
| 2 min | 4,052 | -9.03 | -0.89 | -1.08 | 4,057 | 2.72 | -1.00 | -1.26 |
| 3 min | 4,024 | 9.77 | -0.16 | -0.66 | 4,043 | 11.83 | -0.36 | -0.43 |
| 5 min | 3,925 | 15.24 | 0.01 | 0.00 | 3,959 | 6.25 | -0.55 | -0.25 |
| 10 min | 3,684 | 38.55 | 0.38 | 0.69 | 3,709 | 10.22 | -0.26 | 0.22 |
| 15 min | 3,429 | 31.82 | 0.23 | 0.18 | 3,482 | 10.26 | -0.22 | -0.49 |
| 30 min | 2,919 | 35.22 | 0.21 | -0.40 | 2,914 | 15.70 | -0.06 | -0.40 |
| 60 min | 2,152 | 86.88 | 0.56 | 0.62 | 2,127 | 6.71 | -0.16 | -0.02 |

These fourteen replays on bar periods other than one minute are looks at the data and count as earlier trials below.
They are not results: the figures that count are the test machine's.

What is tested. The first grid again, unchanged, on NQ and on ES, on bars of 5, 10, 15, 30 and 60 minutes:

- StopAtrMult 0.5, 1, 1.5. TargetAtrMult 2, 4, 6. MaxTradesPerDay 2, 4, 6.
- StartTime 02:00, 09:35. EndTime 15:55, 22:00. AtrPeriod 8, 14, 20.

That is 324 sets on each of five bar periods, 1,620 sets per instrument. Everything else stays at the first grid's fixed
values (DailyLossLimit out of reach, as in the first grid). Bar periods of 2 and 3 minutes are left out: the replay
shows them no better than one minute, and they take the most machine time. Earlier trials counted in this study's
deflated Sharpe ratio: the first grid's 324 sets and the fourteen replays, 338.

What the bar period does to the class. The class closes its position 30 seconds before the session ends at any bar
period (`IsExitOnSessionCloseStrategy`), so no version carries a position over the daily break. The window's clock
times are compared with the time a bar closes, so on 60-minute bars a start of 09:35 admits the first entry at the bar
that closes at 10:00. The count of entries a day and the eight-bar window are in bars: on 60-minute bars the window
looks back eight hours, which reaches into the previous session. This is the same rule on a slower clock, not the
author's one-minute strategy; the README says so where it reports the result.

Candidates, fixed now. `s2`: the choice of the selection rule over the whole second grid. `s2c`: the rule's choice
among the sets that enter only in the reference set-up's session, StartTime 09:35 and EndTime 15:55, when `s2` is not
one of them. Both go to the final comparison against `s1`, `s1b` and the reference set-up under the same rule as
before: the highest final score is delivered if it beats the reference set-up.

What would count against it. A choice that scores above zero on NQ only, or only before 2024, or that sits at the 60-minute
edge of the grid, is weak evidence and the README will say which of these applies.
