---
name: fast-pass-50k-takeover
description: "2026-12-15 evening: this account took FastPass50K back from da2 (handover file); diagnosis of the v31 startup HOLD, v32 round, owner's Wednesday plan"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-16T02:58:01.936Z
---

2026-12-15 ~20:45 CT the owner had this session take over the FastPass50K work from da2 (session 9d1ad186). The source of truth is
da2's notes: `~/.claude-da2/projects/-mnt-data-ats-strategies/memory/fast-pass-50k.md` (history, tools, traps) and the handover
`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/HANDOVER_1215_evening.md` (rules in its section 2: masking box output,
DEMO accounts only, never print NinjaTrader log lines, guard windows, one sub-agent at a time via `W/lib/agent_run_one.sh` on Astra
6.3 ultra, AskUserQuestion for decisions). Every step is logged in `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/LOG.md`.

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
