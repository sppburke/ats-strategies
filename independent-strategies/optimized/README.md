# Optimized versions of the independent ATS replicas

Built first on 2026-11-29, last on 2026-12-01. **These are not the author's strategies and not the author's settings.** Each class here is a copy of the source of one of the independent replicas in the folder above (`Strategy<n>Indep.cs`) under a new name. It keeps the form of the replica's entry rule, turns some of the replica's fixed numbers into settings (each file's header lists them with the replica's value) and has default settings chosen by the study described below. Every class name ends in `Optimized`, and every file says in its first lines which settings were chosen and for which instruments and bar period.

All figures are back-tests on historical bars with modeled trading costs. None is a live result, and none is advice. They are not comparable with the figures on atsforwardtest.com: those are the author's simulated forward tests on live data before costs, and the saved pages of the best-ranked deployments (115 B and 134 B) give results and no settings. Over the days of the forward test most reference set-ups here do not trade as the site's rows of the same name do ("The reference set-ups against the author's forward test").

## In short

**Of the 19 strategies in this folder, 17 get optimized default settings (115, 134, 2 Enhanced, 159, 210A, 5 Enhanced, 210B, 130, 4 Enhanced, 4455, 101v2, 120a Enhanced (July), 3 Enhanced (February), 3 Enhanced (July), 120a (June), 131 and 112) and 2 keep the reference set-up (133 and 1 Enhanced), because no candidate that keeps the holding rule beat it in the final comparison (two candidates of 1 Enhanced score higher, 0.58 and 0.61 against 0.28, but hold positions longer than ten hours where the reference does not).** **For 130, 101v2, 3 Enhanced (February), 131 and 112 (and for 133, whose reference set-up stays at −4.17) the delivered version's final score is not above zero: it does least badly among the candidates on that score, and beating the reference set-up is then not the same as paying.** The score is an average of risk-adjusted figures, not a sum of dollars: with one contract, after costs and over the whole run, 130's delivered settings net −$13,579 on NQ and −$16,088 on ES, 101v2's delivered settings net −$9,995 on NQ and −$6,669 on ES, 3 Enhanced (February)'s delivered settings net −$29,153 on NQ and −$84,128 on ES, 131's delivered settings net $6,732 on NQ and −$22,802 on ES and 112's delivered settings net −$109,927 on NQ and −$63,032 on ES. **A score above zero is not a gain on every instrument:** with one contract, after costs and over the whole run, 159's delivered settings net −$30,754 on ES and −$4,260 on MES (against $105,085 on NQ and $10,011 on MNQ), 210A's delivered settings net −$12,024 on ES and −$495 on MES (against $194,402 on NQ and $17,498 on MNQ), 5 Enhanced's delivered settings net −$18,947 on NQ and −$2,026 on MNQ (against $55,023 on ES and $3,666 on MES), 210B's delivered settings net −$5,490 on ES and −$1,313 on MES (against $228,802 on NQ and $19,816 on MNQ), 4 Enhanced's delivered settings net −$11,295 on ES (against $80,895 on NQ, $12,623 on MNQ and $2,663 on MES) and 4455's delivered settings net −$458 on NQ, −$944 on MNQ, −$8,008 on ES and −$373 on MES. A candidate is delivered only when it beats the reference set-up on the final comparison (the score of the one-minute-fill back-tests on NQ and ES, half from the whole history and half from 2024-2026). Seven things to hold against the result:

- **The settings were chosen on the same 2019-2026 history the tables show.** Each section gives walk-forward and overfitting figures from inside its grid; they test the selection rule after the fact and are not out-of-sample results. In the next-year checks inside each grid (settings chosen a year at a time from the trades of earlier years, with cost inputs that come from each combination's whole run), the selection scored below its study's own choice on the same days in 61 of 68 comparisons (one of them, 101v2 on NQ, only in the third decimal; each strategy with optimized defaults on NQ and on ES, from the instrument's own earlier years and from both instruments'), and below the grid's set that has the reference set-up's values of the settings the grid varies (what a grid holds fixed can differ from the reference run's, as the daily loss limit does for 210A) on the same days in 16 of the 44 comparisons that have such a set (5 Enhanced: 3 of its 4, 130: 3 of its 4, 4 Enhanced: 3 of its 4, 4455: 1 of its 4, 101v2: 1 of its 4, 120a Enhanced (July): 1 of its 4, 120a (June): 1 of its 4 and 131: 3 of its 4). The probability of backtest overfitting is 0.88 for 131, 0.79 for 159, 0.44 for 120a Enhanced (July), 0.40 for 120a (June), 0.40 for 5 Enhanced, 0.39 for 4 Enhanced, 0.27 for 134, 0.21 for 115, 0.21 for 4455, 0.13 for 101v2, 0.06 for 210B, 0.04 for 2 Enhanced, 0.02 for 3 Enhanced (July), 0.01 for 3 Enhanced (February), 0.01 for 112, 0.00 for 210A and 0.00 for 130. At 0.50 or more (131 and 159) the settings the rule chose on one half of the history ranked in the lower half of the grid on the other half in most splits, and the section's verdict calls the evidence weak.
- **One grid per strategy is one look.** The choices were not refined in further stages as the NinjaBot choices were (the exceptions are 115, 159 and 210A, each with a second grid laid out after its first results had been seen; 210B has a second grid laid out before its own first grid ran, with 210A's first results in view); where a section says a setting sits on the edge of its grid, the search did not find where a further step stops helping. On NQ since 2024 the delivered settings' score (the range-normalized Sharpe ratio of 2024-2026) is about the same as the reference set-up's or lower for 130 (−0.05 against −0.07).
- **Trades opened and closed at one time stamp** are a tenth of the trades or bring a quarter of the gross profit in ten runs of four replicas (133, 101v2, 112 and 2 Enhanced; independent review b21). Their winners, followed through the one-minute prices as on the pages of the author's classes, change the sign of no gross result, so nothing more is left out for that reason.
- **The form of each entry rule is the replica's; its numbers are not.** Bar periods, trading windows, indicator periods and exits were free to change, and a changed bar period, indicator period or window changes which signals become entries, so a delivered version does not take the replica's trades. The table "How trades end" shows, for each strategy, how the delivered settings change the way trades end and how long they last.
- **Where the best-scoring settings hold trades longer than ten hours and the reference set-up does not, they are not the default.** A candidate with more than 5% of its trades held longer than ten hours, against fewer than 1% for the reference set-up, is shown as a labeled alternative with its settings and results, and the default is chosen among the other candidates ("The holding rule"). This applies to 134 (alternative `s1`: score 1.17 against 0.74 for the default), 159 (alternative `s2`: score 0.56 against 0.38 for the default; none of its long trades runs into the next calendar day, so the rule bars it by its test, the length of a hold, and not by an overnight carry) and 1 Enhanced (alternative `s1b`: score 0.61 against 0.28 for the default).
- **Where another candidate earns more at the size the cost model accepts, it is shown as a labeled capacity alternative.** The size meant is the strict size: the smaller of a version's participation-limit size and its most profitable size searched ("Capacity alternatives"). This applies to 115 (`s2c`: net $846 a day at its strict sizes on NQ and ES together, against $620 for the default; score 1.25 against 1.39) and 131 (`s1b`: net $4 a day at its strict sizes on NQ and ES together, against $3 for the default; score −0.21 against −0.15). The summary table and the capacity tables use the delivered settings; the last capacity tables repeat the book with the capacity alternatives in place.
- **A class can stop trading in the back-test.** For 159, the reference set-up enters its last trade on NQ on 2022-04-19 and on ES on 2020-01-02; the delivered version does not stop: it enters its last trade on NQ on 2026-11-13 and on ES on 2026-11-13 (the runs end on 2026-11-13). The final comparison keeps the whole calendar: the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-2026 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; the trade lists show that these hold no trade), so such a version's score says little about the last years. Its section says what is known about the cause.

- **One contract of each of the 19 strategies on NQ, delivered settings:** net $758 a day, Sharpe ratio 1.12, largest drawdown $151,453; since 2024 $1,824 a day at 2.05. The same with the reference set-ups: −$581 a day, Sharpe ratio −0.99, largest drawdown $1,267,396; since 2024 −$517 a day at −0.71.
- **One contract of each of the 19 strategies on ES, delivered settings:** net $37 a day, Sharpe ratio 0.10, largest drawdown $278,168; since 2024 $469 a day at 1.08. The same with the reference set-ups: −$590 a day, Sharpe ratio −1.70, largest drawdown $1,225,363; since 2024 −$533 a day at −1.32.
- **Size.** On NQ and ES together, the model converts the standard deviation of daily net profit to capital at 0.5% daily volatility. The first allocation takes the smaller of each version's most profitable size searched and its participation-limit size. The latter is the last consecutive size from one at which the model can close every position and flags no more than a tenth of entries and no more than a tenth of exits needing market execution for exceeding the volume limit. A version gets no position when either size is zero. This gives **$3.73 million (7.5% of the $50 million aim, net $993 a day)** with 11 of the 38 positions given a size above zero (115 on NQ, 134 on NQ, 159 on NQ, 131 on NQ, 115 on ES, 134 on ES, 2 Enhanced on ES, 5 Enhanced on ES, 120a Enhanced (July) on ES, 3 Enhanced (July) on ES, 1 Enhanced on ES). Raising a zero participation-limit size to one contract before applying the same profit cap gives $4.74 million (9.5% of the $50 million aim, net $1,707 a day) and adds one contract each for 2 Enhanced on NQ, 210A on NQ, 210B on NQ, 4 Enhanced on NQ, 120a Enhanced (July) on NQ, 3 Enhanced (July) on NQ, 120a (June) on NQ, 1 Enhanced on NQ, 120a (June) on ES. The book gives $17.0 million (33.9% of the $50 million aim, net $5,106 a day) at the two-thirds Sharpe sizes capped at the most profitable sizes searched, and $42.1 million (84.2% of the $50 million aim, net $7,266 a day) at the most profitable sizes searched. The last two put orders above the participation limit, where the impact formula has no support. **None of these reaches the $250,000 a day of standard deviation that $50 million means at that volatility.** They are neither a ceiling on what could be carried nor sizes shown to be executable: "Carrying capacity" says what they rest on and what would add to them.
- **With the six delivered NinjaBot versions added** (NQ and ES, 2,035 session days from 2019-01-02; the same measure, capital at 0.5% daily volatility): **$5.32 million (10.6% of the $50 million aim; net $1,663 a day)** with each version at the smaller of its participation limit and its most profitable size, which is one contract or more for 19 of the 50 positions (four of them below their limit; 29 of the 50 meet the limit with one contract: 21 of the 38 replica and 8 of the 12 bot positions); $6.48 million (13.0% of the $50 million aim; net $2,619 a day) when the 12 others that have a profitable size trade one contract although their limit size is zero; $21.6 million (43.3% of the $50 million aim; net $7,803 a day) at the sizes that keep two thirds of each version's one-contract Sharpe ratio; and $54.4 million (108.7% of the $50 million aim; net $11,218 a day) at the sizes with the most net profit among those searched. The last two put orders above the participation limit, where the impact formula has no support.
- **With the capacity alternative of 115 (`s2c`) and 131 (`s1b`) in place of their defaults** (an alternative is not a class default; NQ and ES, each version at the smaller of its participation-limit size and its most profitable size searched): $4.66 million (9.3% of the $50 million aim; net $1,220 a day) with 11 of the 38 positions given a size above zero; with the six NinjaBot versions added, $6.17 million (12.3% of the $50 million aim; net $1,890 a day) with 19 of the 50 positions given a size above zero.
- **With every order kept inside the model's volume limits** (a replay in which orders are worked over three minutes; the classes have no setting that does this), the delivered versions on NQ and ES carry $13.72 million (27.4% of the $50 million aim; net $4,066 a day, Sharpe ratio 0.94) at the sizes that keep two thirds of each position's one-contract Sharpe ratio, and $25.15 million (50.3% of the $50 million aim; net $5,438 a day, Sharpe ratio 0.69) at the sizes with the most net profit a day. With the capacity alternatives in place: $15.86 million (31.7% of the $50 million aim; net $4,716 a day, Sharpe ratio 0.94) and $27.26 million (54.5% of the $50 million aim; net $6,093 a day, Sharpe ratio 0.71). With the six delivered NinjaBot versions added to those: $20.08 million (40.2% of the $50 million aim; net $7,361 a day, Sharpe ratio 1.16) and $35.34 million (70.7% of the $50 million aim; net $9,539 a day, Sharpe ratio 0.86).

| Strategy | Delivered settings | Instr. | Reference set-up: Sharpe, net $/day | Delivered: Sharpe, net $/day | Delivered since 2024: Sharpe, $/day | Max drawdown | Contracts with the most net profit among the sizes searched (model) | Contracts within the participation limit (model) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 115 | optimized (`s1c`) | NQ | 0.08, $8 | 1.10, $160 | 1.86, $353 | $36,169 | 14 ($925/day) | 2 |
| 115 | optimized (`s1c`) | MNQ | −0.10, −$1 | 1.00, $15 | 1.76, $33 | $3,802 | 16 ($96/day) | 1 |
| 115 | optimized (`s1c`) | ES | −0.36, −$22 | 0.80, $60 | 1.67, $148 | $34,396 | 17 ($401/day) | 9 |
| 115 | optimized (`s1c`) | MES | −0.78, −$5 | 0.57, $5 | 1.32, $12 | $3,342 | 6 ($14/day) | 5 |
| 134 | optimized (`s1c`) | NQ | 0.60, $17 | 0.59, $41 | 1.02, $94 | $22,330 | 16 ($267/day) | 3 |
| 134 | optimized (`s1c`) | MNQ | 0.74, $2 | 0.52, $4 | 1.04, $10 | $2,143 | 18 ($26/day) | 1 |
| 134 | optimized (`s1c`) | ES | −0.47, −$7 | 0.33, $11 | 0.38, $15 | $14,321 | 13 ($57/day) | 12 |
| 134 | optimized (`s1c`) | MES | −1.12, −$1 | 0.09, $0.3 | 0.14, $1 | $1,713 | 2 ($0.3/day) | 7 |
| 2 Enhanced | optimized (`s1b`) | NQ | −0.28, −$52 | 1.21, $25 | 1.22, $27 | $8,272 | 19 ($204/day) | 0 |
| 2 Enhanced | optimized (`s1b`) | MNQ | −0.15, −$3 | 0.95, $2 | 0.55, $1 | $840 | 16 ($13/day) | 0 |
| 2 Enhanced | optimized (`s1b`) | ES | −0.40, −$42 | 0.25, $3 | 0.94, $10 | $6,160 | 4 ($6/day) | 3 |
| 2 Enhanced | optimized (`s1b`) | MES | −0.42, −$5 | 0.11, $0.1 | 0.34, $0.4 | $741 | 1 ($0.1/day) | 1 |
| 159 | optimized (`s2c`) | NQ | −0.29, −$2 | 0.68, $52 | 1.77, $186 | $54,693 | 8 ($175/day) | 3 |
| 159 | optimized (`s2c`) | MNQ | −1.10, −$1 | 0.67, $5 | 1.11, $11 | $3,788 | 10 ($21/day) | 2 |
| 159 | optimized (`s2c`) | ES | −1.09, −$2 | −0.39, −$15 | 0.21, $11 | $62,288 | 0 ($0/day) | 11 |
| 159 | optimized (`s2c`) | MES | n/a (0 of 2 trades priced) | −0.75, −$3 | −0.16, −$1 | $6,081 | 0 ($0/day) | 5 |
| 210A | optimized (`s2`) | NQ | −2.14, −$124 | 0.74, $96 | 0.95, $161 | $50,865 | 16 ($605/day) | 0 |
| 210A | optimized (`s2`) | MNQ | −3.32, −$20 | 0.69, $9 | 0.82, $14 | $5,015 | 15 ($55/day) | 0 |
| 210A | optimized (`s2`) | ES | −5.22, −$159 | −0.08, −$6 | 0.41, $38 | $52,804 | 0 ($0/day) | 3 |
| 210A | optimized (`s2`) | MES | −7.24, −$24 | −0.05, −$0.4 | 0.33, $3 | $4,265 | 0 ($0/day) | 1 |
| 5 Enhanced | optimized (`s1b`) | NQ | −0.55, −$49 | −0.11, −$9 | 0.33, $37 | $65,864 | 0 ($0/day) | 0 |
| 5 Enhanced | optimized (`s1b`) | MNQ | −0.51, −$5 | −0.12, −$1 | 0.28, $3 | $7,193 | 0 ($0/day) | 0 |
| 5 Enhanced | optimized (`s1b`) | ES | −0.09, −$5 | 0.53, $27 | 0.93, $61 | $16,853 | 16 ($177/day) | 1 |
| 5 Enhanced | optimized (`s1b`) | MES | −0.04, −$0.2 | 0.50, $3 | 0.65, $4 | $2,121 | 10 ($12/day) | 0 |
| 210B | optimized (`s2`) | NQ | −1.60, −$101 | 0.68, $112 | 0.93, $199 | $59,150 | 11 ($506/day) | 0 |
| 210B | optimized (`s2`) | MNQ | −2.77, −$19 | 0.61, $10 | 0.78, $17 | $6,335 | 10 ($45/day) | 0 |
| 210B | optimized (`s2`) | ES | −4.24, −$143 | −0.03, −$3 | 0.73, $82 | $78,703 | 0 ($0/day) | 3 |
| 210B | optimized (`s2`) | MES | −6.20, −$23 | −0.10, −$1 | 0.53, $6 | $7,683 | 0 ($0/day) | 1 |
| 130 | optimized (`s1b`) | NQ | −0.23, −$4 | −0.33, −$7 | −0.29, −$7 | $17,014 | 0 ($0/day) | 2 |
| 130 | optimized (`s1b`) | MNQ | −0.26, −$0.4 | −0.42, −$1 | −0.46, −$1 | $1,948 | 0 ($0/day) | 1 |
| 130 | optimized (`s1b`) | ES | −0.40, −$8 | −0.77, −$8 | −0.37, −$4 | $17,514 | 0 ($0/day) | 9 |
| 130 | optimized (`s1b`) | MES | −0.40, −$1 | −1.30, −$1 | −0.87, −$1 | $1,948 | 0 ($0/day) | 5 |
| 4 Enhanced | optimized (`s1`) | NQ | 0.05, $8 | 0.41, $40 | 0.76, $90 | $47,198 | 25 ($383/day) | 0 |
| 4 Enhanced | optimized (`s1`) | MNQ | 0.09, $1 | 0.66, $6 | 0.87, $10 | $2,947 | 86 ($201/day) | 0 |
| 4 Enhanced | optimized (`s1`) | ES | −0.22, −$18 | −0.11, −$6 | 1.16, $66 | $72,558 | 0 ($0/day) | 0 |
| 4 Enhanced | optimized (`s1`) | MES | −0.19, −$2 | 0.35, $2 | 1.13, $6 | $3,009 | 25 ($20/day) | 0 |
| 4455 | optimized (`s1`) | NQ | −0.19, −$16 | −0.01, −$0.2 | 0.38, $17 | $22,999 | 0 ($0/day) | 0 |
| 4455 | optimized (`s1`) | MNQ | −0.21, −$2 | −0.13, −$0.5 | 0.13, $1 | $2,636 | 0 ($0/day) | 0 |
| 4455 | optimized (`s1`) | ES | −0.45, −$23 | −0.20, −$4 | −0.29, −$7 | $15,585 | 0 ($0/day) | 0 |
| 4455 | optimized (`s1`) | MES | −0.65, −$4 | −0.14, −$0.3 | −0.19, −$0.5 | $1,307 | 0 ($0/day) | 0 |
| 133 | the reference set-up (no candidate beat it) | NQ | −4.90, −$53 | −4.90, −$53 | −5.44, −$66 | $108,461 | 0 ($0/day) | 0 |
| 133 | the reference set-up (no candidate beat it) | MNQ | −5.86, −$7 | −5.86, −$7 | −6.66, −$8 | $12,927 | 0 ($0/day) | 0 |
| 133 | the reference set-up (no candidate beat it) | ES | −2.79, −$36 | −2.79, −$36 | −3.48, −$52 | $74,034 | 0 ($0/day) | 0 |
| 133 | the reference set-up (no candidate beat it) | MES | −4.60, −$6 | −4.60, −$6 | −4.94, −$8 | $8,063 | 0 ($0/day) | 0 |
| 101v2 | optimized (`s1`) | NQ | −0.91, −$10 | −0.44, −$5 | −0.85, −$10 | $17,053 | 0 ($0/day) | 4 |
| 101v2 | optimized (`s1`) | MNQ | −1.24, −$1 | −1.02, −$1 | −1.09, −$1 | $2,520 | 0 ($0/day) | 2 |
| 101v2 | optimized (`s1`) | ES | −0.38, −$9 | −0.23, −$3 | −0.46, −$6 | $9,870 | 0 ($0/day) | 9 |
| 101v2 | optimized (`s1`) | MES | −0.56, −$1 | −0.61, −$1 | −0.66, −$1 | $1,305 | 0 ($0/day) | 7 |
| 120a Enhanced (July) | optimized (`s1`) | NQ | 0.22, $34 | 0.37, $63 | 0.73, $161 | $100,904 | 7 ($203/day) | 0 |
| 120a Enhanced (July) | optimized (`s1`) | MNQ | 0.08, $1 | 0.28, $5 | 0.59, $13 | $10,571 | 6 ($13/day) | 0 |
| 120a Enhanced (July) | optimized (`s1`) | ES | 0.16, $13 | 0.26, $25 | 0.53, $58 | $34,444 | 10 ($100/day) | 2 |
| 120a Enhanced (July) | optimized (`s1`) | MES | −0.18, −$2 | 0.10, $1 | 0.42, $5 | $3,017 | 2 ($1/day) | 0 |
| 3 Enhanced (February) | optimized (`s1`) | NQ | −3.61, −$151 | −0.25, −$14 | 0.66, $41 | $68,477 | 0 ($0/day) | 0 |
| 3 Enhanced (February) | optimized (`s1`) | MNQ | −5.11, −$22 | −0.84, −$6 | −0.44, −$3 | $12,446 | 0 ($0/day) | 0 |
| 3 Enhanced (February) | optimized (`s1`) | ES | −0.82, −$56 | −1.45, −$41 | −1.07, −$31 | $87,603 | 0 ($0/day) | 1 |
| 3 Enhanced (February) | optimized (`s1`) | MES | −1.70, −$14 | −2.73, −$10 | −2.62, −$9 | $12,693 | 0 ($0/day) | 0 |
| 3 Enhanced (July) | optimized (`s1`) | NQ | −0.21, −$57 | 0.59, $117 | 0.94, $236 | $72,760 | 3 ($204/day) | 0 |
| 3 Enhanced (July) | optimized (`s1`) | MNQ | −0.32, −$9 | 0.50, $10 | 0.82, $21 | $7,787 | 3 ($17/day) | 0 |
| 3 Enhanced (July) | optimized (`s1`) | ES | −0.57, −$84 | 0.01, $2 | −0.15, −$18 | $71,747 | 1 ($2/day) | 2 |
| 3 Enhanced (July) | optimized (`s1`) | MES | −0.58, −$10 | 0.07, $1 | −0.20, −$2 | $7,299 | 1 ($1/day) | 0 |
| 120a (June) | optimized (`s1b`) | NQ | 0.43, $75 | 0.68, $131 | 1.09, $264 | $100,861 | 17 ($881/day) | 0 |
| 120a (June) | optimized (`s1b`) | MNQ | 0.34, $6 | 0.55, $11 | 0.86, $21 | $10,709 | 15 ($62/day) | 0 |
| 120a (June) | optimized (`s1b`) | ES | 0.50, $49 | 0.65, $69 | 1.27, $151 | $50,786 | 35 ($915/day) | 0 |
| 120a (June) | optimized (`s1b`) | MES | 0.26, $3 | 0.61, $7 | 1.06, $13 | $3,282 | 19 ($55/day) | 0 |
| 131 | optimized (`s1c`) | NQ | −0.42, −$1 | 0.11, $3 | 0.33, $14 | $14,013 | 1 ($3/day) | 2 |
| 131 | optimized (`s1c`) | MNQ | −0.27, −$0.1 | −0.18, −$1 | 0.19, $1 | $1,883 | 0 ($0/day) | 1 |
| 131 | optimized (`s1c`) | ES | −0.91, −$1 | −0.69, −$11 | −0.59, −$11 | $24,863 | 0 ($0/day) | 10 |
| 131 | optimized (`s1c`) | MES | −1.29, −$0.2 | −1.20, −$2 | −1.09, −$2 | $2,780 | 0 ($0/day) | 5 |
| 1 Enhanced | the reference set-up (two candidates score higher and break the holding rule) | NQ | 0.67, $61 | 0.67, $61 | 0.64, $83 | $31,505 | 55 ($1,234/day) | 0 |
| 1 Enhanced | the reference set-up (two candidates score higher and break the holding rule) | MNQ | 0.51, $5 | 0.51, $5 | 0.30, $4 | $4,588 | 42 ($75/day) | 0 |
| 1 Enhanced | the reference set-up (two candidates score higher and break the holding rule) | ES | 0.12, $6 | 0.12, $6 | −0.08, −$6 | $22,792 | 6 ($18/day) | 2 |
| 1 Enhanced | the reference set-up (two candidates score higher and break the holding rule) | MES | 0.10, $1 | 0.10, $1 | −0.05, −$0.4 | $2,950 | 4 ($1/day) | 1 |
| 112 | optimized (`s1`) | NQ | −2.43, −$164 | −1.30, −$54 | −1.28, −$56 | $109,927 | 0 ($0/day) | 0 |
| 112 | optimized (`s1`) | MNQ | −3.12, −$21 | −0.85, −$4 | −0.50, −$2 | $7,538 | 0 ($0/day) | 0 |
| 112 | optimized (`s1`) | ES | −0.57, −$44 | −1.41, −$31 | −1.53, −$36 | $68,937 | 0 ($0/day) | 1 |
| 112 | optimized (`s1`) | MES | −1.09, −$9 | −2.46, −$5 | −2.59, −$5 | $6,958 | 0 ($0/day) | 0 |

"n/a" marks a run none of whose trades the cost model could price ("Trades the model cannot price"). Such a run has no figures, which is not a result of zero: 159 on MES (the reference set-up's 2 trades, filled at a minute for which the model does not yet have 20 earlier sessions with a bar).

Sharpe is the annualized Sharpe ratio of daily net profit of one contract after modeled costs, 2019 (or the instrument's first day of history) to 2026-11-13, fills on one-minute bars. The **reference set-up** is the comparison every delivered version is measured against: the settings the replica's own page documents, run in the class of this folder ("How the optimization was done"). The last two columns give the most profitable contract count found in the size search and the last consecutive size that passes the model's participation tests. At each size through that limit the model could close every position and flagged no more than a tenth of entries and no more than a tenth of exits needing market execution. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for; see "Carrying capacity".

**What was checked, and what was not.** This build was made from the decisions as they stood on 2026-12-01 at 04:33 CT. The records are in `evidence/verification/`. Every back-test of this folder was run on the test machine (NinjaTrader 8.1.9.1, read from the installed program when the record was taken). Apart from the replica's side of each check against the replica, each was run by a research class: the source of the delivered file with the reference set-up as its defaults, run with its settings passed explicitly. The folder holds 375 run folders, and in each of them `meta.json` records the run as complete with every required setting applied (`run_checks.json`). For each of the 19 strategies here, the research class file installed there is byte for byte the file the delivered class was made from (SHA-256, `research_classes_on_test_machine.txt` and `class_checks.txt`). The research files there were last written on 2026-12-01 at 00:43:52 CT, **after the earliest run in this folder started** (2026-11-28 at 22:26:58 CT). Each delivered file differs from its research class only in comment lines added at the top and in the default values added at the end of `State.SetDefaults`, and the defaults read back from it are the delivered settings for NQ and MNQ (`class_checks.txt`: 19 of 19 files pass). The 19 delivered files compiled offline against NinjaTrader's assemblies and the installed custom assembly with zero errors and 2 warnings (`offline_compile_check.txt`, captured 2026-12-01 at 04:36:09 CT). The files compiled are the files of this folder (SHA-256 in both records). At the reference set-up on NQ, the research class gave its replica's trade list for each of the 19 strategies (`replica_parity.json`; 21 to 11,697 trades). Not done: the delivered files themselves have not been installed in NinjaTrader, so no run was made with them: every trade list here is a research class's run with the settings passed explicitly, and that the defaults are the delivered settings rests on reading the source back; the check against the replica was made on NQ only; no class was run in Playback or on a simulated or live account. My own statement, without a record in this folder: this build pushed and uploaded nothing; since 2026-11-29 the folder's `.cs`, `.md` and `.py` files are committed and pushed with the catalogue (item 19 of the choices).

Done, in this order: 115, 134, 2 Enhanced, 159, 210A, 5 Enhanced, 210B, 130, 4 Enhanced, 4455, 133, 101v2, 120a Enhanced (July), 3 Enhanced (February), 3 Enhanced (July), 120a (June), 131, 1 Enhanced, 112.

## Installing and running

Copy the `.cs` file of a strategy into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in the NinjaScript Editor (F5). The classes sit in a namespace of their own (`NinjaTrader.NinjaScript.Strategies.AtsOptimized`), so a class installs next to its replica and the author's builds without replacing anything. Indicator files to compile with a class: `Strategy5EnhancedOptimized` and `Strategy4455Optimized` need `DoubleStochasticsinput.cs` (it is in the folder above this one); `Strategy101v2Optimized` needs `VWAPx.cs` (it is the author's file, in the archive at `downloads/gdrive/strategy-101__1OQy8Ddfd6BzGJFJMg11COX-vsM-TXNW0/src/Indicators/VWAPx.cs`). Every other class in this folder needs nothing beyond its own file.

Things to set by hand, because a NinjaScript class cannot set them or because the classes differ in them:

- **The bar period.** It is part of what was optimized and is not a class setting. The first lines of each file and the strategy's section below give the minutes for NQ/MNQ and for ES/MES.
- **The instrument family.** Distances in these classes are in ticks or points, as in the replicas, not shares of the daily range, so NQ/MNQ and ES/MES can need different values. The class defaults are the NQ/MNQ values; where ES/MES differ, the first lines of the file and the section list them.
- **The clock.** Time settings are in the platform's time zone. **The defaults are for a NinjaTrader set to US Central time** (the test machine's setting). On an Eastern-time platform add one hour to every time setting.
- **Size.** The classes do not share one size setting, and they were not given one: each sets the size of its orders as its replica does. Each strategy's section says how under "Size". Some have a class setting, some use NinjaTrader's own default quantity, and some send one-contract orders written into the code. Every back-test here is of the class at its default size, and each section says when a trade list holds anything but one-contract trades.

## How the optimization was done

**Goal.** The best risk-adjusted return per day after trading costs, for one contract, without changing what each strategy trades on. I read that as: the form of each entry rule stays the replica's (the same indicators, conditions and order types) and its numbers may change. What was varied differs by strategy and is listed in each section: the bar period, the trading window and whether a position is closed at its end, stop, target and trailing distances where the strategy has them, daily trade and loss limits where it has them, and indicator periods and thresholds. Some of those periods and thresholds are fixed numbers in the replica and settings here, with the replica's value as the class's default before the chosen defaults were written in. A changed bar period, indicator period or window changes which signals become entries, so a delivered version does not take the replica's trades.

**The reference set-up.** Every comparison is against the settings the replica's own page documents (the author's published set-up where there is one, the replication audit's where there is not), run in the class of this folder on the documented bar period at the class's default size. Before anything was optimized, each class was run at that set-up beside its replica on NQ and the two trade lists were compared; each section gives the result under "Check against the replica", and `evidence/verification/` holds both runs. The comparison was made on NQ only and at the reference set-up only.

**Data and runs.** NinjaTrader 8.1.9.1 Strategy Analyzer on the test machine (clock: US Central), contracts NQ 12-26, ES 12-26, MNQ 12-26 and MES 12-26 with the platform's history: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01, all to 2026-11-13. Commission and slippage were left at zero in the Analyzer and charged afterwards, per fill, by the cost model below.

**One grid per strategy.** Each strategy has one optimizer grid, run on NQ and on ES on each bar period listed in its section; the bar period counts as one more setting. The ES grid has the shape of the NQ grid. Where a distance is in ticks or dollars its ES values are other numbers, and the study pairs the values by their position in the grid (the smallest NQ value with the smallest ES value, and so on), so a candidate can have different numbers for the two families. The seventeen grids of the strategies worked first were laid out before the first optimizer run of any of these classes (those of 1 Enhanced and 112, whose rules were found on 2026-11-30, that day): the two files that define them (`tools/lib/ats_grids.py`, `tools/lib/ats_opt.py`) were last changed at 21:44 and 21:56 Central on 2026-11-28, and the first run started at 22:35. What was known then were the replicas' earlier back-tests at their reference set-ups and the author's published figures. The optimizer runs use the Analyzer's standard fill resolution. From each grid the study's choice (`s1`), a second candidate where the study's list of best neighbourhoods has one that differs from the choice in at least two settings (`s1b`), for four strategies the choice of the sets that cannot carry a trade overnight where `s1` can (`s1h`, "The holding rule" below), the choice of the sets that trade only in the cash-session hours (`s1c`, "Capacity alternatives" below), and the reference set-up were then run as ordinary back-tests with **fills on one-minute bars** (order fill resolution High, 1 minute) on NQ, ES, MNQ and MES. Four strategies have a second grid, each with the candidates `s2` and `s2c`: 115 ("The second grid of 115" below), 159 ("The second grid of 159"), 210A ("The second grid of 210A") and 210B ("The second grid of 210B"). In this build the second grid's candidates are in the final comparison for 115, 159, 210A and 210B. MNQ and MES take the settings of NQ and ES and were not optimized separately.

**The selection rule** (the one applied to the NinjaBot strategies earlier the same night. The folder holds the code that applies it, `tools/lib/sel.py`, `tools/lib/study.py` and `tools/decide_ats.py`, not a dated record of when it was written):

- A settings combination's score is the Sharpe ratio of its daily net profit, each day divided by the average daily range of up to 20 qualifying sessions before it (so that a volatile year does not outweigh a quiet one; a session qualifies with at least 70% as many one-minute bars as the longest session seen up to that date, and the first stored day has nothing before it and uses its own range), averaged over NQ and ES, half from the whole history and half from the last three calendar years (2024-2026).
- The choice is the combination with the best *neighbourhood*: its score is averaged with those of the combinations one grid step away in one numeric setting (switches and named modes stay fixed). Averaging lowers the rank of an isolated best point against a broad plateau; it does not rule such a point out.
- A combination is eligible only with at least 20 trades per 252 sessions on average on each instrument.
- The same rule is then applied inside the grid a year at a time (walk-forward: settings chosen from the years before, scored on the next year) and inside 252 half/half splits of the history (probability of backtest overfitting). The deflated Sharpe ratio of a study counts every combination of its grid as a trial.
- The final comparison between the reference set-up and the candidates uses the same score on the one-minute-fill runs. **An optimized version is only delivered when it beats the reference set-up on that score; otherwise the class keeps the reference set-up and its section says so.** The candidate with the highest final score among those the holding rule allows is the one compared with the reference set-up. A period with fewer than two days, or one over which a version's range-normalized daily results do not vary, counts as a Sharpe ratio of zero, where the formula gives no figure. A period without any trade is such a period; the zero alone does not show that there was no trade, and where a section says a version did not trade it says so from the trade list. The calendar is not shortened: the days after a version's last trade stay in its whole-history figure as days with a result of zero, and the 2024-2026 half keeps its weight. I set that on 2026-11-29 at 06:20 Central, when the comparison of 159 came out undefined: none of the four versions then compared (the reference set-up, `s1`, `s1b` and `s1h`) enters a trade on NQ in 2024-2026. A delivered version whose final score is not above zero is marked as such in its verdict.

**The holding rule.** A class default does not carry trades overnight where the reference set-up never does. The test is made on the one-minute-fill runs: a candidate carries trades overnight when more than 5% of its trades on NQ or on ES are held longer than ten hours while fewer than 1% of the reference set-up's are. Such a candidate cannot be the default. I count holding a position through the night as a change of what a strategy captures, not as tuning, whichever setting brings it about. The test is on the length of a hold and not on the clock, so it also bars a candidate whose long trades begin and end on one calendar day; a section says so where that is the case. When such a candidate scores above the default, its section shows it as a labeled alternative, with its settings, results, holding times and study.

Four of the grids (115, 134, 159 and 131) include `FlattenAtWindowEnd`, the switch that closes a position at the end of the strategy's own trading window, and trading windows of very different lengths. The reference set-up of all four has the switch on and a window of at most five and a quarter hours. So that the default of these strategies has a candidate of its own when the grid study's choice fails the test, their grid is studied a second time on the sets that keep the switch on and have a window of at most ten hours, and that study's choice is run as candidate `s1h`. With the switch on, a trade cannot outlast the window.

This rule was added during the night, after the final comparison of 115 and 134 and before any study of the other strategies existed (`tools/lib/atskeep.py`). Its first form, at 03:52 Central on 2026-11-29, only kept the switch on. The candidate it produced for 134 (`s1k`) still held 277 of its 1,631 NQ trades longer than ten hours, because its window ran from 17:30 to 12:45 on the next day. The second form, at 04:04, added the limit on the window and the test on the runs. For 134 the rule is therefore a decision made after seeing its results: its best-scoring candidate holds positions overnight. For 115 it changes nothing, because none of its candidates does.

**The second grid of 115.** 115 is the first strategy of the order of work and had the largest profit of those finished by then, and its first-stage choice had two weaknesses the first grid could not look at. Its `PfePeriod` of 20 was the largest value that grid tested. And about half of its trades end at 16:00 Central, when NinjaTrader closes the position at the end of the futures session, a thin minute in which the cost model accepts no order on NQ ("Carrying capacity"). The second grid steps the trading window by one hour around the first choice, including an end at 15:00 that closes the day's last position at the close of the cash market, and takes `PfePeriod` up to 40. It was laid out after 115's first results and its final comparison were known, and before any run of it: its section quotes the note written then, with the two candidates it fixes. `s2` is the choice of the selection rule on the second grid. `s2c` is the choice among that grid's sets that close the last position at the cash close, when `s2` is not one of them. The second grid's choice turned out to be the set that `s1` already is (a window from 08:30 to 16:00, `PfePeriod` 20, `PfeSmooth` 10, 60-minute bars), so `s2` has no run of its own and the tables show it as `s1`. The first grid's 5,940 sets count as earlier trials in the second grid's deflated Sharpe ratio. The delivery rule is unchanged, and both candidates are compared with the others on the final score. The note also fixed that `s2c`, if not delivered, would be shown as a labeled capacity alternative when its participation-limit size on NQ or on ES is larger than the delivered version's. The general rule of the next paragraph was written 45 minutes later and now decides this for every strategy; for 115 both rules name `s2c`.

**The second grid of 159.** Most sets of 159's first grid stop trading years before the end of the history: in the optimizer's runs, 854 of its 1,296 sets on NQ and 698 on ES make their last trade in 2019, and 147 on NQ and 74 on ES have a trade in 2024-2026 (`evidence/studies/ATS_159_s1_last_trade.json`). Of the four versions its first final comparison had (the reference set-up, `s1`, `s1b` and `s1h`), none enters a trade on NQ after April 2022; on ES the reference set-up stops in January 2020 and `s1` in January 2023, and `s1b` and `s1h`, which have the same trades, stop in December 2024. So most sets of that grid made their trades early in the history (the study still scores them on the whole calendar, the later days counting as days with a result of zero), and the final comparison had little to score for 2024-26: nothing on NQ, and on ES the one year in which `s1b` and `s1h` still trade. The cause, as I read the code, is the class's regime switch, which the first grid held at the reference set-up's value. At these settings every entry order is sent in the class's Mixed regime, because the entries of its other three regimes cannot trigger. With `TrendThreshold` at 0.6 the class does not propose Mixed at a bar where the trend weight, as the regime of the moment computes it, is above the threshold. Its records change only when a trade closes, so once the class is flat and outside Mixed with both of those weights above the threshold (the one the Range regime computes and the one the Bullish and Bearish regimes compute), nothing changes them again and it stays out of Mixed for good. 159's section gives the code lines and the test runs behind that reading, and quotes the note written with the second grid, followed by the corrections to it. The second grid is the first grid again with `TrendThreshold` at 1, a value the trend weight never passes, so the class never proposes its Bullish or Bearish regime; that removes this way of stopping and does not force an entry. The grid was laid out on 2026-11-29 at 06:24 Central on bars of 5 and 8 minutes, after 159's first final comparison and eight test runs and before any run of the stage. An addendum written at 06:37, during the stage's first run and before any of its results had been fetched or read, adds bar periods of 15, 30, 60, 120 and 240 minutes. The author does not publish the data series 159 runs on, and the 5 minutes of the reference set-up come from the replication's own runs. Longer bars were my choice of what else to try: the saved forward-test page gives neither the bar period nor the quantity nor the settings, so its few, large closes do not establish one. `s2` is the choice of the selection rule on the second grid. `s2c` is the choice among its sets that trade the cash hours, a window of 08:30 to 15:00 Central, with the window-end exit on, on a bar period that has a bar closing at 15:00 (5, 8, 15, 30, 60 or 120 minutes; not 240). A position still open at the bar that closes at 15:00 is sent a market exit there, which fills on the next one-minute bar. `s2c` is run when `s2` is not one of those sets. The second grid has 4,536 sets per instrument, and the first grid's 1,296 sets count as earlier trials in its deflated Sharpe ratio. The delivery rule is unchanged: the two candidates join the first grid's in the final comparison when their runs are in.

**The second grid of 210A.** No set of 210A's first grid pays after costs: its study finds a positive net result in 0% of the 324 sets on NQ and in 0% on ES, and both of its candidates score below −1.4 on the final comparison. The first grid ran on one-minute bars, the author's data series, and there the move the rule catches is smaller than the cost of trading it: over the trades of `s1` that the cost model prices, a trade makes $8.46 on NQ and $2.04 on ES before costs and is charged $17.56 and $22.01. The second grid is the first grid again, unchanged, on bars of 5, 10, 15, 30 and 60 minutes. The signal is stated in bars and the stop and the target in multiples of ATR, so on a longer bar period the same code reads a slower series and its brackets widen with the ATR of those bars. That a longer bar catches a move large enough to pay for its costs is what the grid tests, not something shown: when this note was written no longer-bar run was in the final comparison (the delivered `s2` is one, on 60-minute bars), and a trade's cost is not a constant either, since the model's charge depends on the minute of each fill and on how the trade ends. Not everything in the class moves with the bar period. The floor under the stop is a number of points (1 on NQ and 0.2 on ES in the grid) and both brackets have a floor of one tick; the entry hours and the session's close are clock times; the cap on attempts counts per calendar date; the loss limit is in dollars (both grids hold it out of reach). The grid was laid out on 2026-11-29 at 06:56 Central, after 210A's first final comparison and after a rough replay of the rule off the test machine on bar periods of 1 to 60 minutes; 210A's section quotes the note with the replay's figures, followed by the corrections to it. The replay is a look at the data, so its fourteen runs on bar periods other than one minute count as earlier trials in the second grid's deflated Sharpe ratio, with the first grid's 324 sets (it also ran one minute on each instrument, as a check against the test machine). `s2` is the choice of the selection rule on the second grid. `s2c` is the choice among its sets whose entry window is the reference set-up's, 09:35 to 15:55 Central, when `s2` is not one of them; the window is tested on the time the signal bar closes, and the order fills on the next bar. The second grid has 1,620 sets per instrument. A version on these bars runs the same code on a slower series and is not the author's one-minute strategy; 210A's section states the bar period of each candidate and of the delivered version.

**The second grid of 210B.** 210B's class is 210A's with three additions (a cap on a pyramided position, a switch that reverses the signal, a filter by weekday and hour), and its reference set-up leaves all three off, so its rule is 210A's with a stop of 1.5 and a target of 6 times ATR in place of 1 and 4. Its first grid was laid out on one-minute bars only. The same five longer bar periods were laid out for it on 2026-11-29 at 07:00 Central, before any optimizer run of 210B, because of what 210A's first grid had shown; 210B's section quotes the note. `s2` and `s2c` are defined as for 210A, the grid has 1,620 sets per instrument, and its own first grid of 324 sets and the fourteen replays count as earlier trials. 210A's grids are not counted in 210B's figures although they test the same rule: the two strategies are one bet, not two.

**Capacity alternatives.** In the cost model, the size a version can carry is stopped mainly by where its orders fall on the clock. An order sent in a thin minute, such as a minute of the evening session or the last minute of the futures session, is above the model's participation limit at one contract ("Carrying capacity"). The delivery rule does not look at size. So a strategy can have a second labeled version beside its default, chosen for size.

Each grid is studied once more on its *cash-hours family*: the sets of which, on NQ and on ES, at least 95% of the entries and at least 95% of the market and stop exits of the whole optimizer run fall in the clock hours 08:00 to 15:59 Central. The optimizer's log gives fills by clock hour only, so the family is defined by whole hours. The selection rule's choice among those sets is candidate `s1c`. It is run with one-minute fills and takes part in the final comparison like every other candidate, so it can also become the delivered version. Where that choice is a candidate already picked, it has no run of its own and the section says which candidate it is. A family of fewer than eight sets is not studied.

After the final comparison, the *strict size* of each candidate is read from its one-minute-fill runs: the smaller of its participation-limit size and its most profitable size searched, zero when either is zero. Among the candidates that the holding rule allows, that beat the reference set-up on the final score and that are not the delivered one, the candidate with the most net profit per day at its strict sizes on NQ and ES together is the *capacity alternative*, when that profit is larger than what the delivered settings net at their own strict sizes. Its section shows it with its settings, results, study and size table. It is not the class's default. The summary table and the capacity tables use the delivered settings, and the last tables of "Carrying capacity" repeat the book with the capacity alternatives in place.

This rule was added at 05:10 Central on 2026-11-29 (`tools/lib/atscap.py`), after the final comparisons of 115 and 134 and before the study of any other strategy existed. For 115 and 134 it is therefore a decision made after seeing their results: both defaults had a participation-limit size of zero on NQ, 115 because half of its trades end in the last minute of the futures session and 134 because the version then delivered traded in the evening session. For 134 the new candidate also changed the default. Its `s1c` has the highest final score among the candidates the holding rule allows, so it is the delivered version, and the evening-session candidate `s1h` that was the default before is now one of the other candidates in its table.

**What the walk-forward and overfitting figures do and do not show.** They test the selection rule inside one grid, after the fact. They do not test the process that produced the delivered defaults, for two reasons. The grid studies' costs are approximate and depend partly on later data. They use each combination's fill hours and share of stop exits over its whole run, and they take minute volatility as a share of the average session range, with one share for the cash session and one for the other hours, both measured on the 2019-2026 bars. The effect of these inputs on the rankings was not measured. And the final choice between the candidates was made on the whole history. They describe the selection and are not out-of-sample results. The delivery decision does not use them: it compares one-minute-fill runs of single candidates with the reference set-up. Where a study's probability of backtest overfitting is 0.50 or more, the verdict of the section says that the evidence for the choice is weak. Each section sets its walk-forward figures beside the reference set-up's result on the same days.

**Which numbers come from which method.**

- The results tables of each section, the summary table and the final comparison: ordinary back-tests of one contract with fills on one-minute bars, costs charged per fill by the cost model below. The tables of how trades end and of holding times count the Analyzer's trades as they are, before costs.
- "How the settings were chosen" in each section (grid statistics, walk-forward, overfitting, deflated Sharpe): the optimizer's grids, Standard fills, with an approximate cost per fill (half the spread by the hour of the fill, an allowance for stops, fees).
- The size tables and "Carrying capacity": the one-minute-fill trade lists priced again by the cost model at larger sizes.

**Costs.** Charged per fill from one-minute bars of the same contract: half the bid-ask spread for every market and stop fill (wider outside the cash session), exchange and broker fees per contract, a small extra for stops (they fill after the price has gone through), and fees only for targets, which are resting limit orders: a target counts as filled only as far as the minute's traded volume at and beyond its price supports (an estimate from the one-minute bar; a mere touch counts for half), and whatever is not filled leaves at market, starting at the next minute's open that the model can price and continuing over later opens when the size needs it. A target reached in the same minute as its own entry is given no passive fill at all (a one-minute bar cannot show what traded after the entry). A single order of one contract pays no market impact in the main scenario (orders that are grouped, see below, count as one larger order); larger sizes pay the impact their size adds. Market and stop orders of one version that go to the same side of the market in the same minute (a reversal's close and entry, several entries or exits at once) are one order for the impact and for the participation limit, also at one contract a trade (since 2026-12-01, after an independent review; before, every booked order was priced alone, which made a version that reverses look cheaper than it is). Each results table also shows three other scenarios. *Stop-stress* is the main scenario with the stop allowance tripled (0.15 of the minute's volatility instead of 0.05). *Conservative-stress* uses the model's conservative parameter set: wider spreads and higher fees, stricter target fills, a stop allowance of 0.35 and lower volume forecasts. The *full-impact sensitivity* is the base parameter file as it stands, in which even a single contract pays the square-root impact; its stop allowance (0.15, and 0.5 in fast minutes) and its fast-minute multipliers for spread, impact and limits differ from the main scenario too, so its distance from the main result is not the effect of one-lot impact alone. None of the four is calibrated to real fills. The model and every parameter are in `evidence/capacity/` (`CAPACITY_MODEL.md`, `capacity_params.json`, `SOURCES.md`); some scenario overrides are in `tools/lib/capacity.py` (`SCENARIOS`). It is a model built from public market-structure sources and the minute bars.

**Trades the model cannot price.** The model forecasts a minute's volume from at least 20 earlier sessions that have a bar for that minute. Daily volume needs at least 20 prior volume observations. Daily volatility needs at least 20 prior changes in the closing price, which requires 21 closes. The model prices a micro contract's order against the volume of the micro and its mini together. A trade whose entry minute lacks one of these cannot be priced and is left out of every priced figure (profit, cost, Sharpe ratio, drawdown, size): between 0 and 126 trades per run in the 152 reference and delivered roles (150 of which have such trades) (100.0% of a run's trades at most). Of the 3,583 trades left out in the 152 reference and delivered roles (a version that keeps its reference set-up fills two roles with one run: 3,479 trades in 142 of 144 different runs; the 3,583 are in 150 of the 152 roles), 3,505 are in the first 60 days of the instrument's stored history (3,450 at a minute for which the model does not yet have 20 earlier sessions with a bar; 55 on a day for which the model does not yet have both its daily volatility figure and its daily volume figure). The other 78 are later: 64 micro-contract trades at a minute for which the stored one-minute history of the mini contract has no bar; 14 at a minute for which the model does not yet have 20 earlier sessions with a bar (the latest by instrument: ES 2021-07-23, MES 2026-06-25, MNQ 2026-07-03, NQ 2021-07-19). The trade count of a priced table is therefore a little below the Analyzer's; the two tables that describe the Analyzer's trades as they are (how trades end, where entries fall) count all of them. For the reference and delivered runs, `evidence/capacity/unpriced_trades.csv` lists every omitted trade with the first reason that applies in the ledger's order of checks.

**What the numbers are.** Back-tests on historical bars, not live results. A walk-forward figure is the closest thing here to an out-of-sample estimate, and it is still a back-test made after the grid was chosen. One grid per strategy is one look: the choices were not refined in further stages as the NinjaBot choices were. The exceptions are the second grids of 115, 159 and 210A, each laid out after its strategy's first results had been seen. 210B's second grid was laid out before its own first grid ran, with 210A's first results in view.

## The strategies, best forward-test rank first

Three kinds of numbers appear in the sections below ("Which numbers come from which method"). The results tables and the yearly tables are back-tests of one contract with fills on one-minute bars and costs charged per fill. The lines under "How the settings were chosen" come from the optimizer's grid, which uses the Analyzer's standard fills and an approximate cost. The size tables price the one-minute-fill trade lists again at larger sizes.

In the results tables, "Sharpe" is the annualized Sharpe ratio of daily net profit over every session day of the period, including days without a trade. "Since 2024" is 2024-01-01 to 2026-11-13. "Trades priced" counts the trades the cost model can price ("Trades the model cannot price"). "Gross", "Cost" and "Net" are ticks per priced trade. "Daily sd" is the standard deviation of the daily net profit in dollars, and "Max drawdown" the largest fall of the cumulated daily net profit in dollars.

**The reference set-ups against the author's forward test.** The sections follow the ranking of atsforwardtest.com, and each reference set-up is the published recipe of its strategy (the note quoted in each section says where it comes from). The saved site gives results and no settings, so whether a row there runs the published recipe can only be judged from its figures. The table puts the two side by side over the same days: the site's row as saved on 2026-11-17 (closed trades, share of winners, result; a simulation in real time, before costs) and the reference set-up in the Analyzer on NQ, from the row's first day to 2026-11-13, the last day of the history here (standard fills, one contract, before costs; the site's rows run on to the day the pages were saved).

| Strategy | Row on the site (first day) | Site: closed trades | Site: winners | Site: result | Reference set-up, same days: trades | Winners | Result before costs |
|---|---|---:|---:|---:|---:|---:|---:|
| 115 | "Strategy 115" (2026-07-26) | 118 | 43% | $16,180 | 93 | 48% | −$6,385 |
| 134 | "Strategy 134" (2026-07-26) | 22 | 50% | $11,385 | 24 | 46% | $11,150 |
| 2 Enhanced | "Strategy 2 Enhanced" (2026-08-21) | 1,820 | 38% | $26,605 | 68 | 34% | −$36,270 |
| 159 | "Strategy 159" (2026-07-31) | 13 | 85% | $26,240 | 0 | n/a | n/a |
| 210A | "Strategy 210 A" (2026-10-02) | 155 | 35% | $11,080 | 157 | 38% | $17,710 |
| 5 Enhanced | "Strategy 5 Enhanced" (2026-07-27) | 123 | 39% | $8,590 | 29 | 34% | −$8,225 |
| 210B | "Strategy 210 B" (2026-10-05) | 151 | 34% | $8,475 | 158 | 36% | $16,420 |
| 130 | "Strategy 130" (2026-07-28) | 75 | 43% | $4,595 | 27 | 19% | −$2,985 |
| 4 Enhanced | "Strategy 4 Enhanced" (2026-07-28) | 26 | 27% | $4,265 | 45 | 49% | $11,400 |
| 4455 | "Strategy 4455" (2026-09-29) | 120 | 35% | $820 | 10 | 50% | $8,125 |
| 133 | "Strategy 133 — 27 Min" (2026-10-08) | 13 | 54% | $170 | 68 | 28% | −$120 |
| 101v2 | "Strategy 101 V2" (2026-07-27) | 8 | 12% | −$1,290 | 33 | 48% | $2,455 |
| 120a Enhanced (July) | "Strategy 120 A" (2026-07-28) | 31 | 64% | −$2,625 | 79 | 57% | $130 |
| 3 Enhanced (February) | no row under this name | | | | | | |
| 3 Enhanced (July) | no row under this name | | | | | | |
| 120a (June) | "Strategy 120 A" (2026-07-28) | 31 | 64% | −$2,625 | 94 | 57% | −$12,695 |
| 131 | no row under this name | | | | | | |
| 1 Enhanced | no row under this name | | | | | | |
| 112 | no row under this name | | | | | | |

The number of trades is within a quarter of the site's for 115, 134, 210A and 210B. Agreement in number is not agreement in result: 115 ends the window on the other side of zero from the site's row. For 2 Enhanced, 159, 5 Enhanced, 130, 4 Enhanced, 4455, 133, 101v2, 120a Enhanced (July) and 120a (June) the reference set-up trades much less or much more often than the site's row, or not at all. A difference can come from settings the site does not publish, from another bar series, or from the difference between a simulation in real time and a back-test on bars; the comparison cannot say which. What follows from it is narrow: the site's record of a strategy is not a record of the reference set-up of this folder, and less still of the settings delivered here. The ranking only fixes the order of the sections.

- **159.** Its reference set-up makes its last trade on 2022-04-19 ("The second grid of 159"), so it has no trade in the window; the site's row has 13 closed trades there, so it runs other settings.
- **5 Enhanced.** The site's page gives a median trade of −$200 and an average loss of $205. On NQ that is the size of the class's default stop of 40 ticks ($200), which the reference set-up switches off as the author's June post did for its back-tests ("All strategies come with take profit and stop loss as TRUE in default. I set these to FALSE for all backtests shown above."). The reference set-up's average loss in the window is $1,681. In the first grid, the set nearest to a deployment with that stop on and entries through most of the day (33-minute bars, entry hours 12:30 to 10:00 Central, the stop on at 40 ticks, target, trailing stop and daily cap off) makes 133 trades on 61 days in the window and $15,795 before costs, against the site's 123 trades and $8,590. Over the whole history that set makes $37,090 before costs on 3,088 trades and −$75,447 after the grid study's approximate costs. Before costs it loses in 2023, 2024 and 2025, and 2026 is its best year ($54,760).
- **130.** The author's table of July 2026 lists 130 on 1,000-tick bars; the classes here run it on 5-minute bars, the minute series its replica was audited on (2025-11-01 to 2026-11-13).
- **4 Enhanced.** The site's page gives a median trade of −$200 and an average loss of $210, the size of the class's default stop of 40 ticks on NQ. The reference set-up has the stop off, as in the author's June back-tests, and its average loss in the window is $2,397. The first grid runs the stop both off and on (40 or 160 ticks on NQ).
- **3 Enhanced.** The site has rows named "Strategy 3 A" to "Strategy 3 D". The author's forward-test package of July 2026 has open classes of those names (`Strategy3_A_Enhanced.cs` to `Strategy3_D_Enhanced.cs`), so they are not taken here as rows of the licensed 3 Enhanced builds this folder's classes come from.

**How trades end, with the reference set-up and with the delivered settings.** The form of the entry rule is the same in both. What the settings change is which signals become entries, the trading window and how a trade ends. The table gives each run's trades as the Analyzer lists them (all of them, also the few the cost model cannot price), their shares by the name of the order that closed them, and the median time in a trade. The names are the strategy's own signal names and NinjaTrader's ("Exit on session close" is the platform closing the position at the end of the trading session). A strategy whose delivered settings are the reference set-up has one row per instrument.

Each section also has a table of holding times: the median time in a trade, the time within which nine trades in ten end, the number of trades held more than ten hours with the profit they bring, and the calendar year with the most profit. Its profit figures are the Analyzer's, before the cost model's costs, so they are larger than the net figures of the results tables. Where a section has an "Alternative", its rows carry that label in every table of the section; the summary and the capacity tables of this document use the delivered settings only.

| Strategy | Instr. | Settings | Trades (Analyzer) | Trades by the name of the order that closed them | Median minutes in a trade |
|---|---|---|---:|---|---:|
| 115 | NQ | reference | 2,259 | "Exit on session close" 87%, "Close position" 13% | 138 |
| 115 | NQ | **delivered** | 2,793 | "Sell" 36%, "Buy to cover" 35%, "Close position" 27%, "Exit on session close" 2% | 120 |
| 115 | ES | reference | 2,308 | "Exit on session close" 85%, "Close position" 15% | 138 |
| 115 | ES | **delivered** | 2,846 | "Sell" 35%, "Buy to cover" 35%, "Close position" 29%, "Exit on session close" 2% | 120 |
| 134 | NQ | reference | 368 | "ExitShort" 58%, "ExitLong" 42% | 136 |
| 134 | NQ | **delivered** | 852 | "ExitShort" 54%, "ExitLong" 46% | 63 |
| 134 | ES | reference | 380 | "ExitShort" 58%, "ExitLong" 42% | 136 |
| 134 | ES | **delivered** | 796 | "ExitShort" 53%, "ExitLong" 47% | 42 |
| 2 Enhanced | NQ | reference | 2,158 | "Exit on session close" 66%, "Close position" 34% | 468 |
| 2 Enhanced | NQ | **delivered** | 567 | "Profit target" 73%, "Exit on session close" 16%, "Stop loss" 11% | 28 |
| 2 Enhanced | ES | reference | 2,125 | "Exit on session close" 67%, "Close position" 33% | 443 |
| 2 Enhanced | ES | **delivered** | 554 | "Profit target" 72%, "Exit on session close" 14%, "Stop loss" 14% | 25 |
| 159 | NQ | reference | 250 | "Buy to cover" 57%, "Sell" 41%, "Stop loss" 1%, other 0% | 5 |
| 159 | NQ | **delivered** | 1,602 | "Sell" 48%, "Buy to cover" 48%, "Stop loss" 4%, "Profit target" 1%, other 0% | 8 |
| 159 | ES | reference | 101 | "Buy to cover" 63%, "Sell" 33%, "Stop loss" 4% | 5 |
| 159 | ES | **delivered** | 1,430 | "Sell" 48%, "Buy to cover" 47%, "Stop loss" 3%, "Profit target" 1%, other 0% | 8 |
| 210A | NQ | reference | 11,697 | "NS_FlowBreak" 54%, "Stop loss" 39%, "Profit target" 6% | 3 |
| 210A | NQ | **delivered** | 1,886 | "Exit on session close" 65%, "Stop loss" 19%, "NS_FlowBreak" 16%, other 0% | 152 |
| 210A | ES | reference | 12,128 | "NS_FlowBreak" 52%, "Stop loss" 41%, "Profit target" 6% | 3 |
| 210A | ES | **delivered** | 1,921 | "Exit on session close" 62%, "Stop loss" 21%, "NS_FlowBreak" 17%, "Profit target" 1% | 120 |
| 5 Enhanced | NQ | reference | 747 | "MACD Exit" 53%, "Exit on session close" 47% | 198 |
| 5 Enhanced | NQ | **delivered** | 1,127 | "Stop loss" 48%, "MACD Exit" 46%, "Exit on session close" 6% | 125 |
| 5 Enhanced | ES | reference | 742 | "MACD Exit" 52%, "Exit on session close" 48%, other 0% | 198 |
| 5 Enhanced | ES | **delivered** | 1,180 | "Stop loss" 48%, "MACD Exit" 45%, "Exit on session close" 7% | 130 |
| 210B | NQ | reference | 11,555 | "NS_FlowBreak" 78%, "Stop loss" 19%, "Profit target" 3%, other 0% | 5 |
| 210B | NQ | **delivered** | 2,521 | "Exit on session close" 58%, "NS_FlowBreak" 26%, "Stop loss" 16%, "Profit target" 1% | 180 |
| 210B | ES | reference | 12,098 | "NS_FlowBreak" 76%, "Stop loss" 21%, "Profit target" 3% | 5 |
| 210B | ES | **delivered** | 2,511 | "Exit on session close" 56%, "NS_FlowBreak" 28%, "Stop loss" 16%, "Profit target" 1% | 179 |
| 130 | NQ | reference | 734 | "Stop loss" 90%, "TrailCatchup" 7%, "Exit on session close" 3% | 13 |
| 130 | NQ | **delivered** | 840 | "Stop loss" 88%, "TrailCatchup" 8%, "Exit on session close" 4% | 20 |
| 130 | ES | reference | 378 | "Stop loss" 58%, "Exit on session close" 42% | 124 |
| 130 | ES | **delivered** | 826 | "Stop loss" 87%, "TrailCatchup" 10%, "Exit on session close" 2% | 12 |
| 4 Enhanced | NQ | reference | 1,266 | "Exit on session close" 64%, "Close position" 36% | 495 |
| 4 Enhanced | NQ | **delivered** | 397 | "Exit on session close" 82%, "Close position" 18% | 609 |
| 4 Enhanced | ES | reference | 1,208 | "Exit on session close" 65%, "Close position" 35% | 495 |
| 4 Enhanced | ES | **delivered** | 372 | "Exit on session close" 82%, "Close position" 18% | 609 |
| 4455 | NQ | reference | 713 | "MACD Exit" 64%, "Exit on session close" 28%, "Close position" 8% | 455 |
| 4455 | NQ | **delivered** | 261 | "Trail stop" 90%, "Exit on session close" 10% | 181 |
| 4455 | ES | reference | 667 | "MACD Exit" 67%, "Exit on session close" 27%, "Close position" 6% | 396 |
| 4455 | ES | **delivered** | 291 | "Trail stop" 92%, "Exit on session close" 8% | 153 |
| 133 | NQ | reference | 2,802 | "Stop loss" 69%, "Profit target" 24%, "Flatten" 6%, "MidBandExit" 1% | 6 |
| 133 | ES | reference | 1,962 | "Flatten" 52%, "Stop loss" 36%, "MidBandExit" 6%, "Profit target" 6% | 54 |
| 101v2 | NQ | reference | 841 | "Stop loss" 57%, "Profit target" 27%, "Exit on session close" 17% | 4 |
| 101v2 | NQ | **delivered** | 525 | "Stop loss" 74%, "Profit target" 25%, "Exit on session close" 1% | 3 |
| 101v2 | ES | reference | 1,025 | "Exit on session close" 45%, "Stop loss" 39%, "Profit target" 16% | 29 |
| 101v2 | ES | **delivered** | 566 | "Stop loss" 72%, "Profit target" 22%, "Exit on session close" 5% | 18 |
| 120a Enhanced (July) | NQ | reference | 2,028 | "Profit target" 54%, "Exit on session close" 33%, "Stop loss" 13% | 179 |
| 120a Enhanced (July) | NQ | **delivered** | 2,028 | "Exit on session close" 52%, "Profit target" 34%, "Stop loss" 14% | 378 |
| 120a Enhanced (July) | ES | reference | 2,030 | "Profit target" 54%, "Exit on session close" 33%, "Stop loss" 14% | 201 |
| 120a Enhanced (July) | ES | **delivered** | 2,030 | "Exit on session close" 51%, "Profit target" 35%, "Stop loss" 14% | 359 |
| 3 Enhanced (February) | NQ | reference | 10,530 | "Stop loss" 66%, "Profit target" 32%, "Exit on session close" 2%, "Close position" 1% | 5 |
| 3 Enhanced (February) | NQ | **delivered** | 3,475 | "Stop loss" 52%, "Profit target" 42%, "Exit on session close" 3%, "Close position" 3% | 46 |
| 3 Enhanced (February) | ES | reference | 6,183 | "Stop loss" 50%, "Profit target" 24%, "Exit on session close" 14%, "Close position" 12% | 88 |
| 3 Enhanced (February) | ES | **delivered** | 3,462 | "Stop loss" 55%, "Profit target" 42%, "Exit on session close" 1%, "Close position" 1% | 36 |
| 3 Enhanced (July) | NQ | reference | 2,030 | "Exit on session close" 100% | 899 |
| 3 Enhanced (July) | NQ | **delivered** | 5,136 | "Close position" 61%, "Exit on session close" 39% | 119 |
| 3 Enhanced (July) | ES | reference | 2,032 | "Exit on session close" 100% | 899 |
| 3 Enhanced (July) | ES | **delivered** | 5,146 | "Close position" 61%, "Exit on session close" 39% | 119 |
| 120a (June) | NQ | reference | 2,443 | "Profit target" 54%, "Exit on session close" 32%, "Stop loss" 14% | 299 |
| 120a (June) | NQ | **delivered** | 2,438 | "Exit on session close" 42%, "Profit target" 35%, "Stop loss" 23% | 419 |
| 120a (June) | ES | reference | 2,440 | "Profit target" 54%, "Exit on session close" 32%, "Stop loss" 14% | 299 |
| 120a (June) | ES | **delivered** | 2,436 | "Exit on session close" 43%, "Profit target" 34%, "Stop loss" 23% | 419 |
| 131 | NQ | reference | 76 | "FMA_RevExitShort" 53%, "FMA_RevExitLong" 47% | 5 |
| 131 | NQ | **delivered** | 2,061 | "FMA_RevExitShort" 57%, "FMA_RevExitLong" 40%, "Stop loss" 2%, other 0% | 5 |
| 131 | ES | reference | 62 | "FMA_RevExitShort" 55%, "FMA_RevExitLong" 45% | 5 |
| 131 | ES | **delivered** | 2,005 | "FMA_RevExitShort" 56%, "FMA_RevExitLong" 41%, "Stop loss" 3%, other 0% | 5 |
| 1 Enhanced | NQ | reference | 634 | "Exit on session close" 67%, "ExitLong" 33% | 259 |
| 1 Enhanced | ES | reference | 692 | "Exit on session close" 63%, "ExitLong" 37% | 259 |
| 112 | NQ | reference | 7,720 | "Stop loss" 87%, "Profit target" 9%, "Exit on session close" 4% | 11 |
| 112 | NQ | **delivered** | 1,872 | "Stop loss" 83%, "Profit target" 13%, "Exit on session close" 4% | 16 |
| 112 | ES | reference | 2,575 | "Stop loss" 68%, "Exit on session close" 28%, "Profit target" 4% | 102 |
| 112 | ES | **delivered** | 2,037 | "Stop loss" 82%, "Profit target" 14%, "Exit on session close" 4% | 13 |

### Strategy 115: `Strategy115Optimized`

**Delivered: optimized settings (candidate `s1c`).** On the final comparison it scores 1.39 against −0.13 for the reference set-up: on NQ 0.88 over the whole history and 1.83 for 2024-26 (reference set-up: 0.18 and 0.30), on ES 0.84 and 2.00 (−0.33 and −0.67). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,695 together and 2024 to 2026 net $8,838. In the walk-forward check of its study (the cash-hours sets of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.92 on NQ and 0.57 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.10 and 1.07 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s2c` closes the day's last position at the close of the cash market, about 15:00 Central, and not at the end of the futures session. It scores 1.25 on the final comparison (delivered: 1.39). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets $486 a day on NQ with 2 contracts and $360 a day on ES with 8 contracts; the delivered settings net $291 a day on NQ with 2 contracts and $329 a day on ES with 9 contracts. Its settings and results are under "Capacity alternative" below.

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* A rise in PFE(Close, 14, 10) selects a long entry or reversal. A flat or falling PFE selects a short entry or reversal.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (2,259 trades; NQ, 73-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy115Indep_NQ` and `par2_Strategy115Optimized_NQ`).

*Size:* The class setting `Quantity` (default 1) is the number of contracts of every entry.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered |
|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 73 | 60 |
| `StartTime` | 123000 | 83000 |
| `EndTime` | 160000 | 120000 |
| `PfePeriod` | 14 | 20 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,236 | 6.5 | 4.9 | 1.5 | $8 | $1,653 | 0.08 | 0.22 | $28 | $58,836 | 0.08 / −0.02 | −0.14 |
| Reference set-up | MNQ | 2,142 | 5.2 | 7.2 | −2.0 | −$1 | $169 | −0.10 | 0.10 | $1 | $8,173 | −0.10 / −0.33 | −0.32 |
| Reference set-up | ES | 2,285 | 0.4 | 2.0 | −1.6 | −$22 | $953 | −0.36 | −0.69 | −$42 | $72,877 | −0.36 / −0.60 | −0.49 |
| Reference set-up | MES | 1,408 | −0.5 | 3.2 | −3.6 | −$5 | $102 | −0.78 | −0.92 | −$6 | $8,967 | −0.78 / −1.21 | −0.97 |
| **Delivered** | NQ | 2,764 | 27.1 | 3.6 | 23.5 | $160 | $2,311 | 1.10 | 1.86 | $353 | $36,169 | 1.10 / 1.01 | 0.88 |
| **Delivered** | MNQ | 2,655 | 27.8 | 6.0 | 21.8 | $15 | $235 | 1.00 | 1.76 | $33 | $3,802 | 1.00 / 0.82 | 0.81 |
| **Delivered** | ES | 2,816 | 5.2 | 1.7 | 3.5 | $60 | $1,186 | 0.80 | 1.67 | $148 | $34,396 | 0.80 / 0.57 | 0.65 |
| **Delivered** | MES | 1,767 | 5.6 | 2.8 | 2.8 | $5 | $135 | 0.57 | 1.32 | $12 | $3,342 | 0.57 / 0.18 | 0.38 |
| Capacity alternative (`s2c`) | NQ | 3,630 | 34.3 | 5.0 | 29.4 | $262 | $3,054 | 1.36 | 1.60 | $385 | $54,647 | 1.36 / 1.24 | 1.15 |
| Capacity alternative (`s2c`) | MNQ | 3,468 | 35.6 | 7.2 | 28.3 | $25 | $312 | 1.28 | 1.49 | $36 | $5,543 | 1.28 / 1.07 | 1.09 |
| Capacity alternative (`s2c`) | ES | 3,777 | 5.2 | 2.0 | 3.2 | $74 | $1,732 | 0.68 | 0.96 | $119 | $38,498 | 0.68 / 0.44 | 0.55 |
| Capacity alternative (`s2c`) | MES | 2,364 | 4.6 | 3.1 | 1.5 | $3 | $196 | 0.28 | 0.62 | $8 | $3,965 | 0.28 / −0.12 | 0.11 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | $1,444 (0.2) | −$15,085 (−0.6) | $14,556 (0.7) | −$3,354 (−0.1) | −$706 (−0.0) | $21,763 (0.8) | −$11,572 (−0.4) | $10,252 (0.3) |
| Reference set-up | MNQ | $13 (0.0) | −$1,698 (−0.7) | $1,181 (0.6) | −$2,011 (−0.5) | −$489 (−0.3) | $1,645 (0.6) | −$1,538 (−0.5) | $770 (0.2) |
| Reference set-up | ES | −$2,893 (−0.5) | −$834 (−0.0) | $1,247 (0.1) | −$9,640 (−0.4) | −$756 (−0.1) | −$11,331 (−0.8) | −$17,355 (−1.0) | −$2,722 (−0.2) |
| Reference set-up | MES |  |  | −$124 (−4.9) | −$1,558 (−0.7) | −$487 (−0.4) | −$1,526 (−1.0) | −$2,087 (−1.2) | −$588 (−0.4) |
| **Delivered** | NQ | $4,628 (0.4) | $14,788 (0.5) | $24,291 (0.8) | $3,196 (0.1) | $15,790 (0.6) | $77,452 (2.0) | $38,903 (0.8) | $145,559 (2.8) |
| **Delivered** | MNQ | $116 (0.1) | $1,602 (0.6) | $1,988 (0.7) | −$246 (−0.1) | $760 (0.3) | $7,437 (1.9) | $3,352 (0.7) | $13,909 (2.6) |
| **Delivered** | ES | $2,009 (0.2) | $5,911 (0.3) | $28,835 (2.0) | −$17,900 (−0.8) | −$7,563 (−0.5) | $43,378 (2.3) | $22,265 (0.9) | $44,600 (2.0) |
| **Delivered** | MES |  |  | −$75 (−3.2) | −$2,274 (−1.0) | −$345 (−0.2) | $3,822 (2.1) | $1,335 (0.5) | $3,681 (1.6) |
| Capacity alternative (`s2c`) | NQ | $2,704 (0.2) | $122,733 (3.0) | $38,368 (1.1) | $57,432 (0.9) | $25,407 (0.7) | $106,817 (2.2) | $97,464 (1.5) | $82,073 (1.3) |
| Capacity alternative (`s2c`) | MNQ | $72 (0.1) | $12,490 (3.0) | $3,317 (0.9) | $5,110 (0.8) | $1,382 (0.4) | $9,903 (2.0) | $9,147 (1.4) | $7,713 (1.2) |
| Capacity alternative (`s2c`) | ES | −$6,727 (−0.6) | $48,920 (1.7) | $28,840 (1.5) | $6,132 (0.2) | −$15,044 (−0.7) | $38,090 (1.7) | $33,375 (0.9) | $16,694 (0.6) |
| Capacity alternative (`s2c`) | MES |  |  | −$146 (−4.6) | −$208 (−0.1) | −$1,078 (−0.5) | $3,004 (1.3) | $1,687 (0.4) | $1,113 (0.4) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,259 | 138 | 138 | 0 | $0 / $70,630 | 2024: $28,620 / $70,630 |
| Reference set-up | ES | 2,308 | 138 | 138 | 0 | $0 / $10,512 | 2021: $8,788 / $10,512 |
| **Delivered** | NQ | 2,793 | 120 | 180 | 0 | $0 / $372,150 | 2026: $151,330 / $372,150 |
| **Delivered** | ES | 2,846 | 120 | 180 | 0 | $0 / $181,225 | 2026: $51,462 / $181,225 |
| Capacity alternative (`s2c`) | NQ | 3,670 | 180 | 360 | 0 | $0 / $624,480 | 2020: $134,435 / $624,480 |
| Capacity alternative (`s2c`) | ES | 3,822 | 180 | 360 | 0 | $0 / $242,338 | 2020: $61,200 / $242,338 |

**How the settings were chosen** (study `ATS_115_s1c`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 45, 60, 73, 90 and 120 minutes, the bar period counted as one more setting, kept to the 162 of its 5,940 sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 162 settings combinations per instrument (162 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 91 of 162 combinations (56.17%) ended with a net profit. The median Sharpe was 0.05. For the study's choice, Sharpe was 1.11 (1.88 since 2024), with $162/day, 2,793 trades and 23.6 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.11 (range-normalized 0.01, 90% bootstrap interval −0.64 to 0.68), $21/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 1.05 (range-normalized 0.92, 90% bootstrap interval 0.23 to 1.52), $173/day over 1,518 days.
  - The deflated Sharpe ratio is 0.44. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 162 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 26 of 162 combinations (16.05%) ended with a net profit. The median Sharpe was −0.33. For the study's choice, Sharpe was 0.80 (1.68 since 2024), with $60/day, 2,846 trades and 3.4 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.11 (range-normalized 0.19, 90% bootstrap interval −0.52 to 0.78), $9/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.53 (range-normalized 0.57, 90% bootstrap interval −0.16 to 1.22), $43/day over 1,518 days.
  - The deflated Sharpe ratio is 0.33. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 162 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.21. The median out-of-sample percentile of the settings chosen in sample was 94% across those splits.

*Repeated results.* The 11,880 sets of the grid, which this study's sets come from, counted over both instruments and every bar period, returned 10,134 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

**What the second grid found** (study `ATS_115_s2`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; the second grid, run on NQ and on ES on bars of 60, 90 and 120 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

The second grid's choice is candidate `s2` in the table of candidates below. The figures below are that grid's own.

- Grid: 405 settings combinations per instrument (405 with at least 20 trades per 252 sessions on average on both), after 5,940 tried in earlier stages.
- **NQ** (optimizer run, Standard fills, model costs). 291 of 405 combinations (71.85%) ended with a net profit. The median Sharpe was 0.19. For the second grid's choice, Sharpe was 1.46 (1.85 since 2024), with $290/day, 3,968 trades and 29.8 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 1.19 (range-normalized 1.18, 90% bootstrap interval 0.54 to 1.87), $246/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.32 (range-normalized 0.48, 90% bootstrap interval −0.17 to 1.13), $65/day over 1,518 days.
  - The deflated Sharpe ratio is 0.47. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 6,345 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 159 of 405 combinations (39.26%) ended with a net profit. The median Sharpe was −0.10. For the second grid's choice, Sharpe was 0.68 (1.00 since 2024), with $77/day, 4,133 trades and 3.0 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.16 (range-normalized 0.04, 90% bootstrap interval −0.60 to 0.68), −$19/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.20 (range-normalized 0.07, 90% bootstrap interval −0.59 to 0.71), −$22/day over 1,518 days.
  - The deflated Sharpe ratio is 0.12. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 6,345 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.24. The median out-of-sample percentile of the settings chosen in sample was 81% across those splits.

*Repeated results.* The 810 sets of this grid, counted over both instruments and every bar period, returned 570 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "Use the unlettered 73-minute deployment and its 12:30–16:00 Central window. The panel supplies the other reference settings (Strategy115Indep.md, lines 34–36). Keep quantity one, both directions and the effectively neutral ±$50M lifetime caps. The two-hour start and four-hour end steps cover intraday and overnight windows, including the reference, with both flatten choices. PfePeriod changes the PFE lookback and PfeSmooth changes its smoothing. Each uses three equally spaced lengths around the replica value to test a faster or slower response. Five minute-bar periods span 45 to 120 minutes. Reference setup: downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:11."

*The note written with the second grid, before its runs (quoted as written):*

> Second stage for Strategy 115, laid out at 2026-11-29 04:25:31 Central, before any run of it.
>
> Why. The first-stage choice (60-minute bars, window 08:30 to 16:00 Central, close at the window's end on, PfePeriod 20,
> PfeSmooth 10) has two weaknesses that the first grid could not look at. Its PfePeriod of 20 is the largest value that grid
> tested. And 1,955 of its 3,968 NQ trades end at 16:00 Central, when NinjaTrader closes the position at the end of the
> futures session. That minute is thin: in the cost model the version's participation-limit size on NQ is zero, while its
> entries, which fill at 09:01 to 15:01, fall in liquid minutes.
>
> What is tested. One grid on NQ and on ES, on bars of 60, 90 and 120 minutes (three of the five bar periods of the first
> grid, the ones between which its results hardly differed):
>
> - StartTime 07:30, 08:30, 09:30 (the first grid stepped by two hours: 06:30, 08:30, 10:30).
> - EndTime 14:00, 15:00, 16:00 (the first grid stepped by four hours: 12:00, 16:00, 20:00).
> - FlattenAtWindowEnd on (the reference set-up's value and the first stage's choice).
> - PfePeriod 14, 20, 26, 32, 40 (the first grid: 8, 14, 20).
> - PfeSmooth 6, 10, 14 (as in the first grid).
>
> That is 405 sets per instrument. The first grid's 5,940 sets count as earlier trials in this study's deflated Sharpe ratio.
>
> What the window end does. The class treats a bar as inside the window when its closing time is at or after StartTime and
> before EndTime, and on the first bar outside the window it closes the position at the open of the next bar. On 60-minute
> bars an EndTime of 15:00 therefore closes the day's last position at about 15:00 Central, the close of the cash market
> (the fill is stamped 15:01), and takes its last entry at 14:01. An EndTime of 14:00 closes at about 14:00. An EndTime of
> 16:00 is the first stage's choice and leaves the last position to the session close. On 120-minute bars, whose bars close
> on the odd hours, EndTime 14:00 and 15:00 both close at about 15:00. On 90-minute bars EndTime 15:00 closes at about 15:30.
>
> Candidates, fixed now:
>
> - s2: the choice of the same selection rule on this grid.
> - s2c: the choice of the same rule among the sets whose last position of the day is closed at the cash close (EndTime
>   15:00 on 60- or 120-minute bars, and EndTime 14:00 on 120-minute bars, which is the same set), when s2 is not one of them.
>
> Both go to the final comparison with one-minute fills beside the first stage's candidates, and the delivery rule stays
> what it was: the highest final score among the candidates the holding rule allows, if it beats the reference set-up. If
> s2c is not the delivered version and its participation-limit size on NQ or on ES is larger than the delivered version's,
> its section shows it as a labeled capacity alternative. I expect the cash-close exit to raise the participation-limit
> size; whether it costs return is what the runs are for.
>
> Only 115 gets a second stage. It is the first strategy of the order of work and the one with the largest profit, and
> the box's queue for the other strategies is long.

- Of candidate `s1c`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `PfePeriod` 20 (the largest value tested).
- Candidate `s1` scored 1.39. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before the second grid's runs is quoted above).
- Candidate `s1b` scored 1.27. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2c` (the capacity alternative) scored 1.25. It is the choice of the second grid's sets that close the day's last position at the close of the cash market, about 15:00 Central (the note written before its runs is quoted above).
- Candidate `s1c` (delivered) scored 1.39. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the cash-hours sets of the grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.01 (the study's final choice on the same days 1.10); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.92 (the study's final choice on the same days 1.10); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.19 (the study's final choice on the same days 1.07); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.57 (the study's final choice on the same days 1.07). The reference set-up is not a set of this grid, so it has no figure here.

**Capacity alternative (not the class's default): candidate `s2c`.** It is not the default because the delivered settings have the higher final score. It is shown because it earns more at its strict size in the cost model, the smaller of its participation-limit size and its most profitable size searched ("Capacity alternatives"; table "Size" below). Its rows in the tables above are labeled "Capacity alternative". To run it, start from the class's defaults, which are the delivered version's values for NQ and MNQ, set the values below in the strategy's dialog and use the bar period shown. The table lists every setting in which this candidate differs from those defaults on either instrument family, so it also lists settings that go back to the reference set-up's value:

| Setting | Class default | Capacity alternative |
|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 60 (delivered, NQ and MNQ) | 60 |
| `EndTime` | 120000 | 150000 |

**How the capacity alternative was chosen** (study `ATS_115_s2c`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; the second grid, run on NQ and on ES on bars of 60, 90 and 120 minutes, the bar period counted as one more setting, kept to the 135 of its 405 sets whose last position of the day is closed at the cash close; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 135 settings combinations per instrument (135 with at least 20 trades per 252 sessions on average on both), after 6,210 tried in earlier stages.
- **NQ** (optimizer run, Standard fills, model costs). 97 of 135 combinations (71.85%) ended with a net profit. The median Sharpe was 0.15. For the study's choice, Sharpe was 1.38 (1.61 since 2024), with $266/day, 3,670 trades and 29.5 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.94 (range-normalized 0.91, 90% bootstrap interval 0.25 to 1.63), $192/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.80 (range-normalized 0.77, 90% bootstrap interval 0.09 to 1.47), $161/day over 1,518 days.
  - The deflated Sharpe ratio is 0.44. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 6,345 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 43 of 135 combinations (31.85%) ended with a net profit. The median Sharpe was −0.10. For the study's choice, Sharpe was 0.68 (0.97 since 2024), with $74/day, 3,822 trades and 3.2 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.00 (range-normalized 0.10, 90% bootstrap interval −0.56 to 0.72), −$1/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.39 (range-normalized 0.46, 90% bootstrap interval −0.21 to 1.09), $44/day over 1,518 days.
  - The deflated Sharpe ratio is 0.09. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 6,345 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.17. The median out-of-sample percentile of the settings chosen in sample was 95% across those splits.

- Walk-forward inside the cash-close sets of the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.91 (the study's final choice on the same days 1.26); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.77 (the study's final choice on the same days 1.26); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.10 (the study's final choice on the same days 0.76); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.46 (the study's final choice on the same days 0.76). The reference set-up is not a set of this grid, so it has no figure here.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1c (delivered) | 1.39 | 0.88 / 1.83 | 0.84 / 2.00 |
| s1 | 1.39 | 1.43 / 2.03 | 0.69 / 1.40 |
| s1b | 1.27 | 0.86 / 1.71 | 0.71 / 1.82 |
| s2c (capacity alternative) | 1.25 | 1.28 / 1.70 | 0.66 / 1.36 |
| reference | −0.13 | 0.18 / 0.30 | −0.33 / −0.67 |

Each candidate's settings where they differ from the reference set-up's (73-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1c`: bar period 60 minutes; `StartTime` 83000; `EndTime` 120000; `PfePeriod` 20.
- `s1`: bar period 60 minutes; `StartTime` 83000; `PfePeriod` 20.
- `s1b`: bar period 60 minutes; `StartTime` 83000; `EndTime` 120000; `PfePeriod` 20; `PfeSmooth` 14.
- `s2c`: bar period 60 minutes; `StartTime` 83000; `EndTime` 150000; `PfePeriod` 20.
- `s2` has no run of its own: its study chose the set that `s1` is.

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **NQ and MNQ: candidate `s1`** scores 1.66 against 1.28 for the delivered settings: NQ $284 a day, Sharpe 1.43 (delivered $160, 1.10); MNQ $27 a day, Sharpe 1.35 (delivered $15, 1.00). To run it there: 60-minute bars, and set `EndTime` = 160000 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $160 | 1.10 | 11.7 | $925 | 14 | 0.45 | $6,530,662 | 2 | 6 | 2 |
| Delivered | NQ | half impact | $161 | 1.11 | 11.9 | $2,884 | 49 | 0.40 | $22,866,515 | 3 | 16 | 2 |
| Delivered | MNQ | main | $15 | 1.00 | 10.9 | $96 | 16 | 0.40 | $758,987 | 2 | 7 | 1 |
| Delivered | MNQ | half impact | $15 | 1.01 | 11.0 | $303 | 55 | 0.37 | $2,609,591 | 4 | 18 | 1 |
| Delivered | ES | main | $60 | 0.80 | 1.7 | $401 | 17 | 0.31 | $4,062,728 | 2 | 7 | 9 |
| Delivered | ES | half impact | $60 | 0.81 | 1.7 | $1,274 | 58 | 0.29 | $13,862,674 | 4 | 19 | 9 |
| Delivered | MES | main | $5 | 0.57 | 1.4 | $14 | 6 | 0.27 | $162,602 | 1 | 3 | 5 |
| Delivered | MES | half impact | $5 | 0.58 | 1.4 | $38 | 20 | 0.22 | $542,237 | 2 | 8 | 5 |
| Capacity alternative (`s2c`) | NQ | main | $262 | 1.36 | 14.7 | $2,062 | 20 | 0.53 | $12,423,012 | 2 | 8 | 2 |
| Capacity alternative (`s2c`) | NQ | half impact | $266 | 1.38 | 14.9 | $6,796 | 71 | 0.49 | $44,122,301 | 4 | 23 | 2 |
| Capacity alternative (`s2c`) | MNQ | main | $25 | 1.28 | 14.2 | $207 | 21 | 0.49 | $1,329,948 | 2 | 8 | 1 |
| Capacity alternative (`s2c`) | MNQ | half impact | $26 | 1.30 | 14.3 | $685 | 74 | 0.46 | $4,687,911 | 4 | 24 | 1 |
| Capacity alternative (`s2c`) | ES | main | $74 | 0.68 | 1.6 | $428 | 14 | 0.28 | $4,887,324 | 2 | 6 | 8 |
| Capacity alternative (`s2c`) | ES | half impact | $75 | 0.69 | 1.6 | $1,364 | 49 | 0.25 | $17,111,220 | 3 | 17 | 8 |
| Capacity alternative (`s2c`) | MES | main | $3 | 0.28 | 0.7 | $5 | 3 | 0.13 | $118,132 | 1 | 2 | 4 |
| Capacity alternative (`s2c`) | MES | half impact | $4 | 0.29 | 0.8 | $11 | 7 | 0.13 | $275,579 | 1 | 3 | 4 |


### Strategy 134: `Strategy134Optimized`

**Delivered: optimized settings (candidate `s1c`).** On the final comparison it scores 0.74 against −0.22 for the reference set-up: on NQ 0.66 over the whole history and 1.16 for 2024-26 (reference set-up: 0.53 and 0.79), on ES 0.42 and 0.71 (−0.66 and −1.53). In the walk-forward check of its study (the cash-hours sets of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.39 on NQ and −0.88 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.67 and 0.61 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **A candidate that scores higher is not the default, because it carries trades overnight and the reference set-up does not:** `s1` scores 1.17, and 43% of its NQ trades and 41% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day. Its settings and results are under "Alternative" below.

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* While flat, buy when the previous close was at or below confirmed Swing(5) support and the current close reclaims it. Sell short on the corresponding close back below resistance.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (368 trades; NQ, 34-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy134Indep_NQ` and `par2_Strategy134Optimized_NQ`).

*Size:* The class setting `Quantity` (default 1) is the number of contracts of every entry.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered |
|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 34 | 21 |
| `StartTime` | 173000 | 83000 |
| `EndTime` | 224500 | 104500 |
| `SwingStrength` | 5 | 7 |
| `PriorCloseBarsAgo` | 1 | 2 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 362 | 26.3 | 7.0 | 19.3 | $17 | $450 | 0.60 | 0.87 | $30 | $8,025 | 0.60 / 0.53 | 0.38 |
| Reference set-up | MNQ | 348 | 32.0 | 9.0 | 23.0 | $2 | $44 | 0.74 | 0.90 | $3 | $830 | 0.74 / 0.58 | 0.57 |
| Reference set-up | ES | 372 | −0.8 | 2.4 | −3.2 | −$7 | $250 | −0.47 | −1.27 | −$17 | $18,460 | −0.47 / −0.64 | −0.63 |
| Reference set-up | MES | 208 | −2.9 | 3.7 | −6.6 | −$1 | $19 | −1.12 | −1.27 | −$2 | $1,959 | −1.12 / −1.49 | −1.32 |
| **Delivered** | NQ | 841 | 23.0 | 3.1 | 20.0 | $41 | $1,106 | 0.59 | 1.02 | $94 | $22,330 | 0.59 / 0.55 | 0.47 |
| **Delivered** | MNQ | 797 | 23.4 | 5.6 | 17.8 | $4 | $112 | 0.52 | 1.04 | $10 | $2,143 | 0.52 / 0.41 | 0.42 |
| **Delivered** | ES | 789 | 3.9 | 1.7 | 2.2 | $11 | $521 | 0.33 | 0.38 | $15 | $14,321 | 0.33 / 0.19 | 0.25 |
| **Delivered** | MES | 520 | 3.3 | 2.7 | 0.6 | $0.3 | $59 | 0.09 | 0.14 | $1 | $1,713 | 0.09 / −0.16 | −0.02 |
| Alternative (`s1`) | NQ | 429 | 129.7 | 6.6 | 123.1 | $130 | $1,547 | 1.33 | 2.12 | $292 | $24,365 | 1.33 / 1.31 | 1.26 |
| Alternative (`s1`) | MNQ | 395 | 133.0 | 8.6 | 124.3 | $13 | $158 | 1.26 | 1.98 | $28 | $2,694 | 1.26 / 1.22 | 1.20 |
| Alternative (`s1`) | ES | 470 | 12.8 | 2.3 | 10.5 | $30 | $852 | 0.56 | 0.73 | $50 | $26,786 | 0.56 / 0.50 | 0.51 |
| Alternative (`s1`) | MES | 290 | 16.0 | 3.6 | 12.5 | $4 | $97 | 0.58 | 0.53 | $4 | $2,778 | 0.58 / 0.48 | 0.52 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | $1,575 (0.9) | $2,655 (0.2) | $9,615 (1.9) | $850 (0.2) | −$1,790 (−1.0) | −$90 (−0.0) | $8,100 (1.4) | $13,955 (1.1) |
| Reference set-up | MNQ | $44 (0.4) | $789 (0.7) | $988 (2.0) | −$82 (−0.3) | −$46 (−0.2) | $183 (0.5) | $836 (1.4) | $1,294 (1.0) |
| Reference set-up | ES | −$695 (−0.4) | −$2,998 (−0.3) | $2,805 (1.1) | $627 (0.3) | −$2,245 (−1.3) | −$3,185 (−2.2) | −$3,503 (−1.0) | −$5,918 (−1.4) |
| Reference set-up | MES |  |  | $0 (n/a) | −$124 (−0.5) | −$277 (−1.5) | −$216 (−1.1) | −$365 (−1.1) | −$736 (−1.7) |
| **Delivered** | NQ | $2,150 (0.4) | $13,620 (1.4) | $4,180 (0.3) | −$8,335 (−0.4) | $2,110 (0.2) | $37,105 (1.8) | $23,730 (1.1) | $9,360 (0.4) |
| **Delivered** | MNQ | −$254 (−0.8) | $715 (0.7) | $481 (0.3) | −$615 (−0.3) | −$375 (−0.3) | $3,760 (1.8) | $2,442 (1.1) | $957 (0.4) |
| **Delivered** | ES | $837 (0.2) | −$250 (−0.0) | $4,024 (0.7) | $4,019 (0.4) | $2,132 (0.3) | $12,462 (1.2) | $1,299 (0.1) | −$2,573 (−0.3) |
| **Delivered** | MES |  |  | −$2 (−3.4) | −$0.1 (−0.0) | −$4 (−0.0) | $1,058 (1.0) | $447 (0.5) | −$1,094 (−1.2) |
| Alternative (`s1`) | NQ | −$4,320 (−0.8) | $30,820 (1.5) | $18,910 (1.1) | $14,730 (0.7) | −$13,120 (−1.1) | $49,690 (2.7) | $17,205 (1.0) | $150,170 (3.0) |
| Alternative (`s1`) | MNQ | $16 (0.0) | $1,684 (0.9) | $1,761 (1.1) | $1,445 (0.7) | −$1,057 (−0.9) | $5,361 (2.8) | $1,575 (0.9) | $13,770 (2.6) |
| Alternative (`s1`) | ES | −$6,228 (−1.1) | $10,004 (0.7) | $3,453 (0.5) | $19,304 (1.2) | −$2,130 (−0.3) | $14,364 (1.4) | $15,188 (1.1) | $7,593 (0.3) |
| Alternative (`s1`) | MES |  |  | $0 (n/a) | $2,283 (1.4) | −$442 (−0.7) | $1,187 (1.1) | $1,275 (1.0) | $225 (0.1) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 368 | 136 | 340 | 0 | $0 / $48,500 | 2026: $15,950 / $48,500 |
| Reference set-up | ES | 380 | 136 | 340 | 0 | $0 / −$3,188 | 2021: $4,275 / −$3,188 |
| **Delivered** | NQ | 852 | 63 | 126 | 0 | $0 / $94,665 | 2024: $39,225 / $94,665 |
| **Delivered** | ES | 796 | 42 | 126 | 0 | $0 / $36,975 | 2024: $14,912 / $36,975 |
| Alternative (`s1`) | NQ | 434 | 83 | 1,325 | 186 | $279,900 / $279,145 | 2026: $152,520 / $279,145 |
| Alternative (`s1`) | ES | 475 | 83 | 1,298 | 194 | $79,675 / $79,638 | 2022: $21,225 / $79,638 |

**How the settings were chosen** (study `ATS_134_s1c`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 21, 27, 34, 44 and 56 minutes, the bar period counted as one more setting, kept to the 156 of its 5,760 sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 156 settings combinations per instrument (125 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 79 of 156 combinations (50.64%) ended with a net profit. The median Sharpe was 0.02. For the study's choice, Sharpe was 0.57 (1.00 since 2024), with $40/day, 852 trades and 19.0 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.01 (range-normalized 0.07, 90% bootstrap interval −0.50 to 0.67), $1/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.27 (range-normalized 0.39, 90% bootstrap interval −0.24 to 0.97), $25/day over 1,518 days.
  - The deflated Sharpe ratio is 0.23. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 156 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 70 of 156 combinations (44.87%) ended with a net profit. The median Sharpe was −0.04. For the study's choice, Sharpe was 0.31 (0.39 since 2024), with $10/day, 796 trades and 2.1 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.10 (range-normalized 0.12, 90% bootstrap interval −0.64 to 0.70), $3/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.85 (range-normalized −0.88, 90% bootstrap interval −1.59 to −0.25), −$36/day over 1,518 days.
  - The deflated Sharpe ratio is 0.14. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 156 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.27. The median out-of-sample percentile of the settings chosen in sample was 80% across those splits.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The unlettered deployment uses one contract, both directions and 17:30–22:45 Central on 34-minute bars (Strategy134Indep.cs, lines 5–6). Three-hour start and two-hour end steps cover daytime and overnight windows with both flatten choices. Swing strengths 3, 5 and 7 bracket the reference pivot width. PriorCloseBarsAgo compares the close one or two bars earlier to the same current swing level, with the identical offset in the history guard. One is the shortest previous-close lookback. The five bar periods span 21 to 56 minutes. Exits use the swing level or window boundary. Reference setup: downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:40."

- Of candidate `s1c`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EndTime` 104500 (the smallest value tested); `StartTime` 83000 (the smallest value tested); `SwingStrength` 7 (the largest value tested); `BarMinutes` 21 (the smallest value tested).
- Candidate `s1` (the alternative) scored 1.17. It is the study's choice over the whole grid. It carries trades overnight where the reference set-up does not: 43% of its NQ trades and 41% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1b` scored 1.14. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It carries trades overnight where the reference set-up does not: 91% of its NQ trades and 90% of its ES trades are held more than ten hours (reference set-up: none and none), every one of them into the next calendar day, with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s1k` scored 0.59. It is the choice of the sets that leave `FlattenAtWindowEnd` at the reference set-up's value, whatever the length of the window (the first form of the holding rule, which this candidate showed to be too weak). It carries trades overnight where the reference set-up does not: 17% of its NQ trades and 16% of its ES trades are held more than ten hours (reference set-up: none and none), 315 of those 543 trades into the next calendar day. So it cannot be the default ("The holding rule").
- Candidate `s1h` scored 0.65. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s1c` (delivered) scored 0.74. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the cash-hours sets of the grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.07 (the study's final choice on the same days 0.67); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.39 (the study's final choice on the same days 0.67); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.12 (the study's final choice on the same days 0.61); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.88 (the study's final choice on the same days 0.61). The reference set-up is not a set of this grid, so it has no figure here.

**Alternative (not the class's default): candidate `s1`.** It scores higher on the final comparison than the delivered settings and is not the default because it carries trades overnight, which the reference set-up does not ("The holding rule"). Its rows in the tables above are labeled "Alternative". To run it, start from the class's defaults, which are the delivered version's values for NQ and MNQ, set the values below in the strategy's dialog and use the bar period shown. The table lists every setting in which this candidate differs from those defaults on either instrument family, so it also lists settings that go back to the reference set-up's value:

| Setting | Class default | Alternative |
|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 21 (delivered, NQ and MNQ) | 27 |
| `StartTime` | 83000 | 143000 |
| `EndTime` | 104500 | 204500 |
| `FlattenAtWindowEnd` | on | off |

**How the alternative was chosen** (study `ATS_134_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 21, 27, 34, 44 and 56 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 5,760 settings combinations per instrument (5,253 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 2,590 of 5,760 combinations (44.97%) ended with a net profit. The median Sharpe was −0.02. For the study's choice, Sharpe was 1.32 (2.11 since 2024), with $129/day, 434 trades and 121.1 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.51 (range-normalized 0.42, 90% bootstrap interval −0.22 to 1.09), $57/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.50 (range-normalized 0.22, 90% bootstrap interval −0.47 to 0.90), $57/day over 1,518 days.
  - The deflated Sharpe ratio is 0.27. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,760 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 1,351 of 5,760 combinations (23.45%) ended with a net profit. The median Sharpe was −0.23. For the study's choice, Sharpe was 0.60 (0.73 since 2024), with $32/day, 475 trades and 11.0 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.64 (range-normalized −0.66, 90% bootstrap interval −1.26 to 0.00), −$31/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.12 (range-normalized −0.31, 90% bootstrap interval −1.00 to 0.38), −$6/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,760 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.13. The median out-of-sample percentile of the settings chosen in sample was 90% across those splits.

- Of the alternative's settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `SwingStrength` 7 (the largest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.42 (the study's final choice on the same days 1.39, the reference set-up 0.83); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.22 (the study's final choice on the same days 1.39, the reference set-up 0.83); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.66 (the study's final choice on the same days 0.71, the reference set-up −0.66); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.31 (the study's final choice on the same days 0.71, the reference set-up −0.66). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 2, the same as it to two decimals in 1 and above it in 1.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1 (alternative) | 1.17 | 1.16 / 2.29 | 0.38 / 0.85 |
| s1b | 1.14 | 1.17 / 2.09 | 0.34 / 0.97 |
| s1c (delivered) | 0.74 | 0.66 / 1.16 | 0.42 / 0.71 |
| s1h | 0.65 | 0.49 / 1.26 | 0.11 / 0.76 |
| s1k | 0.59 | 0.50 / 1.45 | −0.27 / 0.69 |
| reference | −0.22 | 0.53 / 0.79 | −0.66 / −1.53 |

Each candidate's settings where they differ from the reference set-up's (34-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: bar period 27 minutes; `StartTime` 143000; `EndTime` 204500; `FlattenAtWindowEnd` off; `SwingStrength` 7; `PriorCloseBarsAgo` 2.
- `s1b`: bar period 56 minutes; `EndTime` 204500; `FlattenAtWindowEnd` off; `SwingStrength` 3.
- `s1c`: bar period 21 minutes; `StartTime` 83000; `EndTime` 104500; `SwingStrength` 7; `PriorCloseBarsAgo` 2.
- `s1h`: bar period 27 minutes; `EndTime` 204500.
- `s1k`: bar period 56 minutes; `EndTime` 124500; `SwingStrength` 3.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $41 | 0.59 | 10.0 | $267 | 16 | 0.24 | $3,546,252 | 2 | 7 | 3 |
| Delivered | NQ | half impact | $41 | 0.59 | 10.0 | $824 | 55 | 0.21 | $12,192,120 | 4 | 18 | 3 |
| Delivered | MNQ | main | $4 | 0.52 | 8.9 | $26 | 18 | 0.20 | $404,818 | 2 | 7 | 1 |
| Delivered | MNQ | half impact | $4 | 0.52 | 8.9 | $82 | 61 | 0.19 | $1,371,992 | 4 | 20 | 1 |
| Delivered | ES | main | $11 | 0.33 | 1.1 | $57 | 13 | 0.13 | $1,354,288 | 2 | 6 | 12 |
| Delivered | ES | half impact | $11 | 0.33 | 1.1 | $169 | 42 | 0.12 | $4,375,520 | 3 | 15 | 12 |
| Delivered | MES | main | $0.3 | 0.09 | 0.3 | $0.3 | 2 | 0.04 | $23,426 | 1 | 1 | 7 |
| Delivered | MES | half impact | $0.3 | 0.09 | 0.3 | $1 | 3 | 0.05 | $35,138 | 1 | 2 | 7 |
| Alternative (`s1`) | NQ | main | $130 | 1.33 | 61.6 | $8,542 | 150 | 0.59 | $45,916,653 | 9 | 60 | 0 |
| Alternative (`s1`) | NQ | half impact | $130 | 1.33 | 61.6 | $14,004 | 150 | 0.97 | $46,010,691 | 26 | 150 | 0 |
| Alternative (`s1`) | MNQ | main | $13 | 1.26 | 62.2 | $935 | 150 | 0.63 | $4,711,506 | 10 | 72 | 0 |
| Alternative (`s1`) | MNQ | half impact | $13 | 1.26 | 62.2 | $1,413 | 150 | 0.95 | $4,719,149 | 30 | 150 | 0 |
| Alternative (`s1`) | ES | main | $30 | 0.56 | 5.2 | $917 | 84 | 0.20 | $14,328,377 | 5 | 27 | 0 |
| Alternative (`s1`) | ES | half impact | $30 | 0.56 | 5.2 | $2,540 | 150 | 0.32 | $25,565,702 | 12 | 90 | 0 |
| Alternative (`s1`) | MES | main | $4 | 0.58 | 6.2 | $69 | 53 | 0.21 | $1,025,414 | 3 | 18 | 0 |
| Alternative (`s1`) | MES | half impact | $4 | 0.58 | 6.2 | $231 | 150 | 0.25 | $2,901,282 | 8 | 58 | 0 |


### Strategy 2 Enhanced: `Strategy2EnhancedOptimized`

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.76 against −0.04 for the reference set-up: on NQ 1.13 over the whole history and 1.24 for 2024-26 (reference set-up: −0.25 and −0.07), on ES 0.02 and 0.66 (−0.32 and 0.48). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$126 together and 2024 to 2026 net $277. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.05 on NQ and −0.38 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.29 and 0.36 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* Buy with MACD(12,26,9) at or above its average when ADX(14) crosses above ADXR(10,14) in one bar. Sell with MACD at or below its average on the downward ADX/ADXR cross.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (2,159 trades; NQ, 36-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy2EnhancedIndep_NQ` and `par2_Strategy2EnhancedOptimized_NQ`).

*Size:* Entries are sent with NinjaTrader's own `DefaultQuantity` property of the strategy, which the class sets to 1; the class has no size setting of its own.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 36 | 60 | 60 |
| `UseSessionFilter` | off | on | on |
| `UseStopLoss` | off | on | on |
| `StopLossTicks` | 40 | 280 | 56 |
| `UseTakeProfit` | off | on | on |
| `TakeProfitTicks` | 80 | 80 | 16 |
| `UseMaxDailyTrades` | off | on | on |
| `MaxDailyTrades` | 10 | 1 | 1 |
| `MACDFast` | 12 | 7 | 7 |
| `ADXPeriod` | 14 | 19 | 19 |
| `ADXRLag` | 10 | 6 | 6 |

Not in this table: `TrailTriggerTicks` and `TrailStepTicks`. The class's code never reads them (the replica keeps them so that its panel matches the author's build), so the values the runs carried, scaled for ES like every tick distance, change nothing and need not be set.

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,131 | −3.2 | 6.7 | −10.0 | −$52 | $2,979 | −0.28 | −0.07 | −$15 | $150,953 | −0.28 / −0.36 | −0.41 |
| Reference set-up | MNQ | 2,007 | 3.1 | 8.7 | −5.6 | −$3 | $300 | −0.15 | 0.30 | $7 | $13,990 | −0.15 / −0.30 | −0.27 |
| Reference set-up | ES | 2,104 | −1.0 | 2.3 | −3.3 | −$42 | $1,698 | −0.40 | 0.26 | $30 | $120,430 | −0.40 / −0.54 | −0.48 |
| Reference set-up | MES | 1,268 | −0.4 | 3.6 | −4.0 | −$5 | $188 | −0.42 | 0.06 | $1 | $8,842 | −0.42 / −0.66 | −0.53 |
| **Delivered** | NQ | 561 | 19.7 | 1.8 | 17.9 | $25 | $324 | 1.21 | 1.22 | $27 | $8,272 | 1.17 / 0.98 | 0.95 |
| **Delivered** | MNQ | 536 | 18.7 | 4.4 | 14.4 | $2 | $33 | 0.95 | 0.55 | $1 | $840 | 0.90 / 0.58 | 0.70 |
| **Delivered** | ES | 547 | 2.1 | 1.3 | 0.8 | $3 | $172 | 0.25 | 0.94 | $10 | $6,160 | 0.21 / −0.08 | 0.07 |
| **Delivered** | MES | 331 | 2.4 | 2.0 | 0.4 | $0.1 | $17 | 0.11 | 0.34 | $0.4 | $741 | 0.06 / −0.47 | −0.11 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$9,154 (−0.6) | −$37,414 (−0.9) | −$43,778 (−1.3) | −$23,440 (−0.4) | $18,771 (0.5) | $36,579 (0.8) | $12,999 (0.2) | −$60,880 (−1.0) |
| Reference set-up | MNQ | −$1,287 (−1.2) | −$4,047 (−1.0) | −$2,344 (−0.7) | −$3,501 (−0.6) | $491 (0.1) | $5,893 (1.2) | $2,779 (0.5) | −$3,621 (−0.6) |
| Reference set-up | ES | −$16,038 (−1.3) | −$11,454 (−0.4) | $8,036 (0.5) | −$47,938 (−1.3) | −$41,492 (−1.9) | $30,560 (1.3) | −$8,149 (−0.3) | $242 (0.0) |
| Reference set-up | MES |  |  | $104 (3.4) | −$2,739 (−0.8) | −$4,257 (−2.0) | $2,681 (1.1) | −$1,651 (−0.5) | −$473 (−0.1) |
| **Delivered** | NQ | $1,853 (0.5) | $6,816 (1.3) | $2,269 (0.4) | $6,815 (1.4) | $12,756 (2.4) | −$1,727 (−0.3) | $15,380 (3.2) | $6,053 (1.1) |
| **Delivered** | MNQ | $199 (0.8) | $449 (0.8) | $515 (1.1) | $447 (0.9) | $1,308 (2.5) | −$425 (−0.7) | $1,163 (2.3) | $194 (0.3) |
| **Delivered** | ES | −$4,204 (−1.5) | $435 (0.2) | $2,563 (1.0) | $3,613 (1.4) | −$4,342 (−1.3) | $1,315 (0.4) | $2,023 (0.8) | $4,096 (1.9) |
| **Delivered** | MES |  |  | $0 (n/a) | $355 (1.4) | −$481 (−1.5) | $171 (0.6) | $11 (0.0) | $95 (0.4) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,158 | 468 | 1,019 | 790 | $381,565 / −$33,665 | 2024: $45,435 / −$33,665 |
| Reference set-up | ES | 2,125 | 443 | 1,019 | 774 | $201,412 / −$22,788 | 2024: $37,662 / −$22,788 |
| **Delivered** | NQ | 567 | 28 | 179 | 0 | $0 / $55,240 | 2025: $14,430 / $55,240 |
| **Delivered** | ES | 554 | 25 | 161 | 0 | $0 / $14,712 | 2026: $4,538 / $14,712 |

**How the settings were chosen** (study `ATS_2Enh_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 24, 36, 48 and 60 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 5,832 settings combinations per instrument (5,832 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 1,838 of 5,832 combinations (31.52%) ended with a net profit. The median Sharpe was −0.24. For the study's choice, Sharpe was 1.33 (1.42 since 2024), with $27/day, 610 trades and 17.9 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.29 (range-normalized −0.25, 90% bootstrap interval −0.86 to 0.37), −$12/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.31 (range-normalized 0.05, 90% bootstrap interval −0.64 to 0.68), −$17/day over 1,518 days.
  - The deflated Sharpe ratio is 0.01. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,832 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 749 of 5,832 combinations (12.84%) ended with a net profit. The median Sharpe was −0.80. For the study's choice, Sharpe was 0.32 (0.79 since 2024), with $3/day, 592 trades and 1.0 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.02 (range-normalized −0.04, 90% bootstrap interval −0.72 to 0.67), $1/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.54 (range-normalized −0.38, 90% bootstrap interval −1.10 to 0.34), −$15/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,832 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.04. The median out-of-sample percentile of the settings chosen in sample was 92% across those splits.

*Repeated results.* The 11,664 sets of this grid, counted over both instruments and every bar period, returned 10,102 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The January starting setup disables the filters. The two reference replays used 36-minute NQ bars (independent-strategies/Strategy2EnhancedIndep.md:47). Stage one compares unrestricted entries with 08:30–15:00 Central. Both directions, one contract, and disabled HMM, adaptive direction, trailing and drawdown match the supported configuration. Both currency gates are off. The grids retain the endpoints and midpoint of the earlier tick brackets and test one, three or five entries per day. ES tick distances are one fifth of NQ. The fast MACD length, shared ADX smoothing period and ADXR lag each take three values around the replica length. Using one ADXPeriod keeps ADXR based on the same ADX as its crossover input. MACDSlow, MACDSmooth, the one-bar crossover and the zero MACD histogram boundary stay at their replica values to fit the budget. Four bar periods test the 36-minute reference across 24–60 minutes. Reference setup: content/newsletter/2026-01-08-automated-trading-strategy-2-updated/index.md:135."

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `ADXPeriod` 19 (the largest value tested); `ADXRLag` 6 (the smallest value tested); `MACDFast` 7 (the smallest value tested); `StopLossTicks` 280 (the largest value tested); `TakeProfitTicks` 80 (the smallest value tested); `BarMinutes` 60 (the largest value tested).
- Candidate `s1` scored 0.69. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.76. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1c` scored −0.67. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.25 (the study's final choice on the same days 1.29); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.05 (the study's final choice on the same days 1.29); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.04 (the study's final choice on the same days 0.36); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.38 (the study's final choice on the same days 0.36). The reference set-up is not a set of this grid, so it has no figure here.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1b (delivered) | 0.76 | 1.13 / 1.24 | 0.02 / 0.66 |
| s1 | 0.69 | 1.07 / 1.27 | −0.01 / 0.42 |
| reference | −0.04 | −0.25 / −0.07 | −0.32 / 0.48 |
| s1c | −0.67 | 0.29 / −0.05 | −1.48 / −1.42 |

Each candidate's settings where they differ from the reference set-up's (36-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1b`: bar period 60 minutes; `UseSessionFilter` on; `UseStopLoss` on; `StopLossTicks` 280 on NQ and 56 on ES; `UseTakeProfit` on; `TakeProfitTicks` 80 on NQ and 16 on ES; `UseMaxDailyTrades` on; `MaxDailyTrades` 1; `MACDFast` 7; `ADXPeriod` 19; `ADXRLag` 6.
- `s1`: bar period 60 minutes; `UseSessionFilter` on; `UseStopLoss` on; `StopLossTicks` 280 on NQ and 56 on ES; `UseTakeProfit` on; `TakeProfitTicks` 80 on NQ and 16 on ES; `UseMaxDailyTrades` on; `MaxDailyTrades` 3; `ADXPeriod` 19; `ADXRLag` 6.
- `s1c`: bar period 48 minutes; `UseSessionFilter` on; `UseStopLoss` on; `StopLossTicks` 40 on NQ and 8 on ES; `UseTakeProfit` on; `TakeProfitTicks` 80 on NQ and 16 on ES; `UseMaxDailyTrades` on; `MaxDailyTrades` 1; `ADXPeriod` 9.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $25 | 1.21 | 9.0 | $204 | 19 | 0.52 | $1,239,320 | 2 | 9 | 0 |
| Delivered | NQ | half impact | $25 | 1.21 | 9.0 | $644 | 81 | 0.36 | $5,641,661 | 5 | 21 | 0 |
| Delivered | MNQ | main | $2 | 0.95 | 7.2 | $13 | 16 | 0.38 | $106,934 | 2 | 7 | 0 |
| Delivered | MNQ | half impact | $2 | 0.95 | 7.2 | $41 | 57 | 0.33 | $394,879 | 4 | 15 | 0 |
| Delivered | ES | main | $3 | 0.25 | 0.4 | $6 | 4 | 0.13 | $137,759 | 1 | 2 | 3 |
| Delivered | ES | half impact | $3 | 0.25 | 0.4 | $14 | 13 | 0.10 | $448,116 | 2 | 5 | 3 |
| Delivered | MES | main | $0.1 | 0.11 | 0.2 | $0.1 | 1 | 0.11 | $3,474 | 1 | 1 | 1 |
| Delivered | MES | half impact | $0.1 | 0.11 | 0.2 | $0.2 | 2 | 0.07 | $6,954 | 1 | 2 | 1 |


### Strategy 159: `Strategy159Optimized`

**Delivered: optimized settings (candidate `s2c`).** On the final comparison it scores 0.38 against −0.39 for the reference set-up: on NQ 0.33 over the whole history and 1.80 for 2024-26 (reference set-up: −0.58 and 0.00), on ES −0.59 and −0.00 (−0.96 and 0.00). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$30,754 on ES and −$4,260 on MES, against $105,085 on NQ and $10,011 on MNQ. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$50,177 together and 2023 to 2026 net $155,262. **The reference set-up stops trading in the back-test; the delivered version does not:** the reference set-up enters its last trade on NQ on 2022-04-19 and on ES on 2020-01-02; the delivered version enters its last trade on NQ on 2026-11-13 and on ES on 2026-11-13 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). "Why it stops trading in the back-test" below gives my reading of the cause in the code and the runs that test it. In the walk-forward check of its study (the cash-close sets of the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.83 on NQ and 0.11 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.16 and −0.60 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.79. In 79% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half). **Started on other days, its result keeps its sign.** The class gives its contract to one of two playbooks by a weight worked out from its own closed trades, so a run's trades depend on the trades before them. Run from 5 first days in 2019 and early 2020, the delivered settings net between $66 and $81 a day on NQ and between −$19 and −$0.5 a day on ES after costs over the window all those runs share, 2020-01-02 to the end: a gain on NQ and a loss on ES from every first day. The tables of this section are the runs started on 2019-01-02, one of those draws ("How much a result depends on the day the run starts" below). **A candidate that scores higher is not the default, because it holds trades longer than ten hours and the reference set-up does not, which is the test of the holding rule:** `s2` scores 0.56, and 11% of its NQ trades and 10% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 13 hours). Its settings and results are under "Alternative" below.

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* Every entry order is sent in the class's Mixed regime ("Why it stops trading in the back-test" below), and only while `PredictiveFactor` (13) is above `MixedPredictiveThreshold` (10). There the class has two signals. The trend playbook's: long when EMA(20) is above EMA(50), the close is above EMA(20), and MACD is above `MomentumLevel` (0) and above its average line; short on the mirror comparisons. The range playbook's: long when RSI(14) is below 20, or below 30 with the close under the Bollinger middle band; short when it is above 80, or above 70 with the close over the middle band. Both can signal on one bar. At one contract the contract then goes to the trend playbook when the class's trend weight is above 0.5 and to the range playbook otherwise. A signal against the open position closes it, whichever playbook gives it and whether or not that playbook gets the contract. The playbook with the contract then sends an entry unless its side is the side that was held at that bar, so an opposite signal with the contract reverses the position; on the side already held it sends no new entry, and when it is the playbook that opened the trade it sets that trade's stop again (for the range playbook also its target). The entry names in the trade lists (`TrendLong`, `RangeShort` and so on) name the playbook, not the regime.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (250 trades; NQ, 5-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy159Indep_NQ` and `par2_Strategy159Optimized_NQ`).

**Why it stops trading in the back-test.** Line numbers in this block are those of the research class (`tools/class_sources/Strategy159Optimized.cs`); the delivered file holds the same code a few lines further down, behind its header comments and default lines.

At the reference set-up's values only one of the class's four regimes can send an entry order.

- Bullish and Bearish. The entry asks for a close above the highest high of the last nine bars, or below their lowest low (lines 208 to 215). NinjaTrader's `MAX` and `MIN` include the current bar (`@MAX.cs` and `@MIN.cs` on the test machine, lines 78 to 89; those files are not in this folder), and a bar's close is never above its own high or below its own low.
- Range. The entry asks for a close at or beyond a Bollinger band and outside a zone around the middle band (lines 198 and 216 to 220), and the reference set-up puts the bands 20 standard deviations from the average of the last 73 closes (`BBStdDev` 20, `BBPeriod` 73). NinjaTrader's band is that average plus or minus the multiple of the standard deviation of the same 73 closes (`@Bollinger.cs` lines 42 to 54, `@StdDev.cs` lines 49 to 55, also on the test machine only), and no value of a sample of 73 lies more than √72, about 8.5, standard deviations from the sample's average. If all 73 closes are equal the bands sit on the close, and the test for the zone, which is strict, fails.

So every entry order is sent while the class is in its Mixed regime, whichever playbook's name the order carries: `TrendLong`, `TrendShort`, `RangeLong` and `RangeShort` in the trade lists name the playbook, not the regime.

*How the class gets to Mixed and away from it* (`UpdateRegime`, lines 258 to 300). At each bar inside the trading window the class works out a trend weight, T / (T + R), from the profit factors of four records of closed trades, each holding at most the last 36 (`LookbackPeriodForPerformance`). In Mixed, T and R are the averages of each playbook's two records; in Range they are the two records kept for Range; in Bullish and Bearish the two kept for those. A record's profit factor is its gains divided by its losses, 10 for a record with gains and no losses, and 1 for a record that is empty or holds only results of zero; a record of losses alone gives zero. In Mixed the two factors of a playbook are averaged as they are. A T or R of zero or less is then replaced by 0.1, which in Range, Bullish and Bearish happens when the record read holds losses alone. From the weight and RSI the class proposes a regime: Bullish when the weight is above `TrendThreshold` (0.6) and RSI is above 65, Bearish when the weight is above it and RSI is below 35, otherwise Range when RSI is between 20 and 80 and Mixed when it is not. The proposal replaces the confirmed regime once that one has stood for three bars. Entries use the confirmed regime, which is Mixed when the strategy starts. So Mixed can be proposed only at a bar where RSI is at or beyond 20 or 80 and the weight, as the regime of the moment computes it, is not above the threshold.

*Which records fill* (lines 302 to 325, 358 to 359). A closed trade is filed under the playbook name and the regime that the latest bar with a signal recorded, and signals arise only in Mixed. The name recorded is that of the playbook that got the contract at that bar, which is not always the playbook that opened the trade being closed: the first trade of the reference set-up's list on NQ, a `TrendShort` that made $160, was closed by a `RangeLong` signal and is filed under the range playbook. So results filed under the trend playbook go to the record the Range regime reads, results filed under the range playbook go to the record the Bullish and Bearish regimes read, and the other two records stay empty, at a profit factor of 1. Write a for the first record's profit factor and b for the second's, each with 0.1 in place of zero: the weight is a / (a + 1) in Range and 1 / (1 + b) in Bullish and Bearish. (In Mixed, where the factors are averaged before that replacement, it is (a + 1) / (a + b + 2).) The first two are both above 0.6 when a is above 1.5 and b is below 2/3, that is, when the results filed under the trend playbook hold gains of more than one and a half times their losses and those filed under the range playbook hold losses of more than one and a half times their gains.

*The silent state.* When that holds and the class is flat and outside Mixed, with no closed trade left to file, it does not come back. In Range an extreme RSI now proposes Bullish or Bearish; from there the proposal is Bullish, Bearish or Range; no order is sent, so no trade closes, and the records, which change only when a trade closes, stay as they are. A position still open when the class leaves Mixed does close later (by its stop, its target, the end of the window or the session's close) and that close is filed, so the state is final only after it. The records start empty each time the strategy is started (lines 144 to 166), so the records a run holds, and with them whether and when it reaches that state, depend on the day it starts and on its settings. Not every set of settings does: in the optimizer's runs of the first grid, on NQ 854 of the 1,296 sets make their last trade in 2019, 147 have a trade in 2024-26 and 85 trade within 30 days of the last day; on ES 698 of the 1,296 sets make their last trade in 2019, 74 have a trade in 2024-26 and 23 trade within 30 days of the last day (`evidence/studies/ATS_159_s1_last_trade.json`).

That account is my reading of the code; the state a run ends in was not read out of the platform. Two things support it. First, the author's keyed build shows the same dependence on the start date in the two runs recorded for the replication: the replica reproduces its trade list byte for byte on NQ on 5-minute bars, 250 trades when started on 01/01/2019 and run to 11/13/2026, and 78 trades over the last year of the same bars when started on 11/01/2025 (`independent-strategies/Strategy159Indep.md`, lines 74 to 79; line 38 of that note records the three weights above 0.60 at one checkpoint of the long run). What those two runs show is the keyed build's behaviour; how it comes about inside the keyed build they do not show. Second, the test runs below.

Each run is one contract on 5-minute bars with fills on one-minute bars; a run without a start date covers the whole history, 2019-01-02 to 2026-11-13. The first row of each set-up is its run in the final comparison; the others are test runs and not candidates (`evidence/runs/aprobe_159_*`). "Before costs" is the Analyzer's total over every trade of the run. "After costs" is the cost model's total over the trades it could price; it leaves out the trades the model cannot price ("Trades the model cannot price" says which; `evidence/capacity/unpriced_trades.csv` lists them for the runs of the reference set-up and of the delivered version in the final comparison, not for the other rows), so the two columns are not sums over the same trades.

| Set-up | Change | NQ trades | NQ last entry | NQ net before costs | NQ net after costs | ES trades | ES last entry | ES net before costs | ES net after costs |
|---|---|---:|---|---:|---:|---:|---|---:|---:|
| reference set-up | none | 250 | 2022-04-19 | $5,490 | −$3,921 | 101 | 2020-01-02 | −$1,338 | −$4,224 |
| reference set-up | `TrendThreshold` 1 | 772 | 2026-11-09 | −$8,450 | −$37,176 | 744 | 2026-11-04 | −$10,700 | −$33,514 |
| reference set-up | `EmptyProfitFactor` 0.0001 | 337 | 2026-10-01 | $12,370 | −$425 |  |  |  |  |
| reference set-up | started 2024-01-02 | 24 | 2024-02-27 | −$1,625 | −$2,468 | 267 | 2026-11-04 | −$288 | −$8,552 |
| reference set-up | started 2026-07-31 | 11 | 2026-10-01 | $3,460 | $2,921 | 5 | 2026-09-22 | −$200 | −$355 |
| `s1` | none | 524 | 2021-06-04 | −$12,960 | −$22,516 | 498 | 2023-01-18 | $27,575 | $17,202 |
| `s1` | `TrendThreshold` 1 | 1,911 | 2026-11-13 | −$72,395 | −$107,394 | 1,652 | 2026-11-13 | $1,125 | −$34,911 |
| `s1b` | none | 401 | 2021-04-27 | $31,340 | $22,122 | 955 | 2024-12-18 | $15,312 | −$5,069 |
| `s1b` | `TrendThreshold` 0.8 | 986 | 2023-01-23 | −$11,215 | −$32,375 | 1,605 | 2026-11-13 | $6,375 | −$28,816 |
| `s1b` | `TrendThreshold` 1 | 1,876 | 2026-11-13 | −$990 | −$40,117 | 1,609 | 2026-11-13 | $13,200 | −$22,069 |

With `TrendThreshold` at 1 the class cannot propose Bullish or Bearish at all, because the weight never exceeds 1. That does not force an entry; it removes this one way of stopping. Each of the three set-ups tried then enters trades in November 2026 on NQ and on ES (in this block a run "trades to the end" when its last entry is within 30 days of its last day), where at its own threshold of 0.6 it stops years earlier. None of those runs has a gain after costs. The threshold changes which trades are made, not only how long the class trades: 72 of the reference set-up's 250 entry times on NQ are not among the entry times of its run at 1, because an earlier trade or a different regime moves what follows. A threshold of 0.8 is not enough: at `s1b`'s settings the class still stops on NQ (last entry 2023-01-23) and trades to the end on ES. `EmptyProfitFactor` is the profit factor the class gives an empty record, 1 in the reference set-up. At 0.0001 the weight in Bullish and Bearish is 0.0001 / (0.0001 + b), above 0.6 only while b is below 0.00007. A record of losses alone counts as 0.1 there and an empty one as 0.0001 (a weight of 0.5), so only a record holding both gains and losses could bring b that low. In this run none can: its smallest gain is $5 and its 35 largest losses add up to $27,375, so a record of at most 36 results with a gain in it has a profit factor of at least 5 / 27,375, about 0.00018. The class then leaves those regimes as soon as the confirmation allows, for Mixed if RSI is at or beyond 20 or 80 at that bar and for Range otherwise, so in this run Mixed stays within reach through that door. That is a statement about this run's trades, not about every record the class could hold. The reference set-up then enters trades in every year of the run on NQ (337 trades; 49 in 2025 and 18 in 2026; last entry 2026-10-01). By this block's rule it does not trade to the end, because its last entry is 43 days before the last day. Its entries are sparse throughout, though: 35 of the gaps between its entry days are longer than 30 days, 16 are longer than 43 days, and the longest is 111 days. I read that as a run that has not fallen silent, which agrees with the account above; it is one run on one instrument and does not prove the account. The reference set-up started later, to the same last day (2026-11-13): started 2024-01-02: 24 trades on NQ, the last entered on 2024-02-27 and 267 trades on ES, the last entered on 2026-11-04; started 2026-07-31: 11 trades on NQ, the last entered on 2026-10-01 and 5 trades on ES, the last entered on 2026-09-22. The run started on 2019-01-02 makes its last entry on 2022-04-19 on NQ and on 2020-01-02 on ES, so the entries a run shows, and whether it trades to the end by this block's rule, change with the day it is started. The runs do not record the regime or the records they end with.

What this means for use. A back-test of this class from 2019 says nothing about it after the day it falls silent, and a strategy started on a chart begins with empty records and files the trades of the days that chart loads, not those of a back-test. In the final comparison the silent days stay in a candidate's whole-history figure as days with a result of zero, and its 2024-26 figure is zero where it has no trade in those years (a window whose daily results do not vary scores zero). The second grid ("The second grid of 159") holds `TrendThreshold` at 1, so that its versions are compared with the switch out of the way.

**How much a result depends on the day the run starts.** The class gives its one contract to the trend playbook or to the range playbook by a weight it works out from its own closed trades ("What it trades on" above), and on one bar the two playbooks can point in opposite directions. Which trades a run makes therefore depends on the trades it made before, back to its first day. Two comparisons show how much.

*A mini and its micro.* The micro contracts' histories on the test machine begin later than the minis', and a micro's prices differ from its mini's by a tick here and there, so this comparison mixes other prices with another first day. Each line is over the micro's history, in index points before costs.

- Candidate `s2c`, NQ against MNQ, from 2019-05-06: 1,545 trades and 6,822 points on NQ, 1,553 trades and 7,317 points on MNQ; of the 1,136 entry times the two runs share, 861 are on the same side.
- Candidate `s2c`, ES against MES, from 2021-12-03: 947 trades and −20 points on ES, 907 trades and −149 points on MES; of the 668 entry times the two runs share, 463 are on the same side.
- Candidate `s2`, NQ against MNQ, from 2019-05-14: 217 trades and 1,857 points on NQ, 223 trades and −695 points on MNQ; of the 175 entry times the two runs share, 100 are on the same side.
- Candidate `s2`, ES against MES, from 2021-12-27: 124 trades and 487 points on ES, 123 trades and −190 points on MES; of the 102 entry times the two runs share, 79 are on the same side.

*The same instrument, another first day.* Candidates `s2c` and `s2` were run again on NQ and on ES, with one-minute fills and their own settings, from four later first days (the note written before these runs is `evidence/studies/ATS_159_start_design.md`). The table gives each run over the window all five share, 2020-01-02 to the last day (2026-11-13), after costs, and how its entries in that window compare with those of the run of record, the one the tables of this section use.

| Candidate | Instr. | Run started | Trades entered in the window | Net $/day in the window | Sharpe in the window | Entry times shared with the run of record | Of those, on the same side |
|---|---|---|---:|---:|---:|---:|---:|
| `s2c` | NQ | 2019-01-02 (run of record) | 1,389 | $68 | 0.84 |  |  |
| `s2c` | NQ | 2019-04-01 | 1,386 | $76 | 0.93 | 1,220 | 1,049 |
| `s2c` | NQ | 2019-07-01 | 1,384 | $81 | 1.00 | 1,259 | 1,143 |
| `s2c` | NQ | 2019-10-01 | 1,388 | $81 | 1.00 | 1,262 | 1,152 |
| `s2c` | NQ | 2020-01-02 | 1,395 | $66 | 0.82 | 1,299 | 1,257 |
| `s2c` | ES | 2019-01-02 (run of record) | 1,251 | −$12 | −0.29 |  |  |
| `s2c` | ES | 2019-04-01 | 1,213 | −$0.7 | −0.02 | 940 | 748 |
| `s2c` | ES | 2019-07-01 | 1,213 | −$0.7 | −0.02 | 940 | 748 |
| `s2c` | ES | 2019-10-01 | 1,210 | −$0.5 | −0.01 | 948 | 762 |
| `s2c` | ES | 2020-01-02 | 1,233 | −$19 | −0.46 | 1,062 | 886 |
| `s2` | NQ | 2019-01-02 (run of record) | 203 | $15 | 0.29 |  |  |
| `s2` | NQ | 2019-04-01 | 201 | −$1.7 | −0.03 | 164 | 107 |
| `s2` | NQ | 2019-07-01 | 204 | −$5.3 | −0.09 | 169 | 109 |
| `s2` | NQ | 2019-10-01 | 194 | $11 | 0.20 | 176 | 140 |
| `s2` | NQ | 2020-01-02 | 196 | $9.7 | 0.19 | 176 | 140 |
| `s2` | ES | 2019-01-02 (run of record) | 156 | $8.4 | 0.32 |  |  |
| `s2` | ES | 2019-04-01 | 152 | −$7.9 | −0.26 | 137 | 116 |
| `s2` | ES | 2019-07-01 | 156 | $0.5 | 0.02 | 140 | 94 |
| `s2` | ES | 2019-10-01 | 153 | −$5.8 | −0.21 | 142 | 113 |
| `s2` | ES | 2020-01-02 | 159 | −$7.8 | −0.29 | 143 | 77 |

The range of the net result over the window, by candidate: `s2c`: $66 to $81 a day on NQ over 5 first days and −$19 to −$0.5 a day on ES over 5 first days; `s2`: −$5.3 to $15 a day on NQ over 5 first days and −$7.9 to $8.4 a day on ES over 5 first days. The settings, the prices and the costs are the same in every run of a line; only the first day differs. A figure of this class in a back-test is therefore one draw of a process that depends on where the run begins, and a strategy started on a chart begins with empty records on the day that chart loads. In this test the draws of `s2c` keep their sign (a gain on NQ and a loss on ES) and the draws of `s2` change sign on NQ and ES. The final comparison was made on the runs of record and was not changed by this test (the note fixed that before the runs).

*Size:* The size of an entry is computed in the class (`quantity`). The computed size is `BasePositionSize` times the regime's size factor (0.5 in the Mixed regime, the only one that enters), rounded up, then times the volatility and RSI size factors (0.5 each when they apply), cut to a whole number, capped at `MaxPositionSize` and never below 1. The reference set-up, every run here and the delivered class's defaults have `BasePositionSize` 1 and `MaxPositionSize` 1 (the replica's own default for the cap is 3, and the delivered file sets it back to 1), so every order is one contract. A larger size needs both settings raised; read from the code and not run: with both at 10 an order is 5 contracts, 2 when one of the two factors applies and 1 when both do.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 5 | 8 | 8 |
| `MACDFast` | 12 | 17 | 17 |
| `TrendThreshold` | 0.6 | 1 | 1 |
| `ShowOutputPanel` | on | off | off |
| `StartTime` | 20000 | 83000 | 83000 |
| `EndTime` | 50000 | 150000 | 150000 |
| `VolatilityThreshold` | 18 | 18 | 3.6 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 244 | 4.3 | 7.5 | −3.2 | −$2 | $104 | −0.29 | 0.00 | $0 | $7,506 | −0.30 / −0.57 | −0.85 |
| Reference set-up | MNQ | 180 | −12.5 | 9.5 | −22.0 | −$1 | $15 | −1.10 | 0.00 | $0 | $2,126 | −1.10 / −1.33 | −1.39 |
| Reference set-up | ES | 95 | −1.1 | 2.5 | −3.6 | −$2 | $30 | −1.09 | 0.00 | $0 | $4,304 | −1.09 / −1.30 | −1.19 |
| Reference set-up | MES | 0 of 2 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| **Delivered** | NQ | 1,585 | 16.9 | 3.6 | 13.3 | $52 | $1,203 | 0.68 | 1.77 | $186 | $54,693 | 0.67 / 0.56 | 0.45 |
| **Delivered** | MNQ | 1,548 | 19.2 | 6.2 | 12.9 | $5 | $121 | 0.67 | 1.11 | $11 | $3,788 | 0.66 / 0.45 | 0.47 |
| **Delivered** | ES | 1,417 | 0.0 | 1.8 | −1.7 | −$15 | $616 | −0.39 | 0.21 | $11 | $62,288 | −0.40 / −0.63 | −0.54 |
| **Delivered** | MES | 888 | −1.0 | 2.9 | −3.8 | −$3 | $70 | −0.75 | −0.16 | −$1 | $6,081 | −0.76 / −1.15 | −0.95 |
| Alternative (`s2`) | NQ | 223 | 35.0 | 5.4 | 29.6 | $16 | $769 | 0.33 | 0.51 | $35 | $22,920 | 0.33 / 0.31 | 0.28 |
| Alternative (`s2`) | MNQ | 222 | −11.5 | 7.7 | −19.2 | −$1 | $91 | −0.19 | −0.09 | −$1 | $5,253 | −0.19 / −0.24 | −0.23 |
| Alternative (`s2`) | ES | 173 | 8.2 | 2.1 | 6.1 | $7 | $397 | 0.26 | 0.87 | $30 | $13,531 | 0.26 / 0.21 | 0.23 |
| Alternative (`s2`) | MES | 120 | −6.2 | 3.3 | −9.5 | −$1 | $55 | −0.32 | −0.44 | −$2 | $2,439 | −0.32 / −0.40 | −0.36 |

A row marked "0 of n" is a run whose n trades the cost model could not price, so the row has no figures; that is not a result of zero. Here: Reference set-up on MES (2 trades). The trades were filled at a minute for which the model does not yet have 20 earlier sessions with a bar; `evidence/capacity/unpriced_trades.csv` lists them.

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$1,655 (−1.2) | $1,578 (0.8) | −$3,503 (−1.1) | −$342 (−0.1) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) |
| Reference set-up | MNQ | −$447 (−3.2) | −$1,639 (−2.6) | $107 (0.9) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) |
| Reference set-up | ES | −$4,214 (−3.1) | −$10 (−1.0) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) |
| Reference set-up | MES |  |  | n/a | n/a | n/a | n/a | n/a | n/a |
| **Delivered** | NQ | −$15,705 (−2.7) | −$13,133 (−1.0) | −$10,214 (−0.9) | −$11,127 (−0.6) | $17,166 (1.3) | $49,870 (2.4) | $54,399 (1.8) | $33,828 (1.3) |
| **Delivered** | MNQ | −$980 (−2.6) | −$2,796 (−2.2) | $2,501 (2.1) | $2,092 (1.1) | $653 (0.5) | $4,265 (2.4) | $2,084 (0.7) | $2,192 (0.8) |
| **Delivered** | ES | −$9,893 (−2.3) | $6,714 (0.6) | −$5,589 (−0.9) | −$19,413 (−1.8) | −$10,446 (−1.8) | −$16,978 (−1.6) | $16,834 (1.1) | $8,017 (0.9) |
| **Delivered** | MES |  |  | −$114 (−3.8) | −$2,646 (−2.7) | −$882 (−1.5) | −$296 (−0.3) | −$1,013 (−0.6) | $691 (0.7) |
| Alternative (`s2`) | NQ | $6,370 (1.7) | −$2,891 (−0.6) | −$12,822 (−1.2) | $6,945 (0.7) | $9,573 (1.3) | $7,318 (0.7) | −$10,020 (−0.5) | $28,537 (1.7) |
| Alternative (`s2`) | MNQ | −$299 (−1.0) | −$195 (−0.3) | −$820 (−0.8) | $534 (0.5) | −$772 (−1.2) | −$1,259 (−1.0) | −$2,201 (−0.8) | $2,884 (1.7) |
| Alternative (`s2`) | ES | −$1,648 (−0.5) | −$5,058 (−0.8) | −$1,021 (−0.4) | −$2,159 (−0.4) | $936 (0.3) | $8,014 (1.4) | $15,381 (1.1) | −$1,181 (−0.3) |
| Alternative (`s2`) | MES |  |  | $0 (n/a) | $201 (0.4) | −$234 (−0.6) | $632 (1.1) | −$1,573 (−0.9) | −$448 (−1.0) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 250 | 5 | 125 | 0 | $0 / $5,490 | 2020: $2,940 / $5,490 |
| Reference set-up | ES | 101 | 5 | 95 | 0 | $0 / −$1,338 | 2020: $50 / −$1,338 |
| **Delivered** | NQ | 1,602 | 8 | 280 | 0 | $0 / $132,680 | 2025: $57,730 / $132,680 |
| **Delivered** | ES | 1,430 | 8 | 256 | 0 | $0 / $1,725 | 2025: $20,938 / $1,725 |
| Alternative (`s2`) | NQ | 223 | 120 | 779 | 25 | −$38,220 / $39,040 | 2026: $29,175 / $39,040 |
| Alternative (`s2`) | ES | 175 | 120 | 539 | 17 | $18,112 / $17,875 | 2025: $16,012 / $17,875 |

**How the settings were chosen** (study `ATS_159_s2c`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; the second grid, run on NQ and on ES on bars of 5, 8, 15, 30, 60, 120 and 240 minutes, the bar period counted as one more setting, kept to the 486 of its 4,536 sets that trade the cash hours and close at the window's end; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 486 settings combinations per instrument (405 with at least 20 trades per 252 sessions on average on both), after 5,346 tried in earlier stages.
- **NQ** (optimizer run, Standard fills, model costs). 161 of 486 combinations (33.13%) ended with a net profit. The median Sharpe was −0.13. For the study's choice, Sharpe was 0.73 (1.76 since 2024), with $56/day, 1,594 trades and 14.2 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.34 (range-normalized 0.16, 90% bootstrap interval −0.48 to 0.87), $27/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.57 (range-normalized −0.83, 90% bootstrap interval −1.46 to −0.12), −$44/day over 1,518 days.
  - The deflated Sharpe ratio is 0.01. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,832 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 106 of 486 combinations (21.81%) ended with a net profit. The median Sharpe was −0.21. For the study's choice, Sharpe was −0.39 (0.21 since 2024), with −$15/day, 1,429 trades and −1.7 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.21 (range-normalized −0.05, 90% bootstrap interval −0.63 to 0.63), $6/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.20 (range-normalized 0.11, 90% bootstrap interval −0.47 to 0.86), $7/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,832 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.79. The median out-of-sample percentile of the settings chosen in sample was 21% across those splits.

*Repeated results.* The 9,072 sets of the second grid, which this study's sets come from, counted over both instruments and every bar period, returned 3,514 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `ATRStopMultiplierRange` (the same result in 2,504 of the 3,024 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

The first grid's study is `evidence/studies/ATS_159_s1.txt`; its choice is candidate `s1` in the table of candidates below.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The 5-minute series comes from the replica audit. The author's live interval was unpublished. Set both the base and maximum size to one, including in parity. Cross the audited 02:00–05:00 CT and cash 08:30–15:00 CT endpoints with both flatten modes. The wraparound combinations use the replica's existing window logic. Widen or tighten each playbook's five-ATR stop by two ATRs. Vary the MACD fast length (7/12/17 bars) for trend responsiveness and the Mixed range playbook's RSI allowance (6/10/14 points) for entry selectivity. The 5- and 8-minute series compare signal cadence within the short-bar budget. Hold the MACD slow length, smoothing and centerline, RSI smoothing, regime thresholds and confirmation count, range exclusion width, extreme RSI levels, predictive gate and adaptive profit-factor replacements at replica defaults so their interactions do not consume the stage-one budget. The three size multipliers cannot change size with the floor and cap both at one. Scale the existing 18-point volatility threshold to 3.6 points on ES. ATR multiples are dimensionless. Reference setup: independent-strategies/Strategy159Indep.md:43."

*The note written with the second grid: laid out before its runs, with an addendum written during its first run and before any result of the stage was read (quoted as written):*

> Second stage for Strategy 159, laid out at 2026-11-29 06:24:48 Central, before any run of it.
>
> Why. Every version of the first grid stops trading long before the end of the history, so its study compared versions on
> their first two to six years only. With one-minute fills the reference set-up (5-minute bars, window 02:00 to 05:00
> Central) makes 250 trades on NQ, the last entered on 2022-04-19, and 101 on ES, the last on 2020-01-02; the runs end on
> 2026-11-13. Candidate `s1` enters its last trade on NQ on 2021-06-04 and on ES on 2023-01-18; candidate `s1b` on
> 2021-04-27 and 2024-12-18.
>
> The cause is the class's regime switch, and the first grid held it at the reference set-up's value. The class keeps the
> results of its last closed trades in four lists and from them works out a weight for its trend playbook
> (`UpdateRegime`, lines 258 to 300 of the research class). When that weight is above `TrendThreshold` (0.6 in the reference
> set-up) and RSI is above 65 or below 35, the regime becomes Bullish or Bearish. In those two regimes the only entry
> asks for a close above the highest high of the last nine bars, or below their lowest low (lines 208 to 215). NinjaTrader's
> MAX and MIN indicators include the current bar (`@MAX.cs` and `@MIN.cs` on the test machine, lines 78 to 89), and a bar's
> close is never above its own high or below its own low, so that entry cannot trigger. The lists change only when a trade
> closes (`RecordClosedTrades`, lines 302 to 325). The entries of the Range regime ask for RSI below 20 or above 80 (lines
> 216 to 220), and with the weight above the threshold the regime has turned Bearish or Bullish by the time RSI has passed
> 35 or 65. So once the weight is above the threshold in the Range regime and in the Bullish and Bearish regimes at once,
> the class moves between those three without entering, nothing closes, and the weight does not change again. That account
> is my reading of the code; what the runs below test is its conclusion, that the switch is what stops the trading.
>
> I tested that reading with eight runs before laying out this grid (run ids `aprobe_159_*`, one-minute fills, whole
> history, 5-minute bars, one contract; they are not candidates). With `TrendThreshold` 1 the reference set-up makes 772
> trades on NQ, the last entered on 2026-11-09, and 744 on ES, the last on 2026-11-04. It loses: $8,450 on NQ and $10,700
> on ES before costs, $35,549 and $32,815 after the per-fill costs of the final comparison. At `s1`'s settings with the
> threshold at 1 the class makes 1,911 trades on NQ and loses $72,395 before costs; on ES 1,652 trades and a gain of $1,125
> before costs. At `s1b`'s settings: 1,876 trades and a loss of $990 on NQ, 1,609 trades and a gain of $13,200 on ES,
> both before costs and both losses after them ($36,800 and $21,382). At `s1b`'s settings with the threshold at 0.8 the
> class still stops on NQ (last entry 2023-01-23).
>
> What is tested. The first grid again, on NQ and on ES, on 5- and 8-minute bars, with `TrendThreshold` at 1.0:
>
> - StartTime 02:00, 08:30. EndTime 05:00, 15:00. FlattenAtWindowEnd off, on.
> - ATRStopMultiplierRange 3, 5, 7. ATRStopMultiplierTrend 3, 5, 7.
> - MACDFast 7, 12, 17. MixedRSIOffset 6, 10, 14.
>
> That is 1,296 sets per instrument. The first grid's 1,296 sets count as earlier trials in this study's deflated Sharpe
> ratio. Everything else stays at the first grid's fixed values (ES: VolatilityThreshold 3.6).
>
> Why 1.0 and no value between. The weight is the trend playbook's profit factor divided by the sum of the two playbooks'
> profit factors, and the class replaces a profit factor that is not positive by 0.1 (lines 273 to 277), so the weight is
> always below 1 and a threshold of 1 is never passed. The two regimes that cannot enter are then never reached. No trade
> the class could make is removed: all of its trades, in the first grid too, come from the Range and Mixed regimes, whose
> rules are untouched. The weight still decides which playbook gets the contract when both signal at once. A value between
> 0.6 and 1 keeps the state in which the class goes silent and only makes it rarer, as the run at 0.8 shows.
>
> Candidates, fixed now:
>
> - s2: the choice of the same selection rule on this grid.
> - s2c: the choice of the same rule among the sets that trade the cash hours and close at the window's end (StartTime
>   08:30, EndTime 15:00, FlattenAtWindowEnd on), when s2 is not one of them.
>
> Both go to the final comparison with one-minute fills beside the first grid's candidates, and the delivery rule stays what
> it was: the highest final score among the candidates the holding rule allows, if it beats the reference set-up. A period
> without a trade scores zero in that comparison (set at 06:20 Central today, before this grid was laid out), so the first
> grid's candidates score zero for 2024-26 and a version that trades through is scored on what it did there.
>
> What I expect. The probe runs lose after costs at all three sets of settings I tried, so I expect the best of this grid to
> be small after costs and the evidence for it to be weak. If no candidate of either grid has a final score above zero, the
> section will say so.
>
> Only 115 and 159 get a second stage. 115's reason is in its own note. 159's is that its first grid could not measure
> what it was built to measure.
>
> Addendum, 2026-11-29 06:37:40 Central, written while the stage's first run was still going and before any result of the stage was
> fetched or read. Bar periods of 15, 30, 60, 120 and 240 minutes are added, with the same settings and `TrendThreshold`
> at 1.0: 648 sets each, 4,536 sets per instrument in all with the 5- and 8-minute bars.
>
> Why. The author does not publish the data series 159 runs on. The post's install step still holds an unfilled
> placeholder: "set the instrument and data series to **[ CHART SPEC: e.g. NQ, 88-minute — this is the data series used in
> the chart above]**" (`content/strategy-descriptions/2026-09-16-automated-trading-strategy-159-the/index.md:135`). The
> 5-minute series of the reference set-up comes from the replication's own runs of the keyed build. The author's forward
> test on NQ shows 13 closed trades in 109 days with a median trade of $1,335 (`forwardtest/strategy/strategy-159.md:22-44`;
> simulated, before costs, saved 2026-11-17). The reference set-up on 5-minute bars made 250 trades and $5,490 before costs
> between 2019-01-02 and 2022-04-19, about 76 trades a year at $22 a trade. A longer bar period is the setting that gives
> fewer and larger trades, and the first grid had only 5 and 8 minutes. The bar period is a setting in this folder's method
> for every strategy.
>
> Candidate s2c is then chosen among the sets with the 08:30 to 15:00 window and FlattenAtWindowEnd on whose bars close at
> 15:00: bar periods of 5, 8, 15, 30, 60 and 120 minutes. The 240-minute bars are left out of that family, because none of
> them closes at 15:00 (the bars are counted from the session's start at 17:00). Everything else in the note above stands,
> including the count of earlier trials (the first grid's 1,296 sets).

*Corrections to that note.* Written on 2026-11-29 at 07:07 Central, after an independent review of this section and while the second grid's runs were going. The note above is left as it was written; these are its errors. Item 1 was rewritten and items 7 and 8 were added at 07:55 Central, after a second review.

1. "Every version of the first grid stops trading long before the end of the history" is wrong. It holds for the runs that were in the final comparison when the note was written, with one exception on ES: `s1b` and `s1h`, two candidates with one and the same trade list, trade there until 2024-12-18 and score −0.63 for 2024-26, so "the first grid's candidates score zero for 2024-26" is wrong for them as well. In the optimizer's runs of the first grid, on NQ 854 of the 1,296 sets make their last trade in 2019, 147 have a trade in 2024-26 and 85 trade within 30 days of the last day; on ES the counts are 698, 74 and 23 (`evidence/studies/ATS_159_s1_last_trade.json`). "Its study compared versions on their first two to six years only" is wrong in two ways: most sets make their last trade in 2019, the first year, and the study scores every set on the whole calendar, the days after its last trade counting as days with a result of zero. "Its first grid could not measure what it was built to measure" should read: most of its sets made their trades early in the history, so the grid says little about the later years.
2. "No trade the class could make is removed" is wrong as a statement about the trades made. At a threshold of 1 the class's signals are the same, but an earlier trade or another regime moves what follows: 72 of the reference set-up's 250 entry times on NQ are not among the entry times of its run at 1. And all trades come from the Mixed regime alone, not "from the Range and Mixed regimes": at these settings the Range regime's entry cannot trigger either ("Why it stops trading in the back-test" above).
3. The account of the regime switch leaves out the confirmation step. The regime the class proposes replaces the confirmed regime only once that one has stood for three bars, and entries use the confirmed regime, so "by the time RSI has passed 35 or 65" the regime has been proposed, not necessarily taken. The block "Why it stops trading in the back-test" gives the account with that step and with the weights each regime reads.
4. "A value between 0.6 and 1 ... only makes it rarer" claims a frequency that was not measured. What the run at 0.8 shows is that the class still stops at that value on NQ.
5. In the addendum, the forward test's figures do not establish a longer bar period. The saved page gives 13 closed trades in 109 days and a median trade of $1,335; it gives neither the bar period, nor the quantity, nor the settings. The $22 a trade set beside it is the back-test's mean; its median is $15. The longer bar periods are a choice I had reasons for and tested, not something those records show.
6. "Close at the window's end", for candidate `s2c`: the exit order is sent at the close of the bar that ends at 15:00 Central and fills in the following minute (15:01 in the one-minute-fill runs).
7. "The weight does not change again" is loose. What no longer changes is the records. The weight the class computes still depends on the regime it is in, because each regime reads other records, so the state described needs both weights above the threshold, the one the Range regime computes and the one the Bullish and Bearish regimes compute, with the class flat, outside Mixed and with no close left to file ("Why it stops trading in the back-test" above).
8. "Only 115 and 159 get a second stage" was true when it was written, at 06:24. 210A got one at 06:56 and 210B at 07:00.

- Of candidate `s2c`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `MACDFast` 17 (the largest value tested).
- Candidate `s1` scored −0.02. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.09. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored −0.09. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (the alternative) scored 0.56. It is the choice of a second grid: the first grid again with `TrendThreshold` at 1, at which the class never proposes its Bullish or Bearish regime, the way of stopping described above (the note written with that grid is quoted above, with corrections). It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 11% of its NQ trades and 10% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 13 hours), with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s2c` (delivered) scored 0.38. It is the choice of the second grid's sets that trade the cash hours, a window of 08:30 to 15:00 Central, with the window-end exit on and on a bar period that has a bar closing at 15:00 (5, 8, 15, 30, 60 or 120 minutes; not 240): a position still open at the bar that closes at 15:00 is sent a market exit there, which fills on the next one-minute bar (the note written with that grid is quoted above, with corrections).
- Walk-forward inside the cash-close sets of the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.16 (the study's final choice on the same days 1.16); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.83 (the study's final choice on the same days 1.16); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.05 (the study's final choice on the same days −0.60); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.11 (the study's final choice on the same days −0.60). The reference set-up is not a set of this grid, so it has no figure here.

**Alternative (not the class's default): candidate `s2`.** It scores higher on the final comparison than the delivered settings and is not the default because it holds trades longer than ten hours, which the reference set-up does not: that is the test of "The holding rule", and it applies although none of these trades runs into the next calendar day. Its rows in the tables above are labeled "Alternative". To run it, start from the class's defaults, which are the delivered version's values for NQ and MNQ, set the values below in the strategy's dialog and use the bar period shown. The table lists every setting in which this candidate differs from those defaults on either instrument family, so it also lists settings that go back to the reference set-up's value:

| Setting | Class default | Alternative NQ / MNQ | Alternative ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 8 (delivered, NQ and MNQ) | 120 | 120 |
| `MixedRSIOffset` | 10 | 14 | 14 |
| `StartTime` | 83000 | 20000 | 20000 |
| `FlattenAtWindowEnd` | on | off | off |
| `ATRStopMultiplierTrend` | 5 | 7 | 7 |
| `VolatilityThreshold` | 18 | 18 | 3.6 |

**How the alternative was chosen** (study `ATS_159_s2`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; the second grid, run on NQ and on ES on bars of 5, 8, 15, 30, 60, 120 and 240 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 4,536 settings combinations per instrument (3,222 with at least 20 trades per 252 sessions on average on both), after 1,296 tried in earlier stages.
- **NQ** (optimizer run, Standard fills, model costs). 979 of 4,536 combinations (21.58%) ended with a net profit. The median Sharpe was −0.24. For the study's choice, Sharpe was 0.33 (0.51 since 2024), with $16/day, 223 trades and 29.5 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.93 (range-normalized 0.99, 90% bootstrap interval 0.32 to 1.62), $73/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.02 (range-normalized 0.03, 90% bootstrap interval −0.62 to 0.72), −$1/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,832 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 1,367 of 4,536 combinations (30.14%) ended with a net profit. The median Sharpe was −0.17. For the study's choice, Sharpe was 0.27 (0.88 since 2024), with $7/day, 175 trades and 6.2 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.12 (range-normalized −0.24, 90% bootstrap interval −0.87 to 0.45), −$5/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.58 (range-normalized −0.46, 90% bootstrap interval −1.05 to 0.27), −$19/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,832 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.79. The median out-of-sample percentile of the settings chosen in sample was 31% across those splits.

- Of the alternative's settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `ATRStopMultiplierTrend` 7 (the largest value tested); `MACDFast` 17 (the largest value tested); `MixedRSIOffset` 14 (the largest value tested).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.99 (the study's final choice on the same days 0.37); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.03 (the study's final choice on the same days 0.37); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.24 (the study's final choice on the same days 0.53); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.46 (the study's final choice on the same days 0.53). The reference set-up is not a set of this grid, so it has no figure here.
- Run from 5 first days, it nets between −$5.3 and $15 a day on NQ and between −$7.9 and $8.4 a day on ES after costs over the window those runs share, 2020-01-02 to the end: the sign changes on NQ and ES, so its score on the runs of record is one draw and not a property of its settings ("How much a result depends on the day the run starts" above).

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s2 (alternative) | 0.56 | 0.48 / 0.47 | 0.19 / 1.08 |
| s2c (delivered) | 0.38 | 0.33 / 1.80 | −0.59 / −0.00 |
| s1 | −0.02 | −0.36 / 0.00 | 0.30 / 0.00 |
| s1b | −0.09 | 0.42 / 0.00 | −0.16 / −0.63 |
| s1h | −0.09 | 0.42 / 0.00 | −0.16 / −0.63 |
| reference | −0.39 | −0.58 / 0.00 | −0.96 / 0.00 |

Each candidate's settings where they differ from the reference set-up's (5-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s2`: bar period 120 minutes; `MACDFast` 17; `TrendThreshold` 1; `MixedRSIOffset` 14; `ShowOutputPanel` off; `EndTime` 150000; `FlattenAtWindowEnd` off; `ATRStopMultiplierTrend` 7; `VolatilityThreshold` 18 on NQ and 3.6 on ES.
- `s2c`: bar period 8 minutes; `MACDFast` 17; `TrendThreshold` 1; `ShowOutputPanel` off; `StartTime` 83000; `EndTime` 150000; `VolatilityThreshold` 18 on NQ and 3.6 on ES.
- `s1`: `MACDFast` 7; `ShowOutputPanel` off; `StartTime` 83000; `EndTime` 150000; `FlattenAtWindowEnd` off; `ATRStopMultiplierRange` 3; `ATRStopMultiplierTrend` 3; `VolatilityThreshold` 18 on NQ and 3.6 on ES.
- `s1b`: `MACDFast` 7; `MixedRSIOffset` 6; `ShowOutputPanel` off; `StartTime` 83000; `EndTime` 150000; `ATRStopMultiplierTrend` 7; `VolatilityThreshold` 18 on NQ and 3.6 on ES.
- `s1h`: the same settings as `s1b` (two studies chose one set, so these are two runs of one back-test).

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **ES and MES: candidate `s1`** scores 0.15 against −0.30 for the delivered settings: ES $8 a day, Sharpe 0.41 (delivered −$15, −0.39). To run it there: 5-minute bars, and set `MACDFast` = 7, `TrendThreshold` = 0.6, `FlattenAtWindowEnd` = off, `ATRStopMultiplierRange` = 3, `ATRStopMultiplierTrend` = 3, `VolatilityThreshold` = 3.6 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $52 | 0.68 | 6.6 | $175 | 8 | 0.29 | $1,896,633 | 1 | 4 | 3 |
| Delivered | NQ | half impact | $52 | 0.69 | 6.7 | $486 | 24 | 0.27 | $5,683,704 | 2 | 10 | 3 |
| Delivered | MNQ | main | $5 | 0.67 | 6.5 | $21 | 10 | 0.28 | $240,831 | 1 | 5 | 2 |
| Delivered | MNQ | half impact | $5 | 0.68 | 6.5 | $60 | 30 | 0.27 | $720,765 | 3 | 12 | 2 |
| Delivered | ES | main | −$15 | −0.39 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 11 |
| Delivered | ES | half impact | −$15 | −0.38 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 11 |
| Delivered | MES | main | −$3 | −0.75 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| Delivered | MES | half impact | −$3 | −0.75 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| Alternative (`s2`) | NQ | main | $16 | 0.33 | 14.8 | $134 | 21 | 0.13 | $3,214,735 | 2 | 8 | 0 |
| Alternative (`s2`) | NQ | half impact | $16 | 0.34 | 14.9 | $434 | 74 | 0.12 | $11,326,356 | 4 | 24 | 0 |
| Alternative (`s2`) | MNQ | main | −$1 | −0.19 | −9.6 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Alternative (`s2`) | MNQ | half impact | −$1 | −0.19 | −9.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Alternative (`s2`) | ES | main | $7 | 0.26 | 3.1 | $85 | 35 | 0.10 | $2,768,733 | 3 | 13 | 2 |
| Alternative (`s2`) | ES | half impact | $7 | 0.26 | 3.1 | $289 | 124 | 0.09 | $9,808,860 | 6 | 39 | 2 |
| Alternative (`s2`) | MES | main | −$1 | −0.32 | −4.7 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Alternative (`s2`) | MES | half impact | −$1 | −0.32 | −4.7 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |


### Strategy 210A: `Strategy210AOptimized`

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.41 against −4.17 for the reference set-up: on NQ 0.60 over the whole history and 0.91 for 2024-26 (reference set-up: −2.80 and −2.22), on ES −0.10 and 0.24 (−6.14 and −5.52). **It runs on 60-minute bars, where the reference set-up runs on one-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 60 times as much clock time; one that was changed as well covers its new number of the new bars. The delivered version is the same rule on another clock and does not take the reference set-up's trades; "What changed against the reference set-up" below lists the bar period with the other settings. **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$12,024 on ES and −$495 on MES, against $194,402 on NQ and $17,498 on MNQ. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.42 on NQ and −0.18 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.72 and −0.11 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **By the tests fixed before its grid ran, the evidence for this choice is weak.** The note written before this grid ran named three signs of weak evidence: a score above zero on NQ only, a score above zero only before 2024, and a choice at the 60-minute edge of the grid. One of them applies: its bar period, 60 minutes, is the longest the grid tested, so the search did not find where longer bars stop helping. The first does not apply by its letter, and only narrowly: on ES the score's two figures are −0.10 over the whole history and 0.24 for 2024-26.

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal: at the close of a bar, follow the sign of the eight-bar net change of the close (long when the close is above the close eight bars earlier, short when it is below; a change of zero gives no signal) when the mean absolute one-bar change of the close over those eight bars, divided by ATR(14), is between 0.55 and 1.5 inclusive. An entry needs more than the signal: the class has 40 bars behind it and no open position, the bar is not the session's last (in a back-test), it closes inside the entry hours (09:35 to 15:55 Central, both ends included), fewer qualifying attempts have been made on that calendar date than `MaxTradesPerDay` (6), and the realized result since that date began is above minus `DailyLossLimit` ($1,000). An attempt that passes those tests uses one of the date's slots even when the class's back-test rule then blocks it: on the bar after the signal bar of a flow exit, an entry is blocked when that bar opened on the safe side of the closed trade's stop and traded beyond its target, and a retry on the following bar is blocked when it opens beyond that target. The order is a market order for one contract with a stop `StopAtrMult` (1) times ATR away, not less than `MinimumStopPoints` (1 point), and a target `TargetAtrMult` (4) times ATR away, both rounded to ticks and at least one tick. A trade ends at its stop, at its target, at the session's close, or by the flow exit: while a position is open, a bar whose eight-bar change is against it sends a market exit, before the hours and the activity are looked at. Neither daily limit closes an open position.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (11,697 trades; NQ, 1-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy210AIndep_NQ` and `par2_Strategy210AOptimized_NQ`).

*Size:* Every entry order is for 1 contract, written as a number in the code; the class has no size setting, and a larger order needs a change to the source.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 1 | 60 | 60 |
| `AtrPeriod` | 14 | 8 | 8 |
| `MinimumStopPoints` | 1 | 1 | 0.2 |
| `StopAtrMult` | 1 | 1.5 | 1.5 |
| `TargetAtrMult` | 4 | 6 | 6 |
| `DailyLossLimit` | 1000 | 50000000 | 50000000 |
| `MaxTradesPerDay` | 6 | 4 | 4 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 11,571 | −0.5 | 3.9 | −4.4 | −$124 | $925 | −2.14 | −1.80 | −$138 | $272,017 | −2.91 / −5.15 | −5.14 |
| Reference set-up | MNQ | 11,517 | −0.4 | 6.4 | −6.8 | −$20 | $97 | −3.32 | −2.64 | −$21 | $41,129 | −4.09 / −7.16 | −6.03 |
| Reference set-up | ES | 12,002 | −0.3 | 1.8 | −2.2 | −$159 | $483 | −5.22 | −4.88 | −$176 | $325,225 | −6.07 / −9.67 | −7.58 |
| Reference set-up | MES | 7,503 | −0.4 | 2.9 | −3.3 | −$24 | $53 | −7.24 | −7.32 | −$26 | $30,831 | −8.05 / −13.14 | −9.84 |
| **Delivered** | NQ | 1,867 | 25.9 | 5.1 | 20.8 | $96 | $2,046 | 0.74 | 0.95 | $161 | $50,865 | 0.71 / 0.59 | 0.53 |
| **Delivered** | MNQ | 1,754 | 27.3 | 7.4 | 20.0 | $9 | $205 | 0.69 | 0.82 | $14 | $5,015 | 0.66 / 0.46 | 0.49 |
| **Delivered** | ES | 1,903 | 1.6 | 2.1 | −0.5 | −$6 | $1,151 | −0.08 | 0.41 | $38 | $52,804 | −0.12 / −0.35 | −0.25 |
| **Delivered** | MES | 1,209 | 2.9 | 3.2 | −0.3 | −$0.4 | $135 | −0.05 | 0.33 | $3 | $4,265 | −0.08 / −0.43 | −0.25 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$19,807 (−4.1) | −$39,661 (−3.6) | −$30,229 (−2.4) | −$23,619 (−1.6) | −$37,196 (−3.4) | −$30,399 (−2.1) | −$46,009 (−2.2) | −$26,323 (−1.3) |
| Reference set-up | MNQ | −$2,655 (−8.7) | −$5,275 (−4.6) | −$5,000 (−3.8) | −$5,026 (−3.1) | −$6,119 (−5.6) | −$3,902 (−2.6) | −$6,290 (−3.0) | −$5,170 (−2.5) |
| Reference set-up | ES | −$35,631 (−9.3) | −$45,766 (−6.5) | −$33,729 (−5.0) | −$40,758 (−4.3) | −$36,558 (−5.9) | −$47,699 (−6.8) | −$42,668 (−4.2) | −$40,130 (−4.3) |
| Reference set-up | MES |  |  | −$67 (−4.8) | −$6,150 (−6.7) | −$5,258 (−8.6) | −$6,270 (−8.9) | −$6,991 (−7.1) | −$6,097 (−6.6) |
| **Delivered** | NQ | −$11,404 (−1.1) | $34,031 (1.3) | $29,799 (1.4) | $43,864 (1.2) | −$21,755 (−0.9) | $31,682 (1.1) | $62,712 (1.1) | $25,472 (0.6) |
| **Delivered** | MNQ | −$34 (−0.1) | $2,135 (0.9) | $2,222 (1.0) | $4,921 (1.3) | −$1,895 (−0.8) | $2,914 (1.0) | $5,359 (1.0) | $1,876 (0.5) |
| **Delivered** | ES | −$1,733 (−0.2) | −$17,135 (−1.1) | −$5,182 (−0.5) | −$6,423 (−0.3) | −$10,139 (−0.8) | $88 (0.0) | $19,153 (0.6) | $9,347 (0.5) |
| **Delivered** | MES |  |  | $0 (n/a) | −$1,416 (−0.6) | −$1,398 (−1.2) | −$254 (−0.2) | $1,292 (0.4) | $1,281 (0.7) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 11,697 | 3 | 12 | 0 | $0 / −$27,390 | 2022: $6,255 / −$27,390 |
| Reference set-up | ES | 12,128 | 3 | 12 | 0 | $0 / −$48,188 | 2021: $600 / −$48,188 |
| **Delivered** | NQ | 1,886 | 152 | 359 | 0 | $0 / $237,390 | 2025: $68,730 / $237,390 |
| **Delivered** | ES | 1,921 | 120 | 359 | 0 | $0 / $34,175 | 2025: $25,650 / $34,175 |

**How the settings were chosen** (study `ATS_210A_s2`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; the second grid, run on NQ and on ES on bars of 5, 10, 15, 30 and 60 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 1,620 settings combinations per instrument (1,620 with at least 20 trades per 252 sessions on average on both), after 338 tried in earlier stages.
- **NQ** (optimizer run, Standard fills, model costs). 581 of 1,620 combinations (35.86%) ended with a net profit. The median Sharpe was −0.25. For the study's choice, Sharpe was 0.72 (0.94 since 2024), with $92/day, 1,886 trades and 19.9 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.25 (range-normalized 0.39, 90% bootstrap interval −0.25 to 1.01), $37/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.28 (range-normalized 0.42, 90% bootstrap interval −0.18 to 1.03), $42/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 1,958 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 0 of 1,620 combinations (0.00%) ended with a net profit. The median Sharpe was −1.16. For the study's choice, Sharpe was −0.11 (0.41 since 2024), with −$8/day, 1,921 trades and −0.7 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.37 (range-normalized −0.41, 90% bootstrap interval −1.02 to 0.21), −$29/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.13 (range-normalized −0.18, 90% bootstrap interval −0.81 to 0.46), −$11/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 1,958 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.00. The median out-of-sample percentile of the settings chosen in sample was 78% across those splits.

The first grid's study is `evidence/studies/ATS_210A_s1.txt`; its choice is candidate `s1` in the table of candidates below.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "Use the one-minute reference series. Pair 02:00 and 09:35 CT starts with 15:55 and 22:00 ends to include the reference session and measure the effect of extending it in either direction. Test half, original and one-and-a-half times each reference ATR bracket and two, four or six qualifying attempts per day. The $50M limit neutralizes the dollar gate. Vary ATR over 8/14/20 bars because it normalizes the entry test and sets both bracket distances. Keep the NQ point floor at 1.0 and scale it to 0.2 on ES, approximately one fifth. Both instruments retain the one-tick minimum on each rounded bracket. Entries submit one contract. Reference setup: content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md:168."

*The note written with the second grid, before its runs (quoted as written):*

> Second stage for Strategy 210A, laid out at 2026-11-29 06:56:28 Central, before any run of it.
>
> Why. No set of the first grid pays after costs. The first grid ran the class on one-minute bars, the author's data
> series, with 324 sets per instrument (stop 0.5, 1 or 1.5 times ATR; target 2, 4 or 6 times ATR; 2, 4 or 6 entries a day;
> start 02:00 or 09:35 Central; end 15:55 or 22:00; ATR period 8, 14 or 20). Its study finds a positive net result after
> costs in 0% of the sets on NQ and in 0% on ES (`evidence/studies/ATS_210A_s1.txt` in the delivered folder). In the final comparison the two candidates
> it produced score -1.46 (`s1b`) and -1.48 (`s1`) against -4.17 for the reference set-up. With one-minute fills `s1` makes
> 4,056 trades on NQ for $33,715 before costs, about $8 a trade, and 4,060 on ES for $7,875, about $2 a trade. A round
> trip costs more than that on either instrument: in those runs the cost model charges 3.5 ticks, about $17.50, a round
> trip on NQ and 1.8 ticks, about $22, on ES. The rule finds a direction; on one-minute bars the move it catches is
> smaller than the cost of trading it.
>
> The lever left that does not touch the form of the entry rule is the bar period: the rule (follow the sign of the
> eight-bar net change of the close when the mean absolute one-bar change divided by ATR lies between 0.55 and 1.5), the
> stop and the target are all stated in bars and in multiples of ATR, so on a longer bar period the same rule trades a
> larger move against the same cost.
>
> What I looked at before laying this out. A rough replay of the rule off the test machine (`tools/sim210.py` in the delivered folder: the local
> one-minute bars, market orders filled at the next one-minute open, stop before target inside one minute, the class's
> rule that a target can block an entry left out, a flat cost of $15 a round trip on NQ and $18.75 on ES in place of the
> cost model). On one-minute bars at `s1`'s settings it makes 4,056 trades and $33,680 before costs on NQ, where the test
> machine's run makes 4,056 and $33,715; on ES 4,060 trades and $10,113 where the run makes 4,060 and $7,875. At the same
> settings on other bar periods (trades, profit per trade before costs, Sharpe ratio of the daily result after the flat
> cost, whole history and since 2024):
>
> | Bars | NQ trades | NQ $/trade | NQ Sharpe | NQ since 2024 | ES trades | ES $/trade | ES Sharpe | ES since 2024 |
> |---|---:|---:|---:|---:|---:|---:|---:|---:|
> | 1 min | 4,056 | 8.30 | -0.31 | -0.29 | 4,060 | 2.49 | -1.46 | -1.39 |
> | 2 min | 4,052 | -9.03 | -0.89 | -1.08 | 4,057 | 2.72 | -1.00 | -1.26 |
> | 3 min | 4,024 | 9.77 | -0.16 | -0.66 | 4,043 | 11.83 | -0.36 | -0.43 |
> | 5 min | 3,925 | 15.24 | 0.01 | 0.00 | 3,959 | 6.25 | -0.55 | -0.25 |
> | 10 min | 3,684 | 38.55 | 0.38 | 0.69 | 3,709 | 10.22 | -0.26 | 0.22 |
> | 15 min | 3,429 | 31.82 | 0.23 | 0.18 | 3,482 | 10.26 | -0.22 | -0.49 |
> | 30 min | 2,919 | 35.22 | 0.21 | -0.40 | 2,914 | 15.70 | -0.06 | -0.40 |
> | 60 min | 2,152 | 86.88 | 0.56 | 0.62 | 2,127 | 6.71 | -0.16 | -0.02 |
>
> These fourteen replays on bar periods other than one minute are looks at the data and count as earlier trials below.
> They are not results: the figures that count are the test machine's.
>
> What is tested. The first grid again, unchanged, on NQ and on ES, on bars of 5, 10, 15, 30 and 60 minutes:
>
> - StopAtrMult 0.5, 1, 1.5. TargetAtrMult 2, 4, 6. MaxTradesPerDay 2, 4, 6.
> - StartTime 02:00, 09:35. EndTime 15:55, 22:00. AtrPeriod 8, 14, 20.
>
> That is 324 sets on each of five bar periods, 1,620 sets per instrument. Everything else stays at the first grid's fixed
> values (DailyLossLimit out of reach, as in the first grid). Bar periods of 2 and 3 minutes are left out: the replay
> shows them no better than one minute, and they take the most machine time. Earlier trials counted in this study's
> deflated Sharpe ratio: the first grid's 324 sets and the fourteen replays, 338.
>
> What the bar period does to the class. The class closes its position 30 seconds before the session ends at any bar
> period (`IsExitOnSessionCloseStrategy`), so no version carries a position over the daily break. The window's clock
> times are compared with the time a bar closes, so on 60-minute bars a start of 09:35 admits the first entry at the bar
> that closes at 10:00. The count of entries a day and the eight-bar window are in bars: on 60-minute bars the window
> looks back eight hours, which reaches into the previous session. This is the same rule on a slower clock, not the
> author's one-minute strategy; the README says so where it reports the result.
>
> Candidates, fixed now. `s2`: the choice of the selection rule over the whole second grid. `s2c`: the rule's choice
> among the sets that enter only in the reference set-up's session, StartTime 09:35 and EndTime 15:55, when `s2` is not
> one of them. Both go to the final comparison against `s1`, `s1b` and the reference set-up under the same rule as
> before: the highest final score is delivered if it beats the reference set-up.
>
> What would count against it. A choice that scores above zero on NQ only, or only before 2024, or that sits at the 60-minute
> edge of the grid, is weak evidence and the README will say which of these applies.

*Corrections to that note.* Written on 2026-11-29 at 07:55 Central, after an independent review of this section, while the second grid's first run was going and before any result of it had been read. The note above is left as it was written; these are its errors.

1. "The rule ..., the stop and the target are all stated in bars and in multiples of ATR, so on a longer bar period the same rule trades a larger move against the same cost" says more than the code and the figures support. In bars or in ATR are the eight-bar change, the activity band and the two bracket multiples. Not moved by the bar period: the floor under the stop, in points (1 on NQ and 0.2 on ES in the grid), and the one-tick floors of both brackets; the entry hours and the session's close, which are clock times; the cap on attempts, counted per calendar date; the loss limit, in dollars (out of reach in both grids). "A larger move against the same cost" was my expectation and not a finding: the cost model's charge depends on the minute of each fill and on how the trade ends, and in the replay's own table the profit per trade does not rise steadily with the bar period (on ES it is $15.70 at 30 minutes and $6.71 at 60). "The same rule on a slower clock" holds for the signal's arithmetic; with the items above it is the same code on a slower series.
2. The dollars a trade in the first paragraph are taken over two sets of trades: "$8" and "$2" are averages over all of `s1`'s trades, and the costs are charged on the trades the model can price. On the priced trades alone a trade makes $8.46 on NQ and $2.04 on ES before costs and is charged $17.56 and $22.01; over all trades the averages before costs are $8.31 and $1.94.
3. The replay was not run "at `s1`'s settings" on ES, and it is rougher than the list in the note says. `tools/sim210.py` keeps the floor under the stop at 1 point on both instruments, where `s1` has 0.2 on ES. It fills a target when the price touches it, where the class's back-tests need the price to trade through it; it rounds a half tick to the even tick, where the class rounds away from zero; and it takes the flow exit first when that falls in the same minute as a stop or target. Its Sharpe ratios are over 2,053 weekdays, where the final comparison has 2,035 session days. The table's cells are what the archived script prints. With the ES floor at 0.2 and targets filled only when traded through, the script's one-minute run gives the test machine's trade list exactly: all 4,056 trades on NQ and all 4,060 on ES, with the same entry and exit minutes and the same profit (the reviewer found this and I repeated it on 2026-11-29). The table above was not made that way and was not redone: the second grid's runs on the test machine are the figures that count.
4. "Bar periods of 2 and 3 minutes are left out: the replay shows them no better than one minute" is wrong by the note's own table. On ES both score higher than one minute (−1.00 and −0.36 against −1.46 over the whole history, −1.26 and −0.43 against −1.39 since 2024). On NQ three minutes scores higher over the whole history (−0.16 against −0.31) and lower since 2024, and two minutes scores lower on both. What holds is that all four whole-history figures at 2 and 3 minutes are negative after the flat cost. Leaving them out was my choice, for that and for their machine time; the table does not decide it.
5. "The class closes its position 30 seconds before the session ends at any bar period" describes real time. In a back-test NinjaTrader exits at the close of the session's last bar and the 30 seconds have no effect ("Carrying capacity" quotes the help guide); in the reference set-up's run on MNQ, for one, a trade ends with "Exit on session close" at 12:00:00 on 2026-06-19, a shortened session. The conclusion stands for the back-tests: no version carries a position over the daily break.
6. "The count of entries a day and the eight-bar window are in bars" is wrong for the count. The class counts qualifying attempts per calendar date of the bar's time, whatever the bar period, and an attempt its back-test rule then blocks still uses a slot. Only the eight-bar window is in bars. "Reaches into the previous session" is wrong as well: the session begins at 17:00 Central the evening before, so the eight hours before a 10:00 close lie in the same session.
7. "These fourteen replays" counts the bar periods other than one minute, seven on each instrument. The script made sixteen runs: it also ran one minute on each instrument, which is the check against the test machine quoted above.
8. For `s2c`, "the sets that enter only in the reference set-up's session" should read: the sets whose entry window is the reference set-up's. The class tests the window on the time the signal bar closes, and the order fills on the next bar; in the one-minute runs the first fills of a day are at 09:36.

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `AtrPeriod` 8 (the smallest value tested); `StopAtrMult` 1.5 (the largest value tested); `TargetAtrMult` 6 (the largest value tested); `BarMinutes` 60 (the largest value tested).
- Candidate `s1` scored −1.48. It is the study's choice over the whole grid.
- Candidate `s1b` scored −1.46. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2` (delivered) scored 0.41. It is the choice of a second grid: the first grid again, unchanged, on bars of 5, 10, 15, 30 and 60 minutes, laid out after no set of the first grid, on the author's one-minute bars, paid after costs (the note written before its runs is quoted above, with corrections).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.39 (the study's final choice on the same days 0.72); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.42 (the study's final choice on the same days 0.72); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.41 (the study's final choice on the same days −0.11); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.18 (the study's final choice on the same days −0.11). The reference set-up is not a set of this grid, so it has no figure here.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s2 (delivered) | 0.41 | 0.60 / 0.91 | −0.10 / 0.24 |
| s1b | −1.46 | −0.90 / −0.72 | −2.40 / −1.83 |
| s1 | −1.48 | −0.70 / −0.78 | −2.37 / −2.08 |
| reference | −4.17 | −2.80 / −2.22 | −6.14 / −5.52 |

Each candidate's settings where they differ from the reference set-up's (1-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s2`: bar period 60 minutes; `AtrPeriod` 8; `MinimumStopPoints` 1 on NQ and 0.2 on ES; `StopAtrMult` 1.5; `TargetAtrMult` 6; `DailyLossLimit` 50000000; `MaxTradesPerDay` 4.
- `s1b`: `AtrPeriod` 8; `MinimumStopPoints` 1 on NQ and 0.2 on ES; `StopAtrMult` 1.5; `DailyLossLimit` 50000000; `MaxTradesPerDay` 2.
- `s1`: `MinimumStopPoints` 1 on NQ and 0.2 on ES; `StopAtrMult` 1.5; `TargetAtrMult` 6; `DailyLossLimit` 50000000; `MaxTradesPerDay` 2.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $96 | 0.74 | 10.4 | $605 | 16 | 0.29 | $6,576,906 | 2 | 7 | 0 |
| Delivered | NQ | half impact | $96 | 0.74 | 10.4 | $1,817 | 53 | 0.27 | $21,765,373 | 3 | 18 | 0 |
| Delivered | MNQ | main | $9 | 0.69 | 10.0 | $55 | 15 | 0.28 | $618,063 | 2 | 6 | 0 |
| Delivered | MNQ | half impact | $9 | 0.69 | 10.0 | $164 | 50 | 0.25 | $2,055,841 | 3 | 17 | 0 |
| Delivered | ES | main | −$6 | −0.08 | −0.3 | $0 | 0 | n/a | n/a | 0 | 0 | 3 |
| Delivered | ES | half impact | −$6 | −0.08 | −0.3 | $0 | 0 | n/a | n/a | 0 | 0 | 3 |
| Delivered | MES | main | −$0.4 | −0.05 | −0.2 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | MES | half impact | −$0.4 | −0.05 | −0.2 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |


### Strategy 5 Enhanced: `Strategy5EnhancedOptimized`

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.39 against −0.48 for the reference set-up: on NQ −0.32 over the whole history and 0.41 for 2024-26 (reference set-up: −0.44 and −0.91), on ES 0.50 and 0.97 (−0.21 and −0.38). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$18,947 on NQ and −$2,026 on MNQ, against $55,023 on ES and $3,666 on MES. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.53 on NQ and −0.09 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.21 and 0.84 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of a bar: long when the MACD line (12, 26, 9, on closes) has crossed above its average on this bar or the one before (`CrossoverBars` 2) and the double stochastic (`DSPeriod` 10) of RSS (10, 40, 5, on closes) reads `DSUpperThreshold` (90) or more on this bar; short when the line has crossed below its average in that window and the reading is `DSLowerThreshold` (10) or less. The cross may be one bar old; the stochastic reading is always this bar's. An entry needs more than the signal: 50 bars behind it, a bar that closes inside the entry hours (`UseSessionFilter` on: from `SessionStartTime`, 07:30 Central, included, to `SessionEndTime`, 14:00, not included), and no position already on that side. The order is a market order for one contract sent at that close; against a position on the other side it reverses it. In the reference set-up a trade ends by such a reversal, by the MACD exit (`UseMACDExit` on: the line crossing its average against the position on the bar that just closed, `ExitCrossoverBars` 1, looked at on every bar that sends no entry, also outside the entry hours) or at the session's close. The stop, the target, the trailing stop, the cap on entries a day, the daily profit and loss limits, the week filter and the drawdown limit are all switched off there; the grid switches the first four on and off.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (747 trades; NQ, 33-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy5EnhancedIndep_NQ` and `par2c_Strategy5EnhancedOptimized_NQ`).

*Size:* Entries are sent with NinjaTrader's own `DefaultQuantity` property of the strategy, which the class sets to 1; the class has no size setting of its own.

*Needs:* `DoubleStochasticsinput.cs` compiled in the platform ("Installing and running").

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 33 | 22 | 22 |
| `SessionStartTime` | 73000 | 23000 | 23000 |
| `SessionEndTime` | 140000 | 100000 | 100000 |
| `UseStopLoss` | off | on | on |
| `StopLossTicks` | 40 | 160 | 32 |
| `TakeProfitTicks` | 80 | 320 | 64 |
| `TrailActivationTicks` | 30 | 30 | 6 |
| `TrailStepTicks` | 10 | 10 | 2 |
| `UseMaxDailyTrades` | off | on | on |
| `MaxDailyTrades` | 10 | 1 | 1 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 736 | −22.6 | 4.6 | −27.2 | −$49 | $1,428 | −0.55 | −0.89 | −$92 | $138,330 | −0.55 / −0.58 | −0.63 |
| Reference set-up | MNQ | 707 | −18.8 | 6.9 | −25.7 | −$5 | $145 | −0.51 | −0.83 | −$9 | $13,525 | −0.51 / −0.59 | −0.59 |
| Reference set-up | ES | 736 | 0.9 | 2.0 | −1.1 | −$5 | $829 | −0.09 | −0.33 | −$16 | $31,154 | −0.09 / −0.18 | −0.14 |
| Reference set-up | MES | 460 | 2.7 | 3.1 | −0.5 | −$0.2 | $86 | −0.04 | −0.66 | −$3 | $3,832 | −0.04 / −0.20 | −0.11 |
| **Delivered** | NQ | 1,118 | 3.8 | 7.2 | −3.4 | −$9 | $1,374 | −0.11 | 0.33 | $37 | $65,864 | −0.19 / −0.43 | −0.44 |
| **Delivered** | MNQ | 1,077 | 5.7 | 9.4 | −3.8 | −$1 | $141 | −0.12 | 0.28 | $3 | $7,193 | −0.21 / −0.53 | −0.42 |
| **Delivered** | ES | 1,172 | 6.2 | 2.5 | 3.8 | $27 | $803 | 0.53 | 0.93 | $61 | $16,853 | 0.46 / 0.15 | 0.28 |
| **Delivered** | MES | 718 | 7.8 | 3.8 | 4.1 | $3 | $91 | 0.50 | 0.65 | $4 | $2,121 | 0.42 / −0.01 | 0.22 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$11,245 (−2.0) | −$5,510 (−0.2) | $15,610 (0.8) | −$29,605 (−0.9) | −$800 (−0.0) | −$26,435 (−1.5) | −$29,580 (−1.0) | −$12,595 (−0.4) |
| Reference set-up | MNQ | −$57 (−0.2) | −$1,072 (−0.5) | $1,465 (0.7) | −$2,747 (−0.9) | −$266 (−0.2) | −$2,641 (−1.5) | −$2,903 (−1.0) | −$868 (−0.3) |
| Reference set-up | ES | −$7,893 (−1.9) | −$2,224 (−0.1) | −$7,847 (−0.7) | $20,651 (1.0) | −$435 (−0.0) | −$15,506 (−1.7) | −$4,450 (−0.3) | $7,751 (0.7) |
| Reference set-up | MES |  |  | $86 (3.4) | $2,270 (1.1) | −$138 (−0.2) | −$1,683 (−1.9) | −$561 (−0.4) | −$239 (−0.2) |
| **Delivered** | NQ | $1,609 (0.2) | −$4,912 (−0.2) | $546 (0.0) | −$12,340 (−0.6) | −$31,214 (−2.5) | −$2,906 (−0.2) | $18,699 (0.7) | $11,570 (0.3) |
| **Delivered** | MNQ | $1,014 (1.3) | −$393 (−0.2) | −$404 (−0.2) | −$1,556 (−0.7) | −$3,063 (−2.4) | −$286 (−0.1) | $1,216 (0.5) | $1,446 (0.4) |
| **Delivered** | ES | $1,678 (0.3) | −$12,494 (−1.5) | $3,555 (0.4) | $10,770 (0.7) | $6,527 (0.7) | $10,719 (1.1) | $8,839 (0.7) | $25,429 (1.2) |
| **Delivered** | MES |  |  | −$72 (−4.7) | $287 (0.2) | $407 (0.4) | $852 (0.8) | $65 (0.1) | $2,127 (1.0) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 747 | 198 | 422 | 0 | $0 / −$84,250 | 2021: $17,940 / −$84,250 |
| Reference set-up | ES | 742 | 198 | 422 | 0 | $0 / $8,825 | 2022: $23,188 / $8,825 |
| **Delivered** | NQ | 1,127 | 125 | 418 | 23 | $111,355 / $21,465 | 2025: $23,860 / $21,465 |
| **Delivered** | ES | 1,180 | 130 | 440 | 34 | $86,738 / $90,325 | 2026: $29,588 / $90,325 |

**How the settings were chosen** (study `ATS_5Enh_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 22, 33 and 44 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 5,184 settings combinations per instrument (4,848 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 576 of 5,184 combinations (11.11%) ended with a net profit. The median Sharpe was −0.42. For the study's choice, Sharpe was −0.13 (0.38 since 2024), with −$11/day, 1,127 trades and −4.1 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.90 (range-normalized −0.90, 90% bootstrap interval −1.72 to −0.28), −$58/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.34 (range-normalized −0.53, 90% bootstrap interval −1.40 to 0.15), −$21/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,184 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 994 of 5,184 combinations (19.17%) ended with a net profit. The median Sharpe was −0.40. For the study's choice, Sharpe was 0.53 (0.94 since 2024), with $27/day, 1,180 trades and 3.7 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.26 (range-normalized 0.10, 90% bootstrap interval −0.61 to 0.68), $13/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.04 (range-normalized −0.09, 90% bootstrap interval −1.03 to 0.45), −$2/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,184 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.40. The median out-of-sample percentile of the settings chosen in sample was 58% across those splits.

*Repeated results.* The 10,368 sets of this grid, counted over both instruments and every bar period, returned 5,757 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `TakeProfitTicks` (the same result in 2,592 of the 5,184 groups of sets that differ only in it) and `StopLossTicks` (the same result in 2,592 of the 5,184 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The 33-minute reference uses the June 07:30–14:00 Central session and no brackets (content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:86,252). Starts five hours apart and ends four hours apart include that window and earlier, later or cross-midnight variants. Entries use one contract. Compare no daily cap with a single entry, both brackets individually on/off at narrow and wide distances, and trailing on/off. ES brackets and trailing distances are one fifth of NQ, with a one-tick minimum admissible trail gap on both instruments. Currency and drawdown gates stay off. The MACD exit tests the last one to three bars, including the original single-bar cross. The equal-spaced 22-, 33- and 44-minute charts compare faster and slower decisions. Reference setup: content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:86."

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `SessionEndTime` 100000 (the smallest value tested); `SessionStartTime` 23000 (the smallest value tested); `BarMinutes` 22 (the smallest value tested).
- Candidate `s1` scored 0.38. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.39. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1c` scored 0.18. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.90 (the study's final choice on the same days −0.21, the reference set-up −0.31); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.53 (the study's final choice on the same days −0.21, the reference set-up −0.31); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.10 (the study's final choice on the same days 0.84, the reference set-up −0.04); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.09 (the study's final choice on the same days 0.84, the reference set-up −0.04). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1b (delivered) | 0.39 | −0.32 / 0.41 | 0.50 / 0.97 |
| s1 | 0.38 | −0.33 / 0.44 | 0.47 / 0.93 |
| s1c | 0.18 | −0.21 / 0.48 | −0.23 / 0.68 |
| reference | −0.48 | −0.44 / −0.91 | −0.21 / −0.38 |

Each candidate's settings where they differ from the reference set-up's (33-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1b`: bar period 22 minutes; `SessionStartTime` 23000; `SessionEndTime` 100000; `UseStopLoss` on; `StopLossTicks` 160 on NQ and 32 on ES; `TakeProfitTicks` 320 on NQ and 64 on ES; `TrailActivationTicks` 30 on NQ and 6 on ES; `TrailStepTicks` 10 on NQ and 2 on ES; `UseMaxDailyTrades` on; `MaxDailyTrades` 1.
- `s1`: bar period 22 minutes; `SessionStartTime` 23000; `SessionEndTime` 100000; `UseStopLoss` on; `StopLossTicks` 160 on NQ and 32 on ES; `TakeProfitTicks` 80 on NQ and 16 on ES; `TrailActivationTicks` 30 on NQ and 6 on ES; `TrailStepTicks` 10 on NQ and 2 on ES; `UseMaxDailyTrades` on; `MaxDailyTrades` 1; `ExitCrossoverBars` 2.
- `s1c`: bar period 22 minutes; `SessionEndTime` 100000; `UseStopLoss` on; `StopLossTicks` 40 on NQ and 8 on ES; `TakeProfitTicks` 80 on NQ and 16 on ES; `TrailActivationTicks` 30 on NQ and 6 on ES; `TrailStepTicks` 10 on NQ and 2 on ES; `UseMaxDailyTrades` on; `MaxDailyTrades` 1.

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **NQ and MNQ: candidate `s1c`** scores 0.15 against 0.05 for the delivered settings: NQ $2 a day, Sharpe 0.04 (delivered −$9, −0.11); MNQ $0.2 a day, Sharpe 0.05 (delivered −$1, −0.12). To run it there: 22-minute bars, and set `SessionStartTime` = 73000, `StopLossTicks` = 40, `TakeProfitTicks` = 80 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | −$9 | −0.11 | −1.7 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | NQ | half impact | −$9 | −0.11 | −1.7 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MNQ | main | −$1 | −0.12 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MNQ | half impact | −$1 | −0.12 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | ES | main | $27 | 0.53 | 1.9 | $177 | 16 | 0.22 | $2,570,906 | 2 | 7 | 1 |
| Delivered | ES | half impact | $27 | 0.53 | 1.9 | $549 | 55 | 0.20 | $8,838,269 | 4 | 19 | 1 |
| Delivered | MES | main | $3 | 0.50 | 2.0 | $12 | 10 | 0.21 | $181,433 | 1 | 4 | 0 |
| Delivered | MES | half impact | $3 | 0.50 | 2.0 | $34 | 31 | 0.19 | $562,463 | 3 | 11 | 0 |


### Strategy 210B: `Strategy210BOptimized`

**Delivered: optimized settings (candidate `s2`).** On the final comparison it scores 0.57 against −3.30 for the reference set-up: on NQ 0.74 over the whole history and 0.97 for 2024-26 (reference set-up: −2.09 and −1.72), on ES 0.01 and 0.57 (−5.11 and −4.30). **It runs on 60-minute bars, where the reference set-up runs on one-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 60 times as much clock time; one that was changed as well covers its new number of the new bars. The delivered version is the same rule on another clock and does not take the reference set-up's trades; "What changed against the reference set-up" below lists the bar period with the other settings. **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$5,490 on ES and −$1,313 on MES, against $228,802 on NQ and $19,816 on MNQ. In the walk-forward check of its study (the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.39 on NQ and 0.01 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.04 and 0.38 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **By the tests fixed before its grid ran, the evidence for this choice is weak.** The note written before this grid ran named three signs of weak evidence: a score above zero on NQ only, a score above zero only before 2024, and a choice at the 60-minute edge of the grid. One of them applies: its bar period, 60 minutes, is the longest the grid tested, so the search did not find where longer bars stop helping.

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The rule is 210A's, with wider brackets. The signal: at the close of a bar, follow the sign of the eight-bar net change of the close (long when the close is above the close eight bars earlier, short when it is below; a change of zero gives no signal) when the mean absolute one-bar change of the close over those eight bars, divided by ATR(14), is between 0.55 and 1.5 inclusive. An entry needs more than the signal: the class has 40 bars behind it and no open position (`MaxPyramidContracts` is 1), the bar is not the session's last (in a back-test), it closes inside the entry hours (09:35 to 15:55 Central, both ends included), fewer qualifying attempts have been made on that calendar date than `MaxTradesPerDay` (6), and the realized result since that date began is above minus `DailyLossLimit` ($1,000). An attempt that passes those tests uses one of the date's slots even when the class's back-test rule then blocks it: on the bar after the signal bar of a flow exit, an entry is blocked when that bar opened on the safe side of the closed trade's stop and traded beyond its target, and a retry on the following bar is blocked when it opens beyond that target. The order is a market order for one contract with a stop `StopAtrMult` (1.5) times ATR away, not less than `MinimumStopPoints` (1 point), and a target `TargetAtrMult` (6) times ATR away, both rounded to ticks and at least one tick. A trade ends at its stop, at its target, at the session's close, or by the flow exit: while a position is open, a bar whose eight-bar change is against it sends a market exit, before the hours and the activity are looked at. Neither daily limit closes an open position. The class has three settings that 210A's has not, and both grids leave them as the reference set-up has them: `MaxPyramidContracts` (1; above one, further signals on the side held would add to the position), `ReverseSignals` (off; on, the class trades against the sign of the change) and `CalendarCells` (empty; a list of weekday-and-hour cells outside which no entry is made).

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (11,555 trades; NQ, 1-minute bars, 01/02/2019 to 11/13/2026; runs `par2c_Strategy210BIndep_NQ` and `par2_Strategy210BOptimized_NQ`).

*Size:* Every entry order is for 1 contract, written as a number in the code; the class has no size setting, and a larger order needs a change to the source. `MaxPyramidContracts` (default 1) caps the whole position that such one-contract orders build.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 1 | 60 | 60 |
| `AtrPeriod` | 14 | 20 | 20 |
| `MinimumStopPoints` | 1 | 1 | 0.2 |
| `StopAtrMult` | 1.5 | 2.25 | 2.25 |
| `TargetAtrMult` | 6 | 9 | 9 |
| `DailyLossLimit` | 1000 | 50000000 | 50000000 |
| `StartTime` | 93500 | 20000 | 20000 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 11,429 | −0.1 | 3.5 | −3.6 | −$101 | $1,006 | −1.60 | −1.35 | −$112 | $225,650 | −1.94 / −3.27 | −3.92 |
| Reference set-up | MNQ | 11,508 | −0.3 | 6.0 | −6.3 | −$19 | $106 | −2.77 | −2.34 | −$20 | $37,445 | −3.12 / −5.32 | −4.86 |
| Reference set-up | ES | 11,972 | −0.2 | 1.8 | −1.9 | −$143 | $535 | −4.24 | −3.70 | −$154 | $293,253 | −4.64 / −7.32 | −6.06 |
| Reference set-up | MES | 7,502 | −0.4 | 2.8 | −3.2 | −$23 | $60 | −6.20 | −5.76 | −$24 | $29,973 | −6.57 / −10.63 | −8.31 |
| **Delivered** | NQ | 2,502 | 23.6 | 5.3 | 18.3 | $112 | $2,634 | 0.68 | 0.93 | $199 | $59,150 | 0.65 / 0.51 | 0.43 |
| **Delivered** | MNQ | 2,375 | 24.3 | 7.6 | 16.7 | $10 | $267 | 0.61 | 0.78 | $17 | $6,335 | 0.57 / 0.36 | 0.37 |
| **Delivered** | ES | 2,492 | 1.9 | 2.1 | −0.2 | −$3 | $1,498 | −0.03 | 0.73 | $82 | $78,703 | −0.06 / −0.28 | −0.20 |
| **Delivered** | MES | 1,580 | 2.6 | 3.3 | −0.7 | −$1 | $161 | −0.10 | 0.53 | $6 | $7,683 | −0.13 / −0.51 | −0.32 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$15,990 (−2.9) | −$19,152 (−1.5) | −$27,187 (−2.0) | −$30,284 (−1.9) | −$30,519 (−2.3) | −$24,003 (−1.6) | −$27,296 (−1.1) | −$31,688 (−1.6) |
| Reference set-up | MNQ | −$2,253 (−6.6) | −$4,005 (−3.2) | −$4,751 (−3.3) | −$5,084 (−2.9) | −$5,283 (−4.0) | −$3,345 (−2.1) | −$5,118 (−2.1) | −$6,335 (−2.9) |
| Reference set-up | ES | −$33,506 (−8.2) | −$39,987 (−5.6) | −$34,065 (−5.0) | −$36,112 (−3.7) | −$32,993 (−4.3) | −$39,632 (−5.3) | −$34,943 (−2.8) | −$39,861 (−3.9) |
| Reference set-up | MES |  |  | −$78 (−4.8) | −$6,221 (−6.7) | −$5,636 (−8.3) | −$5,641 (−7.5) | −$6,819 (−5.6) | −$5,363 (−5.1) |
| **Delivered** | NQ | −$7,082 (−0.5) | −$9,786 (−0.3) | $80,843 (2.8) | $10,208 (0.2) | $6,498 (0.2) | $53,569 (1.3) | $44,635 (0.7) | $49,917 (0.9) |
| **Delivered** | MNQ | $7 (0.0) | −$1,684 (−0.5) | $8,334 (2.9) | $986 (0.2) | −$147 (−0.0) | $4,472 (1.1) | $4,301 (0.7) | $3,548 (0.6) |
| **Delivered** | ES | −$2,129 (−0.2) | −$62,566 (−2.4) | $37,229 (2.5) | −$9,656 (−0.3) | −$28,967 (−1.6) | $11,321 (0.5) | $12,732 (0.4) | $36,546 (1.5) |
| **Delivered** | MES |  |  | −$13 (−3.4) | −$2,730 (−0.9) | −$2,796 (−1.6) | $1,505 (0.7) | $275 (0.1) | $2,447 (0.9) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 11,555 | 5 | 15 | 0 | $0 / −$6,940 | 2019: $6,850 / −$6,940 |
| Reference set-up | ES | 12,098 | 5 | 15 | 0 | $0 / −$29,162 | 2023: $600 / −$29,162 |
| **Delivered** | NQ | 2,521 | 180 | 419 | 35 | $118,790 / $293,120 | 2021: $88,815 / $293,120 |
| **Delivered** | ES | 2,511 | 179 | 419 | 46 | $65,475 / $56,362 | 2021: $44,700 / $56,362 |

**How the settings were chosen** (study `ATS_210B_s2`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; the second grid, run on NQ and on ES on bars of 5, 10, 15, 30 and 60 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 1,620 settings combinations per instrument (1,620 with at least 20 trades per 252 sessions on average on both), after 338 tried in earlier stages.
- **NQ** (optimizer run, Standard fills, model costs). 725 of 1,620 combinations (44.75%) ended with a net profit. The median Sharpe was −0.11. For the study's choice, Sharpe was 0.66 (0.90 since 2024), with $109/day, 2,521 trades and 17.7 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.76 (range-normalized 0.88, 90% bootstrap interval 0.25 to 1.49), $122/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.35 (range-normalized 0.39, 90% bootstrap interval −0.24 to 1.02), $57/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 1,958 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 3 of 1,620 combinations (0.19%) ended with a net profit. The median Sharpe was −0.75. For the study's choice, Sharpe was −0.05 (0.72 since 2024), with −$5/day, 2,511 trades and −0.3 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.36 (range-normalized −0.38, 90% bootstrap interval −1.07 to 0.27), −$30/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.13 (range-normalized 0.01, 90% bootstrap interval −0.63 to 0.62), −$11/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 1,958 unskilled trials. The model treats the settings from this grid and earlier stages as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.06. The median out-of-sample percentile of the settings chosen in sample was 72% across those splits.

The first grid's study is `evidence/studies/ATS_210B_s1.txt`; its choice is candidate `s1` in the table of candidates below.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "Use the one-minute reference series. Pair 02:00 and 09:35 CT starts with 15:55 and 22:00 ends to include the reference session and measure the effect of extending it in either direction. Test half, original and one-and-a-half times each reference ATR bracket and two, four or six qualifying attempts per day. The $50M limit neutralizes the dollar gate. Vary ATR over 8/14/20 bars because it normalizes the entry test and sets both bracket distances. Keep the NQ point floor at 1.0 and scale it to 0.2 on ES, approximately one fifth. Both instruments retain the one-tick minimum on each rounded bracket. Entries submit one contract. The single-contract pyramid cap disables adds. Signal reversal stays off and CalendarCells is empty. Reference setup: content/strategy-descriptions/2026-10-08-automated-trading-strategy-210-the/index.md:168."

*The note written with the longer-bar grid, before any optimizer run of 210B (quoted as written):*

> Second stage for Strategy 210B, laid out at 2026-11-29 07:00:49 Central, before any optimizer run of 210B: neither its
> first grid nor this one had started. The runs of 210B that existed were the replication's and the check against the
> replica, all at the reference set-up on one-minute bars.
>
> Why. 210B's class is 210A's with three additions (a cap on a pyramided position, a switch that reverses the signal, a
> filter by weekday and hour), and its reference set-up leaves all three off: `MaxPyramidContracts` 1, `ReverseSignals`
> off, `CalendarCells` empty. With those values the two classes run the same bar logic (compared line by line in the
> research classes), so 210B's reference set-up is 210A's rule with a stop of 1.5 and a target of 6 times ATR in place
> of 1 and 4. 210A's first grid, on the author's one-minute bars, has no set that pays after costs on NQ or on ES, and
> its sets with a stop of 1.5 and a target of 6 times ATR are sets of 210B's first grid too. I therefore expect 210B's
> first grid, which is laid out on one-minute bars only, to end the same way, and I lay out the longer bar periods for it
> now instead of after its results. The note written for 210A's second grid gives the reasoning and the figures of the
> rough replay I looked at first (`evidence/studies/ATS_210A_s2_design.md` in the delivered folder); the replay's settings,
> a stop of 1.5 and a target of 6 times ATR with two entries a day in the session 09:35 to 15:55, are a set of 210B's
> grid.
>
> What is tested. 210B's first grid again, unchanged, on NQ and on ES, on bars of 5, 10, 15, 30 and 60 minutes:
>
> - StopAtrMult 0.75, 1.5, 2.25. TargetAtrMult 3, 6, 9. MaxTradesPerDay 2, 4, 6.
> - StartTime 02:00, 09:35. EndTime 15:55, 22:00. AtrPeriod 8, 14, 20.
>
> That is 324 sets on each of five bar periods, 1,620 sets per instrument. Everything else stays at the first grid's fixed
> values: `MaxPyramidContracts` 1, `ReverseSignals` off, `CalendarCells` empty, DailyLossLimit out of reach. Earlier
> trials counted in this study's deflated Sharpe ratio: 210B's own first grid of 324 sets and the fourteen replays, 338.
> 210A's two grids are not counted here, though they test the same rule: read 210B's figures with that in mind.
>
> Candidates, fixed now. `s2`: the choice of the selection rule over the whole second grid. `s2c`: the rule's choice
> among the sets that enter only in the reference set-up's session, StartTime 09:35 and EndTime 15:55, when `s2` is not
> one of them. Both go to the final comparison against the first grid's candidates and the reference set-up under the
> same rule as for every strategy: the highest final score is delivered if it beats the reference set-up.
>
> What would count against it. As for 210A: a choice that scores above zero on NQ only, or only before 2024, or that sits at
> the 60-minute edge of the grid, is weak evidence, and the README will say which of these applies. 210A and 210B are one
> rule; if both deliver a version, they are one bet and not two.

*Corrections to that note.* Written on 2026-11-29 at 08:07 Central, after the independent review of 210A's section and before any optimizer run of 210B had started (the test machine was on 210A's second grid; no result of 210B's grids existed). The note above is left as it was written. It leans on the note written for 210A's second grid, and that note's errors, listed under it in 210A's section, carry over as follows.

1. "The note written for 210A's second grid gives the reasoning": that reasoning says the rule is stated wholly in bars and in multiples of ATR, so that longer bars trade a larger move against the same cost. Neither half holds as written. In bars or in ATR are the eight-bar change, the activity band and the two bracket multiples. Not moved by the bar period: the floor under the stop, in points (1 on NQ and 0.2 on ES in this grid), and the one-tick floors of both brackets; the entry hours and the session's close, which are clock times; the cap on attempts, counted per calendar date; the loss limit, in dollars (out of reach in this grid). "A larger move against the same cost" was my expectation, not a finding. A version of 210B on these bars runs the same code on a slower series and is not the author's one-minute strategy.
2. "The figures of the rough replay" are rougher than that note says, and its settings are a set of 210B's grid only for the settings the grid varies. `tools/sim210.py` keeps the floor under the stop at 1 point on both instruments, where 210B's grid has 0.2 on ES; it fills a target when the price touches it, where the class's back-tests need the price to trade through it; it rounds a half tick to the even tick, where the class rounds away from zero; it takes the flow exit first when that falls in the same minute as a stop or target; and its Sharpe ratios are over weekdays, not session days. The corrections under 210A's note give the details and what the script reproduces once two of these are removed.
3. "The fourteen replays" counts the bar periods other than one minute, seven on each instrument. The script made sixteen runs; the two on one-minute bars were the check against the test machine.
4. For `s2c`, "the sets that enter only in the reference set-up's session" should read: the sets whose entry window is the reference set-up's, 09:35 to 15:55 Central. The class tests the window on the time the signal bar closes, and the order fills on the next bar.
5. "Its sets with a stop of 1.5 and a target of 6 times ATR are sets of 210B's first grid too" can be said exactly: 36 of the 324 sets of each grid (the three values of `MaxTradesPerDay`, the two of each end of the window and the three of `AtrPeriod`, at a stop of 1.5 and a target of 6 times ATR) have the same values in both grids. With 210B's three additions off, the two research classes differ in nothing the bar logic reads: 210B allows 100 entries per direction where 210A allows one, which a position cap of one contract makes the same, and it has another default for `TurbulentRe`, which neither class reads.

- Of candidate `s2`'s settings, these are on the edge of the values both grids tested together (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `AtrPeriod` 20 (the largest value tested); `MaxTradesPerDay` 6 (the largest value tested); `StopAtrMult` 2.25 (the largest value tested); `TargetAtrMult` 9 (the largest value tested); `BarMinutes` 60 (the largest value tested).
- Candidate `s1` scored −1.24. It is the study's choice over the whole grid.
- Candidate `s1b` scored −1.34. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1c` scored −1.19. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Candidate `s2` (delivered) scored 0.57. It is the choice of a second grid: the first grid again, unchanged, on bars of 5, 10, 15, 30 and 60 minutes. It was laid out before 210B's own first grid ran, after no set of 210A's first grid, which tests the same rule on the author's one-minute bars, paid after costs (the note written then is quoted above, with corrections).
- Candidate `s2c` scored 0.39. It is the choice of the second grid's sets whose entry window is the reference set-up's, 09:35 to 15:55 Central: the window is tested on the time the signal bar closes, and the order fills on the next bar (the note written before its runs is quoted above, with corrections).
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.88 (the study's final choice on the same days 1.04); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.39 (the study's final choice on the same days 1.04); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.38 (the study's final choice on the same days 0.38); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.01 (the study's final choice on the same days 0.38). The reference set-up is not a set of this grid, so it has no figure here.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s2 (delivered) | 0.57 | 0.74 / 0.97 | 0.01 / 0.57 |
| s2c | 0.39 | 0.68 / 0.93 | −0.18 / 0.16 |
| s1c | −1.19 | −0.54 / −0.78 | −1.85 / −1.59 |
| s1 | −1.24 | −0.50 / −0.69 | −2.07 / −1.71 |
| s1b | −1.34 | −0.61 / −0.84 | −2.00 / −1.94 |
| reference | −3.30 | −2.09 / −1.72 | −5.11 / −4.30 |

Each candidate's settings where they differ from the reference set-up's (1-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s2`: bar period 60 minutes; `AtrPeriod` 20; `MinimumStopPoints` 1 on NQ and 0.2 on ES; `StopAtrMult` 2.25; `TargetAtrMult` 9; `DailyLossLimit` 50000000; `StartTime` 20000.
- `s2c`: bar period 60 minutes; `AtrPeriod` 8; `MinimumStopPoints` 1 on NQ and 0.2 on ES; `StopAtrMult` 2.25; `DailyLossLimit` 50000000; `MaxTradesPerDay` 4.
- `s1c`: `AtrPeriod` 20; `MinimumStopPoints` 1 on NQ and 0.2 on ES; `StopAtrMult` 2.25; `DailyLossLimit` 50000000; `MaxTradesPerDay` 2.
- `s1`: `MinimumStopPoints` 1 on NQ and 0.2 on ES; `StopAtrMult` 2.25; `DailyLossLimit` 50000000; `MaxTradesPerDay` 2.
- `s1b`: `AtrPeriod` 20; `MinimumStopPoints` 1 on NQ and 0.2 on ES; `StopAtrMult` 2.25; `TargetAtrMult` 9; `DailyLossLimit` 50000000; `MaxTradesPerDay` 2.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $112 | 0.68 | 9.1 | $506 | 11 | 0.28 | $5,829,113 | 1 | 5 | 0 |
| Delivered | NQ | half impact | $112 | 0.68 | 9.1 | $1,417 | 32 | 0.27 | $16,931,386 | 3 | 12 | 0 |
| Delivered | MNQ | main | $10 | 0.61 | 8.3 | $45 | 10 | 0.26 | $536,286 | 1 | 5 | 0 |
| Delivered | MNQ | half impact | $10 | 0.61 | 8.3 | $124 | 32 | 0.23 | $1,714,057 | 3 | 12 | 0 |
| Delivered | ES | main | −$3 | −0.03 | −0.1 | $0 | 0 | n/a | n/a | 0 | 0 | 3 |
| Delivered | ES | half impact | −$3 | −0.03 | −0.1 | $0 | 0 | n/a | n/a | 0 | 0 | 3 |
| Delivered | MES | main | −$1 | −0.10 | −0.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | MES | half impact | −$1 | −0.10 | −0.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |


### Strategy 130: `Strategy130Optimized`

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores −0.26 against −0.37 for the reference set-up: on NQ −0.08 over the whole history and −0.05 for 2024-26 (reference set-up: −0.02 and −0.07), on ES −0.56 and −0.35 (−0.50 and −0.89). **Its final score is not above zero.** The score is the average of four risk-adjusted figures (NQ and ES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$13,579 on NQ and −$16,088 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.39 on NQ and −1.15 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.33 and −0.94 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of a bar: long when the MACD line (12, 26, 9, on closes) is above its average now and was at or below it `CrossoverLookbackBars` (1) bar ago, the line is above `MACDThreshold` (2 points on NQ; the grids use 0.4 on ES), and the close is above its 200-bar simple average; short on the mirror comparisons (the line below its average now and at or above it one bar ago, the line below minus the threshold, the close below the average). The threshold is tested on the line's value now, not on the level at which the two lines met. An entry needs more than the signal: 200 bars behind it, no open position, a bar that closes from 12:00:00 to 13:30:00 Central (both ends included), and, among the trades closed on that calendar date, losing trades that add up to fewer than `DailyLossFloorTicks` (50) ticks of loss and a net result below `DailyProfitCeilingTicks` (100) ticks. The order is a market order for one contract sent at that close, with a stop `StopLossTicks` (50) ticks away. Once the best price of the trade is `TrailActivationTicks` (100) ticks beyond the entry, the stop is moved to `TrailDistanceTicks` (60) ticks behind the best high (for a short, the best low) at each bar close; when that close has already passed the stop's new place, the class leaves at market instead. There is no target and no exit on an opposite signal: a trade ends at its stop or at the session's close, and the stop goes on being moved after 13:30.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (732 trades; NQ, 5-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy130Indep_NQ` and `par2_Strategy130Optimized_NQ`).

*Size:* The class setting `Quantity` (default 1) is the number of contracts of every entry.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| `MACDThreshold` | 2 | 2 | 0.4 |
| `StopLossTicks` | 50 | 75 | 15 |
| `TrailActivationTicks` | 100 | 100 | 20 |
| `TrailDistanceTicks` | 60 | 60 | 12 |
| `DailyLossFloorTicks` | 50 | 50 | 10 |
| `DailyProfitCeilingTicks` | 100 | 100 | 20 |
| `CrossoverLookbackBars` | 1 | 2 | 2 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 728 | 2.8 | 4.8 | −2.0 | −$4 | $249 | −0.23 | −0.25 | −$4 | $11,635 | −0.62 / −1.52 | −1.24 |
| Reference set-up | MNQ | 705 | 4.9 | 7.3 | −2.4 | −$0.4 | $26 | −0.26 | −0.19 | −$0.4 | $1,365 | −0.64 / −1.75 | −1.16 |
| Reference set-up | ES | 376 | −1.2 | 2.2 | −3.4 | −$8 | $307 | −0.40 | −1.00 | −$21 | $21,467 | −0.49 / −0.78 | −0.67 |
| Reference set-up | MES | 276 | 0.1 | 3.3 | −3.2 | −$1 | $34 | −0.40 | −0.92 | −$2 | $1,842 | −0.51 / −0.94 | −0.74 |
| **Delivered** | NQ | 834 | 1.6 | 4.8 | −3.3 | −$7 | $321 | −0.33 | −0.29 | −$7 | $17,014 | −0.67 / −1.46 | −1.23 |
| **Delivered** | MNQ | 805 | 3.1 | 7.3 | −4.2 | −$1 | $33 | −0.42 | −0.46 | −$1 | $1,948 | −0.75 / −1.74 | −1.25 |
| **Delivered** | ES | 819 | 0.5 | 2.1 | −1.6 | −$8 | $162 | −0.77 | −0.37 | −$4 | $17,514 | −1.15 / −2.28 | −1.57 |
| **Delivered** | MES | 537 | 0.5 | 3.1 | −2.6 | −$1 | $17 | −1.30 | −0.87 | −$1 | $1,948 | −1.71 / −3.30 | −2.25 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$2,426 (−1.0) | $1,773 (0.4) | −$2,947 (−0.9) | −$3,329 (−0.8) | $2,751 (0.6) | $1,458 (0.3) | $493 (0.1) | −$5,143 (−1.6) |
| Reference set-up | MNQ | −$92 (−0.5) | −$51 (−0.1) | −$461 (−1.4) | −$231 (−0.6) | $259 (0.6) | $182 (0.4) | $112 (0.2) | −$557 (−1.6) |
| Reference set-up | ES | −$2,569 (−1.2) | $4,456 (0.8) | −$6,644 (−2.0) | $919 (0.1) | $3,400 (0.7) | −$2,769 (−0.6) | −$1,130 (−0.2) | −$11,547 (−2.7) |
| Reference set-up | MES |  |  | $0 (n/a) | $87 (0.1) | $256 (0.6) | −$233 (−0.5) | −$110 (−0.2) | −$1,097 (−2.4) |
| **Delivered** | NQ | −$4,695 (−1.6) | −$4,781 (−1.0) | −$249 (−0.1) | −$5,769 (−1.1) | $6,854 (1.2) | $944 (0.2) | $55 (0.0) | −$5,937 (−1.3) |
| **Delivered** | MNQ | −$327 (−1.6) | −$533 (−1.1) | −$120 (−0.2) | −$610 (−1.2) | $695 (1.2) | $152 (0.3) | −$185 (−0.3) | −$749 (−1.7) |
| **Delivered** | ES | −$2,569 (−1.3) | −$2,372 (−0.9) | −$1,781 (−0.7) | −$6,066 (−2.5) | −$188 (−0.1) | $1,855 (0.7) | −$3,557 (−1.1) | −$1,411 (−0.6) |
| **Delivered** | MES |  |  | $0 (n/a) | −$735 (−2.8) | −$308 (−1.2) | −$24 (−0.1) | −$456 (−1.4) | −$244 (−1.1) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 734 | 13 | 78 | 0 | $0 / $12,455 | 2023: $4,955 / $12,455 |
| Reference set-up | ES | 378 | 124 | 224 | 0 | $0 / −$6,325 | 2020: $5,588 / −$6,325 |
| **Delivered** | NQ | 840 | 20 | 99 | 0 | $0 / $8,575 | 2023: $9,305 / $8,575 |
| **Delivered** | ES | 826 | 12 | 71 | 0 | $0 / $5,162 | 2024: $4,575 / $5,162 |

**How the settings were chosen** (study `ATS_130_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 3 and 5 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 1,152 settings combinations per instrument (1,152 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 0 of 1,152 combinations (0.00%) ended with a net profit. The median Sharpe was −1.60. For the study's choice, Sharpe was −0.08 (−0.01 since 2024), with −$1/day, 736 trades and −0.8 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.36 (range-normalized −0.23, 90% bootstrap interval −0.89 to 0.42), −$11/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.45 (range-normalized −0.39, 90% bootstrap interval −1.07 to 0.27), −$10/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 1,152 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 0 of 1,152 combinations (0.00%) ended with a net profit. The median Sharpe was −3.79. For the study's choice, Sharpe was −1.15 (−0.87 since 2024), with −$11/day, 757 trades and −2.3 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.24 (range-normalized −0.96, 90% bootstrap interval −1.68 to −0.29), −$13/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.08 (range-normalized −1.15, 90% bootstrap interval −1.89 to −0.49), −$13/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 1,152 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.00. The median out-of-sample percentile of the settings chosen in sample was 95% across those splits.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The author used 1,000-tick bars. Three minutes samples a finer series alongside the five-minute audit. 02:00, 07:00 and the reference noon start all precede the 13:30 or 19:30 end. Both new clock-second inputs stay at zero for whole-minute bars. The crossover compares the current MACD/signal relation with one or two bars back, the smallest positive lookbacks. Stops span half to one-and-a-half times the reference, while activation and trail distance test half or full width. Both daily limits count realized ticks at one contract and test one or two times the reference. ES uses one fifth of NQ's tick distances and point-valued MACD threshold, including the tick-based daily limits. Use the same distances on the corresponding micros. Reference setup: downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:32."

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `SessionStartHour` 12 (the largest value tested); `StopLossTicks` 75 (the largest value tested).
- Candidate `s1` scored −0.31. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored −0.26. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1c` scored −0.26. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.23 (the study's final choice on the same days 0.33, the reference set-up −0.16); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.39 (the study's final choice on the same days 0.33, the reference set-up −0.16); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.96 (the study's final choice on the same days −0.94, the reference set-up −1.08); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.15 (the study's final choice on the same days −0.94, the reference set-up −1.08). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1b (delivered) | −0.26 | −0.08 / −0.05 | −0.56 / −0.35 |
| s1c | −0.26 | −0.08 / −0.03 | −0.55 / −0.40 |
| s1 | −0.31 | 0.09 / 0.27 | −0.90 / −0.71 |
| reference | −0.37 | −0.02 / −0.07 | −0.50 / −0.89 |

Each candidate's settings where they differ from the reference set-up's (5-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1b`: `MACDThreshold` 2 on NQ and 0.4 on ES; `StopLossTicks` 75 on NQ and 15 on ES; `TrailActivationTicks` 100 on NQ and 20 on ES; `TrailDistanceTicks` 60 on NQ and 12 on ES; `DailyLossFloorTicks` 50 on NQ and 10 on ES; `DailyProfitCeilingTicks` 100 on NQ and 20 on ES; `CrossoverLookbackBars` 2.
- `s1c`: `MACDThreshold` 2 on NQ and 0.4 on ES; `StopLossTicks` 75 on NQ and 15 on ES; `TrailActivationTicks` 100 on NQ and 20 on ES; `TrailDistanceTicks` 60 on NQ and 12 on ES; `DailyLossFloorTicks` 50 on NQ and 10 on ES; `DailyProfitCeilingTicks` 200 on NQ and 40 on ES; `CrossoverLookbackBars` 2.
- `s1`: `MACDThreshold` 2 on NQ and 0.4 on ES; `StopLossTicks` 75 on NQ and 15 on ES; `TrailActivationTicks` 100 on NQ and 20 on ES; `TrailDistanceTicks` 60 on NQ and 12 on ES; `DailyLossFloorTicks` 50 on NQ and 10 on ES; `DailyProfitCeilingTicks` 200 on NQ and 40 on ES.

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **NQ and MNQ: candidate `s1`** scores 0.12 against −0.12 for the delivered settings: NQ −$2 a day, Sharpe −0.09 (delivered −$7, −0.33); MNQ −$0.4 a day, Sharpe −0.23 (delivered −$1, −0.42). To run it there: 5-minute bars, and set `DailyProfitCeilingTicks` = 200, `CrossoverLookbackBars` = 1 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | −$7 | −0.33 | −1.6 | $0 | 0 | n/a | n/a | 0 | 0 | 2 |
| Delivered | NQ | half impact | −$7 | −0.33 | −1.6 | $0 | 0 | n/a | n/a | 0 | 0 | 2 |
| Delivered | MNQ | main | −$1 | −0.42 | −2.1 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | MNQ | half impact | −$1 | −0.42 | −2.1 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | ES | main | −$8 | −0.77 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 9 |
| Delivered | ES | half impact | −$8 | −0.77 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 9 |
| Delivered | MES | main | −$1 | −1.30 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| Delivered | MES | half impact | −$1 | −1.30 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |


### Strategy 4 Enhanced: `Strategy4EnhancedOptimized`

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.45 against −0.03 for the reference set-up: on NQ 0.20 over the whole history and 0.51 for 2024-26 (reference set-up: −0.05 and 0.34), on ES −0.11 and 1.21 (−0.22 and −0.20). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$11,295 on ES, against $80,895 on NQ, $12,623 on MNQ and $2,663 on MES. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,144 together and 2024 to 2026 net $4,808. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.24 on NQ and −0.36 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.39 and 0.17 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of a bar: long when the MACD line (12, 26, 9, on closes) crosses above its average on that bar (`CrossoverBars` 1), short when it crosses below; on either side ADX(14) must be above `ADXThreshold` (25) and above its own value `AdxRiseBars` (2) bars earlier (the value in between is not looked at). An entry needs more than the signal: 30 bars behind it and no position already on that side. The reference set-up has no entry hours (`UseSessionFilter` off), no cap on entries a day, no daily profit or loss limit, no week filter and no drawdown limit. The order is a market order for one contract sent at that close; against a position on the other side it reverses it. With the stop, the target and the trailing stop all off, as in the reference set-up, a trade ends only by such a reversal or at the session's close: a cross against the position that fails either ADX test leaves it open. The grid switches entry hours of 02:00 to 08:30 Central on and off, switches the stop, the target and the trailing stop each on and off (the stop at 40 or 160 ticks on NQ, the target at 80 or 320) and keeps a cap on entries a day, at one or at ten. The reference set-up has no cap; its run on NQ never has more than seven entries on a day, so a cap of ten does not touch it.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (1,266 trades; NQ, 33-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy4EnhancedIndep_NQ` and `par2_Strategy4EnhancedOptimized_NQ`).

*Size:* Entries are sent with NinjaTrader's own `DefaultQuantity` property of the strategy, which the class sets to 1; the class has no size setting of its own.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 33 | 55 | 55 |
| `UseSessionFilter` | off | on | on |
| `SessionStartTime` | 08:30:00 | 02:00:00 | 02:00:00 |
| `SessionEndTime` | 15:00:00 | 08:30:00 | 08:30:00 |
| `StopLossTicks` | 40 | 40 | 8 |
| `TakeProfitTicks` | 80 | 80 | 16 |
| `TrailActivationTicks` | 30 | 30 | 6 |
| `TrailStepTicks` | 10 | 10 | 2 |
| `UseMaxDailyTrades` | off | on | on |
| `AdxRiseBars` | 2 | 3 | 3 |
| `CrossoverBars` | 1 | 2 | 2 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,253 | 9.8 | 7.2 | 2.6 | $8 | $2,393 | 0.05 | 0.40 | $76 | $98,672 | 0.05 / −0.01 | −0.06 |
| Reference set-up | MNQ | 1,201 | 13.8 | 9.1 | 4.7 | $1 | $253 | 0.09 | 0.36 | $7 | $10,600 | 0.09 / −0.02 | −0.00 |
| Reference set-up | ES | 1,196 | 0.0 | 2.4 | −2.4 | −$18 | $1,295 | −0.22 | −0.15 | −$13 | $70,721 | −0.22 / −0.33 | −0.29 |
| Reference set-up | MES | 750 | 1.3 | 3.7 | −2.4 | −$2 | $145 | −0.19 | −0.11 | −$1 | $5,053 | −0.19 / −0.39 | −0.29 |
| **Delivered** | NQ | 397 | 48.3 | 7.6 | 40.8 | $40 | $1,553 | 0.41 | 0.76 | $90 | $47,198 | 0.41 / 0.38 | 0.34 |
| **Delivered** | MNQ | 379 | 76.0 | 9.4 | 66.6 | $6 | $156 | 0.66 | 0.87 | $10 | $2,947 | 0.66 / 0.61 | 0.61 |
| **Delivered** | ES | 371 | 0.0 | 2.5 | −2.4 | −$6 | $818 | −0.11 | 1.16 | $66 | $72,558 | −0.11 / −0.16 | −0.15 |
| **Delivered** | MES | 257 | 12.1 | 3.8 | 8.3 | $2 | $95 | 0.35 | 1.13 | $6 | $3,009 | 0.35 / 0.25 | 0.30 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$1,711 (−0.1) | −$53,772 (−2.2) | −$18,269 (−0.6) | $23,506 (0.5) | $10,029 (0.3) | $10,792 (0.3) | −$18,012 (−0.3) | $63,630 (1.3) |
| Reference set-up | MNQ | −$878 (−1.0) | −$5,615 (−2.2) | −$2,179 (−0.7) | $3,007 (0.6) | $2,997 (0.9) | $1,796 (0.4) | −$5,222 (−0.9) | $8,905 (1.8) |
| Reference set-up | ES | −$9,883 (−1.0) | −$7,030 (−0.4) | −$3,635 (−0.2) | $14,817 (0.5) | −$20,405 (−1.3) | −$12,521 (−0.7) | −$10,825 (−0.4) | $13,717 (0.7) |
| Reference set-up | MES |  |  | $86 (3.4) | −$366 (−0.1) | −$1,282 (−0.8) | −$1,113 (−0.6) | −$677 (−0.3) | $1,110 (0.6) |
| **Delivered** | NQ | −$13,309 (−1.9) | −$2,136 (−0.2) | $31,599 (1.6) | $10,817 (0.3) | −$13,186 (−0.5) | −$6,127 (−0.3) | $50,380 (1.4) | $22,857 (0.9) |
| **Delivered** | MNQ | −$862 (−1.8) | $374 (0.3) | $2,972 (1.5) | $1,886 (0.6) | $721 (0.3) | $311 (0.1) | $5,006 (1.4) | $2,215 (0.8) |
| **Delivered** | ES | −$9,642 (−1.5) | −$21,419 (−1.9) | −$14,260 (−1.5) | −$14,184 (−0.7) | −$668 (−0.1) | $6,495 (0.6) | $31,722 (1.8) | $10,661 (0.8) |
| **Delivered** | MES |  |  | $0 (n/a) | −$1,662 (−0.9) | −$482 (−0.4) | $351 (0.3) | $3,395 (1.9) | $1,062 (0.8) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 1,266 | 495 | 1,148 | 534 | $339,485 / $56,435 | 2026: $68,335 / $56,435 |
| Reference set-up | ES | 1,208 | 495 | 1,148 | 510 | $171,375 / $2,312 | 2022: $19,538 / $2,312 |
| **Delivered** | NQ | 397 | 609 | 829 | 223 | $167,880 / $95,890 | 2025: $52,380 / $95,890 |
| **Delivered** | ES | 372 | 609 | 829 | 214 | $39,600 / −$1,588 | 2025: $33,100 / −$1,588 |

**How the settings were chosen** (study `ATS_4Enh_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 22, 33, 44 and 55 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 4,608 settings combinations per instrument (4,608 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 1,232 of 4,608 combinations (26.74%) ended with a net profit. The median Sharpe was −0.24. For the study's choice, Sharpe was 0.41 (0.76 since 2024), with $40/day, 397 trades and 41.5 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.40 (range-normalized −0.33, 90% bootstrap interval −0.97 to 0.33), −$71/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.31 (range-normalized −0.24, 90% bootstrap interval −0.88 to 0.39), −$43/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 4,608 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 357 of 4,608 combinations (7.75%) ended with a net profit. The median Sharpe was −0.65. For the study's choice, Sharpe was −0.12 (1.17 since 2024), with −$6/day, 372 trades and −2.7 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.17 (range-normalized −0.09, 90% bootstrap interval −0.71 to 0.60), −$12/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.23 (range-normalized −0.36, 90% bootstrap interval −1.02 to 0.29), −$19/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 4,608 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.39. The median out-of-sample percentile of the settings chosen in sample was 57% across those splits.

*Repeated results.* The 9,216 sets of this grid, counted over both instruments and every bar period, returned 4,608 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `TakeProfitTicks` (the same result in 2,304 of the 4,608 groups of sets that differ only in it), `StopLossTicks` (the same result in 2,304 of the 4,608 groups of sets that differ only in it) and `UseTrailingStop` (the same result in 1,152 of the 4,608 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The 33-minute reference uses the June bracket-free setup and replica defaults where the panel was unpublished. Compare unrestricted entries with the earlier grid's 02:00–08:30 Central window. The brackets span the earlier narrow, middle and wide distances. Compare a fixed stop with a trailing stop and one, three or five entries per day. ES brackets and trailing distances are one fifth of NQ. Both sides enter one contract and the currency and drawdown gates stay off. ADX rise is measured against one to three bars ago, centered on the original two. A one- to three-bar MACD crossover window includes the most recent bar alone. Four intervals spaced 11 minutes apart test faster and slower decisions than the 33-minute reference. The grid first laid out kept the stop and the target on in every set, at three distances each (40, 160 and 280 ticks; 80, 320 and 560), and capped entries at one, three or five a day. It could not run the reference set-up's own family, which has neither stop nor target and no cap. On 2026-11-29 at 09:57 Central, before any run of this grid had started, I gave each of the two a switch and two distances (off, 40 or 160 ticks; off, 80 or 320) and made the cap one or ten, ten being the reference value: the reference run has four or more entries on 41 of its 805 days with an entry, six or more on 4, and never more than seven (my count from its trade list, with entries stamped from 17:00 Central counted to the next day). Each size is run twice while its switch is off, so seven of every sixteen sets repeat another. Reference setup: content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:252."

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `AdxRiseBars` 3 (the largest value tested); `BarMinutes` 55 (the largest value tested).
- Candidate `s1` (delivered) scored 0.45. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.45. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.33 (the study's final choice on the same days 0.39, the reference set-up 0.25); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.24 (the study's final choice on the same days 0.39, the reference set-up 0.25); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.09 (the study's final choice on the same days 0.17, the reference set-up −0.10); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.36 (the study's final choice on the same days 0.17, the reference set-up −0.10). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1 (delivered) | 0.45 | 0.20 / 0.51 | −0.11 / 1.21 |
| s1b | 0.45 | 0.20 / 0.51 | −0.11 / 1.21 |
| reference | −0.03 | −0.05 / 0.34 | −0.22 / −0.20 |

Each candidate's settings where they differ from the reference set-up's (33-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: bar period 55 minutes; `UseSessionFilter` on; `SessionStartTime` 02:00:00; `SessionEndTime` 08:30:00; `StopLossTicks` 40 on NQ and 8 on ES; `TakeProfitTicks` 80 on NQ and 16 on ES; `TrailActivationTicks` 30 on NQ and 6 on ES; `TrailStepTicks` 10 on NQ and 2 on ES; `UseMaxDailyTrades` on; `AdxRiseBars` 3; `CrossoverBars` 2.
- `s1b`: the same settings as `s1` (two studies chose one set, so these are two runs of one back-test).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $40 | 0.41 | 20.4 | $383 | 25 | 0.16 | $7,778,312 | 2 | 10 | 0 |
| Delivered | NQ | half impact | $40 | 0.41 | 20.5 | $1,269 | 88 | 0.15 | $27,379,493 | 5 | 28 | 0 |
| Delivered | MNQ | main | $6 | 0.66 | 33.3 | $201 | 86 | 0.24 | $2,684,741 | 5 | 28 | 0 |
| Delivered | MNQ | half impact | $6 | 0.66 | 33.4 | $552 | 150 | 0.37 | $4,675,420 | 12 | 92 | 0 |
| Delivered | ES | main | −$6 | −0.11 | −1.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | ES | half impact | −$5 | −0.11 | −1.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MES | main | $2 | 0.35 | 4.1 | $20 | 25 | 0.13 | $474,447 | 2 | 9 | 0 |
| Delivered | MES | half impact | $2 | 0.35 | 4.2 | $66 | 88 | 0.13 | $1,670,102 | 5 | 28 | 0 |


### Strategy 4455: `Strategy4455Optimized`

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.25 against −0.29 for the reference set-up: on NQ −0.08 over the whole history and 0.61 for 2024-26 (reference set-up: 0.03 and −0.41), on ES 0.04 and 0.40 (−0.46 and −0.30). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$458 on NQ, −$944 on MNQ, −$8,008 on ES and −$373 on MES. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.01 on NQ and −0.38 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.03 and −0.11 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of a bar, joins the tests of 4 Enhanced and 5 Enhanced: long when the MACD line (12, 26, 9, on closes) has crossed above its average on this bar or the one before (`CrossoverBars` 2), ADX(14) is above `ADXThreshold` (25) and above its own value `AdxRiseBars` (2) bars earlier, and the double stochastic (`DSPeriod` 10) of RSS (10, 40, 5, on closes) reads `DSUpperThreshold` (90) or more; short when the line has crossed below its average in that window, with the same ADX test and a reading of `DSLowerThreshold` (10) or less. ADX and the stochastic are read on the bar that just closed, also when the cross is one bar old (`UseADXFilter`, `UseDoubleStochFilter` and `RequireAllFilters` are on: both tests must pass). An entry needs more than the signal: 50 bars behind it and no position already on that side. The reference set-up has no entry hours, no cap on entries a day and no daily, weekly or drawdown limit. The order is a market order for one contract sent at that close; against a position on the other side it reverses it. In the reference set-up a trade ends by such a reversal, by the MACD exit (`UseMACDExit` on: the line crossing its average against the position on the bar that just closed, `ExitCrossoverBars` 1, looked at on every bar that sends no entry) or at the session's close; the stop, the target and the trailing stop are off. The grid switches entry hours of 17:00 to 22:00 Central on and off, switches the stop, the target, the trailing stop and the MACD exit each on and off (the stop at 40 or 160 ticks on NQ, the target at 80 or 320) and keeps a cap on entries a day, at one or at ten. The reference set-up has no cap; its run on NQ never has more than four entries on a day, so a cap of ten does not touch it.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (713 trades; NQ, 33-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy4455Indep_NQ` and `par2_Strategy4455Optimized_NQ`).

*Size:* Entries are sent with NinjaTrader's own `DefaultQuantity` property of the strategy, which the class sets to 1; the class has no size setting of its own.

*Needs:* `DoubleStochasticsinput.cs` compiled in the platform ("Installing and running").

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 33 | 22 | 22 |
| `UseMACDExit` | on | off | off |
| `UseMaxDailyTrades` | off | on | on |
| `UseSessionFilter` | off | on | on |
| `SessionStartTime` | 08:30:00 | 17:00:00 | 17:00:00 |
| `SessionEndTime` | 15:00:00 | 22:00:00 | 22:00:00 |
| `StopLossTicks` | 40 | 40 | 8 |
| `TakeProfitTicks` | 80 | 80 | 16 |
| `UseTrailingStop` | off | on | on |
| `TrailActivationTicks` | 30 | 30 | 6 |
| `TrailStepTicks` | 10 | 10 | 2 |
| `AdxRiseBars` | 2 | 3 | 3 |
| `ExitCrossoverBars` | 1 | 2 | 2 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 705 | −3.4 | 6.2 | −9.5 | −$16 | $1,413 | −0.19 | −0.39 | −$37 | $79,480 | −0.19 / −0.23 | −0.29 |
| Reference set-up | MNQ | 672 | −2.7 | 8.2 | −10.9 | −$2 | $144 | −0.21 | −0.38 | −$4 | $7,489 | −0.21 / −0.30 | −0.29 |
| Reference set-up | ES | 660 | −3.5 | 2.2 | −5.7 | −$23 | $813 | −0.45 | −0.30 | −$17 | $59,196 | −0.45 / −0.54 | −0.51 |
| Reference set-up | MES | 438 | −5.0 | 3.5 | −8.5 | −$4 | $89 | −0.65 | −0.93 | −$5 | $5,748 | −0.65 / −0.81 | −0.73 |
| **Delivered** | NQ | 260 | 7.5 | 7.9 | −0.4 | −$0.2 | $567 | −0.01 | 0.38 | $17 | $22,999 | −0.04 / −0.16 | −0.19 |
| **Delivered** | MNQ | 259 | 2.6 | 9.9 | −7.3 | −$0.5 | $61 | −0.13 | 0.13 | $1 | $2,636 | −0.16 / −0.33 | −0.29 |
| **Delivered** | ES | 290 | 0.4 | 2.6 | −2.2 | −$4 | $308 | −0.20 | −0.29 | −$7 | $15,585 | −0.24 / −0.43 | −0.35 |
| **Delivered** | MES | 194 | 2.4 | 3.9 | −1.5 | −$0.3 | $34 | −0.14 | −0.19 | −$0.5 | $1,307 | −0.18 / −0.47 | −0.32 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | $13,115 (1.6) | −$34,898 (−2.0) | −$1,549 (−0.1) | $6,678 (0.2) | $10,693 (0.5) | −$20,276 (−1.0) | −$7,666 (−0.3) | $337 (0.0) |
| Reference set-up | MNQ | $501 (1.0) | −$3,494 (−2.0) | −$323 (−0.2) | $226 (0.1) | $2,149 (1.0) | −$2,104 (−1.0) | −$350 (−0.1) | −$269 (−0.1) |
| Reference set-up | ES | −$1,147 (−0.2) | −$23,424 (−2.3) | −$7,578 (−0.9) | $620 (0.0) | −$2,897 (−0.3) | −$11,331 (−1.0) | $7,592 (0.4) | −$8,640 (−0.8) |
| Reference set-up | MES |  |  | $86 (3.4) | −$449 (−0.2) | −$736 (−0.7) | −$1,176 (−1.1) | −$873 (−0.6) | −$1,490 (−1.2) |
| **Delivered** | NQ | −$806 (−0.2) | −$7,737 (−0.8) | −$11,810 (−1.3) | $13,448 (3.7) | −$6,057 (−0.7) | $4,933 (1.1) | −$1,002 (−0.1) | $8,573 (0.7) |
| **Delivered** | MNQ | −$64 (−0.2) | −$971 (−1.0) | −$1,256 (−1.4) | $1,316 (3.7) | −$457 (−0.6) | −$357 (−0.4) | −$69 (−0.0) | $915 (0.8) |
| **Delivered** | ES | $371 (0.2) | −$381 (−0.1) | −$4,207 (−1.0) | $4,181 (0.9) | −$2,820 (−0.8) | $3,131 (3.1) | −$8,000 (−0.9) | −$283 (−0.1) |
| **Delivered** | MES |  |  | $0 (n/a) | $452 (1.0) | −$474 (−1.3) | $376 (3.4) | −$698 (−0.7) | −$30 (−0.1) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 713 | 455 | 1,049 | 272 | $213,970 / −$11,525 | 2019: $16,005 / −$11,525 |
| Reference set-up | ES | 667 | 396 | 1,016 | 251 | $108,825 / −$26,888 | 2025: $10,288 / −$26,888 |
| **Delivered** | NQ | 261 | 181 | 1,056 | 64 | −$56,255 / $10,260 | 2022: $15,065 / $10,260 |
| **Delivered** | ES | 291 | 153 | 941 | 60 | −$34,388 / $562 | 2022: $5,762 / $562 |

**How the settings were chosen** (study `ATS_4455_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 22, 33 and 44 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 6,912 settings combinations per instrument (5,760 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 1,271 of 6,912 combinations (18.39%) ended with a net profit. The median Sharpe was −0.35. For the study's choice, Sharpe was 0.00 (0.38 since 2024), with $0.1/day, 261 trades and 0.1 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.01 (range-normalized 0.09, 90% bootstrap interval −0.57 to 0.74), −$2/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.03 (range-normalized −0.01, 90% bootstrap interval −0.65 to 0.63), −$4/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 6,912 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 384 of 6,912 combinations (5.56%) ended with a net profit. The median Sharpe was −0.68. For the study's choice, Sharpe was −0.22 (−0.29 since 2024), with −$4/day, 291 trades and −2.4 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.11 (range-normalized −0.09, 90% bootstrap interval −0.76 to 0.61), −$6/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.34 (range-normalized −0.38, 90% bootstrap interval −1.06 to 0.30), −$22/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 6,912 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.21. The median out-of-sample percentile of the settings chosen in sample was 66% across those splits.

*Repeated results.* The 13,824 sets of this grid, counted over both instruments and every bar period, returned 4,362 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `ExitCrossoverBars` (the same result in 2,334 of the 4,608 groups of sets that differ only in it), `TakeProfitTicks` (the same result in 3,456 of the 6,912 groups of sets that differ only in it), `StopLossTicks` (the same result in 3,456 of the 6,912 groups of sets that differ only in it) and `UseTrailingStop` (the same result in 1,728 of the 6,912 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The June 33-minute reference disables stop and target. The grid tests its earlier 17:00–22:00 Central window on/off, with both entry filters required and one contract on either side. Brackets span the earlier narrow, middle and wide distances. Trailing and MACD exits can each be switched on. ES bracket and trail distances are one fifth of NQ. The daily cap allows one, three or five entries, with currency and drawdown gates off. Compare rising ADX against one to three bars ago, centered on the two-bar reference. The opposite MACD exit tests one to three bars, from the original immediate cross through a longer lookback. The 22-, 33- and 44-minute charts compare shorter and longer decision bars. The grid first laid out kept the stop and the target on in every set, at three distances each (40, 160 and 280 ticks; 80, 320 and 560), and capped entries at one, three or five a day. It could not run the reference set-up's own family, which has neither stop nor target and no cap. On 2026-11-29 at 09:57 Central, before any run of this grid had started, I gave each of the two a switch and two distances (off, 40 or 160 ticks; off, 80 or 320) and made the cap one or ten, ten being the reference value: the reference run has three or more entries on 13 of its 583 days with an entry, and never more than four (my count from its trade list, with entries stamped from 17:00 Central counted to the next day). Each size is run twice while its switch is off, and the exit's lookback three times while the MACD exit is off, so most sets repeat another. Reference setup: content/strategy-descriptions/2026-06-11-automated-trading-strategies-4-enhanced/index.md:252."

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `AdxRiseBars` 3 (the largest value tested); `BarMinutes` 22 (the smallest value tested).
- Candidate `s1` (delivered) scored 0.25. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.25. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.09 (the study's final choice on the same days −0.03, the reference set-up −0.01); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.01 (the study's final choice on the same days −0.03, the reference set-up −0.01); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.09 (the study's final choice on the same days −0.11, the reference set-up −0.37); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.38 (the study's final choice on the same days −0.11, the reference set-up −0.37). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1, the same as it to two decimals in 1 and above it in 2.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1 (delivered) | 0.25 | −0.08 / 0.61 | 0.04 / 0.40 |
| s1b | 0.25 | −0.08 / 0.61 | 0.04 / 0.40 |
| reference | −0.29 | 0.03 / −0.41 | −0.46 / −0.30 |

Each candidate's settings where they differ from the reference set-up's (33-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: bar period 22 minutes; `UseMACDExit` off; `UseMaxDailyTrades` on; `UseSessionFilter` on; `SessionStartTime` 17:00:00; `SessionEndTime` 22:00:00; `StopLossTicks` 40 on NQ and 8 on ES; `TakeProfitTicks` 80 on NQ and 16 on ES; `UseTrailingStop` on; `TrailActivationTicks` 30 on NQ and 6 on ES; `TrailStepTicks` 10 on NQ and 2 on ES; `AdxRiseBars` 3; `ExitCrossoverBars` 2.
- `s1b`: bar period 22 minutes; `UseMACDExit` off; `UseMaxDailyTrades` on; `UseSessionFilter` on; `SessionStartTime` 17:00:00; `SessionEndTime` 22:00:00; `StopLossTicks` 40 on NQ and 8 on ES; `TakeProfitTicks` 320 on NQ and 64 on ES; `UseTrailingStop` on; `TrailActivationTicks` 30 on NQ and 6 on ES; `TrailStepTicks` 10 on NQ and 2 on ES; `AdxRiseBars` 3; `ExitCrossoverBars` 2.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | −$0.2 | −0.01 | −0.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | NQ | half impact | −$0.2 | −0.01 | −0.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MNQ | main | −$0.5 | −0.13 | −3.6 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MNQ | half impact | −$0.5 | −0.13 | −3.6 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | ES | main | −$4 | −0.20 | −1.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | ES | half impact | −$4 | −0.20 | −1.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MES | main | −$0.3 | −0.14 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MES | half impact | −$0.3 | −0.14 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |


### Strategy 133: `Strategy133Optimized`

**Delivered: the reference set-up. No candidate taken to the final comparison beat it.** The best one (`s1`) scores −5.26 against −4.17 for the reference set-up: on NQ −3.66 over the whole history and −3.00 for 2024-26 (reference set-up: −4.56 and −5.31), on ES −6.96 and −7.42 (−3.22 and −3.60).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of a bar: long when the bar's low is at or below the lower Bollinger band (20 bars, `BollingerStdDev` 1.5) plus `LimitOffsetTicks` (4 on NQ; the grids use 1 on ES) ticks, short when its high is at or above the upper band minus that offset; a bar on which both tests pass, or neither, gives no signal. Nothing limits how far beyond the band the low or the high may reach, and the close need not come back inside the band. The class also has a test on the width of the bands; the reference set-up switches it off (`IceThresholdPct` 100, equal to the bypass value), and the grid leaves it off. An entry needs more than the signal: 118 bars behind it, no open position, and a bar that closes inside the trading window, 21:45 to midnight Central in the reference set-up (both ends included; `FlattenTime`, 15:00, cuts a window short only when it lies inside it, which it does not here). The reference set-up has no cap on entries or on losses a day. One more rule applies in back-tests and live alike: on the bar after a middle-band exit was signalled, an opposite signal on a bar that traded beyond the closed trade's target keeps entries to the closed trade's side until the next entry, a bar outside the window or a new session. The order is a market order for one contract sent at that close, with a stop `StopOffsetTicks` (16) ticks away and a target `Target1Pct` (40) ticks away (the setting is in ticks, whatever its name). A trade ends at its stop, at its target, by the middle-band exit (`UseMidBandExit` on: at a bar close inside the window, a long whose close is at or above the middle band is closed at market, a short whose close is at or below it), at the first bar that closes outside the window, or at the session's close.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (2,802 trades; NQ, 27-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy133Indep_NQ` and `par2_Strategy133Optimized_NQ`).

*Size:* The class setting `OrderQuantity` (default 1) is the number of contracts of every entry.

The class's defaults are the reference set-up (27-minute bars).

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,784 | −0.6 | 7.2 | −7.8 | −$53 | $172 | −4.90 | −5.44 | −$66 | $108,461 | −5.31 / −6.97 | −7.42 |
| Reference set-up | MNQ | 2,703 | −0.6 | 9.0 | −9.6 | −$7 | $18 | −5.86 | −6.66 | −$8 | $12,927 | −6.23 / −8.45 | −7.60 |
| Reference set-up | ES | 1,948 | −0.6 | 2.4 | −3.0 | −$36 | $206 | −2.79 | −3.48 | −$52 | $74,034 | −2.89 / −3.97 | −3.79 |
| Reference set-up | MES | 1,212 | −1.6 | 3.7 | −5.3 | −$6 | $22 | −4.60 | −4.94 | −$8 | $8,063 | −4.68 / −6.24 | −5.51 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$9,946 (−5.0) | −$12,276 (−4.1) | −$13,335 (−4.7) | −$14,429 (−5.3) | −$8,732 (−3.9) | −$13,175 (−4.8) | −$14,935 (−5.0) | −$21,276 (−6.5) |
| Reference set-up | MNQ | −$636 (−5.0) | −$1,705 (−5.5) | −$1,581 (−5.6) | −$1,486 (−5.4) | −$1,247 (−5.3) | −$1,707 (−5.8) | −$1,867 (−5.8) | −$2,697 (−8.5) |
| Reference set-up | ES | −$5,534 (−3.3) | −$7,102 (−1.6) | −$7,725 (−2.5) | −$8,265 (−2.6) | −$6,612 (−3.6) | −$5,461 (−2.0) | −$12,384 (−3.7) | −$20,510 (−4.6) |
| Reference set-up | MES |  |  | $0 (n/a) | −$1,409 (−4.0) | −$971 (−5.3) | −$925 (−3.4) | −$1,992 (−5.6) | −$2,766 (−5.9) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,802 | 6 | 42 | 0 | $0 / −$8,730 | 2020: $2,580 / −$8,730 |
| Reference set-up | ES | 1,962 | 54 | 135 | 0 | $0 / −$14,950 | 2020: $2,112 / −$14,950 |

**How the settings were chosen** (study `ATS_133_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 18, 27 and 42 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 5,832 settings combinations per instrument (5,832 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 236 of 5,832 combinations (4.05%) ended with a net profit. The median Sharpe was −5.65. For the study's choice, Sharpe was 0.49 (1.81 since 2024), with $5/day, 2,520 trades and 0.8 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.08 (range-normalized −0.25, 90% bootstrap interval −0.94 to 0.41), −$1/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.40 (range-normalized −0.07, 90% bootstrap interval −0.82 to 0.65), $5/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,832 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 0 of 5,832 combinations (0.00%) ended with a net profit. The median Sharpe was −11.54. For the study's choice, Sharpe was −1.64 (−1.21 since 2024), with −$10/day, 2,561 trades and −0.6 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.78 (range-normalized −1.93, 90% bootstrap interval −2.74 to −1.20), −$11/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.78 (range-normalized −1.93, 90% bootstrap interval −2.74 to −1.20), −$11/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,832 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.00. The median out-of-sample percentile of the settings chosen in sample was 99% across those splits.

*Repeated results.* The 11,664 sets of this grid, counted over both instruments and every bar period, returned 5,894 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `FlattenTime` (the same result in 2,157 of the 5,832 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The 27-minute book bar sits between 18 and 42 minutes. The July 21:45–00:00 reference is one of nine clock pairs covering morning, afternoon and overnight. Compare noon and 15:00 cutoffs, applied only when inside the window. Stops and targets span half to one-and-a-half times the NQ default. Target1Pct is a distance in ticks. ES uses roughly one fifth of NQ's entry and bracket distances, rounded to whole ticks using an arithmetic stop grid. Test the mid-band exit on/off and unlimited, three or six entries per session. MaxDailyLoss stays disabled. Bollinger deviation tests a narrower 1.2 versus the reference 1.5. IceBypassThresholdPct keeps the replica's 100% shortcut. Unsupported filters and runner trailing remain disabled, with ReentryBars fixed at two. Reference setup: strategies/strategy-133.md:39."

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `StopOffsetTicks` 8 (the smallest value tested); `Target1Pct` 60 (the largest value tested); `TradingEndTime` 1600 (the largest value tested); `BarMinutes` 42 (the largest value tested).
- Candidate `s1` scored −5.26. It is the study's choice over the whole grid.
- Candidate `s1b` scored −5.26. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1c` scored −5.26. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.25 (the study's final choice on the same days 0.88, the reference set-up −4.50); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.07 (the study's final choice on the same days 0.88, the reference set-up −4.50); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −1.93 (the study's final choice on the same days −1.54, the reference set-up −7.88); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.93 (the study's final choice on the same days −1.54, the reference set-up −7.88). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| reference (delivered) | −4.17 | −4.56 / −5.31 | −3.22 / −3.60 |
| s1 | −5.26 | −3.66 / −3.00 | −6.96 / −7.42 |
| s1b | −5.26 | −3.66 / −3.00 | −6.96 / −7.42 |
| s1c | −5.26 | −3.66 / −3.00 | −6.96 / −7.42 |

Each candidate's settings where they differ from the reference set-up's (27-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: bar period 42 minutes; `TradingStartTime` 1345; `TradingEndTime` 1600; `LimitOffsetTicks` 4 on NQ and 1 on ES; `StopOffsetTicks` 8 on NQ and 2 on ES; `Target1Pct` 60 on NQ and 12 on ES.
- `s1b`: bar period 42 minutes; `TradingStartTime` 1345; `LimitOffsetTicks` 4 on NQ and 1 on ES; `StopOffsetTicks` 8 on NQ and 2 on ES; `Target1Pct` 60 on NQ and 12 on ES; `MaxDailyTrades` 6.
- `s1c`: bar period 42 minutes; `TradingStartTime` 1345; `TradingEndTime` 800; `LimitOffsetTicks` 4 on NQ and 1 on ES; `StopOffsetTicks` 8 on NQ and 2 on ES; `Target1Pct` 60 on NQ and 12 on ES; `MaxDailyTrades` 3.

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **NQ and MNQ: candidate `s1`** scores −4.04 against −5.41 for the delivered settings: NQ −$34 a day, Sharpe −3.89 (delivered −$53, −4.90); MNQ −$5 a day, Sharpe −5.43 (delivered −$7, −5.86). To run it there: 42-minute bars, and set `TradingStartTime` = 1345, `TradingEndTime` = 1600, `StopOffsetTicks` = 8, `Target1Pct` = 60 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | main | −$53 | −4.90 | −3.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Reference set-up | NQ | half impact | −$53 | −4.90 | −3.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Reference set-up | MNQ | main | −$7 | −5.86 | −4.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Reference set-up | MNQ | half impact | −$7 | −5.86 | −4.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Reference set-up | ES | main | −$36 | −2.79 | −1.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Reference set-up | ES | half impact | −$36 | −2.79 | −1.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Reference set-up | MES | main | −$6 | −4.60 | −2.7 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Reference set-up | MES | half impact | −$6 | −4.60 | −2.7 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |


### Strategy 101v2: `Strategy101v2Optimized`

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores −0.21 against −0.46 for the reference set-up: on NQ −0.10 over the whole history and −0.75 for 2024-26 (reference set-up: −0.59 and −0.87), on ES −0.05 and 0.06 (−0.26 and −0.13). **Its final score is not above zero.** The score is the average of four risk-adjusted figures (NQ and ES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$9,995 on NQ and −$6,669 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.02 on NQ and 0.04 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.02 and 0.08 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of a bar: long when EMA(8) is above EMA(21) and EMA(21) above EMA(55), all on closes, the close is above VWAP (the author's open `VWAPx` indicator) and above the close of the bar before (`MomentumLookbackBars` 1), RSI (14, `RsiSmooth` 1) is above `LongRsiLower` (40) and below `LongRsiUpper` (70), and the bar's volume is above `VolumeThreshold` (1.2) times the volume of the bar before (`VolumeLookbackBars` 1); short when the three averages are stacked the other way, the close is below VWAP and below the close before, RSI is above `ShortRsiLower` (30) and below `ShortRsiUpper` (60), with the same volume test. Every one of these comparisons is strict. An entry needs more than the signal: 60 bars behind it, no open position (the class never reverses), a bar that closes between 09:30:00 and 15:50:00 Central, both ends included, and `MinTimeBetweenTrades` (15) minutes since the last entry was sent, which bars of an hour or more always give. The order is a market order for one contract sent at that close, with a stop `RiskPerTradePoints` (10) points from that close and a target `RewardToRiskRatio` (2) times as far, 20 points. At each later close inside the entry hours the class looks at the open trade: once the close is `TrailingStopTrigger` (1) times the risk, 10 points, or more beyond the fill price, the stop moves to the fill price; from then on, whenever the close is more than that distance beyond the fill price, the stop moves to `TrailingStopDistance` (0.75) times the risk, 7.5 points, behind the close, and only ever towards the price. A trade ends at its stop, at its target or at the session's close, for which the class asks ten minutes early (433, 269 and 139 of the reference run's 841 trades).

**The class has five halts, and in a back-test only one of them acts.** Before anything else at each close it stops entering, and closes an open trade, when `MaxDailyTrades` (4) entries have been sent on the calendar date, when the date's realized loss is `DailyLossLimit` ($600) or more, when `MaxConsecutiveLosses` (3) trades in a row have lost on the date, when the realized result is `TrailingDrawdownLimit` ($2,000) or more under its peak, or when the date's realized profit is above `ConsistencyTarget` (40) percent of a positive realized total. The cap on entries works: the class counts an entry when it sends the order. The reference run never reaches it (no date has more than three entries). The other four read realized results that the class updates in one place only, a branch of `OnExecutionUpdate` that runs when the execution's side is reported as Flat, and NinjaTrader's help guide gives that argument two possible values, Long and Short. So those results stay at zero. Two probe runs, laid out before they ran, confirm it for three of the four: the reference set-up with the drawdown limit at $500, and with the daily limit at $200 and the losing-streak limit at 2, each returned the reference run's trade list byte for byte, although that list has 826 entries after its realized result is $500 under its peak, 65 entries after a day's loss of $200 and one entry after two straight losses on its day; about the consistency test the list cannot speak. The author's protected build shows the same thing where its trade lists can show it: over 2023 to 2026 on NQ it keeps entering with its realized result $5,680 under its peak on 90-minute bars and $12,550 on 30-minute bars, which is more than the largest value the author's post gives the limit ($10,000), where the post says the halts work the same in a back-test and live. Whether they act in real time is not tested. The note written before the probe runs, and the result with its sources, are `evidence/studies/ATS_101v2_halt_design.md` and `evidence/studies/ATS_101v2_halt_result.md`.

The grid varies the entry hours (from 07:30 or 09:30 to 13:50 or 15:50 Central), the stop (10 or 25 points on NQ; held at 5 points on ES, the smallest value the setting takes), the target (1, 2 or 3 times the stop), the two trailing settings, `LongRsiLower` (25, 40, 55) and `ShortRsiUpper` (45, 60, 75), on bars of 60, 90 and 120 minutes. The grid first laid out also gave `DailyLossLimit` two values; it came out before the grid ran, when the probe runs had shown that the limit does not act (decisions, item 8).

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (841 trades; NQ, 90-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy101v2Indep_NQ` and `par2_Strategy101v2Optimized_NQ`).

*Size:* Entries are sent with NinjaTrader's own `DefaultQuantity` property of the strategy, which the class sets to 1; the class has no size setting of its own.

*Needs:* the indicator `VWAPx.cs` of [optimized-originals/indicators](../optimized-originals/indicators/VWAPx.cs) compiled in the platform: the author's open indicator, its class renamed from `VWAP` to `VWAPx` and nothing else changed. The study's runs read the indicator by the name `VWAP`, which on the test machine belongs to the keyed package; six of them repeated with the open one (these settings on the four markets, the reference set-up on NQ and ES) have the same trade lists, 3,805 trades.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| `SessionEndHour` | 15 | 13 | 13 |
| `LongRsiLower` | 40 | 55 | 55 |
| `RiskPerTradePoints` | 10 | 10 | 5 |
| `RewardToRiskRatio` | 2 | 3 | 3 |
| `TrailingStopDistance` | 0.75 | 1.25 | 1.25 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 836 | 0.3 | 5.2 | −4.9 | −$10 | $174 | −0.91 | −1.05 | −$12 | $22,999 | −1.37 / −2.36 | −2.20 |
| Reference set-up | MNQ | 650 | −0.3 | 7.4 | −7.7 | −$1 | $17 | −1.24 | −0.89 | −$1 | $2,700 | −1.68 / −2.89 | −2.26 |
| Reference set-up | ES | 1,016 | 0.6 | 2.1 | −1.4 | −$9 | $372 | −0.38 | −0.65 | −$16 | $22,104 | −0.49 / −0.94 | −0.69 |
| Reference set-up | MES | 486 | 0.2 | 3.1 | −2.8 | −$1 | $38 | −0.56 | −0.68 | −$2 | $2,020 | −0.68 / −1.25 | −0.89 |
| **Delivered** | NQ | 521 | 0.8 | 4.7 | −3.8 | −$5 | $179 | −0.44 | −0.85 | −$10 | $17,053 | −0.85 / −1.67 | −1.32 |
| **Delivered** | MNQ | 500 | −1.7 | 7.2 | −8.9 | −$1 | $18 | −1.02 | −1.09 | −$1 | $2,520 | −1.44 / −2.49 | −1.82 |
| **Delivered** | ES | 562 | 1.0 | 1.9 | −0.9 | −$3 | $224 | −0.23 | −0.46 | −$6 | $9,870 | −0.41 / −0.95 | −0.59 |
| **Delivered** | MES | 343 | 0.5 | 3.0 | −2.5 | −$1 | $22 | −0.61 | −0.66 | −$1 | $1,305 | −0.82 / −1.58 | −1.02 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | $2,178 (0.8) | −$3,801 (−1.2) | −$508 (−0.2) | −$2,458 (−0.9) | −$6,746 (−2.7) | −$6,664 (−2.5) | $441 (0.1) | −$2,822 (−1.0) |
| Reference set-up | MNQ | $51 (0.3) | −$311 (−1.0) | −$215 (−0.8) | −$488 (−1.8) | −$828 (−3.7) | −$486 (−1.8) | −$56 (−0.2) | −$180 (−0.7) |
| Reference set-up | ES | −$4,820 (−1.3) | $2,200 (0.3) | −$2,229 (−0.4) | $3,892 (0.5) | −$5,675 (−1.0) | $1,218 (0.2) | $3,325 (0.5) | −$16,124 (−3.3) |
| Reference set-up | MES |  |  | −$53 (−3.4) | −$12 (−0.0) | −$460 (−0.8) | $58 (0.1) | $184 (0.3) | −$1,444 (−2.9) |
| **Delivered** | NQ | $4,115 (1.5) | −$1,213 (−0.4) | $399 (0.1) | −$2,414 (−0.8) | −$3,672 (−1.4) | −$5,841 (−2.3) | −$839 (−0.3) | −$528 (−0.2) |
| **Delivered** | MNQ | $71 (0.4) | −$224 (−0.7) | −$153 (−0.5) | −$414 (−1.4) | −$578 (−2.3) | −$523 (−1.9) | −$196 (−0.7) | −$210 (−0.7) |
| **Delivered** | ES | −$5,147 (−2.0) | $1,478 (0.3) | $3,529 (0.9) | $629 (0.2) | −$2,399 (−0.7) | $1,759 (0.5) | −$1,031 (−0.3) | −$5,488 (−1.9) |
| **Delivered** | MES |  |  | −$28 (−3.4) | −$126 (−0.3) | −$258 (−0.8) | $253 (0.7) | −$160 (−0.4) | −$773 (−2.7) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 841 | 4 | 29 | 0 | $0 / $1,535 | 2019: $4,660 / $1,535 |
| Reference set-up | ES | 1,025 | 29 | 299 | 0 | $0 / $8,212 | 2022: $7,275 / $8,212 |
| **Delivered** | NQ | 525 | 3 | 31 | 0 | $0 / $2,980 | 2019: $5,900 / $2,980 |
| **Delivered** | ES | 566 | 18 | 177 | 0 | $0 / $7,850 | 2021: $5,425 / $7,850 |

**How the settings were chosen** (study `ATS_101v2_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 60, 90 and 120 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 2,592 settings combinations per instrument (2,592 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 478 of 2,592 combinations (18.44%) ended with a net profit. The median Sharpe was −0.36. For the study's choice, Sharpe was 0.70 (1.18 since 2024), with $8/day, 525 trades and 6.4 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.04 (range-normalized −0.06, 90% bootstrap interval −0.75 to 0.59), −$1/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.16 (range-normalized 0.02, 90% bootstrap interval −0.67 to 0.65), $5/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 2,592 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 0 of 2,592 combinations (0.00%) ended with a net profit. The median Sharpe was −0.88. For the study's choice, Sharpe was −0.20 (−0.11 since 2024), with −$3/day, 566 trades and −0.8 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.19 (range-normalized −0.08, 90% bootstrap interval −0.76 to 0.61), −$4/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.02 (range-normalized 0.04, 90% bootstrap interval −0.65 to 0.73), −$0.5/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 2,592 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.13. The median out-of-sample percentile of the settings chosen in sample was 80% across those splits.

*Repeated results.* The 3,888 sets of this grid, counted over both instruments and every bar period, returned 1,312 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `TrailingStopDistance` (the same result in 627 of the 1,944 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The author used the defaults and selected 90-minute bars (May 12 post, line 61). The strategy fixes DefaultQuantity at one and needs the open VWAPx indicator. The inclusive Central gate controls both new entries and trailing-stop updates. Test 07:30 or 09:30 through 13:50 or 15:50, and 60, 90 and 120 minutes for bar-close sensitivity. The new endpoint minutes and seconds retain the replica's precision. Compare 10 and 25 points of NQ risk against one, two or three units of reward. One fifth of those distances clips to the five-point minimum on ES. Try breakeven after half or all of the initial risk, with trails of 0.75 or 1.25 times risk. The daily loss limit stays at the reference $600 and the trailing drawdown at the reference $2,000. Neither acts in a back-test of this class, and neither do the losing-streak and consistency tests: the class updates the realized results they read only for an execution whose side NinjaTrader reports as Flat, and NinjaTrader reports Long or Short. Two probe runs on 2026-11-29 at 09:00 Central, with those limits tightened, returned the reference run's trade list byte for byte. The grid first laid out gave DailyLossLimit two values ($400 and $600 on NQ, $250 and $500 on ES), which would have run every other combination twice; I took it out on 2026-11-29 at 09:10 Central, before any run of this grid had started. Test the long RSI floor and short RSI ceiling ±15 points around 40/60, keeping both RSI bands open. The other RSI bounds, RSI smoothing and the price and volume confirmation lags stay at replica defaults to leave room for session and exit combinations. Reference setup: content/strategy-descriptions/2026-05-12-strategy-101v2-using-ai-to-develop/index.md:59."

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `LongRsiLower` 55 (the largest value tested); `RewardToRiskRatio` 3 (the largest value tested).
- Candidate `s1` (delivered) scored −0.21. It is the study's choice over the whole grid. The choice of the grid's cash-hours sets is this same set, so candidate `s1c` is this candidate and has no run of its own.
- Candidate `s1b` scored −0.24. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.06 (the study's final choice on the same days 0.02, the reference set-up −0.03); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.02 (the study's final choice on the same days 0.02, the reference set-up −0.03); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.08 (the study's final choice on the same days 0.08, the reference set-up −0.86); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.04 (the study's final choice on the same days 0.08, the reference set-up −0.86). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1 (delivered) | −0.21 | −0.10 / −0.75 | −0.05 / 0.06 |
| s1b | −0.24 | −0.24 / −0.62 | −0.06 / −0.03 |
| reference | −0.46 | −0.59 / −0.87 | −0.26 / −0.13 |

Each candidate's settings where they differ from the reference set-up's (90-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: `SessionEndHour` 13; `LongRsiLower` 55; `RiskPerTradePoints` 10 on NQ and 5 on ES; `RewardToRiskRatio` 3; `TrailingStopDistance` 1.25.
- `s1b`: `SessionEndHour` 13; `ShortRsiUpper` 45; `RiskPerTradePoints` 10 on NQ and 5 on ES; `RewardToRiskRatio` 3; `TrailingStopDistance` 1.25.
- `s1c` has no run of its own: its study chose the set that `s1` is.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | −$5 | −0.44 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 4 |
| Delivered | NQ | half impact | −$5 | −0.44 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 4 |
| Delivered | MNQ | main | −$1 | −1.02 | −4.5 | $0 | 0 | n/a | n/a | 0 | 0 | 2 |
| Delivered | MNQ | half impact | −$1 | −1.02 | −4.5 | $0 | 0 | n/a | n/a | 0 | 0 | 2 |
| Delivered | ES | main | −$3 | −0.23 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 9 |
| Delivered | ES | half impact | −$3 | −0.23 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 9 |
| Delivered | MES | main | −$1 | −0.61 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 7 |
| Delivered | MES | half impact | −$1 | −0.61 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 7 |


### Strategy 120a Enhanced (July): `Strategy120aEnhOptimized`

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.39 against 0.14 for the reference set-up: on NQ 0.34 over the whole history and 0.73 for 2024-26 (reference set-up: 0.23 and 0.23), on ES 0.09 and 0.42 (0.02 and 0.07). **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$31,303 together and 2023 to 2026 net $160,357. **On MNQ this candidate earned its result in the later years:** 2019 to 2022 net −$4,211 together and 2023 to 2026 net $13,948. **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$2,142 together and 2024 to 2026 net $3,436. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.11 on NQ and −0.08 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.20 and −0.06 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal is a clock time, not a pattern. The class buys once a day, at the close of the bar that carries the clock past `EntryHour`:`EntryMinute` (08:30:00 Central): the bar closes at or after that time, and the bar before it closed earlier than that time on the same calendar date. On the reference set-up's 60-minute bars that is the bar that closes at 09:00 Central, and the order fills at the open of the next bar, 09:00 Central, half an hour after the cash open the entry time names; every one of the reference run's 2,028 entries is stamped on that bar. The class takes longs only, needs no open position and enters at most once per calendar date. The order is a market order for one contract, with a stop `StopAtrMult` (4) times ATR(`AtrPeriod` 14) under the signal bar's close and a target `TargetAtrMult` (1.5) times that ATR above it, both rounded to a tick and left where they are for the life of the trade. A trade ends at its stop, at its target or at the session's close (265, 1,092 and 671 of the reference run's trades), so none is held past the day's close. `FallbackStopTicks` and `FallbackTargetTicks` replace the two ATR distances only for an entry made in the first `AtrPeriod` bars of a run. The class never reads `MaxBarsInTrade`, `EnableShort`, `EnableRegimeFilter` or `RegimeEmaPeriod`: the replica keeps them so that its panel matches the author's. The grid varies the entry hour (07:30, 08:30 or 09:30 Central), the ATR period (8, 14, 20), the stop (2 to 6 times ATR) and the target (0.75, 1.5 or 2.25 times ATR), on bars of 40, 60, 80 and 100 minutes. On another bar period the entry falls at another time of day, the first bar close at or after the entry time, so the bar period moves the entry as well as the ATR.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (2,028 trades; NQ, 60-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy120aEnhIndep_NQ` and `par2_Strategy120aEnhOptimized_NQ`).

*Size:* Entries are sent without a quantity, so the platform's default quantity for the strategy applies; the class has no size setting of its own.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| `AtrPeriod` | 14 | 8 | 8 |
| `TargetAtrMult` | 1.5 | 2.25 | 2.25 |
| `FallbackStopTicks` | 640 | 640 | 128 |
| `FallbackTargetTicks` | 240 | 240 | 48 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,007 | 10.1 | 3.2 | 6.9 | $34 | $2,427 | 0.22 | 0.29 | $56 | $88,712 | 0.20 / 0.11 | 0.05 |
| Reference set-up | MNQ | 1,921 | 8.2 | 5.5 | 2.7 | $1 | $248 | 0.08 | 0.14 | $3 | $8,829 | 0.06 / −0.08 | −0.07 |
| Reference set-up | ES | 2,009 | 2.5 | 1.4 | 1.1 | $13 | $1,342 | 0.16 | 0.18 | $18 | $56,812 | 0.14 / −0.02 | 0.03 |
| Reference set-up | MES | 1,251 | 1.1 | 2.5 | −1.4 | −$2 | $148 | −0.18 | 0.05 | $0.5 | $4,131 | −0.21 / −0.46 | −0.34 |
| **Delivered** | NQ | 2,007 | 16.9 | 4.0 | 12.9 | $63 | $2,757 | 0.37 | 0.73 | $161 | $100,904 | 0.34 / 0.26 | 0.19 |
| **Delivered** | MNQ | 1,921 | 16.4 | 6.3 | 10.1 | $5 | $281 | 0.28 | 0.59 | $13 | $10,571 | 0.26 / 0.13 | 0.12 |
| **Delivered** | ES | 2,009 | 3.7 | 1.7 | 2.0 | $25 | $1,531 | 0.26 | 0.53 | $58 | $34,444 | 0.23 / 0.08 | 0.13 |
| **Delivered** | MES | 1,251 | 3.6 | 2.7 | 0.8 | $1 | $169 | 0.10 | 0.42 | $5 | $3,017 | 0.07 / −0.17 | −0.06 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | $10,677 (0.9) | $37,885 (1.1) | −$11,380 (−0.4) | −$37,311 (−0.8) | $27,747 (1.0) | $7,663 (0.2) | $34,527 (0.7) | −$864 (−0.0) |
| Reference set-up | MNQ | −$166 (−0.2) | $3,641 (1.1) | −$1,452 (−0.5) | −$3,548 (−0.8) | $1,993 (0.7) | $310 (0.1) | $3,042 (0.6) | −$1,262 (−0.2) |
| Reference set-up | ES | $8,009 (0.9) | $32,635 (1.4) | −$3,528 (−0.2) | −$34,287 (−1.2) | $11,495 (0.8) | −$2,551 (−0.1) | $11,080 (0.4) | $4,530 (0.2) |
| Reference set-up | MES |  |  | −$130 (−4.3) | −$3,513 (−1.2) | $1,114 (0.7) | −$719 (−0.4) | $944 (0.3) | $129 (0.1) |
| **Delivered** | NQ | $2,931 (0.2) | $42,105 (1.1) | −$13,492 (−0.4) | −$62,848 (−1.2) | $41,054 (1.3) | $40,873 (1.0) | $53,663 (0.9) | $24,767 (0.4) |
| **Delivered** | MNQ | −$172 (−0.2) | $4,008 (1.0) | −$1,646 (−0.5) | −$6,400 (−1.2) | $4,252 (1.4) | $3,485 (0.8) | $4,954 (0.9) | $1,258 (0.2) |
| **Delivered** | ES | $5,061 (0.5) | $21,933 (0.8) | −$8,279 (−0.5) | −$18,922 (−0.6) | $7,195 (0.4) | $10,142 (0.5) | $28,507 (0.9) | $4,731 (0.2) |
| **Delivered** | MES |  |  | −$130 (−4.3) | −$2,149 (−0.7) | $138 (0.1) | $533 (0.2) | $2,557 (0.8) | $346 (0.1) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,028 | 179 | 419 | 0 | $0 / $105,465 | 2020: $41,450 / $105,465 |
| Reference set-up | ES | 2,030 | 201 | 419 | 0 | $0 / $66,600 | 2020: $36,662 / $66,600 |
| **Delivered** | NQ | 2,028 | 378 | 419 | 0 | $0 / $175,710 | 2025: $57,930 / $175,710 |
| **Delivered** | ES | 2,030 | 359 | 419 | 0 | $0 / $97,150 | 2025: $33,138 / $97,150 |

**How the settings were chosen** (study `ATS_120aEnhJuly_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 40, 60, 80 and 100 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 540 settings combinations per instrument (540 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 351 of 540 combinations (65.00%) ended with a net profit. The median Sharpe was 0.09. For the study's choice, Sharpe was 0.41 (0.74 since 2024), with $71/day, 2,028 trades and 14.2 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.26 (range-normalized −0.39, 90% bootstrap interval −0.96 to 0.25), −$42/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.11 (range-normalized 0.11, 90% bootstrap interval −0.53 to 0.78), $18/day over 1,518 days.
  - The deflated Sharpe ratio is 0.13. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 540 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 283 of 540 combinations (52.41%) ended with a net profit. The median Sharpe was 0.02. For the study's choice, Sharpe was 0.30 (0.53 since 2024), with $29/day, 2,030 trades and 2.4 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.06 (range-normalized −0.17, 90% bootstrap interval −0.84 to 0.49), −$6/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.00 (range-normalized −0.08, 90% bootstrap interval −0.73 to 0.58), $0.1/day over 1,518 days.
  - The deflated Sharpe ratio is 0.03. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 540 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.44. The median out-of-sample percentile of the settings chosen in sample was 53% across those splits.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The July roster lists 60-minute bars and an all-session schedule. The Enhanced panel supplies the entry clock and brackets (Strategy120aEnhIndep.md, lines 41–48). The same-date clock crossing and long-only rule stay in effect. Short and regime switches stay off, MaxBarsInTrade is inactive, and the strategy sets DefaultQuantity to one. Test 07:30, 08:30 and 09:30 CT around the 08:30 cash-open reference. The new EntrySecond stays at zero on minute bars. Compare 40 to 100 minutes in 20-minute steps and ATR periods of 8, 14 and 20 bars. Stops span two to six ATR and targets span half to one and a half times the reference 1.5 ATR. The two fallback tick distances stay at their reference values on NQ and at one fifth of them on ES: the class uses them only for an entry made before ATR has its first value, which is the first AtrPeriod bars of a run. The grid first laid out gave each of them three values (half, all and one and a half times the reference), which would have run every other combination nine times; I took them out on 2026-11-29 at 08:46 Central, before any run of this grid had started. There is no dollar gate. Reference setup: downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:65."

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `AtrPeriod` 8 (the smallest value tested); `TargetAtrMult` 2.25 (the largest value tested).
- Candidate `s1` (delivered) scored 0.39. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.31. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1c` scored 0.06. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.39 (the study's final choice on the same days 0.20, the reference set-up −0.06); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.11 (the study's final choice on the same days 0.20, the reference set-up −0.06); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.17 (the study's final choice on the same days −0.06, the reference set-up −0.27); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.08 (the study's final choice on the same days −0.06, the reference set-up −0.27). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1 and above it in 3.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1 (delivered) | 0.39 | 0.34 / 0.73 | 0.09 / 0.42 |
| s1b | 0.31 | 0.38 / 0.47 | 0.00 / 0.37 |
| reference | 0.14 | 0.23 / 0.23 | 0.02 / 0.07 |
| s1c | 0.06 | 0.01 / 0.62 | −0.47 / 0.06 |

Each candidate's settings where they differ from the reference set-up's (60-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: `AtrPeriod` 8; `TargetAtrMult` 2.25; `FallbackStopTicks` 640 on NQ and 128 on ES; `FallbackTargetTicks` 240 on NQ and 48 on ES.
- `s1b`: `StopAtrMult` 3; `TargetAtrMult` 2.25; `FallbackStopTicks` 640 on NQ and 128 on ES; `FallbackTargetTicks` 240 on NQ and 48 on ES.
- `s1c`: bar period 40 minutes; `StopAtrMult` 3; `TargetAtrMult` 0.75; `EntryHour` 7; `FallbackStopTicks` 640 on NQ and 128 on ES; `FallbackTargetTicks` 240 on NQ and 48 on ES.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $63 | 0.37 | 6.4 | $203 | 7 | 0.17 | $3,868,390 | 1 | 4 | 0 |
| Delivered | NQ | half impact | $63 | 0.37 | 6.4 | $490 | 19 | 0.15 | $10,487,260 | 2 | 8 | 0 |
| Delivered | MNQ | main | $5 | 0.28 | 5.1 | $13 | 6 | 0.12 | $338,061 | 1 | 3 | 0 |
| Delivered | MNQ | half impact | $5 | 0.28 | 5.1 | $31 | 16 | 0.11 | $901,239 | 2 | 6 | 0 |
| Delivered | ES | main | $25 | 0.26 | 1.0 | $100 | 10 | 0.10 | $3,067,762 | 1 | 4 | 2 |
| Delivered | ES | half impact | $25 | 0.26 | 1.0 | $281 | 30 | 0.10 | $9,203,869 | 2 | 11 | 2 |
| Delivered | MES | main | $1 | 0.10 | 0.4 | $1 | 2 | 0.06 | $67,535 | 1 | 1 | 0 |
| Delivered | MES | half impact | $1 | 0.10 | 0.4 | $2 | 4 | 0.05 | $135,083 | 1 | 2 | 0 |


### Strategy 3 Enhanced (February): `Strategy3EnhancedOptimized`

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores −0.44 against −2.20 for the reference set-up: on NQ −0.28 over the whole history and 0.55 for 2024-26 (reference set-up: −3.00 and −4.05), on ES −1.07 and −0.94 (−0.89 and −0.85). **Its final score is not above zero.** The score is the average of four risk-adjusted figures (NQ and ES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$29,153 on NQ and −$84,128 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.89 on NQ and −1.81 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.82 and −1.25 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of every bar: long when PFE (polarized fractal efficiency of closes, `PFEPeriod` 14, `PFESmoothing` 10) is higher than at the bar before, short when it is equal or lower. There is no bar without a signal; the clock decides which signals the class may act on. With `UseSessionFilter` on, a bar that closes from 02:00 Central (`SessionStartTime`) may open longs only, from 04:00 (`FirstShortStartTime`) shorts only, from 08:30 (`BothDirectionsStartTime`) either, from 12:00 (`SecondLongStartTime`) longs only, from 14:00 (`SecondShortStartTime`) shorts only, and from 16:00 (`SessionEndTime`) to 02:00 nothing; each start is included and each end is not. An entry needs more than an allowed signal: 20 bars behind it, no position already on that side, fewer than `MaxDailyTrades` (20) entries filled on the calendar date, and the trades closed on that date not yet at a loss of `DailyLossLimit` ($1,000) or more together. Once that loss is reached the class sends no entry for the rest of the date; an open trade stays with its stop and its target. The class reads closed trades from NinjaTrader's own list, so this limit acts in a back-test. The order is a market order for one contract sent at that close, with a stop `StopLossTicks` (40) ticks and a target `TakeProfitTicks` (80) ticks from the fill; against a position on the other side it reverses it. A trade ends at its stop, at its target, by such a reversal or at the session's close (6,631, 3,630, 67 and 205 of the reference run's 10,533 trades). After a stop or a target the class is flat and the next allowed signal enters again, so one day brings several entries: 5.2 on average in the reference run, nine at the most, never the 20 of the cap. **Of the reference run's trades, 95.7% begin and end on one 88-minute bar**, where a back-test with Standard fills cannot know whether the stop or the target came first; that is the reason the final runs fill on one-minute bars, and it is why this strategy's grid figures deserve less trust than most. Two rules differ between a back-test and real time. The pause after `WinStreakPauseAfter` (3) winning trades in a row (`UseWinStreakPause`) counts winners in real time only, so no back-test here includes it. And in a back-test only, after a bar on which a reversal closed one trade, the trade it opened was stopped on that same bar and the bar traded beyond the closed trade's target, the class skips entries on the side of that bar's signal until it next enters or the date changes; the replica has this rule because the keyed build's back-test trade lists show it, and its cause inside NinjaTrader's order handling is not known (`independent-strategies/Strategy3EnhancedIndep.md`). The class never reads the settings of its four regime filters (volatility expansion, thin air, trend compression, stop cascade) or its chart switches. The grid varies the stop (40, 80 or 120 ticks on NQ), the target (80 or 160), the cap on entries (3 or 20), the daily loss limit ($500 or $1,000 on NQ) and each of the six clock times (its reference value or one hour away from it), on bars of 55, 88 and 135 minutes.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (10,533 trades; NQ, 88-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy3EnhancedIndep_NQ` and `par2_Strategy3EnhancedOptimized_NQ`).

*Size:* Entries are sent with NinjaTrader's own `DefaultQuantity` property of the strategy; the class has no size setting of its own.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 88 | 135 | 135 |
| `StopLossTicks` | 40 | 120 | 24 |
| `TakeProfitTicks` | 80 | 160 | 32 |
| `MaxDailyTrades` | 20 | 3 | 3 |
| `DailyLossLimit` | 1000 | 500 | 250 |
| `SessionStartTime` | 20000 | 10000 | 10000 |
| `FirstShortStartTime` | 40000 | 50000 | 50000 |
| `SecondLongStartTime` | 120000 | 110000 | 110000 |
| `SessionEndTime` | 160000 | 150000 | 150000 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 10,431 | −0.4 | 5.5 | −5.9 | −$151 | $664 | −3.61 | −4.39 | −$192 | $312,690 | −4.93 / −8.30 | −7.48 |
| Reference set-up | MNQ | 10,200 | −0.5 | 7.8 | −8.3 | −$22 | $68 | −5.11 | −5.76 | −$26 | $42,862 | −6.42 / −10.90 | −8.54 |
| Reference set-up | ES | 6,131 | 0.7 | 2.1 | −1.5 | −$56 | $1,083 | −0.82 | −0.84 | −$62 | $162,071 | −1.11 / −2.17 | −1.64 |
| Reference set-up | MES | 5,091 | 0.5 | 3.3 | −2.8 | −$14 | $130 | −1.70 | −1.72 | −$15 | $19,721 | −2.06 / −3.85 | −2.81 |
| **Delivered** | NQ | 3,442 | 4.1 | 5.7 | −1.7 | −$14 | $903 | −0.25 | 0.66 | $41 | $68,477 | −0.57 / −1.58 | −1.39 |
| **Delivered** | MNQ | 5,009 | 3.1 | 7.7 | −4.7 | −$6 | $113 | −0.84 | −0.44 | −$3 | $12,446 | −1.26 / −2.89 | −2.04 |
| **Delivered** | ES | 3,430 | −0.0 | 1.9 | −2.0 | −$41 | $452 | −1.45 | −1.07 | −$31 | $87,603 | −1.79 / −3.12 | −2.36 |
| **Delivered** | MES | 3,367 | 0.1 | 3.0 | −3.0 | −$10 | $57 | −2.73 | −2.62 | −$9 | $12,693 | −3.20 / −5.68 | −4.05 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$25,967 (−3.0) | −$25,896 (−2.1) | −$39,241 (−3.7) | −$40,873 (−4.0) | −$32,323 (−3.1) | −$40,166 (−3.6) | −$52,109 (−4.6) | −$50,401 (−4.9) |
| Reference set-up | MNQ | −$2,494 (−4.4) | −$5,298 (−4.6) | −$5,873 (−5.3) | −$5,241 (−4.9) | −$4,316 (−4.1) | −$5,708 (−5.2) | −$6,838 (−5.9) | −$6,661 (−6.2) |
| Reference set-up | ES | $4,345 (0.4) | −$3,416 (−0.2) | −$24,630 (−1.6) | −$14,227 (−0.7) | −$29,925 (−1.7) | −$14,161 (−0.8) | −$50,327 (−2.9) | $18,344 (1.0) |
| Reference set-up | MES |  |  | −$185 (−4.6) | −$2,291 (−1.0) | −$4,490 (−2.4) | −$2,078 (−1.1) | −$8,496 (−3.9) | −$279 (−0.1) |
| **Delivered** | NQ | −$1,766 (−0.1) | −$5,901 (−0.4) | −$16,963 (−1.2) | −$28,743 (−2.0) | −$5,920 (−0.4) | $14,227 (0.9) | $16,060 (1.0) | −$147 (−0.0) |
| **Delivered** | MNQ | −$23 (−0.0) | −$1,642 (−0.9) | −$2,070 (−1.2) | −$4,018 (−2.2) | −$1,415 (−0.7) | −$629 (−0.3) | $331 (0.2) | −$2,186 (−1.3) |
| **Delivered** | ES | −$3,365 (−0.5) | −$12,517 (−1.5) | −$16,396 (−2.4) | −$14,722 (−2.0) | −$14,342 (−2.0) | $7,233 (0.9) | −$20,481 (−2.8) | −$9,538 (−1.6) |
| **Delivered** | MES |  |  | $6 (4.8) | −$3,379 (−3.5) | −$2,076 (−2.4) | −$1,205 (−1.2) | −$3,514 (−3.8) | −$2,303 (−2.9) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 10,530 | 5 | 53 | 0 | $0 / −$20,275 | 2020: $9,865 / −$20,275 |
| Reference set-up | ES | 6,183 | 88 | 323 | 86 | $23,162 / $47,538 | 2026: $39,362 / $47,538 |
| **Delivered** | NQ | 3,475 | 46 | 265 | 29 | $7,395 / $76,455 | 2025: $27,975 / $76,455 |
| **Delivered** | ES | 3,462 | 36 | 203 | 11 | $1,975 / −$1,575 | 2024: $18,250 / −$1,575 |

**How the settings were chosen** (study `ATS_3EnhFeb_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 55, 88 and 135 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 4,608 settings combinations per instrument (4,608 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 140 of 4,608 combinations (3.04%) ended with a net profit. The median Sharpe was −1.35. For the study's choice, Sharpe was −0.70 (−0.14 since 2024), with −$38/day, 3,411 trades and −4.6 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.48 (range-normalized −0.68, 90% bootstrap interval −1.36 to −0.03), −$26/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.94 (range-normalized −0.89, 90% bootstrap interval −1.54 to −0.20), −$59/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 4,608 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 0 of 4,608 combinations (0.00%) ended with a net profit. The median Sharpe was −3.24. For the study's choice, Sharpe was −0.98 (−0.89 since 2024), with −$28/day, 3,488 trades and −1.3 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.63 (range-normalized −1.65, 90% bootstrap interval −2.37 to −0.99), −$50/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −2.00 (range-normalized −1.81, 90% bootstrap interval −2.56 to −1.14), −$62/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 4,608 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.01. The median out-of-sample percentile of the settings chosen in sample was 92% across those splits.

*Repeated results.* The 9,216 sets of this grid, counted over both instruments and every bar period, returned 4,796 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `SessionStartTime` (the same result in 1,536 of the 4,608 groups of sets that differ only in it), `SecondLongStartTime` (the same result in 1,536 of the 4,608 groups of sets that differ only in it) and `BothDirectionsStartTime` (the same result in 1,536 of the 4,608 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "Use the audited 88-minute NQ setup (Strategy3EnhancedIndep.md, lines 58–59). Set the platform strategy order quantity to one. The six new Central clock values mark the start, four direction transitions and the exclusive end. Each varies by an hour from the replica value. The ranges keep all six boundaries ordered in every combination. Keep both brackets on. Stop widths run from one to three times the original, target widths from one to two times. ES tick distances are one fifth of NQ's. Compare a three-entry limit with the reference 20. A $500 or $1,000 NQ daily loss cap and a $250 or $500 ES cap represent meaningful one-contract realized losses. For equivalent tick limits on MNQ or MES divide the mini dollar cap by ten. Keep all four unimplemented regime switches off and the live win-streak pause at its replica default. Use 55, 88 and 135 minutes to cover the bar-scale range within budget. The replica follows the archived basket comparison where the ES single-market result differs (Strategy3EnhancedIndep.md, lines 130–137). Reference setup: content/strategy-descriptions/2026-02-26-can-an-automated-trading-strategy/index.md:154."

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `StopLossTicks` 120 (the largest value tested); `BarMinutes` 135 (the largest value tested).
- Candidate `s1` (delivered) scored −0.44. It is the study's choice over the whole grid.
- Candidate `s1b` scored −2.36. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.68 (the study's final choice on the same days −0.82, the reference set-up −1.43); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.89 (the study's final choice on the same days −0.82, the reference set-up −1.43); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −1.65 (the study's final choice on the same days −1.25, the reference set-up −4.81); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.81 (the study's final choice on the same days −1.25, the reference set-up −4.81). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1 (delivered) | −0.44 | −0.28 / 0.55 | −1.07 / −0.94 |
| reference | −2.20 | −3.00 / −4.05 | −0.89 / −0.85 |
| s1b | −2.36 | −1.30 / −1.38 | −3.43 / −3.33 |

Each candidate's settings where they differ from the reference set-up's (88-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: bar period 135 minutes; `StopLossTicks` 120 on NQ and 24 on ES; `TakeProfitTicks` 160 on NQ and 32 on ES; `MaxDailyTrades` 3; `DailyLossLimit` 500 on NQ and 250 on ES; `SessionStartTime` 10000; `FirstShortStartTime` 50000; `SecondLongStartTime` 110000; `SessionEndTime` 150000.
- `s1b`: bar period 135 minutes; `StopLossTicks` 40 on NQ and 8 on ES; `TakeProfitTicks` 160 on NQ and 32 on ES; `MaxDailyTrades` 3; `DailyLossLimit` 500 on NQ and 250 on ES; `FirstShortStartTime` 50000; `SecondLongStartTime` 110000; `SessionEndTime` 150000.

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **ES and MES: the reference set-up** scores −1.27 against −1.74 for the delivered settings: ES −$56 a day, Sharpe −0.82 (delivered −$41, −1.45); MES −$14 a day, Sharpe −1.70 (delivered −$10, −2.73). To run it there: 88-minute bars, and set `StopLossTicks` = 40, `TakeProfitTicks` = 80, `MaxDailyTrades` = 20, `DailyLossLimit` = 1000, `SessionStartTime` = 20000, `FirstShortStartTime` = 40000, `SecondLongStartTime` = 120000, `SessionEndTime` = 160000 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | −$14 | −0.25 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | NQ | half impact | −$14 | −0.25 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MNQ | main | −$6 | −0.84 | −2.3 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MNQ | half impact | −$6 | −0.84 | −2.3 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | ES | main | −$41 | −1.45 | −1.0 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | ES | half impact | −$41 | −1.45 | −1.0 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | MES | main | −$10 | −2.73 | −1.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MES | half impact | −$10 | −2.73 | −1.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |


### Strategy 3 Enhanced (July): `Strategy3EnhJulyOptimized`

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 0.33 against −0.48 for the reference set-up: on NQ 0.49 over the whole history and 0.96 for 2024-26 (reference set-up: −0.26 and −0.41), on ES −0.00 and −0.12 (−0.70 and −0.53). **On ES this candidate earned its result in the earlier years:** 2019 to 2022 net $21,194 together and 2023 to 2026 net −$18,021. **On MES this candidate earned its result in the earlier years:** 2021 to 2023 net $2,853 together and 2024 to 2026 net −$1,804. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.52 on NQ and −0.59 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.81 and 0.17 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of a bar: long when PFE (polarized fractal efficiency of closes, `PFEPeriod` 14, `PFESmoothing` 10) is higher than at the bar before, short when it is equal or lower. The class acts on it only at a bar that closes inside the window, 01:00:00 to 01:30:00 Central (`StartTime` included, `EndTime` not), and with 20 bars behind it. On the reference set-up's 32-minute bars exactly one bar a day closes there, the one that closes at 01:00, so the class makes one decision a day: every one of the reference run's 2,030 entries is filled at 01:00 Central, 1,036 of them long and 994 short. The order is a market order for one contract (`Quantity`); if a position on the other side were open it would reverse it. The reference set-up has neither stop nor target (`UseStopLoss` and `UseTakeProfit` are off), and the class does nothing outside the window: it never reads `FlattenAtWindowEnd`, which the replica keeps so that its panel matches the author's. So every trade of the reference run ends at the session's close, 16:00 Central on a full day, about fifteen hours after its fill: this strategy is one overnight position a day, taken on the side PFE last moved. Its reference set-up holds 99.8% of its trades longer than ten hours, so the rule on long holds does not bind here. The grid moves the window (a start every four hours from 01:00, an end from 01:30 to 21:30), switches the stop (40, 120 or 200 ticks on NQ) and the target (80, 240 or 400) on and off, and runs bars of 20, 26, 32, 42 and 53 minutes; a wider window lets the class decide at every bar close in it, and reverse.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (2,030 trades; NQ, 32-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy3EnhJulyIndep_NQ` and `par2_Strategy3EnhJulyOptimized_NQ`).

*Size:* The class setting `Quantity` (default 1) is the number of contracts of every entry.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 32 | 42 | 42 |
| `StartTime` | 10000 | 90000 | 90000 |
| `EndTime` | 13000 | 163000 | 163000 |
| `StopLossTicks` | 40 | 120 | 24 |
| `TakeProfitTicks` | 80 | 240 | 48 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,010 | −4.4 | 7.0 | −11.4 | −$57 | $4,317 | −0.21 | −0.22 | −$77 | $229,220 | −0.21 / −0.25 | −0.31 |
| Reference set-up | MNQ | 1,920 | −8.7 | 9.0 | −17.7 | −$9 | $440 | −0.32 | −0.29 | −$10 | $26,497 | −0.32 / −0.40 | −0.40 |
| Reference set-up | ES | 2,012 | −4.4 | 2.4 | −6.8 | −$84 | $2,338 | −0.57 | −0.41 | −$72 | $199,273 | −0.57 / −0.67 | −0.64 |
| Reference set-up | MES | 1,252 | −4.2 | 3.7 | −7.9 | −$10 | $264 | −0.58 | −0.41 | −$7 | $14,354 | −0.58 / −0.75 | −0.67 |
| **Delivered** | NQ | 5,078 | 14.6 | 5.2 | 9.4 | $117 | $3,132 | 0.59 | 0.94 | $236 | $72,760 | 0.59 / 0.42 | 0.31 |
| **Delivered** | MNQ | 4,856 | 15.5 | 7.4 | 8.1 | $10 | $320 | 0.50 | 0.82 | $21 | $7,787 | 0.50 / 0.19 | 0.25 |
| **Delivered** | ES | 5,080 | 2.0 | 2.0 | 0.0 | $2 | $1,688 | 0.01 | −0.15 | −$18 | $71,747 | 0.01 / −0.31 | −0.16 |
| **Delivered** | MES | 3,174 | 3.5 | 3.2 | 0.3 | $1 | $188 | 0.07 | −0.20 | −$2 | $7,299 | 0.07 / −0.50 | −0.17 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$3,025 (−0.1) | $66,755 (1.2) | −$26,055 (−0.5) | −$116,215 (−1.5) | $20,765 (0.4) | $18,475 (0.3) | −$8,480 (−0.1) | −$67,205 (−0.7) |
| Reference set-up | MNQ | −$1,070 (−0.7) | $5,650 (1.1) | −$2,762 (−0.5) | −$11,902 (−1.5) | $619 (0.1) | $323 (0.0) | −$2,140 (−0.2) | −$5,738 (−0.6) |
| Reference set-up | ES | −$8,535 (−0.5) | −$3,458 (−0.1) | −$38,420 (−1.4) | −$56,923 (−1.2) | −$9,315 (−0.3) | −$15,108 (−0.5) | −$29,560 (−0.5) | −$8,905 (−0.2) |
| Reference set-up | MES |  |  | −$80 (−4.5) | −$6,785 (−1.4) | −$76 (−0.0) | −$1,474 (−0.5) | −$2,919 (−0.5) | −$1,015 (−0.2) |
| **Delivered** | NQ | −$12,999 (−0.8) | −$5,734 (−0.1) | $27,345 (0.8) | $46,853 (0.8) | $6,881 (0.2) | $35,490 (0.7) | $87,617 (1.3) | $52,606 (0.8) |
| **Delivered** | MNQ | −$534 (−0.5) | −$1,216 (−0.3) | $2,058 (0.6) | $3,724 (0.6) | $345 (0.1) | $2,352 (0.4) | $8,565 (1.3) | $4,327 (0.7) |
| **Delivered** | ES | −$11,271 (−0.9) | −$28,233 (−1.0) | $13,982 (0.7) | $46,715 (1.3) | −$4,305 (−0.2) | $194 (0.0) | $15,980 (0.5) | −$29,890 (−1.0) |
| **Delivered** | MES |  |  | −$233 (−4.1) | $4,265 (1.2) | −$1,179 (−0.5) | $75 (0.0) | $1,434 (0.4) | −$3,313 (−1.1) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,030 | 899 | 899 | 2,025 | −$40,380 / −$39,525 | 2020: $75,820 / −$39,525 |
| Reference set-up | ES | 2,032 | 899 | 899 | 2,027 | −$105,775 / −$105,912 | 2020: $4,312 / −$105,912 |
| **Delivered** | NQ | 5,136 | 119 | 412 | 0 | $0 / $368,970 | 2025: $105,925 / $368,970 |
| **Delivered** | ES | 5,146 | 119 | 385 | 0 | $0 / $122,425 | 2022: $63,275 / $122,425 |

**How the settings were chosen** (study `ATS_3EnhJuly_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 20, 26, 32, 42 and 53 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 5,400 settings combinations per instrument (5,364 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 713 of 5,400 combinations (13.20%) ended with a net profit. The median Sharpe was −0.59. For the study's choice, Sharpe was 0.64 (1.00 since 2024), with $127/day, 5,136 trades and 10.0 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.37 (range-normalized 0.34, 90% bootstrap interval −0.29 to 0.95), $113/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.56 (range-normalized 0.52, 90% bootstrap interval −0.10 to 1.14), $142/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,400 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 66 of 5,400 combinations (1.22%) ended with a net profit. The median Sharpe was −1.61. For the study's choice, Sharpe was −0.01 (−0.13 since 2024), with −$1/day, 5,146 trades and −0.0 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.52 (range-normalized −0.50, 90% bootstrap interval −1.12 to 0.11), −$65/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.54 (range-normalized −0.59, 90% bootstrap interval −1.21 to 0.04), −$75/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,400 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.02. The median out-of-sample percentile of the settings chosen in sample was 91% across those splits.

*Repeated results.* The 10,800 sets of this grid, counted over both instruments and every bar period, returned 4,770 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `TakeProfitTicks` (the same result in 1,812 of the 3,600 groups of sets that differ only in it) and `StopLossTicks` (the same result in 1,812 of the 3,600 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "Use the July reference of 01:00–01:30 Central on 32-minute bars with both brackets off. Four-hour start and five-hour end steps test daytime and overnight gates. FlattenAtWindowEnd is inert in this replica, so its reference value stays on. With both bracket switches varied, the grid includes unbracketed, single-bracket and two-bracket entries. Amounts of one, three and five times the replica tick defaults cover the earlier stage's span. ES distances are one fifth of NQ's. The published PFE lengths, both directions and one contract are retained. There are no additional strategy literals to expose. Five bar periods span 20 to 53 minutes. The archived comparison covers the unbracketed panel (Strategy3EnhJulyIndep.md, lines 27–29). Reference setup: downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:17."

- Candidate `s1` (delivered) scored 0.33. It is the study's choice over the whole grid.
- Candidate `s1b` scored 0.33. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1c` scored −1.30. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.34 (the study's final choice on the same days 0.81, the reference set-up −0.51); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.52 (the study's final choice on the same days 0.81, the reference set-up −0.51); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.50 (the study's final choice on the same days 0.17, the reference set-up −0.77); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.59 (the study's final choice on the same days 0.17, the reference set-up −0.77). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1 (delivered) | 0.33 | 0.49 / 0.96 | −0.00 / −0.12 |
| s1b | 0.33 | 0.49 / 0.96 | −0.00 / −0.12 |
| reference | −0.48 | −0.26 / −0.41 | −0.70 / −0.53 |
| s1c | −1.30 | −0.25 / −0.06 | −2.20 / −2.70 |

Each candidate's settings where they differ from the reference set-up's (32-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: bar period 42 minutes; `StartTime` 90000; `EndTime` 163000; `StopLossTicks` 120 on NQ and 24 on ES; `TakeProfitTicks` 240 on NQ and 48 on ES.
- `s1b`: bar period 42 minutes; `StartTime` 90000; `EndTime` 163000; `StopLossTicks` 200 on NQ and 40 on ES; `TakeProfitTicks` 80 on NQ and 16 on ES.
- `s1c`: bar period 20 minutes; `StartTime` 90000; `EndTime` 113000; `UseStopLoss` on; `StopLossTicks` 200 on NQ and 40 on ES; `UseTakeProfit` on; `TakeProfitTicks` 80 on NQ and 16 on ES.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $117 | 0.59 | 4.7 | $204 | 3 | 0.34 | $1,891,537 | 1 | 2 | 0 |
| Delivered | NQ | half impact | $124 | 0.63 | 5.0 | $514 | 10 | 0.26 | $6,317,060 | 1 | 4 | 0 |
| Delivered | MNQ | main | $10 | 0.50 | 4.0 | $17 | 3 | 0.28 | $193,201 | 1 | 2 | 0 |
| Delivered | MNQ | half impact | $11 | 0.53 | 4.3 | $42 | 9 | 0.23 | $580,172 | 1 | 4 | 0 |
| Delivered | ES | main | $2 | 0.01 | 0.0 | $2 | 1 | 0.01 | $337,699 | 1 | 1 | 2 |
| Delivered | ES | half impact | $4 | 0.03 | 0.1 | $4 | 1 | 0.03 | $337,441 | 1 | 1 | 2 |
| Delivered | MES | main | $1 | 0.07 | 0.1 | $1 | 1 | 0.07 | $37,620 | 1 | 1 | 0 |
| Delivered | MES | half impact | $1 | 0.10 | 0.2 | $1 | 1 | 0.10 | $37,581 | 1 | 1 | 0 |


### Strategy 120a (June): `Strategy120aOptimized`

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.83 against 0.44 for the reference set-up: on NQ 0.63 over the whole history and 1.22 for 2024-26 (reference set-up: 0.37 and 0.57), on ES 0.35 and 1.13 (0.24 and 0.60). In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.26 on NQ and 0.09 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.62 and 0.23 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal is a clock time, not a pattern. The class buys at the close of the first bar of a calendar date that closes at or after `EntryHour`:`EntryMinute` (08:30:00 Central) while it has no open position, at most once per calendar date. Unlike 120a Enhanced (July) it does not ask that the bar before closed earlier than that time, so the entry is not always the morning's. On a Sunday the first bar of the evening session qualifies: 405 of the reference run's 2,443 entries are made on a Sunday. And on a day whose morning finds the trade of the evening before still open, the class enters at a later close of that date, or in that date's evening. On the reference set-up's 60-minute bars, 1,779 entries are stamped on the bar that opens at 09:00 Central, 536 on the bar that opens at 18:00 (403 of them on a Sunday, 112 on a Monday) and the other 128 on other bars, 125 of them between those two. The class takes longs only. The order is a market order for one contract, with a stop `StopAtrMult` (4) times ATR(`AtrPeriod` 14) under the signal bar's close and a target `TargetAtrMult` (1.5) times that ATR above it, both rounded to a tick and left where they are for the life of the trade. A trade ends at its stop, at its target or at the session's close (333, 1,329 and 781 of the reference run's trades). An evening entry is held into the next day: 16.1% of the reference run's trades are held longer than ten hours, the longest 21 hours. `FallbackStopTicks` and `FallbackTargetTicks` replace the two ATR distances only for an entry made in the first `AtrPeriod` bars of a run. The grid varies the entry hour (07:30, 08:30 or 09:30 Central), the ATR period (8, 14, 20), the stop (2 to 6 times ATR) and the target (0.75, 1.5 or 2.25 times ATR), on bars of 40, 60, 80 and 100 minutes.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (2,443 trades; NQ, 60-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy120aIndep_NQ` and `par2_Strategy120aOptimized_NQ`).

*Size:* Entries are sent without a quantity, so the platform's default quantity for the strategy applies; the class has no size setting of its own.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| `AtrPeriod` | 14 | 8 | 8 |
| `StopAtrMult` | 4 | 3 | 3 |
| `TargetAtrMult` | 1.5 | 2.25 | 2.25 |
| `FallbackStopTicks` | 640 | 640 | 128 |
| `FallbackTargetTicks` | 240 | 240 | 48 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,417 | 16.3 | 3.7 | 12.6 | $75 | $2,786 | 0.43 | 0.61 | $135 | $81,802 | 0.40 / 0.31 | 0.24 |
| Reference set-up | MNQ | 2,310 | 16.1 | 5.9 | 10.2 | $6 | $283 | 0.34 | 0.49 | $11 | $8,187 | 0.31 / 0.16 | 0.17 |
| Reference set-up | ES | 2,414 | 4.8 | 1.5 | 3.3 | $49 | $1,540 | 0.50 | 0.80 | $88 | $54,268 | 0.48 / 0.32 | 0.36 |
| Reference set-up | MES | 1,502 | 4.5 | 2.6 | 1.9 | $3 | $166 | 0.26 | 0.65 | $7 | $4,080 | 0.24 / −0.04 | 0.10 |
| **Delivered** | NQ | 2,412 | 26.6 | 4.6 | 22.1 | $131 | $3,052 | 0.68 | 1.09 | $264 | $100,861 | 0.64 / 0.53 | 0.46 |
| **Delivered** | MNQ | 2,303 | 25.0 | 6.8 | 18.2 | $11 | $311 | 0.55 | 0.86 | $21 | $10,709 | 0.51 / 0.34 | 0.34 |
| **Delivered** | ES | 2,410 | 6.5 | 1.8 | 4.6 | $69 | $1,689 | 0.65 | 1.27 | $151 | $50,786 | 0.61 / 0.41 | 0.48 |
| **Delivered** | MES | 1,502 | 7.7 | 2.9 | 4.8 | $7 | $183 | 0.61 | 1.06 | $13 | $3,282 | 0.57 / 0.27 | 0.41 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | $5,419 (0.4) | $55,376 (1.4) | $2,319 (0.1) | −$40,125 (−0.8) | $29,370 (0.9) | −$768 (−0.0) | $81,837 (1.4) | $19,095 (0.3) |
| Reference set-up | MNQ | −$494 (−0.5) | $5,885 (1.5) | −$182 (−0.1) | −$3,861 (−0.8) | $2,379 (0.8) | −$545 (−0.1) | $7,561 (1.3) | $1,021 (0.2) |
| Reference set-up | ES | $4,140 (0.4) | $38,534 (1.3) | $2,768 (0.2) | −$25,596 (−0.8) | $14,409 (0.8) | $1,769 (0.1) | $28,713 (0.9) | $34,711 (1.3) |
| Reference set-up | MES |  |  | −$130 (−4.3) | −$3,315 (−1.1) | $1,667 (0.9) | −$328 (−0.2) | $2,578 (0.8) | $3,037 (1.2) |
| **Delivered** | NQ | −$108 (−0.0) | $72,740 (1.6) | −$9,712 (−0.2) | −$49,843 (−0.9) | $56,972 (1.7) | $38,897 (0.9) | $65,400 (1.0) | $91,619 (1.4) |
| **Delivered** | MNQ | $52 (0.1) | $7,214 (1.6) | −$1,106 (−0.3) | −$5,980 (−1.1) | $5,286 (1.6) | $3,238 (0.7) | $6,192 (1.0) | $6,026 (0.9) |
| **Delivered** | ES | $2,390 (0.2) | $28,838 (0.9) | −$5,957 (−0.3) | −$16,528 (−0.5) | $18,977 (1.0) | $26,722 (1.2) | $43,210 (1.2) | $42,080 (1.4) |
| **Delivered** | MES |  |  | −$135 (−4.3) | −$1,839 (−0.5) | $1,575 (0.8) | $1,879 (0.8) | $3,665 (1.1) | $3,812 (1.3) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,443 | 299 | 902 | 409 | −$2,990 / $193,990 | 2025: $86,115 / $193,990 |
| Reference set-up | ES | 2,440 | 299 | 964 | 437 | $862 / $144,750 | 2020: $43,800 / $144,750 |
| **Delivered** | NQ | 2,438 | 419 | 1,054 | 511 | $237,605 / $320,600 | 2026: $98,335 / $320,600 |
| **Delivered** | ES | 2,436 | 419 | 1,179 | 564 | $174,462 / $196,038 | 2025: $49,588 / $196,038 |

**How the settings were chosen** (study `ATS_120aJune_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 40, 60, 80 and 100 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 540 settings combinations per instrument (540 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 500 of 540 combinations (92.59%) ended with a net profit. The median Sharpe was 0.38. For the study's choice, Sharpe was 0.86 (1.03 since 2024), with $158/day, 2,443 trades and 26.4 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.41 (range-normalized 0.26, 90% bootstrap interval −0.34 to 0.90), $80/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.25 (range-normalized 0.26, 90% bootstrap interval −0.36 to 0.93), $50/day over 1,518 days.
  - The deflated Sharpe ratio is 0.49. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 540 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 443 of 540 combinations (82.04%) ended with a net profit. The median Sharpe was 0.33. For the study's choice, Sharpe was 0.73 (1.00 since 2024), with $76/day, 2,445 trades and 5.1 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.13 (range-normalized −0.06, 90% bootstrap interval −0.74 to 0.57), $14/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.29 (range-normalized 0.09, 90% bootstrap interval −0.58 to 0.75), $31/day over 1,518 days.
  - The deflated Sharpe ratio is 0.15. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 540 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.40. The median out-of-sample percentile of the settings chosen in sample was 59% across those splits.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The June post specifies the 09:30 ET cash open on 60-minute bars (June 21 post, lines 177–185). The independent panel supplies the brackets (Strategy120aIndep.md, lines 33–37). Use Analyzer strategy order quantity one. This variant enters at the first eligible close at or after its clock threshold on an unused calendar date, including eligible evening closes. Test 07:30, 08:30 and 09:30 CT around the 08:30 cash-open reference. The new EntrySecond stays at zero on minute bars. Compare 40 to 100 minutes in 20-minute steps and ATR periods of 8, 14 and 20 bars. Stops span two to six ATR and targets span half to one and a half times the reference 1.5 ATR. The two fallback tick distances stay at their reference values on NQ and at one fifth of them on ES: the class uses them only for an entry made before ATR has its first value, which is the first AtrPeriod bars of a run. The grid first laid out gave each of them three values (half, all and one and a half times the reference), which would have run every other combination nine times; I took them out on 2026-11-29 at 08:46 Central, before any run of this grid had started. There is no dollar gate. Reference setup: content/strategy-descriptions/2026-06-21-automated-trading-strategy-120-this/index.md:185."

- Of candidate `s1b`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `AtrPeriod` 8 (the smallest value tested); `TargetAtrMult` 2.25 (the largest value tested).
- Candidate `s1` scored 0.79. It is the study's choice over the whole grid.
- Candidate `s1b` (delivered) scored 0.83. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.26 (the study's final choice on the same days 0.62, the reference set-up 0.15); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.26 (the study's final choice on the same days 0.62, the reference set-up 0.15); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.06 (the study's final choice on the same days 0.23, the reference set-up 0.09); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.09 (the study's final choice on the same days 0.23, the reference set-up 0.09). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 1, the same as it to two decimals in 1 and above it in 2.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1b (delivered) | 0.83 | 0.63 / 1.22 | 0.35 / 1.13 |
| s1 | 0.79 | 0.80 / 1.01 | 0.45 / 0.90 |
| reference | 0.44 | 0.37 / 0.57 | 0.24 / 0.60 |

Each candidate's settings where they differ from the reference set-up's (60-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1b`: `AtrPeriod` 8; `StopAtrMult` 3; `TargetAtrMult` 2.25; `FallbackStopTicks` 640 on NQ and 128 on ES; `FallbackTargetTicks` 240 on NQ and 48 on ES.
- `s1`: bar period 40 minutes; `AtrPeriod` 8; `TargetAtrMult` 2.25; `FallbackStopTicks` 640 on NQ and 128 on ES; `FallbackTargetTicks` 240 on NQ and 48 on ES.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $131 | 0.68 | 11.0 | $881 | 17 | 0.27 | $10,429,704 | 2 | 7 | 0 |
| Delivered | NQ | half impact | $131 | 0.68 | 11.0 | $2,786 | 56 | 0.26 | $34,524,800 | 3 | 20 | 0 |
| Delivered | MNQ | main | $11 | 0.55 | 9.1 | $62 | 15 | 0.21 | $935,611 | 2 | 6 | 0 |
| Delivered | MNQ | half impact | $11 | 0.55 | 9.1 | $190 | 50 | 0.19 | $3,123,914 | 3 | 16 | 0 |
| Delivered | ES | main | $69 | 0.65 | 2.3 | $915 | 35 | 0.24 | $11,858,328 | 3 | 12 | 0 |
| Delivered | ES | half impact | $69 | 0.65 | 2.3 | $2,841 | 101 | 0.26 | $34,210,107 | 6 | 41 | 0 |
| Delivered | MES | main | $7 | 0.61 | 2.4 | $55 | 19 | 0.25 | $699,395 | 2 | 8 | 0 |
| Delivered | MES | half impact | $7 | 0.61 | 2.4 | $162 | 61 | 0.23 | $2,246,194 | 4 | 23 | 0 |


### Strategy 131: `Strategy131Optimized`

**Delivered: optimized settings (candidate `s1c`).** On the final comparison it scores −0.15 against −0.88 for the reference set-up: on NQ 0.01 over the whole history and 0.53 for 2024-26 (reference set-up: −0.77 and −0.87), on ES −0.74 and −0.39 (−1.16 and −0.73). **Its final score is not above zero.** The score is the average of four risk-adjusted figures (NQ and ES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net $6,732 on NQ and −$22,802 on ES after costs over the run, and at the strict sizes of the capacity tables they earn $3 a day on NQ with 1 contract and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study (the cash-hours sets of the grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.24 on NQ and −0.96 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 0.23 and −0.41 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.88. In 88% of the 252 half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half (the middle rank counts half). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s1b` scores −0.21 on the final comparison (delivered: −0.15). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets $4 a day on NQ with 1 contract and nothing on ES (strict size zero); the delivered settings net $3 a day on NQ with 1 contract and nothing on ES (strict size zero). Its settings and results are under "Capacity alternative" below.

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The signal, at the close of a bar, compares the bar before it with the bar `SlopeComparisonBarsAgo` (2) bars back from the close: long when Force (the 14-bar exponential average of volume times the close's change over `ForceChangeBars`, 1, bar) and the MACD line (12, 26, 9) of the bar before are above zero and higher than on that earlier bar, its close is above that earlier bar's close, and its ADX(14) is `AdxThreshold` (30) or more; short on the mirror image, with the same ADX test. On top of that, `RequireOppositeDelta` asks that the last change between two closes inside the entry window, not counting the bar that just closed, went the other way: down for a long, up for a short. An entry also needs 40 bars behind it, no open position and a bar that closes inside the window, 21:30 to 01:30 Central (the start included, the end not).

**With the reference set-up's numbers, that last test leaves two closes a night on which an entry can pass.** From the third close of a window on, the change it asks to be negative is the very change the signal asks to be positive (the close of the bar before against the close two bars back), so nothing passes. At the first close of a window the earlier change is the last one of the night before, and at the second it runs from the last close of the night before to the first of tonight. All 76 entries of the reference run are made at those two closes (41 and 35), fewer than ten a year. The order is a market order for one contract with a stop `InitialStopTicks` (200) ticks from the fill. At each later close the class closes the trade at market when Force or the MACD line of the bar before is lower than on that earlier bar (higher, for a short). All 76 trades of the reference run end that way, 66 of them one bar after the entry and none later than three. The class also closes a trade at the first close outside the window (`FlattenAtWindowEnd`), trails the stop `TrailDistanceTicks` (200) ticks behind the best price once a close is `TrailTriggerTicks` (200) ticks in profit, and closes at the session's close; none of the three ended a trade of the reference run.

The grid varies the window (from 08:30 or 21:30 to 01:30, 08:30 or 15:30 Central), `FlattenAtWindowEnd`, the stop (100, 200 or 300 ticks on NQ), the two trailing settings, `ForceChangeBars` (1 or 2) and `SlopeComparisonBarsAgo` (2 or 3), on bars of 5 and 8 minutes. Two of these change more than a number. With `SlopeComparisonBarsAgo` at 3 the signal's change runs over two bars and the window's test over one, so both can pass at any close of the window: those sets can enter all through their window, where the reference set-up can enter only at its first two closes. And a window that starts and ends at 08:30 is no window at all to the class, so with `SlopeComparisonBarsAgo` at 2 those sets cannot trade.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (76 trades; NQ, 5-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy131Indep_NQ` and `par2_Strategy131Optimized_NQ`).

*Size:* The class setting `Quantity` (default 1) is the number of contracts of every entry.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| `StartTime` | 213000 | 83000 | 83000 |
| `EndTime` | 13000 | 153000 | 153000 |
| `FlattenAtWindowEnd` | on | off | off |
| `InitialStopTicks` | 200 | 300 | 60 |
| `TrailTriggerTicks` | 200 | 200 | 40 |
| `TrailDistanceTicks` | 200 | 100 | 20 |
| `SlopeComparisonBarsAgo` | 2 | 3 | 3 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 75 | −0.1 | 7.0 | −7.1 | −$1 | $49 | −0.42 | −0.78 | −$3 | $2,820 | −0.42 / −0.56 | −0.83 |
| Reference set-up | MNQ | 64 | 4.0 | 9.0 | −5.0 | −$0.1 | $5 | −0.27 | −0.45 | −$0.1 | $240 | −0.27 / −0.53 | −0.55 |
| Reference set-up | ES | 61 | −0.8 | 2.4 | −3.2 | −$1 | $21 | −0.91 | −0.70 | −$1 | $2,718 | −0.91 / −1.19 | −1.15 |
| Reference set-up | MES | 35 | −1.1 | 3.7 | −4.8 | −$0.2 | $2 | −1.29 | −1.11 | −$0.2 | $245 | −1.29 / −1.68 | −1.53 |
| **Delivered** | NQ | 2,040 | 4.1 | 3.5 | 0.7 | $3 | $487 | 0.11 | 0.33 | $14 | $14,013 | 0.07 / −0.25 | −0.67 |
| **Delivered** | MNQ | 1,985 | 4.9 | 5.9 | −1.1 | −$1 | $49 | −0.18 | 0.19 | $1 | $1,883 | −0.22 / −0.91 | −0.91 |
| **Delivered** | ES | 1,987 | 0.8 | 1.7 | −0.9 | −$11 | $258 | −0.69 | −0.59 | −$11 | $24,863 | −0.73 / −1.51 | −1.23 |
| **Delivered** | MES | 1,188 | 1.0 | 2.8 | −1.8 | −$2 | $27 | −1.20 | −1.09 | −$2 | $2,780 | −1.25 / −2.58 | −1.89 |
| Capacity alternative (`s1b`) | NQ | 2,963 | 4.1 | 3.6 | 0.5 | $4 | $594 | 0.11 | 0.74 | $37 | $27,110 | 0.00 / −0.48 | −0.92 |
| Capacity alternative (`s1b`) | MNQ | 2,853 | 4.3 | 6.0 | −1.8 | −$1 | $59 | −0.36 | 0.42 | $2 | $4,547 | −0.47 / −1.40 | −1.35 |
| Capacity alternative (`s1b`) | ES | 2,852 | 0.4 | 1.8 | −1.4 | −$24 | $296 | −1.27 | −0.94 | −$20 | $48,206 | −1.38 / −2.44 | −2.05 |
| Capacity alternative (`s1b`) | MES | 1,677 | 1.1 | 2.9 | −1.8 | −$3 | $32 | −1.46 | −1.23 | −$3 | $4,227 | −1.57 / −3.24 | −2.36 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$625 (−2.4) | $200 (0.2) | −$580 (−2.3) | $755 (0.6) | −$315 (−1.5) | −$380 (−1.5) | −$105 (−0.1) | −$1,600 (−1.3) |
| Reference set-up | MNQ | −$38 (−2.3) | $6 (0.1) | −$72 (−2.0) | $92 (0.7) | −$42 (−1.6) | −$28 (−1.3) | $10 (0.2) | −$90 (−0.8) |
| Reference set-up | ES | −$295 (−1.8) | −$168 (−0.3) | −$533 (−2.2) | −$323 (−1.7) | −$390 (−2.1) | −$243 (−1.6) | −$258 (−1.3) | −$248 (−0.5) |
| Reference set-up | MES |  |  | $0 (n/a) | −$56 (−2.2) | −$28 (−1.7) | −$48 (−2.3) | −$41 (−1.8) | −$36 (−0.7) |
| **Delivered** | NQ | −$1,300 (−0.5) | −$1,074 (−0.2) | −$537 (−0.1) | −$421 (−0.1) | −$215 (−0.0) | $11,279 (1.3) | −$8,427 (−1.0) | $7,428 (0.6) |
| **Delivered** | MNQ | −$249 (−1.5) | −$831 (−1.3) | −$6 (−0.0) | −$174 (−0.2) | −$378 (−0.8) | $931 (1.1) | −$181 (−0.2) | −$168 (−0.1) |
| **Delivered** | ES | −$3,044 (−1.5) | −$7,494 (−1.5) | $903 (0.3) | −$1,490 (−0.3) | −$3,147 (−1.2) | −$794 (−0.2) | −$7,113 (−1.6) | −$623 (−0.1) |
| **Delivered** | MES |  |  | $0 (n/a) | −$471 (−1.1) | −$579 (−2.1) | −$348 (−0.7) | −$831 (−1.8) | −$405 (−0.8) |
| Capacity alternative (`s1b`) | NQ | $130 (0.0) | −$9,403 (−1.1) | −$4,174 (−0.6) | −$1,607 (−0.2) | −$4,042 (−0.6) | $19,704 (1.8) | $2,015 (0.2) | $5,446 (0.4) |
| Capacity alternative (`s1b`) | MNQ | −$17 (−0.1) | −$1,558 (−1.7) | −$963 (−1.3) | −$484 (−0.5) | −$1,000 (−1.5) | $1,355 (1.3) | $73 (0.1) | $31 (0.0) |
| Capacity alternative (`s1b`) | ES | −$4,751 (−1.9) | −$9,760 (−1.6) | −$6,243 (−1.9) | −$2,869 (−0.5) | −$9,914 (−2.9) | −$2,037 (−0.4) | −$8,144 (−1.6) | −$4,488 (−0.8) |
| Capacity alternative (`s1b`) | MES |  |  | $0 (n/a) | −$558 (−0.9) | −$1,266 (−3.8) | −$417 (−0.8) | −$1,166 (−2.2) | −$364 (−0.7) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 76 | 5 | 10 | 0 | $0 / −$205 | 2022: $1,000 / −$205 |
| Reference set-up | ES | 62 | 5 | 10 | 0 | $0 / −$775 | 2020: $162 / −$775 |
| **Delivered** | NQ | 2,061 | 5 | 10 | 0 | $0 / $40,930 | 2024: $15,710 / $40,930 |
| **Delivered** | ES | 2,005 | 5 | 10 | 0 | $0 / $20,900 | 2021: $6,262 / $20,900 |
| Capacity alternative (`s1b`) | NQ | 2,998 | 5 | 15 | 0 | $0 / $59,425 | 2024: $26,195 / $59,425 |
| Capacity alternative (`s1b`) | ES | 2,879 | 5 | 10 | 0 | $0 / $15,600 | 2022: $5,750 / $15,600 |

**How the settings were chosen** (study `ATS_131_s1c`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 5 and 8 minutes, the bar period counted as one more setting, kept to the 288 of its 1,152 sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 288 settings combinations per instrument (96 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 74 of 288 combinations (25.69%) ended with a net profit. The median Sharpe was −0.13. For the study's choice, Sharpe was 0.09 (0.39 since 2024), with $3/day, 2,060 trades and 0.6 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.11 (range-normalized 0.11, 90% bootstrap interval −0.58 to 0.73), $5/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.19 (range-normalized −0.24, 90% bootstrap interval −0.92 to 0.37), −$7/day over 1,518 days.
  - The deflated Sharpe ratio is 0.02. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 288 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 34 of 288 combinations (11.81%) ended with a net profit. The median Sharpe was −0.44. For the study's choice, Sharpe was −0.69 (−0.59 since 2024), with −$11/day, 2,005 trades and −0.9 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.19 (range-normalized −1.08, 90% bootstrap interval −1.77 to −0.50), −$17/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.99 (range-normalized −0.96, 90% bootstrap interval −1.67 to −0.38), −$18/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 288 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.88. The median out-of-sample percentile of the settings chosen in sample was 24% across those splits.

*Repeated results.* The 2,304 sets of the grid, which this study's sets come from, counted over both instruments and every bar period, returned 1,234 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `FlattenAtWindowEnd` (the same result in 712 of the 1,152 groups of sets that differ only in it), `TrailTriggerTicks` (the same result in 404 of the 1,152 groups of sets that differ only in it) and `TrailDistanceTicks` (the same result in 353 of the 1,152 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The author used 5-minute Volumetric bars. The replica audit matched the reference trades on 5-minute OHLCV (Strategy131Indep.md, line 3). Eight minutes tests slower aggregation. The 08:30 and 21:30 starts cross an afternoon, morning or 01:30 overnight end. Equal endpoints admit the whole session. Test both window flatten choices with the reference opposite-delta filter on. Stops span half to one-and-a-half times the reference and the trail tests half or full activation and distance. ES tick distances are one fifth of NQ's. ForceChangeBars tests one or two closes back for raw Force. SlopeComparisonBarsAgo tests two or three bars back against the last completed signal bar for Force, MACD and price changes. Force/MACD level and slope, impulse, opposite-delta and reversal magnitude thresholds retain the replica's zero crossings. A multiplicative range around zero has no width. There is no daily dollar cap or position-size feedback. Reference setup: downloads/gdrive/q3q4-forwardtest-full-table__1cVoFqenofyOQT9DX_JQJT3YXg9bc5b_F/Q3Q4_ForwardTest_Full_Table.txt:34."

- Of candidate `s1c`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `InitialStopTicks` 300 (the largest value tested).
- Candidate `s1` scored −0.25. It is the study's choice over the whole grid.
- Candidate `s1b` (the capacity alternative) scored −0.21. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored −0.15. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s1c` (delivered) scored −0.15. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits booked in the clock hours 08:00 to 15:59 Central (the optimizer's log stamps a fill with the end of its bar, so on long bars the fill itself can be earlier), on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the cash-hours sets of the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.11 (the study's final choice on the same days 0.23, the reference set-up −0.17); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.24 (the study's final choice on the same days 0.23, the reference set-up −0.17); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −1.08 (the study's final choice on the same days −0.41, the reference set-up −0.14); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.96 (the study's final choice on the same days −0.41, the reference set-up −0.14). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Capacity alternative (not the class's default): candidate `s1b`.** It is not the default because the delivered settings have the higher final score. It is shown because it earns more at its strict size in the cost model, the smaller of its participation-limit size and its most profitable size searched ("Capacity alternatives"; table "Size" below). Its rows in the tables above are labeled "Capacity alternative". To run it, start from the class's defaults, which are the delivered version's values for NQ and MNQ, set the values below in the strategy's dialog and use the bar period shown. The table lists every setting in which this candidate differs from those defaults on either instrument family, so it also lists settings that go back to the reference set-up's value:

| Setting | Class default | Capacity alternative NQ / MNQ | Capacity alternative ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 5 (delivered, NQ and MNQ) | 5 | 5 |
| `InitialStopTicks` | 300 | 200 | 40 |
| `TrailTriggerTicks` | 200 | 100 | 20 |
| `TrailDistanceTicks` | 100 | 200 | 40 |
| `ForceChangeBars` | 1 | 2 | 2 |

**How the capacity alternative was chosen** (study `ATS_131_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 5 and 8 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 1,152 settings combinations per instrument (576 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 82 of 1,152 combinations (7.12%) ended with a net profit. The median Sharpe was −0.63. For the study's choice, Sharpe was −0.02 (0.67 since 2024), with −$1/day, 3,003 trades and −0.1 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.04 (range-normalized 0.02, 90% bootstrap interval −0.68 to 0.74), $2/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.70 (range-normalized −0.56, 90% bootstrap interval −1.25 to 0.05), −$26/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 1,152 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 42 of 1,152 combinations (3.65%) ended with a net profit. The median Sharpe was −1.08. For the study's choice, Sharpe was −1.31 (−1.06 since 2024), with −$24/day, 2,876 trades and −1.4 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.16 (range-normalized −0.98, 90% bootstrap interval −1.66 to −0.37), −$17/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.11 (range-normalized −0.96, 90% bootstrap interval −1.69 to −0.32), −$20/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 1,152 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.18. The median out-of-sample percentile of the settings chosen in sample was 59% across those splits.

- Of the capacity alternative's settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `EndTime` 153000 (the largest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.02 (the study's final choice on the same days 0.23, the reference set-up −0.64); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.56 (the study's final choice on the same days 0.23, the reference set-up −0.64); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.98 (the study's final choice on the same days −1.24, the reference set-up −1.32); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.96 (the study's final choice on the same days −1.24, the reference set-up −1.32). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1c (delivered) | −0.15 | 0.01 / 0.53 | −0.74 / −0.39 |
| s1h | −0.15 | 0.00 / 0.52 | −0.74 / −0.39 |
| s1b (capacity alternative) | −0.21 | 0.07 / 0.95 | −1.23 / −0.65 |
| s1 | −0.25 | −0.00 / 0.89 | −1.21 / −0.67 |
| reference | −0.88 | −0.77 / −0.87 | −1.16 / −0.73 |

Each candidate's settings where they differ from the reference set-up's (5-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1c`: `StartTime` 83000; `EndTime` 153000; `FlattenAtWindowEnd` off; `InitialStopTicks` 300 on NQ and 60 on ES; `TrailTriggerTicks` 200 on NQ and 40 on ES; `TrailDistanceTicks` 100 on NQ and 20 on ES; `SlopeComparisonBarsAgo` 3.
- `s1h`: `StartTime` 83000; `EndTime` 153000; `InitialStopTicks` 300 on NQ and 60 on ES; `TrailTriggerTicks` 200 on NQ and 40 on ES; `TrailDistanceTicks` 100 on NQ and 20 on ES; `SlopeComparisonBarsAgo` 3.
- `s1b`: `StartTime` 83000; `EndTime` 153000; `FlattenAtWindowEnd` off; `InitialStopTicks` 200 on NQ and 40 on ES; `TrailTriggerTicks` 100 on NQ and 20 on ES; `TrailDistanceTicks` 200 on NQ and 40 on ES; `ForceChangeBars` 2; `SlopeComparisonBarsAgo` 3.
- `s1`: `StartTime` 83000; `EndTime` 153000; `FlattenAtWindowEnd` off; `InitialStopTicks` 200 on NQ and 40 on ES; `TrailTriggerTicks` 200 on NQ and 40 on ES; `TrailDistanceTicks` 100 on NQ and 20 on ES; `ForceChangeBars` 2; `SlopeComparisonBarsAgo` 3.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $3 | 0.11 | 0.3 | $3 | 1 | 0.11 | $97,384 | 1 | 1 | 2 |
| Delivered | NQ | half impact | $3 | 0.11 | 0.3 | $3 | 1 | 0.11 | $97,384 | 1 | 1 | 2 |
| Delivered | MNQ | main | −$1 | −0.18 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | MNQ | half impact | −$1 | −0.18 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | ES | main | −$11 | −0.69 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 10 |
| Delivered | ES | half impact | −$11 | −0.69 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 10 |
| Delivered | MES | main | −$2 | −1.20 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| Delivered | MES | half impact | −$2 | −1.20 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| Capacity alternative (`s1b`) | NQ | main | $4 | 0.11 | 0.3 | $4 | 1 | 0.11 | $118,788 | 1 | 1 | 2 |
| Capacity alternative (`s1b`) | NQ | half impact | $4 | 0.11 | 0.3 | $4 | 1 | 0.11 | $118,788 | 1 | 1 | 2 |
| Capacity alternative (`s1b`) | MNQ | main | −$1 | −0.36 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Capacity alternative (`s1b`) | MNQ | half impact | −$1 | −0.36 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Capacity alternative (`s1b`) | ES | main | −$24 | −1.27 | −0.7 | $0 | 0 | n/a | n/a | 0 | 0 | 10 |
| Capacity alternative (`s1b`) | ES | half impact | −$24 | −1.27 | −0.7 | $0 | 0 | n/a | n/a | 0 | 0 | 10 |
| Capacity alternative (`s1b`) | MES | main | −$3 | −1.46 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| Capacity alternative (`s1b`) | MES | half impact | −$3 | −1.46 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |


### Strategy 1 Enhanced: `Strategy1EnhancedOptimized`

**Delivered: the reference set-up.** Every candidate taken to the final comparison holds trades longer than ten hours, which the reference set-up does not ("The holding rule"; the reference set-up scores 0.28). **A candidate that scores higher is not the default, because it carries trades overnight and the reference set-up does not:** `s1b` scores 0.61, and 9% of its NQ trades and 9% of its ES trades are held more than ten hours (reference set-up: none and none), 97 of those 357 trades into the next calendar day. Its settings and results are under "Alternative" below.

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* The strategy seeks directional momentum when the linear regression of closing prices crosses the volume-weighted moving average. The cross sets the direction. The reference permits longs in the Central-time entry window when the combined hour and volatility score clears the adaptive long threshold and risk limits allow entry. An opposite cross can close the position even when the next entry is blocked.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (634 trades; NQ, 35-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy1EnhancedIndep_NQ` and `par2_Strategy1EnhancedOptimized_NQ`).

*Size:* Entries are sent with NinjaTrader's own `DefaultQuantity` property of the strategy, which the class sets to 1; the class has no size setting of its own.

The class's defaults are the reference set-up (35-minute bars).

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 633 | 44.0 | 4.5 | 39.5 | $61 | $1,458 | 0.67 | 0.64 | $83 | $31,505 | 0.67 / 0.64 | 0.60 |
| Reference set-up | MNQ | 584 | 39.0 | 6.8 | 32.2 | $5 | $149 | 0.51 | 0.30 | $4 | $4,588 | 0.51 / 0.45 | 0.45 |
| Reference set-up | ES | 687 | 3.4 | 1.9 | 1.5 | $6 | $841 | 0.12 | −0.08 | −$6 | $22,792 | 0.12 / 0.04 | 0.07 |
| Reference set-up | MES | 430 | 4.6 | 3.0 | 1.6 | $1 | $102 | 0.10 | −0.05 | −$0.4 | $2,950 | 0.10 / −0.03 | 0.05 |
| Alternative (`s1b`) | NQ | 1,958 | 21.6 | 5.7 | 15.9 | $77 | $2,286 | 0.53 | 0.65 | $124 | $58,555 | 0.53 / 0.46 | 0.36 |
| Alternative (`s1b`) | MNQ | 1,837 | 22.1 | 7.9 | 14.3 | $7 | $232 | 0.46 | 0.56 | $11 | $5,635 | 0.46 / 0.32 | 0.32 |
| Alternative (`s1b`) | ES | 1,968 | 6.1 | 2.1 | 3.9 | $47 | $1,297 | 0.58 | 0.73 | $76 | $26,813 | 0.58 / 0.42 | 0.47 |
| Alternative (`s1b`) | MES | 1,200 | 5.9 | 3.4 | 2.6 | $3 | $147 | 0.32 | 0.33 | $3 | $3,071 | 0.32 / 0.05 | 0.19 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$1,220 (−0.2) | $10,015 (0.7) | $32,235 (2.9) | $4,720 (0.2) | $17,775 (1.0) | $18,830 (0.9) | $30,375 (0.6) | $12,235 (0.7) |
| Reference set-up | MNQ | $728 (2.2) | $229 (0.2) | $1,891 (1.6) | $2,396 (1.0) | $1,239 (0.7) | $2,400 (1.3) | $2,022 (0.4) | −$1,514 (−1.0) |
| Reference set-up | ES | −$2,248 (−0.4) | $6,748 (0.6) | −$2,223 (−0.3) | $7,767 (0.5) | $6,772 (0.7) | −$11,099 (−1.0) | $6,863 (0.3) | $149 (0.0) |
| Reference set-up | MES |  |  | −$48 (−3.4) | $1,307 (0.8) | −$152 (−0.2) | −$846 (−0.8) | −$235 (−0.1) | $809 (1.0) |
| Alternative (`s1b`) | NQ | −$1,845 (−0.2) | $20,695 (0.7) | $20,325 (0.8) | $27,405 (0.7) | −$2,860 (−0.1) | $43,110 (1.2) | $44,675 (0.8) | $4,290 (0.1) |
| Alternative (`s1b`) | MNQ | $120 (0.2) | $2,706 (1.0) | $2,660 (1.1) | $630 (0.2) | −$1,000 (−0.4) | $1,934 (0.6) | $4,610 (0.8) | $1,469 (0.3) |
| Alternative (`s1b`) | ES | −$6,967 (−1.0) | $10,996 (0.6) | $21,470 (1.7) | $18,940 (0.7) | −$4,660 (−0.3) | $20,120 (1.2) | $42,710 (1.2) | −$6,443 (−0.3) |
| Alternative (`s1b`) | MES |  |  | −$50 (−3.4) | $1,268 (0.5) | $133 (0.1) | $1,972 (1.1) | $1,883 (0.5) | −$1,376 (−0.7) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 634 | 259 | 364 | 0 | $0 / $137,790 | 2021: $33,930 / $137,790 |
| Reference set-up | ES | 692 | 259 | 364 | 0 | $0 / $28,788 | 2022: $9,838 / $28,788 |
| Alternative (`s1b`) | NQ | 1,977 | 245 | 574 | 178 | $567,660 / $220,660 | 2025: $51,985 / $220,660 |
| Alternative (`s1b`) | ES | 1,987 | 245 | 595 | 179 | $315,325 / $152,375 | 2025: $49,812 / $152,375 |

**How the settings were chosen** (study `ATS_1Enh_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 21, 28, 35, 42 and 49 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 5,760 settings combinations per instrument (5,760 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 3,447 of 5,760 combinations (59.84%) ended with a net profit. The median Sharpe was 0.09. For the study's choice, Sharpe was 0.60 (1.32 since 2024), with $49/day, 1,012 trades and 19.9 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.26 (range-normalized 0.33, 90% bootstrap interval −0.31 to 1.01), $22/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.40 (range-normalized 0.66, 90% bootstrap interval 0.02 to 1.29), $47/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,760 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 974 of 5,760 combinations (16.91%) ended with a net profit. The median Sharpe was −0.40. For the study's choice, Sharpe was 0.10 (0.66 since 2024), with $4/day, 1,080 trades and 0.6 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.30 (range-normalized −0.31, 90% bootstrap interval −0.97 to 0.32), −$20/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.32 (range-normalized 0.20, 90% bootstrap interval −0.43 to 0.81), $21/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,760 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.34. The median out-of-sample percentile of the settings chosen in sample was 61% across those splits.

*Repeated results.* The 11,520 sets of this grid, counted over both instruments and every bar period, returned 6,320 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The settings that most often changed nothing: `UseAdaptiveDirection` (the same result in 3,040 of the 5,760 groups of sets that differ only in it) and `SessionStartTime` (the same result in 2,880 of the 5,760 groups of sets that differ only in it). The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "Parity uses the January 30 panel on 35-minute NQ bars, the replica's other defaults and one contract; the measured hour scores and the 08:30 to 15:00 window use the platform's Central clock. Bars of 21, 28, 35, 42 and 49 minutes. LinReg and VWMA lengths independently 8, 14 and 20. Switched on and off: short entries, the regime filter, adaptive direction, the session filter, the stop and the target. The session starts at 02:30 (the European session's hours with good scores) or 08:30 and ends at 15:00. MinHMMScore stays at 1: the score is -3 to 3, and lower cutoffs block almost nothing (the filter's switch covers that case). Stop and target 200 and 400 ticks on NQ (50 and 100 points), one fifth of that on ES. The volatility model (ATR 14 over its 20-bar average, cutoffs 0.8 and 1.2), the hour table, the cross itself (CrossoverBars 1), the trailing stop, the week filter and the daily limits stay at the reference; the drawdown limit stays at 9% of a 100,000 account. (Operator's change of the session's grid on 2026-11-30: it had varied MinHMMScore -2 and 1 and one-hour shifts of both session ends and put every set on a 160/320-tick bracket.)"

- Candidate `s1` scored 0.58. It is the study's choice over the whole grid. It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 6% of its NQ trades and 5% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 13 hours). So it cannot be the default ("The holding rule").
- Candidate `s1b` (the alternative) scored 0.61. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings. It carries trades overnight where the reference set-up does not: 9% of its NQ trades and 9% of its ES trades are held more than ten hours (reference set-up: none and none), 97 of those 357 trades into the next calendar day. So it cannot be the default ("The holding rule").
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.33 (the study's final choice on the same days 0.54, the reference set-up 0.97); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.66 (the study's final choice on the same days 0.54, the reference set-up 0.97); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.31 (the study's final choice on the same days 0.04, the reference set-up −0.12); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.20 (the study's final choice on the same days 0.04, the reference set-up −0.12). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**Alternative (not the class's default): candidate `s1b`.** It scores higher on the final comparison than the delivered settings and is not the default because it carries trades overnight, which the reference set-up does not ("The holding rule"). Its rows in the tables above are labeled "Alternative". To run it, start from the class's defaults, which are the delivered version's values for NQ and MNQ, set the values below in the strategy's dialog and use the bar period shown. The table lists every setting in which this candidate differs from those defaults on either instrument family, so it also lists settings that go back to the reference set-up's value:

| Setting | Class default | Alternative NQ / MNQ | Alternative ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 35 (delivered, NQ and MNQ) | 35 | 35 |
| `LinRegPeriod` | 14 | 8 | 8 |
| `UseAdaptiveDirection` | on | off | off |
| `UseSessionFilter` | on | off | off |
| `StopLossTicks` | 40 | 200 | 40 |
| `TakeProfitTicks` | 80 | 400 | 80 |
| `TrailActivationTicks` | 30 | 30 | 6 |
| `TrailStepTicks` | 10 | 10 | 2 |

It comes from the study shown above (`ATS_1Enh_s1`).

- Of the alternative's settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `LinRegPeriod` 8 (the smallest value tested).
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.33 (the study's final choice on the same days 0.54, the reference set-up 0.97); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.66 (the study's final choice on the same days 0.54, the reference set-up 0.97); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.31 (the study's final choice on the same days 0.04, the reference set-up −0.12); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.20 (the study's final choice on the same days 0.04, the reference set-up −0.12). **Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored below the reference set-up in 3 and above it in 1.**

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1b (alternative) | 0.61 | 0.58 / 0.90 | 0.38 / 0.60 |
| s1 | 0.58 | 0.39 / 1.36 | 0.00 / 0.56 |
| reference (delivered) | 0.28 | 0.81 / 0.82 | −0.07 / −0.45 |

Each candidate's settings where they differ from the reference set-up's (35-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1b`: `LinRegPeriod` 8; `UseAdaptiveDirection` off; `UseSessionFilter` off; `StopLossTicks` 200 on NQ and 40 on ES; `TakeProfitTicks` 400 on NQ and 80 on ES; `TrailActivationTicks` 30 on NQ and 6 on ES; `TrailStepTicks` 10 on NQ and 2 on ES.
- `s1`: bar period 28 minutes; `VWMAPeriod` 20; `UseAdaptiveDirection` off; `SessionStartTime` 23000; `UseStopLoss` on; `StopLossTicks` 200 on NQ and 40 on ES; `TakeProfitTicks` 400 on NQ and 80 on ES; `TrailActivationTicks` 30 on NQ and 6 on ES; `TrailStepTicks` 10 on NQ and 2 on ES.

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | main | $61 | 0.67 | 19.7 | $1,234 | 55 | 0.24 | $16,033,623 | 4 | 19 | 0 |
| Reference set-up | NQ | half impact | $61 | 0.67 | 19.7 | $4,087 | 150 | 0.30 | $43,724,325 | 9 | 59 | 0 |
| Reference set-up | MNQ | main | $5 | 0.51 | 16.1 | $75 | 42 | 0.19 | $1,252,911 | 3 | 15 | 0 |
| Reference set-up | MNQ | half impact | $5 | 0.51 | 16.1 | $257 | 150 | 0.18 | $4,474,783 | 7 | 46 | 0 |
| Reference set-up | ES | main | $6 | 0.12 | 0.7 | $18 | 6 | 0.06 | $1,008,783 | 1 | 3 | 2 |
| Reference set-up | ES | half impact | $6 | 0.12 | 0.7 | $48 | 20 | 0.05 | $3,362,651 | 2 | 8 | 2 |
| Reference set-up | MES | main | $1 | 0.10 | 0.8 | $1 | 4 | 0.05 | $81,838 | 1 | 2 | 1 |
| Reference set-up | MES | half impact | $1 | 0.10 | 0.8 | $3 | 10 | 0.04 | $204,594 | 1 | 5 | 1 |
| Alternative (`s1b`) | NQ | main | $77 | 0.53 | 8.0 | $269 | 8 | 0.23 | $3,667,107 | 1 | 4 | 0 |
| Alternative (`s1b`) | NQ | half impact | $77 | 0.53 | 8.0 | $741 | 25 | 0.21 | $11,462,784 | 2 | 10 | 0 |
| Alternative (`s1b`) | MNQ | main | $7 | 0.46 | 7.1 | $25 | 9 | 0.19 | $418,984 | 1 | 4 | 0 |
| Alternative (`s1b`) | MNQ | half impact | $7 | 0.46 | 7.1 | $71 | 27 | 0.18 | $1,257,049 | 2 | 10 | 0 |
| Alternative (`s1b`) | ES | main | $47 | 0.58 | 2.0 | $361 | 19 | 0.23 | $4,941,904 | 2 | 8 | 0 |
| Alternative (`s1b`) | ES | half impact | $47 | 0.58 | 2.0 | $1,141 | 67 | 0.21 | $17,430,050 | 4 | 22 | 0 |
| Alternative (`s1b`) | MES | main | $3 | 0.32 | 1.3 | $8 | 5 | 0.16 | $147,073 | 1 | 3 | 0 |
| Alternative (`s1b`) | MES | half impact | $3 | 0.32 | 1.3 | $19 | 16 | 0.13 | $470,771 | 2 | 7 | 0 |


### Strategy 112: `Strategy112Optimized`

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores −1.05 against −1.12 for the reference set-up: on NQ −1.09 over the whole history and −0.78 for 2024-26 (reference set-up: −2.00 and −1.91), on ES −0.97 and −1.35 (−0.68 and 0.12). **It runs on 8-minute bars, where the reference set-up runs on 2-minute bars.** A count in bars that was left unchanged (a look-back, an indicator period) then covers 4 times as much clock time; one that was changed as well covers its new number of the new bars. The delivered version is the same rule on another clock and does not take the reference set-up's trades; "What changed against the reference set-up" below lists the bar period with the other settings. **Its final score is not above zero.** The score is the average of four risk-adjusted figures (NQ and ES, the whole history and 2024-26), not a sum of dollars: with one contract the delivered settings net −$109,927 on NQ and −$63,032 on ES after costs over the run, and at the strict sizes of the capacity tables they earn nothing on NQ (strict size zero) and nothing on ES (strict size zero). It is the candidate that does least badly on the score; beating the reference set-up is then not the same as paying. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −1.04 on NQ and −1.20 on ES in the years that followed. The study's final choice, made with the whole history in view, scored −0.83 and −0.52 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* Strategy 112 looks for a pullback entry as market activity builds in a clear direction. Its smoothed energy combines range compression, range expansion and a volume surge. Its smoothed direction combines clipped percentage rate of change, OBV relative to its average and signed bar bodies. Energy must rise above its previous value and clear its cutoff, and the absolute direction must clear its own cutoff. A qualifying close quotes a limit on the signaled side, subject to the regime filter and cooldown. HaltAfterSessionExit defaults to true for historical parity. The scored reference, grid and delivered settings use false so historical entries can resume after a session-close exit, as observed in live trading.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (21 trades; NQ, 2-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy112Indep_NQ` and `par2_Strategy112Optimized_NQ`).

*Size:* The class setting `Contracts` (default 1) is the number of contracts of every entry.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered NQ / MNQ | Delivered ES / MES |
|---|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 2 | 8 | 8 |
| `MagnitudeThreshold` | 0.3 | 0.4 | 0.4 |
| `DirectionThreshold` | 0.2 | 0.3 | 0.3 |
| `LongStopTicks` | 25 | 40 | 8 |
| `ShortStopTicks` | 50 | 75 | 15 |
| `LongLimitOffsetTicks` | 12 | 12 | 2 |
| `ShortLimitOffsetTicks` | 6 | 6 | 1 |
| `ProfitTargetTicks` | 330 | 330 | 66 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 7,659 | −1.4 | 7.3 | −8.7 | −$164 | $1,070 | −2.43 | −2.32 | −$173 | $333,761 | −3.29 / −5.46 | −5.66 |
| Reference set-up | MNQ | 7,111 | −1.9 | 9.5 | −11.5 | −$21 | $106 | −3.12 | −3.03 | −$22 | $40,931 | −3.98 / −6.64 | −5.93 |
| Reference set-up | ES | 2,558 | −0.3 | 2.5 | −2.8 | −$44 | $1,229 | −0.57 | −0.05 | −$5 | $129,833 | −0.73 / −1.24 | −1.13 |
| Reference set-up | MES | 1,810 | −1.6 | 3.7 | −5.3 | −$9 | $136 | −1.09 | −1.09 | −$9 | $15,089 | −1.28 / −2.06 | −1.79 |
| **Delivered** | NQ | 1,854 | −4.9 | 7.0 | −11.9 | −$54 | $659 | −1.30 | −1.28 | −$56 | $109,927 | −1.68 / −2.54 | −2.51 |
| **Delivered** | MNQ | 1,696 | 0.9 | 9.1 | −8.3 | −$4 | $67 | −0.85 | −0.50 | −$2 | $7,538 | −1.22 / −2.40 | −1.91 |
| **Delivered** | ES | 2,014 | −0.1 | 2.4 | −2.5 | −$31 | $350 | −1.41 | −1.53 | −$36 | $68,937 | −1.80 / −3.08 | −2.45 |
| **Delivered** | MES | 1,180 | −0.9 | 3.6 | −4.5 | −$5 | $34 | −2.46 | −2.59 | −$5 | $6,958 | −2.88 / −4.67 | −3.64 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$23,615 (−2.1) | −$56,891 (−3.1) | −$33,082 (−2.0) | −$59,109 (−3.4) | −$31,403 (−1.9) | −$28,887 (−1.6) | −$33,488 (−1.7) | −$66,414 (−3.8) |
| Reference set-up | MNQ | −$1,553 (−2.1) | −$5,359 (−3.0) | −$4,573 (−2.8) | −$6,438 (−3.6) | −$6,479 (−4.0) | −$3,302 (−1.9) | −$4,984 (−2.6) | −$8,098 (−4.7) |
| Reference set-up | ES | −$19,953 (−2.6) | −$14,592 (−0.7) | −$26,339 (−1.7) | −$1,427 (−0.1) | −$23,479 (−1.6) | −$8,480 (−0.5) | −$30,463 (−1.3) | $35,372 (1.4) |
| Reference set-up | MES |  |  | $112 (4.4) | −$2,269 (−0.8) | −$2,748 (−1.8) | −$2,579 (−1.6) | −$3,312 (−1.4) | −$1,137 (−0.5) |
| **Delivered** | NQ | −$3,765 (−0.5) | −$21,701 (−2.3) | −$28,798 (−3.2) | −$4,192 (−0.3) | −$10,221 (−0.9) | −$119 (−0.0) | −$12,717 (−1.1) | −$28,415 (−3.1) |
| **Delivered** | MNQ | −$511 (−1.1) | −$2,295 (−2.5) | −$1,143 (−1.1) | −$567 (−0.4) | −$793 (−0.7) | $77 (0.1) | −$892 (−0.8) | −$876 (−0.9) |
| **Delivered** | ES | −$3,502 (−0.7) | −$13,246 (−2.4) | −$141 (−0.0) | −$13,889 (−2.5) | −$5,676 (−1.0) | −$7,987 (−1.4) | −$9,916 (−1.7) | −$8,673 (−1.5) |
| **Delivered** | MES |  |  | −$14 (−3.4) | −$1,651 (−2.8) | −$928 (−1.8) | −$1,318 (−2.5) | −$1,222 (−2.1) | −$1,480 (−3.4) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 7,720 | 11 | 183 | 134 | $78,080 / −$52,065 | 2025: $14,365 / −$52,065 |
| Reference set-up | ES | 2,575 | 102 | 664 | 290 | $205,288 / −$13,312 | 2026: $49,012 / −$13,312 |
| **Delivered** | NQ | 1,872 | 16 | 246 | 28 | $10,745 / −$43,960 | 2024: $8,355 / −$43,960 |
| **Delivered** | ES | 2,037 | 13 | 178 | 12 | $3,312 / −$3,238 | 2021: $6,625 / −$3,238 |

**How the settings were chosen** (study `ATS_112_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 1, 2, 3, 5 and 8 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 5,760 settings combinations per instrument (5,760 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 0 of 5,760 combinations (0.00%) ended with a net profit. The median Sharpe was −1.72. For the study's choice, Sharpe was −0.98 (−0.95 since 2024), with −$41/day, 1,872 trades and −8.9 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.85 (range-normalized −0.77, 90% bootstrap interval −1.48 to −0.10), −$45/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.23 (range-normalized −1.04, 90% bootstrap interval −1.74 to −0.36), −$54/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,760 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 0 of 5,760 combinations (0.00%) ended with a net profit. The median Sharpe was −4.43. For the study's choice, Sharpe was −0.87 (−0.95 since 2024), with −$19/day, 2,037 trades and −1.5 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.88 (range-normalized −0.63, 90% bootstrap interval −1.36 to 0.02), −$20/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −1.41 (range-normalized −1.20, 90% bootstrap interval −1.90 to −0.49), −$32/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,760 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.01. The median out-of-sample percentile of the settings chosen in sample was 99% across those splits.

*The note written with the grid, before the runs (quoted as written; paths are in the archive):* "The April 22 post specifies NQ, 90-second bars, one contract and the panel defaults. All 24 published back-test trades occurred in the first four trading sessions before historical entries halted, while the author's forward test recorded 811 trades in 113 days. The full study uses Minute 2 as its reference because minute data cover 2019-01-02 through 2026-11-13. Minute 1 and Minute 3 bracket that reference, and Minute 5 and Minute 8 test slower sampling. MagnitudeThreshold 0.20/0.30/0.40 and DirectionThreshold 0.10/0.20/0.30 bracket each panel gate to test the trade-off between marginal signals and selectivity. NQ crosses long limit offsets of 12/20 ticks with short offsets of 6/10 ticks to test the panel and a deeper pullback on each side. ES crosses 2/4 with 1/2. All four Cartesian pairs per instrument use resting limits. Long offsets are at least as deep as short offsets, including the equal 2/2 ES pair after whole-tick rounding. Zero would switch the affected side to market entry. NQ long stop distances of 25/40 ticks and short stops of 50/75 test the panel and a wider adverse excursion on each side. Targets of 220/330 ticks compare an earlier exit with the full panel target. ES uses one fifth of each NQ tick distance, rounded to whole ticks for offsets, giving long stops 5/8, short stops 10/15, and targets 44/66. MNQ and MES inherit their mini's tick distances and one-contract size. Three or five bars of smoothing test a quicker response against the panel's smoothing. Switching the 500-bar regime fade filter off or on measures its contribution while keeping its period and direction fixed. The 5,760 sets per instrument prioritize these gates, entry prices and brackets. The cooldown stays at 10 bars, compression at 0.4, and all component windows at their defaults. The MFE stop identified in R10 moves the stop to average entry after a completed bar reaches the trigger. It stays disabled at zero in this grid. Both sides remain enabled throughout the session. Adaptive, rotation and error correction stay off. The shared ramp start/width, three direction weights and symmetric ROC clip retain their replica values. For integration append this object to ATS_OPT as for extra_1Enh.json and place its class at the declared relative source path. The existing study override carries HaltAfterSessionExit=false. atsfinal.reference merges parity, then new_settings, then study, so the final reference runs on both minis and micros retain the panel's prices in ticks and continue after a historical session exit. atsrun.stage1_specs reads the explicit false in each stage1 grid via ats_opt.stage1_grid. The selected settings carry false into candidate runs and delivery. Keep parity limited to replica settings and the new_settings default true so mkqueue.backtest uses the historical halt for both parity runs. The existing runner supports this separation without a code change."

- Of candidate `s1`'s settings, these are on the edge of the grid (among the settings the grid gives three or more values; with two values a setting is always at one end), so the search did not find where a further step stops helping: `DirectionThreshold` 0.3 (the largest value tested); `MagnitudeThreshold` 0.4 (the largest value tested); `BarMinutes` 8 (the largest value tested).
- Candidate `s1` (delivered) scored −1.05. It is the study's choice over the whole grid.
- Candidate `s1b` scored −1.15. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Walk-forward inside the grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.77 (the study's final choice on the same days −0.83, the reference set-up −1.22); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.04 (the study's final choice on the same days −0.83, the reference set-up −1.22); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.63 (the study's final choice on the same days −0.52, the reference set-up −2.97); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −1.20 (the study's final choice on the same days −0.52, the reference set-up −2.97). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1 (delivered) | −1.05 | −1.09 / −0.78 | −0.97 / −1.35 |
| reference | −1.12 | −2.00 / −1.91 | −0.68 / 0.12 |
| s1b | −1.15 | −1.08 / −0.47 | −1.22 / −1.84 |

Each candidate's settings where they differ from the reference set-up's (2-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: bar period 8 minutes; `MagnitudeThreshold` 0.4; `DirectionThreshold` 0.3; `LongStopTicks` 40 on NQ and 8 on ES; `ShortStopTicks` 75 on NQ and 15 on ES; `LongLimitOffsetTicks` 12 on NQ and 2 on ES; `ShortLimitOffsetTicks` 6 on NQ and 1 on ES; `ProfitTargetTicks` 330 on NQ and 66 on ES.
- `s1b`: bar period 8 minutes; `MagnitudeThreshold` 0.4; `LongStopTicks` 40 on NQ and 8 on ES; `ShortStopTicks` 75 on NQ and 15 on ES; `LongLimitOffsetTicks` 12 on NQ and 2 on ES; `ShortLimitOffsetTicks` 10 on NQ and 2 on ES; `ProfitTargetTicks` 330 on NQ and 66 on ES.

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **NQ and MNQ: candidate `s1b`** scores −0.58 against −0.77 for the delivered settings: NQ −$55 a day, Sharpe −1.17 (delivered −$54, −1.30); MNQ −$3 a day, Sharpe −0.56 (delivered −$4, −0.85). To run it there: 8-minute bars, and set `DirectionThreshold` = 0.2, `ShortLimitOffsetTicks` = 10 (the class's other defaults stay).
- **ES and MES: the reference set-up** scores −0.58 against −1.66 for the delivered settings: ES −$44 a day, Sharpe −0.57 (delivered −$31, −1.41); MES −$9 a day, Sharpe −1.09 (delivered −$5, −2.46). To run it there: 2-minute bars, and set `MagnitudeThreshold` = 0.3, `DirectionThreshold` = 0.2, `LongStopTicks` = 25, `ShortStopTicks` = 50 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | −$54 | −1.30 | −5.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | NQ | half impact | −$54 | −1.30 | −5.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MNQ | main | −$4 | −0.85 | −4.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MNQ | half impact | −$4 | −0.85 | −4.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | ES | main | −$31 | −1.41 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | ES | half impact | −$31 | −1.41 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| Delivered | MES | main | −$5 | −2.46 | −2.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Delivered | MES | half impact | −$5 | −2.46 | −2.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |



## Carrying capacity

You asked for versions that can trade as many contracts as possible without hurting returns, with $50 million of assets as the eventual aim. This section says what the cost model gives for the delivered versions at larger sizes, and what stands in the way. Everything here is model output on back-test trade lists. No order of more than one contract was ever sent, and the model has not been calibrated to real fills.

**How size is costed.** The cost model prices each run's trade list again with N contracts per entry:

- For a market or stop order, which is sent at once, the model takes the greater of two impact estimates on top of spread and fees. One uses the instrument's minute volatility and expected minute volume. The other uses the mini's daily volatility and the daily volume of the mini and its micro together, in mini equivalents. For an order of N contracts in the main scenario, the model multiplies that estimate by (√N − 1) to get the impact per contract. A single order of one contract therefore pays no impact; orders of one version on one side in one minute count as one larger order.
- A target is a resting limit order. It is filled only up to a share of the volume that traded at or through its price in that minute; the rest leaves at market at the following minutes' opens and pays for it.
- Each minute has a participation limit: the largest order the model accepts in that minute without counting a breach. It is the smaller of two amounts. One is a share of the volume the model expects in the instrument's own book (for an order sent at once: 0.75% for NQ, 1% for ES, 0.5% for MNQ and 0.75% for MES in the base parameters). The other is the mini's share of the volume of the mini and its micro together, in which the micro's volume counts at half, ten micros to one mini (in the conservative parameters it does not count at all). The model flags a market or stop order above this forecast limit; it does not refuse the fill. For the unfilled part of a target, it uses the smaller of forecast and realized volume in each book. It flags the exit if the whole remainder exceeds the limit at the first open or if any order used to liquidate it exceeds its own minute's limit.

**How the sizes were searched, and how to read the table.** N goes up from 1 one contract at a time. The search ends at 150 contracts, or earlier once eight sizes in a row have brought no new best profit and the three other searches below have each met their first failing size.

- "Most net $/day among the sizes searched" is the best daily result among holding no position and the consecutive sizes reached before the search stopped. "At N contracts" gives the winning size. A size priced separately for the cost table counts only if the consecutive search reaches it. A winning size of 150 reaches the search ceiling, and the search does not show that every larger size earns less.
- "N keeping 90%" and "N keeping 2/3" are the last size of the unbroken run of sizes, from 1 upward, at which the Sharpe ratio is still that share of the one-contract Sharpe ratio.
- "N within the participation limit" is the last size of the unbroken run from 1 upward at which the model could close every position and both participation tests pass. No more than 10% of entries may be flagged. Separately, no more than 10% of exits needing market execution may be flagged. These include market and stop exits and unfilled target remainders. Each trade counts at most once in the exit test. Zero means the test already fails at one contract. It does not mean that one contract cannot be traded.
- "Capital carried" is the daily standard deviation of net profit at that size divided by 0.5%: the account size for which that position has a volatility of 0.5% a day (about 8% a year). The 0.5% is my assumption; halve it and every capital figure doubles, with half the return on capital. It describes the volatility of a back-test, not what can be executed.
- "Break-even extra slippage" is how many more ticks per side one contract could lose before its net profit is zero. Where it is negative, it is the cost per side the version would have to save to break even.
- The second row of each pair ("half impact") halves the model's size-dependent impact, as a sensitivity.

A class sends the size its own code gives it ("Installing and running", "Size"); these tables multiply a trade list, they do not show that a class can be set to that size without a change to its source.

| Strategy | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | NQ | main | $160 | 1.10 | 11.7 | $925 | 14 | 0.45 | $6,530,662 | 2 | 6 | 2 |
| 115 | NQ | half impact | $161 | 1.11 | 11.9 | $2,884 | 49 | 0.40 | $22,866,515 | 3 | 16 | 2 |
| 115 | MNQ | main | $15 | 1.00 | 10.9 | $96 | 16 | 0.40 | $758,987 | 2 | 7 | 1 |
| 115 | MNQ | half impact | $15 | 1.01 | 11.0 | $303 | 55 | 0.37 | $2,609,591 | 4 | 18 | 1 |
| 115 | ES | main | $60 | 0.80 | 1.7 | $401 | 17 | 0.31 | $4,062,728 | 2 | 7 | 9 |
| 115 | ES | half impact | $60 | 0.81 | 1.7 | $1,274 | 58 | 0.29 | $13,862,674 | 4 | 19 | 9 |
| 115 | MES | main | $5 | 0.57 | 1.4 | $14 | 6 | 0.27 | $162,602 | 1 | 3 | 5 |
| 115 | MES | half impact | $5 | 0.58 | 1.4 | $38 | 20 | 0.22 | $542,237 | 2 | 8 | 5 |
| 134 | NQ | main | $41 | 0.59 | 10.0 | $267 | 16 | 0.24 | $3,546,252 | 2 | 7 | 3 |
| 134 | NQ | half impact | $41 | 0.59 | 10.0 | $824 | 55 | 0.21 | $12,192,120 | 4 | 18 | 3 |
| 134 | MNQ | main | $4 | 0.52 | 8.9 | $26 | 18 | 0.20 | $404,818 | 2 | 7 | 1 |
| 134 | MNQ | half impact | $4 | 0.52 | 8.9 | $82 | 61 | 0.19 | $1,371,992 | 4 | 20 | 1 |
| 134 | ES | main | $11 | 0.33 | 1.1 | $57 | 13 | 0.13 | $1,354,288 | 2 | 6 | 12 |
| 134 | ES | half impact | $11 | 0.33 | 1.1 | $169 | 42 | 0.12 | $4,375,520 | 3 | 15 | 12 |
| 134 | MES | main | $0.3 | 0.09 | 0.3 | $0.3 | 2 | 0.04 | $23,426 | 1 | 1 | 7 |
| 134 | MES | half impact | $0.3 | 0.09 | 0.3 | $1 | 3 | 0.05 | $35,138 | 1 | 2 | 7 |
| 2 Enhanced | NQ | main | $25 | 1.21 | 9.0 | $204 | 19 | 0.52 | $1,239,320 | 2 | 9 | 0 |
| 2 Enhanced | NQ | half impact | $25 | 1.21 | 9.0 | $644 | 81 | 0.36 | $5,641,661 | 5 | 21 | 0 |
| 2 Enhanced | MNQ | main | $2 | 0.95 | 7.2 | $13 | 16 | 0.38 | $106,934 | 2 | 7 | 0 |
| 2 Enhanced | MNQ | half impact | $2 | 0.95 | 7.2 | $41 | 57 | 0.33 | $394,879 | 4 | 15 | 0 |
| 2 Enhanced | ES | main | $3 | 0.25 | 0.4 | $6 | 4 | 0.13 | $137,759 | 1 | 2 | 3 |
| 2 Enhanced | ES | half impact | $3 | 0.25 | 0.4 | $14 | 13 | 0.10 | $448,116 | 2 | 5 | 3 |
| 2 Enhanced | MES | main | $0.1 | 0.11 | 0.2 | $0.1 | 1 | 0.11 | $3,474 | 1 | 1 | 1 |
| 2 Enhanced | MES | half impact | $0.1 | 0.11 | 0.2 | $0.2 | 2 | 0.07 | $6,954 | 1 | 2 | 1 |
| 159 | NQ | main | $52 | 0.68 | 6.6 | $175 | 8 | 0.29 | $1,896,633 | 1 | 4 | 3 |
| 159 | NQ | half impact | $52 | 0.69 | 6.7 | $486 | 24 | 0.27 | $5,683,704 | 2 | 10 | 3 |
| 159 | MNQ | main | $5 | 0.67 | 6.5 | $21 | 10 | 0.28 | $240,831 | 1 | 5 | 2 |
| 159 | MNQ | half impact | $5 | 0.68 | 6.5 | $60 | 30 | 0.27 | $720,765 | 3 | 12 | 2 |
| 159 | ES | main | −$15 | −0.39 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 11 |
| 159 | ES | half impact | −$15 | −0.38 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 11 |
| 159 | MES | main | −$3 | −0.75 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| 159 | MES | half impact | −$3 | −0.75 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| 210A | NQ | main | $96 | 0.74 | 10.4 | $605 | 16 | 0.29 | $6,576,906 | 2 | 7 | 0 |
| 210A | NQ | half impact | $96 | 0.74 | 10.4 | $1,817 | 53 | 0.27 | $21,765,373 | 3 | 18 | 0 |
| 210A | MNQ | main | $9 | 0.69 | 10.0 | $55 | 15 | 0.28 | $618,063 | 2 | 6 | 0 |
| 210A | MNQ | half impact | $9 | 0.69 | 10.0 | $164 | 50 | 0.25 | $2,055,841 | 3 | 17 | 0 |
| 210A | ES | main | −$6 | −0.08 | −0.3 | $0 | 0 | n/a | n/a | 0 | 0 | 3 |
| 210A | ES | half impact | −$6 | −0.08 | −0.3 | $0 | 0 | n/a | n/a | 0 | 0 | 3 |
| 210A | MES | main | −$0.4 | −0.05 | −0.2 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 210A | MES | half impact | −$0.4 | −0.05 | −0.2 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 5 Enhanced | NQ | main | −$9 | −0.11 | −1.7 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 5 Enhanced | NQ | half impact | −$9 | −0.11 | −1.7 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 5 Enhanced | MNQ | main | −$1 | −0.12 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 5 Enhanced | MNQ | half impact | −$1 | −0.12 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 5 Enhanced | ES | main | $27 | 0.53 | 1.9 | $177 | 16 | 0.22 | $2,570,906 | 2 | 7 | 1 |
| 5 Enhanced | ES | half impact | $27 | 0.53 | 1.9 | $549 | 55 | 0.20 | $8,838,269 | 4 | 19 | 1 |
| 5 Enhanced | MES | main | $3 | 0.50 | 2.0 | $12 | 10 | 0.21 | $181,433 | 1 | 4 | 0 |
| 5 Enhanced | MES | half impact | $3 | 0.50 | 2.0 | $34 | 31 | 0.19 | $562,463 | 3 | 11 | 0 |
| 210B | NQ | main | $112 | 0.68 | 9.1 | $506 | 11 | 0.28 | $5,829,113 | 1 | 5 | 0 |
| 210B | NQ | half impact | $112 | 0.68 | 9.1 | $1,417 | 32 | 0.27 | $16,931,386 | 3 | 12 | 0 |
| 210B | MNQ | main | $10 | 0.61 | 8.3 | $45 | 10 | 0.26 | $536,286 | 1 | 5 | 0 |
| 210B | MNQ | half impact | $10 | 0.61 | 8.3 | $124 | 32 | 0.23 | $1,714,057 | 3 | 12 | 0 |
| 210B | ES | main | −$3 | −0.03 | −0.1 | $0 | 0 | n/a | n/a | 0 | 0 | 3 |
| 210B | ES | half impact | −$3 | −0.03 | −0.1 | $0 | 0 | n/a | n/a | 0 | 0 | 3 |
| 210B | MES | main | −$1 | −0.10 | −0.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 210B | MES | half impact | −$1 | −0.10 | −0.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 130 | NQ | main | −$7 | −0.33 | −1.6 | $0 | 0 | n/a | n/a | 0 | 0 | 2 |
| 130 | NQ | half impact | −$7 | −0.33 | −1.6 | $0 | 0 | n/a | n/a | 0 | 0 | 2 |
| 130 | MNQ | main | −$1 | −0.42 | −2.1 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 130 | MNQ | half impact | −$1 | −0.42 | −2.1 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 130 | ES | main | −$8 | −0.77 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 9 |
| 130 | ES | half impact | −$8 | −0.77 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 9 |
| 130 | MES | main | −$1 | −1.30 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| 130 | MES | half impact | −$1 | −1.30 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| 4 Enhanced | NQ | main | $40 | 0.41 | 20.4 | $383 | 25 | 0.16 | $7,778,312 | 2 | 10 | 0 |
| 4 Enhanced | NQ | half impact | $40 | 0.41 | 20.5 | $1,269 | 88 | 0.15 | $27,379,493 | 5 | 28 | 0 |
| 4 Enhanced | MNQ | main | $6 | 0.66 | 33.3 | $201 | 86 | 0.24 | $2,684,741 | 5 | 28 | 0 |
| 4 Enhanced | MNQ | half impact | $6 | 0.66 | 33.4 | $552 | 150 | 0.37 | $4,675,420 | 12 | 92 | 0 |
| 4 Enhanced | ES | main | −$6 | −0.11 | −1.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4 Enhanced | ES | half impact | −$5 | −0.11 | −1.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4 Enhanced | MES | main | $2 | 0.35 | 4.1 | $20 | 25 | 0.13 | $474,447 | 2 | 9 | 0 |
| 4 Enhanced | MES | half impact | $2 | 0.35 | 4.2 | $66 | 88 | 0.13 | $1,670,102 | 5 | 28 | 0 |
| 4455 | NQ | main | −$0.2 | −0.01 | −0.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4455 | NQ | half impact | −$0.2 | −0.01 | −0.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4455 | MNQ | main | −$0.5 | −0.13 | −3.6 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4455 | MNQ | half impact | −$0.5 | −0.13 | −3.6 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4455 | ES | main | −$4 | −0.20 | −1.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4455 | ES | half impact | −$4 | −0.20 | −1.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4455 | MES | main | −$0.3 | −0.14 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 4455 | MES | half impact | −$0.3 | −0.14 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 133 | NQ | main | −$53 | −4.90 | −3.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 133 | NQ | half impact | −$53 | −4.90 | −3.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 133 | MNQ | main | −$7 | −5.86 | −4.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 133 | MNQ | half impact | −$7 | −5.86 | −4.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 133 | ES | main | −$36 | −2.79 | −1.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 133 | ES | half impact | −$36 | −2.79 | −1.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 133 | MES | main | −$6 | −4.60 | −2.7 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 133 | MES | half impact | −$6 | −4.60 | −2.7 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 101v2 | NQ | main | −$5 | −0.44 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 4 |
| 101v2 | NQ | half impact | −$5 | −0.44 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 4 |
| 101v2 | MNQ | main | −$1 | −1.02 | −4.5 | $0 | 0 | n/a | n/a | 0 | 0 | 2 |
| 101v2 | MNQ | half impact | −$1 | −1.02 | −4.5 | $0 | 0 | n/a | n/a | 0 | 0 | 2 |
| 101v2 | ES | main | −$3 | −0.23 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 9 |
| 101v2 | ES | half impact | −$3 | −0.23 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 9 |
| 101v2 | MES | main | −$1 | −0.61 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 7 |
| 101v2 | MES | half impact | −$1 | −0.61 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 7 |
| 120a Enhanced (July) | NQ | main | $63 | 0.37 | 6.4 | $203 | 7 | 0.17 | $3,868,390 | 1 | 4 | 0 |
| 120a Enhanced (July) | NQ | half impact | $63 | 0.37 | 6.4 | $490 | 19 | 0.15 | $10,487,260 | 2 | 8 | 0 |
| 120a Enhanced (July) | MNQ | main | $5 | 0.28 | 5.1 | $13 | 6 | 0.12 | $338,061 | 1 | 3 | 0 |
| 120a Enhanced (July) | MNQ | half impact | $5 | 0.28 | 5.1 | $31 | 16 | 0.11 | $901,239 | 2 | 6 | 0 |
| 120a Enhanced (July) | ES | main | $25 | 0.26 | 1.0 | $100 | 10 | 0.10 | $3,067,762 | 1 | 4 | 2 |
| 120a Enhanced (July) | ES | half impact | $25 | 0.26 | 1.0 | $281 | 30 | 0.10 | $9,203,869 | 2 | 11 | 2 |
| 120a Enhanced (July) | MES | main | $1 | 0.10 | 0.4 | $1 | 2 | 0.06 | $67,535 | 1 | 1 | 0 |
| 120a Enhanced (July) | MES | half impact | $1 | 0.10 | 0.4 | $2 | 4 | 0.05 | $135,083 | 1 | 2 | 0 |
| 3 Enhanced (February) | NQ | main | −$14 | −0.25 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 3 Enhanced (February) | NQ | half impact | −$14 | −0.25 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 3 Enhanced (February) | MNQ | main | −$6 | −0.84 | −2.3 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 3 Enhanced (February) | MNQ | half impact | −$6 | −0.84 | −2.3 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 3 Enhanced (February) | ES | main | −$41 | −1.45 | −1.0 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 3 Enhanced (February) | ES | half impact | −$41 | −1.45 | −1.0 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 3 Enhanced (February) | MES | main | −$10 | −2.73 | −1.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 3 Enhanced (February) | MES | half impact | −$10 | −2.73 | −1.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 3 Enhanced (July) | NQ | main | $117 | 0.59 | 4.7 | $204 | 3 | 0.34 | $1,891,537 | 1 | 2 | 0 |
| 3 Enhanced (July) | NQ | half impact | $124 | 0.63 | 5.0 | $514 | 10 | 0.26 | $6,317,060 | 1 | 4 | 0 |
| 3 Enhanced (July) | MNQ | main | $10 | 0.50 | 4.0 | $17 | 3 | 0.28 | $193,201 | 1 | 2 | 0 |
| 3 Enhanced (July) | MNQ | half impact | $11 | 0.53 | 4.3 | $42 | 9 | 0.23 | $580,172 | 1 | 4 | 0 |
| 3 Enhanced (July) | ES | main | $2 | 0.01 | 0.0 | $2 | 1 | 0.01 | $337,699 | 1 | 1 | 2 |
| 3 Enhanced (July) | ES | half impact | $4 | 0.03 | 0.1 | $4 | 1 | 0.03 | $337,441 | 1 | 1 | 2 |
| 3 Enhanced (July) | MES | main | $1 | 0.07 | 0.1 | $1 | 1 | 0.07 | $37,620 | 1 | 1 | 0 |
| 3 Enhanced (July) | MES | half impact | $1 | 0.10 | 0.2 | $1 | 1 | 0.10 | $37,581 | 1 | 1 | 0 |
| 120a (June) | NQ | main | $131 | 0.68 | 11.0 | $881 | 17 | 0.27 | $10,429,704 | 2 | 7 | 0 |
| 120a (June) | NQ | half impact | $131 | 0.68 | 11.0 | $2,786 | 56 | 0.26 | $34,524,800 | 3 | 20 | 0 |
| 120a (June) | MNQ | main | $11 | 0.55 | 9.1 | $62 | 15 | 0.21 | $935,611 | 2 | 6 | 0 |
| 120a (June) | MNQ | half impact | $11 | 0.55 | 9.1 | $190 | 50 | 0.19 | $3,123,914 | 3 | 16 | 0 |
| 120a (June) | ES | main | $69 | 0.65 | 2.3 | $915 | 35 | 0.24 | $11,858,328 | 3 | 12 | 0 |
| 120a (June) | ES | half impact | $69 | 0.65 | 2.3 | $2,841 | 101 | 0.26 | $34,210,107 | 6 | 41 | 0 |
| 120a (June) | MES | main | $7 | 0.61 | 2.4 | $55 | 19 | 0.25 | $699,395 | 2 | 8 | 0 |
| 120a (June) | MES | half impact | $7 | 0.61 | 2.4 | $162 | 61 | 0.23 | $2,246,194 | 4 | 23 | 0 |
| 131 | NQ | main | $3 | 0.11 | 0.3 | $3 | 1 | 0.11 | $97,384 | 1 | 1 | 2 |
| 131 | NQ | half impact | $3 | 0.11 | 0.3 | $3 | 1 | 0.11 | $97,384 | 1 | 1 | 2 |
| 131 | MNQ | main | −$1 | −0.18 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 131 | MNQ | half impact | −$1 | −0.18 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 131 | ES | main | −$11 | −0.69 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 10 |
| 131 | ES | half impact | −$11 | −0.69 | −0.5 | $0 | 0 | n/a | n/a | 0 | 0 | 10 |
| 131 | MES | main | −$2 | −1.20 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| 131 | MES | half impact | −$2 | −1.20 | −0.9 | $0 | 0 | n/a | n/a | 0 | 0 | 5 |
| 1 Enhanced | NQ | main | $61 | 0.67 | 19.7 | $1,234 | 55 | 0.24 | $16,033,623 | 4 | 19 | 0 |
| 1 Enhanced | NQ | half impact | $61 | 0.67 | 19.7 | $4,087 | 150 | 0.30 | $43,724,325 | 9 | 59 | 0 |
| 1 Enhanced | MNQ | main | $5 | 0.51 | 16.1 | $75 | 42 | 0.19 | $1,252,911 | 3 | 15 | 0 |
| 1 Enhanced | MNQ | half impact | $5 | 0.51 | 16.1 | $257 | 150 | 0.18 | $4,474,783 | 7 | 46 | 0 |
| 1 Enhanced | ES | main | $6 | 0.12 | 0.7 | $18 | 6 | 0.06 | $1,008,783 | 1 | 3 | 2 |
| 1 Enhanced | ES | half impact | $6 | 0.12 | 0.7 | $48 | 20 | 0.05 | $3,362,651 | 2 | 8 | 2 |
| 1 Enhanced | MES | main | $1 | 0.10 | 0.8 | $1 | 4 | 0.05 | $81,838 | 1 | 2 | 1 |
| 1 Enhanced | MES | half impact | $1 | 0.10 | 0.8 | $3 | 10 | 0.04 | $204,594 | 1 | 5 | 1 |
| 112 | NQ | main | −$54 | −1.30 | −5.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | NQ | half impact | −$54 | −1.30 | −5.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | MNQ | main | −$4 | −0.85 | −4.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | MNQ | half impact | −$4 | −0.85 | −4.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | ES | main | −$31 | −1.41 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 112 | ES | half impact | −$31 | −1.41 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 112 | MES | main | −$5 | −2.46 | −2.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | MES | half impact | −$5 | −2.46 | −2.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |

**The delivered versions as one book.** One contract of each, same instrument, daily profits added up (days on which a strategy has no trade count as zero). The table appears once two or more strategies are in this folder:

**NQ, one contract of each of 19 strategies** (2035 common session days): net $758/day, daily sd $10,730, Sharpe 1.12, max drawdown $151,453, worst day −$53,181; since 2024: $1,824/day, Sharpe 2.05. Capital this carries at 0.5% daily volatility: $2,146,003.

Correlation of the daily net profits (one contract each):

| | 115 | 134 | 2 Enhanced | 159 | 210A | 5 Enhanced | 210B | 130 | 4 Enhanced | 4455 | 133 | 101v2 | 120a Enhanced (July) | 3 Enhanced (February) | 3 Enhanced (July) | 120a (June) | 131 | 1 Enhanced | 112 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | 1.00 | 0.12 | 0.03 | 0.18 | 0.11 | 0.08 | 0.20 | 0.02 | 0.06 | −0.06 | 0.01 | 0.03 | −0.08 | 0.02 | 0.26 | −0.04 | 0.21 | 0.05 | 0.09 |
| 134 | 0.12 | 1.00 | −0.01 | 0.10 | 0.07 | −0.02 | 0.05 | −0.04 | 0.01 | 0.02 | −0.04 | −0.00 | −0.12 | −0.03 | 0.08 | −0.09 | 0.12 | −0.09 | −0.00 |
| 2 Enhanced | 0.03 | −0.01 | 1.00 | 0.04 | 0.11 | 0.06 | 0.09 | 0.02 | −0.01 | −0.02 | 0.00 | −0.02 | 0.01 | 0.02 | 0.10 | 0.04 | 0.02 | 0.07 | 0.02 |
| 159 | 0.18 | 0.10 | 0.04 | 1.00 | 0.28 | 0.12 | 0.31 | 0.01 | 0.04 | −0.00 | 0.00 | −0.01 | −0.12 | 0.01 | 0.27 | −0.05 | 0.14 | 0.24 | 0.08 |
| 210A | 0.11 | 0.07 | 0.11 | 0.28 | 1.00 | 0.12 | 0.74 | 0.06 | 0.14 | −0.00 | 0.08 | 0.01 | −0.09 | −0.04 | 0.44 | −0.02 | 0.05 | 0.34 | 0.03 |
| 5 Enhanced | 0.08 | −0.02 | 0.06 | 0.12 | 0.12 | 1.00 | 0.17 | 0.02 | −0.00 | 0.00 | −0.02 | 0.03 | −0.10 | −0.03 | 0.21 | −0.07 | 0.06 | 0.03 | 0.03 |
| 210B | 0.20 | 0.05 | 0.09 | 0.31 | 0.74 | 0.17 | 1.00 | 0.06 | 0.15 | −0.01 | 0.05 | 0.04 | −0.15 | 0.02 | 0.47 | −0.06 | 0.11 | 0.26 | 0.07 |
| 130 | 0.02 | −0.04 | 0.02 | 0.01 | 0.06 | 0.02 | 0.06 | 1.00 | 0.05 | 0.02 | −0.02 | 0.00 | −0.00 | −0.01 | 0.07 | 0.00 | 0.03 | 0.06 | 0.03 |
| 4 Enhanced | 0.06 | 0.01 | −0.01 | 0.04 | 0.14 | −0.00 | 0.15 | 0.05 | 1.00 | 0.06 | 0.01 | 0.02 | −0.09 | −0.02 | 0.05 | −0.05 | 0.04 | −0.05 | 0.04 |
| 4455 | −0.06 | 0.02 | −0.02 | −0.00 | −0.00 | 0.00 | −0.01 | 0.02 | 0.06 | 1.00 | −0.04 | 0.00 | −0.04 | −0.03 | 0.03 | −0.01 | −0.01 | −0.04 | 0.01 |
| 133 | 0.01 | −0.04 | 0.00 | 0.00 | 0.08 | −0.02 | 0.05 | −0.02 | 0.01 | −0.04 | 1.00 | 0.02 | 0.01 | −0.00 | 0.03 | 0.02 | −0.01 | 0.04 | 0.01 |
| 101v2 | 0.03 | −0.00 | −0.02 | −0.01 | 0.01 | 0.03 | 0.04 | 0.00 | 0.02 | 0.00 | 0.02 | 1.00 | 0.00 | 0.02 | 0.03 | −0.00 | −0.02 | 0.00 | −0.02 |
| 120a Enhanced (July) | −0.08 | −0.12 | 0.01 | −0.12 | −0.09 | −0.10 | −0.15 | −0.00 | −0.09 | −0.04 | 0.01 | 0.00 | 1.00 | 0.04 | −0.08 | 0.83 | −0.04 | 0.24 | −0.05 |
| 3 Enhanced (February) | 0.02 | −0.03 | 0.02 | 0.01 | −0.04 | −0.03 | 0.02 | −0.01 | −0.02 | −0.03 | −0.00 | 0.02 | 0.04 | 1.00 | −0.00 | 0.04 | 0.00 | 0.02 | 0.01 |
| 3 Enhanced (July) | 0.26 | 0.08 | 0.10 | 0.27 | 0.44 | 0.21 | 0.47 | 0.07 | 0.05 | 0.03 | 0.03 | 0.03 | −0.08 | −0.00 | 1.00 | −0.03 | 0.15 | 0.26 | 0.07 |
| 120a (June) | −0.04 | −0.09 | 0.04 | −0.05 | −0.02 | −0.07 | −0.06 | 0.00 | −0.05 | −0.01 | 0.02 | −0.00 | 0.83 | 0.04 | −0.03 | 1.00 | −0.06 | 0.22 | −0.03 |
| 131 | 0.21 | 0.12 | 0.02 | 0.14 | 0.05 | 0.06 | 0.11 | 0.03 | 0.04 | −0.01 | −0.01 | −0.02 | −0.04 | 0.00 | 0.15 | −0.06 | 1.00 | 0.03 | 0.05 |
| 1 Enhanced | 0.05 | −0.09 | 0.07 | 0.24 | 0.34 | 0.03 | 0.26 | 0.06 | −0.05 | −0.04 | 0.04 | 0.00 | 0.24 | 0.02 | 0.26 | 0.22 | 0.03 | 1.00 | −0.01 |
| 112 | 0.09 | −0.00 | 0.02 | 0.08 | 0.03 | 0.03 | 0.07 | 0.03 | 0.04 | 0.01 | 0.01 | −0.02 | −0.05 | 0.01 | 0.07 | −0.03 | 0.05 | −0.01 | 1.00 |

By year (net $/day, Sharpe): 2019: −$259, −1.1; 2020: $401, 0.8; 2021: $496, 1.1; 2022: −$235, −0.3; 2023: $321, 0.6; 2024: $1,487, 2.3; 2025: $2,031, 2.0; 2026: $1,971, 2.1.

**ES, one contract of each of 19 strategies** (2035 common session days): net $37/day, daily sd $5,725, Sharpe 0.10, max drawdown $278,168, worst day −$22,112; since 2024: $469/day, Sharpe 1.08. Capital this carries at 0.5% daily volatility: $1,144,926.

Correlation of the daily net profits (one contract each):

| | 115 | 134 | 2 Enhanced | 159 | 210A | 5 Enhanced | 210B | 130 | 4 Enhanced | 4455 | 133 | 101v2 | 120a Enhanced (July) | 3 Enhanced (February) | 3 Enhanced (July) | 120a (June) | 131 | 1 Enhanced | 112 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | 1.00 | 0.03 | 0.02 | 0.06 | 0.15 | 0.14 | 0.24 | 0.03 | 0.14 | 0.01 | −0.06 | 0.06 | −0.03 | 0.02 | 0.21 | −0.01 | 0.15 | 0.02 | 0.06 |
| 134 | 0.03 | 1.00 | −0.00 | −0.06 | 0.06 | −0.01 | 0.03 | −0.02 | −0.01 | 0.02 | 0.01 | 0.02 | −0.10 | −0.01 | 0.10 | −0.06 | 0.06 | −0.08 | 0.02 |
| 2 Enhanced | 0.02 | −0.00 | 1.00 | 0.01 | 0.10 | 0.03 | 0.06 | 0.00 | 0.04 | 0.03 | −0.02 | 0.02 | 0.03 | −0.03 | 0.04 | 0.02 | 0.02 | 0.04 | 0.02 |
| 159 | 0.06 | −0.06 | 0.01 | 1.00 | 0.27 | 0.01 | 0.26 | 0.04 | −0.04 | −0.02 | 0.00 | −0.05 | 0.04 | −0.01 | −0.03 | 0.02 | 0.03 | 0.25 | 0.02 |
| 210A | 0.15 | 0.06 | 0.10 | 0.27 | 1.00 | 0.12 | 0.74 | 0.02 | 0.09 | 0.00 | 0.02 | 0.00 | −0.05 | −0.01 | 0.26 | −0.01 | 0.10 | 0.35 | 0.04 |
| 5 Enhanced | 0.14 | −0.01 | 0.03 | 0.01 | 0.12 | 1.00 | 0.16 | −0.02 | −0.01 | 0.02 | −0.04 | 0.03 | −0.05 | 0.07 | 0.23 | −0.05 | 0.07 | 0.02 | 0.07 |
| 210B | 0.24 | 0.03 | 0.06 | 0.26 | 0.74 | 0.16 | 1.00 | 0.03 | 0.13 | −0.02 | 0.02 | 0.03 | −0.11 | 0.00 | 0.32 | −0.05 | 0.11 | 0.29 | 0.05 |
| 130 | 0.03 | −0.02 | 0.00 | 0.04 | 0.02 | −0.02 | 0.03 | 1.00 | 0.04 | 0.05 | −0.01 | 0.04 | 0.05 | −0.01 | 0.05 | 0.04 | 0.02 | 0.03 | −0.01 |
| 4 Enhanced | 0.14 | −0.01 | 0.04 | −0.04 | 0.09 | −0.01 | 0.13 | 0.04 | 1.00 | 0.07 | −0.05 | −0.01 | −0.07 | 0.00 | 0.06 | −0.07 | 0.02 | 0.03 | 0.01 |
| 4455 | 0.01 | 0.02 | 0.03 | −0.02 | 0.00 | 0.02 | −0.02 | 0.05 | 0.07 | 1.00 | 0.00 | −0.01 | −0.04 | −0.04 | 0.01 | −0.05 | −0.00 | −0.05 | 0.01 |
| 133 | −0.06 | 0.01 | −0.02 | 0.00 | 0.02 | −0.04 | 0.02 | −0.01 | −0.05 | 0.00 | 1.00 | 0.01 | −0.00 | −0.03 | −0.01 | 0.01 | −0.02 | 0.04 | −0.02 |
| 101v2 | 0.06 | 0.02 | 0.02 | −0.05 | 0.00 | 0.03 | 0.03 | 0.04 | −0.01 | −0.01 | 0.01 | 1.00 | 0.01 | 0.02 | 0.07 | 0.02 | 0.03 | 0.00 | −0.01 |
| 120a Enhanced (July) | −0.03 | −0.10 | 0.03 | 0.04 | −0.05 | −0.05 | −0.11 | 0.05 | −0.07 | −0.04 | −0.00 | 0.01 | 1.00 | −0.01 | −0.11 | 0.82 | 0.04 | 0.27 | −0.06 |
| 3 Enhanced (February) | 0.02 | −0.01 | −0.03 | −0.01 | −0.01 | 0.07 | 0.00 | −0.01 | 0.00 | −0.04 | −0.03 | 0.02 | −0.01 | 1.00 | 0.03 | 0.03 | −0.02 | 0.00 | 0.03 |
| 3 Enhanced (July) | 0.21 | 0.10 | 0.04 | −0.03 | 0.26 | 0.23 | 0.32 | 0.05 | 0.06 | 0.01 | −0.01 | 0.07 | −0.11 | 0.03 | 1.00 | −0.05 | 0.07 | −0.03 | 0.04 |
| 120a (June) | −0.01 | −0.06 | 0.02 | 0.02 | −0.01 | −0.05 | −0.05 | 0.04 | −0.07 | −0.05 | 0.01 | 0.02 | 0.82 | 0.03 | −0.05 | 1.00 | −0.02 | 0.27 | −0.05 |
| 131 | 0.15 | 0.06 | 0.02 | 0.03 | 0.10 | 0.07 | 0.11 | 0.02 | 0.02 | −0.00 | −0.02 | 0.03 | 0.04 | −0.02 | 0.07 | −0.02 | 1.00 | 0.07 | 0.04 |
| 1 Enhanced | 0.02 | −0.08 | 0.04 | 0.25 | 0.35 | 0.02 | 0.29 | 0.03 | 0.03 | −0.05 | 0.04 | 0.00 | 0.27 | 0.00 | −0.03 | 0.27 | 0.07 | 1.00 | −0.01 |
| 112 | 0.06 | 0.02 | 0.02 | 0.02 | 0.04 | 0.07 | 0.05 | −0.01 | 0.01 | 0.01 | −0.02 | −0.01 | −0.06 | 0.03 | 0.04 | −0.05 | 0.04 | −0.01 | 1.00 |

By year (net $/day, Sharpe): 2019: −$201, −1.3; 2020: −$437, −1.3; 2021: $88, 0.3; 2022: −$270, −0.6; 2023: −$233, −0.8; 2024: $365, 1.2; 2025: $570, 1.1; 2026: $472, 1.0.

**MNQ, one contract of each of 19 strategies** (1948 common session days): net $62/day, daily sd $1,094, Sharpe 0.89, max drawdown $17,302, worst day −$4,808; since 2024: $143/day, Sharpe 1.62. Capital this carries at 0.5% daily volatility: $218,737.

Correlation of the daily net profits (one contract each):

| | 115 | 134 | 2 Enhanced | 159 | 210A | 5 Enhanced | 210B | 130 | 4 Enhanced | 4455 | 133 | 101v2 | 120a Enhanced (July) | 3 Enhanced (February) | 3 Enhanced (July) | 120a (June) | 131 | 1 Enhanced | 112 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | 1.00 | 0.12 | 0.03 | 0.17 | 0.11 | 0.09 | 0.18 | 0.02 | 0.09 | −0.07 | −0.03 | 0.04 | −0.08 | 0.02 | 0.27 | −0.03 | 0.17 | 0.04 | 0.10 |
| 134 | 0.12 | 1.00 | −0.01 | 0.09 | 0.06 | −0.01 | 0.03 | −0.04 | 0.04 | 0.02 | −0.03 | 0.02 | −0.12 | −0.04 | 0.08 | −0.09 | 0.12 | −0.10 | 0.01 |
| 2 Enhanced | 0.03 | −0.01 | 1.00 | 0.06 | 0.11 | 0.06 | 0.08 | 0.02 | 0.00 | −0.01 | −0.02 | −0.01 | 0.02 | 0.02 | 0.10 | 0.03 | 0.02 | 0.06 | 0.04 |
| 159 | 0.17 | 0.09 | 0.06 | 1.00 | 0.27 | 0.14 | 0.26 | 0.04 | 0.01 | −0.03 | 0.01 | −0.01 | −0.09 | −0.01 | 0.26 | −0.03 | 0.13 | 0.23 | 0.03 |
| 210A | 0.11 | 0.06 | 0.11 | 0.27 | 1.00 | 0.11 | 0.73 | 0.05 | 0.16 | −0.00 | 0.07 | 0.00 | −0.10 | −0.00 | 0.44 | −0.01 | 0.04 | 0.30 | 0.04 |
| 5 Enhanced | 0.09 | −0.01 | 0.06 | 0.14 | 0.11 | 1.00 | 0.17 | 0.01 | −0.00 | 0.00 | −0.02 | 0.03 | −0.09 | −0.03 | 0.21 | −0.07 | 0.06 | 0.05 | 0.05 |
| 210B | 0.18 | 0.03 | 0.08 | 0.26 | 0.73 | 0.17 | 1.00 | 0.06 | 0.17 | −0.03 | 0.03 | 0.04 | −0.14 | 0.03 | 0.46 | −0.04 | 0.07 | 0.24 | 0.10 |
| 130 | 0.02 | −0.04 | 0.02 | 0.04 | 0.05 | 0.01 | 0.06 | 1.00 | 0.04 | 0.01 | 0.00 | −0.01 | −0.01 | 0.03 | 0.08 | −0.00 | 0.02 | 0.04 | −0.01 |
| 4 Enhanced | 0.09 | 0.04 | 0.00 | 0.01 | 0.16 | −0.00 | 0.17 | 0.04 | 1.00 | 0.06 | −0.00 | 0.02 | −0.09 | −0.03 | 0.07 | −0.05 | 0.07 | −0.04 | 0.08 |
| 4455 | −0.07 | 0.02 | −0.01 | −0.03 | −0.00 | 0.00 | −0.03 | 0.01 | 0.06 | 1.00 | −0.04 | 0.00 | −0.02 | −0.00 | 0.03 | 0.00 | −0.02 | −0.03 | 0.01 |
| 133 | −0.03 | −0.03 | −0.02 | 0.01 | 0.07 | −0.02 | 0.03 | 0.00 | −0.00 | −0.04 | 1.00 | 0.02 | 0.02 | 0.00 | 0.01 | 0.02 | −0.02 | 0.06 | 0.01 |
| 101v2 | 0.04 | 0.02 | −0.01 | −0.01 | 0.00 | 0.03 | 0.04 | −0.01 | 0.02 | 0.00 | 0.02 | 1.00 | 0.01 | 0.03 | 0.04 | 0.01 | −0.03 | 0.03 | −0.00 |
| 120a Enhanced (July) | −0.08 | −0.12 | 0.02 | −0.09 | −0.10 | −0.09 | −0.14 | −0.01 | −0.09 | −0.02 | 0.02 | 0.01 | 1.00 | 0.02 | −0.08 | 0.83 | −0.04 | 0.24 | −0.05 |
| 3 Enhanced (February) | 0.02 | −0.04 | 0.02 | −0.01 | −0.00 | −0.03 | 0.03 | 0.03 | −0.03 | −0.00 | 0.00 | 0.03 | 0.02 | 1.00 | −0.00 | 0.03 | −0.02 | 0.02 | 0.06 |
| 3 Enhanced (July) | 0.27 | 0.08 | 0.10 | 0.26 | 0.44 | 0.21 | 0.46 | 0.08 | 0.07 | 0.03 | 0.01 | 0.04 | −0.08 | −0.00 | 1.00 | −0.02 | 0.15 | 0.24 | 0.09 |
| 120a (June) | −0.03 | −0.09 | 0.03 | −0.03 | −0.01 | −0.07 | −0.04 | −0.00 | −0.05 | 0.00 | 0.02 | 0.01 | 0.83 | 0.03 | −0.02 | 1.00 | −0.04 | 0.21 | −0.05 |
| 131 | 0.17 | 0.12 | 0.02 | 0.13 | 0.04 | 0.06 | 0.07 | 0.02 | 0.07 | −0.02 | −0.02 | −0.03 | −0.04 | −0.02 | 0.15 | −0.04 | 1.00 | −0.07 | 0.05 |
| 1 Enhanced | 0.04 | −0.10 | 0.06 | 0.23 | 0.30 | 0.05 | 0.24 | 0.04 | −0.04 | −0.03 | 0.06 | 0.03 | 0.24 | 0.02 | 0.24 | 0.21 | −0.07 | 1.00 | −0.05 |
| 112 | 0.10 | 0.01 | 0.04 | 0.03 | 0.04 | 0.05 | 0.10 | −0.01 | 0.08 | 0.01 | 0.01 | −0.00 | −0.05 | 0.06 | 0.09 | −0.05 | 0.05 | −0.05 | 1.00 |

By year (net $/day, Sharpe): 2019: −$14, −0.6; 2020: $9, 0.2; 2021: $52, 1.1; 2022: −$17, −0.2; 2023: $19, 0.4; 2024: $123, 1.9; 2025: $169, 1.7; 2026: $135, 1.4.

**MES, one contract of each of 19 strategies** (1274 common session days): net −$11/day, daily sd $630, Sharpe −0.28, max drawdown $29,516, worst day −$2,289; since 2024: $19/day, Sharpe 0.45. Capital this carries at 0.5% daily volatility: $125,973.

Correlation of the daily net profits (one contract each):

| | 115 | 134 | 2 Enhanced | 159 | 210A | 5 Enhanced | 210B | 130 | 4 Enhanced | 4455 | 133 | 101v2 | 120a Enhanced (July) | 3 Enhanced (February) | 3 Enhanced (July) | 120a (June) | 131 | 1 Enhanced | 112 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | 1.00 | 0.03 | 0.03 | 0.01 | 0.14 | 0.15 | 0.25 | 0.05 | 0.14 | 0.03 | −0.03 | 0.03 | −0.02 | 0.01 | 0.26 | −0.01 | 0.15 | 0.00 | 0.03 |
| 134 | 0.03 | 1.00 | −0.01 | 0.03 | 0.07 | 0.01 | 0.03 | −0.06 | −0.05 | 0.02 | 0.03 | 0.03 | −0.07 | −0.02 | 0.14 | −0.05 | 0.05 | −0.09 | 0.03 |
| 2 Enhanced | 0.03 | −0.01 | 1.00 | −0.05 | 0.11 | 0.03 | 0.05 | −0.01 | 0.02 | 0.03 | 0.04 | 0.00 | 0.04 | 0.02 | −0.01 | 0.05 | 0.05 | 0.11 | −0.01 |
| 159 | 0.01 | 0.03 | −0.05 | 1.00 | −0.08 | 0.01 | 0.01 | 0.06 | −0.02 | −0.03 | −0.00 | −0.00 | −0.07 | −0.01 | 0.15 | −0.05 | 0.02 | −0.31 | −0.04 |
| 210A | 0.14 | 0.07 | 0.11 | −0.08 | 1.00 | 0.12 | 0.76 | 0.03 | 0.08 | 0.00 | 0.02 | −0.01 | −0.06 | 0.06 | 0.23 | −0.01 | 0.11 | 0.32 | 0.03 |
| 5 Enhanced | 0.15 | 0.01 | 0.03 | 0.01 | 0.12 | 1.00 | 0.19 | −0.01 | −0.02 | 0.02 | −0.05 | 0.03 | −0.03 | 0.08 | 0.24 | −0.04 | 0.08 | 0.03 | 0.10 |
| 210B | 0.25 | 0.03 | 0.05 | 0.01 | 0.76 | 0.19 | 1.00 | 0.04 | 0.14 | −0.01 | 0.02 | 0.01 | −0.09 | 0.09 | 0.34 | −0.01 | 0.10 | 0.24 | 0.05 |
| 130 | 0.05 | −0.06 | −0.01 | 0.06 | 0.03 | −0.01 | 0.04 | 1.00 | 0.00 | 0.05 | 0.01 | 0.05 | 0.02 | 0.04 | 0.05 | 0.01 | 0.04 | 0.02 | −0.01 |
| 4 Enhanced | 0.14 | −0.05 | 0.02 | −0.02 | 0.08 | −0.02 | 0.14 | 0.00 | 1.00 | 0.11 | −0.01 | −0.03 | −0.10 | −0.02 | 0.06 | −0.10 | 0.07 | 0.02 | −0.02 |
| 4455 | 0.03 | 0.02 | 0.03 | −0.03 | 0.00 | 0.02 | −0.01 | 0.05 | 0.11 | 1.00 | −0.04 | −0.01 | −0.06 | 0.02 | 0.03 | −0.07 | −0.00 | −0.10 | −0.02 |
| 133 | −0.03 | 0.03 | 0.04 | −0.00 | 0.02 | −0.05 | 0.02 | 0.01 | −0.01 | −0.04 | 1.00 | 0.01 | 0.01 | −0.02 | −0.04 | 0.03 | −0.01 | 0.04 | −0.04 |
| 101v2 | 0.03 | 0.03 | 0.00 | −0.00 | −0.01 | 0.03 | 0.01 | 0.05 | −0.03 | −0.01 | 0.01 | 1.00 | 0.03 | 0.02 | 0.05 | 0.02 | −0.02 | −0.00 | −0.00 |
| 120a Enhanced (July) | −0.02 | −0.07 | 0.04 | −0.07 | −0.06 | −0.03 | −0.09 | 0.02 | −0.10 | −0.06 | 0.01 | 0.03 | 1.00 | 0.00 | −0.13 | 0.83 | −0.01 | 0.28 | −0.06 |
| 3 Enhanced (February) | 0.01 | −0.02 | 0.02 | −0.01 | 0.06 | 0.08 | 0.09 | 0.04 | −0.02 | 0.02 | −0.02 | 0.02 | 0.00 | 1.00 | 0.07 | 0.01 | 0.04 | 0.03 | 0.05 |
| 3 Enhanced (July) | 0.26 | 0.14 | −0.01 | 0.15 | 0.23 | 0.24 | 0.34 | 0.05 | 0.06 | 0.03 | −0.04 | 0.05 | −0.13 | 0.07 | 1.00 | −0.09 | 0.06 | −0.04 | 0.07 |
| 120a (June) | −0.01 | −0.05 | 0.05 | −0.05 | −0.01 | −0.04 | −0.01 | 0.01 | −0.10 | −0.07 | 0.03 | 0.02 | 0.83 | 0.01 | −0.09 | 1.00 | −0.01 | 0.28 | −0.05 |
| 131 | 0.15 | 0.05 | 0.05 | 0.02 | 0.11 | 0.08 | 0.10 | 0.04 | 0.07 | −0.00 | −0.01 | −0.02 | −0.01 | 0.04 | 0.06 | −0.01 | 1.00 | 0.08 | 0.05 |
| 1 Enhanced | 0.00 | −0.09 | 0.11 | −0.31 | 0.32 | 0.03 | 0.24 | 0.02 | 0.02 | −0.10 | 0.04 | −0.00 | 0.28 | 0.03 | −0.04 | 0.28 | 0.08 | 1.00 | −0.05 |
| 112 | 0.03 | 0.03 | −0.01 | −0.04 | 0.03 | 0.10 | 0.05 | −0.01 | −0.02 | −0.02 | −0.04 | −0.00 | −0.06 | 0.05 | 0.07 | −0.05 | 0.05 | −0.05 | 1.00 |

By year (net $/day, Sharpe): 2021: −$39, −4.8; 2022: −$61, −1.4; 2023: −$45, −1.5; 2024: $22, 0.7; 2025: $17, 0.4; 2026: $17, 0.4.


**The book at size, under four sizing rules.** Each row sizes every delivered version by one rule, prices each version on its own and adds up the daily results. When two strategies send orders in the same minute, separate pricing can count the same volume for both. No rule goes above a version's most profitable size among those searched, and a version with no profitable size is left out.

- The first rule takes the smaller of each version's participation-limit size and its most profitable size in the search. A version gets no position when either size is zero.
- For the second rule I raised a zero participation-limit size to one contract before taking the smaller size. The same profit cap applies. That floor is my choice (one contract can be traded; the limit is about adding to it). It is not a size that passes the limit test.
- *Sizes keeping two thirds of the one-contract Sharpe ratio* and *sizes with the most net profit among those searched* ignore the participation limit. Many of their orders are above it, where the impact formula has no support.

First NQ and ES alone on their whole history, which are the figures the summary quotes:

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | 115 2, 134 3, 159 3, 131 1 | 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 1 Enhanced 2 | $993 | $18,665 | 0.84 | $379,549 | −$96,521 | $2,785, 1.89 | **$3.73 million** | **7.5%** |
| Same profit cap, with a one-contract floor on the participation-limit size | 115 2, 134 3, 2 Enhanced 1, 159 3, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 131 1, 1 Enhanced 1 | 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 2 | $1,707 | $23,712 | 1.14 | $369,217 | −$111,082 | $4,156, 2.21 | **$4.74 million** | **9.5%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | 115 6, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5, 4 Enhanced 10, 120a Enhanced (July) 4, 3 Enhanced (July) 2, 120a (June) 7, 131 1, 1 Enhanced 19 | 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7, 120a Enhanced (July) 4, 3 Enhanced (July) 1, 120a (June) 12, 1 Enhanced 3 | $5,106 | $84,872 | 0.96 | $1,452,216 | −$296,894 | $11,892, 1.72 | **$17.0 million** | **33.9%** |
| Sizes with the most net profit among those searched | 115 14, 134 16, 2 Enhanced 19, 159 8, 210A 16, 210B 11, 4 Enhanced 25, 120a Enhanced (July) 7, 3 Enhanced (July) 3, 120a (June) 17, 131 1, 1 Enhanced 55 | 115 17, 134 13, 2 Enhanced 4, 5 Enhanced 16, 120a Enhanced (July) 10, 3 Enhanced (July) 1, 120a (June) 35, 1 Enhanced 6 | $7,266 | $210,439 | 0.55 | $4,528,154 | −$765,212 | $22,208, 1.29 | **$42.1 million** | **84.2%** |

Each row is all the instruments named in it together, on the 2,035 session days from 2019-01-02 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

With MNQ and MES added, the next table and the minis-only comparison below it use the session dates shared by all four instruments. MES starts on 2021-12-01. Seven ES session dates are missing from the available MES dates, April 6 and 7 and April 10 through 14, 2023. Both matched tables omit those dates, so adding micros changes both the instruments and the period relative to the first table.

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | MNQ: contracts per entry | MES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | 115 2, 134 3, 159 3, 131 1 | 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 1 Enhanced 2 | 115 1, 134 1, 159 2 | 115 5, 134 2, 2 Enhanced 1, 1 Enhanced 1 | $1,587 | $22,465 | 1.12 | $383,118 | −$100,854 | $2,898, 1.89 | **$4.49 million** | **9.0%** |
| Same profit cap, with a one-contract floor on the participation-limit size | 115 2, 134 3, 2 Enhanced 1, 159 3, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 131 1, 1 Enhanced 1 | 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 2 | 115 1, 134 1, 2 Enhanced 1, 159 2, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 1 | 115 5, 134 2, 2 Enhanced 1, 5 Enhanced 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 1 | $2,633 | $29,168 | 1.43 | $393,081 | −$117,496 | $4,395, 2.20 | **$5.83 million** | **11.7%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | 115 6, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5, 4 Enhanced 10, 120a Enhanced (July) 4, 3 Enhanced (July) 2, 120a (June) 7, 131 1, 1 Enhanced 19 | 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7, 120a Enhanced (July) 4, 3 Enhanced (July) 1, 120a (June) 12, 1 Enhanced 3 | 115 7, 134 7, 2 Enhanced 7, 159 5, 210A 6, 210B 5, 4 Enhanced 28, 120a Enhanced (July) 3, 3 Enhanced (July) 2, 120a (June) 6, 1 Enhanced 15 | 115 3, 134 1, 2 Enhanced 1, 5 Enhanced 4, 4 Enhanced 9, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 8, 1 Enhanced 2 | $7,985 | $107,695 | 1.18 | $1,600,189 | −$316,212 | $12,951, 1.72 | **$21.5 million** | **43.1%** |
| Sizes with the most net profit among those searched | 115 14, 134 16, 2 Enhanced 19, 159 8, 210A 16, 210B 11, 4 Enhanced 25, 120a Enhanced (July) 7, 3 Enhanced (July) 3, 120a (June) 17, 131 1, 1 Enhanced 55 | 115 17, 134 13, 2 Enhanced 4, 5 Enhanced 16, 120a Enhanced (July) 10, 3 Enhanced (July) 1, 120a (June) 35, 1 Enhanced 6 | 115 16, 134 18, 2 Enhanced 16, 159 10, 210A 15, 210B 10, 4 Enhanced 86, 120a Enhanced (July) 6, 3 Enhanced (July) 3, 120a (June) 15, 1 Enhanced 42 | 115 6, 134 2, 2 Enhanced 1, 5 Enhanced 10, 4 Enhanced 25, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 19, 1 Enhanced 4 | $12,885 | $266,564 | 0.77 | $4,691,561 | −$812,878 | $24,305, 1.31 | **$53.3 million** | **106.6%** |

Each row is all the instruments named in it together, on the 1,274 session days from 2021-12-01 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone. A mini and its micro draw on the same liquidity, so separate pricing can overstate executable size when orders compete for volume.

NQ and ES alone on the session days of that second table, so that the two can be compared like for like:

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | 115 2, 134 3, 159 3, 131 1 | 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 1 Enhanced 2 | $1,532 | $21,537 | 1.13 | $364,783 | −$96,521 | $2,785, 1.89 | **$4.31 million** | **8.6%** |
| Same profit cap, with a one-contract floor on the participation-limit size | 115 2, 134 3, 2 Enhanced 1, 159 3, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 131 1, 1 Enhanced 1 | 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 2 | $2,490 | $27,417 | 1.44 | $369,217 | −$111,082 | $4,156, 2.21 | **$5.48 million** | **11.0%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | 115 6, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5, 4 Enhanced 10, 120a Enhanced (July) 4, 3 Enhanced (July) 2, 120a (June) 7, 131 1, 1 Enhanced 19 | 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7, 120a Enhanced (July) 4, 3 Enhanced (July) 1, 120a (June) 12, 1 Enhanced 3 | $7,303 | $98,992 | 1.17 | $1,452,216 | −$296,894 | $11,892, 1.72 | **$19.8 million** | **39.6%** |
| Sizes with the most net profit among those searched | 115 14, 134 16, 2 Enhanced 19, 159 8, 210A 16, 210B 11, 4 Enhanced 25, 120a Enhanced (July) 7, 3 Enhanced (July) 3, 120a (June) 17, 131 1, 1 Enhanced 55 | 115 17, 134 13, 2 Enhanced 4, 5 Enhanced 16, 120a Enhanced (July) 10, 3 Enhanced (July) 1, 120a (June) 35, 1 Enhanced 6 | $11,693 | $245,281 | 0.76 | $4,528,154 | −$765,212 | $22,208, 1.29 | **$49.1 million** | **98.1%** |

Each row is all the instruments named in it together, on the 1,274 session days from 2021-12-01 (the session days of the table with the micro contracts, so that the two can be compared). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

**With the NinjaBot versions added.** The six delivered NinjaBot versions (`/mnt/data/ninja-bot/Optimized Strategies/README.md`) and the delivered versions of this folder as one book, sized by the same four rules and with the same caveats. NQ and ES alone:

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | Trend 4, Momentum 2, Volatility 3, 115 2, 134 3, 159 3, 131 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 1 Enhanced 2 | $1,663 | $26,613 | 0.99 | $592,982 | −$110,394 | $4,785, 2.25 | **$5.32 million** | **10.6%** |
| Same profit cap, with a one-contract floor on the participation-limit size | Trend 4, Momentum 2, Impulse 1, Range 1, Volatility 3, TS4 1, 115 2, 134 3, 2 Enhanced 1, 159 3, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 131 1, 1 Enhanced 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 2 | $2,619 | $32,422 | 1.28 | $595,372 | −$126,061 | $6,679, 2.58 | **$6.48 million** | **13.0%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | Trend 6, Momentum 11, Impulse 12, Range 1, Volatility 4, TS4 4, 115 6, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5, 4 Enhanced 10, 120a Enhanced (July) 4, 3 Enhanced (July) 2, 120a (June) 7, 131 1, 1 Enhanced 19 | Trend 1, Momentum 4, Impulse 16, Volatility 2, TS4 9, 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7, 120a Enhanced (July) 4, 3 Enhanced (July) 1, 120a (June) 12, 1 Enhanced 3 | $7,803 | $108,237 | 1.14 | $1,879,768 | −$377,039 | $18,926, 2.15 | **$21.6 million** | **43.3%** |
| Sizes with the most net profit among those searched | Trend 15, Momentum 28, Impulse 33, Range 2, Volatility 8, TS4 7, 115 14, 134 16, 2 Enhanced 19, 159 8, 210A 16, 210B 11, 4 Enhanced 25, 120a Enhanced (July) 7, 3 Enhanced (July) 3, 120a (June) 17, 131 1, 1 Enhanced 55 | Trend 1, Momentum 9, Impulse 47, Volatility 3, TS4 23, 115 17, 134 13, 2 Enhanced 4, 5 Enhanced 16, 120a Enhanced (July) 10, 3 Enhanced (July) 1, 120a (June) 35, 1 Enhanced 6 | $11,218 | $271,780 | 0.66 | $6,372,861 | −$965,528 | $36,270, 1.64 | **$54.4 million** | **108.7%** |

Each row is all the instruments named in it together, on the 2,035 session days from 2019-01-02 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

With MNQ and MES added (the session dates shared by all four instruments, as above):

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | MNQ: contracts per entry | MES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | Trend 4, Momentum 2, Volatility 3, 115 2, 134 3, 159 3, 131 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 1 Enhanced 2 | Trend 2, Momentum 2, Volatility 1, 115 1, 134 1, 159 2 | Trend 1, Momentum 3, Volatility 4, TS4 1, 115 5, 134 2, 2 Enhanced 1, 1 Enhanced 1 | $2,939 | $32,607 | 1.43 | $536,440 | −$116,335 | $5,014, 2.25 | **$6.52 million** | **13.0%** |
| Same profit cap, with a one-contract floor on the participation-limit size | Trend 4, Momentum 2, Impulse 1, Range 1, Volatility 3, TS4 1, 115 2, 134 3, 2 Enhanced 1, 159 3, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 131 1, 1 Enhanced 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 2 | Trend 2, Momentum 2, Impulse 1, Range 1, Volatility 1, TS4 1, 115 1, 134 1, 2 Enhanced 1, 159 2, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 1 | Trend 1, Momentum 3, Impulse 1, Volatility 4, TS4 1, 115 5, 134 2, 2 Enhanced 1, 5 Enhanced 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 1 | $4,388 | $40,341 | 1.73 | $554,322 | −$135,216 | $7,088, 2.57 | **$8.07 million** | **16.1%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | Trend 6, Momentum 11, Impulse 12, Range 1, Volatility 4, TS4 4, 115 6, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5, 4 Enhanced 10, 120a Enhanced (July) 4, 3 Enhanced (July) 2, 120a (June) 7, 131 1, 1 Enhanced 19 | Trend 1, Momentum 4, Impulse 16, Volatility 2, TS4 9, 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7, 120a Enhanced (July) 4, 3 Enhanced (July) 1, 120a (June) 12, 1 Enhanced 3 | Trend 5, Momentum 14, Impulse 16, Range 1, Volatility 4, TS4 5, 115 7, 134 7, 2 Enhanced 7, 159 5, 210A 6, 210B 5, 4 Enhanced 28, 120a Enhanced (July) 3, 3 Enhanced (July) 2, 120a (June) 6, 1 Enhanced 15 | Trend 1, Momentum 2, Impulse 20, Volatility 2, TS4 4, 115 3, 134 1, 2 Enhanced 1, 5 Enhanced 4, 4 Enhanced 9, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 8, 1 Enhanced 2 | $13,270 | $139,564 | 1.51 | $1,931,989 | −$340,447 | $20,708, 2.15 | **$27.9 million** | **55.8%** |
| Sizes with the most net profit among those searched | Trend 15, Momentum 28, Impulse 33, Range 2, Volatility 8, TS4 7, 115 14, 134 16, 2 Enhanced 19, 159 8, 210A 16, 210B 11, 4 Enhanced 25, 120a Enhanced (July) 7, 3 Enhanced (July) 3, 120a (June) 17, 131 1, 1 Enhanced 55 | Trend 1, Momentum 9, Impulse 47, Volatility 3, TS4 23, 115 17, 134 13, 2 Enhanced 4, 5 Enhanced 16, 120a Enhanced (July) 10, 3 Enhanced (July) 1, 120a (June) 35, 1 Enhanced 6 | Trend 12, Momentum 35, Impulse 44, Range 2, Volatility 7, TS4 10, 115 16, 134 18, 2 Enhanced 16, 159 10, 210A 15, 210B 10, 4 Enhanced 86, 120a Enhanced (July) 6, 3 Enhanced (July) 3, 120a (June) 15, 1 Enhanced 42 | Trend 1, Momentum 4, Impulse 61, Volatility 4, TS4 9, 115 6, 134 2, 2 Enhanced 1, 5 Enhanced 10, 4 Enhanced 25, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 19, 1 Enhanced 4 | $22,582 | $350,523 | 1.02 | $5,080,878 | −$881,806 | $39,790, 1.64 | **$70.1 million** | **140.2%** |

Each row is all the instruments named in it together, on the 1,274 session days from 2021-12-01 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone. A mini and its micro draw on the same liquidity, so separate pricing can overstate executable size when orders compete for volume.

NQ and ES alone on the session days of that table:

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | Trend 4, Momentum 2, Volatility 3, 115 2, 134 3, 159 3, 131 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 1 Enhanced 2 | $2,831 | $31,080 | 1.45 | $497,123 | −$110,394 | $4,785, 2.25 | **$6.22 million** | **12.4%** |
| Same profit cap, with a one-contract floor on the participation-limit size | Trend 4, Momentum 2, Impulse 1, Range 1, Volatility 3, TS4 1, 115 2, 134 3, 2 Enhanced 1, 159 3, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 131 1, 1 Enhanced 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 9, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 2 | $4,150 | $37,892 | 1.74 | $517,698 | −$126,061 | $6,679, 2.58 | **$7.58 million** | **15.2%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | Trend 6, Momentum 11, Impulse 12, Range 1, Volatility 4, TS4 4, 115 6, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5, 4 Enhanced 10, 120a Enhanced (July) 4, 3 Enhanced (July) 2, 120a (June) 7, 131 1, 1 Enhanced 19 | Trend 1, Momentum 4, Impulse 16, Volatility 2, TS4 9, 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7, 120a Enhanced (July) 4, 3 Enhanced (July) 1, 120a (June) 12, 1 Enhanced 3 | $12,080 | $126,716 | 1.51 | $1,745,521 | −$315,321 | $18,926, 2.15 | **$25.3 million** | **50.7%** |
| Sizes with the most net profit among those searched | Trend 15, Momentum 28, Impulse 33, Range 2, Volatility 8, TS4 7, 115 14, 134 16, 2 Enhanced 19, 159 8, 210A 16, 210B 11, 4 Enhanced 25, 120a Enhanced (July) 7, 3 Enhanced (July) 3, 120a (June) 17, 131 1, 1 Enhanced 55 | Trend 1, Momentum 9, Impulse 47, Volatility 3, TS4 23, 115 17, 134 13, 2 Enhanced 4, 5 Enhanced 16, 120a Enhanced (July) 10, 3 Enhanced (July) 1, 120a (June) 35, 1 Enhanced 6 | $20,464 | $317,836 | 1.02 | $4,590,778 | −$789,055 | $36,270, 1.64 | **$63.6 million** | **127.1%** |

Each row is all the instruments named in it together, on the 1,274 session days from 2021-12-01 (the session days of the table with the micro contracts, so that the two can be compared). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

**With the capacity alternatives in place of their defaults.** A capacity alternative is a labeled candidate that is not a class default ("Capacity alternatives"). Here they are 115 (`s2c`) and 131 (`s1b`). The tables above use the delivered settings only. The two below repeat the book on NQ and ES with each capacity alternative in place of its strategy's default: first the strategies of this folder, then the same with the six delivered NinjaBot versions added. The sizing rules, the pricing and the conversion to capital are those of the tables above.

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | 115 2, 134 3, 159 3, 131 1 | 115 8, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 1 Enhanced 2 | $1,220 | $23,292 | 0.83 | $493,914 | −$126,392 | $2,460, 1.38 | **$4.66 million** | **9.3%** |
| Same profit cap, with a one-contract floor on the participation-limit size | 115 2, 134 3, 2 Enhanced 1, 159 3, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 131 1, 1 Enhanced 1 | 115 8, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 2 | $1,933 | $29,438 | 1.04 | $494,398 | −$153,322 | $3,831, 1.65 | **$5.89 million** | **11.8%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | 115 8, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5, 4 Enhanced 10, 120a Enhanced (July) 4, 3 Enhanced (July) 2, 120a (June) 7, 131 1, 1 Enhanced 19 | 115 6, 134 6, 2 Enhanced 2, 5 Enhanced 7, 120a Enhanced (July) 4, 3 Enhanced (July) 1, 120a (June) 12, 1 Enhanced 3 | $5,893 | $96,496 | 0.97 | $1,759,718 | −$424,244 | $12,110, 1.52 | **$19.3 million** | **38.6%** |
| Sizes with the most net profit among those searched | 115 20, 134 16, 2 Enhanced 19, 159 8, 210A 16, 210B 11, 4 Enhanced 25, 120a Enhanced (July) 7, 3 Enhanced (July) 3, 120a (June) 17, 131 1, 1 Enhanced 55 | 115 14, 134 13, 2 Enhanced 4, 5 Enhanced 16, 120a Enhanced (July) 10, 3 Enhanced (July) 1, 120a (June) 35, 1 Enhanced 6 | $8,431 | $238,782 | 0.56 | $4,554,595 | −$948,539 | $21,925, 1.11 | **$47.8 million** | **95.5%** |

Each row is all the instruments named in it together, on the 2,035 session days from 2019-01-02 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | Trend 4, Momentum 2, Volatility 3, 115 2, 134 3, 159 3, 131 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 8, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 1 Enhanced 2 | $1,890 | $30,861 | 0.97 | $542,514 | −$157,201 | $4,460, 1.85 | **$6.17 million** | **12.3%** |
| Same profit cap, with a one-contract floor on the participation-limit size | Trend 4, Momentum 2, Impulse 1, Range 1, Volatility 3, TS4 1, 115 2, 134 3, 2 Enhanced 1, 159 3, 210A 1, 210B 1, 4 Enhanced 1, 120a Enhanced (July) 1, 3 Enhanced (July) 1, 120a (June) 1, 131 1, 1 Enhanced 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 8, 134 12, 2 Enhanced 3, 5 Enhanced 1, 120a Enhanced (July) 2, 3 Enhanced (July) 1, 120a (June) 1, 1 Enhanced 2 | $2,846 | $37,639 | 1.20 | $634,317 | −$163,227 | $6,354, 2.13 | **$7.53 million** | **15.1%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | Trend 6, Momentum 11, Impulse 12, Range 1, Volatility 4, TS4 4, 115 8, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5, 4 Enhanced 10, 120a Enhanced (July) 4, 3 Enhanced (July) 2, 120a (June) 7, 131 1, 1 Enhanced 19 | Trend 1, Momentum 4, Impulse 16, Volatility 2, TS4 9, 115 6, 134 6, 2 Enhanced 2, 5 Enhanced 7, 120a Enhanced (July) 4, 3 Enhanced (July) 1, 120a (June) 12, 1 Enhanced 3 | $8,591 | $120,210 | 1.13 | $2,186,984 | −$388,953 | $19,144, 1.95 | **$24.0 million** | **48.1%** |
| Sizes with the most net profit among those searched | Trend 15, Momentum 28, Impulse 33, Range 2, Volatility 8, TS4 7, 115 20, 134 16, 2 Enhanced 19, 159 8, 210A 16, 210B 11, 4 Enhanced 25, 120a Enhanced (July) 7, 3 Enhanced (July) 3, 120a (June) 17, 131 1, 1 Enhanced 55 | Trend 1, Momentum 9, Impulse 47, Volatility 3, TS4 23, 115 14, 134 13, 2 Enhanced 4, 5 Enhanced 16, 120a Enhanced (July) 10, 3 Enhanced (July) 1, 120a (June) 35, 1 Enhanced 6 | $12,383 | $301,383 | 0.65 | $7,040,049 | −$986,820 | $35,988, 1.46 | **$60.3 million** | **120.6%** |

Each row is all the instruments named in it together, on the 2,035 session days from 2019-01-02 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

**What this says about $50 million.**

- $50 million at 0.5% daily volatility is a book whose daily profit has a standard deviation of $250,000. The tables above give the standard deviation of the delivered versions' back-tests under each sizing rule. For this folder's strategies alone: 1 of the 12 rows of the tables above reaches it, the largest with 107% of it (in the second table). Every one of them is a row that ignores the participation limit or floors it. With the NinjaBot versions added: 3 of the 12 rows of the tables above reach it, the largest with 140% of it (in the second table). Every one of them is a row that ignores the participation limit or floors it. Those figures are neither a ceiling on what could be carried nor sizes shown to be executable. Under the main costs no single position of the size table carries $50 million. With the impact halved none does either.
- Two things stop size in the model, the participation limit and the profit per trade, and which comes first differs by version. Of the 38 delivered runs on NQ and MNQ, the participation-limit size is the smaller in 22 (in 16 of them it is zero), the most profitable size is the smaller or the same in 1, and 15 have no profitable size at all; of the 38 delivered runs on ES and MES, the participation-limit size is the smaller in 14 (in 6 of them it is zero), the most profitable size is the smaller or the same in 3, and 21 have no profitable size at all.
- The participation limit. Where the limit size is zero or one and the most profitable size is in the tens, the impact formula is being stretched over orders that are a large share of a thin minute, where it has no support. Read those rows as "the profit per trade is large enough to pay for a lot of modeled impact", not as "this size can be traded". The table below shows where each version's entries fall and how much traded in the minute of the entry.

| Strategy | Instr. | Entries (Analyzer) | Stamped 08:31 to 15:00 Central | Volume of the entry's minute: 10th percentile | Lower quartile | Median | Most profitable size searched (model) | ...as a share of the lower-quartile minute | Size within the participation limit |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | NQ | 2,793 | 100% | 845 | 1,331 | 2,042 | 14 | 1% | 2 |
| 115 | ES | 2,846 | 100% | 2,152 | 3,396 | 5,034 | 17 | 1% | 9 |
| 134 | NQ | 852 | 100% | 739 | 1,060 | 1,508 | 16 | 2% | 3 |
| 134 | ES | 796 | 100% | 1,707 | 2,652 | 3,858 | 13 | 0% | 12 |
| 2 Enhanced | NQ | 567 | 92% | 507 | 792 | 1,194 | 19 | 2% | 0 |
| 2 Enhanced | ES | 554 | 90% | 1,270 | 1,937 | 3,094 | 4 | 0% | 3 |
| 159 | NQ | 1,602 | 100% | 717 | 1,059 | 1,655 | 8 | 1% | 3 |
| 159 | ES | 1,430 | 100% | 1,813 | 2,643 | 4,278 | 0 | n/a | 11 |
| 210A | NQ | 1,886 | 87% | 653 | 931 | 1,389 | 16 | 2% | 0 |
| 210A | ES | 1,921 | 85% | 1,724 | 2,527 | 3,842 | 0 | n/a | 3 |
| 5 Enhanced | NQ | 1,127 | 16% | 48 | 88 | 171 | 0 | n/a | 0 |
| 5 Enhanced | ES | 1,180 | 15% | 99 | 178 | 364 | 16 | 9% | 1 |
| 210B | NQ | 2,521 | 71% | 332 | 686 | 1,302 | 11 | 2% | 0 |
| 210B | ES | 2,511 | 67% | 838 | 1,876 | 3,399 | 0 | n/a | 3 |
| 130 | NQ | 840 | 100% | 374 | 537 | 788 | 0 | n/a | 2 |
| 130 | ES | 826 | 100% | 959 | 1,335 | 2,054 | 0 | n/a | 9 |
| 4 Enhanced | NQ | 397 | 0% | 58 | 102 | 186 | 25 | 25% | 0 |
| 4 Enhanced | ES | 372 | 0% | 121 | 215 | 386 | 0 | n/a | 0 |
| 4455 | NQ | 261 | 0% | 18 | 33 | 56 | 0 | n/a | 0 |
| 4455 | ES | 291 | 0% | 34 | 54 | 105 | 0 | n/a | 0 |
| 133 | NQ | 2,802 | 0% | 15 | 27 | 47 | 0 | n/a | 0 |
| 133 | ES | 1,962 | 0% | 25 | 48 | 86 | 0 | n/a | 0 |
| 101v2 | NQ | 525 | 100% | 823 | 1,135 | 1,619 | 0 | n/a | 4 |
| 101v2 | ES | 566 | 100% | 2,032 | 2,843 | 4,012 | 0 | n/a | 9 |
| 120a Enhanced (July) | NQ | 2,028 | 100% | 1,205 | 1,729 | 2,356 | 7 | 0% | 0 |
| 120a Enhanced (July) | ES | 2,030 | 100% | 3,009 | 4,174 | 5,792 | 10 | 0% | 2 |
| 3 Enhanced (February) | NQ | 3,475 | 34% | 81 | 160 | 320 | 0 | n/a | 0 |
| 3 Enhanced (February) | ES | 3,462 | 35% | 171 | 360 | 855 | 0 | n/a | 1 |
| 3 Enhanced (July) | NQ | 5,136 | 93% | 249 | 610 | 1,092 | 3 | 0% | 0 |
| 3 Enhanced (July) | ES | 5,146 | 93% | 703 | 1,626 | 2,886 | 1 | 0% | 2 |
| 120a (June) | NQ | 2,438 | 75% | 78 | 411 | 1,926 | 17 | 4% | 0 |
| 120a (June) | ES | 2,436 | 72% | 131 | 498 | 4,460 | 35 | 7% | 0 |
| 131 | NQ | 2,061 | 93% | 449 | 727 | 1,225 | 1 | 0% | 2 |
| 131 | ES | 2,005 | 94% | 1,251 | 1,960 | 3,229 | 0 | n/a | 10 |
| 1 Enhanced | NQ | 634 | 100% | 381 | 612 | 931 | 55 | 9% | 0 |
| 1 Enhanced | ES | 692 | 100% | 940 | 1,472 | 2,305 | 6 | 0% | 2 |
| 112 | NQ | 1,872 | 36% | 95 | 167 | 406 | 0 | n/a | 0 |
| 112 | ES | 2,037 | 35% | 170 | 324 | 927 | 0 | n/a | 1 |

In this table the strategies with at most half of their entries in that clock window on an instrument (5 Enhanced, 4 Enhanced, 4455, 133, 3 Enhanced (February), 112) have limit sizes of 0 to 1; the others (115, 134, 2 Enhanced, 159, 210A, 210B, 130, 101v2, 120a Enhanced (July), 3 Enhanced (July), 120a (June), 131, 1 Enhanced) have 0 to 12. The window is the cash session's regular clock, without adjustment for holidays and early closes. The entry counts are the Analyzer's, before the trades the cost model cannot price are taken out.

- Where the volume is. The table gives the median volume of single one-minute bars since 2024 at clock times where these strategies' orders fall. In these back-tests an order sent at the close of a bar is filled in the next minute, so a decision on a bar that ends at 09:00 is filled in the minute ending 09:01. NinjaTrader's exit at the session close is filled in the minute ending 16:00.

| Minute ending (Central) | NQ: median volume | MNQ: median volume | ES: median volume | MES: median volume | NQ: 0.75% of it | ES: 1% of it |
|---|---:|---:|---:|---:|---:|---:|
| 03:01 | 280 | 906 | 494 | 424 | 2.1 | 4.9 |
| 08:31 | 5,081 | 10,203 | 12,002 | 7,435 | 38.1 | 120.0 |
| 09:01 | 2,550 | 7,718 | 5,820 | 4,971 | 19.1 | 58.2 |
| 10:01 | 1,528 | 4,502 | 3,565 | 2,940 | 11.5 | 35.6 |
| 12:01 | 946 | 2,588 | 2,307 | 1,811 | 7.1 | 23.1 |
| 14:01 | 998 | 2,696 | 2,670 | 1,969 | 7.5 | 26.7 |
| 15:00 | 8,044 | 7,353 | 50,750 | 10,463 | 60.3 | 507.5 |
| 15:01 | 3,326 | 4,486 | 16,341 | 4,890 | 24.9 | 163.4 |
| 15:16 | 240 | 559 | 689 | 374 | 1.8 | 6.9 |
| 16:00 | 159 | 346 | 519 | 300 | 1.2 | 5.2 |
| 18:01 | 108 | 489 | 155 | 240 | 0.8 | 1.6 |

  One-minute bars from 2024-01-01 to 2026-11-25 (719 to 751 bars per cell); a bar's stamp is the end of its minute. The last two columns apply the base parameters' share for an order sent at once to the median. The model's own limit rests on its forecast of the minute's volume and on the micro's book as well, so it differs from day to day.

  The last minute of the cash session (ending 15:00) trades about 51 times the volume of the last minute of the futures session (ending 16:00) on NQ and about 98 times on ES. The minute after it, where an order sent at the close of a bar ending 15:00 is filled, trades about 21 and 31 times that volume. At the medians, the share for an order sent at once comes to 1.2 NQ contracts or 5.2 ES contracts in the minute ending 16:00, and to 25 or 163 in the minute ending 15:01. A version whose day ends with NinjaTrader's exit at the session close therefore has that exit flagged at one contract or a few, and a version that closes at the end of the cash session has that many times the room. That is why 115's capacity alternative ends its window at 15:00.

  NinjaTrader's own setting for the time of the session-close exit has no effect in a back-test. Its help guide says of the exit: "On historical data, IsExitOnSessionCloseStrategy will cause positions to be exited at the close of the last bar of the session." Of `ExitOnSessionCloseSeconds`, the number of seconds before the session's end at which the exit triggers, it says: "This is a real-time only property, it will not have any effect on your ExitOnSessionClose time in backtesting processing historical data." (NinjaTrader 8 help guide, pages "IsExitOnSessionCloseStrategy" and "ExitOnSessionCloseSeconds", read on 2026-11-29.) Every class of this folder has that exit on and sets the property to 30 seconds (600 in 101v2). Raising it in real time is therefore a change no back-test in this folder measures, and I did not add a setting that closes positions at a clock time to any class. Where a class has a trading window of its own, as 115 has, the end of the window does this job and is tested.
- The profit per trade. The table below gives, per contract and round trip, what an average trade of each delivered version earns before costs and what the model charges at five sizes. Where the cost passes the gross profit, the average trade loses money. In the main scenario net profit per day is largest at these sizes: on the minis (NQ, ES) 1 to 55 contracts per entry (median 14); 18 of the 38 runs have no profitable size; on the micros (MNQ, MES) 1 to 86 contracts per entry (median 10); 18 of the 38 runs have no profitable size. Each search compares holding no position with the consecutive sizes it reaches, up to a ceiling of 150 contracts. It does not show that every larger size earns less.

| Strategy | Instr. | Trades | Gross profit per trade (ticks) | Cost per trade at 1 contract (ticks) | Cost per trade at 5 contracts (ticks) | Cost per trade at 10 contracts (ticks) | Cost per trade at 20 contracts (ticks) | Cost per trade at 50 contracts (ticks) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 115 | NQ | 2,764 | 27.1 | 3.6 | 9.8 | 14.4 | 21.0 | 34.0 |
| 115 | ES | 2,816 | 5.2 | 1.7 | 2.6 | 3.2 | 4.1 | 5.8 |
| 115 | MNQ | 2,655 | 27.8 | 6.0 | 11.3 | 15.4 | 21.0 | 32.3 |
| 115 | MES | 1,767 | 5.6 | 2.8 | 4.0 | 5.0 | 6.3 | 8.8 |
| 134 | NQ | 841 | 23.0 | 3.1 | 7.9 | 11.6 | 16.8 | 27.1 |
| 134 | ES | 789 | 3.9 | 1.7 | 2.3 | 2.8 | 3.4 | 4.8 |
| 134 | MNQ | 797 | 23.4 | 5.6 | 9.7 | 12.7 | 17.1 | 25.7 |
| 134 | MES | 520 | 3.3 | 2.7 | 3.6 | 4.3 | 5.3 | 7.2 |
| 2 Enhanced | NQ | 561 | 19.7 | 1.8 | 5.3 | 8.1 | 12.3 | 21.3 |
| 2 Enhanced | ES | 547 | 2.1 | 1.3 | 1.8 | 2.1 | 2.6 | 3.6 |
| 2 Enhanced | MNQ | 536 | 18.7 | 4.4 | 7.7 | 10.6 | 14.4 | 20.8 |
| 2 Enhanced | MES | 331 | 2.4 | 2.0 | 2.7 | 3.3 | 3.9 | 5.9 |
| 159 | NQ | 1,585 | 16.9 | 3.6 | 8.8 | 12.7 | 18.2 | 29.1 |
| 159 | ES | 1,417 | 0.0 | 1.8 | 2.5 | 3.0 | 3.8 | 5.3 |
| 159 | MNQ | 1,548 | 19.2 | 6.2 | 10.6 | 13.8 | 18.7 | 28.3 |
| 159 | MES | 888 | −1.0 | 2.9 | 4.0 | 4.8 | 5.9 | 8.2 |
| 210A | NQ | 1,867 | 25.9 | 5.1 | 10.2 | 14.1 | 19.6 | 30.6 |
| 210A | ES | 1,903 | 1.6 | 2.1 | 2.7 | 3.2 | 4.0 | 5.4 |
| 210A | MNQ | 1,754 | 27.3 | 7.4 | 12.3 | 16.2 | 21.6 | 32.3 |
| 210A | MES | 1,209 | 2.9 | 3.2 | 4.3 | 5.1 | 6.3 | 8.6 |
| 5 Enhanced | NQ | 1,118 | 3.8 | 7.2 | 13.4 | 18.2 | 24.8 | 38.0 |
| 5 Enhanced | ES | 1,172 | 6.2 | 2.5 | 3.4 | 4.1 | 5.0 | 6.9 |
| 5 Enhanced | MNQ | 1,077 | 5.7 | 9.4 | 14.6 | 18.5 | 24.0 | 35.0 |
| 5 Enhanced | MES | 718 | 7.8 | 3.8 | 5.1 | 6.2 | 7.6 | 10.5 |
| 210B | NQ | 2,502 | 23.6 | 5.3 | 11.1 | 15.4 | 21.6 | 34.1 |
| 210B | ES | 2,492 | 1.9 | 2.1 | 2.9 | 3.4 | 4.2 | 5.8 |
| 210B | MNQ | 2,375 | 24.3 | 7.6 | 13.0 | 17.0 | 22.8 | 34.4 |
| 210B | MES | 1,580 | 2.6 | 3.3 | 4.4 | 5.3 | 6.6 | 9.0 |
| 130 | NQ | 834 | 1.6 | 4.8 | 10.0 | 14.0 | 19.5 | 30.5 |
| 130 | ES | 819 | 0.5 | 2.1 | 2.7 | 3.2 | 4.0 | 5.4 |
| 130 | MNQ | 805 | 3.1 | 7.3 | 11.9 | 15.3 | 20.1 | 29.7 |
| 130 | MES | 537 | 0.5 | 3.1 | 4.2 | 4.9 | 6.0 | 8.2 |
| 4 Enhanced | NQ | 397 | 48.3 | 7.6 | 15.3 | 21.1 | 29.3 | 45.6 |
| 4 Enhanced | ES | 371 | 0.0 | 2.5 | 3.6 | 4.4 | 5.5 | 7.8 |
| 4 Enhanced | MNQ | 379 | 76.0 | 9.4 | 15.7 | 20.5 | 27.3 | 40.7 |
| 4 Enhanced | MES | 257 | 12.1 | 3.8 | 5.4 | 6.6 | 8.2 | 11.6 |
| 4455 | NQ | 260 | 7.5 | 7.9 | 15.6 | 21.3 | 29.5 | 45.7 |
| 4455 | ES | 290 | 0.4 | 2.6 | 3.8 | 4.7 | 6.0 | 8.5 |
| 4455 | MNQ | 259 | 2.6 | 9.9 | 16.0 | 20.6 | 27.1 | 39.9 |
| 4455 | MES | 194 | 2.4 | 3.9 | 5.5 | 6.7 | 8.4 | 11.7 |
| 133 | NQ | 2,784 | −0.6 | 7.2 | 15.0 | 20.9 | 28.9 | 45.2 |
| 133 | ES | 1,948 | −0.6 | 2.4 | 3.7 | 4.6 | 5.9 | 8.5 |
| 133 | MNQ | 2,703 | −0.6 | 9.0 | 14.5 | 18.7 | 24.4 | 35.7 |
| 133 | MES | 1,212 | −1.6 | 3.7 | 5.2 | 6.4 | 8.0 | 11.3 |
| 101v2 | NQ | 521 | 0.8 | 4.7 | 9.4 | 12.8 | 18.0 | 27.2 |
| 101v2 | ES | 562 | 1.0 | 1.9 | 2.5 | 2.9 | 3.5 | 4.7 |
| 101v2 | MNQ | 500 | −1.7 | 7.2 | 11.2 | 14.2 | 18.2 | 25.7 |
| 101v2 | MES | 343 | 0.5 | 3.0 | 3.8 | 4.4 | 5.3 | 7.2 |
| 120a Enhanced (July) | NQ | 2,007 | 16.9 | 4.0 | 9.2 | 13.3 | 19.2 | 31.0 |
| 120a Enhanced (July) | ES | 2,009 | 3.7 | 1.7 | 2.4 | 2.9 | 3.6 | 5.1 |
| 120a Enhanced (July) | MNQ | 1,921 | 16.4 | 6.3 | 11.3 | 15.0 | 20.1 | 30.6 |
| 120a Enhanced (July) | MES | 1,251 | 3.6 | 2.7 | 3.8 | 4.6 | 5.7 | 8.1 |
| 3 Enhanced (February) | NQ | 3,442 | 4.1 | 5.7 | 11.6 | 16.0 | 22.1 | 35.4 |
| 3 Enhanced (February) | ES | 3,430 | −0.0 | 1.9 | 2.7 | 3.3 | 4.1 | 5.6 |
| 3 Enhanced (February) | MNQ | 5,009 | 3.1 | 7.7 | 12.0 | 15.5 | 20.3 | 29.9 |
| 3 Enhanced (February) | MES | 3,367 | 0.1 | 3.0 | 4.1 | 4.9 | 6.0 | 8.1 |
| 3 Enhanced (July) | NQ | 5,078 | 14.6 | 5.2 | 11.8 | 16.8 | 23.8 | 37.8 |
| 3 Enhanced (July) | ES | 5,080 | 2.0 | 2.0 | 2.8 | 3.5 | 4.4 | 6.2 |
| 3 Enhanced (July) | MNQ | 4,856 | 15.5 | 7.4 | 13.4 | 17.9 | 24.2 | 36.8 |
| 3 Enhanced (July) | MES | 3,174 | 3.5 | 3.2 | 4.5 | 5.5 | 6.9 | 9.7 |
| 120a (June) | NQ | 2,412 | 26.6 | 4.6 | 9.9 | 13.9 | 19.3 | 30.9 |
| 120a (June) | ES | 2,410 | 6.5 | 1.8 | 2.6 | 3.1 | 3.9 | 5.4 |
| 120a (June) | MNQ | 2,303 | 25.0 | 6.8 | 11.7 | 15.3 | 20.2 | 30.1 |
| 120a (June) | MES | 1,502 | 7.7 | 2.9 | 4.0 | 4.8 | 5.8 | 8.1 |
| 131 | NQ | 2,040 | 4.1 | 3.5 | 8.6 | 12.4 | 17.9 | 28.6 |
| 131 | ES | 1,987 | 0.8 | 1.7 | 2.4 | 2.9 | 3.6 | 5.0 |
| 131 | MNQ | 1,985 | 4.9 | 5.9 | 10.5 | 14.0 | 18.8 | 28.5 |
| 131 | MES | 1,188 | 1.0 | 2.8 | 3.8 | 4.6 | 5.6 | 7.7 |
| 1 Enhanced | NQ | 633 | 44.0 | 4.5 | 9.3 | 12.9 | 18.0 | 28.2 |
| 1 Enhanced | ES | 687 | 3.4 | 1.9 | 2.6 | 3.1 | 3.7 | 5.1 |
| 1 Enhanced | MNQ | 584 | 39.0 | 6.8 | 11.4 | 14.8 | 19.6 | 29.2 |
| 1 Enhanced | MES | 430 | 4.6 | 3.0 | 4.1 | 4.8 | 5.9 | 8.1 |
| 112 | NQ | 1,854 | −4.9 | 7.0 | 13.4 | 18.5 | 25.5 | 39.2 |
| 112 | ES | 2,014 | −0.1 | 2.4 | 3.3 | 3.9 | 4.9 | 6.8 |
| 112 | MNQ | 1,696 | 0.9 | 9.1 | 14.1 | 18.1 | 23.7 | 34.6 |
| 112 | MES | 1,180 | −0.9 | 3.6 | 4.9 | 5.9 | 7.2 | 9.8 |

- Working an order over several minutes was tested in a separate study, and no schedule qualified. Two of its four NQ trade lists are from this folder's classes **at their reference set-ups, not at the delivered settings**: 115 on 73-minute bars and 134 on 34-minute bars (runs `par2_Strategy115Optimized_NQ` and `par2_Strategy134Optimized_NQ`, Standard fills), each replayed on the last quarter of its history (2024-11-26 to 2026-11-13) with every order worked over 1 to 30 minutes. With the conservative parameters no size of either passed the study's deployment test, and with the base parameters there was no size of either at which every mandatory exit finished on time. For 115 the best modeled result of every size was negative on those dates in both parameter sets (base parameters, five contracts: between −$265 and −$442 a day over the eight schedules). For 134 a longer schedule and a larger size raised the modeled profit in the base parameters: $40 a day at one contract, $100 a day at five contracts worked over one minute and $195 over 30 minutes, $710 a day at 50 contracts worked over 15 minutes; with the conservative parameters the best figure at any size was $60 a day. None of those sizes passed the on-time test: at five contracts 63% of the exits that had to be executed finished late when worked over one minute, 44% over five minutes and 19% over 30. The classes have no order-slicing setting. Study: `evidence/capacity/WORKED_ORDERS_REPORT.md`.
- I repeated that replay at this folder's settings for every delivered version and every labeled alternative: their one-minute-fill trade lists on NQ and on ES, over the whole history, with the cost model's main parameters (the study reported its base and conservative parameters on the last quarter of the history). The replay releases an order a minute at a time and never more than the model's limits allow: 0.75% of a minute's volume on NQ and 1% on ES for an order sent at once, 3% and 5% for one worked through the minute. An entry is worked over T minutes, and what has not filled by then is canceled, so the position can be smaller than intended. An exit is worked over T minutes. If it has not finished by then, or by the end of the session, it continues until the position is flat and counts as late. An exit at a set clock time starts T−1 minutes before that time. A worked fill is priced at the average of the minute's open, high, low and close. The table is for orders worked over three minutes. Each size cell gives the net profit a day, the Sharpe ratio in brackets, and the share of the executed exits that finished late.

| Strategy | Version | Instr. | 1 contract | 5 contracts | 10 contracts | 20 contracts | Last size with exits on time | Size keeping 90% of the one-contract Sharpe | Size keeping 2/3 | Size with the most net profit |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|
| 115 | Delivered (`s1c`) | NQ | $149 (1.04); 0.5% late | $597 (0.84); 1.7% late | $976 (0.68); 2.6% late | $1,423 (0.50); 5.0% late | 25 (30: 13% late) | 2: $281 (0.98) | 8: $849 (0.74) | 25: $1,544 (0.43) |
| 115 | Delivered (`s1c`) | ES | $59 (0.81); 0.0% late | $231 (0.63); 0.1% late | $382 (0.52); 0.9% late | $564 (0.38); 1.4% late | 100 (end of the ladder) | 2: $110 (0.75) | 8: $329 (0.56) | 30: $613 (0.28) |
| 115 | Capacity alternative (`s2c`) | NQ | $227 (1.19); 0.1% late | $918 (0.97); 1.2% late | $1,546 (0.82); 2.1% late | $2,302 (0.61); 2.7% late | 20 (25 not priced) | 2: $426 (1.12) | 10: $1,546 (0.82) | 20: $2,302 (0.61) |
| 115 | Capacity alternative (`s2c`) | ES | $66 (0.62); 0.0% late | $250 (0.47); 0.1% late | $392 (0.37); 0.6% late | $509 (0.24); 1.0% late | 100 (end of the ladder) | 2: $122 (0.57) | 6: $282 (0.44) | 20: $509 (0.24) |
| 134 | Delivered (`s1c`) | NQ | $40 (0.58); 0.6% late | $177 (0.52); 1.5% late | $310 (0.46); 1.9% late | $477 (0.35); 3.1% late | 30 (40: 16% late) | 5: $177 (0.52) | 15: $411 (0.41) | 30: $559 (0.28) |
| 134 | Delivered (`s1c`) | ES | $12 (0.35); 0.0% late | $44 (0.27); 0.4% late | $68 (0.21); 0.9% late | $90 (0.14); 1.0% late | 100 (end of the ladder) | 2: $22 (0.33) | 6: $49 (0.25) | 20: $90 (0.14) |
| 134 | Overnight alternative (`s1`) | NQ | $130 (1.38); 1.4% late | $514 (1.24); 27.0% late | $647 (1.01); 52.0% late | $709 (0.82); 53.4% late | 2 (3: 13% late) | 2: $250 (1.37) | 2: $250 (1.37) | 2: $250 (1.37) |
| 134 | Overnight alternative (`s1`) | ES | $31 (0.58); 0.0% late | $143 (0.55); 1.4% late | $316 (0.64); 4.5% late | $521 (0.67); 9.1% late | 20 (25: 15% late) | 20: $521 (0.67) | 20: $521 (0.67) | 20: $521 (0.67) |
| 2 Enhanced | Delivered (`s1b`) | NQ | $19 (0.96); 0.4% late | $85 (0.91); 14.8% late | $150 (0.78); 21.5% late | $255 (0.63); 44.1% late | 4 (5: 15% late) | 4: $69 (0.92) | 4: $69 (0.92) | 4: $69 (0.92) |
| 2 Enhanced | Delivered (`s1b`) | ES | $2 (0.23); 0.0% late | $10 (0.19); 0.4% late | $10 (0.10); 1.2% late | $2 (0.01); 3.5% late | 30 (40: 14% late) | 3: $7 (0.22) | 6: $10 (0.17) | 8: $11 (0.14) |
| 159 | Delivered (`s2c`) | NQ | $57 (0.74); 0.0% late | $239 (0.64); 0.3% late | $373 (0.50); 0.6% late | $481 (0.32); 2.2% late | 40 (50: 13% late) | 3: $163 (0.72) | 10: $373 (0.50) | 20: $481 (0.32) |
| 159 | Delivered (`s2c`) | ES | −$17 (−0.44); 0.0% late | −$113 (−0.57); 0.0% late | −$261 (−0.66); 0.1% late | −$617 (−0.77); 0.1% late | 100 (end of the ladder) | none | none | none |
| 159 | Overnight alternative (`s2`) | NQ | $14 (0.30); 0.0% late | $56 (0.24); 21.7% late | $99 (0.21); 51.8% late | $181 (0.21); 55.5% late | 3 (4: 15% late) | 2: $26 (0.28) | 3: $37 (0.26) | 3: $37 (0.26) |
| 159 | Overnight alternative (`s2`) | ES | $7 (0.29); 0.6% late | $43 (0.35); 0.6% late | $87 (0.36); 1.8% late | $162 (0.34); 9.4% late | 20 (25: 13% late) | 20: $162 (0.34) | 20: $162 (0.34) | 20: $162 (0.34) |
| 210A | Delivered (`s2`) | NQ | $98 (0.78); 1.0% late | $426 (0.68); 32.5% late | $747 (0.59); 65.1% late | $1,273 (0.49); 73.0% late | 2 (3: 11% late) | 2: $193 (0.77) | 2: $193 (0.77) | 2: $193 (0.77) |
| 210A | Delivered (`s2`) | ES | −$5 (−0.07); 0.0% late | −$56 (−0.16); 0.2% late | −$163 (−0.23); 0.7% late | −$448 (−0.31); 4.0% late | 25 (30: 18% late) | none | none | none |
| 5 Enhanced | Delivered (`s1b`) | NQ | not priced | not priced | not priced | not priced | none (1 not priced) | none | none | none |
| 5 Enhanced | Delivered (`s1b`) | ES | not priced | not priced | not priced | not priced | none (1 not priced) | none | none | none |
| 210B | Delivered (`s2`) | NQ | $106 (0.64); 0.9% late | $443 (0.54); 30.2% late | $789 (0.48); 59.8% late | $1,471 (0.46); 65.1% late | 2 (3: 10% late) | 2: $205 (0.62) | 2: $205 (0.62) | 2: $205 (0.62) |
| 210B | Delivered (`s2`) | ES | −$5 (−0.06); 0.0% late | −$71 (−0.15); 0.2% late | −$213 (−0.23); 0.6% late | −$625 (−0.34); 4.3% late | 20 (25: 10% late) | none | none | none |
| 130 | Delivered (`s1b`) | NQ | −$3 (−0.18); 0.5% late | −$48 (−0.51); 5.2% late | −$154 (−0.81); 10.4% late | −$443 (−1.16); 63.3% late | 8 (10: 10% late) | none | none | none |
| 130 | Delivered (`s1b`) | ES | −$6 (−0.65); 0.0% late | −$40 (−0.85); 0.1% late | −$97 (−1.04); 0.3% late | −$242 (−1.30); 0.4% late | 40 (50: 12% late) | none | none | none |
| 4 Enhanced | Delivered (`s1`) | NQ | $42 (0.44); 0.8% late | $177 (0.38); 36.1% late | $211 (0.26); 66.9% late | $289 (0.25); 68.2% late | 2 (3: 13% late) | 2: $83 (0.43) | 2: $83 (0.43) | 2: $83 (0.43) |
| 4 Enhanced | Delivered (`s1`) | ES | −$4 (−0.08); 0.3% late | −$19 (−0.07); 1.4% late | −$29 (−0.06); 2.4% late | −$32 (−0.03); 8.3% late | 20 (25: 13% late) | none | none | none |
| 4455 | Delivered (`s1`) | NQ | −$2 (−0.06); 11.1% late | −$2 (−0.01); 59.6% late | −$6 (−0.04); 60.1% late | −$5 (−0.04); 60.1% late | none (1: 11% late) | none | none | none |
| 4455 | Delivered (`s1`) | ES | −$4 (−0.21); 0.0% late | −$27 (−0.29); 43.3% late | −$60 (−0.33); 66.2% late | −$68 (−0.26); 69.7% late | 2 (3: 18% late) | none | none | none |
| 133 | Delivered | NQ | −$3 (−0.23); 33.8% late | −$6 (−0.12); 70.6% late | −$6 (−0.12); 70.6% late | −$6 (−0.12); 70.6% late | none (1: 34% late) | none | none | none |
| 133 | Delivered | ES | −$35 (−2.77); 1.0% late | −$176 (−2.86); 43.8% late | −$267 (−2.48); 58.2% late | −$268 (−2.10); 59.6% late | 2 (3: 19% late) | none | none | none |
| 101v2 | Delivered (`s1`) | NQ | $3 (0.29); 0.0% late | −$5 (−0.10); 2.5% late | −$25 (−0.27); 3.8% late | −$90 (−0.49); 17.5% late | 15 (20: 17% late) | 1: $3 (0.29) | 1: $3 (0.29) | 1: $3 (0.29) |
| 101v2 | Delivered (`s1`) | ES | −$0.3 (−0.02); 0.0% late | −$10 (−0.15); 0.0% late | −$30 (−0.23); 1.0% late | −$85 (−0.32); 2.3% late | 50 (75: 21% late) | none | none | none |
| 120a Enhanced (July) | Delivered (`s1`) | NQ | $66 (0.39); 1.2% late | $300 (0.35); 29.5% late | $450 (0.26); 53.4% late | $567 (0.16); 67.1% late | 2 (3: 12% late) | 2: $133 (0.39) | 2: $133 (0.39) | 2: $133 (0.39) |
| 120a Enhanced (July) | Delivered (`s1`) | ES | $25 (0.26); 0.0% late | $113 (0.24); 0.4% late | $190 (0.20); 1.9% late | $286 (0.15); 7.0% late | 20 (25: 14% late) | 6: $137 (0.24) | 15: $252 (0.18) | 20: $286 (0.15) |
| 3 Enhanced (February) | Delivered (`s1`) | NQ | −$10 (−0.19); 0.5% late | −$142 (−0.55); 37.7% late | −$335 (−0.69); 49.0% late | −$733 (−0.93); 55.4% late | 2 (3: 18% late) | none | none | none |
| 3 Enhanced (February) | Delivered (`s1`) | ES | −$37 (−1.37); 0.0% late | −$213 (−1.65); 1.0% late | −$489 (−1.91); 14.5% late | −$1,089 (−2.18); 40.3% late | 8 (10: 14% late) | none | none | none |
| 3 Enhanced (July) | Delivered (`s1`) | NQ | not priced | not priced | not priced | not priced | none (1 not priced) | none | none | none |
| 3 Enhanced (July) | Delivered (`s1`) | ES | not priced | not priced | not priced | not priced | none (1 not priced) | none | none | none |
| 120a (June) | Delivered (`s1b`) | NQ | $124 (0.66); 1.5% late | $440 (0.49); 25.0% late | $557 (0.33); 42.1% late | $321 (0.10); 53.7% late | 2 (3: 11% late) | 2: $235 (0.63) | 2: $235 (0.63) | 2: $235 (0.63) |
| 120a (June) | Delivered (`s1b`) | ES | $65 (0.62); 0.0% late | $322 (0.62); 0.9% late | $563 (0.55); 3.2% late | $706 (0.36); 7.2% late | 20 (25: 12% late) | 8: $476 (0.58) | 15: $674 (0.46) | 20: $706 (0.36) |
| 131 | Delivered (`s1c`) | NQ | −$4 (−0.14); 0.1% late | −$117 (−0.88); 1.8% late | −$360 (−1.37); 4.1% late | −$1,042 (−1.97); 7.9% late | 25 (30: 13% late) | none | none | none |
| 131 | Delivered (`s1c`) | ES | not priced | not priced | not priced | not priced | none (1 not priced) | none | none | none |
| 131 | Capacity alternative (`s1b`) | NQ | not priced | not priced | not priced | not priced | none (1 not priced) | none | none | none |
| 131 | Capacity alternative (`s1b`) | ES | not priced | not priced | not priced | not priced | none (1 not priced) | none | none | none |
| 1 Enhanced | Delivered | NQ | $62 (0.68); 1.1% late | $309 (0.68); 35.3% late | $596 (0.65); 69.1% late | $1,112 (0.60); 71.5% late | 2 (3: 14% late) | 2: $127 (0.70) | 2: $127 (0.70) | 2: $127 (0.70) |
| 1 Enhanced | Delivered | ES | $9 (0.16); 0.0% late | $36 (0.14); 0.4% late | $59 (0.11); 1.7% late | $99 (0.09); 6.4% late | 20 (25: 13% late) | 3: $24 (0.15) | 12: $70 (0.11) | 20: $99 (0.09) |
| 1 Enhanced | Overnight alternative (`s1b`) | NQ | $55 (0.39); 1.5% late | $263 (0.41); 22.5% late | $458 (0.41); 38.1% late | $918 (0.47); 39.4% late | 2 (3: 10% late) | 2: $111 (0.40) | 2: $111 (0.40) | 2: $111 (0.40) |
| 1 Enhanced | Overnight alternative (`s1b`) | ES | $49 (0.60); 0.2% late | $218 (0.54); 1.4% late | $362 (0.45); 3.6% late | $605 (0.40); 7.9% late | 20 (25: 11% late) | 4: $181 (0.55) | 15: $494 (0.42) | 20: $605 (0.40) |
| 112 | Delivered (`s1`) | NQ | −$51 (−1.26); 0.9% late | −$221 (−1.15); 35.0% late | −$434 (−1.25); 44.6% late | not priced | 2 (3: 20% late) | none | none | none |
| 112 | Delivered (`s1`) | ES | −$26 (−1.20); 0.0% late | −$116 (−1.10); 4.3% late | −$264 (−1.26); 19.2% late | −$582 (−1.43); 36.1% late | 6 (8: 13% late) | none | none | none |

  The replays cover 2019-01-02 to 2026-11-13. Each leaves out the trades of its first sessions, for which the replay's volume forecast has no history (0 to 26 sessions between 2019-01-02 and 2021-07-23; 0 to 66 trades per list). A size is "not priced" when the replay could not price or could not finish one of its orders; its ledger then has no result from that day on, and the size is not used. The study's own test is stricter than anything used here: it fails a size as soon as one exit is late or one trade cannot be priced.

  The last four columns apply rules that are mine, not the study's. A size counts while it is priced and no more than a tenth of its executed exits finish late, which is the tolerance of the participation test above. Sizes are taken from the ladder 1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 25, 30, 40, 50, 75 and 100 contracts, from one contract up to the first that fails ("Last size with exits on time", with what stops it). Among those sizes the table gives the one with the most net profit a day, and the last ones, not above it, at which the Sharpe ratio is still 90% and two thirds of the position's one-contract Sharpe ratio in the same replay. Each of those cells gives the size, then the net profit a day and the Sharpe ratio at it.

  The six delivered NinjaBot versions in the same replay, from their one-minute-fill trade lists on NQ and ES (`/mnt/data/ninja-bot/Optimized Strategies/README.md` describes those versions):

| NinjaBot strategy | Version | Instr. | 1 contract | 5 contracts | 10 contracts | 20 contracts | Last size with exits on time | Size keeping 90% of the one-contract Sharpe | Size keeping 2/3 | Size with the most net profit |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|
| Trend | Delivered (`s3`) | NQ | $64 (0.76); 0.2% late | $267 (0.64); 1.1% late | $445 (0.54); 1.8% late | $657 (0.40); 2.6% late | 30 (40: 18% late) | 3: $180 (0.73) | 12: $511 (0.51) | 30: $755 (0.31) |
| Trend | Delivered (`s3`) | ES | $1 (0.03); 0.0% late | −$13 (−0.06); 0.0% late | −$58 (−0.14); 0.1% late | −$197 (−0.24); 1.0% late | 100 (end of the ladder) | 1: $1 (0.03) | 1: $1 (0.03) | 1: $1 (0.03) |
| Momentum | Delivered (`s3`) | NQ | $39 (1.03); 0.0% late | $165 (0.89); 0.6% late | $292 (0.79); 1.7% late | $457 (0.63); 3.0% late | 40 (50: 15% late) | 3: $104 (0.94) | 15: $389 (0.70) | 40: $684 (0.50) |
| Momentum | Delivered (`s3`) | ES | $8 (0.43); 0.0% late | $34 (0.40); 0.0% late | $57 (0.33); 0.4% late | $81 (0.23); 1.2% late | 100 (end of the ladder) | 6: $40 (0.39) | 12: $65 (0.31) | 25: $83 (0.19) |
| Impulse | Delivered (`s2`) | NQ | $115 (0.82); 1.0% late | $509 (0.75); 24.4% late | $821 (0.67); 42.5% late | $1,185 (0.56); 47.9% late | 2 (3: 10% late) | 2: $228 (0.82) | 2: $228 (0.82) | 2: $228 (0.82) |
| Impulse | Delivered (`s2`) | ES | $45 (0.63); 0.0% late | $219 (0.61); 0.3% late | $399 (0.55); 1.5% late | $675 (0.47); 8.1% late | 20 (25: 14% late) | 8: $333 (0.58) | 20: $675 (0.47) | 20: $675 (0.47) |
| Range | Delivered (`s2`) | NQ | $74 (0.53); 2.4% late | $232 (0.34); 31.1% late | $193 (0.16); 37.3% late | $46 (0.02); 40.1% late | 1 (2: 13% late) | 1: $74 (0.53) | 1: $74 (0.53) | 1: $74 (0.53) |
| Range | Delivered (`s2`) | ES | −$29 (−0.39); 0.0% late | −$204 (−0.54); 7.8% late | −$524 (−0.70); 19.7% late | −$1,259 (−0.88); 33.7% late | 6 (8: 15% late) | none | none | none |
| Volatility | Delivered (`s3`) | NQ | $80 (0.67); 0.2% late | $326 (0.55); 1.4% late | $501 (0.43); 2.0% late | $600 (0.26); 3.9% late | 25 (30: 12% late) | 3: $232 (0.66) | 8: $446 (0.48) | 15: $600 (0.34) |
| Volatility | Delivered (`s3`) | ES | $12 (0.18); 0.0% late | $36 (0.11); 0.2% late | $15 (0.02); 0.6% late | −$152 (−0.12); 1.1% late | 100 (end of the ladder) | 3: $37 (0.19) | 4: $35 (0.14) | 6: $43 (0.11) |
| TS4 | Delivered (`s2c`) | NQ | $33 (0.52); 0.3% late | $110 (0.35); 3.0% late | $118 (0.19); 11.7% late | $6 (0.01); 24.3% late | 8 (10: 12% late) | 2: $62 (0.49) | 5: $110 (0.35) | 8: $131 (0.26) |
| TS4 | Delivered (`s2c`) | ES | $21 (0.60); 0.0% late | $79 (0.46); 0.1% late | $126 (0.37); 0.9% late | $170 (0.25); 2.0% late | 30 (40: 13% late) | 2: $38 (0.56) | 8: $110 (0.40) | 20: $170 (0.25) |

- The same positions as one book. Each position trades at its size under one of the three rules, the positions' daily results are added up day by day, and capital is the book's daily standard deviation divided by 0.5%, as in the tables above. The rows for one minute use the same rules on the replays with orders worked over one minute. The last rows add the six NinjaBot versions, each at its own size under the same rule.

| Versions | Orders worked over | Each position at the size that | Positions given a size above zero | Net $/day | Sharpe | Since 2024: $/day, Sharpe | Largest drawdown | Capital at 0.5% daily volatility | Share of the $50 million aim |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| delivered versions | 1 minute | keeps 90% of the one-contract Sharpe ratio | 20 of 38 | $1,393 | 1.19 | $3,141, 2.20 | $355,833 | $3.73 million | 7.5% |
| delivered versions | 1 minute | keeps two thirds of it | 20 of 38 | $2,290 | 1.10 | $5,827, 2.26 | $756,523 | $6.61 million | 13.2% |
| delivered versions | 1 minute | has the most net profit a day | 20 of 38 | $2,623 | 0.79 | $8,163, 1.96 | $1,511,088 | $10.60 million | 21.2% |
| delivered versions | 3 minutes | keeps 90% of the one-contract Sharpe ratio | 17 of 38 | $2,446 | 1.10 | $5,021, 1.86 | $623,038 | $7.03 million | 14.1% |
| delivered versions | 3 minutes | keeps two thirds of it | 17 of 38 | $4,066 | 0.94 | $9,768, 1.84 | $1,277,518 | $13.72 million | 27.4% |
| delivered versions | 3 minutes | has the most net profit a day | 17 of 38 | $5,438 | 0.69 | $17,022, 1.70 | $3,705,585 | $25.15 million | 50.3% |
| capacity alternatives in place | 1 minute | keeps 90% of the one-contract Sharpe ratio | 19 of 38 | $1,546 | 1.23 | $3,015, 1.95 | $408,817 | $4.00 million | 8.0% |
| capacity alternatives in place | 1 minute | keeps two thirds of it | 19 of 38 | $2,970 | 1.10 | $6,191, 1.83 | $892,627 | $8.61 million | 17.2% |
| capacity alternatives in place | 1 minute | has the most net profit a day | 19 of 38 | $4,329 | 0.79 | $10,487, 1.52 | $1,913,074 | $17.37 million | 34.7% |
| capacity alternatives in place | 3 minutes | keeps 90% of the one-contract Sharpe ratio | 17 of 38 | $2,603 | 1.11 | $5,009, 1.74 | $700,680 | $7.43 million | 14.9% |
| capacity alternatives in place | 3 minutes | keeps two thirds of it | 17 of 38 | $4,716 | 0.94 | $9,809, 1.58 | $1,720,212 | $15.86 million | 31.7% |
| capacity alternatives in place | 3 minutes | has the most net profit a day | 17 of 38 | $6,093 | 0.71 | $14,272, 1.32 | $2,910,991 | $27.26 million | 54.5% |
| delivered versions and the six NinjaBot versions | 1 minute | keeps 90% of the one-contract Sharpe ratio | 31 of 50 | $2,343 | 1.51 | $5,371, 2.81 | $487,750 | $4.93 million | 9.9% |
| delivered versions and the six NinjaBot versions | 1 minute | keeps two thirds of it | 31 of 50 | $4,002 | 1.34 | $10,550, 2.83 | $919,987 | $9.48 million | 19.0% |
| delivered versions and the six NinjaBot versions | 1 minute | has the most net profit a day | 31 of 50 | $4,601 | 1.06 | $14,877, 2.74 | $2,316,988 | $13.79 million | 27.6% |
| delivered versions and the six NinjaBot versions | 3 minutes | keeps 90% of the one-contract Sharpe ratio | 28 of 50 | $3,777 | 1.42 | $8,105, 2.47 | $809,741 | $8.42 million | 16.8% |
| delivered versions and the six NinjaBot versions | 3 minutes | keeps two thirds of it | 28 of 50 | $6,711 | 1.20 | $16,715, 2.39 | $2,039,253 | $17.79 million | 35.6% |
| delivered versions and the six NinjaBot versions | 3 minutes | has the most net profit a day | 28 of 50 | $8,884 | 0.85 | $28,268, 2.12 | $4,596,795 | $33.28 million | 66.6% |
| capacity alternatives in place and the six NinjaBot versions | 1 minute | keeps 90% of the one-contract Sharpe ratio | 30 of 50 | $2,496 | 1.52 | $5,245, 2.59 | $543,471 | $5.20 million | 10.4% |
| capacity alternatives in place and the six NinjaBot versions | 1 minute | keeps two thirds of it | 30 of 50 | $4,681 | 1.30 | $10,914, 2.42 | $1,158,880 | $11.46 million | 22.9% |
| capacity alternatives in place and the six NinjaBot versions | 1 minute | has the most net profit a day | 30 of 50 | $6,306 | 0.97 | $17,201, 2.11 | $2,300,682 | $20.59 million | 41.2% |
| capacity alternatives in place and the six NinjaBot versions | 3 minutes | keeps 90% of the one-contract Sharpe ratio | 28 of 50 | $3,933 | 1.40 | $8,094, 2.33 | $884,908 | $8.89 million | 17.8% |
| capacity alternatives in place and the six NinjaBot versions | 3 minutes | keeps two thirds of it | 28 of 50 | $7,361 | 1.16 | $16,756, 2.11 | $2,336,672 | $20.08 million | 40.2% |
| capacity alternatives in place and the six NinjaBot versions | 3 minutes | has the most net profit a day | 28 of 50 | $9,539 | 0.86 | $25,518, 1.82 | $4,227,846 | $35.34 million | 70.7% |

  Four things to hold against these figures. The sizes were chosen where each position's replay was best, on the same history the figures come from. A late exit is priced by the replay, but it is a position still open after its deadline, and where the deadline is the end of the session it is a position carried through the break. Size is bought with risk-adjusted return: with orders worked over three minutes, the book of the delivered versions has a Sharpe ratio of 1.10 at the first rule's sizes ($7.03 million), 0.94 at the second's ($13.72 million) and 0.69 at the third's ($25.15 million). And the replay was not fitted to a real fill, while every class of this folder sends its whole order at once: the classes have no setting that works an order this way, and building one was not part of this work. The ledgers behind both tables are in `evidence/capacity/worked/` (every size of the ladder, day by day, at one and at three minutes); `evidence/capacity/worked_115/` holds the other schedule lengths for 115.
- Whether settings chosen for size would be different ones was not examined for these strategies (for the NinjaBot strategies the selection was repeated at 10 and 25 contracts).
- The tables do not measure whether adding instruments or strategies would raise or lower executable capacity. The ES and MES rows give each strategy's size when priced on its own. Strategies that trade in different minutes can raise the book's volatility, depending on how their daily net profits move together. Orders in the same minute can compete for the same volume or offset each other. For strategies with a larger profit per trade and slower signals, the same impact is a smaller share of the trade.

**How far to trust it.** The model is built from public market-structure sources and the one-minute bars. It has not been fitted to a single real fill of yours, and its results move with its impact coefficient. For the 40 delivered runs with a profitable size in both scenarios, the ratio of the most profitable size searched at half impact to the one in the main scenario has a median of 3.2 and ranges from 1.0 to 4.3. In 3 of them the half-impact size reaches the search ceiling of 150. For those runs the ratio is a lower bound with the reported main-scenario size held fixed. The way to find the real figure is to trade one contract, then two, then five, and compare the fills with the model's prices. To price a trade list, `tools/lib/capacity.py` requires a valid Analyzer run ID and reads its `meta.json`, even when you supply the trades separately. Known gaps: the bars near the quarterly contract rolls are thin, which lowers the calculated limits on those days (the continuous history holding the expiring contract is a possible explanation that I did not verify, and the capacity of another expiry was not measured); orders of different strategies in the same minute are priced as if each were alone; overnight liquidity is taken from the bars' volume without any depth data.

## Decisions made without asking

You were away for the night, so these were decided on the spot. Each is a choice you may want made differently; none is hidden in the numbers.

**What was optimized, and in what order**

1. Order: the forward-test book saved from atsforwardtest.com on 2026-11-17, by the closed net profit of each strategy's best deployment, best first (115, 134, 2 Enhanced, 159, 210A, 5 Enhanced, 210B, 130, 4 Enhanced, 4455, 133, 101v2, 120a Enhanced (July)). The four replicas without a row in that book follow: 3 Enhanced (February), 3 Enhanced (July), 120a (June), 131; 1 Enhanced and 112 joined them on 2026-11-30 (item 2). How far the work got is under "In short".
2. Strategy 132 has no optimized version (its rule, found on 2026-11-30, reads quote sizes, which NinjaTrader's historical data does not have). Enhanced 1 and 112, whose rules were found on 2026-11-30, join behind the other replicas. The three 121 variants need order-flow (Volumetric) bars and the 120b and 120c classes need the data provider's daily series, which a study on minute bars cannot supply.
3. "Without structurally changing the alpha" was read as: the form of each entry rule stays (the same indicators, conditions and order types), its numbers may change. Varied were the bar period, the trading window, stops, targets and trailing where a strategy has them, daily trade and loss limits where it has them, and indicator periods and thresholds. A changed bar period, period or window changes which signals become entries, and the exits were free to change too (table "How trades end"). If you count the author's bar period or indicator periods as part of what a strategy is, those are the versions to look at again; each section lists the candidates that were run with one-minute fills, and the class at the reference set-up is the comparison in every table. One limit on holding trades overnight was added afterwards (item 11).
4. The bar period was treated as a setting. Each strategy was run on its documented bar period and on the neighbours listed in its section.
5. The comparison is against the replica's documented reference set-up, run in the class of this folder, not against a deployment from the forward-test site: the saved pages of the best-ranked deployments (115 B, 134 B) give results and no settings. On 2026-11-29 I put every reference set-up beside the site's row of the same name over the same days ("The reference set-ups against the author's forward test"). Where the two do not trade alike I kept the published recipe as the reference set-up: the saved site gives no settings from which its deployments could be rebuilt.
6. No size setting was added to the classes (the NinjaBot classes got a `Contracts` setting; these keep their replica's way of sizing, and two of them, 210A and 210B, send one-contract orders written into the code). The size tables therefore say what the model gives for a trade list at N contracts, not that a class can be set to N as it stands.

**How the choice was made**

7. The objective and the selection rule are those of the NinjaBot strategies (`/mnt/data/ninja-bot/Optimized Strategies/README.md`): the annualized Sharpe ratio of daily net profit of one contract after costs, each day divided by the average daily range of up to 20 qualifying sessions before it, half from the whole history and half from 2024-2026, NQ and ES averaged; each combination's score is averaged with those of its neighbours one grid step away and the eligible combination with the highest average is the study's choice; at least 20 trades per 252 sessions on each instrument.
8. One grid per strategy, run on NQ and on ES; no second stage around the first choice, except for 115, 159, 210A and 210B. 115's second grid looks past the edge its first choice sat on and tests closing the day's last position at the cash close, which is where the cost model can carry size ("The second grid of 115"). I gave 115 that second look because it is first in the order of work and the box's queue for the others was long; it took the place of about an hour of their runs. 159 has a second grid for another reason: most sets of its first grid, and on NQ all four versions of its first final comparison, stop trading years before the end of the history, so that grid measured little about the last years ("The second grid of 159"). Its second grid also adds longer bar periods (15 to 240 minutes), by an addendum written during the stage's first run and before any of its results had been read. The author does not publish the data series 159 runs on, and longer bars were my choice of what else to try; the saved forward-test page does not establish a bar period. That grid and 29 test runs of 159 were put ahead of the other strategies' runs because 159 is fourth in the order of work: thirteen on why the class stops trading, and sixteen, after the second grid's candidates had been compared, on how much a result depends on the first day of a run ("How much a result depends on the day the run starts" in 159's section; the note written before them fixed that they change nothing in the choice). By the runs' own start and finish records they took 90 minutes of the test machine's time together (14 optimizer runs and 29 test runs). 210A has a second grid because no set of its first grid pays after costs on the author's one-minute bars: it runs the same grid on bars of 5 to 60 minutes ("The second grid of 210A"). Moving a one-minute strategy to bars of up to 60 minutes is the largest change of a bar period, as a multiple, that any grid here makes (159's second grid goes further in minutes, from 5 to 240), and I took it without asking because the alternative was to deliver a version that loses after costs; the one-minute candidates stay in the comparison. 210B is the same rule with a wider stop and target, so the longer bar periods were laid out for it too, before any optimizer run of it ("The second grid of 210B"). Before laying that grid out I replayed the rule off the test machine on eight bar periods, which is a look at the data: its fourteen runs on bar periods other than one minute are counted as earlier trials. The replay was rougher than its note says (the corrections under the note in 210A's section list how), and I left bars of 2 and 3 minutes out of the grid for a reason the note states wrongly. Where a section says a chosen setting sits on the edge of its grid, the search did not find where a further step stops helping. The grids of 120a (June) and 120a Enhanced (July) were cut from 1,215 to 135 sets per run on 2026-11-29 at 08:46 Central, before any of their runs had started: two of the settings they varied, the fallback stop and target in ticks, are used only for an entry made before ATR has its first value (the first `AtrPeriod` bars of a run), so every other combination would have run nine times. Both now stay at the reference set-up's values on NQ and at one fifth of them on ES. I found this when independent readers checked each remaining strategy's entry rule against its source (item 21); every other setting a remaining grid varies is read by its class's bar logic. Being read is not the same as acting, and one more setting came out for that reason: 101v2's grid was cut from 1,728 to 864 sets per run on NQ and from 864 to 432 on ES on 2026-11-29 at 09:10 Central, before any of its runs had started. It had given `DailyLossLimit` two values. Two probe runs, laid out before they ran, showed that this limit and the class's other halts on realized results do not act in a back-test: the class updates those results only for an execution whose side is reported as Flat, which NinjaTrader's help guide does not list as a value, and the probes returned the reference run's trade list byte for byte with the limits tightened. 101v2's section gives the counts, and says what the author's protected build shows on the same point. I did not build a version of 101v2 whose halts work. I then looked for the same fault elsewhere: no other research class tests an execution's side against Flat, and the two other strategies whose grids vary a limit on the day's result (130 and 3 Enhanced, February) read that result from NinjaTrader's own list of closed trades. Last, I counted for every grid how many different results its sets returned on one instrument and bar period, and a section now says so where more than a tenth of the sets repeat another set's result (159's grids most of all: 926 different results from 2,592 sets in the first, 3,514 from 9,072 in the second). I did not rerun or re-rank anything for it: the final comparison is made on one-minute-fill runs of the candidates, not on the grid. 5 Enhanced got no second grid: its choice sits on the shortest bar period of its grid (22 minutes), and the grid's sets on that period average about the same score as those on the next one (−0.43 against −0.46 on 33-minute bars), so a further step had no gain to follow. The grids of 4 Enhanced and 4455 were changed on 2026-11-29 at 09:57 Central, before any of their runs had started. As first laid out they kept the stop and the target on in every set and capped entries at one, three or five a day, so they could not run the family their reference set-ups belong to (stop and target off). Each of the two now has a switch and two distances, and the cap is one or ten. Of every sixteen combinations of the two switches and their distances, seven repeat another one's result, because a distance changes nothing while its switch is off. The two grids grew by 3,600 sets, which I estimated at 17 minutes of runs. The note quoted in each of the two sections gives the counts behind the change.

9. An optimized version is delivered only when it beats the reference set-up on the final score (one-minute fills, NQ and ES, whole history and 2024-2026). Otherwise the class keeps the reference set-up and its section says so. A window in which a version has no trade at all counts as a Sharpe ratio of zero in that comparison (as coded: any window with fewer than two days or whose daily results do not vary), and the days after a last trade stay in the calendar as days with a result of zero; I added that rule on 2026-11-29 at 06:20 Central when 159's comparison came out undefined; a delivered version whose final score is not above zero is marked in its verdict, because beating the reference set-up is then not the same as paying. A score above zero is an average over NQ and ES and over two windows, so a delivered version can still net a loss on one instrument or over half of the run. A verdict therefore names every instrument, the micros included, on which the delivered version nets a loss with one contract over the whole run, and says so when one half of an instrument's calendar years nets a loss of at least a tenth of that instrument's gain over the whole run. I added these two statements on 2026-11-29 at 08:32 Central, when 159's second-grid version came out with a gain on NQ and a loss on ES.
10. Which candidates went to the final comparison was decided by a script, not by hand: the study's choice, and the next entry of the study's list of best neighbourhoods that differs from it in at least two settings (`tools/ats_step.py` as it stood at 02:02 Central on 2026-11-29; the first complete grid study, 115's, ran at 02:44). Between 03:52 and 04:04 the script got a third candidate, `s1h`, for the four strategies of item 11 whose grid has the window-end switch; 134's `s1k` and `s1h` were queued by hand in those minutes, with the code of `tools/lib/atskeep.py` as it then stood.
11. A class default does not carry trades overnight where the reference set-up never does ("The holding rule": more than 5% of a candidate's trades held longer than ten hours on NQ or ES, against fewer than 1% for the reference set-up). A candidate that does is shown in its section as a labeled alternative when it scores above the default. I added this rule between 03:52 and 04:04 Central on 2026-11-29, after the final comparison of 134: its best-scoring candidate switches off the rule that closes a position at the end of the trading window and holds positions until the next day's session close, which the reference set-up never does (the table of holding times in its section has the figures). I count that as a change of what the strategy captures. The thresholds of ten hours, 5% and 1% are mine, and the test is on the length of a hold: it also bars a candidate that holds trades for more than ten hours without carrying any into the next calendar day, and the section says so where that happened. If you count an overnight hold as an ordinary result of tuning, the alternative in such a section is the version to use; its settings, results and study are listed there, and the summary and capacity tables of this document do not include it.
12. Distances stay in ticks or points as in the replicas. They were not converted to shares of the daily range (that was done for the NinjaBot strategies); NQ/MNQ and ES/MES have their own numbers where a distance is in ticks or dollars, and the class defaults are the NQ/MNQ values.
13. MNQ and MES take the settings of NQ and ES and were tested with them, not optimized separately.
14. The check that each class is the same strategy as its replica was run on NQ only, at the reference set-up only.

**Costs and capacity**

15. Commission and slippage come from the per-fill cost model, not from the Analyzer. A single order of one contract pays no market impact in the main scenario. The model is built from public sources and the minute bars and has not been fitted to real fills. Trades the model cannot price are left out of every priced figure. For the reference and delivered runs, `evidence/capacity/unpriced_trades.csv` gives one assigned reason per omitted trade.
16. Each strategy table gives four sizes. They are the most profitable size searched, the sizes keeping 90% and two thirds of the one-contract Sharpe ratio, and the size within the participation limit. Three of these measures determine the four book allocations. The first row takes the smaller of the profit and participation-limit sizes, with zero meaning no position. For the second row I raised a zero limit to one contract before applying the same profit cap (a floor I chose, not a size that passes the limit test). The third takes the smaller of the two-thirds size and the profit size. The fourth takes the profit size alone. Capital carried is the daily standard deviation divided by 0.5%, my assumption for the volatility target (you did not give one). The summary quotes the first row for NQ and ES alone because a mini and its micro draw on the same liquidity.
17. No order-slicing setting was added. The study of worked orders covered 115 and 134 at their reference set-ups only, and no schedule passed its test. I then replayed every delivered version and labeled alternative with its orders worked over one and over three minutes, and sized a book from those replays with rules of my own: a size counts while it is priced and no more than a tenth of its exits finish late, and each position takes the size with the most net profit a day, or the last size that keeps 90% or two thirds of its one-contract Sharpe ratio ("Carrying capacity"). The two schedule lengths, the ladder of sizes and the one-tenth tolerance are my choices.
18. The NinjaBot versions and the versions of this folder are also shown as one book, since you will run both.

**Housekeeping**

19. My statement, without a record in this folder: until 2026-11-29 nothing here was committed or pushed. That day you asked for a catalogue of the open-source strategies (`../CATALOGUE.md`) and for all of it to be pushed to main. Since then this folder's `.cs`, `.md` and `.py` files are committed with the catalogue and pushed to the repository's private remote; the repository's ignore rule for `independent-strategies/` keeps the run folders and the other generated data out of git, so those are on this machine only. Nothing from the archive was published anywhere else. The reviews of item 21 were run through multicodex, the route your delegation rule gives for sub-agent work; the model sessions that did them read a frozen copy of this folder and the files outside it that item 21 names.
20. The protected builds were not opened, and no key was read or stored; every class here derives from the independent replicas' source.
21. I had parts of this document checked against the folder's own evidence by independent readers: model sessions with read-only access, told to report only what the files prove. The first read the section on 159 and every text about it, on the build of 06:49 Central on 2026-11-29, together with three files outside this folder: the replication note and the source of the 159 replica (`independent-strategies/Strategy159Indep.md`, `.cs`) and the saved forward-test page of 159 (`forwardtest/strategy/strategy-159.md`). It reported 22 points: 9 wrong, 9 incomplete and 4 unclear (`evidence/reviews/ATS_159_review.md`). I applied all of them to the text and to the code that writes it. The worst was mine: the note written with 159's second grid said that every version of the first grid stops trading, which is true of most sets and not of all. The note is quoted as written and its errors are listed under it. The second read the section on 210A, the paragraph on its second grid and the corrected texts on 159, on the build of 07:26 Central, together with files outside this folder: the first report, the two files of one-minute bars that the replay of 210A reads, the sources of the 159 and 210A replicas (`independent-strategies/Strategy159Indep.md`, `.cs`, `Strategy210AIndep.cs`) and the saved forward-test page of 159. It reported 24 points: 14 wrong, 7 incomplete and 3 unclear (`evidence/reviews/ATS_210A_review_and_159_recheck.md`). Of the first report's 22 points it judged 13 resolved, 8 partly resolved and 1 resolved in a way that brought a new error. I checked each of the 24 against the code and the trade lists and applied all of them. The largest are about 210A's second grid: the note written with it says that the rule is stated wholly in bars and in ATR, describes the replay as run at the candidate's settings when on ES it was not, and gives a wrong reason for leaving out bars of 2 and 3 minutes. That note is quoted as written and its errors are listed under it. The reviewer also found, and I repeated, that the replay gives the test machine's one-minute trade lists exactly once two of its simplifications are removed. One point changed the tables: a run none of whose trades the cost model could price (159 on MES) now shows "n/a" where it showed zeros. A third check, by three sessions at about 08:40 Central, did not read this document: it read the sources of the research classes of the twelve strategies that had no decision yet, with the two sentences this document's registry gives for each entry rule, the reference set-up's settings and the first grid's lists. For eleven of the twelve it found no statement in the two sentences wrong, with qualifications for some (which bar a value is read on; a clock that is the bar's own and not a named time zone); two sentences do not carry what else an entry needs, which is why the sections give a longer paragraph. For 133 it found them wrong in two places (the reference set-up switches the bandwidth test off, and the entry test is a low at or under the lower band plus four ticks, with no limit on how far under). It also showed that two settings the grids of 120a (June) and 120a Enhanced (July) varied act only in the first bars of a run, and I cut those grids before they ran (item 8). The entry-rule paragraphs of the sections decided after 210A are mine, written from these reports after checking each clause against the source lines they cite (`evidence/reviews/ATS_entry_rules_check.md`). The reports and the requests they answered are in `evidence/reviews/`.

## What is in this folder

| Path | What it is |
|---|---|
| `Strategy<n>Optimized.cs` | The optimized version of one replica. The first lines give the chosen bar period and the instrument family the defaults are for; the header below them lists the settings that are fixed numbers in the replica, with the replica's value for each. |
| `evidence/studies/` | Each selection study as text and JSON (`ATS_<n>_s1.txt`, `.json`) and the candidate manifests (`ATS_<n>_candidates.json`). A manifest names the candidates taken to the final comparison and lists their settings for NQ and for ES; each run's `meta.json` gives the complete applied configuration. The optimizer's result folders used for these summaries are not here. |
| `evidence/runs/<run id>/` | The trade list (`trades.csv`) and the Analyzer settings (`meta.json`) of the one-minute-fill runs: `aref1h_<n>_<instrument>` is the reference set-up, `afin1_<n>_<candidate>_<instrument>` a candidate. Every candidate's runs are here, not only the delivered one's. |
| `evidence/capacity/` | The cost and capacity model: specification, parameters, sources, the review and its fixes, the report of the study of orders worked over several minutes, the daily ledgers of the replays of this folder's versions (`worked/`, gzipped; written by `tools/worked/ats_ledger.py` and read by `tools/atsworked.py`), the replay files of 115 at every schedule length (`worked_115/`), and the ledger of trades the model could not price in the reference and delivered runs, with one assigned reason per trade (`unpriced_trades.csv`). |
| `evidence/reviews/` | The reports of the independent readers who checked parts of this README against the folder (decisions item 21), each with the request it answered. A report describes the build it was made on; line numbers in it are that build's. |
| `evidence/verification/` | The check of each class against its replica: both runs of each comparison (`par2*_Strategy<n>Indep_NQ`, `par2*_Strategy<n>Optimized_NQ`) and the result (`replica_parity.json`). The checks of the delivered files that the status paragraph under "In short" names are here too: `class_checks.txt` and `.json` (each delivered file against its research class, line by line, and its defaults read back; `tools/verify_ats.py`), `run_checks.json` (what the `meta.json` of every run folder records), `offline_compile_check.txt` and `research_classes_on_test_machine.txt` (taken on the test machine by `tools/compile_ats.sh`). |
| `tools/` | The Python that produced the numbers and this README: `lib/` (selection rule `sel.py` and `study.py`, cost model `capacity.py`, evaluation `finals.py`, size curves `capsum.py`, tables `mkreport.py`, the holding rule `atskeep.py`, the cash-hours family `atscap.py`, the grids `ats_grids.py` and `ats_opt.py`), the unattended pipeline (`ats_step.py`, `ats_later.py`, `ats_autopilot*.sh`, and `ats_s2.py` with `ats_s2_wait.sh` for the second grids), the test runs of 159 `probes_ats.py`, the rough replay of the 210A rule on the one-minute bars `sim210.py` (it reads the bars exported from the platform, which are not in this folder), the final comparison `decide_ats.py` (and `decide_ats_as_first_applied.py`, the script as it stood before its texts were reworded), the builder `assemble_ats.py` and `build_ats.py` with the README's text parts (`parts_ats/`) and the chosen candidates (`choices_ats.json`), and the classes as generated, before the chosen defaults were written in (`class_sources/`). The checks of the delivered files are `verify_ats.py`, `compile_ats.sh` and `status_ats.py`, and `install_ats.sh` runs the build and the checks in order. After an install it runs `catalogue_ats.py` (with `catalogue_common.py` and the checked descriptions it prints, `catalogue_descriptions_ats.json`), which writes the catalogue of the open-source classes, `../CATALOGUE.md`, from the same decisions and run folders and compares its figures with this README's table. `box/` holds the scripts that drive the Strategy Analyzer on the test machine: the batch back-test runner (`runner.py`), the optimizer driver (`optrun.py`), the window automation both use (`sa_box.py`) the probes written while the optimizer driver was built (`opt_probe1.py` to `opt_probe5.py`), and the three PowerShell scripts of the offline compile check. The shell scripts call two helpers of mine that are not in the folder, because they hold the test machine's login. |

**What can be checked from this folder alone, and what cannot.** The trade lists support the arithmetic of the Analyzer-side tables (trade counts, how trades end, time in a trade, profit before costs) and the comparison of each class with its replica. Running the pricing model (the results, yearly, size and book tables), checking which trades it admits and reproducing any volume-dependent result need the one-minute bars exported from the platform's history. Repeating the walk-forward and overfitting calculations needs the optimizer's result folders. The folder omits both the bars (1.8 to 2.8 million one-minute rows per instrument) and the optimizer results (several hundred megabytes). The working copy that holds them, together with the code and results of the worked-orders study, is `/mnt/data/ats-strategies-backtests/2026-11-28-optimization/`. The README builders expect the working copy's original layout, with the builders under `opt/deliver/` and their libraries under `opt/lib/`. In that layout `tools/lib/bars.py`, `parity.py` and `gen_optimized.py` must point to the working copy. The combined book also reads the NinjaBot runs, which are in `/mnt/data/ninja-bot/Optimized Strategies/evidence/runs/`.

**What is in git.** The repository's ignore rule for `independent-strategies/` keeps three kinds of file in git: `.cs`, `.md` and `.py`. Of this folder a clone therefore has this README, the class files, the Python of `tools/`, the README's text parts, the classes as generated and the written documents under `evidence/` (the capacity model's documents, the reviewers' reports and the design notes of the second grids). It does not have the data: the run folders, the studies as text and JSON, the ledgers, the verification records, `choices_ats.json`, the catalogue's description file, nor the shell and PowerShell scripts. Those are on the machine that made them and in the working copy named above.
