#!/usr/bin/env bash
# Supervised checkpoints. One-shot even if a step fails.
set -euCo pipefail
umask 077
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1
H=$(cd -- "$(dirname -- "$0")" && pwd)
[[ $# == 3 && $1 =~ ^(setup|first|second|finish)$ && $2 == "$(date +%F)" && $3 =~ ^v[0-9]+$ ]]
EVENING=$2 BUILD=$3
DAY=$(date -d "$EVENING +1 day" +%F)
I=$H/install_next/$EVENING
E=$I/flat_evidence
export INSTALL_DIR=$I CAL_EVIDENCE=$E TMPDIR=$E
MVID=$(python3 "$H/install_next/pins.py" seed "$I" "$BUILD")
[[ $(cat "$I/qualified") == "FastEval50K $BUILD $MVID" ]]
[[ ! -e $H/cal_evidence/obligation.json ]]
if [[ $1 == setup ]]; then
  mkdir "$E"
  case ${FLAT_OFF_MODE:-owner} in
    owner|interlocked) printf '%s\n' "${FLAT_OFF_MODE:-owner}" > "$E/off_mode" ;;
    *) exit 2 ;;
  esac
fi
[[ $(cat "$E/off_mode") == "${FLAT_OFF_MODE:-owner}" ]]
mkdir "$E/$1.started"
exec > >(tee "$E/$1.log") 2>&1
trap 'echo "STOP. Invoke the supervised A-abort procedure. No retry."' ERR
read_state() {
  local prior=- kind=advance
  case $1 in
    A4) ;;
    A5) prior=A4 ;;
    A7) prior=A5; kind=request ;;
    A8) prior=flat_a8/sr; kind=stop ;;
    restart) prior=A8; kind=restart ;;
    A11) prior=restart ;;
    A12) prior=flat_a12/sr; kind=stop ;;
    *) exit 2 ;;
  esac
  if [[ $prior != - ]]; then
    if [[ $kind == stop ]]; then prior="$E/$prior"; else prior="$E/$prior.sr"; fi
  fi
  python3 "$H/flat_proof.py" read "$E/$1.ps1" "$prior"
  bash "$H/box_ps.sh" "$E/$1.ps1" 90 > "$E/$1.sr"
  if [[ $prior != - && $kind != stop ]]; then
    python3 "$H/flat_proof.py" link "$prior" "$E/$1.sr" "$kind"
  fi
}
evaluate() {
  local label=$1 stage=$2
  shift 2
  read_state "$label"
  python3 "$H/state_eval.py" "$stage" "$E/$label.sr" --day "$DAY" --build "$BUILD" --mvid "$MVID" "$@" > "$E/$label.se"
  grep -E "^VERDICT $stage: PASS \\| run [a-f0-9]{32}$" "$E/$label.se"
  if [[ $stage == stopped ]]; then
    python3 "$H/runs_check.py" "$E/$label.sr"
    python3 "$H/flat_proof.py" seal "$E" "$label"
  fi
}
accepted_run() { sed -n 's/^VERDICT .*: PASS | run //p' "$E/$1.se"; }
accepted_audit() { sed -n 's/^accepted audit .*: //p' "$E/$1.se"; }
accepted_stop() { sed -n 's/^A10 release argument (log lines:digest): //p' "$E/$1.se"; }
post_flat() {
  local first=$1
  shift
  bash "$H/reconcile.sh" FLAT "$DAY"
  # Bound clock skew as in SE. Allow two seconds before starting the post-FLAT interval.
  local boundary
  boundary=$(date -u -d '+2 seconds' +%Y-%m-%dT%H:%M:%S.%6NZ)
  sleep 10
  evaluate "$@" --after-utc "$boundary" --min-audit "$(accepted_audit "$first")"
  python3 "$H/cal_check.py" advance "$E/$first.sr" "$E/$1.sr"
}
off() {
  local tag=$1 label=$2 request=$3
  local run audit hash
  run=$(accepted_run "$label")
  audit=$(accepted_audit "$label")
  hash=$(sha256sum "$E/$label.sr")
  bash "$H/disable_row.sh" "$tag" "$DAY" "$BUILD" "$MVID" "$run" "$audit" "${hash%% *}" "$request"
}
case $1 in
  setup)
    bash "$H/row_setup.sh" flat 50565.08 - 1
    bash "$H/flat_job.sh" fp_3_inspect_off | grep -Fx 'INSPECTION OK: 271 rows, FastEval50K row 1 off, every other row off'
    ;;
  first)
    [[ -f $E/setup.ok && $(date +%H%M) -ge 1700 ]]
    bash "$H/reconcile.sh" ACCOUNT -
    bash "$H/enable_row.sh" flat
    evaluate A4 flat_start
    R1=$(accepted_run A4)
    post_flat A4 A5 flat_start --run "$R1"
    python3 "$H/flat_proof.py" request "$E/A6.ps1"
    bash "$H/box_ps.sh" "$E/A6.ps1" 60 > "$E/A6.request"
    grep '^Request creation completed at ' "$E/A6.request"
    REQ=$(sed -n 's/^Request started UTC //p' "$E/A6.request")
    sleep 8
    evaluate A7 handoff_ack --run "$R1" --request-utc "$REQ"
    AUD7=$(accepted_audit A7)
    python3 "$H/cal_check.py" advance "$E/A5.sr" "$E/A7.sr"
    off flat_a8 A7 "$REQ"
    evaluate A8 stopped --run "$R1" --expect-recovery False --route r1 --min-audit "$(cat "$E/flat_a8/latest")" --accepted-active "$E/flat_a8/sr"
    REL=$(accepted_stop A8)
    bash "$H/reconcile.sh" FLAT "$DAY" - "$R1" "$REL" - "$E/A8.json"
    ;;
  second)
    [[ -f $E/first.ok ]]
    R1=$(accepted_run A4)
    REL=$(accepted_stop A8)
    python3 "$H/flat_cash.py" "$E/R1.csv" "$E/A8.sr" "$R1"
    bash "$H/reconcile.sh" FLAT "$DAY" - "$R1" "$REL" - "$E/A8.json"
    python3 "$H/flat_proof.py" release "$E/A10.ps1" "$E/A8.json"
    bash "$H/box_ps.sh" "$E/A10.ps1" 90 > "$E/A10.release"
    grep -Fx 'removed: DEMO.manual while holding the instance lock' "$E/A10.release"
    bash "$H/enable_row.sh" flat_a11
    evaluate restart clean_restart --prev-run "$R1" --prev-route r1
    R2=$(accepted_run restart)
    post_flat restart A11 clean_restart --prev-run "$R1" --prev-route r1 --run "$R2"
    AUD11=$(accepted_audit A11)
    off flat_a12 A11 -
    evaluate A12 stopped --run "$R2" --expect-recovery False --route r2 --min-audit "$(cat "$E/flat_a12/latest")" --accepted-active "$E/flat_a12/sr"
    A12=$(accepted_stop A12)
    bash "$H/reconcile.sh" FLAT "$DAY" - "$R2" "$A12" - "$E/A12.json"
    ;;
  finish)
    [[ -f $E/second.ok && ! -e $I/flat ]]
    R2=$(accepted_run A11)
    AUD11=$(accepted_audit A11)
    A12=$(accepted_stop A12)
    python3 "$H/flat_cash.py" "$E/R2.csv" "$E/A12.sr" "$R2"
    python3 "$H/runs_check.py" "$E/A12.sr"
    bash "$H/reconcile.sh" FLAT "$DAY" - "$R2" "$A12" - "$E/A12.json"
    bash "$H/flat_job.sh" fp_5_remove_old_remove | grep -Fx 'RESULT: old DEMO FastEval50K row removed; rows 271 -> 270; every other row unchanged and off'
    bash "$H/flat_job.sh" fp_5_remove_old_check > "$E/A13.check"
    grep -Fx 'DEMO FastEval50K rows: 0 | rows 270' "$E/A13.check"
    grep -Fx 'enabled accounts: []' "$E/A13.check"
    # The row removal and census must not change any stopped evidence.
    bash "$H/reconcile.sh" FLAT "$DAY" - "$R2" "$A12" - "$E/A12.json"
    ( set -C; printf '%s %s %s %s %s %s\n' "$DAY" "$R2" "$AUD11" "$A12" "$MVID" "$BUILD" > "$I/flat" )
    ;;
  *) exit 2 ;;
esac
touch "$E/$1.ok"
echo "PASS $1"
