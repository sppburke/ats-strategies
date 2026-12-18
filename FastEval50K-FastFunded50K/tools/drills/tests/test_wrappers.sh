#!/usr/bin/env bash
# Offline fixtures for controller, desktop, guard and transport failures.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; D="$(dirname "$HERE")"
good=0; total=0
assert_ok() { total=$((total+1)); if eval "$2"; then echo "ok   $1"; good=$((good+1)); else echo "FAIL $1 (rc=$rc)"; fi; }
export DRILL_TEST_MODE=offline
TD="$(mktemp -d)" || exit 2
trap 'rm -rf "$TD"' EXIT
export DRILL_TEST_T="$TD/T"
export TD HERE DRILL_TEST_H="$TD/H" DRILL_TEST_W="$TD/W" DRILL_TEST_R0="$TD/R0" DRILL_TEST_SLEEP=0
export DRILL_TEST_GUARD="$TD/guard_clear.sh" DRILL_TEST_MASK="$HERE/stub_mask.py" DRILL_TEST_CT="2026-12-16T18:32:00"
export DRILL_FWD_Q=03-27 DRILL_FWD_M=MAR27
T="$TD/T"; H="$TD/H"; PB="$TD/R0/paper/box"; F="$TD/R0/fwd"; W="$TD/W"
mkdir -p "$T" "$H" "$PB/restore" "$PB/upkeep/state" "$F/win" "$F/upkeep" "$W/results"
export HOME="$TD/home" ATS_NT_LOGIN="$TD/test login" CANARY=DRILL_STUB_PRIVATE_VALUE
mkdir -p "$HOME/.config/ats"
printf '%s\n' "$CANARY" > "$ATS_NT_LOGIN"
printf '%s\n' "$CANARY" > "$HOME/.config/ats/ninjatrader-login.json"
printf 'exit 1\n' > "$TD/guard_clear.sh"
printf 'exit 0\n' > "$TD/block"
printf 'exit 42\n' > "$TD/error"
: > "$W/results/BOXCTL_OFF"
for f in hello start_nt nt_stage nt_sim_continue oobe_remind rf_chart_check; do echo '# timeout=30' > "$PB/restore/$f.py"; done
for f in fp_3_inspect_off fp_3_inspect_on conf_ok; do echo '# timeout=30' > "$H/$f.py"; done
cp "$HERE/stub_drill_state_eval.py" "$H/drill_state_eval.py"
echo 'state' > "$H/state_read.ps1"
printf 'echo nowUtc=x\n' > "$H/box_ps.sh"
printf 'ATS_LABEL_TITLE="Chart - ES MAR27"\nATS_LABEL_INSTRUMENT="ES 03-27"\n' > "$PB/upkeep/config.env"
printf 'contract() { echo "03-27 MAR27"; }\n' > "$F/upkeep/fwd_env.sh"
printf '# timeout=90\nTITLE = "__TITLE__"\n# INDICATOR=\n' > "$PB/restore/rf_chart_check.py"
printf '# timeout=420\n# CUTOFFS\n' > "$PB/rf_chart_up.py"
printf '# timeout=420\nKEEP = "__KEEP__"\n' > "$F/win/fwd_chart_close.py"
printf '# timeout=900\nTEST = __TEST__ # x\n# 12-26 DEC26\n' > "$F/win/fwd_chart_up.py"
printf '# timeout=600\nLIVE = __LIVE__\n# DEC26\n' > "$F/win/fwd_chart_mode.py"
echo '# timeout=60' > "$F/win/fwd_dismiss_rollover.py"
echo heartbeat > "$F/hb_live.ps1"; cp "$F/hb_live.ps1" "$F/hb_preflight.ps1"
cat > "$T/systemctl" <<'EOF'
#!/usr/bin/env bash
shift
echo "$*" >> "$TD/units"
case "$1" in
 list-units) [[ "$*" != *type=timer* ]] || echo 'ats-paper-morning.timer loaded active waiting' ;;
 show) echo inactive ;;
 stop) touch "$TD/paused" ;;
 start) touch "$TD/resumed"
        cat "$DRILL_TEST_R0/paper/box/upkeep/state/verified_nt_start.txt" > "$TD/start_at_resume" 2>/dev/null || : ;;
 is-active) [ -e "$TD/resumed" ] ;;
esac
EOF
cat > "$T/sleep" <<'EOF'
#!/usr/bin/env bash
if [[ "$SC" = interrupt && "$1" = 1 ]]; then kill -TERM "$PPID"; exit 1; fi
/bin/sleep "$@"
EOF
cat > "$T/date" <<'EOF'
#!/usr/bin/env bash
case "$1" in
  +%F) echo "$TEST_EVENING" ;;
  "+%F %T") echo "$TEST_EVENING 20:00:00" ;;
  +%s) if [ -n "${TEST_NOW:-}" ]; then echo "$TEST_NOW"; else exec /bin/date "$@"; fi ;;
  *) exec /bin/date "$@" ;;
esac
EOF
chmod +x "$T/systemctl" "$T/sleep" "$T/date"
export PATH="$T:$PATH"
cat > "$T/run.sh" <<'EOF'
#!/usr/bin/env bash
bn="$(basename "$1")"
echo "$bn" >> "$TD/jobs"
case "$bn" in
 drill_box_state.ps1)
   echo 'now_ct=2026-12-16 18:33:10'
   if [[ "$SC" != unknown ]]; then echo "ninjatrader_running=$(cat "$TD/nt")"; fi
   echo "ninjatrader_started_ct=2026-12-16 $(cat "$TD/start")"
   printf 'agent_running=True\nsession_active=True\nrunner_running=0\nrunner_stop_flag=True\nlabels_exists=True\n'
   [[ "$SC" = nodll ]] || echo "dll_sha256=$(cat "$TD/dll")"
   [[ "$SC" = nolabel ]] || echo "labels_sha256=$(cat "$TD/labels")" ;;
 hb_live.ps1|hb_preflight.ps1)
   bar="$(TZ=America/Chicago date +%FT%T)"
   [[ "$SC" != stale ]] || bar="$(TZ=America/Chicago date -d '1 hour ago' +%FT%T)"
   for m in ES NQ; do echo "FWD2 $m instrument=$m MAR27 session_day=$DAY last_bar_ct=$bar bar_age_s=1 coverage=building prior_cash=30"; done
   [[ "$SC" != badhb ]] || exit 5 ;;
 state_read.ps1) echo 'hb2.run=R3abc'; [[ "$SC" != offline && "$SC" != missed_sample ]] || exit 9 ;;
 *) echo STOP_FLAG_OK ;;
esac
EOF
cat > "$T/put.sh" <<'EOF'
#!/usr/bin/env bash
echo put.sh >> "$TD/jobs"
# Simulate noisy transports without reading or copying a file.
echo "$CANARY"; echo "$CANARY" >&2
[[ $# = 2 && "$1" = "${ATS_NT_LOGIN:-$HOME/.config/ats/ninjatrader-login.json}" &&
   -f "$1" && "$2" = C:/ats/secret/nt-login.json && "$SC" != login_put ]] || exit 8
EOF
cat > "$T/job.sh" <<'EOF'
#!/usr/bin/env bash
bn="$(basename "$1")"
echo "$bn" >> "$TD/jobs"
case "$bn" in
 order_cancel_any.py|pos_close_dryrun.py|pos_close_close.py)
   [[ "$1" = "$R/$bn" && -f "$1" ]] && grep -qx "# timeout=$2" "$1" || exit 9
   echo "DEMO123456 DUMMY_TEST_OFX_KEY" >&2
   case "$bn" in
     order_cancel_any.py)
       echo "final view of the order: masked"
       echo "account after: masked"
       echo "RESULT: TERMINAL (terminal: Cancelled; check the positions above)" ;;
     pos_close_dryrun.py)
       echo "Basic Entry: instrument MNQ MAR27, account DEMO"
       echo "RESULT: DRYRUN, nothing pressed (no open DEMO order)" ;;
     pos_close_close.py)
       echo "dialog title: masked"
       echo "RESULT: CONFIRMATION PENDING (one dialog left open; nothing else pressed)"
       echo '[exit 3]'; exit 0 ;;
   esac
   case "$SC" in
     running) echo '[job.sh] still running after 300 s'; exit 0 ;;
     transport) echo '[exit 0]'; exit 124 ;;
     duplicate_exit) echo '[exit 2]' ;;
   esac ;;
 conn_state_drill.py)
   if [ -e "$TD/click" ]; then
     n=$(wc -l < "$TD/reads"); echo read >> "$TD/reads"
     [[ "$SC" != delayed || $n -lt 2 ]] || { echo no > "$TD/sim"; rm -f "$TD/click"; }
     [[ "$SC" != reads || $n -ge 4 ]] || exit 9
   fi
   echo "SIM_CONNECTED=$(cat "$TD/sim")" ;;
 conn_disconnect_sim_drill.py)
   touch "$TD/click"
   if [ "$SC" = delayed ]; then exit 124; fi
   echo no > "$TD/sim"; echo ACTION=disconnect_clicked
   [[ "$SC" != timeout && "$SC" != retry ]] || exit 124 ;;
 conn_sim_connect_drill.py)
   if [[ "$SC" = retry && ! -e "$TD/retried" ]]; then touch "$TD/retried"; exit 9; fi
   [[ "$SC" != overrun ]] || /bin/sleep 2
   echo yes > "$TD/sim"; echo ACTION=connect_clicked ;;
 nt_exit_drill.py)
   [[ "$SC" != refuse ]] || { echo 'REFUSED DIALOG: STOP'; echo '[exit 4]'; exit 0; }
   [[ "$SC" = stuck ]] || echo 0 > "$TD/nt"
   [[ "$SC" != exit_timeout ]] || exit 124
   echo done ;;
 hello.py) echo 'job agent ok' ;;
 start_nt.py) echo 1 > "$TD/nt"; echo '18:33:00' > "$TD/start"; echo 'launched NT'
   if [[ "$SC" = changed ]]; then printf '%064d\n' 2 > "$TD/dll"; fi
   if [[ "$SC" = badstart ]]; then echo '[exit 1]'; exit 0; fi ;;
 nt_stage.py)
   if [[ "$SC" = ambiguous_* ]]; then
     [[ "$SC" = ambiguous_missing_overlay ]] || echo OVERLAY=0
     [[ "$SC" != ambiguous_duplicate_overlay ]] || echo OVERLAY=0
     [[ "$SC" = ambiguous_missing_stage ]] || echo STAGE=welcome_login
     [[ "$SC" != ambiguous_duplicate_stage ]] || echo STAGE=welcome_login
     [[ "$SC" != ambiguous_invalid_stage ]] || echo STAGE=unknown
   elif [[ "$SC" = launching && ! -e "$TD/mode" ]]; then
     touch "$TD/mode"; echo OVERLAY=0; echo STAGE=none
   elif [[ "$SC" = overlay* && ! -e "$TD/mode" ]]; then
     touch "$TD/mode"; echo OVERLAY=1
     if [[ "$SC" = overlay_login ]]; then echo STAGE=welcome_login; else echo STAGE=control_center; fi
   elif [[ "$SC" = login* && ( ! -e "$TD/mode" || "$SC" = login_back ) ]]; then
     touch "$TD/mode"; echo OVERLAY=0; echo STAGE=welcome_login
   else
     echo OVERLAY=0
     if [[ "$SC" = badmode && ! -e "$TD/mode" || "$SC" = login_mode && ! -e "$TD/continued" ]]; then
       echo STAGE=welcome_mode
     else echo STAGE=control_center; fi
   fi
   [[ "$SC" != badstage ]] || exit 9
   [[ "$SC" != stage_status ]] || { echo '[exit 1]'; exit 0; } ;;
 nt_login.py)
   echo "$CANARY"; echo "$CANARY" >&2
   [[ "$1" = "$DRILL_TEST_R0/paper/box/restore/nt_login.py" && "$2" = 110 ]] || exit 8
   [[ "$SC" != login_job ]] || { echo '[exit 2]'; exit 0; }
   [[ "$SC" != login_running ]] || { echo '[job.sh] still running after 110 s: login'; exit 0; }
   [[ "$SC" != login_timeout ]] || { echo '[exit 0]'; exit 124; } ;;
 nt_sim_continue.py)
   [[ "$SC" = login_mode && "$2" = 150 ]] || { echo '[exit 1]'; exit 0; }
   touch "$TD/continued" ;;
 close_announcement_drill.py) echo "announcement remaining: 0" ;;
 fp_3_inspect_off.py) [[ "$SC" != overrun ]] || /bin/sleep 2; echo "INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off" ;;
 fp_1_configure_drill.py) echo "missing: []"; echo "mismatched: []" ;;
 fp_2_press_ok_drill.py) echo "Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271" ;;
 fp_3_enable_drill.py) if [ "$SC" = notice ]; then cat "$HERE/notice.fixture"; exit 0; fi; echo "enabled accounts: ['DEMO']" ;;
 conf_ok_drill.py|conf_ok.py) echo "windows 1"; echo "acknowledged; still open: False" ;;
 fp_3_inspect_on.py) echo "INSPECTION OK: 271 rows, FastEval50K row 1 on, every other row off" ;;
 inventory.py)
   for k in ES NQ paper; do if grep -q "^ACTION = \"$k\"" "$1"; then echo 0 > "$TD/$k"; fi; done
   [[ "$SC" != duplicate ]] || exit 8
   echo "INVENTORY paper=$(cat "$TD/paper") ES=$(cat "$TD/ES") NQ=$(cat "$TD/NQ")" ;;
 check.py) echo INDICATOR=1; [[ "$SC" = partial ]] || echo "still open: False" ;;
 paper.py) echo 1 > "$TD/paper" ;;
 up.py) echo 1 > "$TD/ES"; echo 1 > "$TD/NQ" ;;
 fwd_dismiss_rollover.py) if [ "$SC" = rollover ]; then echo ROLLOVER_WARNINGS 1; else echo ROLLOVER_WARNINGS 0; fi ;;
 *) if grep -q 'MODE = ' "$1"; then
      if grep -q "MODE = 'PRE'" "$1"; then
        echo "BASELINE_JSON: $(cat "$TD/snap")"
      elif grep -q "MODE = 'POST'" "$1"; then
        grep -q "^CASH_ONLY = '0.94'" "$1" && grep -q "^ENTRY_CASH = '50689.64'" "$1" || exit 9
        echo 'drill arithmetic: kind D1 | pre_cash 50690.58 | gross -20.00 | final_cash 50668.70 | charges 1.88 | new_confirmedProfit 103.62 | new_modelProfit 103.50 | new_dayPnl -22.00'
        echo 'fee_check_ok=True'
        echo 'HISTORY_JSON: {}'; echo 'REPLACEMENT_JSON: {}'
      fi
      echo "RESULT: RECONCILED"
    elif grep -q 'KEEP = ' "$1"; then echo 'kept: []'
    elif grep -q 'label charts after' "$1"; then echo 0 > "$TD/paper"; echo 'label charts after: 0'
    elif grep -q 'CUTOFFS' "$1"; then echo 1 > "$TD/paper"
    elif grep -q 'INDICATOR=' "$1"; then if grep -qx 1 "$TD/paper"; then echo INDICATOR=1; else echo CHART=0; fi
    fi ;;
esac
echo '[exit 0]'
EOF
chmod +x "$T/job.sh" "$T/run.sh"

export SC=normal
fresh() {
  export SC="$1"
  O="$(mktemp -d "$TD/case.XXXXXX")"; E="$O/drill.env"
  : > "$TD/jobs"; : > "$TD/reads"; : > "$TD/units"
  rm -f "$TD/click" "$TD/retried" "$TD/resumed" "$TD/paused" "$TD/mode" "$TD/continued"
  echo yes > "$TD/sim"; echo 1 > "$TD/nt"; echo 17:30:00 > "$TD/start"
  for k in ES NQ paper; do echo 1 > "$TD/$k"; done
  printf '%064d\n' 1 > "$TD/dll"; printf '%064d\n' 3 > "$TD/labels"
  kind="${2:-D2}"
  today=2026-12-21
  [[ "$kind" != D1 && "$SC" != otherdate ]] || today=2026-12-16
  local fixture_build=v43 fixture_route=ordinary
  if [[ "$today" = 2026-12-21 ]]; then fixture_build=v45; fixture_route=post_drill; fi
  export TEST_EVENING="$today" DAY="$(date -d "$today +1 day" +%F)"
  cat > "$E" <<EOF
DRILL_KIND=$kind
H=$H
DH=$H
EVENING=$today
DAY=$DAY
CUT_DURATION_SEC=1
FAULT_MAX_SEC=180
RESTART_DOWN_SEC=0
START_BY=23:59:59
PREV_RUN=R2xyz
PREV_ROUTE=$fixture_route
MVID=17a49aca-e19b-4095-94d2-3b0aecb0c445
BUILD=$fixture_build
START_BALANCE=50565.08
PRE_CASH=50690.58
BASE_EXEC=5
DRILL=18:30
DRILL_SIDE=1
HOLD_MIN=10
WINDOW_OPEN=18:29:30
ENTRY_LATEST=18:33:00
EXIT_LATEST=18:45:00
END_BY=19:00:00
VERIFIED_RT=1.88
CASH_ONLY=0.94
COST=2.00
EOF
  printf 'consented_ct=%s 00:00:00\n' "$today" > "$O/owner_restart_consent.ok"
  echo "supervised_ct=$today" > "$O/owner_recovery.ok"
  echo "preserved_ct=$today" > "$O/workspace_saved.ok"
  exec 6> "$O/.watch.lock"; flock -n 6
  echo "$$" > "$O/watch.pid"; echo "$today $kind $$" > "$O/watch.start"
  echo R3abc > "$O/pause.ack"
  printf 'run=R3abc\nkind=%s\nevening=%s\n' "$kind" "$today" > "$O/ready_for_fault.txt"
  now="${today}T$(TZ=America/Chicago date +%T)"
  printf '{"phase":"IN_TRADE","fault_ready":true,"entry_cash":50689.64,"cash_series":[["18:30:05",50689.64]],"entry":{"id":"900001_1","seen":"18:30:05"},"legs":{"stop":"900002","target":"900003"},"exit":null,"hold":null,"end":null,"fault_started":null,"kind":"%s","evening":"%s","deadline":"%sT23:59:59","health_at":"%s","qualified_at":"%s","run":"R3abc"}' "$kind" "$today" "$today" "$now" "$now" > "$O/state.json"
}
invoke() { bash "$D/$1" "${@:2}" > "$TD/result" 2>&1; rc=$?; }
# 17 Dec: the fixture evening's 20:00 CT as epoch seconds, for scripts that compare `date +%s` with "$today $START_BY".
evening_now() { TZ=America/Chicago /bin/date -d "$TEST_EVENING 20:00:00" +%s; }
cutop=cut; [ -e "$D/transport.sh" ] || cutop=disconnect
fresh normal D1
# Probe initialization only. Even the reviewed kit cannot dispatch with missing overrides.
(unset DRILL_TEST_T; . "$D/transport.sh") >/dev/null 2>&1; rc=$?
assert_ok "missing transport cannot fall back" '[ "$rc" = 78 ]'
for script in 'drill_conn.sh status' 'charts_drill.sh status' 'nt_recover_drill.sh' 'enable_drill.sh t1' 'drill_reconcile.sh FLAT 2026-12-19' 'row_setup_drill.sh t1 50565.08 18:30 1 10 -1 -1'; do
  fresh normal
  DRILL_TEST_GUARD="$TD/block" invoke $script "$O"
  assert_ok "guard $script" '[ "$rc" = 7 ]'
done
DRILL_TEST_GUARD="$TD/error" invoke drill_conn.sh status "$O"
assert_ok "unexpected guard failure" '[ "$rc" = 7 ] && [ ! -s "$TD/jobs" ]'
printf 'echo >&2\nexit 1\n' > "$TD/noisy"
DRILL_TEST_GUARD="$TD/noisy" invoke drill_conn.sh status "$O"
assert_ok "guard exit 1 with even a newline blocks dispatch" '[ "$rc" = 7 ] && [ ! -s "$TD/jobs" ]'
fresh normal
DRILL_TEST_CT=2026-12-16T06:24:15 invoke drill_conn.sh status "$O"
assert_ok "job crossing next guard" '[ "$rc" = 7 ] && [ ! -s "$TD/jobs" ]'
# Execute the actual one-job runbook block with only offline dispatchers.
sed -n '/^# One requested emergency job$/,/^~~~/p' "$D/RUNBOOK_drills_fe.md" | sed '$d' > "$TD/one.sh"
for sc in cancel dryrun pending running transport duplicate_exit noisy block error overlap; do
  fresh "$sc"
  touch "$O/emergency"
  echo '{"manual_ids":{"900004":"900004_1"}}' > "$O/history.before.json"
  tool=order_cancel_any.py; order_id=900005
  g="$TD/guard_clear.sh"; ct=2026-12-16T18:32:00
  case "$sc" in
    dryrun) tool=pos_close_dryrun.py; order_id= ;;
    pending) tool=pos_close_close.py; order_id= ;;
    noisy|block|error) g="$TD/$sc" ;;
    overlap) ct=2026-12-16T06:18:26 ;;
  esac
  receipt="$O/${tool%.py}.private"
  [ -s "$TD/one.sh" ] && DRILL_TEST_GUARD="$g" DRILL_TEST_CT="$ct" R="$O" D="$D" tool="$tool" order_id="$order_id" \
    bash "$TD/one.sh" > "$TD/result" 2>&1
  rc=$?
  case "$sc" in
    noisy|block|error|overlap)
      assert_ok "requested tool guard $sc" '[ -s "$TD/one.sh" ] && [ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
      continue ;;
    cancel) assert_ok "cancel verdict preserved" '[ "$rc" = 0 ] && grep -q "^final view of the order:" "$receipt" &&
      grep -q "^account after:" "$receipt" && grep -q "^RESULT: TERMINAL" "$receipt"' ;;
    dryrun) assert_ok "dry run details preserved" '[ "$rc" = 0 ] && grep -q "^Basic Entry:" "$receipt" &&
      grep -q "^RESULT: DRYRUN," "$receipt"' ;;
    pending) assert_ok "pending dialog retained privately and blocked" '[ "$rc" != 0 ] && grep -q "^dialog title:" "$receipt" &&
      grep -qxF "[exit 3]" "$receipt" && ! grep -q "dialog title" "$TD/result"' ;;
    *) assert_ok "requested tool refuses $sc" '[ -s "$receipt" ] && [ "$rc" != 0 ]' ;;
  esac
  assert_ok "one requested $sc dispatch with both masks" '
    [ "$(cat "$TD/jobs")" = "$tool" ] && [ "$(stat -c %a "$receipt")" = 600 ] &&
    grep -qxF "DEMO <OFX_KEY>" "$receipt" && ! grep -E "DEMO[0-9]|DUMMY_TEST_OFX_KEY" "$TD/result" "$receipt"'
done
fresh normal
printf '%03100d\n' 1 > "$H/large.ps1"
invoke box_ps.sh "$H/large.ps1" 60
assert_ok "oversized rendered PowerShell" '[ "$rc" = 8 ] && [ ! -s "$TD/jobs" ]'
echo 'no header' > "$PB/restore/hello.py"
invoke nt_recover_drill.sh "$O"
assert_ok "external header required" '[ "$rc" != 0 ] && ! grep -qx hello.py "$TD/jobs"'
echo '# timeout=30' > "$PB/restore/hello.py"
fresh normal D1
printf 'if [ -s "$TD/jobs" ]; then exit 0; fi\nexit 1\n' > "$TD/change"
DRILL_TEST_GUARD="$TD/change" invoke row_setup_drill.sh d1 50565.08 18:30 1 10 1.88 0.94 "$O"
assert_ok "recheck guard before second dispatch" '[ "$rc" != 0 ] && grep -qx fp_1_configure_drill.py "$TD/jobs" && ! grep -qx fp_2_press_ok_drill.py "$TD/jobs"'
fresh normal D1
sed -i 's/R3abc/wrong/' "$O/ready_for_fault.txt"
invoke drill_conn.sh "$cutop" "$O"
assert_ok "cut rejects mismatched run" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
fresh normal D1
rm "$O/owner_recovery.ok"
invoke drill_conn.sh "$cutop" "$O"
assert_ok "D1 still requires the session supervision receipt" '[ "$rc" = 3 ] && [ ! -s "$TD/jobs" ]'
fresh normal D1
invoke drill_conn.sh "$cutop" "$O"
assert_ok "D1 cut verified and restored" '[ "$rc" = 0 ] && [ -s "$O/fault_ended.txt" ] && grep -qx yes "$TD/sim"'
for kind in D1 D2; do
  fresh overrun "$kind"
  sed -i 's/^FAULT_MAX_SEC=.*/FAULT_MAX_SEC=2/' "$E"
  if [ "$kind" = D1 ]; then invoke drill_conn.sh cut "$O"
  else invoke nt_restart_drill.sh restart "$E"; fi
  assert_ok "$kind late recovery withholds completion" '
    [ "$rc" != 0 ] && grep -qx yes "$TD/sim" && grep -qx 1 "$TD/nt" &&
    [ -e "$O/unresolved" ] && [ -s "$O/fault_failed.txt" ] && [ ! -e "$O/fault_ended.txt" ] &&
    ! grep -xE "SIMULATION CONNECTED|D2 restart verified" "$TD/result"'
done
for sc in timeout reads interrupt retry delayed missed_sample; do
  fresh "$sc" D1
  invoke drill_conn.sh "$cutop" "$O"
  assert_ok "D1 $sc recovery" '[ "$rc" != 0 ] && grep -qx yes "$TD/sim" && grep -qx conn_sim_connect_drill.py "$TD/jobs" && [ -f "$O/fault_failed.txt" ] && [ ! -e "$O/fault_ended.txt" ]'
done
fresh normal D1; echo no > "$TD/sim"
invoke drill_conn.sh "$cutop" "$O"
assert_ok "already disconnected" '[ "$rc" = 3 ]'
invoke drill_conn.sh connect "$O"
assert_ok "standalone recovery has no success marker" '[ "$rc" = 0 ] && [ ! -e "$O/fault_ended.txt" ]'
fresh normal D1; rm "$O/ready_for_fault.txt"
invoke drill_conn.sh "$cutop" "$O"
assert_ok "cut requires READY" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
fresh normal D1; sed -i 's/CUT_DURATION_SEC=1/CUT_DURATION_SEC=-1/' "$E"
invoke drill_conn.sh "$cutop" "$O"
assert_ok "invalid duration before transport" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
for sc in otherdate missing empty stale wrong-evening future symlink; do
  fresh "$sc"; c="$O/owner_restart_consent.ok"
  case "$sc" in
    missing) rm "$c" ;;
    empty) : > "$c" ;;
    stale) echo 'consented_ct=2025-01-01 00:00:00' > "$c" ;;
    wrong-evening) sed -i 's/^EVENING=.*/EVENING=2025-01-01/' "$E" ;;
    future) echo "consented_ct=$today 23:59:59" > "$c" ;;
    symlink) mv "$c" "$O/real"; ln -s "$O/real" "$c" ;;
  esac
  echo 0 > "$TD/nt"
  invoke nt_recover_drill.sh "$O"
  assert_ok "recover refuses $sc consent" '[ "$rc" = 3 ] && [ ! -s "$TD/jobs" ] && grep -qx 0 "$TD/nt"'
  : > "$TD/jobs"; echo 1 > "$TD/nt"
  invoke nt_restart_drill.sh restart "$E"
  assert_ok "restart refuses $sc consent" '[ "$rc" = 3 ] && [ ! -s "$TD/jobs" ]'
done
fresh normal
DRILL_TEST_GUARD="$TD/block" invoke nt_restart_drill.sh restart "$E"
assert_ok "guard restart" '[ "$rc" = 7 ]'
rm "$W/results/BOXCTL_OFF"
invoke nt_restart_drill.sh restart "$E"
assert_ok "controller off required" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
touch "$W/results/BOXCTL_OFF"
fresh normal
exec 4> "$W/results/.nt_recover.lock"; flock -n 4
invoke nt_restart_drill.sh restart "$E"
assert_ok "shared recovery lock busy" '[ "$rc" = 3 ] && [ ! -s "$TD/jobs" ]'
exec 4>&-
fresh normal
rm "$O/workspace_saved.ok"
invoke nt_restart_drill.sh restart "$E"
assert_ok "workspace preservation required" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
for mode in missing wrong symlink; do
  fresh normal
  case "$mode" in
    missing) rm "$O/owner_recovery.ok" ;;
    wrong) echo supervised_ct=2026-12-20 > "$O/owner_recovery.ok" ;;
    symlink) mv "$O/owner_recovery.ok" "$O/f"; ln -s f "$O/owner_recovery.ok" ;;
  esac
  invoke nt_restart_drill.sh restart "$E"
  assert_ok "D2 restart rejects $mode supervision" '[ "$rc" = 3 ] && [ ! -s "$TD/jobs" ]'
done
login_output_clean() {
  grep -rF -- "$CANARY" "$TD/result" "$O" >/dev/null
  [ "$?" = 1 ]
}
printf 'if grep -qx nt_stage.py "$TD/jobs"; then exit 0; fi\nexit 1\n' > "$TD/block_after_stage"
for sc in login login_mode launching login_back login_missing login_put login_job login_timeout login_running login_guard login_header overlay overlay_login \
          ambiguous_missing_overlay ambiguous_duplicate_overlay ambiguous_missing_stage ambiguous_duplicate_stage ambiguous_invalid_stage; do
  for mode in recover restart; do
    fresh "$sc"; echo no > "$TD/sim"
    export ATS_NT_LOGIN="$TD/test login" DRILL_TEST_GUARD="$TD/guard_clear.sh"
    if [ "$mode" = restart ]; then unset ATS_NT_LOGIN; fi
    # The real restore job declares 240 seconds, installs wait 110.
    echo '# timeout=240' > "$PB/restore/nt_login.py"
    case "$sc" in
      login_header) echo '# timeout=241' > "$PB/restore/nt_login.py" ;;
      login_missing) export ATS_NT_LOGIN="$TD/not-present" ;;
      login_guard) export DRILL_TEST_GUARD="$TD/block_after_stage" ;;
    esac
    if [ "$mode" = recover ]; then
      echo 0 > "$TD/nt"
      invoke nt_recover_drill.sh "$O"
    else
      invoke nt_restart_drill.sh restart "$E"
    fi
    assert_ok "$mode $sc keeps output and evidence private" 'login_output_clean'
    case "$sc" in
      login|login_back) expected=$'nt_stage.py\nput.sh\nnt_login.py\nnt_stage.py' ;;
      login_mode) expected=$'nt_stage.py\nput.sh\nnt_login.py\nnt_stage.py\nnt_sim_continue.py\nnt_stage.py' ;;
      launching) expected=$'nt_stage.py\nnt_stage.py' ;;
      login_job|login_timeout|login_running) expected=$'nt_stage.py\nput.sh\nnt_login.py' ;;
      login_put) expected=$'nt_stage.py\nput.sh' ;;
      *) expected=nt_stage.py ;;
    esac
    assert_ok "$mode $sc exact stage and submission sequence" '
      [ "$(grep -xE "nt_stage[.]py|put[.]sh|nt_login[.]py|nt_sim_continue[.]py" "$TD/jobs")" = "$expected" ]'
    if [ "$sc" = login_mode ]; then
      assert_ok "$mode welcome_login -> welcome_mode -> control_center" '
        [ "$rc" = 0 ] && grep -qx STAGE=welcome_login "$O/recover_stage_1.txt" &&
        grep -qx STAGE=welcome_mode "$O/recover_stage_2.txt" &&
        grep -qx STAGE=control_center "$O/recover_stage_3.txt" &&
        grep -qx yes "$TD/sim" && [ ! -e "$O/fault_failed.txt" ] &&
        { [ "$mode" = recover ] || [ -s "$O/fault_ended.txt" ]; }'
      continue
    fi
    if [ "$sc" = launching ]; then
      assert_ok "$mode explicit STAGE=none allows waiting for Control Center" '
        [ "$rc" = 0 ] && grep -qx STAGE=none "$O/recover_stage_1.txt" &&
        grep -qx STAGE=control_center "$O/recover_stage_2.txt" && grep -qx yes "$TD/sim"'
      continue
    fi
    if [ "$sc" = login ]; then
      assert_ok "$mode one login then Control Center and Simulation" '
        [ "$rc" = 0 ] && grep -qx STAGE=control_center "$O/recover_stage_2.txt" &&
        grep -qx yes "$TD/sim" && [ ! -e "$O/fault_failed.txt" ] &&
        { [ "$mode" = recover ] || [ -s "$O/fault_ended.txt" ]; }'
      continue
    fi
    if [ "$mode" = recover ]; then
      assert_ok "standalone $sc stops with 13" '[ "$rc" = 13 ]'
    else
      assert_ok "restart $sc keeps failure evidence" '[ "$rc" != 0 ] && [ -s "$O/fault_failed.txt" ] && [ -s "$O/d2_stopped.txt" ]'
    fi
    case "$sc" in
      login_back) reason="Login window returned" ;;
      login_missing) reason="Login file missing" ;;
      login_put) reason="Login hand-over failed" ;;
      login_job|login_timeout|login_running) reason="Login job failed" ;;
      ambiguous_*) reason="Ambiguous desktop state" ;;
      login_guard|login_header) reason="Login blocked" ;;
      overlay*) reason="Overlay detected" ;;
    esac
    last_job="${expected##*$'\n'}"
    assert_ok "$mode $sc STOP without further dispatch" '
      grep -qxF "STOP. $reason. Keep everything, report in the session and ask the owner." "$TD/result" &&
      [ -s "$O/recover_stage_1.txt" ] && [ ! -e "$O/fault_ended.txt" ] &&
      [ "$(tail -1 "$TD/jobs")" = "$last_job" ] &&
      grep -qx no "$TD/sim"'
    if [[ "$sc" = login_back || "$sc" = login_job ]]; then
      invoke nt_recover_drill.sh "$O"
      assert_ok "$mode no second submission on re-entry" '
        [ "$rc" = 13 ] && [ "$(grep -cxF put.sh "$TD/jobs")" = 1 ] &&
        [ "$(grep -cxF nt_login.py "$TD/jobs")" = 1 ] && login_output_clean'
    fi
  done
done
for sc in refuse stuck exit_timeout offline nodll changed badstage stage_status badstart badmode unknown normal; do
  fresh "$sc"; echo no > "$TD/sim"
  invoke nt_restart_drill.sh restart "$E"
  if [ "$sc" = refuse ]; then
    assert_ok "fixed STOP refusal survives masking" 'grep -qxF "REFUSED DIALOG: STOP" "$O/d2_exit.txt"'
  fi
  case "$sc" in
    normal) assert_ok "Control Center needs no hand-over or login" '! grep -xE "put[.]sh|nt_login[.]py" "$TD/jobs"'
      assert_ok "restart with offline and fresh process evidence" '[ "$rc" = 0 ] && [ -s "$O/fault_ended.txt" ] && [ -s "$O/d2_stopped.txt" ] && grep -qx yes "$TD/sim"'
      cp "$TD/jobs" "$TD/first_restart"
      invoke nt_restart_drill.sh restart "$E"
      assert_ok "duplicate Monday restart cannot dispatch another job" '[ "$rc" != 0 ] && cmp -s "$TD/jobs" "$TD/first_restart"' ;;
    exit_timeout|offline) assert_ok "D2 $sc restores NT without pass" '[ "$rc" != 0 ] && grep -qx start_nt.py "$TD/jobs" && grep -qx 1 "$TD/nt" && [ ! -f "$O/fault_ended.txt" ]' ;;
    nodll|unknown|refuse|stuck) assert_ok "D2 $sc no launch" '[ "$rc" != 0 ] && ! grep -qx start_nt.py "$TD/jobs" && [ ! -f "$O/fault_ended.txt" ]' ;;
    *) assert_ok "D2 $sc blocks pass" '[ "$rc" != 0 ] && grep -qx start_nt.py "$TD/jobs" && [ ! -f "$O/fault_ended.txt" ]' ;;
  esac
done
fresh normal
invoke nt_restart_drill.sh start "$E"
assert_ok "already running without exit evidence" '[ "$rc" != 0 ] && [ ! -f "$O/fault_ended.txt" ]'
fresh normal
rm "$O/ready_for_fault.txt"
invoke nt_restart_drill.sh restart "$E"
assert_ok "restart requires READY" '[ "$rc" != 0 ] && ! grep -qx nt_exit_drill.py "$TD/jobs"'
fresh normal
echo 'contract() { return 1; }' > "$F/upkeep/fwd_env.sh"
invoke charts_drill.sh close "$O"
assert_ok "contract resolution required" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ] && [ ! -e "$TD/paused" ]'
echo 'contract() { echo "03-27 MAR27"; }' > "$F/upkeep/fwd_env.sh"
for sc in nolabel duplicate; do
  fresh "$sc"
  invoke charts_drill.sh close "$O"
  assert_ok "chart abort $sc restores timers" '[ "$rc" != 0 ] && [ -e "$TD/resumed" ] && [ ! -e "$O/paper_labels_before.sha256" ]'
done
fresh normal
invoke charts_drill.sh close "$O"
assert_ok "close saves active timer and digest" '[ "$rc" = 0 ] && [ -s "$O/timers.before" ] && [ -e "$TD/paused" ] && cmp "$TD/labels" "$O/paper_labels_before.sha256"'
echo 'ninjatrader_started_ct=2026-12-16 17:30:00' > "$O/recover_state_after.txt"
echo stale > "$PB/upkeep/state/verified_nt_start.txt"
invoke charts_drill.sh restore "$O"
assert_ok "D2 timestamp verified before timer resume" 'grep -qx "2026-12-16 17:30:00" "$TD/start_at_resume" && [ -s "$O/charts.restored" ]'
assert_ok "restore both, verify new start and leave inactive units alone" '[ "$rc" = 0 ] && [ -e "$TD/resumed" ] && ! grep -q "start ats-fwd" "$TD/units" && [ -s "$PB/upkeep/state/verified_nt_start.txt" ]'
for sc in partial stale badhb rollover digest missing wrongstart; do
  fresh normal; invoke charts_drill.sh close "$O"
  SC="$sc"
  echo 'ninjatrader_started_ct=2026-12-16 17:30:00' > "$O/recover_state_after.txt"
  [[ "$sc" != wrongstart ]] || echo 'ninjatrader_started_ct=2026-12-16 17:30:01' > "$O/recover_state_after.txt"
  if [ "$sc" = digest ]; then
    printf '%064d\n' 99 > "$TD/labels"
    invoke charts_drill.sh close "$O"
    assert_ok "digest write once" '[ "$rc" != 0 ] && ! cmp -s "$TD/labels" "$O/paper_labels_before.sha256"'
  elif [ "$sc" = missing ]; then rm -f "$O/paper_labels_before.sha256"; fi
  invoke charts_drill.sh restore "$O"
  assert_ok "restore rejects $sc without timer start" '[ "$rc" != 0 ] && [ ! -f "$TD/resumed" ] && [ -f "$O/charts.failed" ] && [ ! -e "$O/charts.restored" ]'
  if [ "$sc" = partial ]; then assert_ok "forward attempted despite paper failure" 'grep -qx up.py "$TD/jobs"'; fi
done
fresh normal
invoke charts_drill.sh close "$O"
invoke charts_drill.sh abort "$O"
assert_ok "abort recovers without qualified restoration" '[ "$rc" = 0 ] && [ -e "$TD/resumed" ] && [ ! -e "$O/charts.restored" ] && grep -q "ABORT RECOVERY ONLY" "$TD/result"'
for pair in START_BALANCE=50565.09 DRILL=20:00 DRILL_SIDE=-1 HOLD_MIN=11 VERIFIED_RT=1.89 CASH_ONLY=0.95; do
  fresh normal D1
  sed -i "s/^${pair%=*}=.*/$pair/" "$E"
  invoke row_setup_drill.sh d1 50565.08 18:30 1 10 1.88 0.94 "$O"
  assert_ok "setup refuses $pair mismatch before dispatch" '[ "$rc" = 2 ] && [ ! -s "$TD/jobs" ]'
done
fresh normal D1
DRILL_TEST_T="$TD/T" DRILL_TEST_GUARD="$TD/guard_clear.sh" DRILL_TEST_MASK="$HERE/stub_mask.py" \
  bash "$D/row_setup_drill.sh" d1 50565.08 18:30 1 10 -1 0.94 "$O" >/dev/null 2>&1; rc=$?
assert_ok "invalid fee pair" '[ "$rc" = 2 ]'
invoke row_setup_drill.sh d1 50565.08 18:30 1 10 1.88 0.94 "$O"
assert_ok "row setup" '[ "$rc" = 0 ] && sha256sum < "$E" | cmp -s - "$O/row.ready"'
TEST_NOW="$(evening_now)" invoke enable_drill.sh d1 "$O"
assert_ok "clean enable skips notice" '[ "$rc" = 0 ] && ! grep -q conf_ok "$TD/jobs"'
fresh notice D1
TEST_NOW="$(evening_now)" invoke enable_drill.sh d1 "$O"
assert_ok "documented notice" '[ "$rc" = 0 ] && grep -qx conf_ok_drill.py "$TD/jobs"'
fresh normal D1; rm "$O/watch.start"
TEST_NOW="$(evening_now)" invoke enable_drill.sh d1 "$O"
assert_ok "no running watch START" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
fresh normal D1
invoke drill_reconcile.sh POST "$E" R3abc 50689.64
assert_ok "no baseline" '[ "$rc" = 2 ]'
printf '{"cash":50690.58,"start":50565.08,"floor":-2000,"confirmedProfit":125.5,"modelProfit":100,"dayPnl":80,"lastEod":"%s","exec_ids":[1,2,3,4,5],"order_ids":[1,2,3,4,5,6,7,8,9]}\n' "$today" > "$TD/snap"
invoke drill_reconcile.sh PRE "$E" -
assert_ok "first immutable PRE" '[ "$rc" = 0 ] && [ -s "$O/pre_first.json" ]'
invoke drill_reconcile.sh PRE "$E" -
assert_ok "cannot overwrite first PRE" '[ "$rc" != 0 ]'
invoke drill_reconcile.sh PRE "$E"
assert_ok "reject prior day before roll" '[ "$rc" != 0 ]'
sed -i "s/$today/$DAY/;s/-2000/-1874.5/;s/:100,/:125.5,/;s/:80,/:0,/" "$TD/snap"
sed -i 's/1,2,3,4,5/9,2,3,4,5/' "$TD/snap"
invoke drill_reconcile.sh PRE "$E"
assert_ok "reject changed PRE history" '[ "$rc" != 0 ]'
sed -i 's/9,2,3,4,5/1,2,3,4,5/' "$TD/snap"
invoke drill_reconcile.sh PRE "$E"
assert_ok "rolled baseline" '[ "$rc" = 0 ] && [ -s "$O/pre_baseline.json" ]'
python3 -I - "$O" "$today" "$DAY" <<'PY'
import json,sys
from pathlib import Path
d,today,day=Path(sys.argv[1]),sys.argv[2],sys.argv[3]
s=json.loads((d/"state.json").read_text())
s["outage_pair"]=[today+"T18:32:10",today+"T18:32:17"]
(d/"state.json").write_text(json.dumps(s))
for name,kind,hm in [("fault_started","disconnect","32:00"),("cut_start","disconnected","32:03"),
                     ("cut_verified","duration","33:03"),("fault_ended","reconnect","33:05")]:
    (d/(name+".txt")).write_text(f"utc={day}T00:{hm}Z\nkind=D1_{kind}\nrun=R3abc\nevening={today}\n")
PY
invoke drill_reconcile.sh POST "$E" R3abc 50689.64
assert_ok "POST renders both fee inputs and archives results" '[ "$rc" = 0 ] && [ -s "$O/history.json" ] && [ -s "$O/replacement.json" ]'
assert_ok "POST retains True fee receipt and final status" 'grep -qx fee_check_ok=True "$O"/reconcile_POST.* && grep -qxF "[exit 0]" "$O"/reconcile_POST.*'
fee_lines=$'fee_check_ok=False\nfee_check_ok=True suffix\n fee_check_ok=False\nfee_check_ok=false\n[exit 1]'
filtered=$(python3 -I "$D/job_result.py" drill_reconcile.py <<<"$fee_lines")
other=$(python3 -I "$D/job_result.py" other.py <<<"$fee_lines")
expected=$'fee_check_ok=False\n[exit 1]'
assert_ok "only exact reconciliation fee lines including False" '[[ "$filtered" == "$expected" && "$other" == "[exit 1]" ]]'

for rt in -1 0; do
  fresh normal D1
  sed -i "s/^VERIFIED_RT=.*/VERIFIED_RT=$rt/;s/^CASH_ONLY=.*/CASH_ONLY=-1/" "$E"
  invoke row_setup_drill.sh d1 50565.08 18:30 1 10 "$rt" -1 "$O"
  assert_ok "setup rejects reported fees with RT $rt" '[ "$rc" = 2 ] && [ ! -s "$TD/jobs" ]'
done
for cost in missing 1.88; do
  fresh normal D1
  sed -i '/^COST=/d' "$E"
  [ "$cost" = missing ] || echo "COST=$cost" >> "$E"
  invoke row_setup_drill.sh d1 50565.08 18:30 1 10 1.88 0.94 "$O"
  assert_ok "setup rejects B8 cost $cost" '[ "$rc" = 2 ] && [ ! -s "$TD/jobs" ]'
done
fresh otherdate D2
sed -i 's/DRILL=18:30/DRILL=20:00/' "$E"
d1="$TD/run_D1_${today//-/}"
mkdir "$d1"
mkdir "$d1/bracket"
echo 'DEFER D2' > "$d1/bracket/defer_d2"
invoke row_setup_drill.sh d2 50565.08 20:00 1 10 1.88 0.94 "$O"
assert_ok "late D1 bracket blocks D2 setup before dispatch" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
rm "$d1/bracket/defer_d2"
: > "$TD/jobs"
req="$(TZ=America/Chicago date -d "$today 18:45:15" +%s)"
req="$(date -u -d "@$req" +%FT%TZ)"
echo "$req" > "$d1/hold.request"
. "$HERE/stub_hold_path.sh" || exit 2
auth="$O/allowance.fixture"
for mode in absent wrong-request symlink; do
  case "$mode" in
    wrong-request) echo "authorize_extra_hold=D2 $today 2000-01-01T00:00:00Z" > "$auth" ;;
    symlink) echo "authorize_extra_hold=D2 $today $req" > "$TD/mock"; ln -sf "$TD/mock" "$auth" ;;
  esac
  invoke row_setup_drill.sh d2 50565.08 20:00 1 10 1.88 0.94 "$O"
  assert_ok "D2 setup deferred after D1 HOLD with $mode authorization" '[ "$rc" != 0 ] && [ ! -s "$TD/jobs" ]'
  : > "$TD/jobs"
done
echo "wrapper cases $total, as intended $good"
[ "$good" = "$total" ]
