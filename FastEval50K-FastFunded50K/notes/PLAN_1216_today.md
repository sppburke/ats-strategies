# Wednesday 16 Dec 2026: FastEval50K install, flat tests and the first calibration TONIGHT (DEMO, simulated)

Owner, 16 Dec ~09:30: "FastEval today, calibrate tonight (Recommended)" (v41 if its single review R140 finds nothing that blocks a
normal calibration by ~14:30, otherwise v40; flat tests from 17:00; calibration 18:30 tonight if they pass by ~18:05, otherwise
Thursday 18:30; the owner switches the row off Thursday morning). This replaces the v33 plan of RUNBOOK_1216_evening.md (not run).
B = /mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot, I = B/install_fe, H = B/rehearsal_fe, OLD = B/rehearsal, C = B/cal_fe.
J = `bash /mnt/data/orderflox-research/box/a7/job.sh <script> <timeout>` piped through the key mask and `sed -E 's/DEMO[0-9]+/DEMO/g'`.

## Gate by 14:30 (each logged in LOG.md)

**Owner, 16 Dec 11:14: "v43 if approved, else v41 (Recommended)".** DONE 11:43: v43 chosen (R144 AFTER FIXES, §2.1 applied = R144's
tested source f46772fd..., compile fasteval_1216l clean, harness passing; stager v43 arm deployed, V43 pinned; A0 staged 11:41, header
test DONE). Next: A0a by 15:30, A0b by 15:50, launch_fe.sh before 16:00. The rule as written:
- v43 if R144 (`reports/R144_fasteval_live40.md`) ends `RESULT: V43 READY FOR ORDINARY DEMO OBSERVATIONS` (or `... AFTER FIXES` with the
  small patches applied by the session to `B/impl_v43/FastEval50K.cs` and `B/review_live40/FastEval50K_v43.cs`, the reviewed copy kept as
  `FastEval50K_v43_as_reviewed.cs`, recompiled clean on the box, the v43 harness passing) and `RESULT STAGER: DELTA READY` (or after its
  fixes). Then `bash B/review_stagev43/deploy_v43.sh` (deploys the stager's v43 arm, old one kept as `.before_v43`, and pins `V43=` the
  approved file; with R144 code patches: `PATCHED=<sha256> bash ...` after the recompile and harness), and A0 below is `bash I/stage_fe.sh v43`.
- Otherwise v41 exactly as below (already approved by R140 and staged by the R141 stager).


1. Build: R140 `RESULT: INSTALL V41 TODAY` -> v41 (`V41=<v41 sha256>` into I/pins.env); `... AFTER FIXES` -> v41 only if the fixes
   are small and local, applied by the session (patched source also as `B/review_live38/FastEval50K_v41.cs`, the reviewed copy kept as
   `FastEval50K_v41_as_reviewed.cs`), recompiled clean on the box and the v41 harness passes; otherwise v40. `INSTALL V40 INSTEAD` -> v40.
2. Stager: R141 `DELTA READY` -> deploy `B/review_stagev41/stage_fe.sh.proposed` as I/stage_fe.sh (only for v41; v40 needs no change).
3. `results/BOXCTL_OFF` present; no other box job 14:50-19:00.

## Steps

| Time | Step | Command | Pass |
|---|---|---|---|
| 14:50 | A0 | `bash I/stage_fe.sh v43` if approved by 14:30, else `v41` (or v40) | `src = <BUILD>`; header test `INSTALL 1216 DONE`, no STOP |
| by 15:30 | A0a | REF = `OLD/1215_sr_diag_stop_204059.txt` (the last full read after the previous sequence, 15 Dec, ended: no Wednesday sequence ran; owner's decision above; the same reference the approved Wednesday A0a used). `f=H/1216_sr_a0a_<HHMMSS>.txt; bash OLD/box_ps.sh OLD/state_read.ps1 90 "" > $f`; only on exit 0: `python3 H/a0a_check.py $f $REF` and `python3 OLD/runs_check.py $f` | `A0A STATE UNCHANGED`; `ALL RUNS STOPPED` |
| by 15:50 | A0b | J `H/fp_5_old_class_remove.py 300` (the v31 row), then J `H/fp_5_old_class_check.py 300` and J `H/fp_5_remove_old_check.py 300` | rows 271 -> 270; `DEMO FastPass50K rows: 0`, `DEMO FastEval50K rows: 0`, `enabled accounts: []` |
| before 16:00 | A1 | `bash I/launch_fe.sh` (background; installs once at 16:00:15) | every step 1-12 (RUNBOOK_fe.md A1) |
| from 17:00 | A2-A13 | `H/FLAT_fe_checklist.md` with `DAY=2026-12-17` | every step; after A4 and A11: `python3 -I C/diag_conn.py <that SR>` -> `CONNECTING AT START: no` |
| by 18:05 | B0-B1 | RUNBOOK_cal_fe.md: `R=C/run_20261216`, cal.env (EVENING=2026-12-16, DAY=2026-12-17, PREV_RUN = A11's run, PREV_ROUTE=r2, MVID, BUILD, H, CH, START_CASH=50565.08, BASE_EXEC=5, times as in the runbook); `bash H/row_setup.sh cal 50565.08 18:30 1` | `ROW READY (disabled): cal` |
| right after B0 | B8 chain | `systemd-run --user --unit ats-chain-b8 --working-directory=W /usr/bin/bash C/chain_b8.sh R` (waits for `R/morning_summary.txt`; on ALL CHECKS PASSED builds review_calev and starts R149 = B8 on Codex; otherwise FINDING, owner decides) | unit active |
| 18:06-18:12 | B2 | start `ats-cal-watch` and `ats-cal-morning` (`--on-calendar='2026-12-17 *:00/10:00'`), wait for the START finding, `bash C/enable_cal.sh cal`, then `touch R/enable.ok` (only on `ROW ON: cal`) or `R/enable.failed` | the watch takes over |
| 18:12-18:55 | B3-B5 | the watch | END finding; report to the owner |
| Thu 17 Dec | B6-B8 | the OWNER switches the row off by hand; the poll runs the checks; evidence review | ALL CHECKS PASSED |

If A13 ends later than ~18:00, B0-B2 move to Thursday (B2 18:06-18:12 Thursday; the flat tests count).
Any A failure: A-abort (RUNBOOK_fe.md) and no calibration.

## In parallel today (two agent lanes: one Codex, one agy)

- Codex: R140 (v41 review) -> R141 (stager v41) -> I125 (install_ff: FastFunded50K's Analyzer-check installer) -> R142 (FastFunded50K
  v3 + install_ff, one review).
- agy: I124 (FastFunded50K v3 on v41) -> then the shared multi-micro round's preparation.
- Thursday 16:00 break: FastFunded50K's Analyzer check (`install_ff`, v3 if R142 accepts it, else v2); needs the calibration row
  switched off first (no enabled row).

## After the calibration END tonight (owner 15:25 "Yes, tonight ~19:00", optional since the 15:45 correction)

W1-W5 of `NOTES/PLAN_1217_thursday.md` ("Wednesday night"): tell the owner in the session; the owner checks positions and orders and
switches the calibration row off; `bash C/cal_morning.sh R/cal.env` (B7, manual); `ats-chain-b8` starts R149 (B8) by itself; then M4
(calibration row removed). No ordinary row tonight: the reviewed ordinary kit starts at a 17:00 reopen (first ordinary date: Friday).
