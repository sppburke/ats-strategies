#!/usr/bin/env bash
set -uo pipefail
D="$(cd "$(dirname "$0")" && pwd)"
. "$D/transport.sh" || exit 78
PB="$R0/paper/box"; PU="$PB/upkeep"; F="$R0/fwd"
CMD="${1:-}"; OUT="${2:-}"
[[ "$CMD" =~ ^(status|close|restore|abort)$ && -d "$OUT" ]] || exit 2
td="$(mktemp -d)" || exit 2
timers="$OUT/timers.before"
resume=0
restore_timers() {
  local t bad=0
  [ -f "$timers" ] || return 1
  while IFS= read -r t; do
    [[ "$t" =~ ^ats-(paper|fwd)-[A-Za-z0-9_.@-]+\.timer$ ]] || return 1
    unit_ctl start "$t" && unit_ctl is-active --quiet "$t" || bad=1
  done < "$timers"
  return "$bad"
}
cleanup() {
  local rc=$?
  trap - EXIT
  if ((resume)); then restore_timers || { echo "ALERT timer restoration incomplete"; rc=9; }; fi
  if [[ "$CMD" = restore || "$CMD" = abort ]] && ((rc!=0)); then
    touch "$OUT/charts.failed"
    echo "STOP. Restoration unresolved. Check timer state under supervision."
  fi
  rm -rf "$td"
  exit "$rc"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM
pause_timers() {
  local t service
  controller_idle || return 1
  unit_ctl list-units --type=timer --state=active --no-legend --plain --no-pager 'ats-paper-*.timer' 'ats-fwd-*.timer' > "$td/units" || return 1
  awk 'NF {print $1}' "$td/units" > "$td/list" || return 1
  (set -C; cat "$td/list" > "$timers") || return 1
  resume=1
  while IFS= read -r t; do
    [[ "$t" =~ ^ats-(paper|fwd)-[A-Za-z0-9_.@-]+\.timer$ ]] &&
      unit_ctl stop "$t" && idle "$t" && idle "${t%.timer}.service" || return 1
  done < "$timers"
  service="$(unit_ctl list-units --type=service --state=active,activating,deactivating --no-legend --plain --no-pager 'ats-paper-*.service' 'ats-fwd-*.service')" && [ -z "$service" ]
}
contracts() {
  local resolved
  if [[ "$CMD" = restore || "$CMD" = abort ]]; then
    mapfile -t vals < "$OUT/contracts.before" || return 1
    [ "${#vals[@]}" = 4 ] || return 1
    title="${vals[0]}"; instr="${vals[1]}"; q="${vals[2]}"; m="${vals[3]}"
  else
    resolved="$(unset ATS_LABEL_TITLE ATS_LABEL_INSTRUMENT; . "$PU/config.env" && printf '%s\n%s' "$ATS_LABEL_TITLE" "$ATS_LABEL_INSTRUMENT")" || return 1
    title="${resolved%$'\n'*}"; instr="${resolved##*$'\n'}"
    resolved="$(. "$F/upkeep/fwd_env.sh" && contract "$(v DAY)")" || return 1
    read -r q m <<<"$resolved"
  fi
  [[ "$title" = "Chart - ES MAR27" && "$instr" = "ES 03-27" && "$q $m" = "03-27 MAR27" ]]
}
inventory() {
  sed -e "s/__TITLE__/$title/" -e "s/__MONTH__/$m/" -e "s/__ACTION__/${1:-inventory}/" "$D/chart_close_paper_drill.py" > "$td/inventory.py" || return 1
  job_capture "$td/inventory.py" 120 "$OUT/inventory_${1:-status}.txt" || return 1
  grep -xE 'INVENTORY paper=[01] ES=[01] NQ=[01]' "$OUT/inventory_${1:-status}.txt"
}
paper_check() {
  sed "s/__TITLE__/$title/" "$PB/restore/rf_chart_check.py" > "$td/check.py" || return 1
  job_capture "$td/check.py" 90 "$OUT/paper_check.txt" &&
    grep -qx INDICATOR=1 "$OUT/paper_check.txt" && grep -q 'still open: False$' "$OUT/paper_check.txt"
}
state_digest() {
  ps_run "$D/drill_box_state.ps1" 90 > "$1" || return 1
  sha="$(sed -n 's/^labels_sha256=//p' "$1")"
  [[ "$sha" =~ ^[a-fA-F0-9]{64}$ ]] && grep -qx ninjatrader_running=1 "$1"
}
restore_paper() {
  local inv
  inv="$(inventory paper_status)" || return 1
  if [[ "$inv" = *paper=0* ]]; then
    sed -e "s/__INSTRUMENT__/$instr/" -e "s/__TITLE__/$title/" -e 's/__CUTOFFS__/[815]/;s/__DAYS__/30/;s/__BARMIN__/5/' \
      "$PB/rf_chart_up.py" > "$td/paper.py" && job_capture "$td/paper.py" 420 "$OUT/paper_up.txt" || return 1
  fi
  paper_check
}
restore_forward() {
  local i
  sed -e 's/^TEST = __TEST__.*/TEST = False/' -e "s/12-26/$q/g; s/DEC26/$m/g" "$F/win/fwd_chart_up.py" > "$td/up.py" || return 1
  sed -e 's/^LIVE = __LIVE__$/LIVE = True/' -e "s/DEC26/$m/g" "$F/win/fwd_chart_mode.py" > "$td/mode.py" || return 1
  for i in before after; do
    job_capture "$F/win/fwd_dismiss_rollover.py" 60 "$OUT/warnings_$i.txt" &&
      grep -qx 'ROLLOVER_WARNINGS 0' "$OUT/warnings_$i.txt" || return 1
    if [ "$i" = before ]; then job_capture "$td/up.py" 900 "$OUT/fwd_up.txt" || return 1; fi
  done
  job_capture "$td/mode.py" 600 "$OUT/fwd_mode.txt" || return 1
  local restored
  restored="$(date +%s)"
  sleep "${DRILL_TEST_SLEEP:-150}"
  ps_run "$F/hb_live.ps1" 120 > "$OUT/hb_after.txt" || return 1
  python3 -I - "$OUT/hb_after.txt" "$restored" "$q" "$m" "$(v DAY)" <<'PY'
import sys,datetime as dt,re,time,zoneinfo
p,start,q,m,day=sys.argv[1:]
lines=open(p).read().splitlines()
for r in ('ES','NQ'):
    line,=[l for l in lines if l.startswith("FWD2 "+r+" ")]
    assert line.startswith(tuple(f"FWD2 {r} instrument={r} {contract} " for contract in (q,m)))
    d=dict(re.findall(r'(\w+)=(\S+)',line))
    stamp=dt.datetime.strptime(d['last_bar_ct'],'%Y-%m-%dT%H:%M:%S').replace(tzinfo=zoneinfo.ZoneInfo('America/Chicago')).timestamp()
    assert int(start)<=stamp and -5<=time.time()-stamp<=180 and -5<=int(d['bar_age_s'])<=180
    assert d['session_day']==day and d['coverage'] in ('building','ok') and int(d['prior_cash'])>=23
PY
}
full="INVENTORY paper=1 ES=1 NQ=1"
digest="$OUT/paper_labels_before.sha256"
guard_clear || exit 7
contracts || exit 3
case "$CMD" in
 status) [ "$(inventory)" = "$full" ] && paper_check || exit 9
         echo "$full" ;;
 close)
  grep -qxF "preserved_ct=$(TZ=America/Chicago date +%F)" "$OUT/workspace_saved.ok" || exit 3
  [ ! -e "$digest" ] && pause_timers || exit 3
  [ "$(inventory)" = "$full" ] && paper_check && state_digest "$OUT/charts_before.txt" || exit 9
  (set -C; printf '%s\n' "$title" "$instr" "$q" "$m" > "$OUT/contracts.before" && echo "$sha" > "$digest") || exit 9
  for role in ES NQ paper; do inventory "$role" >/dev/null || exit 9; done
  [ "$(inventory)" = 'INVENTORY paper=0 ES=0 NQ=0' ] || exit 9
  resume=0
  echo "CHARTS CLOSED OK" ;;
 restore|abort)
  if [[ "$CMD" = restore && ( -e "$OUT/charts.failed" || -e "$OUT/charts.restored" ) ]]; then exit 9; fi
  bash "$D/drill_conn.sh" status "$OUT" || exit 9
  bad=0
  restore_paper || bad=1
  restore_forward || bad=1
  [ "$(inventory)" = "$full" ] && state_digest "$OUT/charts_after.txt" && [ "$sha" = "$(cat "$digest")" ] || bad=1
  [ "$bad" = 0 ] || exit 9
  if [ "$(v DRILL_KIND)" = D2 ]; then
    start="$(sed -n 's/^ninjatrader_started_ct=//p' "$OUT/charts_after.txt")"
    target="$PU/state/verified_nt_start.txt"
    valid_start "$start" "$OUT/charts_after.txt" || exit 9
    if [[ "$CMD" = restore || -e "$OUT/recover_state_after.txt" ]]; then
      [ "$(sed -n 's/^ninjatrader_started_ct=//p' "$OUT/recover_state_after.txt")" = "$start" ] || exit 9
    fi
    temp="$(mktemp "$target.XXXXXX")" &&
      echo "$start" > "$temp" && mv -f "$temp" "$target" && [ "$(cat "$target")" = "$start" ] || exit 9
  fi
  restore_timers || exit 9
  if [[ "$CMD" = abort ]]; then
    echo "ABORT RECOVERY ONLY. Charts and timers restored."
  else
    (set -C; echo "CHARTS RESTORED OK" > "$OUT/charts.restored") || exit 9
    echo "CHARTS RESTORED OK"
  fi ;;
esac
