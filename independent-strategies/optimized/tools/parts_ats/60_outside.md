## Studied outside the Strategy Analyzer: 121A, 121B, 121C and 132

Four replicas could not go through the study of the others (grids in the Strategy Analyzer over 2019 to 2026). Their record is short: a year of ticks for 121, three months of replay days for 132. Their class files are in `tick-and-replay/`.

### Strategies 121A, 121B, 121C: `Strategy121AOptimized`, `Strategy121BOptimized`, `Strategy121COptimized`

Long only: a bar that closes near its low while its delta (volume at the ask less volume at the bid) and the delta since its low print are positive is bought at the next bar's open, with a stop, a target, a limit on the bars held and a window of hours. The bars are NinjaTrader's Order Flow Volumetric bars, which need ticks, and the tick history starts in late November 2025: no long back-test exists, and an optimization of such bars in the Analyzer was out of reach. So the three were searched with a simulator on the exported ticks (NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13; written before the search: 1,638 sets for A, 2,184 each for B and C, the same on NQ and ES with ES distances a fifth; the score is the mean Sharpe ratio of the two minis' daily net results, the choice the best neighbourhood mean of the smaller half-period score; market orders at the next print's quote plus one adverse tick, $2.50 a contract and side, $0.85 on the micros).

**The simulator against NinjaTrader** (the replica's Analyzer runs at Standard fills): A: 611 of 617 trades equal in side, times and prices; B: 884 of 884 trades equal in side, times and prices; C: 548 of 548 trades equal in side, times and prices. The differences of A fall on days whose stored ticks were rewritten after the runs (2025-12-10 to 12). **NinjaTrader's own runs of the optimized classes** (Strategy Analyzer on the test machine, 2026-12-01, Order Flow Volumetric bars, Standard fills, the same dates): at the replica's settings on NQ the port's trades are NinjaTrader's in side, entry and exit time and price for A 473 of 474 (the other on 2025-12-10), B 674 of 674, C 430 of 430; at the delivered settings on the four markets A: NQ 182 of 182, ES 322 of 323, MNQ 575 of 575, MES 172 of 172; B: NQ 124 of 124, ES 144 of 144, MNQ 89 of 89, MES 107 of 107; C: NQ 98 of 98, ES 121 of 121, MNQ 34 of 34, MES 58 of 58 (the one difference of A on ES is the exit of a trade of 2025-12-05).

**Result: no set of any of the three makes money in both halves of the year on both minis.** Every one of the 6,006 sets has a negative score in its weaker half (the score is the mean of the two minis' Sharpe ratios). In dollars, 12 sets (three of B, nine of C) made money in both halves with one NQ and one ES contract together, the delivered B among them (+$117.50 and +$1,335: it gains on NQ in both halves and loses on ES in both); on NQ alone 47 sets did, on ES alone one, on both minis separately none (corrected on 2026-12-01 after an independent check: this paragraph had said that no set makes money in both halves). The delivered settings of A and C lose less than the author's, and that is all. The three are delivered because the author's own settings lose more, not because they earn anything. Weak evidence by length alone (twelve months).

| | Replica's settings | Delivered settings |
|---|---|---|
| **A** (overnight, 1,000-tick Order Flow bars, 01:45 to 05:30 Central) | 1,000 prints, 01:45 to 05:30, close in the lowest 34% of the bar, stop/target 30/160 ticks (ES 6/32), at most 20 bars | 1,500 prints, 01:45 to 05:30, close in the lowest 20% of the bar, stop/target 60/160 ticks (ES 12/32), at most 20 bars |
| score (first / second half) | −5.46 (−6.09 / −5.04) | −1.12 (−0.29 / −2.10) |
| NQ | −$10,240 net, −$41 a day, Sharpe −1.50, 483 trades, largest drawdown $13,685 | −$2,625 net, −$10 a day, Sharpe −0.45, 182 trades, largest drawdown $4,730 |
| ES | −$40,240 net, −$166 a day, Sharpe −9.42, 888 trades, largest drawdown $40,240 | −$7,765 net, −$32 a day, Sharpe −1.79, 328 trades, largest drawdown $11,538 |
| MNQ (own ticks, the mini's settings, after the choice) | −$6,259 net, −$25 a day, Sharpe −4.39, 1,626 trades, largest drawdown $6,467 | −$1,873 net, −$7 a day, Sharpe −1.56, 575 trades, largest drawdown $2,358 |
| MES (own ticks, the mini's settings, after the choice) | −$2,277 net, −$9 a day, Sharpe −5.83, 541 trades, largest drawdown $2,330 | −$1,061 net, −$4 a day, Sharpe −3.53, 172 trades, largest drawdown $1,119 |
| costs doubled | n/a | score −3.39 |
| bar sizes around the choice with a positive score | | 0 of 7 |
| chosen on the first half alone, read in the second | | score −3.05 |
| **B** (across midnight, 5-minute Order Flow bars, 22:00 to 01:45 Central) | 5 minutes, 22:00 to 01:45, close in the lowest 34% of the bar, stop/target 30/160 ticks (ES 6/32), at most 20 bars | 15 minutes, 22:00 to 01:45, close in the lowest 20% of the bar, stop/target 60/240 ticks (ES 12/48), at most 20 bars |
| score (first / second half) | −4.25 (−4.43 / −4.17) | −0.13 (−0.07 / −0.23) |
| NQ | −$14,380 net, −$57 a day, Sharpe −1.64, 683 trades, largest drawdown $17,005 | $4,390 net, $17 a day, Sharpe 0.66, 124 trades, largest drawdown $6,515 |
| ES | −$27,708 net, −$114 a day, Sharpe −6.86, 749 trades, largest drawdown $27,710 | −$2,938 net, −$12 a day, Sharpe −0.92, 145 trades, largest drawdown $5,230 |
| MNQ (own ticks, the mini's settings, after the choice) | −$1,440 net, −$6 a day, Sharpe −1.92, 574 trades, largest drawdown $1,621 | $307 net, $1 a day, Sharpe 0.54, 89 trades, largest drawdown $326 |
| MES (own ticks, the mini's settings, after the choice) | −$3,643 net, −$15 a day, Sharpe −9.38, 663 trades, largest drawdown $3,643 | −$727 net, −$3 a day, Sharpe −3.07, 111 trades, largest drawdown $727 |
| costs doubled | n/a | score −1.71 |
| bar sizes around the choice with a positive score | | 1 of 7 |
| chosen on the first half alone, read in the second | | score −1.12 |
| **C** (daytime, 5-minute Order Flow bars, 08:45 to 12:15 Central) | 5 minutes, 09:45 to 12:15, close in the lowest 34% of the bar, stop/target 30/160 ticks (ES 6/32), at most 20 bars | 15 minutes, 08:45 to 12:15, close in the lowest 20% of the bar, stop/target 60/160 ticks (ES 12/32), at most 20 bars, bar delta above 30 |
| score (first / second half) | −4.32 (−2.73 / −6.18) | −1.01 (−1.25 / −0.75) |
| NQ | −$15,775 net, −$63 a day, Sharpe −2.48, 429 trades, largest drawdown $17,785 | −$1,705 net, −$7 a day, Sharpe −0.35, 98 trades, largest drawdown $5,260 |
| ES | −$20,728 net, −$85 a day, Sharpe −6.15, 493 trades, largest drawdown $20,728 | −$4,268 net, −$18 a day, Sharpe −1.68, 121 trades, largest drawdown $4,460 |
| MNQ (own ticks, the mini's settings, after the choice) | −$1,453 net, −$6 a day, Sharpe −2.82, 289 trades, largest drawdown $1,481 | $367 net, $1 a day, Sharpe 1.09, 34 trades, largest drawdown $226 |
| MES (own ticks, the mini's settings, after the choice) | −$2,064 net, −$8 a day, Sharpe −8.06, 342 trades, largest drawdown $2,064 | −$404 net, −$2 a day, Sharpe −2.35, 57 trades, largest drawdown $404 |
| costs doubled | n/a | score −2.43 |
| bar sizes around the choice with a positive score | | 0 of 7 |
| chosen on the first half alone, read in the second | | score −3.28 |

Share of the sets with a positive score over the whole period: A 0.00%, B 0.05%, C 0.46%. `evidence/strategy-121/` holds the design, the simulator's results and every set. The class files need NinjaTrader's Order Flow + bars and tick data; they were left out of every book and of the capacity study.

### Strategy 132: `Strategy132Optimized`

At the close of every bar the size shown at the best ask is compared with the size at the best bid. Quote sizes exist in real time and in Market Replay only, so there is no history for a back-test: the search ran on the Market Replay days NinjaTrader's server still gave on 2026-12-01, 60 sessions from 2026-09-03 to 2026-11-30 (contract 09-26 until 09-11, then 12-26; NQ's files of 10-30 and 11-12 repeat part of the day with shifted times and that of 11-05 is empty, so these three sessions are left out; the Sunday evenings were not downloaded). The replay files were reduced to one line a minute with the quotes before the minute's first trade and at fixed delays after it: by a reader of the files written for this (its records equal NinjaTrader's own dump of two days, 40.9 million records, in every field; its minute lines equal those made from NinjaTrader's dumps on 9,578 of 9,579 compared minutes (the other one is the first minute of a file), and the recorded closes and volumes equal the stored minute bars on all but a few minutes of the December contract's sessions: from 2026-09-14 to 11-25, NQ 6 closes and 35 volumes of 63,658 minutes differ, in 17 of 53 sessions, ES 9 closes and 44 volumes of 69,167, in 21 sessions; an earlier sentence here said every session, corrected after the independent check of 2026-12-01).

**Design** (written before the search, `evidence/strategy-132/DESIGN.md`): 2,880 sets: bar length, start and end of the window, the smallest difference in contracts that counts (`MinSizeDifference`, new; the replica's is 1), direction, window on or off. Orders meet the quotes 0.1 s after the bar's closing trade plus one adverse tick, $2.50 a contract and side ($0.85 on the micros).

| | Replica's settings | Delivered settings |
|---|---|---|
| settings | 5-minute bars, 09:45 to 11:45, both directions, difference 1 | 2-minute bars, 10:45 to 12:45, long only, difference 5 |
| score (first / second half) | −1.78 (−2.73 / −1.64) | 1.55 (0.71 / 2.19) |
| NQ | $29,435 net, $491 a session, Sharpe 2.26, 517 trades | $2,770 net, $46 a session, Sharpe 0.35, 32 trades; best five sessions $19,830 |
| ES | −$42,690 net, −$712 a session, Sharpe −5.82, 733 trades | $14,950 net, $249 a session, Sharpe 2.75, 60 trades; best five sessions $16,675 |
| MNQ (own replay, not part of the choice) | −$7,173 net, −$120 a session, Sharpe −6.00, 623 trades | −$1,018 net, −$17 a session, Sharpe −1.49, 53 trades |
| MES (own replay, 12 sessions only) | −$452 net, −$38 a session, Sharpe −6.49, 143 trades | −$126 net, −$11 a session, Sharpe −5.21, 11 trades |
| costs doubled (NQ / ES) | | $1,940 / $12,394 |
| sizes and quotes as Playback hands them over (NQ / ES) | | $930 (18 trades) / $9,125 (60) |
| fills 0.05, 0.25, 1 and 5 s after the trade (NQ / ES) | | $2,875 / $14,900, $2,605 / $14,925, $2,520 / $14,825, $2,420 / $14,738 |
| score by bar length | | 1 min 1.10, 2 min 1.55, 3 min 1.62, 4 min 1.35, 5 min 1.09 |
| chosen on the first 31 sessions alone | | 15-minute bars, 09:45 to 11:45, long only, difference 2: score 0.79 in the rest |

**What this is worth: very little.** 38% of the sets have a positive score, 15% in both halves; the rule's winner has 32 trades on NQ and 60 on ES. On ES it buys in every one of the 60 sessions (some ask in these two hours always shows five contracts more than the bid) and sells at the window's end, so its gain there is the market's own drift between 10:45 and 12:45 in these three months; on NQ its five best sessions earn several times its net result, and both micros lose at the same settings. The class is delivered with the rule's choice because the rule was written before; the replica's settings lose on three of the four markets. It is left out of every book and of the capacity study, and it carries the weak-evidence flag. Run it on a simulated account first.

**A correction (2026-12-01, found by an independent check of the round):** the first run of this search took 61 sessions (from 2026-09-02, one more than the design names) and halves of 30 and 31 sessions. Run again as the design is written (60 sessions from 2026-09-03, halves of 31 and 29), it makes the same choice. The figures in the table come from `evidence/strategy-132/result_132_design.json`. The file `result_132.json` records the superseded first run.

**In NinjaTrader's Market Replay** (NQ 12-26, the session of 2026-11-25, replayed on 2026-12-01): the optimized class with the replica's settings (5-minute bars) made 3 trades, the replica 3, the same trades; at its defaults (2-minute bars, 10:45 to 12:45, long only, difference 5) it made 1 trade (long 11:28 at 25,490.00, out 12:46 at 26,014.75), the study's simulator 1 on that session from 11:02 (long at 25,320.25, out at 26,011.00). The simulator's signals that session (the sizes just before the first trade after the bar's end): 11:02 (6 contracts at the ask, 1 at the bid) and 11:28 (8 contracts at the ask, 1 at the bid); the class in Market Replay did not see the one at 11:02, so the simulator entered earlier and lower and left at about the same price. One session says little; it shows that the sizes at the bar's close decide the entry, and that the moment at which they are read matters.
