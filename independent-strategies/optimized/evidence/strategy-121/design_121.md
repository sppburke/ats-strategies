# Prespecified search for Strategy 121

Recorded before examining search returns. Each class has one common grid on NQ and ES. Bar sizes are 500, 700, 1,000, 1,500, 2,000 and 3,000 trades for A, and 2, 3, 4, 5, 6, 8, 10 and 15 minutes for B and C.

| Control | Levels in NQ units | Replica |
|---|---|---|
| CloseLocMax | 0.20, 0.34, 0.50 | 0.34 |
| StopTicks | 15, 30, 60 | 30 |
| TargetTicks | 80, 160, 240 | 160 |
| MaxBarsInTrade | 8, 20, 40 | 20 |
| StartTime | replica −60, replica, replica +60 minutes | A 01:45, B 22:00, C 09:45 |
| EndTime | replica −60, replica, replica +60 minutes | A 05:30, B 01:45, C 12:15 |
| MinBarDelta | 0, 10, 30 contracts | 0 |
| MinDeltaSl | 0, 5, 15 contracts | 0 |

Include the reference, all single-factor changes, all two-factor changes, and the complete three-level factorial within each of these three groups: (CloseLocMax, StopTicks, TargetTicks, MaxBarsInTrade), (StartTime, EndTime, MinBarDelta, MinDeltaSl), (CloseLocMax, StopTicks, StartTime, MinBarDelta). All other controls stay at reference within a group. Crossing the resulting 273 distinct tuples with each period gives 1,638 A sets and 2,184 each for B and C per market. Id 0 always denotes the documented deployment. Direction is Long, size is one, the time filter and window flattening are enabled. ES and MES stop and target distances are one fifth of the NQ distances, rounded to the nearest whole tick, minimum one. MNQ uses the NQ distances. The volume thresholds, bar period, window and holding limits are shared.

Score by session of exit, assigning zero net dollars to every observed exchange session without exits. Start on 2025-12-08. NQ ends 2026-11-25 and ES ends 2026-11-13 inclusive. The first half ends immediately before 2026-06-01. In each interval compute the mean of NQ and ES daily net Sharpe ratios, using population standard deviation and annualization by sqrt(252). A zero standard deviation scores zero, following the earlier tick studies. F denotes the full score and G the smaller of the two half scores.

A neighbourhood includes the set and every tested set differing by exactly one **consecutive** level on one axis (including bar size), other axes identical. The mean includes every such neighbour, even when the neighbour itself fails eligibility. Across the full interval require 30 NQ round trips. Disallow a set if more than 5% of its trades took strictly longer than ten hours on either market and the documented settings on that same market were at or below 5%. Among eligible sets rank by neighbourhood mean G, then own G, then own F, then lower set id. Deliver the leader only when its neighbourhood mean G, own G and own F each strictly exceed the corresponding documented value. Otherwise retain the documented set. Report the best holding-rule exclusion that otherwise meets the trade count if any.

For the independent chronological check, use only first-half fills, impose the same 5% rule relative to the first-half reference and require 15 NQ trades. Rank by neighbourhood mean first-half F, then own first-half F, then lower id. Deliver this training leader only if both first-half figures strictly exceed their respective first-half reference. Evaluate the resulting setting on the untouched second half. Report positive shares over every set, with no eligibility filter.

Post-selection checks never affect the choice. Re-simulate doubled costs, including twice the fee and adverse ticks and an extra contemporaneous half-spread on each market or stop fill. Re-run the delivered controls over seven bar sizes, keeping the centre size and stepping by max(1, round(size/50)) in each direction, shifting the range upwards for small sizes. Report best-five-session net divided by total net where total net is positive, plus the raw dollar amounts. Attribute P&L, long-hold counts and duration to exit session month; additionally split elapsed long exposure at Central calendar-month boundaries. Inspect both chosen and reference where available. Micro-market returns are secondary checks over the available overlap and do not enter the selection.
