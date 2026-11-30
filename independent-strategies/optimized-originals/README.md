# Optimized versions of the author's open-source ATS strategies

Written 2026-11-30 01:59 Central by the study's generator (`build_orig.py`).

Every file here is an **optimized version** of one of the open-source strategy classes the author of Automated Trading
Strategies published, and is labeled as such: the class and the file are named `<Class>Optimized`, the class lives in
the namespace `NinjaTrader.NinjaScript.Strategies.AtsOptimized`, and the file's first lines say which settings were
chosen and when. The author's own files are not changed and are not in this folder; they are in the archive
(`downloads/`) and are described in the [catalogue](../CATALOGUE.md#the-authors-open-source-strategies).

**What "optimized" means here.** The alpha is the author's: the form of the entry rule is untouched. An Optimized copy
is the author's code in which the numbers that were fixed in the code became settings. Each copy was accepted only
after (1) a token-by-token comparison showed that, with every new setting at its default, it is the author's class, and
(2) its trade list equalled the author's class in NinjaTrader's Strategy Analyzer at the author's documented settings (where the
author's session cannot be set on a Central clock, at the class's own defaults; the class's page says so). The author's Strategy
Builder block, a comment at the end of some files, is not carried over: a copy cannot be opened in the Strategy Builder.
The study then searched the settings (exits, session window, indicator periods, bar period) on NQ and ES, one
contract, 2019 to 2026-11-13, and compared the best candidates with the author's documented set-up (the *reference
set-up*) on runs with one-minute fills and modeled costs, on NQ and ES (from 2019-01-02), MNQ (from 2019-05-06) and MES (from
2021-12-01, where their data start here). A recipe the author documents for one market or bar period is used as the reference on all four. The objective is the risk-adjusted
return of the daily net result. The method and the cost model are the ones of the replica study:
[how the optimization was done](../optimized/README.md#how-the-optimization-was-done); the score of the choice is taken over the
four markets here (below, above the table), over NQ and ES there. Classes that add a data series run with NinjaTrader's Standard fills, which
their pages say.

**Classes the author wrote to act on every tick** (`Calculate.OnEachTick` or `OnPriceChange`) are delivered in two
variants, each labeled. `<Class>Optimized` is the *bar-close variant*: the same rules evaluated once per bar close,
which is how every back-test on bars runs, so its figures cover 2019 to 2026-11-13. `<Class>OptimizedEachTick` is the
*each-tick variant*: the author's mode, its settings searched with a simulator on the tick history, which starts in late November 2025, and compared with NinjaTrader's Playback; its evidence is
that one year only (delivered so far: 19). A back-test on bars says nothing about how an each-tick class behaves in real time.

**How to read the figures.** They are back-tests, chosen on the same history they show; none is a live result and none
is advice. Where no candidate beat the reference set-up, the delivered class has the author's settings and says so.
A candidate is not delivered as the default when more than 5% of its trades are held longer than ten hours on NQ or on ES
and fewer than 1% of the reference set-up's trades on that market are (the holding rule of the study). The catalogue page of each strategy number has the figures of every class on NQ, MNQ, ES
and MES, the settings that changed, the size the cost model supports and the tests of the choice.

**To use one.** Copy the `.cs` file into `Documents\NinjaTrader 8\bin\Custom\Strategies`, with the indicator files its
catalogue entry names under "Needs" where it has any, and compile in the NinjaScript Editor. The defaults are the
settings for NQ and MNQ; the file's header and the table below give the bar period and what to set on ES and MES.
Session times are on the US Central clock. To reproduce the runs behind the figures: Strategy Analyzer, the front contract with
merged back-adjusted data, order fill resolution High (1 minute), slippage 0, no commission, default trading hours; the study's
costs are charged afterwards.

## Delivered so far: 12 of 204 classes

**What to expect.** The figures of the table are those of settings chosen on the same history. Inside each class's search the same rule was also applied a year at a time, settings chosen from the earlier years of NQ and ES and read in the following year: over the 12 classes delivered so far (NQ and ES, 24 class-markets) that walk-forward score is 0.27 on average, against 0.73 for the final choices on the same days; where the author's set-up is a set of the grid (12 class-markets) the walk-forward scores 0.29 and the author's set-up 0.22 (range-normalized Sharpe ratios of the optimizer's runs, approximate costs; every page gives its own). The walk-forward figure is the better guide to what a chosen set earns on days it has not seen.

How much capital the delivered versions could carry together, by the cost model: [BOOK.md](BOOK.md).

Net result a day at one contract after modeled costs (whole history) and the Sharpe ratio, reference set-up → delivered settings. The score is a range-normalized Sharpe ratio of the daily net result, the mean of the whole history's and of 2024 to 2026's, averaged over NQ, MNQ, ES and MES (a micro without a usable run is left out). "Better on ES" names the tested candidates (the author's reference settings included) whose net result and both Sharpe ratios on ES are higher than the delivered settings'; the class's page lists every candidate on every market. "Walk-forward" is the out-of-sample test inside the class's first search: settings chosen each January from the earlier years of NQ and ES together and read in the following year, 2021 to 2026, range-normalized Sharpe ratio after approximate costs, and the author's set-up on the same days where it is a set of the grid; it says more about what to expect than the score, which belongs to settings chosen on the same history.

| Strategy | Class file | Result | Score over the four markets (reference) | Walk-forward NQ / ES (author's) | NQ a day (Sharpe) | ES a day (Sharpe) | Bars NQ / ES | On ES and MES set | Better on ES | Page |
|---|---|---|---:|---|---|---|---|---|---|---|
| 57 | [`Strategy57Optimized.cs`](Strategy57Optimized.cs) | optimized (`s2`); bar-close variant | 1.02 (0.57) | 1.15 / 0.81 (0.86 / 0.22) | $51 → $55 (0.85 → 0.98) | $8 → $11 (0.31 → 0.42) | 31 / 31 min | the same | none | [page](../catalogue/strategy-57.md#strategy57) |
| 102 | [`CHAuthorityVWAP_Simple_FixedOptimized.cs`](CHAuthorityVWAP_Simple_FixedOptimized.cs) | optimized (`s2a`) | 0.87 (0.10) | 0.34 / 0.51 (0.14 / 0.03) | $8 → $61 (0.18 → 0.98) | −$9 → $11 (−0.35 → 0.34) | 7 / 7 min | the same | `s1` ($18 a day, Sharpe 0.56); `s1b` ($18 a day, Sharpe 0.53) | [page](../catalogue/strategy-102.md#chauthorityvwap_simple_fixed) |
| 32 | [`Strategy32Optimized.cs`](Strategy32Optimized.cs) | the author's settings stand | 0.60 (0.60) | 0.09 / −0.24 (0.93 / 0.42) | $79 → $79 (0.82 → 0.82) | $10 → $10 (0.19 → 0.19) | 59 / 59 min | the same | `s1` ($12 a day, Sharpe 0.37); `s1b` ($21 a day, Sharpe 0.48) | [page](../catalogue/strategy-32.md#strategy32) |
| 3 | [`Strategy3Optimized.cs`](Strategy3Optimized.cs) | optimized (`s1b`) | 0.52 (-0.44) | 0.89 / 0.06 (0.10 / −0.52) | −$14 → $203 (−0.05 → 0.74) | −$83 → $46 (−0.52 → 0.31) | 88 / 88 min | the same | none | [page](../catalogue/strategy-3.md#strategy3) |
| 66 | [`Strategy66aOptimized.cs`](Strategy66aOptimized.cs) | optimized (`s2`) | 1.07 (0.53) | −0.06 / −0.22 (0.50 / 0.43) | $14 → $92 (0.47 → 0.92) | $6 → $51 (0.30 → 0.86) | 40 / 40 min | the same | none | [page](../catalogue/strategy-66.md#strategy66a) |
| 1 | [`Strategy1Optimized.cs`](Strategy1Optimized.cs) | optimized (`s1`) | 0.34 (-0.54) | 0.62 / −0.63 (0.00 / −0.80) | $30 → $168 (0.13 → 0.93) | −$75 → −$21 (−0.57 → −0.21) | 102 / 102 min | the same | `s1b` (−$13 a day, Sharpe −0.12) | [page](../catalogue/strategy-1.md#strategy1) |
| 81 | [`AutoStrategy93Optimized.cs`](AutoStrategy93Optimized.cs) | optimized (`s1`) | 1.05 (0.15) | 0.47 / 0.21 (0.45 / 0.55) | $33 → $126 (0.64 → 1.10) | $12 → $59 (0.56 → 1.01) | 18 / 18 min | the same | `s2` ($72 a day, Sharpe 1.16) | [page](../catalogue/strategy-81.md#autostrategy93) |
| 81 | [`AutoStrategy98Optimized.cs`](AutoStrategy98Optimized.cs) | optimized (`s1b`) | 1.08 (-0.22) | 0.25 / 0.16 (−0.59 / −0.10) | −$12 → $63 (−0.34 → 0.94) | −$6 → $23 (−0.26 → 0.67) | 22 / 22 min | the same | none | [page](../catalogue/strategy-81.md#autostrategy98) |
| 28 | [`Strategy28Optimized.cs`](Strategy28Optimized.cs) | the author's settings stand | 0.39 (0.39) | 0.54 / −0.43 (1.22 / −0.34) | $154 → $154 (0.95 → 0.95) | −$17 → −$17 (−0.22 → −0.22) | 45 / 45 min | the same | `s1b` ($53 a day, Sharpe 0.69); `s2` ($9 a day, Sharpe 0.11); `s1` ($15 a day, Sharpe 0.17) | [page](../catalogue/strategy-28.md#strategy28) |
| 75 | [`AutoStrategy77Optimized.cs`](AutoStrategy77Optimized.cs) | optimized (`s1`) | 1.37 (0.69) | 0.82 / 0.82 (0.82 / 1.33) | $89 → $128 (0.80 → 1.09) | $4 → $79 (0.35 → 1.26) | 18 / 18 min | `StdDevThreshold=13.2` | none | [page](../catalogue/strategy-75.md#autostrategy77) |
| 13 | [`Strategy13Optimized.cs`](Strategy13Optimized.cs) | optimized (`s2`) | 0.77 (0.56) | 0.61 / 0.22 (0.82 / 0.15) | $178 → $176 (0.78 → 0.75) | $16 → $49 (0.13 → 0.37) | 53 / 53 min | the same | none | [page](../catalogue/strategy-13.md#strategy13) |
| 60 | [`Strategy60Optimized.cs`](Strategy60Optimized.cs) | optimized (`s2`) | 0.97 (-0.03) | 0.32 / 0.02 (0.11 / 0.19) | $9 → $215 (0.06 → 1.14) | $15 → $75 (0.17 → 0.71) | 31 / 31 min | the same | none | [page](../catalogue/strategy-60.md#strategy60) |

## Each-tick variants: 19

The author's calculation mode, one base unit (one contract for most; a class that scales in holds more, its page says how many), studied with a simulator on the exported ticks (warm-up from 2025-11-21, scored NQ 2025-12-08 to 2026-11-25, ES to 2026-11-13;
the Strategy 67 classes end on 2026-11-13 on NQ too). Market and triggered stop orders fill at the next print's quote (buy at the ask, sell at the bid; Strategy 57: the quote 250 ms after the signal) plus one adverse tick, a limit order at its price once the market trades a tick through it;
$2.50 a contract and side. The score is the mean of the Sharpe ratios of the daily net result on NQ and ES. About one year of one market regime: weak evidence whatever the figures say. Of the seven classes with a score below zero, six (65, 65rev, 69v2, 78scalper2, 89, 105) have no tested setting that makes money on both markets; they lose less than the author's settings, and that is all.
*Author's* = the author's settings in the same simulation, without a limit on entries / with one entry a bar (some of the classes go in and out on nearly every tick of some bars when nothing limits them). *First / second half* = the delivered settings' own halves (they were chosen on both); the
column after it is the honest half: the same choice made on the first half alone, scored in the second. The last column compares the simulator with NinjaTrader's own Playback (NQ, 2026-10-19 to 10-30, one unit; Strategy 57: eight other set-ups with one entry a bar; some rows ran an earlier choice,
the page says so): entries within 3 seconds, exits within 3 seconds, gross results. The simulators read every print of the class's own market (the 67 classes see ES through the prints that change its price or quote). The tick history has gaps of about half an hour on 2026-06-11 and 2026-06-25.
The Strategy Analyzer cannot reproduce these figures: on historical bars the classes act once a bar. The micros were not simulated.

| Strategy | Class file | Bars NQ / ES | Entries a bar | Score (author's) | Mean (lowest) score over seven bar lengths | First / second half | First-half choice in the second half | Costs doubled | NQ a day (Sharpe; trades) | ES a day (Sharpe; trades) | Playback |
|---|---|---|---:|---|---|---|---:|---:|---|---|---|
| 67 | [`Strategy67min13OptimizedEachTick.cs`](Strategy67min13OptimizedEachTick.cs) | 13 / 13 min | no limit | 2.25 (−5.85 / −3.16) | n/a | 1.46 / 2.89 | n/a | 2.26 | $46 (4.49; 126) | no trades | 1 of 2 trades, 1 with the same exit (5 simulated); gross $200 against $500; **not confirmed** |
| 67 | [`Strategy67min17OptimizedEachTick.cs`](Strategy67min17OptimizedEachTick.cs) | 18 / 18 min | 1 | 1.59 (−0.95 / −1.14) | n/a | 1.83 / 1.58 | n/a | 1.50 | $28 (3.17; 66) | no trades | earlier settings: 1 of 7 trades, 1 with the same exit (10 simulated); gross $705 against $1,000; **not confirmed** |
| 69 | [`Strategy69aOptimizedEachTick.cs`](Strategy69aOptimizedEachTick.cs) | 61 / 61 min | 1 | 1.49 (−7.07 / 0.14) | 1.04 (0.37) | 2.28 / 0.92 | −1.39 | 1.19 | $283 (1.17; 407) | $171 (1.81; 388) | earlier settings: 26 of 26 trades, 25 with the same exit (27 simulated); gross −$510 against $3,460 |
| 42 | [`Strategy42_A_EnhancedOptimizedEachTick.cs`](Strategy42_A_EnhancedOptimizedEachTick.cs) | 55 / 55 min | 1 | 1.47 (0.18 / 0.14) | 1.13 (0.21) | 2.58 / 0.50 | −0.91 | 1.36 | $183 (1.53; 99) | $68 (1.42; 76) | earlier settings: 3 of 4 trades, 3 with the same exit (4 simulated); gross $975 against $875 |
| 67 | [`Strategy67min16OptimizedEachTick.cs`](Strategy67min16OptimizedEachTick.cs) | 18 / 18 min | 1 | 1.38 (−1.12 / −0.93) | n/a | 1.47 / 1.47 | n/a | 1.28 | $24 (2.76; 66) | no trades | earlier settings: 1 of 7 trades, 1 with the same exit (10 simulated); gross $705 against $1,000; **not confirmed** |
| 67 | [`Strategy67min14OptimizedEachTick.cs`](Strategy67min14OptimizedEachTick.cs) | 14 / 14 min | 1 | 1.16 (1.76 / 1.16) | n/a | 0.87 / 1.40 | n/a | 0.65 | $43 (2.32; 208) | no trades | 9 of 12 trades, 6 with the same exit (13 simulated); gross −$1,375 against $1,300 |
| 67 | [`Strategy67min15OptimizedEachTick.cs`](Strategy67min15OptimizedEachTick.cs) | 17 / 17 min | no limit | 0.99 (−0.07 / −0.14) | n/a | 1.08 / 1.14 | n/a | 0.90 | $27 (1.98; 93) | no trades | earlier settings: 0 of 2 trades, 0 with the same exit (7 simulated); gross $200 against $700; **not confirmed** |
| 69 | [`Strategy69OptimizedEachTick.cs`](Strategy69OptimizedEachTick.cs) | 58 / 58 min | 1 | 0.79 (−6.93 / −0.09) | 0.34 (−0.54) | 1.48 / 0.23 | −0.47 | 0.42 | $41 (0.20; 468) | $115 (1.38; 410) | earlier settings: 18 of 18 trades, 18 with the same exit (18 simulated); gross $12,780 against $12,765 |
| 42 | [`Strategy42_B_EnhancedOptimizedEachTick.cs`](Strategy42_B_EnhancedOptimizedEachTick.cs) | 51 / 51 min | no limit | 0.73 (0.48 / 0.48) | 0.91 (0.69) | 0.63 / 0.84 | −0.28 | 0.44 | $29 (0.37; 114) | $23 (1.09; 91) | earlier settings: 3 of 4 trades, 3 with the same exit (4 simulated); gross −$4,460 against −$4,455 |
| 67 | [`Strategy67min12OptimizedEachTick.cs`](Strategy67min12OptimizedEachTick.cs) | 15 / 15 min | no limit | 0.55 (−0.44 / −0.84) | n/a | 0.98 / 0.46 | n/a | 0.30 | $4 (1.10; 30) | no trades | earlier settings: 0 of 2 trades, 0 with the same exit (7 simulated); gross $200 against $700; **not confirmed** |
| 57 | [`Strategy57OptimizedEachTick.cs`](Strategy57OptimizedEachTick.cs) | 115 / 115 min | 1 | 0.51 (−3.62 / −1.75) | 0.45 (0.13) | −0.04 / 1.25 | −0.09 | 0.27 | $53 (1.43; 48) | −$5 (−0.42; 44) | 37 of 37 trades of 8 set-ups; entries 21 ticks worse |
| 89 | [`Strategy89_EnhancedOptimizedEachTick.cs`](Strategy89_EnhancedOptimizedEachTick.cs) | 60 / 60 min | 1 | 0.14 (−10.58 / −10.43) | −0.13 (−1.65) | 0.34 / −0.01 | 0.35 | −0.05 | $157 (0.95; 354) | −$44 (−0.68; 344) | earlier settings: 48 of 48 trades, 48 with the same exit (48 simulated); gross −$7,970 against −$8,955 |
| 103 | [`Strategy103TheDogOptimizedEachTick.cs`](Strategy103TheDogOptimizedEachTick.cs) | 84 / 84 min | no limit | −0.04 (−2.25 / −4.43) | 0.19 (−0.69) | 0.14 / −0.11 | −0.10 | −0.14 | −$246 (−0.17; 525) | $48 (0.08; 528) | earlier settings: 22 of 22 contracts, 20 with the same exit (22 simulated); gross $8,555 against $8,315 |
| 65 | [`Strategy65OptimizedEachTick.cs`](Strategy65OptimizedEachTick.cs) | 79 / 79 min | 1 | −0.71 (−5.42 / −3.01) | n/a | −1.13 / −0.23 | −0.23 | −1.57 | $79 (0.88; 835) | −$152 (−2.31; 1,171) | 40 of 40 trades, 28 with the same exit (41 simulated); gross $6,840 against $6,990 |
| 105 | [`Strategy105TheCatOptimizedEachTick.cs`](Strategy105TheCatOptimizedEachTick.cs) | 8 / 8 min | no limit | −1.04 (−3.64 / −4.93) | n/a (−1.04) | −0.41 / −1.41 | n/a | −1.06 | −$575 (−0.97; 42) | −$310 (−1.12; 42) | not tested (no trades in either) |
| 89 | [`Strategy89OptimizedEachTick.cs`](Strategy89OptimizedEachTick.cs) | 42 / 42 min | 2 | −1.47 (−29.66 / −29.61) | n/a | −2.23 / −0.93 | −2.07 | −1.81 | −$411 (−0.91; 4,223) | −$400 (−2.03; 4,105) | 148 of 164 trades, 136 with the same exit (164 simulated); gross −$24,905 against −$26,700 |
| 69 | [`Strategy69v2OptimizedEachTick.cs`](Strategy69v2OptimizedEachTick.cs) | 50 / 50 min | 1 | −1.62 (−4.74 / −3.08) | n/a | −1.05 / −1.96 | −1.96 | −2.62 | −$44 (−0.27; 965) | −$175 (−2.97; 780) | 9 of 9 trades, 7 with the same exit (9 simulated); gross $550 against $620 |
| 65 | [`Strategy65revOptimizedEachTick.cs`](Strategy65revOptimizedEachTick.cs) | 18 / 18 min | 1 | −1.68 (−5.35 / −3.66) | n/a | −1.49 / −1.86 | −3.31 | −3.15 | −$15 (−0.16; 1,654) | −$180 (−3.19; 1,634) | 62 of 69 trades, 40 with the same exit (74 simulated); gross $4,465 against $1,065 |
| 78 | [`Strategy78scalper2OptimizedEachTick.cs`](Strategy78scalper2OptimizedEachTick.cs) | 13 / 13 min | 2 | −2.23 (−6.59 / −14.65) | n/a | −2.24 / −2.48 | −2.46 | −2.27 | −$2,187 (−2.45; 19,153) | −$13,729 (−2.01; 70,762) | not compared |

## Choices made in this study without asking

- The unit of work is each of the author's open-source classes. They are worked in descending order of risk-adjusted profitability: the net Sharpe ratio after the strategy's publication in an earlier back-test study of this archive (best documented recipe of the class, at least 30 trades; the whole-window figure where the time since publication is too short). Strategy 57 is first. Classes that trade only on dates written into their code, and classes without a figure, come last.
- The reference set-up is the recipe the class's rank rests on where that is one of the author's published recipe rows; otherwise the author's most recent documented set-up (for a class of the forward-test package, its 2026 deployment). It is applied unchanged to NQ and to ES; tick, point and currency distances on ES are scaled to about one fifth of NQ's in the search, as in the replica study. A recipe documented on another market is carried to NQ and ES at its bar period, and its entry says how distances were converted.
- Where the author's published session can be expressed only through clock times that became settings here, the study uses that session (times converted to US Central) as its reference and searches around it; the comparison with the author's class is made at the class's own defaults.
- The ten best-ranked classes get the largest search budget and the widest range of bar periods. Strategy 57, the best-ranked class, got a wider first search set by hand: fifteen bar periods (its entries depend on the bar period more than on any setting) and stop and target distances that a position can reach before the session close, next to the author's 10000-tick values.
- Every run fills on one-minute data or on the bars themselves. Where the author's published tests used one-tick fills, the class's page says so; the data source has tick history from late November 2025 only, and a tick-fill run makes no trades before that.
- The sixty best-ranked classes get a second grid after their first: settings whose first choice sits on the edge of the first grid get values beyond it, settings chosen inside their list are refined around the choice, bar periods likewise; the first grid's sets count as earlier trials. Strategies 57 and 3 got theirs by hand, with a written design before any run. The decision is made on all candidates together.
- Every search, final and reference run has NinjaTrader's own slippage setting at 0; costs are charged afterwards by the study's cost model. A class's own slippage default (1 or 2 ticks in some of the author's classes) is left as it is in the class file but is not used in the study.
- Two variants for each-tick classes was decided by the owner of this archive (2026-11-29). Chosen here without asking: the bar-close variant keeps the name `<Class>Optimized` and differs from the study copy in one line (`Calculate.OnBarClose`); the each-tick variant is named `<Class>OptimizedEachTick`, is searched on the exported tick history (bid, ask and last of every trade) with a simulator whose port of the class is checked against NinjaTrader's own trades, gets a setting for the number of entries a bar may have, and is checked in NinjaTrader's Playback.
- One candidate is delivered for all four markets: the one with the highest score over NQ, MNQ, ES and MES together among those the holding rule allows, when it beats the author's reference set-up on that score. Until 2026-11-29 23:00 the score of the choice was the mean over NQ and ES only; it was changed after the first twelve classes had been seen, because all four markets are to be traded (it changed four of the twelve: 32 and 28 now keep the author's settings, 3 and 1 get another candidate). For about an hour that evening each index got its own best candidate; that was withdrawn, because chosen on one half of the history it did no better on the other half than the one choice for all markets (mean score 0.33 to 0.38 against 0.37 for the twelve classes of this folder; switching candidates helped in fewer than half of the cases).
- All decisions made without asking, with their dates: [DECISIONS.md](DECISIONS.md).
- A class that sizes its own orders is studied with one base unit; the ratio between the legs of a pair, scale-in ladders and partial exits are not changed.
- Classes that trade a mini against its micro are studied on NQ and ES only (the micro is their second leg).
- Classes that add a data series are compared on Standard fills (NinjaTrader refuses the one-minute fill resolution for them).
- A class whose documented set-up gives fewer than 20 trades on NQ is compared with the author's class on ES instead.
- The search budget is larger for the 30 best-ranked classes than for the others.
- The spec of each class (reference set-up, settings exposed, grids) was drafted and independently reviewed by delegated sessions and then checked by program (token comparison, validator, compile, trade-list comparison).
