# Shared by all dispatchers. A partial test environment must never select production.
set -uo pipefail
umask 077
if [[ -n "${!DRILL_TEST_*}" ]]; then
  [[ -n ${DRILL_TEST_T:-} && -d $DRILL_TEST_T && -f ${DRILL_TEST_GUARD:-} && -f ${DRILL_TEST_MASK:-} ]] || exit 78
  [[ "$(realpath "$DRILL_TEST_T")" != /mnt/data/orderflox-research/box/a7 ]] || exit 78
  # Even an omitted secondary override stays inside the offline fixture.
  export DRILL_TEST_W="${DRILL_TEST_W:-$DRILL_TEST_T/W}" DRILL_TEST_R0="${DRILL_TEST_R0:-$DRILL_TEST_T/R0}"
  export DRILL_TEST_H="${DRILL_TEST_H:-$DRILL_TEST_T/H}" DRILL_TEST_FIND="${DRILL_TEST_FIND:-$DRILL_TEST_T/find}"
fi
T="${DRILL_TEST_T:-/mnt/data/orderflox-research/box/a7}"
GUARD="${DRILL_TEST_GUARD:-/mnt/data/orderflox-research/box/guard.sh}"
MASK="${DRILL_TEST_MASK:-/mnt/data/orderflox-research/playback/mask.py}"
W="${DRILL_TEST_W:-/mnt/data/ats-strategies-backtests/2026-12-08-per-future}"
R0="${DRILL_TEST_R0:-/mnt/data/ats-strategies-backtests/2026-12-03-regime-research}"
export ATS_UPKEEP_QUIET=1
M() { python3 -I "$MASK" | sed -E 's/DEMO[0-9]+/DEMO/g'; }
job_ok() {
  [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" &&
    [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]
}
guard_clear() {
  local guard_rc silent_rc
  # Compare bytes, including trailing newlines, without retaining diagnostics.
  bash "$GUARD" 2>&1 | cmp -s - /dev/null
  guard_rc=${PIPESTATUS[0]} silent_rc=${PIPESTATUS[1]}
  [ "$guard_rc" -eq 1 ] && [ "$silent_rc" -eq 0 ] || return 7
  # Project the current CT guard schedule across the full local cap, including kill grace.
  python3 -I - "${1:-0}" "${DRILL_TEST_CT:-}" <<'PY' || return 7
import datetime as dt, sys
from zoneinfo import ZoneInfo
tz = ZoneInfo("America/Chicago")
start = dt.datetime.fromisoformat(sys.argv[2]).replace(tzinfo=tz) if sys.argv[2] else dt.datetime.now(tz)
for m in range((int(sys.argv[1]) + start.second) // 60 + 1):
    t = dt.datetime.fromtimestamp(start.timestamp()+60*m, tz)
    h = t.hour*100 + t.minute
    if (t.weekday() < 5 and (625 <= h <= 645 or 725 <= h <= 745 or 810 <= h <= 830)
        or t.weekday() == 5 and 955 <= h <= 1020 or str(t.date()) == '2026-12-14' and h <= 640):
        sys.exit(7)
PY
}
job_header_ok() {
  local f="$1" cap="$2" head
  IFS= read -r head < "$f" || return 8
  [[ "$head" =~ ^#\ timeout=([1-9][0-9]{0,3})$ && ${BASH_REMATCH[1]} -le "$cap" ]] || return 8
}
# One local dispatcher at a time, including the full output pipeline. Acquire
# before the guard so a queued request must pass a fresh schedule check.
job_run() (
  # An install job can have a shorter client wait than its declared runtime.
  # Keep the full runtime in the guard projection even in that case.
  local f="$1" cap="$2" wait_sec="${3:-$2}"
  job_header_ok "$f" "$cap" || return 8
  [[ "$wait_sec" =~ ^[1-9][0-9]{0,3}$ && "$wait_sec" -le "$cap" ]] || return 8
  exec {job_fd}< "$T" && flock -w 5 "$job_fd" || return 9
  guard_clear "$((cap+95))" || return 7
  timeout -k 5 "$((wait_sec+90))" bash "$T/job.sh" "$f" "$wait_sec" 2>&1 | tr -d '\r' | M | python3 -I "$D/job_result.py" "$(basename "$f")"
)
job_capture() {
  job_run "$1" "$2" > "$3" || return $?
  job_ok "$3"
}
ps_run() (
  local f="$1" cap="${2:-90}"
  [[ "$cap" =~ ^[1-9][0-9]{0,3}$ ]] || return 8
  python3 -I -c 'import base64,pathlib,sys
s=pathlib.Path(sys.argv[1]).read_bytes().decode("utf-8")
sys.exit(0 if s.strip() and len(base64.b64encode(s.encode("utf-16-le"))) < 8100 else 8)' "$f" || return 8
  exec {ps_fd}< "$T" && flock -w 5 "$ps_fd" || return 9
  guard_clear "$((cap+5))" || return 7
  A7_TIMEOUT="$cap" timeout -k 5 "$cap" bash "$T/run.sh" "$f" 2>&1 | tr -d '\r' | grep -v -E '<Objs|^#< CLIXML' | M
)
unit_ctl() {
  if [[ -n ${DRILL_TEST_T:-} ]]; then
    [ -x "$T/systemctl" ] || return 78
    "$T/systemctl" --user "$@"
  else
    systemctl --user "$@"
  fi
}
idle() {
  local state
  state="$(unit_ctl show -p ActiveState --value "$1")" && [ "$state" = inactive ]
}
controller_idle() {
  [ -e "$W/results/BOXCTL_OFF" ] && idle ats-boxctl.timer && idle ats-boxctl.service
}
valid_start() {
  local observed
  observed="$(sed -n 's/^now_ct=//p' "$2")"
  [[ "$1" =~ ^[0-9-]{10}\ [0-9:]{8}$ && "$1" = "$(TZ=America/Chicago date -d "$1" '+%F %T')" &&
     "$observed" =~ ^[0-9-]{10}\ [0-9:]{8}$ && "$1" < "$observed"Z ]]
}
utc_stamp() { date -u +%FT%TZ; }
mark() {
  printf 'utc=%s\nkind=%s\nrun=%s\nevening=%s\n' "${3:-$(date -u +%FT%T.%6NZ)}" "$2" "$RUN" "$today" > "$OUT/$1.part" &&
    mv "$OUT/$1.part" "$OUT/$1"
}
v() { sed -n "s/^$1=//p" "$OUT/drill.env"; }
watch_live() {
  local pid
  pid="$(cat "$OUT/watch.pid")" && [[ $pid =~ ^[1-9][0-9]*$ ]] && kill -0 "$pid" 2>/dev/null &&
    grep -qxF "$today $(v DRILL_KIND) $pid" "$OUT/watch.start" &&
    ! flock -n "$OUT/.watch.lock" true
}
fault_ready() {
  watch_live && [ "$(v EVENING)" = "$today" ] && [ "$(v DRILL_KIND)" = "$1" ] &&
    [ ! -e "$OUT/fault_started.txt" ] && [ ! -e "$OUT/fault_failed.txt" ] &&
    python3 -I "$D/drill_eval.py" "$OUT/state.json" "$OUT/drill.env" authorize "$RUN"
}
pause_watch() {
  today="$(TZ=America/Chicago date +%F)"
  RUN="$(sed -n 's/^run=//p' "$OUT/ready_for_fault.txt")" || return 3
  [[ "$RUN" =~ ^[A-Za-z0-9_-]{4,64}$ ]] && fault_ready "$1" || return 3
  (set -C; echo "$RUN" > "$OUT/pause.request") || return 3
  trap 'rm -f "$OUT/pause.request"' EXIT
  local i
  for ((i=0;i<330;i++)); do
    if [ -f "$OUT/pause.ack" ] && grep -qxF "$RUN" "$OUT/pause.ack"; then
      fault_ready "$1" && return 0
      return 3
    fi
    [ -e "$OUT/ready_for_fault.txt" ] || return 3
    sleep 1
  done
  return 3
}
tabs() {
  local f dir rc
  dir="$(mktemp -d)" || return 9
  f="$dir/tabs_full_drill.py"
  if python3 -I "$D/baseline.py" "$OUT" render "$D/tabs_full_drill.py" "$f" TABS - - - - - - - -; then
    job_run "$f" 300; rc=$?
  else rc=9; fi
  rm -rf "$dir"
  return "$rc"
}

# A single elapsed budget covers dispatch through the last recovery check.
# Keep the wall-clock markers for replay, including same-second authorization.
begin_fault() {
  fault_clock="$(python3 -I -c 'import time; print(time.monotonic_ns())')" &&
    mark fault_started.txt "$1"
}
complete_fault() {
  local finished
  finished="$(date -u +%FT%T.%6NZ)" || return 9
  if ! python3 -I - "$fault_clock" "$limit" "$OUT" "$finished" <<'PY'
import sys, time
from datetime import datetime
from pathlib import Path
start, limit, folder, end = sys.argv[1:]
elapsed = time.monotonic_ns() - int(start)
root = Path(folder)
begin = (root / "fault_started.txt").read_text().splitlines()[0].removeprefix("utc=")
wall = (datetime.fromisoformat(end.replace("Z","+00:00")) -
        datetime.fromisoformat(begin.replace("Z","+00:00"))).total_seconds()
if (not 0 <= elapsed < int(limit)*10**9 or not 0 <= wall < int(limit)
        or (root/"fault_failed.txt").exists() or (root/"unresolved").exists()):
    sys.exit(1)
PY
  then
    touch "$OUT/unresolved"
    echo "STOP. Fault budget exceeded or evidence unresolved."
    return 9
  fi
  mark fault_ended.txt "$1" "$finished"
}
