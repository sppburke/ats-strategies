#!/usr/bin/env bash
# wake_timers_1217.sh: (re)create the session's wake timers for 17-23 Dec 2026 (owner decisions 1-22, NOTES/FASTEVAL50K_STATE.md).
# The ats-wake-* timers are TRANSIENT systemd user units (systemd-run): a reboot of this machine deletes them. Run this after a reboot
# (or any time: it replaces each timer with the same name). Timers whose time has passed are skipped. Each timer writes a FINDING
# through /mnt/data/orderflox-research/box/wake.sh, which wakes the session's waiter (lib/perfuture_wait.sh).
set -u
WK=/mnt/data/orderflox-research/box/wake.sh
now=$(date +%s)
mk() { # unit calendar kind message
  [ "$(date -d "$2" +%s)" -gt "$now" ] || { echo "skip ats-wake-$1 ($2 has passed)"; return 0; }
  systemctl --user stop "ats-wake-$1.timer" "ats-wake-$1.service" 2>/dev/null
  systemctl --user reset-failed "ats-wake-$1.timer" "ats-wake-$1.service" 2>/dev/null
  systemd-run --user --unit "ats-wake-$1" --description "Wake an agent: $3" --on-calendar "$2" /usr/bin/bash "$WK" "$3" "$4" >/dev/null 2>&1 \
    && echo "set ats-wake-$1 at $2" || echo "FAILED ats-wake-$1"
}
mk 1217m "2026-12-17 09:00:00" fe_thu_morning "Thursday 17 Dec morning: check in LOG.md that the overnight fix rounds from the preflights I168/I169 (I170a flat kit, I170b calibration kit, I171 record swap, and the Sunday-Monday rounds) were verified and deployed; do NOT redeploy the older rounds R157/I163a/I163b (superseded, already deployed); re-run the combined offline suites on the deployed kits; then the 14:35 staging per NOTES/PLAN_1217_thursday.md"
mk 1217c "2026-12-17 14:35:00" fe_thu_v44_stage "Thursday 17 Dec 14:35: restage v44 (bash B/install_fe/stage_fe.sh v44), A0a/A0b checks, then bash B/install_fe/launch_fe.sh for the 16:00 install (else keep v43 and move the calibration); NOTES/PLAN_1217_thursday.md"
mk 1217d "2026-12-17 16:52:00" fe_thu_v44_flat "Thursday 17 Dec: v44 install result in TODAY's launcher log I/install_run_<HHMMSS>.log (INSTALL 1217 DONE, exit 0; not Wednesday's 160024 log); A2 only after that; flat tests A2-A13 from 17:00 per B/rehearsal_fe/FLAT_fe_checklist.md (DAY=2026-12-18); stop ats-buildsnap.timer before B0; calibration B0-B2 for 18:30 (RUNBOOK_cal_fe.md). After the END the SESSION switches the calibration row off (B6, decision 21; any doubt: no switch-off, ask the owner), B7 once, the B8 chain, M4 row removal by the session, then the record swap (decision 20) if every prerequisite holds; restart ats-buildsnap.timer after B6"
mk 1218s "2026-12-18 16:05:00" fe_fri_recswap "Friday 18 Dec 16:05: only if the record swap did not complete Thursday night: check B7 (ALL CHECKS PASSED), B8 (RESULT: FEE MODEL VERIFIED) and M4 (ROW REMOVED OK), then run the record swap per B/impl_recswap/recswap/RUNBOOK_record_swap.md (from B/impl_recswap: bash recswap/record_swap_fe.sh cal_recovery_20261218), outside the guard windows; otherwise report what blocks it"
mk 1220s "2026-12-20 15:30:00" fe_sun_ordinary "Sunday 20 Dec: record swap done and verified (decision 20)? Then the one-micro ordinary row for Monday's trading date per B/ord_fe/RUNBOOK_ord_fe.md: complete disabled-row setup and scheduling before 17:02, row ON 17:02, startup.state right after the start (D1's P3 input); NOTES/PLAN_1217_thursday.md"
mk 1221a "2026-12-21 14:40:00" fe_mon_shutdown_drills "Monday 21 Dec: after the 14:35 check the SESSION switches the one-micro row off and removes it (decisions 20-21; ord_fe RUNBOOK Monday shutdown, P6 270 rows), exports history.before.json for D1, then runs the drills ALONE (decision 22, B/drills/RUNBOOK_drills_fe.md: D1 18:30, D2 ~20:00 only after a clean D1), then the readiness review (B/impl_readiness/RUN.md)"
mk 1222a "2026-12-22 15:30:00" fe_tue_multimicro "Tuesday 22 Dec: the readiness review result and the owner's go for the first live 1-micro trade (ask; never assume). DEMO multi-micro row for Wednesday's trading date per B/ord_fe/RUNBOOK_ord_fe.md (setup before 17:02). Remind the owner in the session: live row off before 17:00 CT Wed 23 (shortened Thu 24, decision 16)"
mk 1223a "2026-12-23 14:40:00" fe_wed_off "Wednesday 23 Dec: after the 14:35 check the SESSION switches the FastEval50K multi-micro DEMO row off (decision 21), so the 15:25 FastFunded install finds no enabled row; remind the owner in the session: live row off before 17:00 CT (decision 16)"
mk 1223f "2026-12-23 15:25:00" ff_wed_stage "Wed 23 Dec: FastFunded50K v5 Analyzer install (moved from Fri 18 so the FastEval50K DEMO evidence Thu 17 - Wed 23 keeps one loaded module id; I156 S1 / I157 1.1). After the session has switched the FastEval50K multi-micro DEMO row off (14:40 wake, decision 21): no enabled row; log the build choice v5; bash B/install_ff/stage_ff.sh v5; bash B/install_ff/launch_ff.sh before 16:00 (RUNBOOK_ff.md). FastFunded DEMO sessions from Sun 27 Dec 17:02 (impl_ffready/DEMO_PLAN_ff.md)."
systemctl --user list-timers 'ats-wake-*' --no-legend | awk '{print $1, $2, $3, $(NF-1)}'
