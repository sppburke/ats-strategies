Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K on the owner's own test machine (a7-max), simulated
DEMO account only until the owner's explicit go for live. You are a READ-ONLY planner. You MAY and SHOULD run read-only local commands
(ls, cat, sed -n, grep, find, head, tail, wc, sha256sum, python3 -c for parsing) to read any file under
`/mnt/data/ats-strategies-backtests/` (the deployed kits are in `2026-12-14-fast-pass/bot/`, notes in `NOTES/`, the log in
`2026-12-08-per-future/LOG.md`). Write nothing except your final answer; do not run any test, script or box command; no network; no
other agents.

## Situation (Thursday 17 Dec 2026, ~20:50 CT)

- FastEval50K v44 is installed (Thursday 16:00, `bot/install_fe/install_run_160022.log`), flat tests A2-A13 passed 17:00-17:21, and the
  first DEMO calibration (R3 `3d1908efa9ea4bbb8bae5d40e043288a`) is complete: B6 (row off), B7 (`bot/cal_fe/run_20261217/morning_summary.txt`
  ALL CHECKS PASSED), B8 (`2026-12-08-per-future/reports/R149_cal_evidence.md`: FEE MODEL VERIFIED 1.88 / 0.94 / 2) and M4 (row removed,
  270 rows, DEMO flat, no working order). The calibration record is in RECOVERY on the box; the session-run record swap
  (`bot/impl_recswap/recswap/RUNBOOK_record_swap.md`, `record_swap_fe.sh cal_recovery_20261218`) has every prerequisite met.
- Owner decision 27 (~20:44): "Fix in v45 first". v45 = v44 + one change to the ORDINARY cash handling (a burst of fee components counts as
  one posting; R149 §4); the calibration/DrillOnly path and the record format stay unchanged (implementation `prompts/I178_fasteval_v45.md`,
  running now in `bot/impl_v45`). Then one scoped review, then install v45, then the record swap; Sunday's ordinary DEMO session runs on v45.
- Hard constraints: NinjaTrader installs and compiles only in the 16:00-16:50 CT break (Friday 18 Dec 16:00 is the last break before the
  weekend; the CME session is closed from Friday 16:00 to Sunday 17:00, so live-data steps such as flat tests A3-A13 cannot run before
  Sunday 17:00). Guard windows (weekdays 06:25-06:45, 07:25-07:45, 08:10-08:30; Saturday 09:55-10:20). The record swap must finish before
  Sunday's ordinary setup (~16:45 CT). Monday 21 Dec: the session's DEMO drills; Monday night: the readiness review; Tuesday 22 Dec: the
  first live one-micro trade only with the owner's go. Owner decisions in force: `NOTES/FASTEVAL50K_STATE.md` (decisions 1-27).

## What to produce

1. Every place in the deployed kits, runbooks, plans and wake texts that assumes v44 or a fresh FastEval50K DEMO state and would block
   or mislead a v45 install and its use this weekend (file:line, what it checks, what must change). Include at least: `install_fe`
   (stage_fe.sh, pins.env, target.env, install_fe.sh step 4/10/12 "DEMO files now: 0", flat_env), `rehearsal_fe` (RUNBOOK_fe.md,
   FLAT_fe_checklist.md, state_eval.py record/date expectations), `cal_fe` (pins used by pack_b8), `impl_recswap`, `ord_fe` /
   `ord_ff` (startup_pin.py, Sunday/Monday blocks), `drills`, `impl_readiness`, `impl_livewatch`, `impl_livehandoff`, `session_off`,
   `impl_archive`, `NOTES/wake_timers_1217.sh`.
2. Whether v45 needs the flat tests A2-A13 (and/or a new calibration) given that only the ordinary cash path changes, and what the
   runbooks/readiness review require; say what evidence the 17 Dec v44 calibration still provides for v45.
3. The safest concrete sequence with CT times from Friday 18 Dec to Tuesday 22 Dec: when to run the record swap relative to the v45
   install (before it on v44, or after), how the installer's fresh-state step and the flat tests coexist with the recovered record (or
   whether to archive/restore with `impl_archive`), when the flat tests run (Sunday 17:00?), and how Sunday's ordinary session, Monday's
   drills and the readiness review shift if needed. Keep the box idle around each delicate step; no overlapping box jobs.
4. The minimal tool/runbook changes needed (as a numbered fix list an implementer can apply with tests), and every point where the owner
   must decide (with 2-3 options and a recommendation each).
End with "RESULT: PLAN READY" or "RESULT: BLOCKED (<reason>)".
