# Thursday 17 Dec 2026: plan (written 16 Dec ~12:05 CT; adjust after tonight's results)

Paths: W=`/mnt/data/ats-strategies-backtests/2026-12-08-per-future`, B=`/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot`,
C=`B/cal_fe`, R=`C/run_20261216` (tonight's calibration run folder), I=`B/install_ff`.

State going in (16 Dec): FastEval50K **v43** (f46772fd...) installed at 16:00 on 16 Dec (if A1-A13 passed), calibration armed for 18:30
(RUNBOOK_cal_fe.md B0-B5). FastFunded50K **v4** (1ffa8c4f...) approved by R145 after its two exact fixes, tools deployed, `V4` pinned.

## Morning (owner, then automated)

| Step | Who | What | Pass |
|---|---|---|---|
| M1 | owner | Check positions and orders on DEMO, then clear Enabled on the calibration row (RUNBOOK_cal_fe.md B6). Agents never switch it off. | row off |
| M2 | morning poll | B7 runs by itself once the switch-off is seen (`C/cal_morning.sh`, units from B2; reminders 12:00 and 16:00). Manual rerun: `bash C/cal_morning.sh R/cal.env` | `RESULT: ALL CHECKS PASSED` in `R/morning_summary.txt`; else the owner decides |
| M3 | Codex | B8: one independent review of the evidence in R (observations, verdicts, reconciliation; commissions and cash checked by hand against the database rows the reconciliation printed: BACKLOG item 4). Output: the fee model (reported commission or cash-only) and the values for `VerifiedRoundTurn`, `CashOnlyEntryPerMicro`, `CostPerMicro` for ordinary DEMO trades, anomalies, YES/NO. Write the brief from RUNBOOK_cal_fe.md B8 once `R/morning_summary.txt` exists. | review done |
| M4 | session | After B8 and before any next start: the release of a manual switch (if any; `manual_release.ps1` with B7's REL argument) and the removal of the calibration row (UI job). | row removed |
| M5 | owner (AskUserQuestion) | (a) How the ordinary DEMO qualification runs (GOLIVE R5; R143 §5 items 2-3): one micro first, then multi-micro; unattended with morning checks, or with an automated watch; when to start (after 16:50). (b) GOLIVE R5 / U10 "All drills": are live connection-cut and NinjaTrader-restart drills on v43 still required before the purchase, or does the ordinary DEMO run suffice? Recommended option first, facts in the question. | answers logged |

## 16:00 break: FastFunded50K v4 Analyzer check (owner: "Thursday 16:00 break"; "Newest approved build")

Preconditions: no enabled row (the calibration row off and removed; no ordinary FastEval row enabled before 16:50). Done 16 Dec
12:05: R147's delta (install_ff.sh accepts the installed FastEval v43 as predecessor) is deployed, so step 4 accepts v43.

| Time | Step | Command | Pass |
|---|---|---|---|
| before 15:50 | F0 | log the build choice (v4) in LOG.md; `bash I/stage_ff.sh v4` | `src = v4`, header test DONE, no STOP |
| before 16:00 | F1 | `bash I/launch_ff.sh` (waits for 16:00, runs install_ff.sh once; RUNBOOK_ff.md) | installer exit 0; check_meta + check_funded OK (`FastFunded50K: funded range COMPLETE ...`, both CSVs equal to the v11 reference with the four exceptions) |
| after | F2 | record the installed-module and Analyzer evidence (R145 §6: the funded DEMO qualification follows) | logged |

If the owner has not switched the calibration row off by 16:00, the check moves to Friday's break (it needs no enabled row).

## Evening

- Ordinary DEMO observations per M5's answer, after 16:50 only.
- Go-live C4 (startup deferral for scheduled starts): decide from tonight's `diag_conn.py` after A4 and A11 (`CONNECTING AT START: yes` makes C4
  a code item for the next round; `no` leaves it to the Lucid flat start).
