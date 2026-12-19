---
name: fast-pass-50k-takeover
description: "2026-12-15 evening: this account took FastPass50K back from da2 (handover file); diagnosis of the v31 startup HOLD, v32 round, owner's Wednesday plan"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-17T19:29:38.162Z
---

2026-12-15 ~20:45 CT the owner had this session take over the FastPass50K work from da2 (session 9d1ad186). The source of truth is
da2's notes: `~/.claude-da2/projects/-mnt-data-ats-strategies/memory/fast-pass-50k.md` (history, tools, traps) and the handover
`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/HANDOVER_1215_evening.md` (rules in its section 2: masking box output,
DEMO accounts only, never print NinjaTrader log lines, guard windows, one sub-agent at a time via `W/lib/agent_run_one.sh` on Astra
6.3 ultra (model/effort pin superseded 17 Dec: [[multicodex-default-only]]), AskUserQuestion for decisions). Every step is logged in `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/LOG.md`.

**Startup HOLD (v31) diagnosed 15 Dec:** `OnConnectionStatusUpdate` -> `ConnectionLost` -> `LatchFromWorker` only queues the HOLD
line; it is written at the next `FlushHold` = first 5 s watchdog tick. Both starts logged `orders and prices connected=True`, then
the HOLD "orders Connecting, prices Connecting"; NinjaTrader's log has no connection event: a spurious update at strategy start.
Fix = item 5 of `prompts/I109_fastpass_v32.md` (defer only before the first watchdog check while the connection object says
Connected; entries blocked until settled; all other losses latch as v31; one tool-neutral note per update).

**A3 enable check fixed** in `bot/rehearsal/enable_row.sh` (line 7 accepts the known 'Chart - ES/NQ MAR27' titles before
'Order Confirmation'; MAR27 until NinjaTrader's next rollover date), 22 test cases; needs the tools review.

**Owner 15 Dec 20:57 (AskUserQuestion):** "Install + flat + calibration" = Wed 16 Dec: 16:00 install of v32, flat tests A2-A13
after 17:00, plus the supervised one-micro DEMO calibration that evening only if the flat tests pass and R122 approves calibration.

Chain armed: I109 (v32) -> `bot/impl_v32/chain_after_i109.sh` (offline compile, pack review_live29) -> R122 code review.
Per-future study: complete and on `main` of all three repos since 12-13 23:51 (PER-FUTURE-RESULTS.md, PER-FUTURE-RANKINGS.md).

Related: [[per-future-optimization-50m]], [[prop-firm-plan-2026-12-02]], [[box-never-idle]], [[ask-with-options]]

**Owner 15 Dec ~21:1x:** the funded side becomes its own bot, **FastFunded50K** (owner's name), funded-only with the two-level
preset 11 built in and its own state folder; "Build next, Wednesday first": it takes the one agent slot after tonight's v32 reviews
and any Wednesday fixes (brief `W/prompts/FF1_fastfunded50k_v1.md`, workspace `bot/impl_ff1/`, base = Wednesday's reviewed
FastPass50K build). Acceptance: compile, Analyzer match with `funded_chain_v11.csv`/`funded_payouts_v11.csv`, review, DEMO drills.

**Owner 15 Dec ~21:50 (before bed):** Wednesday installs the newest approved build (v33 if R124 approves it for install + flat tests,
else v32). Calibration: "Yes, first ready evening": once the build, the seven calibration-tool fixes (R123 B1-B7) and the automated
backstop (owner chose "Automate it, no one needed": no human at a7-max; no automated Close) are all reviewed and approved, run it on the
first evening after that build's flat tests pass, without asking again; report; purchase still waits for the owner.

**15 Dec ~22:10 state:** v33 = I110 (sha f357f723..., offline compile clean); R124 (v33 code review) then R125 (Wednesday tools incl. the
v33 path) in the slot. Wednesday A0: `bot/install_1216/stage_v33.sh` if R124 accepts v33 for install + flat tests, else `stage_v32.sh`
(runbook v17). Next in the slot: FF1 (FastFunded50K; `bot/impl_ff1/add_base.sh v33|v32` first), then I111 calibration tools
(`prompts/I111_caltools.md`, `bot/caltools_prep.sh` builds `bot/impl_caltools` at launch). da2's test harnesses now durable in
`bot/tests_harness_da2` (rc107 for demo_reconcile2, se113 for state_eval). **Calibration blocker to watch:** R122 requires "a clean
scheduled startup without an unexplained connection exception"; v33 defers the startup Connecting/Connecting notice only on
unscheduled (DrillOnly, empty DrillTimes) runs, so if Wednesday's v33 flat starts show that notice again, a scheduled calibration
start will HOLD at once: a further build (with a reviewed basis from Wednesday's diagnostic notes) comes before any calibration.

**15 Dec ~22:45:** the authoritative, shared state is now /mnt/data/ats-strategies-backtests/NOTES/FASTPASS50K_STATE.md (any agent);
update it at each milestone. R127 TOOLS READY (22:33): Wednesday installs v33, flat tests approved. Wednesday wake-ups are systemd
timers ats-wake-1216a/b (14:53, 16:52) writing FINDING files; the session crons are duplicates.

**Rename (owner 15 Dec ~22:50):** FastPass50K becomes **FastEval50K**, "With v34 (Recommended)": Wednesday's reviewed v33 installs
unchanged as FastPass50K; v34 (or the build R126 approves) is renamed FastEval50K together with all tools, runbooks and notes, and
reviewed with them before its install; notes/documents say FastEval50K (formerly FastPass50K); reports, LOG.md and evidence keep the
old name. The bot's state folder becomes Documents\NinjaTrader 8\FastEval50K (fresh start); the old folder stays as evidence.

**Owner 16 Dec ~07:28 (after the night's loops: code items 9,7,6,6,4,4; four tools reviews NOT READY; 3 of 5 Codex accounts
exhausted):** next install tools = R127-approved Wednesday tools + only rename and class switch (small delta review); calibration =
automated monitoring + emergency hold, NO automated OFF, owner switches off by hand next morning; code = one more round (v40) then
calibrate on the newest build even with new rare-case review items (full approval before real money); Codex = da/da2 only.
16 Dec ~08:00 implemented: agent slot pinned to Codex da/da2 (lib/agent_run_one.sh); v40 built (sha bb0f4b29...) after a rerun; next-install
tools = I122 in bot/impl_toolsfe (review R138); calibration watch written by the session in bot/cal_fe (one HOLD request max, never OFF;
review R139); Thursday plan in NOTES/PLAN_1217_install_flat_calibration.md. Wednesday adds two read-only steps (diag_conn.py after A4/A11;
end-of-sequence state read after A13 for Thursday's predecessor check).
16 Dec ~09:30 owner: FastEval50K installed TODAY (v41 if R140 clears by 14:30, else v40) instead of v33, calibration tonight 18:30 if flat tests pass by ~18:05; FastFunded50K Analyzer check Thursday 16:00 (v3 if reviewed, else v2).
16 Dec evening owner: VPS setup AND LucidPro 50K purchase on Sat 19 Dec (owner does both; agents never buy); fee cap 4 attempts (~$625), one MNQ/NQ/MES/ES prop account at a time; live: slot + morning checks over read-only SSH (no popups), live hand-off helpers, row OFF for shortened sessions (owner switches; remind the day before). Details: NOTES/FASTEVAL50K_STATE.md decisions 11-16.
16 Dec ~19:55 owner: drills Mon 21 Dec evening, first live 1-micro trade Tue 22 (with go), multi-micro DEMO Tue-Wed before full size; VPS Order Confirmation ON; backups = weekend snapshots + encrypted local copy (state doc decisions 17-19).
16 Dec ~21:05 owner: "i want you to do everything": the session does the post-calibration record swap (NT open, locks held), switches the DEMO rows off itself after a flat/no-order check, and runs Monday's drills alone with standing D2 restart consent; live/VPS actions, the purchase and the first live trade's go stay the owner's (state doc decisions 20-22).
16 Dec ~21:15: the ats-wake-* timers (Thu 17 - Wed 23) are transient systemd units and vanish on a reboot: recreate with `bash /mnt/data/ats-strategies-backtests/NOTES/wake_timers_1217.sh` (idempotent, skips past times).
16 Dec ~21:28 owner: D2 recovery auto-logs in like restore.sh (decision 23); one extra D2 HOLD allowance pre-authorized only if D1 ends fully settled (decision 24).
17 Dec ~00:40: read-only preflights before each operating day found ~60 real gaps after the evening's rounds (I168 Thursday, I169 Sun-Mon); all fixed, verified, deployed; Windows PowerShell 5.1 box check passed (bot/impl_ps51check). Lessons: run the combined suites of ALL kits after every deploy (cross-kit fixture breaks happened 4 times); some fixtures use the wall clock and fail around midnight. Owner question P7 (independent DEMO control route for the drills) open in the state doc.
17 Dec ~09:30: the 09:00 rerun found 3 test-only breaks (fixed, deployed, backlog 12-13). Lessons: a test that "fails around midnight" must be rerun by day before it is called a clock artefact (the drills enable pair was a fixture dated 16 Dec vs the real clock, not midnight); the full combined run after EVERY deploy is `bash /mnt/data/ats-strategies-backtests/NOTES/run_all_suites.sh` (24 suites on copies; delete `scratch_verify_suites/` after reading). Future-date sweep technique: `apt-get download libfaketime` + `dpkg-deb -x` (no sudo), inside bwrap `--setenv LD_PRELOAD <lib> --setenv FAKETIME +<seconds>` (relative offset keeps the clock running; an @absolute time restarts in every process); script NOTES/clock_sweep.sh. Under libfaketime impl_livewatch test_10/13 fail even at +0 (artefact); FAKETIME_DONT_FAKE_MONOTONIC=1 breaks more.
17 Dec evening: v44 installed, flats passed, DEMO calibration complete (fee model 1.88 round turn = 0.94 per side through cash, zero execution commission; B8 R149 verified). B7 first failed on a checker assumption (submission-time order IDs: [[nt-order-id-changes-after-submit]]; decision 26 fixed six checkers). R149 found v44's ORDINARY cash logic misreads DEMO's four-part fee postings -> decision 27 "Fix in v45 first", decisions 28-31 (install v45 Fri 16:00 over the retained calibration state, swap after, v45 flats Sun 17:00, delayed ordinary start ~17:40, Monday install if Friday slips). Lessons: a Codex sandbox can skip a whole suite path (live-watch wrapper) -> always run NOTES/run_all_suites.sh after deploy (it caught a variable-name collision); prove a fixed checker on the real evidence read-only before the one allowed rerun; ats-* timers are transient ([[transient-timers-vanish-on-stop]]).
17 Dec ~22:00 lesson: build every Codex fix workspace as an EXACT mirror of the deployed kits (NOTES/mk_ws.sh now copies like run_all_suites: dated receipts, install_fe/08_fwd + outclear (code!) + CSVs, cal_fe/run_20261217). Stripping "evidence-looking" folders let I180a pass offline and fail in the deployed layout (rolled back); Codex tests also hard-coded <workspace>/private paths (I180a/I180b) -> tests must find evidence in the kits. Guard rm paths as "${B:?}/${f:?}" (an unguarded rm in a rollback was blocked).
18 Dec ~01:30 lessons (I182/I182b live package, R163): (1) when a fix workspace carries `notes/` copies of NOTES files, say in the brief that tests must fall back to the deployed `/mnt/data/ats-strategies-backtests/NOTES/...` path (I182b's test_preflight read BOT.parent/notes and failed in the combined runner; session fix). (2) A test that copies other kits (C10 test_preflight copies impl_vpskit/livewatch/livehandoff) races suites that write temp files into them (.NET clr-debug-pipe FIFOs): NOTES/run_all_suites.sh runs it alone after the parallel batches. (3) Rehearse Friday-type sequences on a scratch copy ([[cutover-live-step-lessons]]). Open owner questions for Friday evening: I179 decision 8 + R163 A/B (state doc "Owner question").
- 18 Dec 14:41: after each wake, move its FINDING file to /mnt/data/orderflox-research/box/watch/findings/handled/ BEFORE restarting perfuture_wait.sh, or the waiter exits at once (the 14:35 restart did). See [[nt-memory-restart]].
18 Dec evening:
- v45 was installed on DEMO and passed A1 (INSTALL 1218 DONE 16:14:56). The record swap passed (17:13:47), and the owner's a7-max cleanup was done.
- Owner decisions 36-40: FastFunded v6 = v5 + v45's 26 shared hunks. I183 built it, R165 reviewed it, and I184 fixed the kits. V6 is pinned for the Wednesday install.
- Lessons:
  1. A test fixture that copies the LIVE kit must not assume a pre-event layout. `install_fe/tests/weekend.py` assumed the pre-freeze state, and 21 tests broke after the real freeze. The fix: `pre_freeze()` rebuilds that state from the archive.
  2. Run new tests on FULL kit mirrors. A single copied kit gave false failures, because the tests drive `schedule.sh` across sibling kits.
  3. When a review finds checker defects in one copy, check the sibling copies at once. R165's four `ord_ff` defects were also in `ord_fe` (fixed, decision 26 precedent) and in `live_eval` (backlog 16, post-C10 round).
18 Dec ~19:30 privacy lesson:
- The repo-save scan had used case-sensitive whole-word checks. That missed the local user name in paths, the home Wi-Fi name and the GitHub handle, all of which were in the three private repos since the first save.
- NOTES/build_repo_folder.sh now scrubs them, inside zip members too, and FAILS if the first name, surname or e-mail handle remains.
- Always scan builds case-insensitively, as substrings, in raw bytes and zip members.
- Owner decision 41: "Keep history". Commit author details carry the name anyway.
19 Dec ~11:50 test-environment lesson:
- Run kit suites only through NOTES/bw.sh, the way NOTES/run_all_suites.sh does (fresh /tmp, PowerShell env, a7 helpers read-only).
- Outside it, 6 suites falsely failed on correct code. `/tmp/.git` exists (since 11 Dec, not ours: leave it), so the watcher rightly refuses temp run folders ("run dir inside repository"). The installer and C10 pre-flight suites also need `pwsh` on PATH, and the resume tests need the a7 binding.
19 Dec ~13:15 HANDOVER (owner: "wind everything down ... give me a comprehensive handover prompt so that another agent can take over"):
- This session stopped with nothing running. The full handover is `/mnt/data/ats-strategies-backtests/NOTES/HANDOVER_1219.md`; a snapshot of these notes is in `NOTES/archive/memory_claude_2026-12-19/`.
- Open at the stop: C10 apply on the owner's yes/no (before their Step 15 transfer); SATURDAY_RUN Step 20 (the agent's read-only SSH control test, after the owner's authorization); R166 review of I185 (brief ready, not launched) and its one fix round before Tue 22 Dec 16:00; repo save; Sunday 15:30 gate with `NOTES/sunday_recheck_1220.sh sun`.
- Lesson: before a handover, list every step whose "Who" is the agent in the owner's procedures. Step 20 was missing from my own notes and summaries until that check.
- 19 Dec ~13:20, from the independent handover check (`NOTES/HANDOVER_1219_check.md`): my own summaries had lost runbook gates. Confirmed in the files: the ordinary runbook (`ord_fe/RUNBOOK_ord_fe.md` lines 27-106), not my `NOTES/sunday_recheck_1220.sh`, is Sunday's authoritative procedure; `row_setup.sh` names Sunday's A2 receipts `1220_flat_*` while `ord_fe/sunday.py` and the runbook need `1218_flat_*` (a fixture wrote the expected name directly, so the suites passed); the readiness checker still had the v45 pin placeholder and two missing inputs; the drills' P4 needs `ats-boxctl.timer` inactive.
- Lesson: a rehearsal must run the runbook's own commands end to end, not my re-transcription of a sub-procedure. And have every handover (and every long plan) checked once against the runbooks by an independent read-only lane.
