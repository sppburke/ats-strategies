# Source in Bash after A1. See rehearsal_fe/FLAT_fe_checklist.md for the supervised steps.
# The checklist and calibration shell read these variables directly.
# shellcheck disable=SC2034
B=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P) || return 2
I="$B/install_fe"
H="$B/rehearsal_fe"
C="$B/cal_fe"
CH="$C/tools"
DAY=2026-12-18
BUILD=$(sed -n 's/^BUILD=//p' "$I/target.env") || return 2
TAG=$(sed -n 's/^TAG=//p' "$I/target.env") || return 2
MVID=$(cat "$I/10_loaded_mvid.txt") || return 2
if [[ $TAG != 1217 || $BUILD != v44 || ! $MVID =~ ^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$ ]]; then
    echo 'STOP: require TAG=1217, BUILD=v44 and the A1 loaded module id' >&2
    return 2
fi

# Persist data only. Never evaluate a receipt or source the saved values as shell code.
_flat_state="$H/${TAG}_flat.env"
_flat_keys=(MVID R1 R2 AUD7 AUD11 REQ REL A4_FILE A11_FILE)
_flat_utc='^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{7}Z$'
_flat_save() (
    umask 077
    local tmp key
    tmp=$(mktemp "$_flat_state.XXXXXX") || return 2
    for key in "${_flat_keys[@]}"; do
        printf '%s=%s\n' "$key" "${!key}" || return 2
    done >| "$tmp" && mv -f -- "$tmp" "$_flat_state" || return 2
)
_flat_load() {
    local key line
    R1='' R2='' AUD7='' AUD11='' REQ='' REL='' A4_FILE='' A11_FILE=''
    f='' SR_FILE='' _flat_pending=''
    [[ -e $_flat_state ]] || return 0
    {
        for key in "${_flat_keys[@]}"; do
            IFS= read -r line && [[ $line == "$key="* ]] || return 2
            if [[ $key == MVID ]]; then
                [[ $line == "MVID=$MVID" ]] || return 2
            else
                printf -v "$key" '%s' "${line#*=}"
            fi
        done
        if IFS= read -r line; then return 2; fi
    } < "$_flat_state"
}
_flat_load || { echo 'STOP: incomplete or mismatched flat state' >&2; return 2; }

M() { python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
LOGF() { printf -- '- %s: %s\n' "$(TZ=America/Chicago date '+%H:%M CT %-d %b')" "$*" >> /mnt/data/ats-strategies-backtests/2026-12-08-per-future/LOG.md; }

# Preserve failed reads. Only the next SE in this shell may consume a successful SR.
SR() {
    local step=${1:-} rc=0
    f='' SR_FILE='' _flat_pending=''
    [[ $# == 1 && $step =~ ^(a4|a7|a8|a11|a12|abort_[a-z0-9_]+)$ ]] || return 2
    if compgen -G "$H/${TAG}_sr_${step}_*.txt" >/dev/null; then
        echo "STOP: SR $step already exists" >&2
        return 2
    fi
    f="$H/${TAG}_sr_${step}_$(TZ=America/Chicago date +%H%M%S).txt"
    (umask 077; set -C; bash "$H/box_ps.sh" "$H/state_read.ps1" 90 "" > "$f" 2>&1) || rc=$?
    echo "SR $step exit $rc -> ${f##*/}"
    (( rc == 0 )) || return "$rc"
    SR_FILE="$f"
    _flat_pending=$step
}

SE() {
    local stage=$1 step=$_flat_pending output rc=0
    shift
    [[ -n $step && $SR_FILE == "$f" ]] || return 2
    _flat_pending=
    output=$(python3 "$H/state_eval.py" "$stage" "$SR_FILE" --day "$DAY" "$@" 2>&1) || rc=$?
    # I153 1.5. Keep both handoff lines and the evaluator's real status, including exit 3.
    sed -nE '/^(accepted audit |A10 release argument |FAIL|VERDICT )/p' <<< "$output" | cut -c1-220
    (( rc == 0 )) || return "$rc"
    _flat_capture "$step" "$stage" "$output" || {
        echo "STOP: could not verify or save $step evaluator evidence" >&2
        return 2
    }
}

_flat_capture() {
    local step=$1 stage=$2 output=$3 verdict run audit release
    verdict=$(sed -n '/^VERDICT /p' <<< "$output")
    run=${verdict##* }
    [[ $run =~ ^[0-9a-f]{32}$ && $verdict == "VERDICT $stage: PASS | run $run" ]] || return 2
    if [[ $step == a7 || $step == a11 ]]; then
        audit=$(sed -n "s/^accepted audit (the next stop's --min-audit): //p" <<< "$output")
        [[ $audit =~ $_flat_utc ]] || return 2
    fi
    case "$step/$stage" in
        a4/flat_start) R1=$run; A4_FILE=$SR_FILE ;;
        a7/handoff_ack) [[ $run == "$R1" ]] || return 2; AUD7=$audit ;;
        a8/stopped)
            [[ $run == "$R1" ]] || return 2
            release=$(sed -n 's/^A10 release argument (log lines:digest): //p' <<< "$output")
            [[ $release =~ ^[0-9]+:[0-9a-f]{64}$ ]] || return 2
            REL=$release ;;
        a11/clean_restart) R2=$run; AUD11=$audit; A11_FILE=$SR_FILE ;;
        a12/stopped) [[ $run == "$R2" ]] || return 2; return 0 ;;
        abort_*/stopped) return 0 ;;
        *) return 2 ;;
    esac
    _flat_save
}

# Save the complete masked command output once, with its real status on the first line.
flat_receipt() {
    local step=$1 file output rc=0 request
    shift
    [[ $TAG == 1217 && $BUILD == v44 ]] || return 2
    file="$H/${TAG}_${step}_$(TZ=America/Chicago date +%H%M%S).txt"
    if compgen -G "$H/${TAG}_${step}_*.txt" >/dev/null; then
        echo "STOP: $step receipt already exists" >&2
        return 2
    fi
    (
        umask 077
        set -C
        exec 3>"$file" || return 2
        output=$("$@" 2>&1) || rc=$?
        printf 'command exit %d\n%s\n' "$rc" "$output" >&3 || return 2
        printf '%s exit %d\n' "${file##*/}" "$rc"
        return "$rc"
    ) || return $?
    if [[ $step == a6_manual_on ]]; then
        request=$(sed -nE 's/^Request creation completed at ([^ ]+) UTC( .*)?$/\1/p' "$file") || return 2
        if [[ ! $request =~ $_flat_utc ]]; then
            echo 'STOP: expected exactly one full A6 request timestamp' >&2
            return 2
        fi
        REQ=$request
        _flat_save || { echo 'STOP: could not save REQ' >&2; return 2; }
    fi
}

flat_remove() (
    set -o pipefail
    bash /mnt/data/orderflox-research/box/a7/job.sh "$H/fp_5_remove_old_remove.py" 300 2>&1 |
        tr -d '\r' | M
)
