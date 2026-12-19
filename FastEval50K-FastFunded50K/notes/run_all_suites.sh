#!/bin/bash
# Combined offline suites on copies of ALL deployed kits (19 kits, 30 suites), read-only sandbox, no network. Run after EVERY deploy
# (backlog 13). Usage: bash NOTES/run_all_suites.sh ; read $R/summary.txt, then rm -rf $R. Copies, never the deployed kits.
S=/mnt/data/ats-strategies-backtests/NOTES   # bw.sh lives here
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
N=/mnt/data/ats-strategies-backtests/NOTES
R=/mnt/data/ats-strategies-backtests/scratch_verify_suites
rm -rf "$R" && mkdir -p "$R/bot/tmp" "$R/logs" || exit 9
cd "$B" || exit 9
cp -a cal_fe rehearsal_fe ord_fe ord_ff impl_readiness session_off drills impl_drillrec impl_recswap impl_recrec \
      impl_ps51check impl_vpskit impl_ffready impl_livewatch impl_livehandoff impl_archive install_fe install_ff impl_livehost "$R/bot/" || exit 9
cp -p "$N/PLAN_1217_thursday.md" "$R/bot/"          # cal_fe test_thursday checks the live plan text (KIT/PLAN_1217_thursday.md)
find "$R" -name __pycache__ -prune -exec rm -rf {} +
find "$R" -type d \( -name 'receipt-*' -o -name 'before_*' -o -name 'prev_*' \) -prune -exec rm -rf {} +
A7=(--ro-bind /mnt/data/orderflox-research/box/a7 /mnt/data/orderflox-research/box/a7)
PW=(--dir /tmp/h --dir /tmp/h/.local --symlink /home/<user>/.local/pwsh /tmp/h/.local/pwsh --symlink /home/<user>/.dotnet-sdk /tmp/h/.dotnet-sdk
    --setenv HOME /tmp/h --setenv DOTNET_ROOT /home/<user>/.dotnet-sdk --setenv PATH /tmp/h/.local/pwsh:/home/<user>/.dotnet-sdk:/usr/local/bin:/usr/bin:/bin)
run() {  # run <name> <dir under bot or .> <pwsh 0|1> cmd...
  local name=$1 dir=$2 pw=$3; shift 3
  local extra=(); [ "$pw" = 1 ] && extra=("${PW[@]}")
  ( timeout 1800 bash $S/bw.sh --bind $R $R "${A7[@]}" "${extra[@]}" --setenv PYTHONDONTWRITEBYTECODE 1 --chdir "$R/bot/$dir" -- "$@" \
      > "$R/logs/$name.log" 2>&1; echo "rc=$?" >> "$R/logs/$name.log" ) &
}
run cal_eval    .  0 python3 -B cal_fe/tests/test_cal_eval.py
run cal_thu     .  0 python3 -B cal_fe/tests/test_thursday.py
run cal_morn    .  0 bash cal_fe/tests/test_morning.sh
run cal_watch   .  0 bash cal_fe/tests/test_watch_e2e.sh
run cal_rec     .  0 bash cal_fe/tests/test_reconcile.sh
run drills      .  0 env TMPDIR=$R/bot/tmp bash drills/tests/run_all.sh
run ord         .  0 python3 -B ord_fe/tests/test_ord.py
run ord_sunmon  .  0 python3 -B ord_fe/tests/test_sunmon.py
run ord_r165    .  0 python3 -B ord_fe/tests/test_r165.py
run sess        .  0 python3 -B session_off/tests/test_session.py
run sess_sunmon .  0 python3 -B session_off/tests/test_sunmon.py
run sess_cal    .  0 python3 -B session_off/tests/test_calibration.py
run readiness   .  0 python3 -IB impl_readiness/checks/test_review.py
run flat_env    .  0 python3 -IB install_fe/tests/test_flat_env.py
run thu_flat    .  0 python3 -IB rehearsal_fe/tests/test_thursday.py
run recrec      impl_recrec 0 python3 -IB test_verify_record_recovery.py
run ord_ff      .  0 env TMPDIR=$R/bot/tmp python3 -B ord_ff/tests/test_ord.py
run ord_ff_r165 .  0 env TMPDIR=$R/bot/tmp python3 -B ord_ff/tests/test_r165.py
run ffready     impl_ffready 0 python3 -B test_payout_check.py
wait
# PowerShell-backed suites after the others (keeps the machine load moderate)
run recswap     impl_recswap 1 python3 -IB recswap/test_record_swap.py
run drillrec    impl_drillrec 1 python3 -IB drillrec/test_record_install_drill.py
run ps51        impl_ps51check 1 python3 -IB ps51check/test_ps51check.py
run install_ff  install_ff 1 python3 -B tests/test_install_ff.py
run install_ff6 install_ff 1 python3 -B tests/test_v6.py
run c10         impl_vpskit/contingency_c10 1 python3 -B tests/test_matrix.py
run livewatch   impl_livewatch 1 python3 -B live_watch/tests/test_live_watch.py
run livepkg2    impl_livewatch 1 python3 -B live_watch/tests/test_livepkg2.py
run handoff     impl_livehandoff 1 bash ./test_offline.sh /tmp/h/.local/pwsh/pwsh
run archive     impl_archive 1 python3 -B archive/test_archive.py
wait
# c10pre copies impl_vpskit, impl_livewatch and impl_livehandoff while it runs: alone, after the suites that write
# temporary files into those kits (18 Dec: in parallel it raced the handoff suite's .NET pipe files, 6 copytree errors)
run c10pre      impl_vpskit/contingency_c10 1 python3 -B tests/test_preflight.py
wait
echo "ALL SUITES DONE $(TZ=America/Chicago date '+%T CT')"
for f in $(ls "$R"/logs/*.log | sort); do
  printf '%-12s ' "$(basename "$f" .log)"
  grep -E "SUITE|^(Ran|OK|FAILED)|^synthetic|^rc=|rows, |passed|wrapper cases" "$f" | tail -3 | tr '\n' ' ' | cut -c1-150; echo
done > "$R/summary.txt"
cat "$R/summary.txt"
