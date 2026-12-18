# Source in Bash after A1. See rehearsal_fe/FLAT_fe_checklist_1220.md for the supervised steps.
# The Sunday checklist and diagnostics read these variables directly.
# shellcheck disable=SC2034
B=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P) || return 2
I="$B/install_fe"
H="$B/rehearsal_fe"
C="$B/cal_fe"
CH="$C/tools"
DAY=2026-12-21
BUILD=v45
TAG=1218
umask 077
if [[ $# == 1 ]]; then
    MVID=$(python3 -IB "$H/recovery.py" bind "$1") || return 2
elif [[ $# == 0 ]]; then
    MVID=$(python3 -IB "$H/recovery.py" check) || return 2
else
    return 2
fi

_sunday() {
    local today
    [[ $TAG == 1218 && $BUILD == v45 && $DAY == 2026-12-21 ]] || return 2
    today=$(TZ=America/Chicago date +%Y%m%d%H%M) || return 2
    [[ $today =~ ^20261220[0-9]{4}$ && $today -ge 202612201700 ]] || return 2
    [[ $(python3 -IB "$H/recovery.py" check) == "$MVID" ]] || return 2
    python3 -IB "$H/sunday_flat.py" "$@"
}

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

# Preserve failed reads. Only the next SE in this shell may consume a successful SR.
SR() {
    local step=${1:-} rc=0
    f='' SR_FILE='' _flat_pending=''
    [[ $# == 1 && $step =~ ^(a4|a7|a8|a11|a12|abort_[a-z0-9_]+)$ ]] || return 2
    if [[ $step != abort_* ]]; then _sunday before "$step" || return 2; fi
    if compgen -G "$H/${TAG}_sr_${step}_*.txt" >/dev/null; then
        echo "STOP: SR $step already exists" >&2
        return 2
    fi
    f="$H/${TAG}_sr_${step}_$(TZ=America/Chicago date +%H%M%S).txt"
    (umask 077; set -C; bash "$H/box_ps.sh" "$H/state_read_1220.ps1" 90 "" > "$f" 2>&1) || rc=$?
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
    [[ $step != abort_* ]] || return 2
    output=$(python3 -IB "$H/state_eval.py" "$stage" "$SR_FILE" --recovery --day "$DAY" "$@" 2>&1) || rc=$?
    # I153 1.5. Keep both handoff lines and the evaluator's real status, including exit 3.
    sed -nE '/^(accepted audit |A10 release argument |FAIL|VERDICT )/p' <<< "$output" | cut -c1-220
    (( rc == 0 )) || return "$rc"
    _flat_capture "$step" "$stage" "$output" || {
        echo "STOP: could not verify or save $step evaluator evidence" >&2
        return 2
    }
    _sunday accept "$step"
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
        a4/recovered_start) R1=$run; A4_FILE=$SR_FILE ;;
        a7/handoff_ack) [[ $run == "$R1" ]] || return 2; AUD7=$audit ;;
        a8/stopped)
            [[ $run == "$R1" ]] || return 2
            release=$(sed -n 's/^A10 release argument (log lines:digest): //p' <<< "$output")
            [[ $release =~ ^[0-9]+:[0-9a-f]{64}$ ]] || return 2
            REL=$release ;;
        a11/clean_restart) R2=$run; AUD11=$audit; A11_FILE=$SR_FILE ;;
        a12/stopped) [[ $run == "$R2" ]] || return 2; return 0 ;;
        *) return 2 ;;
    esac
    _flat_save
}

# Save the complete masked command output once, with its real status on the first line.
flat_receipt() {
    local step=$1 file output rc=0 request
    shift
    _sunday before "$step" || return 2
    if [[ $step == a10_release ]]; then
        local sr=( "$H"/1218_sr_a8_*.txt )
        [[ ${#sr[@]} == 1 && $REL == "$(sed -n 's/^log.count=//p' "$sr"):$(sed -n 's/^log.sha256=//p' "$sr")" &&
           ${!#} == "$REL" ]] || return 2
    fi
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
    _sunday accept "$step"
}

flat_remove() (
    set -o pipefail
    bash /mnt/data/orderflox-research/box/a7/job.sh "$H/fp_5_remove_old_remove.py" 300 2>&1 |
        tr -d '\r' | M
)

# Always available during abort, including after the calendar admission closes.
abort_state() {
    [[ $_flat_pending == abort_* && $SR_FILE == "$f" ]] || return 2
    _flat_pending=
    python3 -IB "$H/runs_check.py" "$SR_FILE" || return 2
    if [[ $1 == no-start ]]; then
        python3 -IB "$H/sunday_flat.py" no-start "$SR_FILE"
    else
        [[ $1 =~ ^[0-9a-f]{32}$ ]] || return 2
        python3 -IB "$H/state_eval.py" stopped "$SR_FILE" --day "$DAY" --run "$1" \
            --expect-recovery False --route emergency --recovery
    fi
}
