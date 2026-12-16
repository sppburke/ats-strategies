Context (please read first): this is the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine (a7-max);
every account is the owner's simulated DEMO account; no real account or money is involved. You only change files in your current
folder; you run nothing on any machine.

Your current folder (`bot/impl_drills`) holds the drill kit `drills/` (the owner's "All drills": connection cut + NinjaTrader restart
during demo trades, forward/paper charts closed/restored) as built this afternoon. Its single review is
`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R150_drills.md`: NOT READY, with twelve required fixes (section 2,
F1-F12), scope corrections (section 3), owner-question corrections (section 4) and a completion criterion (section 5: "Apply the
required fixes, add the adverse cases above to the existing offline suites, and rerun them with isolated transports. No second kit
review is necessary."). The reviewed copy of the kit is in `bot/review_drills/drills/` (do not change it).

Work alone: do not start other agents. Do not use the network.

1. Apply F1-F12 exactly as R150 states them (where it gives a patch, that patch; where it states a requirement, the smallest change
   that meets it). Keep the approved originals (`bot/rehearsal_fe/`, `bot/cal_fe/`) unchanged; change only the drill copies.
2. F1 first: no test may reach the box. Every test case sets the overrides, and the wrappers refuse to run in test mode without them
   (or the suites refuse to start), so that a missing override fails instead of falling back to `/mnt/data/orderflox-research/box/a7`.
3. Add every adverse case of R150 section 1's second table (and any case a fix needs) to the existing offline suites; each must fail
   on the reviewed copy and pass after the fixes. Rerun all suites with isolated transports.
4. Update `DELTA_drills.md` (section 3: the actual changes, F1-F12, the stated limits) and `QUESTIONS_drills.md` (section 4: the
   corrections and the two added owner decisions, recommended option first).
5. Write `FIXES_I134.md`: one line per fix (F1-F12, the section 3 and 4 items): file, what changed, the test that proves it, its
   result on the reviewed copy and after the fix.
Box and privacy rules your tools must follow (unchanged): masked box output (`mask.py` + `sed -E 's/DEMO[0-9]+/DEMO/g'`), never account
names or numbers, never NinjaTrader log lines, never key files, guard windows (`box/guard.sh`, exit 0 = blocked), `# timeout=N` on the
first line of every box job, encoded PowerShell under ~8,100 base64 characters, UI jobs only through `job.sh`, never `pkill -f` a
pattern in your own command line. Tools never switch a row off; a NinjaTrader restart only with the owner's recorded consent.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and exactly what is missing).
