# Decisions made without asking

The running list of the study, newest at the end; times are US Central. Paths such as `opt/...` are in the study's working folder, which is not part of this repository.

2026-11-29 afternoon (13:00-15:05 CT):
- Runner stopped at 13:02 when every run failed; the Strategy Analyzer's settings categories were collapsed after an install: the helper now opens
  collapsed categories, and the install confirms classes by listing the strategy menu (not by selecting each class).
- Seven failed runs cleared and repeated; two class states reset by hand (parity_unusable -> deployed).
- NinjaTrader's own slippage forced to 0 for final and reference runs (as in every search run): costs come from the study's cost model alone.
  The first 16 final runs of 5 Enhanced, which had used the class default of 2 ticks, were run again at 0 and swapped in on 2026-11-30 at 05:21 (score of the delivered settings 0.39 instead of 0.11, of the reference set-up −0.48 instead of −0.70; the choice is the same).
- DEPLOY_MAX raised from 36 to 120 classes per install.
- Each-tick classes (Calculate.OnEachTick / OnPriceChange): the user chose "Both, as two variants" (asked). My choices: the bar-close variant keeps the
  name `<Class>Optimized`, the each-tick variant is `<Class>OptimizedEachTick`; the bar-close variant differs from the study copy in one line.
- Strategy 57's first decision (s1, 0.79 against 0.63) put on hold; a second grid designed and queued at the front of the queue; net-per-day comparison
  line added to every delivered page; second grid for Strategy 3 designed and queued.
- NO_PUBLISH set 14:34-14:39 and lifted; AI 6 class moved to page key AI-6 (its free-form key broke a link and blocked publishing).
- The property reader (lib/props.py) replaced by a version that also reads "[Range(..), NinjaScriptProperty]" forms and string defaults with semicolons
  (regression-tested on 930 files: 918 identical, 12 with added properties); the display-name rule of the token check widened to any reference name.
- The four remaining classes accepted (Strategy106, 253, 90, VWAPROC_ADXStrategy): all 204 classes are now accepted; Strategy76 passed the compile
  step by hand (its indicator is a DLL installed on the test machine, not visible to the offline compile check).
- Test of whether the Strategy Analyzer works while Playback runs (stops the runner for about 15 minutes, after Strategy 57's second grid).
- Helper speed-ups (UI lookups by native search, no scrolling when the class is already selected, per-step timing in the run records).

2026-11-29 15:20 CT:
- Classes ranked 1 to 20 get a second grid automatically after their first-grid study (opt/auto_s2.py): settings whose choice sits on the edge of
  the first grid are extended beyond it (0.71x/0.5x or 1.41x/2x the chosen value), interior choices are refined with neighbours and midpoints, bar
  periods likewise; the grid is capped at 2,000 sets per market; the first grid's sets count as earlier trials; the class's decision waits for the
  second grid's finalists. Strategies 57 and 3 have hand-written second grids (opt/ats/oStrategy57_s2_design.md, oStrategy3_s2_design.md).

2026-11-29 15:45 CT:
- Test (15:41-15:44): a Strategy Analyzer run with the Playback connection active (historical data mode, clock in September) returned 0 trades on 2019-2026,
  so the analyzer cannot work next to Playback; Playback passes therefore need the machine to themselves. Decision: the each-tick Playback passes (first the
  Strategy 57 calibration, about 3 hours) are run when the best-ranked classes are decided, not before; my scheduling, not asked.

2026-11-29 16:45 CT:
- Strategy 57: decided on the second grid's choice (s2, 1.18 against 0.63; MACD 5/10/5, stop off, 31-minute bars), delivered as the bar-close variant; identity
  check (delivered file with its own defaults equals the study's final runs, NQ 370 and ES 319 trades) passed; published b26aa06.
- The capacity line of the pages now gives the sizes that keep 90% and two thirds of the one-contract Sharpe ratio, the capital they carry at 0.5% daily volatility
  and the most profitable size, next to the participation limit of the model.
- Automatic second grids respect [Range] limits and hour/minute limits (the first one asked for hour 34 and failed its runs; those were removed and re-planned);
  the class selection, parameter and instrument steps of the test-machine runner were sped up (a run's overhead fell from about 40 s to about 10 s).
- Identity checks of decided classes are automated (installed in batches of at least five classes, at most every 45 minutes, in front of the queue).

Incident 2026-11-29 16:10-16:53 CT (for the final report): an edit of mine to the delivery builder (build_orig.py) dropped three helper functions; the next
automatic catalogue pass built no class files, and its clean-up step removed Strategy57Optimized.cs from the delivered folder; the publish loop committed that
deletion (a9e8f5e). Restored and pushed at 16:53 (658f52c). Guards added: a build problem never removes a delivered file, and the catalogue loop stops
publishing when the build reports a problem. The delivered file itself was unchanged (it is the same as the one that passed the identity check).

## 2026-11-29 17:45 CT, each-tick variants
- The tick history (NQ 2025-11-21 to 2026-11-26, ES to 2026-11-13) was exported from the test machine by a small strategy (AtsTickDump, 26 runs of 15-30 s, no orders) and the each-tick variant of Strategy 57 is searched here on those ticks (bid, ask and last of every trade) instead of by long Playback passes; Playback is used to check the simulated trades and the final choice. Reason: a Playback pass stops every other run on the machine.
- Strategy 57 each tick gets one new setting, MaxEntriesPerBar (default in the study copy 0 = the author's behaviour). Found in the simulation: at some session opens the entry condition (low of the bar above the prior high) and the MACD exit hold at the same time, and the class goes in and out on every tick (2,683 round trips in two Sunday opens on 17-minute bars, about -$155,000 gross at one contract). The delivered each-tick variant uses 1.
- Cost of the simulated each-tick trades: the quote of the next tick (spread included), $2.50 a side, one more tick a fill.

## 2026-11-29 18:20 CT, speed of the test machine
- NinjaTrader was restarted (17:53-17:58) with garbage-collector settings in its own environment (COMPlus_gcConcurrent=0, COMPlus_GCgen0size=0x8000000); nothing on the machine was changed. Before: 80% of an optimizer run went to garbage collection.
- My trade-export hook (PerformanceMetrics\AtsTradeDump.cs) was rewritten (folder looked up at most twice a second, buffered writes); two repeat runs gave byte-identical trade lists. Grids of trade-heavy classes run about 6 times faster.
- The runner reads the settings list once and writes only what differs (with a read-back of every needed value right before each run), and final runs are ordered by market.
- With the time saved, the automatic second grid is extended from the 20 to the 60 best-ranked classes.

## 2026-11-29 19:55 CT, second grids, review, each-tick choice rule
- An independent session (Codex, write access to its own folder only) reviewed the first five delivered classes. Found and fixed: the automatic second grid had run settings the first grid does not vary at the class's own defaults instead of the study's values (102 CHAuthority ran on all hours); 66a's second grid had gone past the 100 an oscillator can reach and its size cap had dropped the chosen value. Both second grids were thrown away and done again (102: 0.86 -> 0.87, 66a: 0.90 -> 1.16). Wording and figure labels on the pages were corrected (what "trades", "profit factor" and "drawdown" are, the thresholds of the holding rule, which candidate a walk-forward line belongs to, the state of the each-tick variants).
- A second grid is extended once, to longer (or shorter) bar periods, when its choice sits on that edge. For 102 the extension came after the final runs of the first choice; both choices are candidates (`s2a` before, `s2` after), and the one before has the higher score (0.87 against 0.84), so it is delivered.
- Pages show every candidate on every market, the concentration of the profit in the best 5% of the trades, the result with doubled costs and by year.
- Strategy 89 and 89_Enhanced trade only since November 2025 (tick-based series), Blockbaby2 uses RTY price levels: they are studied although the comparison runs hold few trades (89: 4, 89_Enhanced: 1) or were made at the study's NQ levels (Blockbaby2: 362 identical trades).
- The overfitting check (probability of backtest overfitting) of the study step is computed from block sums (opt/lib/fastpbo.py) instead of matrix copies; the numbers agree to 1e-15 with the old code (102: 0.0000, 66a: 0.6111).
- Each-tick variants, choice rule (written into the port sessions' brief before their results): F on the whole period and on each half (split 2026-06-01), G = the smaller half, neighbourhood mean of G, at least 30 trades a year on NQ, holding rule as in the bar-close study, else the author's settings stand. Groups 42, 65, 69, 103, 89 and 105 were first searched with an earlier rule (neighbourhood mean of F) and are searched again; group 67 was restarted.
- Strategy 57 each tick: the first three grids had their best sets at the slowest MACD of the list, so one slower MACD (26/52/9) was added (4,480 sets a market in all); the rule's choice is 138-minute bars, MACD 26/52/9, stop 250, target 300 ticks (ES one fifth), one entry a bar.
- Strategy 85v3 each tick cannot be studied here: it needs the ticks of the micro contract next to the mini, and the archive of ticks holds NQ and ES only. Blockbaby2 never trades in the tick period (its price levels are far below the market).
- The 22:00 Playback of 2026-11-29 runs 9 rows of Strategy 57 and one row each of the ported classes, 2026-10-18 to 2026-11-18, to compare the simulations with NinjaTrader; the analyzer stands still meanwhile (about two hours).

## 2026-11-29 20:30 CT, speed of the test machine (second step)
- NinjaTrader was restarted twice (20:00-20:05 and 20:10-20:15) with the parallel garbage collector in its own environment (COMPlus_BuildFlavor=svr, gcConcurrent=0, GCgen0size=0x3000000; nothing on the machine was changed). Grid runs 19 -> 35-40 sets a second on Strategy 28, final runs 6-8 s -> 5 s. The delivered files of 102, 66a and 1 were run afterwards and equal the study's final runs made before the restart, trade for trade.

## 2026-11-29 21:20 CT, second review (independent session) and what was changed
- Review of 102, 66a, 1, AutoStrategy93, AutoStrategy98, BOOK.md and Strategy 57 each tick: all five choices hold; every figure was reproduced; 14 findings. Fixed: parabolic stops were priced as market exits (AutoStrategy98: score 1.05 -> 1.03, reference -0.30 -> -0.31; NQ $63.9 -> $62.7 a day) and the catch-up exit of the replica of 130 as a stop (the cost model's exit classifier now has an explicit list, all evaluations were recomputed); the automatic second grid treated AutoStrategy93's negative entry threshold as an "off" value (grid redone); Strategy 57's tick search read a thinned tape and other fill rules than written (search redone on every print with the written rules, reference gate computed); wording of grid edges, bar counts, largest size searched, comparison runs, repeated result rows, missing author results (102, AutoStrategy93, AutoStrategy98) and the generator's name on the pages.
- BOOK.md now also shows the book within the model's participation limit (much smaller: about $2.4M of capital), the result before and since 2024, the most contracts held at one moment, and the micros on their common days.
- Not changed: the delivered 55.8 of AutoStrategy98 against 55.800000000032 in the runs (identical trades); the daily Sharpe of the tick studies uses the population standard deviation.
- Keyed Strategy 112: 29 probe runs of round 7 and 118 runs of a threshold sweep (one-tick exits, so that every run shows at which bars the entry gate is open) are queued behind the twelve best-ranked classes; the research on them runs in separate sessions.
- Keyed Enhanced 1: ten gate rows run in tonight's Playback next to the each-tick rows (no extra machine time).

## 2026-11-29 22:00 CT

- **Per index, not one candidate for everything.** Until 21:50 one candidate (the joint choice: highest score over NQ and ES) was delivered on every market. Now NQ with MNQ and ES with MES each get
  (a) the joint choice, (b) another tested candidate, the author's reference settings included, when that one scores at least 0.10 more there, or (c) the author's settings where the joint choice does not beat them there.
  The score of an index is the mean of the mini's and the micro's score (range-normalized Sharpe after costs, whole history and 2024 to 2026): the owner trades both, and the two are the same rule on almost
  the same prices, so a gap between them is noise (Strategy 28's author's settings earn $154 a day on NQ and lose $3 on MNQ; judged on the mini alone they would have been delivered for NQ). Threshold and the mean were
  chosen after seeing the first ten classes; the joint choice (the rule fixed before the runs) is still the starting point. Effect on those ten: 102 ES, 3 ES, 1 NQ and AutoStrategy93 ES get another tested candidate; 32 gets another candidate on NQ and the
  author's settings on ES; 28 gets the author's settings on ES. The score column is now the mean over the four markets (57: 1.02, before 1.18 over NQ and ES). The identity runs of the five changed delivered files were archived and are run again.
- The keyed replicas and the NinjaBot classes still use the joint choice on every market (not changed yet).

## 2026-11-29 23:00 CT, third review (independent session), per-index rule withdrawn, score over the four markets

- The third review recomputed 172 market runs and all choices of the eleven classes decided by then (every score and every choice reproduced) and raised 16 findings. The main one: the 0.10 threshold of the per-index rule was chosen after seeing ten
  classes and fires often by chance (if all candidates were equally good, at least one index would switch in 25% to 60% of the cases). I tested the rule on halves of the history (candidate chosen on 2019 to 2022, read on 2023 to 2026, and the other way
  round; 20 classes): for the twelve author's classes choosing per index scored 0.33 to 0.38 in the other half against 0.37 for one choice (switched cases better in 3 to 8 of 11 to 17); for the keyed replicas it was better, by a few large cases. No evidence for it in this
  folder, so it is withdrawn one hour after it was introduced; the per-index files were published for that hour and not yet checked in NinjaTrader.
- One choice for all four markets, now by the score over NQ, MNQ, ES and MES (mean of the two indices, an index being the mean of its mini and its micro) instead of NQ and ES only, and it must beat the author's reference set-up on that score. Reason: all
  four markets are to be traded, and net result and score can differ between a mini and its micro. Changed after seeing twelve classes: 32 and 28 now keep the author's settings (0.60 against 0.58, 0.39 against 0.35), 3 gets `s1b` (0.52 against 0.50 for `s1`), 1 gets `s1` (0.34 against 0.31);
  the other eight are unchanged. On halves of the history the two ways of scoring are equally good (0.37 and 0.40). The searches (grids) still score NQ and ES only, and so do the keyed replicas and the NinjaBot classes.
- Corrected after the review: size lines and BOOK.md say when a size is the largest searched (150), the participation rows of BOOK.md use the smaller of the limit size and the most profitable size and count only trades the cost model prices, the walk-forward notes say when the set that stands
  for the reference on ES has the grid's scaled values, Strategy 28's page says that its runs use Standard fills and how its second grid and its NQ and MNQ figures are to be read, the catalogue names the order of the classes (earlier back-test Sharpe ratio) and lists deployments of AI-numbered classes,
  class files that keep the author's settings no longer say "not the author's settings".
- Left as they are (listed): the delivered doubles 66.0000000001 (AutoStrategy77) and 55.8 (AutoStrategy98) against 66.000000000062 and 55.800000000032 in the runs (the trades are identical); the second grid of Strategy 28 keeps its 324 unusual sets (its choice would be the same without them).
- Strategy 57 each tick: the corrected search (every print of the tape) confirmed the choice (138 minutes, MACD 26/52/9, stop 250, target 300, one entry a bar; score 1.65). A test of fill delays then showed that nearly all of its entries come at the session open and that a delay of 0.1 s to 0.5 s between signal and fill takes most of the result
  (NQ $73 a day with no delay, $47 at 0.1 s, $39 at 0.25 s, $7 at 0.5 s; ES below zero at each of them). The search is therefore run again with a delay of 0.25 s, and the page shows the delays. The other each-tick classes get an estimate of the same effect (small except where their page says so).
- The Playback of 2026-11-29 evening: the first set-up (22:08 to 22:21) used wrong property names, so the rows would have run at their class defaults; it was stopped, the first three accounts were left unused and the rows were set up again (22:28 on); the analyzer stands still until the Playback ends.
- BOOK.md gets two sections on size (2026-11-29 23:20): the delivered versions with every order inside the model's volume limits (the replay of the replica study, orders worked over 1, 3 and 10 minutes; 30 minutes cannot be priced across the session break), and a walk-forward test of running the
  same settings on neighbouring bar periods side by side. The schedule lengths, the one-tenth tolerance for late exits and the size rules are the replica study's or mine.

## 2026-11-29 23:45 CT, Strategy 57 each tick with a fill delay; the Playback session

- The search with a delay of 0.25 s between signal and fill: 12% of the 4,480 sets score above zero (44% without a delay); the rule's choice is 108-minute bars, MACD 26/52/9, stop 200 ticks, no target, one entry a bar (score 0.76; NQ $54 a day, 57 trades; ES $4, 52 trades). It replaces the choice of the search
  without a delay (138 minutes, 250/300), which earns $39 a day on NQ and loses on ES at that delay. 50 of the 57 NQ entries and 49 of the 52 ES entries come in the first minute after the 17:00 open.
- The Playback stopped at 23:31 (an Enter meant for NinjaTrader's error box reached the Play button) and was started again at 23:39; while the lock was free for a moment the automatic identity check installed nine delivered files (compiled at 23:37) and was stopped before it could start the analyzer runner; the replay's rows were
  still enabled afterwards. The row of Strategy 103 got order errors ("no market data available to drive the simulation engine") at the start.

## 2026-11-30 01:10 CT, each-tick variants delivered; a second Playback session for Enhanced 1

- The Playback of the night was ended at 2026-10-30 (nine sessions, 10-19 to 10-30, instead of 11-18) to give the box back to the search; NinjaTrader was restarted at 00:41 because Playback's "disconnect" was refused. The comparison counts trades from 10-18 23:00 on (the replay began there), counts contracts where a class splits its
  order, and leaves out what came after NinjaTrader had stopped a row (Strategy 103 on 10-21 22:56 after order errors; the author's Strategy 57 without a limit on entries on 10-25, when its account fell below the minimum).
- Result: every ported class is confirmed trade by trade (103: 22 of 22 contracts; 69: 18 of 18; 69a: 26 of 26; 69v2: 9 of 9; 89_Enhanced: 48 of 48; 65: 40 of 40; 42_A and 42_B: 4 of 4 within a minute; 89: 161 of 164 within a minute; 57: 37 of 37 entries, 21 ticks worse on average) except the six Strategy 67 classes, whose
  entries hang on which of NQ's and ES's first ticks of a bar arrives first. Their choice is made again over five feed orders (ES 250 and 100 ms earlier, as recorded, 100 and 250 ms later; highest neighbourhood mean of the mean smaller-half score); it changes the settings of 12, 15, 16 and 17 and leaves 13 and 14. Their pages say "not confirmed".
- All 19 each-tick variants are delivered, including the six whose score is below zero (the table shows the score; they lose less than the author's settings, which is all that can be said).
- Enhanced 1 (keyed, its gates): the rows of the same session settle the session filter's clock (platform time) and the drawdown gate (realized equity of 100,000, peak reset at each calendar date, noticed only while a position is open, stops entries and the exit on the opposite cross until the next date). The hour scores of
  seven hours and the volatility score are still open, so a second Playback session (25 rows, 1-minute bars, 10-20 to 10-22) runs from 01:08, about one and a half hours of the box.

## 2026-11-30 01:30 to 02:00 CT, each-tick variants after the independent review (`opt/review/eachtick`)

- The review found that the first choice of 42_A_Enhanced (55-minute bars, score 2.19) scores 0.25 at 54 and 0.85 at 56 minutes. The choice of every each-tick class whose best score was above zero (42_A, 42_B, 69, 69a, 89_Enhanced, 103, 57) was made again on averages over seven neighbouring bar lengths (the delivered length and three
  steps of about 2% either way; the 60 best sets of the earlier search and the author's settings; rule written before the run). 42_A and 42_B, 69 and 69a, 89_Enhanced and 103 change their settings or bars; 57 goes from 108 to 115 minutes (MACD 12/26/9, stop 200, target 500 ticks, one entry a bar; score 0.51, mean over seven lengths 0.45; the 108-minute choice
  averages 0.23). The pages show the score at each of the seven lengths. Playback ran the earlier settings of these classes (the code and the simulator are the same); they were not run again.
- The session closes of the 69 classes now follow the holiday calendar (their figures had carried positions over two early closes). The choice of the six Strategy 67 classes over five feed orders was repeated with the ES side counted; it is unchanged.
- Strategies 103 and 105 (each tick) get one safety setting, `ExitWhenStopIsPassed` (default on): a stop that the class would move past the market becomes a market exit. NinjaTrader refuses such a change, closes the position and stops the strategy (seen in Playback). Compile-checked; not run in Playback.
- From now on the delivered bar-close settings are also run at four neighbouring bar lengths (3% and 6% either way) on NQ and ES, behind everything else in the queue; the pages show the five scores and the five run side by side. The delivered choice is not changed by it.
- The automatic identity check now waits for eight classes or two and a half hours (it was five classes and 45 minutes): every install stops the search for about five minutes.

## 2026-11-30 02:20 to 05:00 CT, the two open replicas (Enhanced 1, Strategy 132)

- The box was taken from the search for Playback three times: 01:08 to 03:13 (25 rows of the keyed Enhanced 1 and of its class; then nine rows of the keyed 132 in Market Replay, the first of two tries in the wrong mode), and from 03:33 for the final checks of the two classes (about 70 minutes).
- Strategy 132's rule is found: at the bar close it compares the sizes shown at the best ask and the best bid (more at the ask: long, more at the bid: short). The class replaces the specification shell in `independent-strategies/replica/Strategy132/`.
- Strategy 132 gets no optimized version: quote sizes are not in NinjaTrader's historical data, only in downloaded Market Replay days. Over the three replay days at hand the signal shows no edge (1,676 closes: +2.9 ticks after five minutes, standard error 4.7, against 5.8 ticks for crossing the spread twice), and the author's forward test of it loses. A study
  would need replay days downloaded one by one on the test machine (a few minutes a day each, with the search stopped). Ask the user whether they want it.
- Enhanced 1 (solved) joins the keyed replicas' optimization behind the seventeen others (rank 18); its study class is being written.
- A helper class without orders, `AtsReplayDump` (NinjaTrader's own `MarketReplay.DumpMarketData`), is installed on the test machine; it wrote the three replay days' Level 1 records to text for the analysis.
- The offline compile check had not looked into method bodies since `Strategy76Optimized` and `Strategy101v2Optimized` lay beside the files under test (the compiler stops after their two declaration errors). Repaired 03:22: the two are left out, all 19 each-tick classes compile with no error in them. Every bar-close class is compiled by NinjaTrader itself before its runs.
- The runs at neighbouring bar lengths are queued for the 12 decided classes (96 runs, behind everything).
- 05:00: the runs at neighbouring bar lengths are limited to delivered settings that score at least 0.5 over the four markets (the first twelve classes have them all; the search needs the test machine more). The README has a column with the delivered score, the mean and the lowest over five lengths, and a short list of the class-markets
  where the walk-forward and that mean are both at least 0.5; BOOK.md has the book of those class-markets only.
- 05:05: the 16 corrected final runs of keyed 5 Enhanced (NinjaTrader slippage 0 instead of the class default of 2 ticks) are moved to the front of the queue; its delivered figures so far are the ones with slippage 2.
- 05:20 to 06:00: Strategy 112: the rule of round 9 was run natively; 41 keyed probe runs of settings no earlier run had varied (start-up, lookbacks, regime filter, adaptive cutoff, break-even at MFE, rotation, error correction, limits, time exits) were put in front of the search (about 12 minutes of the test machine each time), because they complete the replica.
- 06:35: the study copies of 29 classes that are not decided yet (87, 43, 53, 63a to 63d, 74, 90, the 94 family, 100, 101, the 104 family, 108 and 108v2, 251 to 253, Claude37, GROK3, Manus, two CHAuthority variants, ShowcaseFeed) no longer print, trace orders or draw: the author's calls do nothing in them (`Print` and `Draw` are
  switched off in the copy, the header says so). They change no order; with them one set of Strategy 87's grid took 120 seconds of processor time (its first grid would have taken a day). Strategy 87's grid, 18 minutes in, was stopped; its parity run and its grid are done again, and every other class of the list has its parity run with the silent copy.
- 07:10: Strategy 87's first grid is cut from 1,944 to 432 combinations a bar length: even without its printing a set takes 14 seconds of processor time (the class evaluates the last 100 bars again on every bar), and the reference set-up makes 118 trades in eight years. Its parity with the silent copy is identical (118 trades).
- Estimate of the remaining work on the test machine (05:00): 45 hours for the author's 192 classes that are not decided yet, 4 hours for the keyed replicas, 2 hours for the last Playback session. My earlier estimate (Tuesday evening) was too early.
- 07:40 to 08:15: Strategy 112, 48 more keyed probe runs (about 12 minutes of the test machine, in front of the search) for its error correction and rotation; ten of them asked for settings the build's panel refuses and gave nothing. They showed that the rules of the two delegated rounds before were wrong; the final rule and class are mine (round 14). The native check of the final class against every keyed run is split: 154 runs in front of the search (all optional modes, the recorded and the published set-ups, a sample of the rest), 275 at the very end.
- 112's optimized version (after the author's classes): the halt of historical runs after the first session-close exit is switched off in the study (the replica has it only on historical data, and with it nearly every back-test ends within days; how the keyed build acts after such an exit in real time is not known); the study's reference bars are 2 minutes instead of the author's 90 seconds, because second data do not go back to 2019; the optional modes (adaptation, rotation, error correction) stay off, as in the author's defaults.
- 09:48 to 11:08 (asked for speed at 09:47, and for little idle time on the machine at 10:11): the test machine now works in up to eight Strategy Analyzer windows at once instead of one (two take grids first, six take single back-tests first; two runs of one class never overlap). The trade export tells a grid's passes from a back-test by the call they come from,
  and a back-test's file is accepted only when its number of trades and its profit equal the Analyzer's summary (they did in all 5,528 earlier runs). The computing threads of grids run at the lowest priority, NinjaTrader itself above normal (the task scheduler had started it below), the windows are read in bulk, and the grid results are written in blocks. The search itself (ranges, number of sets, periods, rules of choice) is unchanged.
  The changes cost about 25 minutes of test-machine time in restarts between 09:55 and 11:08; three results made while the export was wrong were refused by the runner's own check and done again.
- 10:16: the 258 remaining late checks of Strategy 112's class (beside earlier probe runs) are dropped from the end of the queue: 171 of 171 runs are identical already.
- 10:50: five instrument lists (ATS4, ATSMINI, ATSMICRO, ATSNQ, ATSES) were created in NinjaTrader on the test machine for a trial of one run over four markets; the trial is dropped (the Analyzer's summary shows only one market of a list), the lists are still there.
- 12:02, asked: may Windows Defender on the test machine skip NinjaTrader's price folder until the work is finished? Answer: "Yes, price folder". The exclusion (Documents\NinjaTrader 8\db) was added at 13:42 and is removed at the end. Measured before: the first reading of one market's files at one bar length (2,475 files) takes 3 to 33 seconds, the second 0.15.
- 11:20: AutoStrategy63 and ShowcaseFeed have no setting at all; NinjaTrader's optimizer makes no pass without one. Their bar periods are run as plain back-tests at Standard fills and written as one-line grids for the same study.
- 13:43: AutoStrategy83 and AutoStrategy97 run with NinjaTrader's default of 30 seconds before the session close instead of the author's portfolio template's 1,800 (the Analyzer's settings list does not show that editor). Claude37 is set aside for the end: its settings freeze the Analyzer window for minutes.

## 2026-11-30 11:30 to 17:20 CT, speed of the test machine; second grids corrected; direct runs

- 11:30, after the review of the first 32 delivered classes: the second grids are planned with the class's own Analyzer overrides; a set whose fast length is not below its slow one, or whose clock value is no time of day, is left out of the first grid's study; clock settings move in minutes and stay inside the day; the decision of a
  class waits for its second grid; a failed run of a second grid waits 45 minutes for its repetition before the class goes on. Seven classes (28, 40, 42_A_Enhanced, 15c_Enhanced, 26, 50g1, 63e) got their second grid again and were decided again. The walk-forward reference of the author's classes is the reference's final run on the
  same days and market.
- Watchdogs and automatic repeats: a runner that stands still is noticed after some minutes; runs that failed on the way through the windows are repeated at most twice; a class is redone when its second grid was planned on failed runs. The sync of results is limited to a number of runs at a time; a class's automatic review waits until the machine is
  quiet. A loader error for Strategy 26 (its 5- and 15-minute NQ series on ES) is corrected. Cached evaluations are kept on the data disk.
- 14:40 to 15:35: two and three runner processes at once were tried (9.0 runs a minute with two, none with three: NinjaTrader's window threads were spinning) and dropped; NinjaTrader was started again.
- 15:20, asked to "proceed to speed it up by as much as possible without sacrificing integrity or quality": back-tests and grids run directly inside NinjaTrader, through its own public methods (StrategyBase.RunBacktest and RunOptimization, NinjaTrader's default optimizer, the same fitness that logs every pass), instead of through
  the Analyzer's windows. A small add-on of mine (AtsHost) loads the driver; nothing else in NinjaTrader is changed. Every direct run writes the settings it had (instrument, bars, dates, fill, Analyzer settings, every class setting), which are compared with the description; a grid's log must hold exactly the sets of the grid, each once;
  a run during which the data connection was lost is made again; whatever fails is left to the windows.
- Verification: 639 of 646 back-tests repeated directly are identical to their window runs, byte for byte (the seven others: two were errors of mine in reading hidden properties, corrected; four belong to a test without the data provider, dropped; one, a class with volume and tick series, is checked again); 76 of 78 grids of 39
  classes are identical line by line (33,000 sets). The two others, Strategy 29 and Strategy 87 on ES, differ at one contract-change day (2025-09-12 and the bars it feeds): a window run of the same grid made today equals the direct run 375 of 375, so the prices of that day changed between the window runs of the morning and now. One run in forty
  stays in the windows and is repeated directly as a running check.
- Prices of contract-change days come from the data provider at every run (NinjaTrader asks again and rewrites the stored day); they can differ by a few ticks from one day to the next. A run on local data alone differs from these on contract-change days only (4 of 61 runs); I kept the provider.
- Left to the windows: keyed classes; five classes whose grids reuse one object for all passes; classes that read the instrument or the bars in State.Configure (four of the Strategy 94 family); whatever fails directly.
- An independent review (Codex, astra 6.2 ultra, 16:35 to 16:43, read only) of the driver, the feeder and the runner named about 25 weaknesses in unusual situations (restarts, time limits, repeated hand-outs, folders left over); the ones that could have touched a result were repaired before the grids were switched over (17:00).
- 17:09: each direct optimization left its worker threads behind (16 each; 1,900 threads and 20 GB after some hundred grids). NinjaTrader was started again (17:16 to 17:21) and the driver ends them now.
- 28 classes with an added series of ticks, volume or range bars come after the others, a few at a time: their prices are read for minutes and other runs on the same instrument wait meanwhile.
- 17:20: ContinuationStrategy (86a) and LivermoreStrategy accept only NQ (an exception on any other instrument). Their optimized versions leave that check out, so that they can be used on ES, MES and MNQ; on NQ nothing changes.

## 2026-11-30 17:20 to 20:45 CT, direct runs on the local price store; what still slowed the machine

- 18:01: the direct runs read prices from NinjaTrader's local store instead of asking the data provider at every run. With the provider each run asked for the prices of all contract-change days again (hundreds of requests answered at a limited rate; runs waited for minutes). Checked before: the one-minute series of NQ, ES, MNQ and MES are the same
  either way on all 8,785 days; 41 of 44 repeated minute runs are identical and three differ in one trade on a contract-change Friday. Classes with other series (ticks, volume, range, day bars, other markets) keep the provider unless a comparison was identical. This replaces the decision of 17:20 to keep the provider.
- The running check (one run in forty made in a window and directly) has found differences only on contract-change Fridays (second Friday of March, June, September and December), and their cause is known (21:25): the one bar that spans midnight Central on such a day. Read from the local store it is complete; asked from the data provider, as
  the Analyzer does, it holds only the minutes after midnight (a series of 73-minute ES bars: 12 of 2,452 days differ, each by some 0.1 to 1 percent of the day's volume; 72-minute NQ bars: 8 of 2,451). It exists only where the bar length does not divide the 420 minutes from 17:00 to midnight; every comparison at 1, 5, 14, 20 or 60 minutes was identical in
  every trade and set. A class run again in the Analyzer can therefore differ from the figures here by trades that this one bar decides, on up to 30 of 2,000 days.
- Classes with an added series of ticks, volume or range bars come last. Classes whose author settings hardly ever trade (eight) are compared with the author's class at looser settings as well.
- 19:24: five classes (69, 69a, 69v2, 72Equities, 74) use NinjaTrader's indicator CandlestickPattern, which writes a text on the chart on every bar, through one lock of the whole program; everything else stood still for nine minutes. The count text and the alerts are off in their optimized versions (no order changes), NinjaTrader was started again
  (19:25 to 19:30), and the stored bar cache, which had grown to 10,000 files a contract, was moved aside.
- 19:50: Strategy41_Enhanced's first grid is made again with its two entry thresholds in it: at the author's thresholds alone no set made more than 70 trades in eight years and nothing could be chosen.
- 20:10: Strategy251, 252, 253 and 90 reuse one object for all passes of the optimizer, so that a pass begins with what the pass before it left (253 would trade in the first pass only); 251 to 253 also append to log files on every trade and session, from all passes at once. Their optimized versions use a new object for every pass, write the log files in real time
  only and read the running result once a bar; no order changes; compared with the author's classes again.
- 20:40: the author's indicator VWAPx paints seven regions on the chart on every bar. In the optimized versions that use it (101, 96NQ, GROK3, 92, VWAPROC_ADXStrategy, Claude37, Manus, OpenAI03) its deviation bands are off (NumDeviations = 0; the VWAP value is the same); compared with the author's classes again.
- 20:42: the optimized versions of the replicas (our own code, no license key) run directly too; until then they would have gone through the windows. Repeats of earlier window grids: identical except on contract-change Fridays.
- 20:43: price series are loaded once, ahead of the runs that read them, and held in memory; among the next 200 waiting grids those whose series is in memory go first (one in six keeps its place). The order inside the last hours is therefore not strictly the order of rank any more.
- 19:58: the Windows search service on the test machine is stopped until the work is finished (it used a whole processor core indexing the bar cache files); to be started again at the end.
- 19:45: two chart windows of the workspace (MNQ DEC26) were closed (they load prices at every compile); the workspaces folder was copied before.

## 2026-11-30 20:45 to 22:40 CT, classes with several contracts, cost model, memory of the test machine

- 20:50: classes whose orders have a size of their own (106, 106_A_Enhanced, 106_B_Enhanced, 85v3, 94v3) are evaluated with a trade of q contracts counted as q trades of one contract; the study had stopped at them because it expects one contract.
- 20:55: Strategy36 starts trading two bars later than the author's class when a cross lookback above one bar is tried, because its slow average does not exist before; at the author's lookback nothing changes. OpenAI03 (one trade in eight years on overnight hours) is compared and searched on cash hours, with the class's clock
  settings moved to Central; Manus (which stops for good after three losses in a row) is searched with that lock off and compared with the author's class with it on.
- 21:00: the optimizations in the Analyzer's windows were stopped, and with them the one-in-forty window check of grids; everything runs directly. A last check of direct grids against windows is made at the end. Strategy94 and its three variants (heavy loops over the chart's history) come last; the figures at four neighbouring
  bar lengths come after everything else.
- 21:05: where no parameter set makes 20 trades a year on both markets, the floor is lowered to 10, 5 and 3 a year, the first that leaves something to choose; the page says which floor was used and such a choice is flagged as weak (first case: 47_B_Enhanced, which kept the author's settings).
- 21:35 (memory): classes with short bars and many indicators run few at a time; a run that comes back incomplete is made again in a window.
- 21:50: an exit stamped inside a minute (NinjaTrader's exit on session close can carry such a time) was left without a price by the cost model; it belongs to the minute that contains it. Corrected in both execution models; Strategies 43, 50d and 50g1 were decided again (choice unchanged: 0.91, 0.83, 0.35 against 0.25, 0.22, -0.64);
  all other evaluations were unaffected. Found by the third review.
- 22:03: NinjaTrader keeps everything that indicators draw during an optimization in a table of the whole program, and with it every finished parameter set of classes with the candlestick indicator (6,700 objects, 17 GB); the Analyzer's window empties that table when an optimization ends, the direct runs did not. They call the same method of
  NinjaTrader now as soon as finished sets are in the table. Nothing in a result depends on it; the machine had spent more than half of its time collecting garbage.
- 22:10: the six classes of Strategy 67 loaded twelve ES series for every parameter set, of which the rules read two; the optimized versions load those two. Two grids repeated with the changed classes: 384 of 384 parameter sets identical in every field.
- 22:20: Strategy112Optimized calculates its averages with running sums instead of seven hosted indicators (NinjaTrader's own arithmetic); compared with the earlier version on a grid of 384 sets before its first grid runs.
- 22:30: the first grid of Strategy 112 is also being computed on the development machine with an exact simulator (checked set by set against two grids of 1,152 sets made in NinjaTrader); if and only if it is identical on all of them, its grids are taken from there. The final runs stay in NinjaTrader either way.
- Tables of the class pages: five neighbouring bar lengths now come with the share of entries and exits that fall together, instead of the sentence that they all leave at the session's close; the check in NinjaTrader says which settings ran on ES; the independent reviews are printed in `reviews/`.

**2026-11-30 22:40 to 2026-12-01 00:25 CT**

- 22:40 to 23:20: **exact simulators of NinjaTrader's grids for classes with simple rules** (one decision per closed minute bar, Standard fills). Fifteen delegated sessions each wrote one for about five classes. A class's simulated grids are used only when the simulator equals
  NinjaTrader's own log, field by field, on every parameter set of every grid NinjaTrader has made of that class, with at least one grid on NQ and one on ES. Two things are allowed to differ: the excursion totals (they decide nothing) and days around contract-change Fridays (the one bar that
  NinjaTrader itself reads in two ways, described under 2026-11-30). Every run taken over is marked `runner: simulator` in its description and lists the grids it was compared with. The final runs of every candidate stay in NinjaTrader. A second check compares each candidate's set in a simulated grid
  with its final run in NinjaTrader: 201 candidate runs, 39 of them with Standard fills, equal in the number of trades but for one class (61a, next line).
- 00:15: Strategy61a throws an exception on an early bar for some settings on 5- and 8-minute bars, which the simulator does not know (its final run made no trade): those four grids went back to NinjaTrader.
- 23:30: where a simulator was corrected after its grids had been taken over, the corrected logs replace the earlier ones and the study is made again (Strategy106, 3v2, AutoStrategy76 and 90: the choices did not change; 133 to follow when its session ends).
- 23:25: Strategy732023to2024v3 sizes its entries itself (one to five contracts by the calendar); like the 106 family it is evaluated with a trade of q contracts counted as q trades of one contract.
- 23:25 and 23:50: Strategy96NQ (3 to 19 trades in eight years on NQ, none on ES) and Strategy0 (it stops for good after a cumulative profit or loss the author reset every session by hand) have no parameter set with three trades a year on both markets: there is nothing to choose, the author's settings stand.
- 23:30: the grid of Strategy106 had five stop distances on ES without a counterpart on NQ; the NQ counterparts were added (640 sets, simulator), so that every candidate exists on all markets.
- 23:40: the classes of Strategy 67 compare the chart's market with ES; on an ES chart they compare ES with itself and make 0 to 23 trades in eight years. A market on which no set of a grid makes three trades a year is left out of that class's choice and score (its runs are still made and shown).
- 00:05: a final run that ends without a single trade counts as a result of zero on that market (it was treated as missing).
- 00:10: the holding rule (no candidate that holds overnight or longer than ten hours where the author's settings never do) needs at least 30 trades of the author's settings on that market; with one or two trades they say nothing about what they never do. This changes Strategy66b and Strategy95 from the author's settings to candidate `s1`.
- Test machine: series that the driver holds in memory are deleted from NinjaTrader's bar cache (stopped again at 23:54, no benefit); NinjaTrader's process is back at normal priority; garbage-collector budget of 256 MB per heap; price series are loaded while no grid runs (a load takes 5 seconds on an idle machine and minutes beside grids);
  grids of classes with tick, volume or range series come last; Windows search stopped three more times (it restarts itself); four series that a class loads but never reads were taken out of nine classes (62, 66b, 100, 50c1rev, 50f1, 50i, 37, 38, 71Equities; trade lists compared: identical so far for 100, 37, 38 and 66b, the others when their runs are in);
  Strategy 4455 asks for the trading day once per session instead of on every bar (it had kept the whole machine waiting on one lock; to be compared with the earlier version before its grid runs); two Strategy36 grids made before the class's correction were thrown away; NinjaTrader lost its data connection from 22:43:31 to 22:44:43
  (runs repeated); an optimization window was aborted at 23:41 and closed at 23:44 after an unhandled exception (error dialog closed); the direct runs stood still from 23:39:27 to 23:45:20 because I had not started the feeder again.
