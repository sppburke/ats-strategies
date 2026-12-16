#!/bin/bash
# File-backed transport. Never execute or source a staged job.
set -eu
cd "$LAB"
event() { echo "$*" >> events; }
bad() { echo "$*" >>unexpected; exit 98; }
mode=$(cat mode)
name=$(basename "$1")
case "$0" in
  */run.sh)
    case "$name" in
      drill_box_state.ps1)
        event "probe $(cat nt)"
        echo "now_ct=$(date '+%F %T')"
        if [ "$mode" != unknown_count ] || [ -e launched ]; then echo "ninjatrader_running=$(cat nt)"; fi
        # session match 16 Dec — a process start timestamp is immutable
        # between probes, including when recovery crosses a second boundary.
        if [ ! -e original_start ]; then date -d yesterday '+%F %T' >original_start; fi
        if [ -e launched ] && [ "$mode" != same_start ]; then
          echo "ninjatrader_started_ct=$(cat launched)"
        else echo "ninjatrader_started_ct=$(cat original_start)"; fi
        printf 'agent_running=True\nrunner_running=0\nlabels_exists=True\n'
        if [ "$mode" = stop_absent ]; then echo runner_stop_flag=False; else echo runner_stop_flag=True; fi
        if [ "$mode" = desktop_inactive ]; then echo session_active=False; else echo session_active=True; fi
        echo "labels_sha256=$(cat labels)"
        if [ "$mode" != missing_dll ]; then printf 'dll_sha256=%064d\n' 4; fi ;;
      hb_live.ps1|hb_preflight.ps1)
        event heartbeat
        # session match 16 Dec — restore verifies the trading day, coverage
        # and prior sessions for each root, even on a fresh bar.
        day=$(sed -n 's/^DAY=//p' out/drill.env)
        last=$(date '+%FT%T'); age=0
        if [ "$mode" = stale ]; then last=$(date -d yesterday '+%FT%T'); age=86400; fi
        for m in ES NQ; do
          echo "FWD2 $m instrument=$m MAR27 last_bar_ct=$last bar_age_s=$age session_day=$day coverage=building prior_cash=30 callback_age_s=$age"
        done
        if [ "$mode" = heartbeat_rc ]; then exit 9; fi ;;
      *)
        if grep -q STOP_FLAG_OK "$1"; then event flag; echo STOP_FLAG_OK
        elif grep -q STUB_READ "$1"; then event state_read; cat state_read; [ "$mode" != offline_fail ]
        # session match 16 Dec — the local box_ps.sh stages manual_on via run.sh.
        elif grep -q STUB_HOLD "$1"; then event requested; exit 1
        else bad "$name"; fi ;;
    esac
    exit 0 ;;
  */job.sh) ;;
  *) bad "$name" ;;
esac
# Recognize rendered temporary files by the inert template's fixture tag.
tag=$(sed -n 's/^# STUB //p' "$1" | head -1)
if [ -f pre_reply ] && grep -q '^MODE = ' "$1"; then name=reconcile
elif [ -n "$tag" ]; then name="$tag"
elif grep -q 'label charts after' "$1"; then name=paper_close
elif grep -qE 'NinjaTrader windows gone|Are you sure you want to exit NinjaTrader' "$1"; then name=nt_exit_drill.py
fi
event "job $name"
case "$name" in
  # session match 16 Dec — the rendered inventory job can either read
  # chart state or close exactly one named chart. Reject unknown renderings.
  inventory.py)
    grep -qx 'TITLE = "Chart - ES MAR27"' "$1" && grep -qx 'MONTH = "MAR27"' "$1" || bad "$name"
    role=$(sed -n 's/^ACTION = "\([^"]*\)"$/\1/p' "$1")
    case "$role" in
      inventory|paper_status) ;;
      paper|ES|NQ)
        event "job ${role}_close"
        if [ "$(cat "$role")" != 1 ] || { [ "$role" = paper ] && [ "$mode" = close_failure ]; }; then
          echo '[exit 1]'; exit 0
        fi
        echo 0 >"$role" ;;
      *) bad "$role" ;;
    esac
    echo "INVENTORY paper=$(cat paper) ES=$(cat ES) NQ=$(cat NQ)" ;;
  reconcile)
    echo "BASELINE_JSON: $(cat pre_reply)"
    echo 'RESULT: RECONCILED' ;;
  conn_state_drill.py)
    if [ -e clicked ] && [ "$mode" = late ] && [ ! -e landed ]; then
      if [ -e polled ]; then echo no >sim; touch landed; event late_click
      else touch polled; fi
    fi
    if [ -e clicked ] && [ "$mode" = bad_reads ] && [ "$(grep -c '^read_failed' events)" -lt 4 ]; then
      event read_failed; exit 9
    fi
    event "status $(cat sim)"
    echo "SIM_CONNECTED=$(cat sim)" ;;
  conn_disconnect_sim_drill.py)
    touch clicked
    if [ "$mode" != late ]; then echo no >sim; fi
    echo ACTION=disconnect_clicked
    case "$mode" in
      timeout|late) echo '[job.sh] still running'; exit 124 ;;
    esac ;;
  conn_sim_connect_drill.py)
    if [ "$mode" = retry ] && [ ! -f retried ]; then touch retried; echo '[exit 9]'; exit 0; fi
    echo yes >sim
    echo ACTION=connect_clicked ;;
  nt_exit_drill.py)
    cp -- "$1" "$LAB/staged_exit.py"
    echo 0 >nt
    if [ "$mode" = exit_timeout ]; then echo '[job.sh] still running'; exit 124; fi
    echo done ;;
  hello.py) echo 'job agent ok' ;;
  start_nt.py)
    date '+%F %T' >launched; echo 1 >nt; echo 'launched NT'  # session match 16 Dec
    if [ "$mode" = start_rc ]; then echo '[exit 0]'; exit 9; fi ;;
  nt_stage.py)
    printf 'OVERLAY=0\nSTAGE=control_center\n'
    if [ "$mode" = stage ]; then echo '[exit 1]'; exit 0; fi ;;
  close_announcement_drill.py) echo 'announcement remaining: 0' ;;
  paper_check)
    echo "CHART=$(cat paper)"
    echo "INDICATOR=$(cat paper)"
    if [ "$mode" = still_open ]; then echo 'still open: True'; else echo 'still open: False'; fi ;;
  paper_up)
    if [ "$mode" = paper_failure ]; then echo '[exit 1]'; exit 0; fi
    echo 1 >paper ;;
  paper_close) if [ "$mode" = close_failure ]; then echo "[exit 1]"; exit 0; fi; echo 0 >paper; printf 'label charts before: 1\nlabel charts after: 0\n' ;;
  fwd_close)
    if grep -q 'KEEP = ""' "$1"; then event empty_keep; fi
    echo 'kept: []' ;;
  # session match 16 Dec — inventory must see both restored roots.
  fwd_up) echo 1 >ES; echo 1 >NQ; echo done ;;
  fwd_mode) echo done ;;
  rollover) if [ "$mode" = rollover ]; then echo 'ROLLOVER_WARNINGS 1'; else echo 'ROLLOVER_WARNINGS 0'; fi ;;
  fp_1_configure_drill.py) printf 'missing: []\nmismatched: []\n' ;;
  fp_2_press_ok_drill.py) echo 'Saved: top row DEMO / FastEval50K / MNQ 03-27, disabled | total grid rows 271' ;;
  fp_3_enable_drill.py) echo "enabled accounts: ['DEMO']" ;;
  conf_ok*.py) echo 'windows 0' ;;
  # session match 16 Dec — job_result and d2_row require exact row evidence.
  fp_3_inspect_off.py) echo 'INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off' ;;
  fp_3_inspect_on.py) echo 'INSPECTION OK: 271 rows, FastEval50K row 1 on, every other row off' ;;
  tabs_full*.py)
    echo 'SUMMARY: DEMO orders 12, non-terminal 0 | DEMO positions 0 | DEMO executions 7 | cash 50668.70'
    echo 'RESULT: COMPLETE' ;;
  *) bad "$name" ;;
esac
echo '[exit 0]'
