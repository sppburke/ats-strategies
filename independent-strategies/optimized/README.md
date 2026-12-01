# Optimized versions of the independent ATS replicas

Built 2026-11-29. **These are not the author's strategies and not the author's settings.** Each class here is a copy of the source of one of the independent replicas in the folder above (`Strategy<n>Indep.cs`) under a new name. It keeps the form of the replica's entry rule, turns some of the replica's fixed numbers into settings (each file's header lists them with the replica's value) and has default settings chosen by the study described below. Every class name ends in `Optimized`, and every file says in its first lines which settings were chosen and for which instruments and bar period.

All figures are back-tests on historical bars with modeled trading costs. None is a live result, and none is advice. They are not comparable with the figures on atsforwardtest.com: those are the author's simulated forward tests on live data before costs, and the saved pages of the best-ranked deployments (115 B and 134 B) give results and no settings. Over the days of the forward test most reference set-ups here do not trade as the site's rows of the same name do ("The reference set-ups against the author's forward test").

## In short

**Of the 9 strategies in this folder, 9 get optimized default settings (115, 134, 2 Enhanced, 159, 210A, 5 Enhanced, 210B, 130 and 112).** **For 130 and 112 the delivered version's final score is not above zero: it does least badly among the candidates on that score, and beating the reference set-up is then not the same as paying.** The score is an average of risk-adjusted figures, not a sum of dollars: with one contract, after costs and over the whole run, 130's delivered settings net −$13,579 on NQ and −$16,088 on ES and 112's delivered settings net −$109,927 on NQ and −$63,032 on ES. **A score above zero is not a gain on every instrument:** with one contract, after costs and over the whole run, 159's delivered settings net −$29,962 on ES and −$4,199 on MES (against $107,058 on NQ and $10,143 on MNQ), 210A's delivered settings net −$12,024 on ES and −$495 on MES (against $194,402 on NQ and $17,498 on MNQ), 5 Enhanced's delivered settings net −$18,947 on NQ and −$2,026 on MNQ (against $55,023 on ES and $3,666 on MES) and 210B's delivered settings net −$5,490 on ES and −$1,313 on MES (against $228,802 on NQ and $19,816 on MNQ). A candidate is delivered only when it beats the reference set-up on the final comparison (the score of the one-minute-fill back-tests on NQ and ES, half from the whole history and half from 2024-2026). Six things to hold against the result:

- **The settings were chosen on the same 2019-2026 history the tables show.** Each section gives walk-forward and overfitting figures from inside its grid; they test the selection rule after the fact and are not out-of-sample results. In the next-year checks inside each grid (settings chosen a year at a time from the trades of earlier years, with cost inputs that come from each combination's whole run), the selection scored below its study's own choice on the same days in 33 of 36 comparisons (each strategy with optimized defaults on NQ and on ES, from the instrument's own earlier years and from both instruments'), and below the grid's set that has the reference set-up's values of the settings the grid varies (what a grid holds fixed can differ from the reference run's, as the daily loss limit does for 210A) on the same days in 6 of the 16 comparisons that have such a set (5 Enhanced: 3 of its 4 and 130: 3 of its 4). The probability of backtest overfitting is 0.79 for 159, 0.40 for 5 Enhanced, 0.27 for 134, 0.06 for 115, 0.06 for 210B, 0.04 for 2 Enhanced, 0.01 for 112, 0.00 for 210A and 0.00 for 130. At 0.50 or more (159) the settings the rule chose on one half of the history ranked in the lower half of the grid on the other half in most splits, and the section's verdict calls the evidence weak.
- **One grid per strategy is one look.** The choices were not refined in further stages as the NinjaBot choices were (the exceptions among the strategies decided so far are 115, 159 and 210A, each with a second grid laid out after its first results had been seen; 210B has a second grid laid out before its own first grid ran, with 210A's first results in view); where a section says a setting sits on the edge of its grid, the search did not find where a further step stops helping. On NQ since 2024 the delivered settings' score (the range-normalized Sharpe ratio of 2024-2026) is about the same as the reference set-up's or lower for 130 (−0.05 against −0.07).
- **The form of each entry rule is the replica's; its numbers are not.** Bar periods, trading windows, indicator periods and exits were free to change, and a changed bar period, indicator period or window changes which signals become entries, so a delivered version does not take the replica's trades. The table "How trades end" shows, for each strategy, how the delivered settings change the way trades end and how long they last.
- **Where the best-scoring settings hold trades longer than ten hours and the reference set-up does not, they are not the default.** A candidate with more than 5% of its trades held longer than ten hours, against fewer than 1% for the reference set-up, is shown as a labeled alternative with its settings and results, and the default is chosen among the other candidates ("The holding rule"). This applies to 134 (alternative `s1`: score 1.17 against 0.74 for the default) and 159 (alternative `s2`: score 0.56 against 0.40 for the default; none of its long trades runs into the next calendar day, so the rule bars it by its test, the length of a hold, and not by an overnight carry).
- **Where another candidate earns more at the size the cost model accepts, it is shown as a labeled capacity alternative.** The size meant is the strict size: the smaller of a version's participation-limit size and its most profitable size searched ("Capacity alternatives"). This applies to 115 (`s2c`: net $1,516 a day at its strict sizes on NQ and ES together, against $207 for the default; score 1.28 against 1.43). The summary table and the capacity tables use the delivered settings; the last capacity tables repeat the book with the capacity alternatives in place.
- **A class can stop trading in the back-test.** For 159, the reference set-up enters its last trade on NQ on 2022-04-19 and on ES on 2020-01-02; the delivered version does not stop: it enters its last trade on NQ on 2026-11-13 and on ES on 2026-11-13 (the runs end on 2026-11-13). The final comparison keeps the whole calendar: the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-2026 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; the trade lists show that these hold no trade), so such a version's score says little about the last years. Its section says what is known about the cause.

- **One contract of each of the 9 strategies on NQ, delivered settings:** net $549 a day, Sharpe ratio 1.13, largest drawdown $130,110; since 2024 $1,115 a day at 1.70. The same with the reference set-ups: −$466 a day, Sharpe ratio −1.71, largest drawdown $983,418; since 2024 −$473 a day at −1.47.
- **One contract of each of the 9 strategies on ES, delivered settings:** net $58 a day, Sharpe ratio 0.22, largest drawdown $152,673; since 2024 $310 a day at 0.93. The same with the reference set-ups: −$430 a day, Sharpe ratio −2.36, largest drawdown $893,948; since 2024 −$399 a day at −1.98.
- **Size.** On NQ and ES together, the model converts the standard deviation of daily net profit to capital at 0.5% daily volatility. The first allocation takes the smaller of each version's most profitable size searched and its participation-limit size. The latter is the last consecutive size from one at which the model can close every position and flags no more than a tenth of entries and no more than a tenth of exits needing market execution for exceeding the volume limit. A version gets no position when either size is zero. This gives **$2.39 million (4.8% of the $50 million aim, net $551 a day)** with 6 of the 18 positions given a size above zero (134 on NQ, 159 on NQ, 115 on ES, 134 on ES, 2 Enhanced on ES, 5 Enhanced on ES). Raising a zero participation-limit size to one contract before applying the same profit cap gives $3.24 million (6.5% of the $50 million aim, net $1,076 a day) and adds one contract each for 115 on NQ, 2 Enhanced on NQ, 210A on NQ, 210B on NQ. The book gives $12.7 million (25.4% of the $50 million aim, net $3,875 a day) at the two-thirds Sharpe sizes capped at the most profitable sizes searched, and $31.2 million (62.4% of the $50 million aim, net $5,552 a day) at the most profitable sizes searched. The last two put orders above the participation limit, where the impact formula has no support. **None of these reaches the $250,000 a day of standard deviation that $50 million means at that volatility.** They are neither a ceiling on what could be carried nor sizes shown to be executable: "Carrying capacity" says what they rest on and what would add to them.
- **With the six delivered NinjaBot versions added** (NQ and ES, 2,035 session days from 2019-01-02; the same measure, capital at 0.5% daily volatility): **$4.21 million (8.4% of the $50 million aim; net $1,225 a day)** with each version at its participation-limit size, which is one contract or more for 14 of the 30 positions; $5.31 million (10.6% of the $50 million aim; net $1,999 a day) when the 7 others that have a profitable size trade one contract although their limit size is zero; $19.6 million (39.2% of the $50 million aim; net $6,620 a day) at the sizes that keep two thirds of each version's one-contract Sharpe ratio; and $49.6 million (99.1% of the $50 million aim; net $9,561 a day) at the sizes with the most net profit among those searched. The last two put orders above the participation limit, where the impact formula has no support.
- **With the capacity alternative of 115 (`s2c`) in place of its default** (an alternative is not a class default; NQ and ES, each version at the smaller of its participation-limit size and its most profitable size searched): $8.03 million (16.1% of the $50 million aim; net $1,860 a day) with 7 of the 18 positions given a size above zero; with the six NinjaBot versions added, $9.33 million (18.7% of the $50 million aim; net $2,534 a day) with 15 of the 30 positions given a size above zero.
- **With every order kept inside the model's volume limits** (a replay in which orders are worked over three minutes; the classes have no setting that does this), the delivered versions on NQ and ES carry $7.78 million (15.6% of the $50 million aim; net $2,449 a day, Sharpe ratio 1.00) at the sizes that keep two thirds of each position's one-contract Sharpe ratio, and $15.85 million (31.7% of the $50 million aim; net $3,016 a day, Sharpe ratio 0.60) at the sizes with the most net profit a day. With the capacity alternatives in place: $10.56 million (21.1% of the $50 million aim; net $3,138 a day, Sharpe ratio 0.94) and $22.23 million (44.5% of the $50 million aim; net $4,421 a day, Sharpe ratio 0.63). With the six delivered NinjaBot versions added to those: $17.11 million (34.2% of the $50 million aim; net $5,783 a day, Sharpe ratio 1.07) and $32.59 million (65.2% of the $50 million aim; net $7,866 a day, Sharpe ratio 0.77).

| Strategy | Delivered settings | Instr. | Reference set-up: Sharpe, net $/day | Delivered: Sharpe, net $/day | Delivered since 2024: Sharpe, $/day | Max drawdown | Contracts with the most net profit among the sizes searched (model) | Contracts within the participation limit (model) |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 115 | optimized (`s1`) | NQ | 0.09, $10 | 1.47, $293 | 1.87, $472 | $53,920 | 26 ($2,967/day) | 0 |
| 115 | optimized (`s1`) | MNQ | −0.09, −$1 | 1.39, $28 | 1.75, $44 | $5,801 | 28 ($298/day) | 0 |
| 115 | optimized (`s1`) | ES | −0.36, −$21 | 0.71, $80 | 1.02, $133 | $39,852 | 18 ($565/day) | 3 |
| 115 | optimized (`s1`) | MES | −0.77, −$5 | 0.32, $4 | 0.71, $9 | $4,111 | 3 ($7/day) | 1 |
| 134 | optimized (`s1c`) | NQ | 0.60, $17 | 0.59, $41 | 1.02, $94 | $22,330 | 16 ($267/day) | 3 |
| 134 | optimized (`s1c`) | MNQ | 0.74, $2 | 0.52, $4 | 1.04, $10 | $2,143 | 18 ($26/day) | 1 |
| 134 | optimized (`s1c`) | ES | −0.47, −$7 | 0.33, $11 | 0.38, $15 | $14,321 | 13 ($57/day) | 12 |
| 134 | optimized (`s1c`) | MES | −1.12, −$1 | 0.09, $0.3 | 0.14, $1 | $1,713 | 2 ($0.3/day) | 7 |
| 2 Enhanced | optimized (`s1b`) | NQ | −0.26, −$49 | 1.21, $25 | 1.22, $27 | $8,272 | 19 ($204/day) | 0 |
| 2 Enhanced | optimized (`s1b`) | MNQ | −0.14, −$3 | 0.95, $2 | 0.55, $1 | $840 | 16 ($13/day) | 0 |
| 2 Enhanced | optimized (`s1b`) | ES | −0.39, −$41 | 0.25, $3 | 0.94, $10 | $6,160 | 4 ($6/day) | 3 |
| 2 Enhanced | optimized (`s1b`) | MES | −0.41, −$5 | 0.11, $0.1 | 0.34, $0.4 | $741 | 1 ($0.1/day) | 1 |
| 159 | optimized (`s2c`) | NQ | −0.25, −$2 | 0.69, $53 | 1.78, $187 | $53,609 | 9 ($199/day) | 4 |
| 159 | optimized (`s2c`) | MNQ | −1.07, −$1 | 0.68, $5 | 1.12, $12 | $3,758 | 11 ($23/day) | 2 |
| 159 | optimized (`s2c`) | ES | −1.08, −$2 | −0.38, −$15 | 0.22, $11 | $61,802 | 0 ($0/day) | 14 |
| 159 | optimized (`s2c`) | MES | n/a (0 of 2 trades priced) | −0.74, −$3 | −0.15, −$1 | $6,031 | 0 ($0/day) | 7 |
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
| 112 | optimized (`s1`) | NQ | −2.43, −$164 | −1.30, −$54 | −1.28, −$56 | $109,927 | 0 ($0/day) | 0 |
| 112 | optimized (`s1`) | MNQ | −3.12, −$21 | −0.85, −$4 | −0.50, −$2 | $7,538 | 0 ($0/day) | 0 |
| 112 | optimized (`s1`) | ES | −0.57, −$44 | −1.41, −$31 | −1.53, −$36 | $68,937 | 0 ($0/day) | 1 |
| 112 | optimized (`s1`) | MES | −1.09, −$9 | −2.46, −$5 | −2.59, −$5 | $6,958 | 0 ($0/day) | 0 |

"n/a" marks a run none of whose trades the cost model could price ("Trades the model cannot price"). Such a run has no figures, which is not a result of zero: 159 on MES (the reference set-up's 2 trades, filled at a minute for which the model does not yet have 20 earlier sessions with a bar).

Sharpe is the annualized Sharpe ratio of daily net profit of one contract after modeled costs, 2019 (or the instrument's first day of history) to 2026-11-13, fills on one-minute bars. The **reference set-up** is the comparison every delivered version is measured against: the settings the replica's own page documents, run in the class of this folder ("How the optimization was done"). The last two columns give the most profitable contract count found in the size search and the last consecutive size that passes the model's participation tests. At each size through that limit the model could close every position and flagged no more than a tenth of entries and no more than a tenth of exits needing market execution. Where the first is far above the second, the profit figure rests on orders larger than the model can vouch for; see "Carrying capacity".

**What was checked, and what was not.** This build was made from the decisions as they stood on 2026-12-01 at 00:36 CT. The records are in `evidence/verification/`. Every back-test of this folder was run on the test machine (NinjaTrader 8.1.9.1, read from the installed program when the record was taken). Apart from the replica's side of each check against the replica, each was run by a research class: the source of the delivered file with the reference set-up as its defaults, run with its settings passed explicitly. The folder holds 215 run folders, and in each of them `meta.json` records the run as complete with every required setting applied (`run_checks.json`). For each of the 9 strategies here, the research class file installed there is byte for byte the file the delivered class was made from (SHA-256, `research_classes_on_test_machine.txt` and `class_checks.txt`). The research files there were last written on 2026-11-30 at 22:19:59 CT, **after the earliest run in this folder started** (2026-11-28 at 22:26:58 CT). Each delivered file differs from its research class only in comment lines added at the top and in the default values added at the end of `State.SetDefaults`, and the defaults read back from it are the delivered settings for NQ and MNQ (`class_checks.txt`: 9 of 9 files pass). The 9 delivered files compiled offline against NinjaTrader's assemblies and the installed custom assembly with zero errors and one compiler-option warning (`offline_compile_check.txt`, captured 2026-12-01 at 00:38:07 CT). The files compiled are the files of this folder (SHA-256 in both records). At the reference set-up on NQ, the research class gave its replica's trade list for each of the 9 strategies (`replica_parity.json`; 21 to 11,697 trades). Not done: the delivered files themselves have not been installed in NinjaTrader, so no run was made with them: every trade list here is a research class's run with the settings passed explicitly, and that the defaults are the delivered settings rests on reading the source back; the check against the replica was made on NQ only; no class was run in Playback or on a simulated or live account. My own statement, without a record in this folder: nothing was pushed or uploaded anywhere.

Done, in this order: 115, 134, 2 Enhanced, 159, 210A, 5 Enhanced, 210B, 130, 112. Not done when this document was built: 4 Enhanced, 4455, 133, 101v2, 120a Enhanced (July), 3 Enhanced (February), 3 Enhanced (July), 120a (June), 131, 1 Enhanced.

## Installing and running

Copy the `.cs` file of a strategy into `Documents\NinjaTrader 8\bin\Custom\Strategies\` and compile in the NinjaScript Editor (F5). The classes sit in a namespace of their own (`NinjaTrader.NinjaScript.Strategies.AtsOptimized`), so a class installs next to its replica and the author's builds without replacing anything. Indicator files to compile with a class: `Strategy5EnhancedOptimized` needs `DoubleStochasticsinput.cs` (it is in the folder above this one). Every other class in this folder needs nothing beyond its own file.

Things to set by hand, because a NinjaScript class cannot set them or because the classes differ in them:

- **The bar period.** It is part of what was optimized and is not a class setting. The first lines of each file and the strategy's section below give the minutes for NQ/MNQ and for ES/MES.
- **The instrument family.** Distances in these classes are in ticks or points, as in the replicas, not shares of the daily range, so NQ/MNQ and ES/MES can need different values. The class defaults are the NQ/MNQ values; where ES/MES differ, the first lines of the file and the section list them.
- **The clock.** Time settings are in the platform's time zone. **The defaults are for a NinjaTrader set to US Central time** (the test machine's setting). On an Eastern-time platform add one hour to every time setting.
- **Size.** The classes do not share one size setting, and they were not given one: each sets the size of its orders as its replica does. Each strategy's section says how under "Size". Some have a class setting, some use NinjaTrader's own default quantity, and some send one-contract orders written into the code. Every back-test here is of the class at its default size, and each section says when a trade list holds anything but one-contract trades.

## How the optimization was done

**Goal.** The best risk-adjusted return per day after trading costs, for one contract, without changing what each strategy trades on. I read that as: the form of each entry rule stays the replica's (the same indicators, conditions and order types) and its numbers may change. What was varied differs by strategy and is listed in each section: the bar period, the trading window and whether a position is closed at its end, stop, target and trailing distances where the strategy has them, daily trade and loss limits where it has them, and indicator periods and thresholds. Some of those periods and thresholds are fixed numbers in the replica and settings here, with the replica's value as the class's default before the chosen defaults were written in. A changed bar period, indicator period or window changes which signals become entries, so a delivered version does not take the replica's trades.

**The reference set-up.** Every comparison is against the settings the replica's own page documents (the author's published set-up where there is one, the replication audit's where there is not), run in the class of this folder on the documented bar period at the class's default size. Before anything was optimized, each class was run at that set-up beside its replica on NQ and the two trade lists were compared; each section gives the result under "Check against the replica", and `evidence/verification/` holds both runs. The comparison was made on NQ only and at the reference set-up only.

**Data and runs.** NinjaTrader 8.1.9.1 Strategy Analyzer on the test machine (clock: US Central), contracts NQ 12-26, ES 12-26, MNQ 12-26 and MES 12-26 with the platform's history: NQ and ES from 2019-01-02, MNQ from 2019-05-06, MES from 2021-12-01, all to 2026-11-13. Commission and slippage were left at zero in the Analyzer and charged afterwards, per fill, by the cost model below.

**One grid per strategy.** Each strategy has one optimizer grid, run on NQ and on ES on each bar period listed in its section; the bar period counts as one more setting. The ES grid has the shape of the NQ grid. Where a distance is in ticks or dollars its ES values are other numbers, and the study pairs the values by their position in the grid (the smallest NQ value with the smallest ES value, and so on), so a candidate can have different numbers for the two families. All seventeen grids were laid out before the first optimizer run of any of these classes: the two files that define them (`tools/lib/ats_grids.py`, `tools/lib/ats_opt.py`) were last changed at 21:44 and 21:56 Central on 2026-11-28, and the first run started at 22:35. What was known then were the replicas' earlier back-tests at their reference set-ups and the author's published figures. The optimizer runs use the Analyzer's standard fill resolution. From each grid the study's choice (`s1`), a second candidate where the study's list of best neighbourhoods has one that differs from the choice in at least two settings (`s1b`), for four strategies the choice of the sets that cannot carry a trade overnight where `s1` can (`s1h`, "The holding rule" below), the choice of the sets that trade only in the cash-session hours (`s1c`, "Capacity alternatives" below), and the reference set-up were then run as ordinary back-tests with **fills on one-minute bars** (order fill resolution High, 1 minute) on NQ, ES, MNQ and MES. Four strategies have a second grid, each with the candidates `s2` and `s2c`: 115 ("The second grid of 115" below), 159 ("The second grid of 159"), 210A ("The second grid of 210A") and 210B ("The second grid of 210B"). In this build the second grid's candidates are in the final comparison for 115, 159, 210A and 210B. MNQ and MES take the settings of NQ and ES and were not optimized separately.

**The selection rule** (the one applied to the NinjaBot strategies earlier the same night. The folder holds the code that applies it, `tools/lib/sel.py`, `tools/lib/study.py` and `tools/decide_ats.py`, not a dated record of when it was written):

- A settings combination's score is the Sharpe ratio of its daily net profit, each day divided by the average daily range of up to 20 qualifying sessions before it (so that a volatile year does not outweigh a quiet one; a session qualifies with at least 70% as many one-minute bars as the longest session seen up to that date, and the first stored day has nothing before it and uses its own range), averaged over NQ and ES, half from the whole history and half from the last three calendar years (2024-2026).
- The choice is the combination with the best *neighbourhood*: its score is averaged with those of the combinations one grid step away in one numeric setting (switches and named modes stay fixed). Averaging lowers the rank of an isolated best point against a broad plateau; it does not rule such a point out.
- A combination is eligible only with at least 20 trades per 252 sessions on average on each instrument.
- The same rule is then applied inside the grid a year at a time (walk-forward: settings chosen from the years before, scored on the next year) and inside 252 half/half splits of the history (probability of backtest overfitting). The deflated Sharpe ratio of a study counts every combination of its grid as a trial.
- The final comparison between the reference set-up and the candidates uses the same score on the one-minute-fill runs. **An optimized version is only delivered when it beats the reference set-up on that score; otherwise the class keeps the reference set-up and its section says so.** The candidate with the highest final score among those the holding rule allows is the one compared with the reference set-up. A period with fewer than two days, or one over which a version's range-normalized daily results do not vary, counts as a Sharpe ratio of zero, where the formula gives no figure. A period without any trade is such a period; the zero alone does not show that there was no trade, and where a section says a version did not trade it says so from the trade list. The calendar is not shortened: the days after a version's last trade stay in its whole-history figure as days with a result of zero, and the 2024-2026 half keeps its weight. I set that on 2026-11-29 at 06:20 Central, when the comparison of 159 came out undefined: none of the four versions then compared (the reference set-up, `s1`, `s1b` and `s1h`) enters a trade on NQ in 2024-2026. A delivered version whose final score is not above zero is marked as such in its verdict.

**The holding rule.** A class default does not carry trades overnight where the reference set-up never does. The test is made on the one-minute-fill runs: a candidate carries trades overnight when more than 5% of its trades on NQ or on ES are held longer than ten hours while fewer than 1% of the reference set-up's are. Such a candidate cannot be the default. I count holding a position through the night as a change of what a strategy captures, not as tuning, whichever setting brings it about. The test is on the length of a hold and not on the clock, so it also bars a candidate whose long trades begin and end on one calendar day; a section says so where that is the case. When such a candidate scores above the default, its section shows it as a labeled alternative, with its settings, results, holding times and study.

Four of the grids (115, 134, 159 and 131) include `FlattenAtWindowEnd`, the switch that closes a position at the end of the strategy's own trading window, and trading windows of very different lengths. The reference set-up of all four has the switch on and a window of at most five and a quarter hours. So that the default of these strategies has a candidate of its own when the grid study's choice fails the test, their grid is studied a second time on the sets that keep the switch on and have a window of at most ten hours, and that study's choice is run as candidate `s1h`. With the switch on, a trade cannot outlast the window.

This rule was added during the night, after the final comparison of 115 and 134 and before any study of the other strategies existed (`tools/lib/atskeep.py`). Its first form, at 03:52 Central on 2026-11-29, only kept the switch on. The candidate it produced for 134 (`s1k`) still held 277 of its 1,631 NQ trades longer than ten hours, because its window ran from 17:30 to 12:45 on the next day. The second form, at 04:04, added the limit on the window and the test on the runs. For 134 the rule is therefore a decision made after seeing its results: its best-scoring candidate holds positions overnight. For 115 it changes nothing, because none of its candidates does.

**The second grid of 115.** 115 is the first strategy of the order of work and has the largest profit of those finished so far, and its first-stage choice had two weaknesses the first grid could not look at. Its `PfePeriod` of 20 was the largest value that grid tested. And about half of its trades end at 16:00 Central, when NinjaTrader closes the position at the end of the futures session, a thin minute in which the cost model accepts no order on NQ ("Carrying capacity"). The second grid steps the trading window by one hour around the first choice, including an end at 15:00 that closes the day's last position at the close of the cash market, and takes `PfePeriod` up to 40. It was laid out after 115's first results and its final comparison were known, and before any run of it: its section quotes the note written then, with the two candidates it fixes. `s2` is the choice of the selection rule on the second grid. `s2c` is the choice among that grid's sets that close the last position at the cash close, when `s2` is not one of them. The second grid's choice turned out to be the set that `s1` already is (a window from 08:30 to 16:00, `PfePeriod` 20, `PfeSmooth` 10, 60-minute bars), so `s2` has no run of its own and the tables show it as `s1`. The first grid's 5,940 sets count as earlier trials in the second grid's deflated Sharpe ratio. The delivery rule is unchanged, and both candidates are compared with the others on the final score. The note also fixed that `s2c`, if not delivered, would be shown as a labeled capacity alternative when its participation-limit size on NQ or on ES is larger than the delivered version's. The general rule of the next paragraph was written 45 minutes later and now decides this for every strategy; for 115 both rules name `s2c`.

**The second grid of 159.** Most sets of 159's first grid stop trading years before the end of the history: in the optimizer's runs, 854 of its 1,296 sets on NQ and 698 on ES make their last trade in 2019, and 147 on NQ and 74 on ES have a trade in 2024-2026 (`evidence/studies/ATS_159_s1_last_trade.json`). Of the four versions its first final comparison had (the reference set-up, `s1`, `s1b` and `s1h`), none enters a trade on NQ after April 2022; on ES the reference set-up stops in January 2020 and `s1` in January 2023, and `s1b` and `s1h`, which have the same trades, stop in December 2024. So most sets of that grid made their trades early in the history (the study still scores them on the whole calendar, the later days counting as days with a result of zero), and the final comparison had little to score for 2024-26: nothing on NQ, and on ES the one year in which `s1b` and `s1h` still trade. The cause, as I read the code, is the class's regime switch, which the first grid held at the reference set-up's value. At these settings every entry order is sent in the class's Mixed regime, because the entries of its other three regimes cannot trigger. With `TrendThreshold` at 0.6 the class does not propose Mixed at a bar where the trend weight, as the regime of the moment computes it, is above the threshold. Its records change only when a trade closes, so once the class is flat and outside Mixed with both of those weights above the threshold (the one the Range regime computes and the one the Bullish and Bearish regimes compute), nothing changes them again and it stays out of Mixed for good. 159's section gives the code lines and the test runs behind that reading, and quotes the note written with the second grid, followed by the corrections to it. The second grid is the first grid again with `TrendThreshold` at 1, a value the trend weight never passes, so the class never proposes its Bullish or Bearish regime; that removes this way of stopping and does not force an entry. The grid was laid out on 2026-11-29 at 06:24 Central on bars of 5 and 8 minutes, after 159's first final comparison and eight test runs and before any run of the stage. An addendum written at 06:37, during the stage's first run and before any of its results had been fetched or read, adds bar periods of 15, 30, 60, 120 and 240 minutes. The author does not publish the data series 159 runs on, and the 5 minutes of the reference set-up come from the replication's own runs. Longer bars were my choice of what else to try: the saved forward-test page gives neither the bar period nor the quantity nor the settings, so its few, large closes do not establish one. `s2` is the choice of the selection rule on the second grid. `s2c` is the choice among its sets that trade the cash hours, a window of 08:30 to 15:00 Central, with the window-end exit on, on a bar period that has a bar closing at 15:00 (5, 8, 15, 30, 60 or 120 minutes; not 240). A position still open at the bar that closes at 15:00 is sent a market exit there, which fills on the next one-minute bar. `s2c` is run when `s2` is not one of those sets. The second grid has 4,536 sets per instrument, and the first grid's 1,296 sets count as earlier trials in its deflated Sharpe ratio. The delivery rule is unchanged: the two candidates join the first grid's in the final comparison when their runs are in.

**The second grid of 210A.** No set of 210A's first grid pays after costs: its study finds a positive net result in 0% of the 324 sets on NQ and in 0% on ES, and both of its candidates score below −1.4 on the final comparison. The first grid ran on one-minute bars, the author's data series, and there the move the rule catches is smaller than the cost of trading it: over the trades of `s1` that the cost model prices, a trade makes $8.46 on NQ and $2.04 on ES before costs and is charged $17.56 and $22.01. The second grid is the first grid again, unchanged, on bars of 5, 10, 15, 30 and 60 minutes. The signal is stated in bars and the stop and the target in multiples of ATR, so on a longer bar period the same code reads a slower series and its brackets widen with the ATR of those bars. That a longer bar catches a move large enough to pay for its costs is what the grid tests, not something shown: this build has no longer-bar run in its final comparison, and a trade's cost is not a constant either, since the model's charge depends on the minute of each fill and on how the trade ends. Not everything in the class moves with the bar period. The floor under the stop is a number of points (1 on NQ and 0.2 on ES in the grid) and both brackets have a floor of one tick; the entry hours and the session's close are clock times; the cap on attempts counts per calendar date; the loss limit is in dollars (both grids hold it out of reach). The grid was laid out on 2026-11-29 at 06:56 Central, after 210A's first final comparison and after a rough replay of the rule off the test machine on bar periods of 1 to 60 minutes; 210A's section quotes the note with the replay's figures, followed by the corrections to it. The replay is a look at the data, so its fourteen runs on bar periods other than one minute count as earlier trials in the second grid's deflated Sharpe ratio, with the first grid's 324 sets (it also ran one minute on each instrument, as a check against the test machine). `s2` is the choice of the selection rule on the second grid. `s2c` is the choice among its sets whose entry window is the reference set-up's, 09:35 to 15:55 Central, when `s2` is not one of them; the window is tested on the time the signal bar closes, and the order fills on the next bar. The second grid has 1,620 sets per instrument. A version on these bars runs the same code on a slower series and is not the author's one-minute strategy; 210A's section states the bar period of each candidate and of the delivered version.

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

**Costs.** Charged per fill from one-minute bars of the same contract: half the bid-ask spread for every market and stop fill (wider outside the cash session), exchange and broker fees per contract, a small extra for stops (they fill after the price has gone through), and fees only for targets, which are resting limit orders: a target counts as filled only as far as the minute's traded volume at and beyond its price supports (an estimate from the one-minute bar; a mere touch counts for half), and whatever is not filled leaves at market, starting at the next minute's open that the model can price and continuing over later opens when the size needs it. A target reached in the same minute as its own entry is given no passive fill at all (a one-minute bar cannot show what traded after the entry). One contract pays no market impact in the main scenario; larger sizes pay the impact their size adds. Each results table also shows three other scenarios. *Stop-stress* is the main scenario with the stop allowance tripled (0.15 of the minute's volatility instead of 0.05). *Conservative-stress* uses the model's conservative parameter set: wider spreads and higher fees, stricter target fills, a stop allowance of 0.35 and lower volume forecasts. The *full-impact sensitivity* is the base parameter file as it stands, in which even a single contract pays the square-root impact; its stop allowance (0.15, and 0.5 in fast minutes) and its fast-minute multipliers for spread, impact and limits differ from the main scenario too, so its distance from the main result is not the effect of one-lot impact alone. None of the four is calibrated to real fills. The model and every parameter are in `evidence/capacity/` (`CAPACITY_MODEL.md`, `capacity_params.json`, `SOURCES.md`); some scenario overrides are in `tools/lib/capacity.py` (`SCENARIOS`). It is a model built from public market-structure sources and the minute bars.

**Trades the model cannot price.** The model forecasts a minute's volume from at least 20 earlier sessions that have a bar for that minute. Daily volume needs at least 20 prior volume observations. Daily volatility needs at least 20 prior changes in the closing price, which requires 21 closes. The model prices a micro contract's order against the volume of the micro and its mini together. A trade whose entry minute lacks one of these cannot be priced and is left out of every priced figure (profit, cost, Sharpe ratio, drawdown, size): between 2 and 126 trades per run among the 72 reference and delivered runs that have such trades (100.0% of a run's trades at most). Of the 2,057 trades left out in the 72 reference and delivered runs, 2,031 are in the first 60 days of the instrument's stored history (1,999 at a minute for which the model does not yet have 20 earlier sessions with a bar; 32 on a day for which the model does not yet have both its daily volatility figure and its daily volume figure). The other 26 are later: 26 micro-contract trades at a minute for which the stored one-minute history of the mini contract has no bar (the latest by instrument: MES 2026-06-25, MNQ 2026-07-03). The trade count of a priced table is therefore a little below the Analyzer's; the two tables that describe the Analyzer's trades as they are (how trades end, where entries fall) count all of them. For the reference and delivered runs, `evidence/capacity/unpriced_trades.csv` lists every omitted trade with the first reason that applies in the ledger's order of checks.

**What the numbers are.** Back-tests on historical bars, not live results. A walk-forward figure is the closest thing here to an out-of-sample estimate, and it is still a back-test made after the grid was chosen. One grid per strategy is one look: the choices were not refined in further stages as the NinjaBot choices were. Among the strategies decided so far, the exceptions are the second grids of 115, 159 and 210A, each laid out after its strategy's first results had been seen. 210B's second grid was laid out before its own first grid ran, with 210A's first results in view.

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
| 112 | no row under this name | | | | | | |

The number of trades is within a quarter of the site's for 115, 134, 210A and 210B. Agreement in number is not agreement in result: 115 ends the window on the other side of zero from the site's row. For 2 Enhanced, 159, 5 Enhanced and 130 the reference set-up trades much less or much more often than the site's row, or not at all. A difference can come from settings the site does not publish, from another bar series, or from the difference between a simulation in real time and a back-test on bars; the comparison cannot say which. What follows from it is narrow: the site's record of a strategy is not a record of the reference set-up of this folder, and less still of the settings delivered here. The ranking only fixes the order of the sections.

- **159.** Its reference set-up makes its last trade on 2022-04-19 ("The second grid of 159"), so it has no trade in the window; the site's row has 13 closed trades there, so it runs other settings.
- **5 Enhanced.** The site's page gives a median trade of −$200 and an average loss of $205. On NQ that is the size of the class's default stop of 40 ticks ($200), which the reference set-up switches off as the author's June post did for its back-tests ("All strategies come with take profit and stop loss as TRUE in default. I set these to FALSE for all backtests shown above."). The reference set-up's average loss in the window is $1,681. In the first grid, the set nearest to a deployment with that stop on and entries through most of the day (33-minute bars, entry hours 12:30 to 10:00 Central, the stop on at 40 ticks, target, trailing stop and daily cap off) makes 133 trades on 61 days in the window and $15,795 before costs, against the site's 123 trades and $8,590. Over the whole history that set makes $37,090 before costs on 3,088 trades and −$75,447 after the grid study's approximate costs. Before costs it loses in 2023, 2024 and 2025, and 2026 is its best year ($54,760).
- **130.** The author's table of July 2026 lists 130 on 1,000-tick bars; the classes here run it on 5-minute bars, the minute series its replica was audited on (2025-11-01 to 2026-11-13).

**How trades end, with the reference set-up and with the delivered settings.** The form of the entry rule is the same in both. What the settings change is which signals become entries, the trading window and how a trade ends. The table gives each run's trades as the Analyzer lists them (all of them, also the few the cost model cannot price), their shares by the name of the order that closed them, and the median time in a trade. The names are the strategy's own signal names and NinjaTrader's ("Exit on session close" is the platform closing the position at the end of the trading session). A strategy whose delivered settings are the reference set-up has one row per instrument.

Each section also has a table of holding times: the median time in a trade, the time within which nine trades in ten end, the number of trades held more than ten hours with the profit they bring, and the calendar year with the most profit. Its profit figures are the Analyzer's, before the cost model's costs, so they are larger than the net figures of the results tables. Where a section has an "Alternative", its rows carry that label in every table of the section; the summary and the capacity tables of this document use the delivered settings only.

| Strategy | Instr. | Settings | Trades (Analyzer) | Trades by the name of the order that closed them | Median minutes in a trade |
|---|---|---|---:|---|---:|
| 115 | NQ | reference | 2,259 | "Exit on session close" 87%, "Close position" 13% | 138 |
| 115 | NQ | **delivered** | 3,968 | "Exit on session close" 51%, "Close position" 49% | 179 |
| 115 | ES | reference | 2,308 | "Exit on session close" 85%, "Close position" 15% | 138 |
| 115 | ES | **delivered** | 4,133 | "Close position" 51%, "Exit on session close" 49% | 179 |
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
| 112 | NQ | reference | 7,720 | "Stop loss" 87%, "Profit target" 9%, "Exit on session close" 4% | 11 |
| 112 | NQ | **delivered** | 1,872 | "Stop loss" 83%, "Profit target" 13%, "Exit on session close" 4% | 16 |
| 112 | ES | reference | 2,575 | "Stop loss" 68%, "Exit on session close" 28%, "Profit target" 4% | 102 |
| 112 | ES | **delivered** | 2,037 | "Stop loss" 82%, "Profit target" 14%, "Exit on session close" 4% | 13 |

### Strategy 115: `Strategy115Optimized`

**Delivered: optimized settings (candidate `s1`).** On the final comparison it scores 1.43 against −0.12 for the reference set-up: on NQ 1.48 over the whole history and 2.08 for 2024-26 (reference set-up: 0.19 and 0.31), on ES 0.72 and 1.43 (−0.32 and −0.67). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$1,757 together and 2024 to 2026 net $7,030. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.84 on NQ and −0.01 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.36 and 0.73 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **A candidate that earns more at the size the cost model accepts is shown as a capacity alternative:** `s2c` closes the day's last position at the close of the cash market, about 15:00 Central, and not at the end of the futures session. It scores 1.28 on the final comparison (delivered: 1.43). At its strict size, the smaller of its participation-limit size and its most profitable size searched, it nets $923 a day on NQ with 4 contracts and $593 a day on ES with 16 contracts; the delivered settings net nothing on NQ (strict size zero) and $207 a day on ES with 3 contracts. Its settings and results are under "Capacity alternative" below.

*What it trades on (the entry rule as the reference set-up has it; every candidate keeps its form, and the tables below list the numbers that change):* A rise in PFE(Close, 14, 10) selects a long entry or reversal. A flat or falling PFE selects a short entry or reversal.

*Check against the replica:* at the reference set-up the class's trade list is identical to the replica's (2,259 trades; NQ, 73-minute bars, 01/02/2019 to 11/13/2026; runs `par2_Strategy115Indep_NQ` and `par2_Strategy115Optimized_NQ`).

*Size:* The class setting `Quantity` (default 1) is the number of contracts of every entry.

**What changed against the reference set-up** (hours on the US Central clock; every setting not listed is the reference set-up's):

| Setting | Reference set-up | Delivered |
|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 73 | 60 |
| `StartTime` | 123000 | 83000 |
| `PfePeriod` | 14 | 20 |

**Back-test, one contract, fills on one-minute bars, costs charged per fill** (2019-01-02 to 2026-11-13; MNQ from 2019-05-06, MES from 2021-12-01):

| Version | Instr. | Trades priced | Gross ticks/trade | Cost ticks/trade | Net ticks/trade | Net $/day | Daily sd of net $ | Sharpe | Sharpe since 2024 | $/day since 2024 | Max drawdown | Sharpe, stop-stress / conservative-stress costs | Sharpe, full-impact sensitivity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,236 | 6.5 | 4.7 | 1.7 | $10 | $1,652 | 0.09 | 0.23 | $29 | $58,715 | 0.09 / −0.01 | −0.13 |
| Reference set-up | MNQ | 2,142 | 5.2 | 7.0 | −1.8 | −$1 | $169 | −0.09 | 0.10 | $1 | $8,080 | −0.09 / −0.31 | −0.31 |
| Reference set-up | ES | 2,285 | 0.4 | 2.0 | −1.5 | −$21 | $953 | −0.36 | −0.68 | −$42 | $72,503 | −0.36 / −0.59 | −0.49 |
| Reference set-up | MES | 1,408 | −0.5 | 3.1 | −3.6 | −$5 | $102 | −0.77 | −0.91 | −$6 | $8,909 | −0.77 / −1.20 | −0.96 |
| **Delivered** | NQ | 3,925 | 34.7 | 4.4 | 30.3 | $293 | $3,159 | 1.47 | 1.87 | $472 | $53,920 | 1.47 / 1.38 | 1.24 |
| **Delivered** | MNQ | 3,746 | 36.0 | 6.7 | 29.3 | $28 | $323 | 1.39 | 1.75 | $44 | $5,801 | 1.39 / 1.19 | 1.17 |
| **Delivered** | ES | 4,083 | 5.1 | 1.9 | 3.2 | $80 | $1,793 | 0.71 | 1.02 | $133 | $39,852 | 0.71 / 0.48 | 0.57 |
| **Delivered** | MES | 2,552 | 4.7 | 3.0 | 1.7 | $4 | $204 | 0.32 | 0.71 | $9 | $4,111 | 0.32 / −0.06 | 0.13 |
| Capacity alternative (`s2c`) | NQ | 3,630 | 34.3 | 4.2 | 30.2 | $269 | $3,049 | 1.40 | 1.63 | $394 | $54,405 | 1.40 / 1.32 | 1.19 |
| Capacity alternative (`s2c`) | MNQ | 3,468 | 35.6 | 6.5 | 29.1 | $26 | $312 | 1.32 | 1.52 | $37 | $5,475 | 1.32 / 1.14 | 1.12 |
| Capacity alternative (`s2c`) | ES | 3,777 | 5.2 | 1.9 | 3.3 | $76 | $1,730 | 0.70 | 0.99 | $122 | $38,174 | 0.70 / 0.49 | 0.57 |
| Capacity alternative (`s2c`) | MES | 2,364 | 4.6 | 3.0 | 1.7 | $4 | $196 | 0.31 | 0.65 | $8 | $3,927 | 0.31 / −0.05 | 0.14 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | $1,555 (0.2) | −$14,610 (−0.6) | $14,815 (0.7) | −$3,070 (−0.1) | −$520 (−0.0) | $21,990 (0.8) | −$11,280 (−0.4) | $10,540 (0.3) |
| Reference set-up | MNQ | $27 (0.1) | −$1,636 (−0.7) | $1,208 (0.6) | −$1,983 (−0.5) | −$468 (−0.3) | $1,668 (0.6) | −$1,513 (−0.5) | $789 (0.3) |
| Reference set-up | ES | −$2,846 (−0.5) | −$706 (−0.0) | $1,341 (0.1) | −$9,532 (−0.4) | −$690 (−0.1) | −$11,213 (−0.7) | −$17,258 (−1.0) | −$2,645 (−0.2) |
| Reference set-up | MES |  |  | −$124 (−4.9) | −$1,541 (−0.7) | −$476 (−0.4) | −$1,505 (−1.0) | −$2,074 (−1.2) | −$578 (−0.4) |
| **Delivered** | NQ | $11,750 (0.8) | $128,400 (3.0) | $28,605 (0.8) | $44,480 (0.7) | $31,560 (0.8) | $139,570 (2.7) | $132,420 (2.0) | $78,570 (1.2) |
| **Delivered** | MNQ | $785 (0.7) | $13,114 (3.1) | $2,322 (0.6) | $3,848 (0.6) | $1,989 (0.5) | $13,092 (2.6) | $12,567 (1.9) | $7,230 (1.1) |
| **Delivered** | ES | −$937 (−0.1) | $52,726 (1.7) | $25,189 (1.2) | $2,048 (0.1) | −$15,518 (−0.7) | $48,639 (2.0) | $31,382 (0.8) | $19,008 (0.6) |
| **Delivered** | MES |  |  | −$146 (−4.4) | −$494 (−0.1) | −$1,117 (−0.5) | $4,057 (1.7) | $1,593 (0.4) | $1,380 (0.4) |
| Capacity alternative (`s2c`) | NQ | $3,635 (0.3) | $124,660 (3.0) | $39,910 (1.1) | $59,605 (1.0) | $26,935 (0.7) | $108,435 (2.2) | $100,180 (1.6) | $84,415 (1.3) |
| Capacity alternative (`s2c`) | MNQ | $169 (0.2) | $12,722 (3.0) | $3,454 (1.0) | $5,289 (0.9) | $1,523 (0.4) | $10,035 (2.1) | $9,342 (1.5) | $7,860 (1.2) |
| Capacity alternative (`s2c`) | ES | −$6,367 (−0.6) | $49,654 (1.7) | $29,399 (1.5) | $6,953 (0.2) | −$14,425 (−0.6) | $38,706 (1.7) | $34,337 (0.9) | $17,398 (0.6) |
| Capacity alternative (`s2c`) | MES |  |  | −$144 (−4.5) | −$95 (−0.0) | −$991 (−0.4) | $3,095 (1.4) | $1,812 (0.5) | $1,200 (0.4) |

**How long trades are held, and where the profit falls** (from the Analyzer's trade lists of the one-minute-fill runs; profit before the cost model's costs; the year is the year a trade ended):

| Version | Instr. | Trades | Median minutes in a trade | At least nine trades in ten end within (minutes) | Trades held over 10 hours | Profit of those trades / of all trades | Year with the most profit: its profit / of all years |
|---|---|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | 2,259 | 138 | 138 | 0 | $0 / $70,630 | 2024: $28,620 / $70,630 |
| Reference set-up | ES | 2,308 | 138 | 138 | 0 | $0 / $10,512 | 2021: $8,788 / $10,512 |
| **Delivered** | NQ | 3,968 | 179 | 419 | 0 | $0 / $684,425 | 2024: $150,250 / $684,425 |
| **Delivered** | ES | 4,133 | 179 | 419 | 0 | $0 / $258,375 | 2020: $65,412 / $258,375 |
| Capacity alternative (`s2c`) | NQ | 3,670 | 180 | 360 | 0 | $0 / $624,480 | 2020: $134,435 / $624,480 |
| Capacity alternative (`s2c`) | ES | 3,822 | 180 | 360 | 0 | $0 / $242,338 | 2020: $61,200 / $242,338 |

**How the settings were chosen** (study `ATS_115_s1`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; one grid, run on NQ and on ES on bars of 45, 60, 73, 90 and 120 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

- Grid: 5,940 settings combinations per instrument (5,940 with at least 20 trades per 252 sessions on average on both).
- **NQ** (optimizer run, Standard fills, model costs). 2,618 of 5,940 combinations (44.07%) ended with a net profit. The median Sharpe was −0.06. For the study's choice, Sharpe was 1.46 (1.85 since 2024), with $290/day, 3,968 trades and 29.8 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 1.12 (range-normalized 1.13, 90% bootstrap interval 0.48 to 1.79), $231/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.88 (range-normalized 0.84, 90% bootstrap interval 0.20 to 1.53), $186/day over 1,518 days.
  - The deflated Sharpe ratio is 0.11. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,940 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- **ES** (optimizer run, Standard fills, model costs). 569 of 5,940 combinations (9.58%) ended with a net profit. The median Sharpe was −0.51. For the study's choice, Sharpe was 0.68 (1.00 since 2024), with $77/day, 4,133 trades and 3.0 ticks net per trade.
  - Walk-forward (chosen each year, within this grid, from this instrument's earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed 0.39 (range-normalized 0.40, 90% bootstrap interval −0.28 to 1.01), $54/day over 1,518 days.
  - Walk-forward (chosen each year, within this grid, from both instruments' earlier years; each combination's cost inputs come from its whole run): Sharpe in the years that followed −0.03 (range-normalized −0.01, 90% bootstrap interval −0.64 to 0.64), −$3/day over 1,518 days.
  - The deflated Sharpe ratio is 0.00. This is the model-based probability that the true Sharpe exceeds the expected maximum Sharpe of 5,940 unskilled trials. The model treats the settings from this grid as independent trials and estimates the spread of Sharpe ratios from the current grid.
- The overfitting check applied the same selection rule inside 252 half/half splits of the history. The probability of backtest overfitting was 0.06. The median out-of-sample percentile of the settings chosen in sample was 97% across those splits.

*Repeated results.* The 11,880 sets of this grid, counted over both instruments and every bar period, returned 10,134 different results: a set whose every figure equals another set's on the same instrument and bar period is a repeat of it. That happens when what differs between two sets never comes into play: a size while the switch for it is off, a limit that is never reached, two entry windows that hold the same bar closes. The counts of sets and of trials in this section include the repeats, and so do the shares of sets and the neighbourhood averages; a repeat among a set's neighbours makes that set look steadier than a neighbour that differs would.

**What the second grid found** (study `ATS_115_s2`, on the optimizer's grid: Standard fills and approximate costs, not the one-minute fills of the table above; the second grid, run on NQ and on ES on bars of 60, 90 and 120 minutes, the bar period counted as one more setting; the study's choice is the eligible set with the highest neighbourhood average):

The second grid's choice is the delivered set again. The figures below are that grid's own.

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

- Where candidate `s1`'s settings sit in the two grids: In the first grid `PfePeriod` 20 was the largest value tested. The second grid tested 14, 20, 26, 32 and 40 and its choice has 20 again. No setting of it is on the same edge of both grids.
- Candidate `s1` (delivered) scored 1.43. It is the study's choice over the whole grid. The second grid's choice is this same set, so candidate `s2` is this candidate and has no run of its own (the note written before the second grid's runs is quoted above).
- Candidate `s1b` scored 1.29. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s2c` (the capacity alternative) scored 1.28. It is the choice of the second grid's sets that close the day's last position at the close of the cash market, about 15:00 Central (the note written before its runs is quoted above).
- Candidate `s1c` scored 1.41. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the first grid against the reference set-up on the same days (here the set of the grid that has its values of the settings the grid varies, in the optimizer runs) (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 1.13 (the study's final choice on the same days 1.36, the reference set-up 0.19); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.84 (the study's final choice on the same days 1.36, the reference set-up 0.19); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.40 (the study's final choice on the same days 0.73, the reference set-up −0.34); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.01 (the study's final choice on the same days 0.73, the reference set-up −0.34). Of these 4 comparisons, the settings chosen a year at a time (from the trades of earlier years; the cost inputs of each combination come from its whole run) scored above the reference set-up in 4.
- Walk-forward inside the second grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 1.18 (the study's final choice on the same days 1.36); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.48 (the study's final choice on the same days 1.36); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): 0.04 (the study's final choice on the same days 0.73); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.07 (the study's final choice on the same days 0.73). The reference set-up is not a set of this grid, so it has no figure here.

**Capacity alternative (not the class's default): candidate `s2c`.** It is not the default because the delivered settings have the higher final score. It is shown because it earns more at its strict size in the cost model, the smaller of its participation-limit size and its most profitable size searched ("Capacity alternatives"; table "Size" below). Its rows in the tables above are labeled "Capacity alternative". To run it, start from the class's defaults, which are the delivered version's values for NQ and MNQ, set the values below in the strategy's dialog and use the bar period shown. The table lists every setting in which this candidate differs from those defaults on either instrument family, so it also lists settings that go back to the reference set-up's value:

| Setting | Class default | Capacity alternative |
|---|---|---|
| Bar period (minutes; chosen on the chart or in the Analyzer, not a class setting) | 60 (delivered, NQ and MNQ) | 60 |
| `EndTime` | 160000 | 150000 |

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
| s1 (delivered) | 1.43 | 1.48 / 2.08 | 0.72 / 1.43 |
| s1c | 1.41 | 0.91 / 1.85 | 0.86 / 2.02 |
| s1b | 1.29 | 0.88 / 1.73 | 0.72 / 1.84 |
| s2c (capacity alternative) | 1.28 | 1.33 / 1.74 | 0.68 / 1.39 |
| reference | −0.12 | 0.19 / 0.31 | −0.32 / −0.67 |

Each candidate's settings where they differ from the reference set-up's (73-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s1`: bar period 60 minutes; `StartTime` 83000; `PfePeriod` 20.
- `s1c`: bar period 60 minutes; `StartTime` 83000; `EndTime` 120000; `PfePeriod` 20.
- `s1b`: bar period 60 minutes; `StartTime` 83000; `EndTime` 120000; `PfePeriod` 20; `PfeSmooth` 14.
- `s2c`: bar period 60 minutes; `StartTime` 83000; `EndTime` 150000; `PfePeriod` 20.
- `s2` has no run of its own: its study chose the set that `s1` is.

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **ES and MES: candidate `s1c`** scores 1.32 against 0.93 for the delivered settings: ES $61 a day, Sharpe 0.81 (delivered $80, 0.71); MES $5 a day, Sharpe 0.59 (delivered $4, 0.32). To run it there: 60-minute bars, and set `EndTime` = 120000 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $293 | 1.47 | 15.2 | $2,967 | 26 | 0.57 | $16,668,863 | 2 | 10 | 0 |
| Delivered | NQ | half impact | $293 | 1.47 | 15.2 | $9,712 | 93 | 0.52 | $59,673,375 | 5 | 29 | 0 |
| Delivered | MNQ | main | $28 | 1.39 | 14.7 | $298 | 28 | 0.52 | $1,832,446 | 2 | 10 | 0 |
| Delivered | MNQ | half impact | $28 | 1.39 | 14.7 | $980 | 97 | 0.49 | $6,350,944 | 5 | 30 | 0 |
| Delivered | ES | main | $80 | 0.71 | 1.6 | $565 | 18 | 0.28 | $6,502,349 | 2 | 7 | 3 |
| Delivered | ES | half impact | $80 | 0.71 | 1.6 | $1,766 | 61 | 0.25 | $22,043,804 | 4 | 20 | 3 |
| Delivered | MES | main | $4 | 0.32 | 0.8 | $7 | 3 | 0.19 | $122,534 | 1 | 2 | 1 |
| Delivered | MES | half impact | $4 | 0.32 | 0.8 | $16 | 9 | 0.14 | $367,896 | 1 | 4 | 1 |
| Capacity alternative (`s2c`) | NQ | main | $269 | 1.40 | 15.1 | $2,913 | 28 | 0.53 | $17,324,347 | 2 | 10 | 4 |
| Capacity alternative (`s2c`) | NQ | half impact | $269 | 1.40 | 15.1 | $9,603 | 100 | 0.49 | $61,918,631 | 5 | 31 | 4 |
| Capacity alternative (`s2c`) | MNQ | main | $26 | 1.32 | 14.5 | $287 | 29 | 0.50 | $1,830,195 | 2 | 11 | 2 |
| Capacity alternative (`s2c`) | MNQ | half impact | $26 | 1.32 | 14.5 | $950 | 103 | 0.46 | $6,504,085 | 5 | 32 | 2 |
| Capacity alternative (`s2c`) | ES | main | $76 | 0.70 | 1.6 | $618 | 21 | 0.27 | $7,319,996 | 2 | 8 | 16 |
| Capacity alternative (`s2c`) | ES | half impact | $76 | 0.70 | 1.6 | $1,967 | 71 | 0.25 | $24,755,246 | 4 | 23 | 16 |
| Capacity alternative (`s2c`) | MES | main | $4 | 0.31 | 0.8 | $7 | 4 | 0.14 | $157,313 | 1 | 2 | 9 |
| Capacity alternative (`s2c`) | MES | half impact | $4 | 0.31 | 0.8 | $16 | 10 | 0.13 | $393,366 | 1 | 5 | 9 |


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
- Candidate `s1c` (delivered) scored 0.74. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES ("Capacity alternatives").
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

**Delivered: optimized settings (candidate `s1b`).** On the final comparison it scores 0.76 against −0.03 for the reference set-up: on NQ 1.13 over the whole history and 1.24 for 2024-26 (reference set-up: −0.23 and −0.05), on ES 0.02 and 0.66 (−0.31 and 0.49). **On MES this candidate earned its result in the later years:** 2021 to 2023 net −$126 together and 2024 to 2026 net $277. In the walk-forward check of its study, the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored 0.05 on NQ and −0.38 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.29 and 0.36 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure).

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
| Reference set-up | NQ | 2,131 | −3.2 | 6.1 | −9.3 | −$49 | $2,978 | −0.26 | −0.05 | −$11 | $147,780 | −0.26 / −0.32 | −0.40 |
| Reference set-up | MNQ | 2,007 | 3.1 | 8.2 | −5.1 | −$3 | $300 | −0.14 | 0.31 | $7 | $13,722 | −0.14 / −0.27 | −0.26 |
| Reference set-up | ES | 2,104 | −1.0 | 2.2 | −3.2 | −$41 | $1,697 | −0.39 | 0.27 | $32 | $119,103 | −0.39 / −0.52 | −0.47 |
| Reference set-up | MES | 1,268 | −0.4 | 3.5 | −3.9 | −$5 | $188 | −0.41 | 0.08 | $1 | $8,659 | −0.41 / −0.63 | −0.51 |
| **Delivered** | NQ | 561 | 19.7 | 1.8 | 17.9 | $25 | $324 | 1.21 | 1.22 | $27 | $8,272 | 1.17 / 0.98 | 0.95 |
| **Delivered** | MNQ | 536 | 18.7 | 4.4 | 14.4 | $2 | $33 | 0.95 | 0.55 | $1 | $840 | 0.90 / 0.58 | 0.70 |
| **Delivered** | ES | 547 | 2.1 | 1.3 | 0.8 | $3 | $172 | 0.25 | 0.94 | $10 | $6,160 | 0.21 / −0.08 | 0.07 |
| **Delivered** | MES | 331 | 2.4 | 2.0 | 0.4 | $0.1 | $17 | 0.11 | 0.34 | $0.4 | $741 | 0.06 / −0.47 | −0.11 |

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$8,685 (−0.6) | −$36,280 (−0.9) | −$43,125 (−1.3) | −$22,725 (−0.4) | $19,475 (0.5) | $37,370 (0.8) | $14,045 (0.2) | −$59,520 (−1.0) |
| Reference set-up | MNQ | −$1,241 (−1.1) | −$3,942 (−1.0) | −$2,289 (−0.7) | −$3,449 (−0.6) | $555 (0.1) | $5,953 (1.2) | $2,848 (0.5) | −$3,545 (−0.6) |
| Reference set-up | ES | −$15,878 (−1.3) | −$11,051 (−0.4) | $8,279 (0.5) | −$47,639 (−1.3) | −$41,288 (−1.9) | $30,788 (1.3) | −$7,742 (−0.2) | $573 (0.0) |
| Reference set-up | MES |  |  | $105 (3.4) | −$2,700 (−0.7) | −$4,226 (−2.0) | $2,716 (1.1) | −$1,604 (−0.5) | −$427 (−0.1) |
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
- Candidate `s1c` scored −0.67. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES ("Capacity alternatives").
- Walk-forward inside the grid (range-normalized Sharpe ratio; optimizer runs with Standard fills and approximate costs): NQ, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.25 (the study's final choice on the same days 1.29); NQ, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): 0.05 (the study's final choice on the same days 1.29); ES, chosen from the instrument's own earlier years (2021 to 2026, 1,518 sessions): −0.04 (the study's final choice on the same days 0.36); ES, chosen from both instruments' earlier years (2021 to 2026, 1,518 sessions): −0.38 (the study's final choice on the same days 0.36). The reference set-up is not a set of this grid, so it has no figure here.

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s1b (delivered) | 0.76 | 1.13 / 1.24 | 0.02 / 0.66 |
| s1 | 0.69 | 1.07 / 1.27 | −0.01 / 0.42 |
| reference | −0.03 | −0.23 / −0.05 | −0.31 / 0.49 |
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

**Delivered: optimized settings (candidate `s2c`).** On the final comparison it scores 0.40 against −0.37 for the reference set-up: on NQ 0.34 over the whole history and 1.81 for 2024-26 (reference set-up: −0.54 and 0.00), on ES −0.58 and 0.01 (−0.95 and 0.00). **It does not pay on every instrument.** With one contract, after costs and over the whole run, it nets −$29,962 on ES and −$4,199 on MES, against $107,058 on NQ and $10,143 on MNQ. **On NQ this candidate earned its result in the later years:** 2019 to 2022 net −$49,059 together and 2023 to 2026 net $156,117. **The reference set-up stops trading in the back-test; the delivered version does not:** the reference set-up enters its last trade on NQ on 2022-04-19 and on ES on 2020-01-02; the delivered version enters its last trade on NQ on 2026-11-13 and on ES on 2026-11-13 (the runs end on 2026-11-13). In the final comparison the days after the last trade stay in the whole-history figure as days with a result of zero, and a 2024-26 window without any trade counts as a Sharpe ratio of zero at its full weight (the rule gives zero to a window whose daily results do not vary; that these windows hold no trade is read from the trade lists). "Why it stops trading in the back-test" below gives my reading of the cause in the code and the runs that test it. In the walk-forward check of its study (the cash-close sets of the second grid), the selection rule chose settings a year at a time from the trades of both instruments' earlier years (the cost inputs of each combination come from its whole run), and those settings scored −0.83 on NQ and 0.11 on ES in the years that followed. The study's final choice, made with the whole history in view, scored 1.16 and −0.60 on the same days (range-normalized Sharpe ratios of the optimizer's runs; the notes below give every walk-forward figure). **The evidence for this choice is weak:** its study's probability of backtest overfitting is 0.79. In 79% of the half/half splits of the history, the settings the selection rule chose on one half ranked in the lower half of the grid on the other half. **Started on other days, its result keeps its sign.** The class gives its contract to one of two playbooks by a weight worked out from its own closed trades, so a run's trades depend on the trades before them. Run from 5 first days in 2019 and early 2020, the delivered settings net between $67 and $82 a day on NQ and between −$19 and −$0.2 a day on ES after costs over the window all those runs share, 2020-01-02 to the end: a gain on NQ and a loss on ES from every first day. The tables of this section are the runs started on 2019-01-02, one of those draws ("How much a result depends on the day the run starts" below). **A candidate that scores higher is not the default, because it holds trades longer than ten hours and the reference set-up does not, which is the test of the holding rule:** `s2` scores 0.56, and 11% of its NQ trades and 10% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 13 hours). Its settings and results are under "Alternative" below.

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
| reference set-up | none | 250 | 2022-04-19 | $5,490 | −$3,307 | 101 | 2020-01-02 | −$1,338 | −$4,173 |
| reference set-up | `TrendThreshold` 1 | 772 | 2026-11-09 | −$8,450 | −$35,549 | 744 | 2026-11-04 | −$10,700 | −$32,815 |
| reference set-up | `EmptyProfitFactor` 0.0001 | 337 | 2026-10-01 | $12,370 | $343 |  |  |  |  |
| reference set-up | started 2024-01-02 | 24 | 2024-02-27 | −$1,625 | −$2,468 | 267 | 2026-11-04 | −$288 | −$8,288 |
| reference set-up | started 2026-07-31 | 11 | 2026-10-01 | $3,460 | $3,075 | 5 | 2026-09-22 | −$200 | −$350 |
| `s1` | none | 524 | 2021-06-04 | −$12,960 | −$21,768 | 498 | 2023-01-18 | $27,575 | $17,406 |
| `s1` | `TrendThreshold` 1 | 1,911 | 2026-11-13 | −$72,395 | −$103,846 | 1,652 | 2026-11-13 | $1,125 | −$34,116 |
| `s1b` | none | 401 | 2021-04-27 | $31,340 | $22,734 | 955 | 2024-12-18 | $15,312 | −$4,725 |
| `s1b` | `TrendThreshold` 0.8 | 986 | 2023-01-23 | −$11,215 | −$30,946 | 1,605 | 2026-11-13 | $6,375 | −$28,103 |
| `s1b` | `TrendThreshold` 1 | 1,876 | 2026-11-13 | −$990 | −$36,800 | 1,609 | 2026-11-13 | $13,200 | −$21,382 |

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
| `s2c` | NQ | 2019-01-02 (run of record) | 1,389 | $69 | 0.85 |  |  |
| `s2c` | NQ | 2019-04-01 | 1,386 | $77 | 0.94 | 1,220 | 1,049 |
| `s2c` | NQ | 2019-07-01 | 1,384 | $82 | 1.01 | 1,259 | 1,143 |
| `s2c` | NQ | 2019-10-01 | 1,388 | $82 | 1.01 | 1,262 | 1,152 |
| `s2c` | NQ | 2020-01-02 | 1,395 | $67 | 0.83 | 1,299 | 1,257 |
| `s2c` | ES | 2019-01-02 (run of record) | 1,251 | −$11 | −0.28 |  |  |
| `s2c` | ES | 2019-04-01 | 1,213 | −$0.4 | −0.01 | 940 | 748 |
| `s2c` | ES | 2019-07-01 | 1,213 | −$0.4 | −0.01 | 940 | 748 |
| `s2c` | ES | 2019-10-01 | 1,210 | −$0.2 | −0.01 | 948 | 762 |
| `s2c` | ES | 2020-01-02 | 1,233 | −$19 | −0.45 | 1,062 | 886 |
| `s2` | NQ | 2019-01-02 (run of record) | 203 | $15 | 0.29 |  |  |
| `s2` | NQ | 2019-04-01 | 201 | −$1.5 | −0.03 | 164 | 107 |
| `s2` | NQ | 2019-07-01 | 204 | −$5.1 | −0.09 | 169 | 109 |
| `s2` | NQ | 2019-10-01 | 194 | $11 | 0.21 | 176 | 140 |
| `s2` | NQ | 2020-01-02 | 196 | $9.8 | 0.19 | 176 | 140 |
| `s2` | ES | 2019-01-02 (run of record) | 156 | $8.5 | 0.32 |  |  |
| `s2` | ES | 2019-04-01 | 152 | −$7.8 | −0.25 | 137 | 116 |
| `s2` | ES | 2019-07-01 | 156 | $0.5 | 0.02 | 140 | 94 |
| `s2` | ES | 2019-10-01 | 153 | −$5.7 | −0.21 | 142 | 113 |
| `s2` | ES | 2020-01-02 | 159 | −$7.7 | −0.29 | 143 | 77 |

The range of the net result over the window, by candidate: `s2c`: $67 to $82 a day on NQ over 5 first days and −$19 to −$0.2 a day on ES over 5 first days; `s2`: −$5.1 to $15 a day on NQ over 5 first days and −$7.8 to $8.5 a day on ES over 5 first days. The settings, the prices and the costs are the same in every run of a line; only the first day differs. A figure of this class in a back-test is therefore one draw of a process that depends on where the run begins, and a strategy started on a chart begins with empty records on the day that chart loads. In this test the draws of `s2c` keep their sign (a gain on NQ and a loss on ES) and the draws of `s2` change sign on NQ and ES. The final comparison was made on the runs of record and was not changed by this test (the note fixed that before the runs).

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
| Reference set-up | NQ | 244 | 4.3 | 7.0 | −2.7 | −$2 | $104 | −0.25 | 0.00 | $0 | $7,118 | −0.25 / −0.46 | −0.81 |
| Reference set-up | MNQ | 180 | −12.5 | 9.0 | −21.5 | −$1 | $15 | −1.07 | 0.00 | $0 | $2,095 | −1.07 / −1.29 | −1.37 |
| Reference set-up | ES | 95 | −1.1 | 2.4 | −3.5 | −$2 | $30 | −1.08 | 0.00 | $0 | $4,255 | −1.08 / −1.29 | −1.18 |
| Reference set-up | MES | 0 of 2 | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| **Delivered** | NQ | 1,585 | 16.9 | 3.4 | 13.5 | $53 | $1,204 | 0.69 | 1.78 | $187 | $53,609 | 0.68 / 0.59 | 0.47 |
| **Delivered** | MNQ | 1,548 | 19.2 | 6.1 | 13.1 | $5 | $121 | 0.68 | 1.12 | $12 | $3,758 | 0.67 / 0.47 | 0.48 |
| **Delivered** | ES | 1,417 | 0.0 | 1.7 | −1.7 | −$15 | $616 | −0.38 | 0.22 | $11 | $61,802 | −0.39 / −0.61 | −0.53 |
| **Delivered** | MES | 888 | −1.0 | 2.8 | −3.8 | −$3 | $70 | −0.74 | −0.15 | −$1 | $6,031 | −0.75 / −1.13 | −0.94 |
| Alternative (`s2`) | NQ | 223 | 35.0 | 5.2 | 29.8 | $16 | $769 | 0.34 | 0.51 | $35 | $22,920 | 0.34 / 0.31 | 0.28 |
| Alternative (`s2`) | MNQ | 222 | −11.5 | 7.4 | −18.9 | −$1 | $91 | −0.19 | −0.09 | −$1 | $5,231 | −0.19 / −0.23 | −0.23 |
| Alternative (`s2`) | ES | 173 | 8.2 | 2.0 | 6.2 | $7 | $397 | 0.26 | 0.87 | $30 | $13,481 | 0.26 / 0.22 | 0.23 |
| Alternative (`s2`) | MES | 120 | −6.2 | 3.2 | −9.4 | −$1 | $55 | −0.32 | −0.44 | −$2 | $2,437 | −0.32 / −0.39 | −0.36 |

A row marked "0 of n" is a run whose n trades the cost model could not price, so the row has no figures; that is not a result of zero. Here: Reference set-up on MES (2 trades). The trades were filled at a minute for which the model does not yet have 20 earlier sessions with a bar; `evidence/capacity/unpriced_trades.csv` lists them.

Net profit by calendar year (Sharpe ratio in brackets):

| Version | Instr. | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Reference set-up | NQ | −$1,552 (−1.1) | $1,748 (0.9) | −$3,248 (−1.0) | −$255 (−0.1) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) |
| Reference set-up | MNQ | −$430 (−3.2) | −$1,625 (−2.6) | $118 (1.0) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) |
| Reference set-up | ES | −$4,163 (−3.1) | −$10 (−1.0) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) | $0 (n/a) |
| Reference set-up | MES |  |  | n/a | n/a | n/a | n/a | n/a | n/a |
| **Delivered** | NQ | −$15,466 (−2.7) | −$12,876 (−0.9) | −$9,866 (−0.8) | −$10,851 (−0.6) | $17,276 (1.3) | $50,163 (2.4) | $54,654 (1.8) | $34,024 (1.3) |
| **Delivered** | MNQ | −$964 (−2.6) | −$2,782 (−2.2) | $2,522 (2.1) | $2,107 (1.1) | $667 (0.5) | $4,279 (2.4) | $2,102 (0.7) | $2,211 (0.8) |
| **Delivered** | ES | −$9,876 (−2.3) | $6,763 (0.6) | −$5,510 (−0.9) | −$19,258 (−1.8) | −$10,302 (−1.8) | −$16,871 (−1.6) | $17,004 (1.1) | $8,089 (0.9) |
| **Delivered** | MES |  |  | −$114 (−3.8) | −$2,632 (−2.7) | −$870 (−1.5) | −$280 (−0.3) | −$1,000 (−0.6) | $697 (0.7) |
| Alternative (`s2`) | NQ | $6,385 (1.7) | −$2,820 (−0.6) | −$12,755 (−1.1) | $6,960 (0.7) | $9,610 (1.3) | $7,325 (0.7) | −$10,020 (−0.5) | $28,560 (1.7) |
| Alternative (`s2`) | MNQ | −$299 (−1.0) | −$195 (−0.3) | −$820 (−0.8) | $535 (0.5) | −$769 (−1.2) | −$1,245 (−1.0) | −$2,194 (−0.8) | $2,888 (1.7) |
| Alternative (`s2`) | ES | −$1,648 (−0.5) | −$5,054 (−0.8) | −$997 (−0.4) | −$2,128 (−0.4) | $944 (0.3) | $8,037 (1.4) | $15,396 (1.1) | −$1,162 (−0.3) |
| Alternative (`s2`) | MES |  |  | $0 (n/a) | $205 (0.4) | −$233 (−0.6) | $633 (1.1) | −$1,569 (−0.9) | −$445 (−0.9) |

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
- Candidate `s1` scored −0.01. It is the study's choice over the whole grid.
- Candidate `s1b` scored −0.09. It is the next entry in the study's list of best neighbourhood scores (neighbours of an entry already listed are skipped) that differs from `s1` in at least two settings.
- Candidate `s1h` scored −0.09. It is the choice of a second study of the same grid, kept to the sets that leave `FlattenAtWindowEnd` at the reference set-up's value and have a trading window of at most 10 hours.
- Candidate `s2` (the alternative) scored 0.56. It is the choice of a second grid: the first grid again with `TrendThreshold` at 1, at which the class never proposes its Bullish or Bearish regime, the way of stopping described above (the note written with that grid is quoted above, with corrections). It holds trades longer than ten hours where the reference set-up does not, which is the test of the holding rule: 11% of its NQ trades and 10% of its ES trades are held more than ten hours (reference set-up: none and none), none of them into the next calendar day (the longest lasts 13 hours), with `FlattenAtWindowEnd` off (reference set-up: on). So it cannot be the default ("The holding rule").
- Candidate `s2c` (delivered) scored 0.40. It is the choice of the second grid's sets that trade the cash hours, a window of 08:30 to 15:00 Central, with the window-end exit on and on a bar period that has a bar closing at 15:00 (5, 8, 15, 30, 60 or 120 minutes; not 240): a position still open at the bar that closes at 15:00 is sent a market exit there, which fills on the next one-minute bar (the note written with that grid is quoted above, with corrections).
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
- Run from 5 first days, it nets between −$5.1 and $15 a day on NQ and between −$7.8 and $8.5 a day on ES after costs over the window those runs share, 2020-01-02 to the end: the sign changes on NQ and ES, so its score on the runs of record is one draw and not a property of its settings ("How much a result depends on the day the run starts" above).

**The candidates taken to the final comparison** (each run on NQ and on ES with one-minute fills; score = the mean over NQ and ES of the range-normalized Sharpe ratio of the whole history and of 2024-2026, half each; "reference" is the reference set-up):

| Candidate | Score | NQ whole / 2024-26 | ES whole / 2024-26 |
|---|---:|---:|---:|
| s2 (alternative) | 0.56 | 0.49 / 0.47 | 0.19 / 1.09 |
| s2c (delivered) | 0.40 | 0.34 / 1.81 | −0.58 / 0.01 |
| s1 | −0.01 | −0.34 / 0.00 | 0.30 / 0.00 |
| s1b | −0.09 | 0.44 / 0.00 | −0.15 / −0.63 |
| s1h | −0.09 | 0.44 / 0.00 | −0.15 / −0.63 |
| reference | −0.37 | −0.54 / 0.00 | −0.95 / 0.00 |

Each candidate's settings where they differ from the reference set-up's (5-minute bars). To set one of them in the strategy's dialog, start from the reference set-up's values (the first column of "What changed against the reference set-up" above) and not from the class's defaults, which are the delivered version's; a setting not named in a line is at the reference set-up's value (a clock time is written as the class takes it: 83000 is 08:30:00 on the US Central clock; MNQ and MES take the values of NQ and ES):

- `s2`: bar period 120 minutes; `MACDFast` 17; `TrendThreshold` 1; `MixedRSIOffset` 14; `ShowOutputPanel` off; `EndTime` 150000; `FlattenAtWindowEnd` off; `ATRStopMultiplierTrend` 7; `VolatilityThreshold` 18 on NQ and 3.6 on ES.
- `s2c`: bar period 8 minutes; `MACDFast` 17; `TrendThreshold` 1; `ShowOutputPanel` off; `StartTime` 83000; `EndTime` 150000; `VolatilityThreshold` 18 on NQ and 3.6 on ES.
- `s1`: `MACDFast` 7; `ShowOutputPanel` off; `StartTime` 83000; `EndTime` 150000; `FlattenAtWindowEnd` off; `ATRStopMultiplierRange` 3; `ATRStopMultiplierTrend` 3; `VolatilityThreshold` 18 on NQ and 3.6 on ES.
- `s1b`: `MACDFast` 7; `MixedRSIOffset` 6; `ShowOutputPanel` off; `StartTime` 83000; `EndTime` 150000; `ATRStopMultiplierTrend` 7; `VolatilityThreshold` 18 on NQ and 3.6 on ES.
- `s1h`: the same settings as `s1b` (two studies chose one set, so these are two runs of one back-test).

**Better on one index.** The delivered settings are the choice over NQ and ES together. Judged on one index alone (the mean of the mini's and the micro's score, each the mean of the range-normalized Sharpe ratios of the whole history and of 2024-26), another candidate scores at least 0.10 more there. Same history as everything above, so it is no out-of-sample result; a test of such a rule on halves of the history showed no general gain (the author's classes: none; these replicas: a gain that comes from a few large cases), so it is shown and not delivered:

- **ES and MES: candidate `s1`** scores 0.15 against −0.29 for the delivered settings: ES $9 a day, Sharpe 0.41 (delivered −$15, −0.38). To run it there: 5-minute bars, and set `MACDFast` = 7, `TrendThreshold` = 0.6, `FlattenAtWindowEnd` = off, `ATRStopMultiplierRange` = 3, `ATRStopMultiplierTrend` = 3, `VolatilityThreshold` = 3.6 (the class's other defaults stay).

**Size** (model output, not a measurement). The model prices market and stop orders as sent at once. The part of a target that its limit order did not fill leaves at market and can be spread over later opens.

| Version | Instr. | Costs | Net $/day at 1 contract | Sharpe at 1 | Break-even extra slippage (ticks/side) | Most net $/day among the sizes searched | at N contracts | Sharpe at that N | Capital carried at that N | N keeping 90% of the one-contract Sharpe | N keeping 2/3 | N within the participation limit |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Delivered | NQ | main | $53 | 0.69 | 6.8 | $199 | 9 | 0.30 | $2,131,438 | 1 | 4 | 4 |
| Delivered | NQ | half impact | $53 | 0.69 | 6.8 | $549 | 27 | 0.27 | $6,387,789 | 2 | 11 | 4 |
| Delivered | MNQ | main | $5 | 0.68 | 6.6 | $23 | 11 | 0.28 | $264,796 | 1 | 5 | 2 |
| Delivered | MNQ | half impact | $5 | 0.68 | 6.6 | $66 | 32 | 0.27 | $768,610 | 3 | 13 | 2 |
| Delivered | ES | main | −$15 | −0.38 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 14 |
| Delivered | ES | half impact | −$15 | −0.38 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 14 |
| Delivered | MES | main | −$3 | −0.74 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 7 |
| Delivered | MES | half impact | −$3 | −0.74 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 7 |
| Alternative (`s2`) | NQ | main | $16 | 0.34 | 14.9 | $147 | 23 | 0.13 | $3,521,908 | 2 | 9 | 0 |
| Alternative (`s2`) | NQ | half impact | $16 | 0.34 | 14.9 | $473 | 80 | 0.12 | $12,248,332 | 5 | 26 | 0 |
| Alternative (`s2`) | MNQ | main | −$1 | −0.19 | −9.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Alternative (`s2`) | MNQ | half impact | −$1 | −0.19 | −9.5 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| Alternative (`s2`) | ES | main | $7 | 0.26 | 3.1 | $99 | 40 | 0.10 | $3,164,360 | 3 | 14 | 2 |
| Alternative (`s2`) | ES | half impact | $7 | 0.26 | 3.1 | $336 | 145 | 0.09 | $11,470,117 | 7 | 44 | 2 |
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
| Reference set-up | ES | 736 | 0.9 | 2.0 | −1.1 | −$5 | $829 | −0.09 | −0.33 | −$16 | $31,153 | −0.09 / −0.18 | −0.14 |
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
| Reference set-up | ES | −$7,893 (−1.9) | −$2,224 (−0.1) | −$7,847 (−0.7) | $20,651 (1.0) | −$433 (−0.0) | −$15,506 (−1.7) | −$4,450 (−0.3) | $7,751 (0.7) |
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
- Candidate `s1c` scored 0.18. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES ("Capacity alternatives").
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
- Candidate `s1c` scored −1.19. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES ("Capacity alternatives").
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
- Candidate `s1c` scored −0.26. It is the choice of the grid's cash-hours sets: the sets with at least 95% of their entries and of their market and stop exits in the clock hours 08:00 to 15:59 Central, on NQ and on ES ("Capacity alternatives").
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

- For a market or stop order, which is sent at once, the model takes the greater of two impact estimates on top of spread and fees. One uses the instrument's minute volatility and expected minute volume. The other uses the mini's daily volatility and the daily volume of the mini and its micro together, in mini equivalents. For an order of N contracts in the main scenario, the model multiplies that estimate by (√N − 1) to get the impact per contract. One contract therefore pays no impact.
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
| 115 | NQ | main | $293 | 1.47 | 15.2 | $2,967 | 26 | 0.57 | $16,668,863 | 2 | 10 | 0 |
| 115 | NQ | half impact | $293 | 1.47 | 15.2 | $9,712 | 93 | 0.52 | $59,673,375 | 5 | 29 | 0 |
| 115 | MNQ | main | $28 | 1.39 | 14.7 | $298 | 28 | 0.52 | $1,832,446 | 2 | 10 | 0 |
| 115 | MNQ | half impact | $28 | 1.39 | 14.7 | $980 | 97 | 0.49 | $6,350,944 | 5 | 30 | 0 |
| 115 | ES | main | $80 | 0.71 | 1.6 | $565 | 18 | 0.28 | $6,502,349 | 2 | 7 | 3 |
| 115 | ES | half impact | $80 | 0.71 | 1.6 | $1,766 | 61 | 0.25 | $22,043,804 | 4 | 20 | 3 |
| 115 | MES | main | $4 | 0.32 | 0.8 | $7 | 3 | 0.19 | $122,534 | 1 | 2 | 1 |
| 115 | MES | half impact | $4 | 0.32 | 0.8 | $16 | 9 | 0.14 | $367,896 | 1 | 4 | 1 |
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
| 159 | NQ | main | $53 | 0.69 | 6.8 | $199 | 9 | 0.30 | $2,131,438 | 1 | 4 | 4 |
| 159 | NQ | half impact | $53 | 0.69 | 6.8 | $549 | 27 | 0.27 | $6,387,789 | 2 | 11 | 4 |
| 159 | MNQ | main | $5 | 0.68 | 6.6 | $23 | 11 | 0.28 | $264,796 | 1 | 5 | 2 |
| 159 | MNQ | half impact | $5 | 0.68 | 6.6 | $66 | 32 | 0.27 | $768,610 | 3 | 13 | 2 |
| 159 | ES | main | −$15 | −0.38 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 14 |
| 159 | ES | half impact | −$15 | −0.38 | −0.8 | $0 | 0 | n/a | n/a | 0 | 0 | 14 |
| 159 | MES | main | −$3 | −0.74 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 7 |
| 159 | MES | half impact | −$3 | −0.74 | −1.9 | $0 | 0 | n/a | n/a | 0 | 0 | 7 |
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
| 112 | NQ | main | −$54 | −1.30 | −5.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | NQ | half impact | −$54 | −1.30 | −5.9 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | MNQ | main | −$4 | −0.85 | −4.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | MNQ | half impact | −$4 | −0.85 | −4.1 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | ES | main | −$31 | −1.41 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 112 | ES | half impact | −$31 | −1.41 | −1.3 | $0 | 0 | n/a | n/a | 0 | 0 | 1 |
| 112 | MES | main | −$5 | −2.46 | −2.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |
| 112 | MES | half impact | −$5 | −2.46 | −2.2 | $0 | 0 | n/a | n/a | 0 | 0 | 0 |

**The delivered versions as one book.** One contract of each, same instrument, daily profits added up (days on which a strategy has no trade count as zero). The table appears once two or more strategies are in this folder:

**NQ, one contract of each of 9 strategies** (2035 common session days): net $549/day, daily sd $7,740, Sharpe 1.13, max drawdown $130,110, worst day −$44,585; since 2024: $1,115/day, Sharpe 1.70. Capital this carries at 0.5% daily volatility: $1,547,943.

Correlation of the daily net profits (one contract each):

| | 115 | 134 | 2 Enhanced | 159 | 210A | 5 Enhanced | 210B | 130 | 112 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | 1.00 | 0.08 | 0.08 | 0.26 | 0.45 | 0.15 | 0.47 | 0.06 | 0.09 |
| 134 | 0.08 | 1.00 | −0.01 | 0.10 | 0.07 | −0.02 | 0.05 | −0.04 | −0.00 |
| 2 Enhanced | 0.08 | −0.01 | 1.00 | 0.04 | 0.11 | 0.06 | 0.09 | 0.02 | 0.02 |
| 159 | 0.26 | 0.10 | 0.04 | 1.00 | 0.28 | 0.12 | 0.31 | 0.01 | 0.08 |
| 210A | 0.45 | 0.07 | 0.11 | 0.28 | 1.00 | 0.12 | 0.74 | 0.06 | 0.03 |
| 5 Enhanced | 0.15 | −0.02 | 0.06 | 0.12 | 0.12 | 1.00 | 0.17 | 0.02 | 0.03 |
| 210B | 0.47 | 0.05 | 0.09 | 0.31 | 0.74 | 0.17 | 1.00 | 0.06 | 0.07 |
| 130 | 0.06 | −0.04 | 0.02 | 0.01 | 0.06 | 0.02 | 0.06 | 1.00 | 0.03 |
| 112 | 0.09 | −0.00 | 0.02 | 0.08 | 0.03 | 0.03 | 0.07 | 0.03 | 1.00 |

By year (net $/day, Sharpe): 2019: −$97, −0.6; 2020: $497, 1.4; 2021: $414, 1.3; 2022: $248, 0.5; 2023: $54, 0.2; 2024: $1,190, 2.5; 2025: $1,316, 1.8; 2026: $799, 1.1.

**ES, one contract of each of 9 strategies** (2035 common session days): net $58/day, daily sd $4,213, Sharpe 0.22, max drawdown $152,673, worst day −$27,146; since 2024: $310/day, Sharpe 0.93. Capital this carries at 0.5% daily volatility: $842,600.

Correlation of the daily net profits (one contract each):

| | 115 | 134 | 2 Enhanced | 159 | 210A | 5 Enhanced | 210B | 130 | 112 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | 1.00 | 0.03 | 0.07 | 0.19 | 0.43 | 0.14 | 0.43 | 0.02 | 0.05 |
| 134 | 0.03 | 1.00 | −0.00 | −0.06 | 0.06 | −0.01 | 0.03 | −0.02 | 0.02 |
| 2 Enhanced | 0.07 | −0.00 | 1.00 | 0.01 | 0.10 | 0.03 | 0.06 | 0.00 | 0.02 |
| 159 | 0.19 | −0.06 | 0.01 | 1.00 | 0.27 | 0.01 | 0.26 | 0.04 | 0.02 |
| 210A | 0.43 | 0.06 | 0.10 | 0.27 | 1.00 | 0.12 | 0.74 | 0.02 | 0.04 |
| 5 Enhanced | 0.14 | −0.01 | 0.03 | 0.01 | 0.12 | 1.00 | 0.16 | −0.02 | 0.07 |
| 210B | 0.43 | 0.03 | 0.06 | 0.26 | 0.74 | 0.16 | 1.00 | 0.03 | 0.05 |
| 130 | 0.02 | −0.02 | 0.00 | 0.04 | 0.02 | −0.02 | 0.03 | 1.00 | −0.01 |
| 112 | 0.05 | 0.02 | 0.02 | 0.02 | 0.04 | 0.07 | 0.05 | −0.01 | 1.00 |

By year (net $/day, Sharpe): 2019: −$87, −0.8; 2020: −$186, −0.8; 2021: $231, 1.4; 2022: −$135, −0.4; 2023: −$258, −1.4; 2024: $238, 1.2; 2025: $306, 0.7; 2026: $398, 1.2.

**MNQ, one contract of each of 9 strategies** (1948 common session days): net $53/day, daily sd $781, Sharpe 1.07, max drawdown $12,615, worst day −$3,942; since 2024: $97/day, Sharpe 1.50. Capital this carries at 0.5% daily volatility: $156,200.

Correlation of the daily net profits (one contract each):

| | 115 | 134 | 2 Enhanced | 159 | 210A | 5 Enhanced | 210B | 130 | 112 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | 1.00 | 0.08 | 0.07 | 0.27 | 0.43 | 0.15 | 0.46 | 0.06 | 0.10 |
| 134 | 0.08 | 1.00 | −0.01 | 0.09 | 0.06 | −0.01 | 0.03 | −0.04 | 0.01 |
| 2 Enhanced | 0.07 | −0.01 | 1.00 | 0.06 | 0.11 | 0.06 | 0.08 | 0.02 | 0.04 |
| 159 | 0.27 | 0.09 | 0.06 | 1.00 | 0.27 | 0.14 | 0.26 | 0.04 | 0.03 |
| 210A | 0.43 | 0.06 | 0.11 | 0.27 | 1.00 | 0.11 | 0.73 | 0.05 | 0.04 |
| 5 Enhanced | 0.15 | −0.01 | 0.06 | 0.14 | 0.11 | 1.00 | 0.17 | 0.01 | 0.05 |
| 210B | 0.46 | 0.03 | 0.08 | 0.26 | 0.73 | 0.17 | 1.00 | 0.06 | 0.10 |
| 130 | 0.06 | −0.04 | 0.02 | 0.04 | 0.05 | 0.01 | 0.06 | 1.00 | −0.01 |
| 112 | 0.10 | 0.01 | 0.04 | 0.03 | 0.04 | 0.05 | 0.10 | −0.01 | 1.00 |

By year (net $/day, Sharpe): 2019: −$0.5, −0.0; 2020: $34, 1.0; 2021: $57, 1.7; 2022: $35, 0.7; 2023: −$6, −0.2; 2024: $108, 2.3; 2025: $109, 1.5; 2026: $70, 1.0.

**MES, one contract of each of 9 strategies** (1274 common session days): net −$4/day, daily sd $459, Sharpe −0.13, max drawdown $21,023, worst day −$2,744; since 2024: $16/day, Sharpe 0.52. Capital this carries at 0.5% daily volatility: $91,747.

Correlation of the daily net profits (one contract each):

| | 115 | 134 | 2 Enhanced | 159 | 210A | 5 Enhanced | 210B | 130 | 112 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | 1.00 | 0.02 | 0.09 | −0.04 | 0.45 | 0.15 | 0.46 | 0.04 | 0.03 |
| 134 | 0.02 | 1.00 | −0.01 | 0.03 | 0.07 | 0.01 | 0.03 | −0.06 | 0.03 |
| 2 Enhanced | 0.09 | −0.01 | 1.00 | −0.05 | 0.11 | 0.03 | 0.05 | −0.01 | −0.01 |
| 159 | −0.04 | 0.03 | −0.05 | 1.00 | −0.08 | 0.01 | 0.01 | 0.06 | −0.04 |
| 210A | 0.45 | 0.07 | 0.11 | −0.08 | 1.00 | 0.12 | 0.76 | 0.03 | 0.03 |
| 5 Enhanced | 0.15 | 0.01 | 0.03 | 0.01 | 0.12 | 1.00 | 0.19 | −0.01 | 0.10 |
| 210B | 0.46 | 0.03 | 0.05 | 0.01 | 0.76 | 0.19 | 1.00 | 0.04 | 0.05 |
| 130 | 0.04 | −0.06 | −0.01 | 0.06 | 0.03 | −0.01 | 0.04 | 1.00 | −0.01 |
| 112 | 0.03 | 0.03 | −0.01 | −0.04 | 0.03 | 0.10 | 0.05 | −0.01 | 1.00 |

By year (net $/day, Sharpe): 2021: −$16, −4.9; 2022: −$35, −1.1; 2023: −$30, −1.6; 2024: $22, 1.0; 2025: $4, 0.1; 2026: $23, 0.7.


**The book at size, under four sizing rules.** Each row sizes every delivered version by one rule, prices each version on its own and adds up the daily results. When two strategies send orders in the same minute, separate pricing can count the same volume for both. No rule goes above a version's most profitable size among those searched, and a version with no profitable size is left out.

- The first rule takes the smaller of each version's participation-limit size and its most profitable size in the search. A version gets no position when either size is zero.
- For the second rule I raised a zero participation-limit size to one contract before taking the smaller size. The same profit cap applies. That floor is my choice (one contract can be traded; the limit is about adding to it). It is not a size that passes the limit test.
- *Sizes keeping two thirds of the one-contract Sharpe ratio* and *sizes with the most net profit among those searched* ignore the participation limit. Many of their orders are above it, where the impact formula has no support.

First NQ and ES alone on their whole history, which are the figures the summary quotes:

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | 134 3, 159 4 | 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $551 | $11,973 | 0.73 | $272,372 | −$57,344 | $1,461, 1.52 | **$2.39 million** | **4.8%** |
| Same profit cap, with a one-contract floor on the participation-limit size | 115 1, 134 3, 2 Enhanced 1, 159 4, 210A 1, 210B 1 | 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $1,076 | $16,225 | 1.05 | $310,294 | −$73,529 | $2,320, 1.73 | **$3.24 million** | **6.5%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | 115 10, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5 | 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7 | $3,875 | $63,494 | 0.97 | $1,218,843 | −$391,829 | $7,696, 1.46 | **$12.7 million** | **25.4%** |
| Sizes with the most net profit among those searched | 115 26, 134 16, 2 Enhanced 19, 159 9, 210A 16, 210B 11 | 115 18, 134 13, 2 Enhanced 4, 5 Enhanced 16 | $5,552 | $156,101 | 0.56 | $3,426,324 | −$970,861 | $13,874, 1.08 | **$31.2 million** | **62.4%** |

Each row is all the instruments named in it together, on the 2,035 session days from 2019-01-02 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

With MNQ and MES added, the next table and the minis-only comparison below it use the session dates shared by all four instruments. MES starts on 2021-12-01. Seven ES session dates are missing from the available MES dates, April 6 and 7 and April 10 through 14, 2023. Both matched tables omit those dates, so adding micros changes both the instruments and the period relative to the first table.

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | MNQ: contracts per entry | MES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | 134 3, 159 4 | 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | 134 1, 159 2 | 115 1, 134 2, 2 Enhanced 1 | $922 | $14,415 | 1.02 | $276,691 | −$58,534 | $1,504, 1.52 | **$2.88 million** | **5.8%** |
| Same profit cap, with a one-contract floor on the participation-limit size | 115 1, 134 3, 2 Enhanced 1, 159 4, 210A 1, 210B 1 | 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | 115 1, 134 1, 2 Enhanced 1, 159 2, 210A 1, 210B 1 | 115 1, 134 2, 2 Enhanced 1, 5 Enhanced 1 | $1,627 | $20,184 | 1.28 | $319,328 | −$76,828 | $2,442, 1.73 | **$4.04 million** | **8.1%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | 115 10, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5 | 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7 | 115 10, 134 7, 2 Enhanced 7, 159 5, 210A 6, 210B 5 | 115 2, 134 1, 2 Enhanced 1, 5 Enhanced 4 | $5,516 | $81,121 | 1.08 | $1,312,835 | −$423,071 | $8,330, 1.46 | **$16.2 million** | **32.4%** |
| Sizes with the most net profit among those searched | 115 26, 134 16, 2 Enhanced 19, 159 9, 210A 16, 210B 11 | 115 18, 134 13, 2 Enhanced 4, 5 Enhanced 16 | 115 28, 134 18, 2 Enhanced 16, 159 11, 210A 15, 210B 10 | 115 3, 134 2, 2 Enhanced 1, 5 Enhanced 10 | $8,681 | $199,524 | 0.69 | $3,683,229 | −$1,049,893 | $15,148, 1.08 | **$39.9 million** | **79.8%** |

Each row is all the instruments named in it together, on the 1,274 session days from 2021-12-01 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone. A mini and its micro draw on the same liquidity, so separate pricing can overstate executable size when orders compete for volume.

NQ and ES alone on the session days of that second table, so that the two can be compared like for like:

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | 134 3, 159 4 | 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $896 | $14,016 | 1.01 | $272,372 | −$57,344 | $1,461, 1.52 | **$2.80 million** | **5.6%** |
| Same profit cap, with a one-contract floor on the participation-limit size | 115 1, 134 3, 2 Enhanced 1, 159 4, 210A 1, 210B 1 | 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $1,541 | $19,175 | 1.28 | $310,294 | −$73,529 | $2,320, 1.73 | **$3.84 million** | **7.7%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | 115 10, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5 | 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7 | $5,100 | $74,753 | 1.08 | $1,218,843 | −$391,829 | $7,696, 1.46 | **$15.0 million** | **29.9%** |
| Sizes with the most net profit among those searched | 115 26, 134 16, 2 Enhanced 19, 159 9, 210A 16, 210B 11 | 115 18, 134 13, 2 Enhanced 4, 5 Enhanced 16 | $7,959 | $183,549 | 0.69 | $3,396,570 | −$970,861 | $13,874, 1.08 | **$36.7 million** | **73.4%** |

Each row is all the instruments named in it together, on the 1,274 session days from 2021-12-01 (the session days of the table with the micro contracts, so that the two can be compared). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

**With the NinjaBot versions added.** The six delivered NinjaBot versions (`/mnt/data/ninja-bot/Optimized Strategies/README.md`) and the delivered versions of this folder as one book, sized by the same four rules and with the same caveats. NQ and ES alone:

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | Trend 4, Momentum 2, Volatility 3, 134 3, 159 4 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $1,225 | $21,029 | 0.92 | $454,487 | −$100,017 | $3,467, 2.04 | **$4.21 million** | **8.4%** |
| Same profit cap, with a one-contract floor on the participation-limit size | Trend 4, Momentum 2, Impulse 1, Range 1, Volatility 3, TS4 1, 115 1, 134 3, 2 Enhanced 1, 159 4, 210A 1, 210B 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $1,999 | $26,539 | 1.20 | $364,016 | −$131,388 | $4,857, 2.23 | **$5.31 million** | **10.6%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | Trend 7, Momentum 11, Impulse 12, Range 1, Volatility 4, TS4 4, 115 10, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5 | Trend 1, Momentum 4, Impulse 16, Volatility 2, TS4 9, 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7 | $6,620 | $97,903 | 1.07 | $1,845,417 | −$508,777 | $14,867, 1.88 | **$19.6 million** | **39.2%** |
| Sizes with the most net profit among those searched | Trend 16, Momentum 29, Impulse 33, Range 2, Volatility 8, TS4 7, 115 26, 134 16, 2 Enhanced 19, 159 9, 210A 16, 210B 11 | Trend 1, Momentum 9, Impulse 47, Volatility 3, TS4 23, 115 18, 134 13, 2 Enhanced 4, 5 Enhanced 16 | $9,561 | $247,788 | 0.61 | $5,290,224 | −$1,294,595 | $28,189, 1.41 | **$49.6 million** | **99.1%** |

Each row is all the instruments named in it together, on the 2,035 session days from 2019-01-02 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

With MNQ and MES added (the session dates shared by all four instruments, as above):

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | MNQ: contracts per entry | MES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | Trend 4, Momentum 2, Volatility 3, 134 3, 159 4 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | Trend 2, Momentum 2, Volatility 1, 134 1, 159 2 | Trend 1, Momentum 3, Volatility 4, TS4 1, 115 1, 134 2, 2 Enhanced 1 | $2,279 | $26,034 | 1.39 | $350,010 | −$104,347 | $3,626, 2.04 | **$5.21 million** | **10.4%** |
| Same profit cap, with a one-contract floor on the participation-limit size | Trend 4, Momentum 2, Impulse 1, Range 1, Volatility 3, TS4 1, 115 1, 134 3, 2 Enhanced 1, 159 4, 210A 1, 210B 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | Trend 2, Momentum 2, Impulse 1, Range 1, Volatility 1, TS4 1, 115 1, 134 1, 2 Enhanced 1, 159 2, 210A 1, 210B 1 | Trend 1, Momentum 3, Impulse 1, Volatility 4, TS4 1, 115 1, 134 2, 2 Enhanced 1, 5 Enhanced 1 | $3,394 | $33,418 | 1.61 | $388,086 | −$140,478 | $5,151, 2.23 | **$6.68 million** | **13.4%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | Trend 7, Momentum 11, Impulse 12, Range 1, Volatility 4, TS4 4, 115 10, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5 | Trend 1, Momentum 4, Impulse 16, Volatility 2, TS4 9, 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7 | Trend 5, Momentum 15, Impulse 16, Range 1, Volatility 4, TS4 5, 115 10, 134 7, 2 Enhanced 7, 159 5, 210A 6, 210B 5 | Trend 1, Momentum 2, Impulse 20, Volatility 2, TS4 4, 115 2, 134 1, 2 Enhanced 1, 5 Enhanced 4 | $10,892 | $126,674 | 1.36 | $2,028,261 | −$555,733 | $16,239, 1.87 | **$25.3 million** | **50.7%** |
| Sizes with the most net profit among those searched | Trend 16, Momentum 29, Impulse 33, Range 2, Volatility 8, TS4 7, 115 26, 134 16, 2 Enhanced 19, 159 9, 210A 16, 210B 11 | Trend 1, Momentum 9, Impulse 47, Volatility 3, TS4 23, 115 18, 134 13, 2 Enhanced 4, 5 Enhanced 16 | Trend 12, Momentum 36, Impulse 44, Range 2, Volatility 7, TS4 10, 115 28, 134 18, 2 Enhanced 16, 159 11, 210A 15, 210B 10 | Trend 1, Momentum 4, Impulse 61, Volatility 4, TS4 9, 115 3, 134 2, 2 Enhanced 1, 5 Enhanced 10 | $18,500 | $321,097 | 0.91 | $5,814,521 | −$1,417,172 | $30,900, 1.41 | **$64.2 million** | **128.4%** |

Each row is all the instruments named in it together, on the 1,274 session days from 2021-12-01 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone. A mini and its micro draw on the same liquidity, so separate pricing can overstate executable size when orders compete for volume.

NQ and ES alone on the session days of that table:

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | Trend 4, Momentum 2, Volatility 3, 134 3, 159 4 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $2,200 | $24,914 | 1.40 | $330,714 | −$100,017 | $3,467, 2.04 | **$4.98 million** | **10.0%** |
| Same profit cap, with a one-contract floor on the participation-limit size | Trend 4, Momentum 2, Impulse 1, Range 1, Volatility 3, TS4 1, 115 1, 134 3, 2 Enhanced 1, 159 4, 210A 1, 210B 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 3, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $3,213 | $31,529 | 1.62 | $363,788 | −$131,388 | $4,857, 2.23 | **$6.31 million** | **12.6%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | Trend 7, Momentum 11, Impulse 12, Range 1, Volatility 4, TS4 4, 115 10, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5 | Trend 1, Momentum 4, Impulse 16, Volatility 2, TS4 9, 115 7, 134 6, 2 Enhanced 2, 5 Enhanced 7 | $9,963 | $115,179 | 1.37 | $1,845,417 | −$508,777 | $14,867, 1.88 | **$23.0 million** | **46.1%** |
| Sizes with the most net profit among those searched | Trend 16, Momentum 29, Impulse 33, Range 2, Volatility 8, TS4 7, 115 26, 134 16, 2 Enhanced 19, 159 9, 210A 16, 210B 11 | Trend 1, Momentum 9, Impulse 47, Volatility 3, TS4 23, 115 18, 134 13, 2 Enhanced 4, 5 Enhanced 16 | $16,845 | $291,081 | 0.92 | $5,290,224 | −$1,294,595 | $28,189, 1.41 | **$58.2 million** | **116.4%** |

Each row is all the instruments named in it together, on the 1,274 session days from 2021-12-01 (the session days of the table with the micro contracts, so that the two can be compared). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

**With the capacity alternatives in place of their defaults.** A capacity alternative is a labeled candidate that is not a class default ("Capacity alternatives"). Here it is 115 (`s2c`). The tables above use the delivered settings only. The two below repeat the book on NQ and ES with each capacity alternative in place of its strategy's default: first the strategies of this folder, then the same with the six delivered NinjaBot versions added. The sizing rules, the pricing and the conversion to capital are those of the tables above.

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | 115 4, 134 3, 159 4 | 115 16, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $1,860 | $40,164 | 0.74 | $921,046 | −$220,510 | $3,683, 1.21 | **$8.03 million** | **16.1%** |
| Same profit cap, with a one-contract floor on the participation-limit size | 115 4, 134 3, 2 Enhanced 1, 159 4, 210A 1, 210B 1 | 115 16, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $2,092 | $42,490 | 0.78 | $975,668 | −$245,660 | $4,071, 1.25 | **$8.50 million** | **17.0%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | 115 10, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5 | 115 8, 134 6, 2 Enhanced 2, 5 Enhanced 7 | $3,783 | $62,873 | 0.96 | $1,210,536 | −$419,079 | $7,069, 1.37 | **$12.6 million** | **25.1%** |
| Sizes with the most net profit among those searched | 115 28, 134 16, 2 Enhanced 19, 159 9, 210A 16, 210B 11 | 115 21, 134 13, 2 Enhanced 4, 5 Enhanced 16 | $5,551 | $160,697 | 0.55 | $3,508,491 | −$1,085,080 | $12,650, 0.96 | **$32.1 million** | **64.3%** |

Each row is all the instruments named in it together, on the 2,035 session days from 2019-01-02 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

| Sizing rule | NQ: contracts per entry | ES: contracts per entry | Net $/day | Daily sd | Sharpe | Max drawdown | Worst day | Since 2024: $/day, Sharpe | Capital at 0.5% daily volatility | Share of $50 million |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Smaller of the participation-limit size and the most profitable size searched | Trend 4, Momentum 2, Volatility 3, 115 4, 134 3, 159 4 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 16, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $2,534 | $46,650 | 0.86 | $969,352 | −$227,345 | $5,689, 1.59 | **$9.33 million** | **18.7%** |
| Same profit cap, with a one-contract floor on the participation-limit size | Trend 4, Momentum 2, Impulse 1, Range 1, Volatility 3, TS4 1, 115 4, 134 3, 2 Enhanced 1, 159 4, 210A 1, 210B 1 | Trend 1, Momentum 6, Impulse 1, Volatility 3, TS4 3, 115 16, 134 12, 2 Enhanced 3, 5 Enhanced 1 | $3,015 | $50,296 | 0.95 | $1,024,204 | −$236,035 | $6,607, 1.69 | **$10.1 million** | **20.1%** |
| Sizes keeping two thirds of the one-contract Sharpe ratio | Trend 7, Momentum 11, Impulse 12, Range 1, Volatility 4, TS4 4, 115 10, 134 7, 2 Enhanced 9, 159 4, 210A 7, 210B 5 | Trend 1, Momentum 4, Impulse 16, Volatility 2, TS4 9, 115 8, 134 6, 2 Enhanced 2, 5 Enhanced 7 | $6,528 | $97,473 | 1.06 | $1,857,130 | −$383,788 | $14,240, 1.82 | **$19.5 million** | **39.0%** |
| Sizes with the most net profit among those searched | Trend 16, Momentum 29, Impulse 33, Range 2, Volatility 8, TS4 7, 115 28, 134 16, 2 Enhanced 19, 159 9, 210A 16, 210B 11 | Trend 1, Momentum 9, Impulse 47, Volatility 3, TS4 23, 115 21, 134 13, 2 Enhanced 4, 5 Enhanced 16 | $9,560 | $251,974 | 0.60 | $5,550,588 | −$1,002,261 | $26,965, 1.34 | **$50.4 million** | **100.8%** |

Each row is all the instruments named in it together, on the 2,035 session days from 2019-01-02 (the first day all of them have history). The sizes are those of the size table above, found on each run's whole history. Orders of different versions and instruments in the same minute are priced as if each were alone.

**What this says about $50 million.**

- $50 million at 0.5% daily volatility is a book whose daily profit has a standard deviation of $250,000. The tables above give the standard deviation of the delivered versions' back-tests under each sizing rule. For this folder's strategies alone: No row of the tables above reaches it; the largest is 80% of it. With the NinjaBot versions added: 2 of the 12 rows of the tables above reach it, the largest with 128% of it (in the second table). Every one of them is a row that ignores the participation limit or floors it. Those figures are neither a ceiling on what could be carried nor sizes shown to be executable. Under the main costs no single position of the size table carries $50 million. With the impact halved, 1 does (115 on NQ, $59.7 million at 93 contracts per entry, where its participation-limit size is 0). That is a statement about the volatility of a back-test at an order size the model's own limit does not support, not a capacity.
- Two things stop size in the model, the participation limit and the profit per trade, and which comes first differs by version. Of the 18 delivered runs on NQ and MNQ, the participation-limit size is the smaller in 12 (in 8 of them it is zero), the most profitable size is the smaller or the same in none, and 6 have no profitable size at all; of the 18 delivered runs on ES and MES, the participation-limit size is the smaller in 6 (in 1 of them it is zero), the most profitable size is the smaller or the same in 2, and 10 have no profitable size at all.
- The participation limit. Where the limit size is zero or one and the most profitable size is in the tens, the impact formula is being stretched over orders that are a large share of a thin minute, where it has no support. Read those rows as "the profit per trade is large enough to pay for a lot of modeled impact", not as "this size can be traded". The table below shows where each version's entries fall and how much traded in the minute of the entry.

| Strategy | Instr. | Entries (Analyzer) | Stamped 08:31 to 15:00 Central | Volume of the entry's minute: 10th percentile | Lower quartile | Median | Most profitable size searched (model) | ...as a share of the lower-quartile minute | Size within the participation limit |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 115 | NQ | 3,968 | 92% | 636 | 1,079 | 1,847 | 26 | 2% | 0 |
| 115 | ES | 4,133 | 92% | 1,681 | 2,805 | 4,629 | 18 | 1% | 3 |
| 134 | NQ | 852 | 100% | 739 | 1,060 | 1,508 | 16 | 2% | 3 |
| 134 | ES | 796 | 100% | 1,707 | 2,652 | 3,858 | 13 | 0% | 12 |
| 2 Enhanced | NQ | 567 | 92% | 507 | 792 | 1,194 | 19 | 2% | 0 |
| 2 Enhanced | ES | 554 | 90% | 1,270 | 1,937 | 3,094 | 4 | 0% | 3 |
| 159 | NQ | 1,602 | 100% | 717 | 1,059 | 1,655 | 9 | 1% | 4 |
| 159 | ES | 1,430 | 100% | 1,813 | 2,643 | 4,278 | 0 | n/a | 14 |
| 210A | NQ | 1,886 | 87% | 653 | 931 | 1,389 | 16 | 2% | 0 |
| 210A | ES | 1,921 | 85% | 1,724 | 2,527 | 3,842 | 0 | n/a | 3 |
| 5 Enhanced | NQ | 1,127 | 16% | 48 | 88 | 171 | 0 | n/a | 0 |
| 5 Enhanced | ES | 1,180 | 15% | 99 | 178 | 364 | 16 | 9% | 1 |
| 210B | NQ | 2,521 | 71% | 332 | 686 | 1,302 | 11 | 2% | 0 |
| 210B | ES | 2,511 | 67% | 838 | 1,876 | 3,399 | 0 | n/a | 3 |
| 130 | NQ | 840 | 100% | 374 | 537 | 788 | 0 | n/a | 2 |
| 130 | ES | 826 | 100% | 959 | 1,335 | 2,054 | 0 | n/a | 9 |
| 112 | NQ | 1,872 | 36% | 95 | 167 | 406 | 0 | n/a | 0 |
| 112 | ES | 2,037 | 35% | 170 | 324 | 927 | 0 | n/a | 1 |

In this table the strategies with at most half of their entries in that clock window on an instrument (5 Enhanced, 112) have limit sizes of 0 to 1; the others (115, 134, 2 Enhanced, 159, 210A, 210B, 130) have 0 to 14. The window is the cash session's regular clock, without adjustment for holidays and early closes. The entry counts are the Analyzer's, before the trades the cost model cannot price are taken out.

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

  NinjaTrader's own setting for the time of the session-close exit has no effect in a back-test. Its help guide says of the exit: "On historical data, IsExitOnSessionCloseStrategy will cause positions to be exited at the close of the last bar of the session." Of `ExitOnSessionCloseSeconds`, the number of seconds before the session's end at which the exit triggers, it says: "This is a real-time only property, it will not have any effect on your ExitOnSessionClose time in backtesting processing historical data." (NinjaTrader 8 help guide, pages "IsExitOnSessionCloseStrategy" and "ExitOnSessionCloseSeconds", read on 2026-11-29.) Every class of this folder has that exit on and sets the property to 30 seconds. Raising it in real time is therefore a change no back-test in this folder measures, and I did not add a setting that closes positions at a clock time to any class. Where a class has a trading window of its own, as 115 has, the end of the window does this job and is tested.
- The profit per trade. The table below gives, per contract and round trip, what an average trade of each delivered version earns before costs and what the model charges at five sizes. Where the cost passes the gross profit, the average trade loses money. In the main scenario net profit per day is largest at these sizes: on the minis (NQ, ES) 4 to 26 contracts per entry (median 16); 8 of the 18 runs have no profitable size; on the micros (MNQ, MES) 1 to 28 contracts per entry (median 11); 8 of the 18 runs have no profitable size. Each search compares holding no position with the consecutive sizes it reaches, up to a ceiling of 150 contracts. It does not show that every larger size earns less.

| Strategy | Instr. | Trades | Gross profit per trade (ticks) | Cost per trade at 1 contract (ticks) | Cost per trade at 5 contracts (ticks) | Cost per trade at 10 contracts (ticks) | Cost per trade at 20 contracts (ticks) | Cost per trade at 50 contracts (ticks) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 115 | NQ | 3,925 | 34.7 | 4.4 | 10.0 | 14.1 | 20.1 | 31.8 |
| 115 | ES | 4,083 | 5.1 | 1.9 | 2.6 | 3.2 | 4.0 | 5.5 |
| 115 | MNQ | 3,746 | 36.0 | 6.7 | 12.0 | 15.9 | 21.5 | 32.5 |
| 115 | MES | 2,552 | 4.7 | 3.0 | 4.2 | 5.0 | 6.2 | 8.6 |
| 134 | NQ | 841 | 23.0 | 3.1 | 7.9 | 11.6 | 16.8 | 27.1 |
| 134 | ES | 789 | 3.9 | 1.7 | 2.3 | 2.8 | 3.4 | 4.8 |
| 134 | MNQ | 797 | 23.4 | 5.6 | 9.7 | 12.7 | 17.1 | 25.7 |
| 134 | MES | 520 | 3.3 | 2.7 | 3.6 | 4.3 | 5.3 | 7.2 |
| 2 Enhanced | NQ | 561 | 19.7 | 1.8 | 5.3 | 8.1 | 12.3 | 21.3 |
| 2 Enhanced | ES | 547 | 2.1 | 1.3 | 1.8 | 2.1 | 2.6 | 3.6 |
| 2 Enhanced | MNQ | 536 | 18.7 | 4.4 | 7.7 | 10.6 | 14.4 | 20.8 |
| 2 Enhanced | MES | 331 | 2.4 | 2.0 | 2.7 | 3.3 | 3.9 | 5.9 |
| 159 | NQ | 1,585 | 16.9 | 3.4 | 8.2 | 11.9 | 17.0 | 27.3 |
| 159 | ES | 1,417 | 0.0 | 1.7 | 2.4 | 2.9 | 3.6 | 4.9 |
| 159 | MNQ | 1,548 | 19.2 | 6.1 | 10.2 | 13.3 | 17.9 | 27.1 |
| 159 | MES | 888 | −1.0 | 2.8 | 3.8 | 4.6 | 5.7 | 7.8 |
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
| 112 | NQ | 1,854 | −4.9 | 7.0 | 13.4 | 18.5 | 25.5 | 39.2 |
| 112 | ES | 2,014 | −0.1 | 2.4 | 3.3 | 3.9 | 4.9 | 6.8 |
| 112 | MNQ | 1,696 | 0.9 | 9.1 | 14.1 | 18.1 | 23.7 | 34.6 |
| 112 | MES | 1,180 | −0.9 | 3.6 | 4.9 | 5.9 | 7.2 | 9.8 |

- Working an order over several minutes was tested in a separate study, and no schedule qualified. Two of its four NQ trade lists are from this folder's classes **at their reference set-ups, not at the delivered settings**: 115 on 73-minute bars and 134 on 34-minute bars (runs `par2_Strategy115Optimized_NQ` and `par2_Strategy134Optimized_NQ`, Standard fills), each replayed on the last quarter of its history (2024-11-26 to 2026-11-13) with every order worked over 1 to 30 minutes. With the conservative parameters no size of either passed the study's deployment test, and with the base parameters there was no size of either at which every mandatory exit finished on time. For 115 the best modeled result of every size was negative on those dates in both parameter sets (base parameters, five contracts: between −$265 and −$442 a day over the eight schedules). For 134 a longer schedule and a larger size raised the modeled profit in the base parameters: $40 a day at one contract, $100 a day at five contracts worked over one minute and $195 over 30 minutes, $710 a day at 50 contracts worked over 15 minutes; with the conservative parameters the best figure at any size was $60 a day. None of those sizes passed the on-time test: at five contracts 63% of the exits that had to be executed finished late when worked over one minute, 44% over five minutes and 19% over 30. The classes have no order-slicing setting. Study: `evidence/capacity/WORKED_ORDERS_REPORT.md`.
- I repeated that replay at this folder's settings for every delivered version and every labeled alternative: their one-minute-fill trade lists on NQ and on ES, over the whole history, with the cost model's main parameters (the study reported its base and conservative parameters on the last quarter of the history). The replay releases an order a minute at a time and never more than the model's limits allow: 0.75% of a minute's volume on NQ and 1% on ES for an order sent at once, 3% and 5% for one worked through the minute. An entry is worked over T minutes, and what has not filled by then is canceled, so the position can be smaller than intended. An exit is worked over T minutes. If it has not finished by then, or by the end of the session, it continues until the position is flat and counts as late. An exit at a set clock time starts T−1 minutes before that time. A worked fill is priced at the average of the minute's open, high, low and close. The table is for orders worked over three minutes. Each size cell gives the net profit a day, the Sharpe ratio in brackets, and the share of the executed exits that finished late.

| Strategy | Version | Instr. | 1 contract | 5 contracts | 10 contracts | 20 contracts | Last size with exits on time | Size keeping 90% of the one-contract Sharpe | Size keeping 2/3 | Size with the most net profit |
|---|---|---|---:|---:|---:|---:|---|---:|---:|---:|
| 115 | Delivered (`s1`) | NQ | $261 (1.33); 0.9% late | $1,062 (1.08); 26.4% late | $1,752 (0.88); 50.4% late | $2,712 (0.68); 51.8% late | 3 (4: 16% late) | 2: $492 (1.25) | 3: $690 (1.17) | 3: $690 (1.17) |
| 115 | Delivered (`s1`) | ES | $80 (0.71); 0.0% late | $319 (0.58); 0.2% late | $511 (0.46); 0.9% late | $710 (0.32); 4.1% late | 25 (30: 16% late) | 2: $153 (0.69) | 8: $449 (0.51) | 25: $717 (0.26) |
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
| 112 | Delivered (`s1`) | NQ | −$51 (−1.26); 0.9% late | −$221 (−1.15); 35.0% late | −$434 (−1.25); 44.6% late | not priced | 2 (3: 20% late) | none | none | none |
| 112 | Delivered (`s1`) | ES | −$26 (−1.20); 0.0% late | −$116 (−1.10); 4.3% late | −$264 (−1.26); 19.2% late | −$582 (−1.43); 36.1% late | 6 (8: 13% late) | none | none | none |

  The replays cover 2019-01-02 to 2026-11-13. Each leaves out the trades of its first sessions, for which the replay's volume forecast has no history (0 to 21 sessions between 2019-01-02 and 2019-01-30; 0 to 50 trades per list). A size is "not priced" when the replay could not price or could not finish one of its orders; its ledger then has no result from that day on, and the size is not used. The study's own test is stricter than anything used here: it fails a size as soon as one exit is late or one trade cannot be priced.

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
| delivered versions | 1 minute | keeps 90% of the one-contract Sharpe ratio | 9 of 18 | $1,037 | 1.26 | $1,874, 1.75 | $238,717 | $2.60 million | 5.2% |
| delivered versions | 1 minute | keeps two thirds of it | 9 of 18 | $1,618 | 1.00 | $3,454, 1.63 | $542,274 | $5.14 million | 10.3% |
| delivered versions | 1 minute | has the most net profit a day | 9 of 18 | $1,901 | 0.67 | $5,174, 1.38 | $1,115,517 | $9.02 million | 18.0% |
| delivered versions | 3 minutes | keeps 90% of the one-contract Sharpe ratio | 9 of 18 | $1,481 | 1.26 | $2,811, 1.79 | $332,307 | $3.73 million | 7.5% |
| delivered versions | 3 minutes | keeps two thirds of it | 9 of 18 | $2,449 | 1.00 | $5,468, 1.67 | $801,375 | $7.78 million | 15.6% |
| delivered versions | 3 minutes | has the most net profit a day | 9 of 18 | $3,016 | 0.60 | $8,328, 1.28 | $2,256,876 | $15.85 million | 31.7% |
| capacity alternatives in place | 1 minute | keeps 90% of the one-contract Sharpe ratio | 9 of 18 | $939 | 1.31 | $1,629, 1.74 | $188,987 | $2.27 million | 4.5% |
| capacity alternatives in place | 1 minute | keeps two thirds of it | 9 of 18 | $2,227 | 1.01 | $4,404, 1.54 | $709,750 | $7.02 million | 14.0% |
| capacity alternatives in place | 1 minute | has the most net profit a day | 9 of 18 | $3,555 | 0.72 | $8,364, 1.31 | $1,700,017 | $15.65 million | 31.3% |
| capacity alternatives in place | 3 minutes | keeps 90% of the one-contract Sharpe ratio | 9 of 18 | $1,384 | 1.20 | $2,644, 1.71 | $326,361 | $3.66 million | 7.3% |
| capacity alternatives in place | 3 minutes | keeps two thirds of it | 9 of 18 | $3,138 | 0.94 | $6,621, 1.50 | $1,003,377 | $10.56 million | 21.1% |
| capacity alternatives in place | 3 minutes | has the most net profit a day | 9 of 18 | $4,421 | 0.63 | $10,731, 1.18 | $2,407,044 | $22.23 million | 44.5% |
| delivered versions and the six NinjaBot versions | 1 minute | keeps 90% of the one-contract Sharpe ratio | 20 of 30 | $1,986 | 1.38 | $4,104, 2.24 | $362,051 | $4.56 million | 9.1% |
| delivered versions and the six NinjaBot versions | 1 minute | keeps two thirds of it | 20 of 30 | $3,329 | 1.16 | $8,176, 2.23 | $754,689 | $9.13 million | 18.3% |
| delivered versions and the six NinjaBot versions | 1 minute | has the most net profit a day | 20 of 30 | $3,879 | 0.90 | $11,888, 2.16 | $2,044,659 | $13.69 million | 27.4% |
| delivered versions and the six NinjaBot versions | 3 minutes | keeps 90% of the one-contract Sharpe ratio | 20 of 30 | $2,812 | 1.34 | $5,896, 2.15 | $518,840 | $6.68 million | 13.4% |
| delivered versions and the six NinjaBot versions | 3 minutes | keeps two thirds of it | 20 of 30 | $5,094 | 1.10 | $12,415, 2.06 | $1,228,799 | $14.77 million | 29.5% |
| delivered versions and the six NinjaBot versions | 3 minutes | has the most net profit a day | 20 of 30 | $6,462 | 0.76 | $19,574, 1.79 | $3,811,193 | $27.08 million | 54.2% |
| capacity alternatives in place and the six NinjaBot versions | 1 minute | keeps 90% of the one-contract Sharpe ratio | 20 of 30 | $1,888 | 1.40 | $3,859, 2.24 | $319,737 | $4.28 million | 8.6% |
| capacity alternatives in place and the six NinjaBot versions | 1 minute | keeps two thirds of it | 20 of 30 | $3,938 | 1.16 | $9,127, 2.11 | $935,797 | $10.75 million | 21.5% |
| capacity alternatives in place and the six NinjaBot versions | 1 minute | has the most net profit a day | 20 of 30 | $5,532 | 0.89 | $15,077, 1.90 | $2,162,796 | $19.72 million | 39.4% |
| capacity alternatives in place and the six NinjaBot versions | 3 minutes | keeps 90% of the one-contract Sharpe ratio | 20 of 30 | $2,715 | 1.30 | $5,729, 2.11 | $520,846 | $6.62 million | 13.2% |
| capacity alternatives in place and the six NinjaBot versions | 3 minutes | keeps two thirds of it | 20 of 30 | $5,783 | 1.07 | $13,568, 1.94 | $1,447,896 | $17.11 million | 34.2% |
| capacity alternatives in place and the six NinjaBot versions | 3 minutes | has the most net profit a day | 20 of 30 | $7,866 | 0.77 | $21,977, 1.67 | $3,630,334 | $32.59 million | 65.2% |

  Four things to hold against these figures. The sizes were chosen where each position's replay was best, on the same history the figures come from. A late exit is priced by the replay, but it is a position still open after its deadline, and where the deadline is the end of the session it is a position carried through the break. Size is bought with risk-adjusted return: with orders worked over three minutes, the book of the delivered versions has a Sharpe ratio of 1.26 at the first rule's sizes ($3.73 million), 1.00 at the second's ($7.78 million) and 0.60 at the third's ($15.85 million). And the replay was not fitted to a real fill, while every class of this folder sends its whole order at once: the classes have no setting that works an order this way, and building one was not part of this work. The ledgers behind both tables are in `evidence/capacity/worked/` (every size of the ladder, day by day, at one and at three minutes); `evidence/capacity/worked_115/` holds the other schedule lengths for 115.
- Whether settings chosen for size would be different ones was not examined for these strategies (for the NinjaBot strategies the selection was repeated at 10 and 25 contracts).
- The tables do not measure whether adding instruments or strategies would raise or lower executable capacity. The ES and MES rows give each strategy's size when priced on its own. Strategies that trade in different minutes can raise the book's volatility, depending on how their daily net profits move together. Orders in the same minute can compete for the same volume or offset each other. For strategies with a larger profit per trade and slower signals, the same impact is a smaller share of the trade.

**How far to trust it.** The model is built from public market-structure sources and the one-minute bars. It has not been fitted to a single real fill of yours, and its results move with its impact coefficient. For the 20 delivered runs with a profitable size in both scenarios, the ratio of the most profitable size searched at half impact to the one in the main scenario has a median of 3.3 and ranges from 1.5 to 4.3. The way to find the real figure is to trade one contract, then two, then five, and compare the fills with the model's prices. To price a trade list, `tools/lib/capacity.py` requires a valid Analyzer run ID and reads its `meta.json`, even when you supply the trades separately. Known gaps: the bars near the quarterly contract rolls are thin, which lowers the calculated limits on those days (the continuous history holding the expiring contract is a possible explanation that I did not verify, and the capacity of another expiry was not measured); orders of different strategies in the same minute are priced as if each were alone; overnight liquidity is taken from the bars' volume without any depth data.

## Decisions made without asking

You were away for the night, so these were decided on the spot. Each is a choice you may want made differently; none is hidden in the numbers.

**What was optimized, and in what order**

1. Order: the forward-test book saved from atsforwardtest.com on 2026-11-17, by the closed net profit of each strategy's best deployment, best first (115, 134, 2 Enhanced, 159, 210A, 5 Enhanced, 210B, 130, 4 Enhanced, 4455, 133, 101v2, 120a Enhanced (July)). The four replicas without a row in that book follow: 3 Enhanced (February), 3 Enhanced (July), 120a (June), 131. How far the work got is under "In short".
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

15. Commission and slippage come from the per-fill cost model, not from the Analyzer. One contract pays no market impact in the main scenario. The model is built from public sources and the minute bars and has not been fitted to real fills. Trades the model cannot price are left out of every priced figure. For the reference and delivered runs, `evidence/capacity/unpriced_trades.csv` gives one assigned reason per omitted trade.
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
