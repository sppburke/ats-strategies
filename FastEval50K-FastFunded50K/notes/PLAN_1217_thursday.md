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
| 14:35 wake | A0 | `bash I/stage_fe.sh v44` again (TAG becomes 1217) | `src = v44`, header DONE |
| before 15:30 | A0a/A0b | A0a: the predecessor FastPass50K folder with the OLD tools (`B/rehearsal`), REF `H/1216_sr_a0a_142158.txt` (dry run Wed 19:1x: A0A STATE UNCHANGED, ALL RUNS STOPPED (1 runs)); A0b: no DEMO FastPass50K or FastEval50K row (A13 removed it). The FastEval50K folder is empty since AR | as RUNBOOK_fe.md |
| before 16:00 | A1 | `bash I/launch_fe.sh` (upgrade v43 -> v44) | INSTALL DONE, every step passing |
| 16:52 wake | A2-A13 | flat tests with v44 (`DAY=2026-12-18`); `diag_conn.py` after A4 and A11 (the pair may still appear: C4 defers and clears it) | all PASS |
| by 18:05 | B0-B2 | calibration for 18:30 (RUNBOOK_cal_fe.md; P3 evaluated with the C4-aware tools); `ats-chain-b8` after B0 | watch running |
| ~18:50 | W | END finding -> tell the owner -> owner switches the calibration row off -> `bash C/cal_morning.sh R/cal.env` (B7) -> B8 (chain) -> M4 removal | as before |

If v44 is not approved and deployed by ~14:30: keep v43, no calibration Thursday (it would hold), and repeat this plan on Friday's break.

## Friday 18 Dec to Wednesday 23 Dec

- Fri 16:00: FastFunded50K v5 Analyzer check (`IF/stage_ff.sh v5` at the 15:25 wake ats-wake-1218f, then `IF/launch_ff.sh`): v5 approved
  (R155 FF5 READY), its tools deployed and V5 pinned on Wed 16 Dec ~18:58 (RUNBOOK_ff.md, Friday heading).
- Sat 19 Dec (owner): LucidPro 50K purchase + VPS per `NOTES/SATURDAY_1219.md` (its STOP conditions first).
- Sun 20 Dec 17:02: one-micro ordinary row ON (`O/RUNBOOK_ord_fe.md`, B8's fee values; Monday's trading date).
- Mon 21 Dec: owner switches off after the 14:35 check; 17:02 multi-micro row ON (MaxMicros 40; Tuesday's trading date).
- Tue 22 Dec: owner switches off after the 14:35 check; drills that evening per `D/RUNBOOK_drills_fe.md` (D1 18:30, D2 ~20:00 only after
  a clean D1; owner present ~18:15-21:30; D2's restart consent in the session).
- Wed 23 Dec: the first live trade (Stage 2, MaxMicros 1) only with the owner's explicit go after the drills; C4 re-verified on the Lucid
  connection at its Stage 1 flat start (GOLIVE C4). Thu 24 Dec is a shortened session (GOLIVE P6).
- FastFunded50K: v5 = v4 + the same C4 change before its DEMO sessions (`B/ord_ff`, after FastEval's sessions and drills): I144.
- Live tools (owner 16 Dec ~18:20, decisions 13-14): FINAL Wed 19:30 (R156 READY AFTER FIXES; I148/I149 applied, confirmed): slot +
  morning checks `B/impl_livewatch/live_watch/` and hand-off helpers `B/impl_livehandoff/`; set up with the VPS from Saturday
  (SETUP_HOST.diff, INSTALL_LIVE.diff, RECOVERY.diff; live.env with an absolute LIVE_ENV path), in use from the first live trade.
- Shortened sessions (decision 16): Thu 24 Dec (check CME's calendar): the owner switches the live row off before 17:00 CT Wed 23 Dec;
  remind the owner in the session on Tue 22 Dec evening and Wed 23 Dec morning. Fee cap (decision 15): 4 attempts (~$625).
