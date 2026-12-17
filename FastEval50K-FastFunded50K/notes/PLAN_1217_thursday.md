# Thursday 17 Dec 2026 and the days after: plan (rewritten 16 Dec ~17:30 CT after tonight's flat tests; earlier versions:
# PLAN_1217_thursday.md.before_1545, PLAN_1217_thursday.md.before_c4)

Paths: W=`/mnt/data/ats-strategies-backtests/2026-12-08-per-future`, B=`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot`,
I=`B/install_fe`, H=`B/rehearsal_fe`, C=`B/cal_fe`, O=`B/ord_fe`, D=`B/drills`, IF=`B/install_ff`.

## What happened on Wednesday 16 Dec

- v43 installed at 16:00 (all checks passed); flat tests A2-A13 all PASSED (17:00-17:24).
- `diag_conn.py`: CONNECTING AT START: yes at A4 and A11 (the documented startup Connecting/Connecting pair, deferred and cleared on the
  empty-schedule starts). Calibration precondition P3 failed, so the calibration did NOT run (a scheduled start would hold at once).
- Go-live C4 is therefore required: I141 builds v44 (= v43 + C4), I142 the matching tools (conn_problems on scheduled runs, the upgrade
  install v43 -> v44, the stager's v44 arm, install_ff's V44 predecessor); `ats-chain-v44` compiles, packs `review_live41` and runs R153.

## Thursday 17 Dec

| Time | Step | What | Pass |
|---|---|---|---|
| DONE Wed 17:4x | R153 | RESULT: V44 READY (no code fixes); RESULT TOOLS: DELTA READY AFTER FIXES: 2.1-2.3 applied by the session, confirmed offline (all suites + `impl_tools44/tests/r153_adverse.py`: each adverse case passes the delivered tools, refused by the corrected ones) | done |
| DONE Wed ~18:05 | G | 22 tool files deployed (backups `B/backup_before_tools44_1216/`), `V44=5457cd1b...` pinned, `stage_fe.sh v44` run once (src = v44, TAG 1216) | done |
| DONE Wed 18:45 (5 files archived, DEMO files now: 0; window fix after a live STOP) | AR | archive tonight's v43 DEMO state, after R154 approves the tool (reviewed copy `B/review_archive`; fixes applied in place; it runs from where it is, its paths are relative to `B`): `bash B/impl_archive/archive/archive_state_fe.sh v43_1216` (outside the guard windows) | `ARCHIVED <n> files ...`, `DEMO files now: 0`, step 12 job confirms 0 |
| 14:35 wake | A0 | first: the helper links exist (`ls -l /tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad/a7` -> `/mnt/data/orderflox-research/scratch-009b0163-backup/a7`, and its `ofx` link; if missing: `bash /mnt/data/orderflox-research/box/tmp_links.sh`, I168 2.2); then `bash I/stage_fe.sh v44` again (TAG becomes 1217). Runbook: `H/RUNBOOK_fe.md` (I168 2.1) | `src = v44`, header DONE |
| before 15:30 | A0a/A0b | A0a: the predecessor FastPass50K folder with the OLD tools (`B/rehearsal`), REF `H/1216_sr_a0a_post_190342.txt` (the full OLD read of Wed 19:03, after Wednesday's sequence ended, I153 1.2; it matches the 14:22 read: A0A STATE UNCHANGED, ALL RUNS STOPPED (1 runs)); A0b: no DEMO FastPass50K or FastEval50K row (A13 removed it). The FastEval50K folder is empty since AR | as RUNBOOK_fe.md |
| before 16:00 | A1 | `bash I/launch_fe.sh` (upgrade v43 -> v44; note its log file name `I/install_run_<HHMMSS>.log` of TODAY: Wednesday's `install_run_160024.log` also says DONE, I168 3.2). The v43 step-10 seed files were archived Wed 20:2x to `I/seed_v43_1216/` (I153 1.1), so step 10 seeds v44's own loaded module id: require both first-attempt seed messages in the install log; never re-archive on a v44 retry. A2 starts ONLY after today's log shows `INSTALL 1217 DONE` with exit 0; if the install still runs at 16:50, report and do not start A2 (I168 3.1) | INSTALL 1217 DONE, every step passing |
| 16:52 wake | A2-A13 | flat tests with v44 (`DAY=2026-12-18`; `source I/flat_env_1217.sh` only after A1; its SR/SE keep the audit and release lines and real exit codes, I153 1.5); `diag_conn.py` after A4 and A11 (the pair may still appear: C4 defers and clears it). Row setup took ~7m40s on Wednesday: wait for `ROW READY (disabled): flat`. If A3 fails before its first record (records=0): confirm the row is off/absent and refer to the owner (I153 1.6) | all PASS |
| by 18:05 / 18:06-18:12 | B0-B2 | calibration for 18:30 (RUNBOOK_cal_fe.md as fixed by I155; P3 with the C4-aware tools): B0/B1 by 18:05, B2 18:06-18:12, B3 qualified by 18:24:30; cal.env one assignment per line (EVENING=2026-12-17, DAY=2026-12-18, BUILD=v44, PREV_ROUTE=r2, the A11 run id, the new loaded MVID); after B0 `systemd-run --user --unit=ats-chain-b8 --collect bash "$C/chain_b8.sh" "$R"`. P5 quiet hour: `systemctl --user stop ats-buildsnap.timer` before B0 (~17:55; its *:05/*:35 hash snapshots contact the box) and `systemctl --user start ats-buildsnap.timer` after B6 (I168 5.1) | watch running |
| ~18:50 | W | END finding (its body reads `<date> <time> CT calibration watch: NORMAL: ...` or `... HELD ...`; it can come before 18:50; cross-check `$R/state.json`'s end, I168 6.4) -> report in the session -> the SESSION checks positions and working orders and switches the calibration row off (decision 21; tool from I163a, `session_off_fe.sh`; on any exposure, working order or doubt: no switch-off, ask the owner) -> `bash "$C/cal_morning.sh" "$R/cal.env"` (B7; final summary verdict required) -> B8 (chain) -> M4: the SESSION removes the disabled calibration row (decision 20; `session_remove_fe.sh`, verified with J `"$H/fp_5_remove_old_check.py" 300`; I153 2.3, 3.3) -> the record swap (decision 20, Path B; `recswap/` after R157), any time before Sun ~16:45 outside the guard windows. HOLD, ERROR or TIMEOUT: the emergency instructions at once | as before |

Calibration rows as deployed by I170b (16 Dec ~23:35): at B0 `python3 -IB "$C/check_env.py" "$R/cal.env"` must pass (17 settings,
the A11 run, the loaded GUID); B1 by 18:05; the watch at 18:06 and Friday's guarded fallback 08:40-17:50; ONE supervised enable
after START, B2 ends before 18:21:30, never retry an uncertain click; B3 by 18:24:30. B7 runs once: `cal_morning.sh` keeps each
attempt in its own folder and publishes one accepted evidence set; never repeat B6 to recreate evidence; after a resolved failure
follow the runbook's supervised chain restart. Record swap
right after M4 on Thursday night if every prerequisite holds; otherwise the Friday 16:05 wake (`ats-wake-1218s`) reminds the
session (I168 10.5). Nonzero NinjaTrader execution fees fail CAL by design (DEMO fees came through cash on 15 Dec): owner review.

If v44 is not approved and deployed by ~14:30: keep v43, no calibration Thursday (it would hold), and repeat this plan on Friday's break.

## Friday 18 Dec to Wednesday 23 Dec

- Fri 18 Dec: no box install. The FastFunded50K v5 Analyzer install moves to **Wed 23 Dec 16:00** (wake ats-wake-1223f at 15:25;
  `IF/stage_ff.sh v5`, `IF/launch_ff.sh`, RUNBOOK_ff.md): it recompiles NinjaTrader.Custom.dll and would change FastEval50K's loaded
  module id in the middle of its DEMO evidence (I156 S1, I157 1.1); after the multi-micro session ends Wednesday the FastEval chain is
  complete. FastFunded's DEMO sessions still start Sun 27 Dec. The Friday break is free for the post-calibration record recovery (I161).
- Sat 19 Dec (owner): LucidPro 50K purchase + VPS per `NOTES/SATURDAY_1219.md` (its STOP conditions first).
- Sun 20 Dec 17:02: one-micro ordinary row ON (`O/RUNBOOK_ord_fe.md`, B8's fee values; Monday's trading date). Loaded module id: Thursday's
  `install_fe/10_loaded_mvid.txt` (nothing recompiles until the FastFunded install on Wed 23; I161 Q9 caught the earlier stale
  line); an NinjaTrader restart before Sunday is decided with the record recovery (I161 Q1/Q2). Sunday/Monday runbook fixes (S1-S4, calendar example,
  startup evidence for D1, Monday switch-off/row removal/timer retirement) follow in one round with I157's Monday findings.
- Mon 21 Dec (owner decision 17, "Drills Mon, live Tue 22"): the SESSION switches the one-micro row off after the 14:35 check and removes it
  (decisions 20-21); drills that evening per `D/RUNBOOK_drills_fe.md` (D1 18:30, D2 ~20:00 only after a clean D1), run by the session
  ALONE (decision 22, "Run them without me": standing consent for D2's DEMO restart; the session resolves a leftover DEMO position and
  stops on anything unexpected; the owner is NOT needed Monday); then the readiness review (I151's tools) on the calibration, one-micro and drill evidence.
- Tue 22 Dec: the first live trade (Stage 2, MaxMicros 1) only with the owner's explicit go after the drills and the readiness review;
  C4 re-verified on the Lucid connection at its Stage 1 flat start (GOLIVE C4). 17:02: the multi-micro DEMO row ON on the test machine
  (MaxMicros 40; Wednesday's trading date), required before full size.
- Sat 19 - Mon 21 Dec: live-host qualification on the VPS (R144 §4 item 4): `verify_live_install.ps1` over the restricted SSH, one
  live-watch check cycle, the hand-off helpers with the row off (owner runs them on the VPS).
- Mon 21 Dec night: one real-money readiness evidence review (R144 §4 item 2 and backlog 1b/1d; use the item-by-item checklist in
  `2026-12-08-per-future/reports/I164b_latertriage.md` §5, 16 Dec: no code needed before Saturday's VPS install): resolve the later-list items against
  the actual provider evidence of the calibration, the one-micro session and the drills (multi-micro evidence before full size) (cash postings, competitive
  executions, reconnect replay); a code round only if an item applies (it would move the first live trade).
- Wed 23 Dec: live continues at 1 micro; the SESSION switches the DEMO multi-micro row off after the 14:35 check (decision 21); the owner switches the live row off
  before 17:00 CT (Thu 24 is a shortened session, GOLIVE P6; check CME's calendar). Full size after the multi-micro evidence and the
  fee reconciliation (owner decision 4), next after the holiday break.
- FastFunded50K: v5 (approved) for its DEMO sessions (`B/ord_ff`) after FastEval's sessions and drills: from the first full session
  after the drills (Thu 24 is shortened, Fri 25 closed: realistically Sun 27 Dec 17:02, one-micro then multi-micro); needed when the
  evaluation is passed; R145's funded notes (backlog 1e) before funded real money.
- Live tools (owner 16 Dec ~18:20, decisions 13-14): FINAL Wed 19:30 (R156 READY AFTER FIXES; I148/I149 applied, confirmed): slot +
  morning checks `B/impl_livewatch/live_watch/` and hand-off helpers `B/impl_livehandoff/`; set up with the VPS from Saturday
  (SETUP_HOST.diff, INSTALL_LIVE.diff, RECOVERY.diff; live.env with an absolute LIVE_ENV path), in use from the first live trade.
- Holiday calendar (16 Dec ~20:40, web search, secondary sources NOT yet verified against CME's own table, which did not render: crosstrade.io, quantvps.com, lpfutures.com, docs.atomiktrading.io, pipback.com, marketframework.com): Thu 24 Dec equity index early close 12:15 CT (one source lists regular hours); Fri 25 Dec closed, reopen Sun 27 Dec 17:00 CT; Thu 31 Dec regular 16:00 close with no evening session; Fri 1 Jan closed, reopen Sun 3 Jan 17:00 CT. So the live evaluation pauses from Wed 23 Dec 17:00 (row off) to Sun 27 Dec 17:00 (owner switches it back on); verify on cmegroup.com/trading-hours during Saturday's setup.
- Shortened sessions (decision 16): Thu 24 Dec (check CME's calendar): the owner switches the live row off before 17:00 CT Wed 23 Dec;
  remind the owner in the session on Tue 22 Dec evening and Wed 23 Dec morning. Fee cap (decision 15): 4 attempts (~$625).

Wake timers (16 Dec 21:15, Fri swap wake added 23:25; `systemctl --user list-timers 'ats-wake-*'`): Thu 09:00 / 14:35 / 16:52, Fri 18 16:05 (record swap if not done Thursday), Sun 20 15:30, Mon 21 14:40, Tue 22 15:30, Wed 23 14:40 and 15:25. Each writes a FINDING that wakes the session's waiter. They are transient: after a reboot run `bash NOTES/wake_timers_1217.sh`.
