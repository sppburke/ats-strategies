---
name: per-future-study-takeover
description: "2026-12-13: this account (da2) took over the per-future optimization study (18 futures, $50M basket) and its remaining box work from session e44a7bfc; owner decided 'Everything today' (simple installer, one compile Sunday)"
metadata:
  type: project
---

On 2026-12-12 23:50 CT the owner asked a session on da2 to finish the outstanding work of session `e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf`
(account default, weekly limit hit at 22:57, resets Mon 12-14 18:00 CT). Its notes are in
`/home/<user>/.claude/projects/-mnt-data-ats-strategies/memory/` (start with `per-future-optimization-50m.md`); study folder W =
`/mnt/data/ats-strategies-backtests/2026-12-08-per-future` (`LOG.md` is the running record, `PLAN.md` the method).

Already delivered and pushed there (branch `per-future-optimization` in all three repos): 18 futures, the $50M basket, the
pre-2025 holdout. Remaining when taken over: install of six published-rule classes and their addendum, two OrderFlox fixes
(OFX5), Playback pass 4, Monday 12-14 roll checks (06:47 forward, 08:57 paper), the final owner summary
(`W/results/delivery_1212.md`).

Owner decision 2026-12-13 ~00:1x CT (AskUserQuestion): **"Everything today (Recommended)"**: the over-grown M-series package (five
NO-GO reviews) is replaced by a simple installer (close charts, copy 12 files, one F5, verify, restore; parity afterwards
without a deadline); one compile on Sunday outside the 16:00-16:50 rule because the market is closed until 17:00; Playback
pass 4 the same day instead of 12-19; Monday's rehearsal and Tuesday's window dropped. The install runs only after an
independent review says go; on a failed check roll back the same day or Monday 16:00.

State 2026-12-13 05:30 CT (details and every later step: `W/LOG.md`): the simple installer ran from `W/prep_1213_all`
(`all_sunday.conf`, wrapper `W/prep_1213_live/run_phase.sh`): one F5 at 01:10:54, new DLL `95d82e68...` (old `f9a4bdff...`),
12 files, charts restored, parity 64/64 identical to the f9a4 runs, `PF_RELEASED` written. Playback pass 4 is DONE
(01:30-05:16, eight rows): all four checks pass in the corrected report; results, stops and lessons in
[[orderflox-replication]] and `/mnt/data/orderflox-research/playback/PLAYBACK.md` ("Pass 4 results"). The chain's own
report (`pb4/run4/report.txt`, `W/prompts/DONE_PB4` "exit 1") failed only because NinjaTrader's log exists twice and
the markers were counted twice; `pb4/run4/corrected/` holds the single-log markers and the passing report. The restore
stopped once (a `sed` pattern left `__LIVE__` in the forward chart job) and was completed at 05:16:18 after the fix.

Addendum of the six published-rule classes: DONE 05:16-08:18:58 CT (exit 0) in the isolated, frozen root
`A=/mnt/data/ats-strategies-backtests/2026-12-13-published-rules-addendum` (console `A/results/operator.log`). Result:
none of the six is recommended on any future; Saturday's picks and basket stand (no full-history finalist, no rerun;
seven dated qualifiers MNQ 184, ZF 185, ES 223, MES 223, TN 185, CL 182, NQ 184, five of them losing in 2025-2026).
`verify-saturday` rc 0 (35,063 files); the 103 staged class files compile offline against the installed build.
`W/results/BOXCTL_OFF` was removed 08:27:54 (controller on again; `FEEDER_OFF` stays).

PUBLISHED 2026-12-13 12:16:41 CT after five review rounds (R52, R53, R54+R55, R56, R57; owner: "Push when it passes"):
ats-strategies `per-future-optimization` at c714808 = eight source files, notes + input tools + tests (no CSVs, owner's
choice), record section, addendum manifest, 103 class files "not recommended". Source of the committed bytes:
`X=/mnt/data/ats-strategies-backtests/2026-12-13-addendum-r2` (`staging.r4`, tools `r3/`, `r4/`). `A/staging` keeps the
rejected first version (in-sample 2025-2026 figure printed under a holdout label); never publish or re-run `report` from
it, the generator still has that label error. Reusable: `W/prep_1213_followups/addendum_chain/` (`build_chain.sh`: commits
built once in a detached worktree; `push_reviewed.sh`: pushes one pinned commit from a fresh bare directory).

Also done 12-13 on the owner's answers: OrderFlox corrections and the "See pre-2025 holdout table" labels pushed 11:34
(branch `per-future-optimization` in all three repos, OrderFlox `main` 94c0023), label patch in `W/lib/repo_record.py`,
selector hardening (`W/prep_1213_followups/h2`; `h2_threshold_line.diff` stays unapplied because the published receipt
binds `ports/overrides.json`), prop-firm plan in Downloads updated to OpenVORB.cs 1f39ae8c / 94c0023.

Still open: `status --after-open` after 17:00 CT on 12-13, Monday 12-14 roll checks (forward 00:20, checks 06:47 and 08:57,
paper roll 08:40), and the owner closing the old resumed session (PID 241010) before Mon 18:00. No date: the catalogue on
`main` lacks the six published-rule classes; fourteen disabled Playback rows on accounts 13-17. Owner summary:
`W/results/delivery_1212.md` (Sunday section).

**Why:** the one-window design (compile + 64 checks + library move + rollback in 50 minutes) was only needed while a production
queue depended on the new build; that queue had finished. Re-checking the reason for a constraint saved two days.
A second case the same day: the apply-after-approval procedure for the addendum failed three reviews on procedural holes;
building the commits first, having exactly those commits reviewed and pushing that hash ended it (what was left to review
was one short push script).

**How to apply:** before adding another fix round to a plan that keeps failing review, ask whether the constraint that made it
complex still holds. Related: [[orderflox-replication]], [[regime-allweather-research]], [[ask-with-options]],
[[futures-rollover-official-date]].
