#!/usr/bin/env bash
# Kernel-enforced isolation, quarantine masking, admission queue, and resource cap wrapper.
# Works from any research-harness checkout; keeps build/cache/data in HARNESS_STATE so the git repo stays clean.
# Usage:
#   scripts/sandbox.sh --mode=<quick|build|sweep|agent> [--phase phase1|phase2|phase3] [--allow-high-load] \
#       [--worker-pack <pack>] [--dev-train [--pass1-only --mechanism <key> --params-json <design> [--unscored]]] \
#       [--private-exam | --deployment-validation] [--agent-config-dir <dir>] [--agent-home <dir>] \
#       [--hide-dir <dir>]... [--code-version <sha>] [--reserve-spec <json|path>] [--] <command...>
set -euo pipefail

WS=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
DEFAULT_STATE="/mnt/data/ats-strategies-backtests/2026-12-22-research-harness"
if [[ -n "${HARNESS_STATE:-}" ]]; then
    STATE="$HARNESS_STATE"
elif [[ ! -d "$WS/data" && -d "$DEFAULT_STATE" ]]; then
    STATE="$DEFAULT_STATE"
else
    STATE="$WS"
fi
STATE=$(realpath -m -- "$STATE")

# Capture host home and incoming credential roots BEFORE any environment cleaning.
REAL_HOME="$HOME"
INCOMING_CRED_ROOTS=(
    "${CLAUDE_CONFIG_DIR:-}"
    "${CLAUDE_HOME:-}"
    "${CLAUDE_DA_HOME:-}"
    "${CLAUDE_DA3_HOME:-}"
    "${MULTICODEX_HOME:-}"
    "${MULTICODEX_DEFAULT_CODEX_HOME:-}"
    "${CODEX_HOME:-}"
    "${AGY_HOME:-}"
)
PUBLICATION_DIRS=("${ATS_EXECUTION_PHYSICS_DIR:-}" "${ATS_DEPLOYMENT_DIR:-}")
PUBLICATION_FILES=("${ATS_EXECUTION_PHYSICS_OUT:-}" "${ATS_EXECUTION_PHYSICS_BROKER_SIM_OUT:-}"
                   "${ATS_EXECUTION_PHYSICS_REAL_MONEY_OUT:-}")
TELEMETRY_ENV=${ATS_TELEMETRY_ENV:-$HOME/.config/ats_telemetry/environment}
# The daily service loads its own environment. Read only literal destination paths.
if [[ -f "$TELEMETRY_ENV" && -r "$TELEMETRY_ENV" ]]; then
    while IFS=$' \t=' read -r key value || [[ -n "$key" ]]; do
        case "$key" in
            ATS_DEPLOYMENT_DIR|ATS_EXECUTION_PHYSICS_DIR|ATS_EXECUTION_PHYSICS_OUT|\
            ATS_EXECUTION_PHYSICS_BROKER_SIM_OUT|ATS_EXECUTION_PHYSICS_REAL_MONEY_OUT) ;;
            *) continue ;;
        esac
        case "$value" in
            \"*\"|\'*\') value=${value:1:-1} ;;
        esac
        [[ "$value" == /* ]] || continue
        if [[ "$key" == *_DIR ]]; then
            PUBLICATION_DIRS+=("$value")
        else
            PUBLICATION_FILES+=("$value")
        fi
    done < "$TELEMETRY_ENV"
    unset key value
fi
for output in "${PUBLICATION_FILES[@]}"; do
    [[ -n "$output" ]] || continue
    PUBLICATION_DIRS+=("$(dirname -- "$output")")
    if [[ -L "$output" ]]; then
        target=$(realpath -m -- "$output")
        PUBLICATION_DIRS+=("$(dirname -- "$target")")
    fi
done
unset "${!ATS_EXECUTION_PHYSICS_@}" "${!ATS_DEPLOYMENT_@}" ATS_RESEARCH_HARNESS_DIR ATS_TELEMETRY_ENV

MODE=""
PHASE=phase1
ALLOW_HIGH_LOAD=0
WORKER_PACK=""
DEV_TRAIN=0
PASS1_ONLY=0
FROZEN=0
SCREEN=0
CLAIM_ARGS=()
CLAIM_MECHANISM=""
CLAIM_FAMILY=""
ATTEMPT_ARGS=()
PRIVATE_EXAM=0
DEPLOYMENT_VALIDATION=0
unset HARNESS_DEPLOYMENT_VALIDATION HARNESS_DEPLOYMENT_OWNER_PID
AGENT_CONFIG_DIR=""
AGENT_HOME=""
HIDE_DIRS=()
CODE_VERSION="${HARNESS_CODE_VERSION:-}"
RESERVE_SPEC=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --mode=*)
            MODE="${1#--mode=}"
            shift
            ;;
        --phase)
            [[ $# -ge 2 ]] || { echo "ERROR: --phase requires a phase" >&2; exit 2; }
            PHASE="$2"
            shift 2
            ;;
        --phase=*)
            PHASE="${1#--phase=}"
            shift
            ;;
        --allow-high-load)
            ALLOW_HIGH_LOAD=1
            shift
            ;;
        --worker-pack)
            [[ $# -ge 2 ]] || { echo "ERROR: --worker-pack requires a pack name" >&2; exit 2; }
            WORKER_PACK="$2"
            shift 2
            ;;
        --worker-pack=*)
            WORKER_PACK="${1#--worker-pack=}"
            shift
            ;;
        --dev-train)
            DEV_TRAIN=1
            shift
            ;;
        --pass1-only)
            DEV_TRAIN=1
            PASS1_ONLY=1
            shift
            ;;
        --attempt-id)
            [[ $# -ge 2 && -n "$2" && "$2" != --* ]] || { echo "ERROR: $1 requires a value" >&2; exit 2; }
            ATTEMPT_ARGS+=("$1" "$2")
            shift 2
            ;;
        --mechanism|--params-json|--pipeline-version|--mechanism-family|--idea-source|--design-id|--component|--changed-premise|--unlock-frozen)
            [[ $# -ge 2 && -n "$2" && "$2" != --* ]] || { echo "ERROR: $1 requires a value" >&2; exit 2; }
            [[ "$1" == --mechanism ]] && CLAIM_MECHANISM="$2"
            [[ "$1" == --mechanism-family ]] && CLAIM_FAMILY="$2"
            CLAIM_ARGS+=("$1" "$2")
            shift 2
            ;;
        --unscored|--unlock-cooled)
            CLAIM_ARGS+=("$1")
            shift
            ;;
        --private-exam)
            PRIVATE_EXAM=1
            shift
            ;;
        --deployment-validation)
            DEPLOYMENT_VALIDATION=1
            shift
            ;;
        --agent-config-dir)
            [[ $# -ge 2 ]] || { echo "ERROR: --agent-config-dir requires a directory" >&2; exit 2; }
            AGENT_CONFIG_DIR="$2"
            shift 2
            ;;
        --agent-config-dir=*)
            AGENT_CONFIG_DIR="${1#--agent-config-dir=}"
            shift
            ;;
        --agent-home)
            [[ $# -ge 2 ]] || { echo "ERROR: --agent-home requires a directory" >&2; exit 2; }
            AGENT_HOME="$2"
            shift 2
            ;;
        --agent-home=*)
            AGENT_HOME="${1#--agent-home=}"
            shift
            ;;
        --hide-dir)
            [[ $# -ge 2 ]] || { echo "ERROR: --hide-dir requires a directory" >&2; exit 2; }
            HIDE_DIRS+=("$2")
            shift 2
            ;;
        --hide-dir=*)
            HIDE_DIRS+=("${1#--hide-dir=}")
            shift
            ;;
        --code-version)
            [[ $# -ge 2 ]] || { echo "ERROR: --code-version requires a commit SHA" >&2; exit 2; }
            CODE_VERSION="$2"
            shift 2
            ;;
        --code-version=*)
            CODE_VERSION="${1#--code-version=}"
            shift
            ;;
        --reserve-spec)
            [[ $# -ge 2 ]] || { echo "ERROR: --reserve-spec requires a JSON string or file path" >&2; exit 2; }
            RESERVE_SPEC="$2"
            shift 2
            ;;
        --reserve-spec=*)
            RESERVE_SPEC="${1#--reserve-spec=}"
            shift
            ;;
        --)
            shift
            break
            ;;
        *)
            break
            ;;
    esac
done

if [[ ! "$PHASE" =~ ^phase[123]$ ]]; then
    echo "ERROR: --phase must be phase1, phase2 or phase3" >&2
    exit 2
fi
if [[ "$PHASE" != phase1 && -z "$WORKER_PACK" ]]; then
    echo "ERROR: $PHASE requires --worker-pack <pack> for data isolation" >&2
    exit 2
fi
if [[ -z "$MODE" ]]; then
    echo "ERROR: first argument must be --mode=<quick|build|sweep|agent>" >&2
    exit 2
fi
if [[ $# -eq 0 ]]; then
    echo "ERROR: missing command" >&2
    exit 2
fi
if [[ "$MODE" == "agent" && -z "$WORKER_PACK" ]]; then
    echo "ERROR: --mode=agent requires --worker-pack <pack>" >&2
    exit 2
fi
if [[ -n "$RESERVE_SPEC" && ( -z "$WORKER_PACK" || "$MODE" != "sweep" ) ]]; then
    echo "ERROR: --reserve-spec requires --mode=sweep and --worker-pack" >&2
    exit 2
fi
if (( PRIVATE_EXAM )) && [[ -n "$RESERVE_SPEC" ]]; then
    echo "ERROR: --reserve-spec cannot mount --private-exam records" >&2
    exit 2
fi
if [[ -n "$AGENT_HOME" && "$MODE" != "agent" ]]; then
    echo "ERROR: --agent-home requires --mode=agent" >&2
    exit 2
fi
if (( DEV_TRAIN == 1 )) && [[ "$MODE" != "agent" || "$PHASE" != "phase1" || -z "$WORKER_PACK" ]]; then
    echo "ERROR: --dev-train requires --mode=agent --phase phase1 --worker-pack <pack>" >&2
    exit 2
fi
if (( DEV_TRAIN )); then
    if (( ! PASS1_ONLY )); then
        FROZEN=1
    elif [[ "${5:-}" == "--screen-pass1" ]]; then
        SCREEN=1
    fi
    if (( FROZEN || SCREEN )); then
        if [[ $# != $((4 + SCREEN)) || "$1" != python3 || "$2" != -B || "$3" != -m || "$4" != harness.research_lab \
            || -n "$AGENT_CONFIG_DIR" || -n "$AGENT_HOME" || -n "$CODE_VERSION" ]]; then
            echo "ERROR: only the host-selected frozen evaluation is permitted" >&2
            exit 2
        fi
    fi
fi
if (( ${#CLAIM_ARGS[@]} && (! PASS1_ONLY || SCREEN) )); then
    echo "ERROR: claim arguments require --pass1-only discovery" >&2
    exit 2
fi
if (( ${#ATTEMPT_ARGS[@]} && (! DEV_TRAIN || SCREEN) )); then
    echo "ERROR: --attempt-id requires development discovery or frozen validation" >&2
    exit 2
fi
if (( PRIVATE_EXAM == 1 )) && [[ "$MODE" != "sweep" || "$PHASE" != "phase1" ]]; then
    echo "ERROR: --private-exam requires --mode=sweep --phase phase1" >&2
    exit 2
fi
if (( DEPLOYMENT_VALIDATION )); then
    if [[ "$MODE" != sweep || "$PHASE" != phase1 || -n "$WORKER_PACK" || "$PRIVATE_EXAM" != 0 \
        || $# != 11 || "$1" != env || "$2" != PYTHONPATH=src || "$3" != python3 || "$4" != -B || "$5" != -m \
        || "$6" != harness.studies || "$7" != deployment-cost || "$8" != --deployment-mode \
        || ! "$9" =~ ^(broker_sim|real_money)$ || "${10}" != --snapshot-sha256 || ! "${11}" =~ ^[a-f0-9]{64}$ ]]; then
        echo "ERROR: --deployment-validation requires the fixed Phase 1 deployment-cost sweep" >&2
        exit 2
    fi
    SNAPSHOT="$STATE/inputs/execution_physics_$9.json"
    if [[ ! -f "$SNAPSHOT" || -L "$SNAPSHOT" || -L "$STATE/inputs" || ! -d "$STATE/deployment" || -L "$STATE/deployment" ]]; then
        echo "ERROR: missing or invalid deployment inputs" >&2
        exit 2
    fi
fi
if [[ -n "$WORKER_PACK" && ! "$WORKER_PACK" =~ ^[a-z0-9][a-z0-9_-]{0,63}$ ]]; then
    echo "ERROR: invalid --worker-pack name '$WORKER_PACK'" >&2
    exit 2
fi

if [[ -n "$WORKER_PACK" ]]; then
    PACK_DIR="$WS/packs/$WORKER_PACK"
    for d in "$PACK_DIR" "$PACK_DIR/ledger" "$PACK_DIR/reports"; do
        [[ ! -L "$d" ]] || { echo "ERROR: symlinked worker directory: $d" >&2; exit 2; }
    done
    mkdir -p "$PACK_DIR" "$PACK_DIR/ledger" "$PACK_DIR/reports"
    WORKER_BUILD="$STATE/.build/workers/$WORKER_PACK"
    mkdir -p "$WORKER_BUILD/tmp" "$WORKER_BUILD/dotnet" "$STATE/.locks"
    TMP_BIND="$WORKER_BUILD/tmp"
    DOTNET_HOME_BIND="$WORKER_BUILD/dotnet"
    NUMBA_ROOT="$WORKER_BUILD/numba"
else
    mkdir -p "$STATE/.build/tmp" "$STATE/.build/dotnet" "$STATE/.build/workers" "$STATE/.locks"
    chmod 700 "$STATE/.build/workers"
    TMP_BIND="$STATE/.build/tmp"
    DOTNET_HOME_BIND="$STATE/.build/dotnet"
    NUMBA_ROOT="$STATE/.cache/numba"
fi

# Validate and check measured disk & memory headroom for --mode=sweep (shared by pre-admission & supervisor).
MIN_DISK_GIB="${HARNESS_MIN_DISK_FREE_GIB:-10}"
MIN_MEM_GIB="${HARNESS_MIN_MEM_AVAIL_GIB:-8}"
HEADROOM_POLL_SEC="${HARNESS_HEADROOM_POLL_SEC:-5}"
MEMINFO_PATH="${HARNESS_MEMINFO_PATH:-/proc/meminfo}"

_validate_headroom_config() {
    MIN_DISK_GIB="$MIN_DISK_GIB" MIN_MEM_GIB="$MIN_MEM_GIB" HEADROOM_POLL_SEC="$HEADROOM_POLL_SEC" \
    python3 -B - --phase "$PHASE" <<'PY'
import math, os, sys

for name, raw in (
    ("HARNESS_MIN_DISK_FREE_GIB", os.environ["MIN_DISK_GIB"]),
    ("HARNESS_MIN_MEM_AVAIL_GIB", os.environ["MIN_MEM_GIB"]),
    ("HARNESS_HEADROOM_POLL_SEC", os.environ["HEADROOM_POLL_SEC"]),
):
    try:
        val = float(raw)
    except ValueError:
        print(f"ERROR: {name} must be a positive finite float (got {raw!r})", file=sys.stderr)
        sys.exit(2)
    if not math.isfinite(val) or val <= 0.0:
        print(f"ERROR: {name} must be a positive finite float (got {raw!r})", file=sys.stderr)
        sys.exit(2)
PY
}

_check_sweep_headroom() {
    local quiet="${1:-0}"
    STATE_DIR="$STATE" MEMINFO_PATH="$MEMINFO_PATH" MIN_DISK_GIB="$MIN_DISK_GIB" MIN_MEM_GIB="$MIN_MEM_GIB" MODE="$MODE" QUIET="$quiet" \
    python3 -B - --phase "$PHASE" <<'PY'
import os, sys

state_dir = os.environ["STATE_DIR"]
meminfo_path = os.environ["MEMINFO_PATH"]
min_disk = float(os.environ["MIN_DISK_GIB"])
if os.environ["MODE"] == "agent" and sys.argv[2] == "phase1":
    min_disk = max(255., min_disk)
min_mem = float(os.environ["MIN_MEM_GIB"])
quiet = os.environ.get("QUIET") == "1"

try:
    st = os.statvfs(state_dir)
    avail_disk_gib = (st.f_bavail * st.f_frsize) / (1024.0 ** 3)
except OSError as exc:
    if not quiet:
        print(f"BLOCKED_DISK_HEADROOM: unable to statvfs {state_dir!r}: {exc}", file=sys.stderr)
    sys.exit(42)

if avail_disk_gib < min_disk:
    if not quiet:
        print(f"BLOCKED_DISK_HEADROOM: free={avail_disk_gib:.2f} GiB < {min_disk:.2f} GiB on {state_dir}", file=sys.stderr)
    sys.exit(42)

avail_kib = None
try:
    with open(meminfo_path, "r", encoding="utf-8") as fh:
        for line in fh:
            parts = line.split()
            if len(parts) >= 3 and parts[0] == "MemAvailable:" and parts[2] == "kB":
                avail_kib = float(parts[1])
                break
except (OSError, ValueError) as exc:
    if not quiet:
        print(f"BLOCKED_MEMORY_HEADROOM: unable to read {meminfo_path!r}: {exc}", file=sys.stderr)
    sys.exit(46)

import math
if avail_kib is None or not math.isfinite(avail_kib) or avail_kib < 0.0:
    if not quiet:
        print(f"BLOCKED_MEMORY_HEADROOM: MemAvailable missing or invalid in {meminfo_path!r}", file=sys.stderr)
    sys.exit(46)

avail_mem_gib = avail_kib / (1024.0 ** 2)
if avail_mem_gib < min_mem:
    if not quiet:
        print(f"BLOCKED_MEMORY_HEADROOM: MemAvailable={avail_mem_gib:.2f} GiB < {min_mem:.2f} GiB", file=sys.stderr)
    sys.exit(46)
PY
}

# Host-side flock sweep admission queue BEFORE disk/headroom/code-drift/load checks (lock fd stays open across sweep).
if [[ "$MODE" == "sweep" ]]; then
    SWEEP_SLOTS="${HARNESS_SWEEP_SLOTS:-1}"
    if [[ "$SWEEP_SLOTS" != "1" ]]; then
        echo "ERROR: HARNESS_SWEEP_SLOTS must be 1 (got '$SWEEP_SLOTS')" >&2
        exit 2
    fi
    _validate_headroom_config
    LOCK_DIR="${HARNESS_LOCK_DIR:-$STATE/.locks}"
    mkdir -p "$LOCK_DIR"
    exec 9>"$LOCK_DIR/sweep_slot_0.lock"
    flock 9
elif [[ "$MODE" == agent ]]; then
    MIN_MEM_GIB="${HARNESS_AGENT_MIN_MEM_GIB:-8}"
    _validate_headroom_config
    _check_sweep_headroom 0
fi

# Disk cap check (< 18 GiB headroom under 20 GiB limit) — checked AFTER admission.
STATE_KB=$(du -sk "$STATE" </dev/null | awk '{print $1}')
if (( STATE_KB > 18 * 1024 * 1024 )); then
    echo "BLOCKED_DISK_CAP: state size $((STATE_KB / 1024)) MiB exceeds 18 GiB limit" >&2
    exit 42
fi

# Revalidate clean committed code_version AFTER acquiring sweep lock so queue-wait edits cannot slip through.
if [[ "$MODE" == "sweep" && "$PRIVATE_EXAM" == 0 && -n "$CODE_VERSION" ]] && git -C "$WS" rev-parse --is-inside-work-tree </dev/null >/dev/null 2>&1; then
    LIVE_VER=$(PYTHONPATH="$WS/src" python3 -B -c 'from harness import studies; print(studies.code_version())' --phase "$PHASE" </dev/null)
    if [[ "$LIVE_VER" != "$CODE_VERSION" ]]; then
        echo "BLOCKED_CODE_DRIFT: code changed while awaiting sweep admission ($CODE_VERSION -> $LIVE_VER)" >&2
        exit 45
    fi
fi

case "$MODE" in
    quick)
        LIMIT=10
        ;;
    build)
        LIMIT=240
        ;;
    agent)
        AGENT_CONCURRENCY="${HARNESS_AGENT_CONCURRENCY:-$([[ "$DEV_TRAIN" == "1" ]] && echo 1 || echo 4)}"
        if [[ ! "$AGENT_CONCURRENCY" =~ ^[1-9][0-9]*$ ]]; then
            echo "ERROR: HARNESS_AGENT_CONCURRENCY must be a positive integer (got '$AGENT_CONCURRENCY')" >&2
            exit 2
        fi
        if [[ "$DEV_TRAIN" == "1" ]]; then
            if (( AGENT_CONCURRENCY == 1 )); then
                LIMIT=5400
                AGENT_CPU_QUOTA="800%"
                AGENT_NUMBA_THREADS=6
                AGENT_MEM_HIGH="10G"
                AGENT_MEM_MAX="12G"
            elif (( AGENT_CONCURRENCY <= 5 )); then
                LIMIT=2700
                AGENT_CPU_QUOTA="400%"
                AGENT_NUMBA_THREADS=4
                AGENT_MEM_HIGH="6G"
                AGENT_MEM_MAX="8G"
            else
                LIMIT=1800
                AGENT_CPU_QUOTA="200%"
                AGENT_NUMBA_THREADS=2
                AGENT_MEM_HIGH="5G"
                AGENT_MEM_MAX="6G"
            fi
        else
            LIMIT=1800
            AGENT_CPU_QUOTA="400%"
            AGENT_NUMBA_THREADS=4
            AGENT_MEM_HIGH="6G"
            AGENT_MEM_MAX="8G"
        fi
        ;;
    sweep)
        # Around-the-clock sweep admission: measured disk (42) and memory (46) headroom, plus manual load1 <= 16.0 (44).
        _check_sweep_headroom 0
        ALLOW_HIGH_LOAD="$ALLOW_HIGH_LOAD" python3 -B - --phase "$PHASE" <<'PY'
import os, sys

load1 = os.getloadavg()[0]
if load1 > 16.0 and os.environ.get("ALLOW_HIGH_LOAD") != "1":
    print(f"BLOCKED_HOST_LOAD: 1-min load={load1:.2f} > 16.0", file=sys.stderr)
    sys.exit(44)
PY
        LIMIT=43200
        ;;
    *)
        echo "ERROR: unknown mode '$MODE' (expected quick|build|sweep|agent)" >&2
        exit 2
        ;;
esac

# Unified running-sweep supervisor: launches systemd-run scope preserving piped stdin (<&0),
# polls measured disk & memory headroom, freezes/thaws in-place without burning study_s, and thaws on INT/TERM.
_run_supervised_sweep() {
    local finalize_fn="$1"
    shift
    local scope_unit="ats-harness-sweep-$$-${RANDOM}.scope"
    local child_pid=""
    local sleep_pid=""
    local frozen=0

    _sweep_on_signal() {
        local sig_rc="$1"
        trap '' INT TERM
        if [[ -n "$sleep_pid" ]]; then
            kill "$sleep_pid" 2>/dev/null || true
            wait "$sleep_pid" 2>/dev/null || true
        fi
        systemctl --user thaw "$scope_unit" </dev/null 2>/dev/null || true
        if [[ -n "$child_pid" ]]; then
            kill -TERM "$child_pid" 2>/dev/null || true
            systemctl --user kill -s SIGTERM "$scope_unit" </dev/null 2>/dev/null || true
            wait "$child_pid" 2>/dev/null || true
        fi
        if [[ -n "$finalize_fn" ]]; then
            "$finalize_fn" "$sig_rc" || true
        fi
        exit "$sig_rc"
    }
    trap '_sweep_on_signal 130' INT
    trap '_sweep_on_signal 143' TERM

    systemd-run --user --scope --quiet \
        --unit="$scope_unit" \
        -p CPUQuota=400% \
        -p CPUWeight=10 \
        -p "RuntimeMaxSec=${LIMIT}" \
        -p MemoryHigh=6G \
        -p MemoryMax=8G \
        -p MemorySwapMax=0 \
        nice -n 19 ionice -c 3 \
        "$@" <&0 &
    child_pid=$!

    local rc=0
    local reaped=0
    while (( reaped == 0 )); do
        if ! kill -0 "$child_pid" 2>/dev/null; then
            wait "$child_pid" || rc=$?
            reaped=1
            break
        fi
        if _check_sweep_headroom 1; then
            if (( frozen == 1 )); then
                if systemctl --user thaw "$scope_unit" </dev/null 2>/dev/null; then
                    frozen=0
                fi
            fi
        else
            if (( frozen == 0 )); then
                if systemctl --user freeze "$scope_unit" </dev/null 2>/dev/null; then
                    frozen=1
                fi
            fi
        fi
        sleep "$HEADROOM_POLL_SEC" </dev/null &
        sleep_pid=$!
        local done_pid=""
        local wrc=0
        wait -p done_pid -n "$child_pid" "$sleep_pid" || wrc=$?
        if [[ "$done_pid" == "$child_pid" ]]; then
            rc=$wrc
            reaped=1
        fi
        kill "$sleep_pid" 2>/dev/null || true
        wait "$sleep_pid" 2>/dev/null || true
        sleep_pid=""
    done

    trap '' INT TERM
    if [[ -n "$finalize_fn" ]]; then
        "$finalize_fn" "$rc"
    fi
    trap - INT TERM
    return "$rc"
}

# Helper to add unique RO file mask (--ro-bind /dev/null <file>)
QUARANTINE_MASKS=()
declare -A _SEEN_MASK=()
_add_mask() {
    local f="$1"
    if [[ -f "$f" ]]; then
        local real
        real=$(realpath -e "$f" 2>/dev/null || printf '%s' "$f")
        if [[ -z "${_SEEN_MASK[$real]:-}" ]]; then
            _SEEN_MASK[$real]=1
            QUARANTINE_MASKS+=(--ro-bind /dev/null "$real")
        fi
    fi
}

_add_mask "$TELEMETRY_ENV"
BACKTESTS_ROOTS=("/mnt/data/ats-strategies-backtests")
if [[ -n "${HARNESS_BACKTESTS_DIR:-}" && "$HARNESS_BACKTESTS_DIR" != "/mnt/data/ats-strategies-backtests" ]]; then
    BACKTESTS_ROOTS+=("$HARNESS_BACKTESTS_DIR")
fi
MARKET_DATA_ROOTS=("/mnt/data/market-data")
if [[ -n "${MARKET_DATA_ROOT:-}" && "$MARKET_DATA_ROOT" != "/mnt/data/market-data" ]]; then
    MARKET_DATA_ROOTS+=("$MARKET_DATA_ROOT")
fi
MARKET_DATA_HUBS=("/mnt/data/market-data/local")
if [[ -n "${MARKET_DATA_HUB:-}" && "$MARKET_DATA_HUB" != "/mnt/data/market-data/local" ]]; then
    MARKET_DATA_HUBS+=("$MARKET_DATA_HUB")
fi
if [[ -n "${MARKET_DATA_ROOT:-}" && "$MARKET_DATA_ROOT/local" != "/mnt/data/market-data/local" ]]; then
    MARKET_DATA_HUBS+=("$MARKET_DATA_ROOT/local")
fi

# Resolve aliases before hiding the hub, including independently mounted external stores.
RESOURCE_MASKS=()
declare -A HIDDEN_DIRS=()
_hide_directory() {
    [[ -d "$1" ]] || return 0
    local path
    path=$(realpath -e "$1")
    if [[ "$path" != / && -z "${HIDDEN_DIRS[$path]:-}" ]]; then
        RESOURCE_MASKS+=(--tmpfs "$path")
        HIDDEN_DIRS[$path]=1
    fi
}
# A file mask alone would expose the next atomic publication. Hide the directories
# even before the first receipt, then bind only this operation's permitted inputs.
STATE_ROOTS=("$STATE" "$DEFAULT_STATE" "$WS")
PRIVATE_ROOTS="${XDG_STATE_HOME:-$REAL_HOME/.local/state}/ats-harness/private_state_roots"
if (( PRIVATE_EXAM )); then
    # The registry of roots is itself masked inside the exam sandbox.
    PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B -c \
        'from harness import data, registry; registry.record_private_state_root(data.STATE_ROOT)' </dev/null
fi
if [[ -f "$PRIVATE_ROOTS" ]]; then
    while IFS= read -r root; do
        [[ "$root" == /* && -d "$root" ]] && STATE_ROOTS+=("$root")
    done < "$PRIVATE_ROOTS"
    _hide_directory "${PRIVATE_ROOTS%/*}"
fi
for path in "${PUBLICATION_DIRS[@]}"; do
    case "${path%/}" in
        */inputs|*/deployment)
            root=$(dirname -- "$path")
            [[ -d "$root" ]] || (umask 077; mkdir -p -- "$root")
            STATE_ROOTS+=("$root") ;;
    esac
done
for root in "${STATE_ROOTS[@]}"; do
    [[ -d "$root" ]] || continue
    if (( ! PRIVATE_EXAM )) || [[ ! "$root" -ef "$STATE" ]]; then
        mkdir -p -m 700 "$root/registry/private_exam"
        _hide_directory "$root/registry/private_exam"
    fi
    if (( ! DEPLOYMENT_VALIDATION )) || [[ ! "$root" -ef "$STATE" ]]; then
        mkdir -p -m 700 "$root/deployment"
        _hide_directory "$root/deployment"
    fi
    if [[ ! "$root" -ef "$STATE" || -L "$root/inputs" ]]; then
        mkdir -p -m 700 "$root/inputs"
        _hide_directory "$root/inputs"
    fi
done
if (( DEPLOYMENT_VALIDATION )); then
    # The fixed deployment replay verifies prior grades but must never see the host scorecard.
    EXAM_LEDGER="$STATE/registry/private_exam/phase1_private_exam.jsonl"
    if [[ -f "$EXAM_LEDGER" && ! -L "$EXAM_LEDGER" ]]; then
        RESOURCE_MASKS+=(--ro-bind "$EXAM_LEDGER" "$EXAM_LEDGER")
    fi
fi
INPUT_BINDS=()
if (( DEPLOYMENT_VALIDATION )); then
    INPUT_BINDS+=(--ro-bind "$SNAPSHOT" "$SNAPSHOT")
else
    allow_legacy=$(( ! DEV_TRAIN && ! PRIVATE_EXAM ))
    # Either half of a configured state identifies the sibling publication directory.
    for path in "${PUBLICATION_DIRS[@]}"; do
        case "${path%/}" in
            */inputs) PUBLICATION_DIRS+=("$(dirname -- "$path")/deployment") ;;
            */deployment) PUBLICATION_DIRS+=("$(dirname -- "$path")/inputs") ;;
        esac
    done
    for path in "${PUBLICATION_DIRS[@]}"; do
        [[ -n "$path" ]] || continue
        [[ -d "$path" ]] || (umask 077; mkdir -p -- "$path")
        if [[ "$path" -ef "$STATE/inputs" ]]; then
            # The active inputs mount must keep the pass-specific literature or exam archive.
            allow_legacy=0
        else
            _hide_directory "$path"
        fi
    done
    if (( allow_legacy )); then
        path="$STATE/inputs/execution_physics.json"
        if [[ -f "$path" && ! -L "$path" ]]; then INPUT_BINDS+=(--ro-bind "$path" "$path"); fi
    fi
    if [[ "$MODE" != agent ]]; then
        for path in "$STATE/inputs/post2023_archive_fixtures.json"{,.sha256}; do
            if [[ -f "$path" && ! -L "$path" ]]; then INPUT_BINDS+=(--ro-bind "$path" "$path"); fi
        done
    fi
fi
if (( DEV_TRAIN )) || [[ "$MODE" == quick || ( "$MODE" == sweep && "$PRIVATE_EXAM" == 0 ) ]]; then
    for hub in "${MARKET_DATA_HUBS[@]}"; do
        _hide_directory "$hub/equities/alpaca"
        _hide_directory "$hub/futures/cme-1s"
        _hide_directory "$hub"
    done
    for root in "${MARKET_DATA_ROOTS[@]}"; do _hide_directory "$root"; done
    for root in "${BACKTESTS_ROOTS[@]}"; do
        _add_mask "$root/2026-12-08-per-future/data/bars/MNQ_m1.parquet"
    done
fi

HARNESS_REVISION=""
if (( PRIVATE_EXAM || DEPLOYMENT_VALIDATION )) || \
    [[ -n "$RESERVE_SPEC" && "$PHASE" == phase1 && -f "$PACK_DIR/DEV_ADMISSION_RECEIPT.json" ]]; then
    # Pack outputs change between passes. Pin the harness revision independently.
    HARNESS_REVISION=$(PYTHONPATH="$WS/src" python3 -B -c \
        'from harness import studies; print(studies.code_version(harness_only=True))' </dev/null) || exit 45
    if (( PRIVATE_EXAM )); then CODE_VERSION="$HARNESS_REVISION"; fi
    if (( DEPLOYMENT_VALIDATION )); then
        CODE_VERSION=$(PYTHONPATH="$WS/src" python3 -B -c \
            'from harness import studies; print(studies.code_version())' </dev/null) || exit 45
        [[ "$CODE_VERSION" =~ ^[0-9a-f]{40}$ ]] || { echo "BLOCKED_CODE_DRIFT: dirty deployment checkout" >&2; exit 45; }
    fi
fi

PHASE_BINDS=()
if (( ! DEV_TRAIN )) && [[ -n "$WORKER_PACK" || "$MODE" == "sweep" ]]; then
    # Direct sandbox callers also need a verified registry, even without the worker launcher.
    PHASE_INPUTS=$(PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B - --phase "$PHASE" "$MODE" "${RESERVE_SPEC:+reserved}" "$PRIVATE_EXAM" "$DEPLOYMENT_VALIDATION" <<'PY'
import sys
from harness.registry import PHASE_CONFIGS, Phase1Registry

phase, mode, reserved, private, deployment = sys.argv[2:]
Phase1Registry(phase=phase).init()
for name in PHASE_CONFIGS:
    reg = Phase1Registry(phase=name)
    if reg.path.is_file():
        if name != phase:
            reg.verify_chain()
        print(reg.path)
if private == "1":
    from harness.datasets import train_data_paths, verified_context_hashes, verified_train_hashes
    for first in (True, False):
        verified_train_hashes(pass1_only=first)
        verified_context_hashes(dev_train=True, pass1_only=first)
        for path in train_data_paths(pass1_only=first):
            if path.is_file() and not path.is_symlink():
                print(path)
            else:
                raise SystemExit(f"ERROR: missing or invalid dev_train dataset {path.name}")
if mode == "sweep" or (phase == "phase1" and mode in ("quick", "build")):
    from harness.datasets import MNQ_QUOTES, verified_context_hashes, verified_dataset_hashes, worker_data_paths
    from harness.tbbo import check_quote_bounds
    # The private owner verifies exam payloads only after development admission.
    if mode == "sweep" and not reserved and private != "1":
        verified_dataset_hashes(phase)
    if mode == "sweep" and phase != "phase3" and private != "1":
        verified_context_hashes(dev_train=False)
    for path in worker_data_paths(phase):
        if (private == "1" or deployment == "1") and path.name in MNQ_QUOTES:
            continue
        if path.is_file() and not path.is_symlink():
            if path.name in MNQ_QUOTES:
                check_quote_bounds(path)
            print(path)
        elif mode == "sweep":
            raise SystemExit(f"ERROR: missing or invalid dataset {path.name}")
PY
    )
    while IFS= read -r path; do
        PHASE_BINDS+=(--ro-bind "$path" "$path")
    done <<< "$PHASE_INPUTS"
fi
if (( FROZEN || PRIVATE_EXAM )); then
    FRONTIER="$STATE/registry/phase1_frontier.jsonl"
    [[ -f "$FRONTIER" && ! -L "$FRONTIER" ]] || { echo "ERROR: missing phase1 frontier" >&2; exit 2; }
    PHASE_BINDS+=(--ro-bind "$FRONTIER" "$FRONTIER")
fi

# Numba's per-function cache does not track changes to imported simulator dependencies.
_numba_cache_key() {
    python3 -B -P - "$WS" "$NUMBA_THREADS" <<'PY'
import hashlib, importlib.metadata, platform, sys
from pathlib import Path

root = Path(sys.argv[1])
digest = hashlib.sha256()
for source in sorted([*root.glob("src/harness/**/*.py"), *root.glob("configs/firms/*.json")]):
    digest.update(str(source.relative_to(root)).encode() + b"\0")
    digest.update(hashlib.sha256(source.read_bytes()).digest())
for field in (platform.python_version(), importlib.metadata.version("numba"), sys.argv[2]):
    digest.update(field.encode() + b"\0")
print(digest.hexdigest())
PY
}

NUMBA_THREADS=4
if [[ -n "$WORKER_PACK" ]]; then
    NUMBA_THREADS="${NUMBA_NUM_THREADS:-${AGENT_NUMBA_THREADS:-4}}"
fi
if (( ! DEPLOYMENT_VALIDATION )); then
    NUMBA_BIND="$NUMBA_ROOT/$(_numba_cache_key)"
    [[ "$(realpath -m -- "$NUMBA_BIND")" == "$NUMBA_BIND" ]] || { echo "ERROR: symlinked Numba cache" >&2; exit 2; }
    mkdir -p -m 700 "$NUMBA_BIND"
fi

if [[ -n "$WORKER_PACK" ]]; then
    # Positive allowlist confinement over /mnt/data, $REAL_HOME, and custom credential roots.
    REAL_HOME_CANON=$(realpath -e "$REAL_HOME" 2>/dev/null || printf '%s' "$REAL_HOME")
    BWRAP_ARGS=(
        --ro-bind / /
        --dev /dev
        --proc /proc
        --tmpfs /tmp
        --tmpfs /run
        --tmpfs /mnt/data
    )
    if [[ -n "$REAL_HOME_CANON" && -d "$REAL_HOME_CANON" \
        && "$REAL_HOME_CANON" != "/" \
        && "$REAL_HOME_CANON" != /tmp && "$REAL_HOME_CANON" != /tmp/* \
        && "$REAL_HOME_CANON" != /mnt/data && "$REAL_HOME_CANON" != /mnt/data/* ]]; then
        BWRAP_ARGS+=(--tmpfs "$REAL_HOME_CANON")
    fi

    # Selectively RO-bind only required runtime paths inside $REAL_HOME (never credentials, state, or .claude.json*).
    _EXPOSED_BIND_DST=()
    _EXPOSED_BIND_SRC=()
    _record_exposed_dir() {
        local dst="$1"
        [[ -n "$dst" ]] || return 0
        local src
        src=$(realpath -e "$dst" 2>/dev/null || printf '%s' "$dst")
        _EXPOSED_BIND_DST+=("$dst")
        _EXPOSED_BIND_SRC+=("$src")
    }

    for rt_sub in \
        ".local/bin" \
        ".local/libexec" \
        ".local/lib/node_modules" \
        ".local/share/claude" \
        ".local/share/node" \
        ".local/share/uv" \
        ".dotnet-sdk"
    do
        if [[ -e "$REAL_HOME_CANON/$rt_sub" ]]; then
            BWRAP_ARGS+=(--ro-bind "$REAL_HOME_CANON/$rt_sub" "$REAL_HOME_CANON/$rt_sub")
            _record_exposed_dir "$REAL_HOME_CANON/$rt_sub"
        fi
    done
    shopt -s nullglob
    for py_dir in "$REAL_HOME_CANON"/.local/lib/python*; do
        if [[ -d "$py_dir" ]]; then
            BWRAP_ARGS+=(--ro-bind "$py_dir" "$py_dir")
            _record_exposed_dir "$py_dir"
        fi
    done
    shopt -u nullglob

    # Create parent dirs inside tmpfs /mnt/data and selectively RO-bind harness code & configs.
    # Exclude README.md in --dev-train mode so post-2023 pack summary tables stay strictly outside the sandbox.
    BWRAP_ARGS+=(--tmpfs "$WS" --dir "$WS/packs")
    _RO_SUBS=(src configs scripts PLAYBOOK.md)
    (( DEV_TRAIN == 0 )) && _RO_SUBS+=(README.md)
    for sub in "${_RO_SUBS[@]}"; do
        if [[ -e "$WS/$sub" ]]; then
            BWRAP_ARGS+=(--ro-bind "$WS/$sub" "$WS/$sub")
            [[ -d "$WS/$sub" ]] && _record_exposed_dir "$WS/$sub"
        fi
    done
    if [[ -d "$WS/packs/example_orb" ]]; then
        BWRAP_ARGS+=(--ro-bind "$WS/packs/example_orb" "$WS/packs/example_orb")
        _record_exposed_dir "$WS/packs/example_orb"
    fi
    PRIORS="$WS/packs/DEV_TRAIN_PRIORS.md"
    (( PASS1_ONLY )) && PRIORS="$WS/packs/DEV_TRAIN_PASS1_PRIORS.md"
    if (( DEV_TRAIN )); then
        _hide_directory "$WS/src/harness/__pycache__"
        [[ -f "$PRIORS" && ! -L "$PRIORS" ]] || { echo "ERROR: missing pass-specific priors" >&2; exit 2; }
    fi
    if [[ -f "$PRIORS" ]]; then
        BWRAP_ARGS+=(--ro-bind "$PRIORS" "$PRIORS")
    fi

    # State allowlist: fresh tmpfs over $STATE (or its data/inputs/registry subdirs if $STATE == $WS)
    # and $STATE/.build/workers so custom HARNESS_STATE paths outside /mnt/data and /tmp conceal
    # drift/raw-data/sibling-auth files; expose ONLY allowlisted files & caches.
    if [[ "$STATE" != "$WS" ]]; then
        BWRAP_ARGS+=(--tmpfs "$STATE")
    else
        BWRAP_ARGS+=(--dir "$STATE")
        [[ -d "$STATE/inputs" ]] && BWRAP_ARGS+=(--tmpfs "$STATE/inputs")
        [[ -d "$STATE/data" ]] && BWRAP_ARGS+=(--tmpfs "$STATE/data")
        [[ -d "$STATE/registry" ]] && BWRAP_ARGS+=(--tmpfs "$STATE/registry")
    fi
    BWRAP_ARGS+=(
        --dir "$STATE/inputs"
        --dir "$STATE/registry"
        --dir "$STATE/.build"
        --tmpfs "$STATE/.build/workers"
        --dir "$WORKER_BUILD"
    )
    if (( FROZEN || SCREEN )); then
        BWRAP_ARGS+=(--dir "$TMP_BIND" --dir "$DOTNET_HOME_BIND" --dir "$NUMBA_BIND")
    else
        BWRAP_ARGS+=(
            --bind "$TMP_BIND" "$TMP_BIND"
            --bind "$DOTNET_HOME_BIND" "$DOTNET_HOME_BIND"
            --bind "$NUMBA_BIND" "$NUMBA_BIND"
        )
        _record_exposed_dir "$TMP_BIND"
        _record_exposed_dir "$DOTNET_HOME_BIND"
        _record_exposed_dir "$NUMBA_BIND"
    fi
    if (( DEV_TRAIN )); then
        ACAD_DB="$STATE/inputs/academic_pre2024.db"
        (( PASS1_ONLY )) && ACAD_DB="$STATE/inputs/academic_pre2022.db"
        if [[ -n "${ACADEMIC_PAPERS_DB:-}" && "$ACADEMIC_PAPERS_DB" != "$ACAD_DB" ]]; then
            _add_mask "$ACADEMIC_PAPERS_DB"
        fi
        if [[ ! -f "$ACAD_DB" || -L "$ACAD_DB" || ! -f "$ACAD_DB.sha256" || -L "$ACAD_DB.sha256" ]] \
            || [[ "$(cd "$STATE/inputs" && sha256sum "${ACAD_DB##*/}")" != "$(<"$ACAD_DB.sha256")" ]]; then
            echo "ERROR: missing or mismatched literature snapshot $ACAD_DB" >&2
            exit 2
        fi
    else
        ACAD_DB="${ACADEMIC_PAPERS_DB:-$REAL_HOME/git/academic-papers/rag/academic.db}"
    fi
    if (( ! PRIVATE_EXAM )) && [[ -f "$ACAD_DB" ]]; then
        BWRAP_ARGS+=(--ro-bind "$ACAD_DB" "$ACAD_DB")
    fi
    BWRAP_ARGS+=("${INPUT_BINDS[@]}" "${PHASE_BINDS[@]}")
    if (( PRIVATE_EXAM == 1 )); then
        mkdir -p "$STATE/registry/private_exam"
        BWRAP_ARGS+=(--bind "$STATE/registry/private_exam" "$STATE/registry/private_exam")
    fi

    if [[ "$MODE" == "agent" && "$FROZEN" == 0 && "$SCREEN" == 0 ]]; then
        RESOLV_TARGET=$(readlink -f /etc/resolv.conf 2>/dev/null || true)
        if [[ -n "$RESOLV_TARGET" && -f "$RESOLV_TARGET" && "$RESOLV_TARGET" == /run/* ]]; then
            BWRAP_ARGS+=(--ro-bind "$RESOLV_TARGET" "$RESOLV_TARGET")
        fi
        BWRAP_ARGS+=(--bind "$PACK_DIR" "$PACK_DIR")
        _record_exposed_dir "$PACK_DIR"
        NET_FLAGS=(--unshare-pid --die-with-parent)
    else
        if [[ "$MODE" == "sweep" ]] || (( SCREEN || FROZEN )); then
            BWRAP_ARGS+=(
                --ro-bind "$PACK_DIR" "$PACK_DIR"
                --bind "$PACK_DIR/ledger" "$PACK_DIR/ledger"
                --bind "$PACK_DIR/reports" "$PACK_DIR/reports"
            )
            if (( FROZEN )); then
                RECEIPT="$PACK_DIR/DEV_ADMISSION_RECEIPT.json"
                [[ ! -e "$RECEIPT" && ! -L "$RECEIPT" ]] || { echo "ERROR: existing development receipt" >&2; exit 2; }
                BWRAP_ARGS+=(--bind "$RECEIPT" "$RECEIPT")
            fi
        else
            BWRAP_ARGS+=(--bind "$PACK_DIR" "$PACK_DIR")
        fi
        _record_exposed_dir "$PACK_DIR"
        NET_FLAGS=(--unshare-net --unshare-pid --die-with-parent)
    fi

    # Apply custom credential-root masks AFTER runtime/pack/cache binds so roots outside $REAL_HOME or
    # inside re-exposed home binds cannot leak, then bind ONLY the owning agent's staged dirs last.
    ACTIVE_AC_CANON=""
    ACTIVE_AH_CANON=""
    [[ -n "$AGENT_CONFIG_DIR" ]] && ACTIVE_AC_CANON=$(realpath -m "$AGENT_CONFIG_DIR" 2>/dev/null || printf '%s' "$AGENT_CONFIG_DIR")
    [[ -n "$AGENT_HOME" ]] && ACTIVE_AH_CANON=$(realpath -m "$AGENT_HOME" 2>/dev/null || printf '%s' "$AGENT_HOME")
    if (( DEV_TRAIN )); then
        for d in "$ACTIVE_AC_CANON" "$ACTIVE_AH_CANON"; do
            if [[ -n "$d" && "$d" != "$WORKER_BUILD"/auth.*/* ]]; then
                echo "ERROR: --dev-train only admits launcher-staged credentials" >&2
                exit 2
            fi
        done
    fi

    _WORKER_HIDE_CANDIDATES=()
    for d in "${INCOMING_CRED_ROOTS[@]}" "${HIDE_DIRS[@]}"; do
        [[ -n "$d" ]] && _WORKER_HIDE_CANDIDATES+=("$d")
    done

    declare -A _SEEN_TMPFS=()
    _add_worker_tmpfs() {
        local target="$1"
        [[ -n "$target" && "$target" != "/" && "$target" != "$REAL_HOME_CANON" ]] || return 0
        [[ -n "$ACTIVE_AC_CANON" && "$target" == "$ACTIVE_AC_CANON" ]] && return 0
        [[ -n "$ACTIVE_AH_CANON" && "$target" == "$ACTIVE_AH_CANON" ]] && return 0
        if [[ -z "${_SEEN_TMPFS[$target]:-}" ]]; then
            _SEEN_TMPFS[$target]=1
            BWRAP_ARGS+=(--tmpfs "$target")
        fi
    }

    for d in "${_WORKER_HIDE_CANDIDATES[@]}"; do
        if [[ -n "$d" && -d "$d" ]]; then
            real_d=$(realpath -e "$d" 2>/dev/null || printf '%s' "$d")
            norm_d=$(realpath -s -m "$d" 2>/dev/null || printf '%s' "${d%/}")
            if [[ "$real_d" == "/" || "$real_d" == "$REAL_HOME_CANON" ]]; then
                continue
            fi
            if [[ -n "$ACTIVE_AC_CANON" && "$real_d" == "$ACTIVE_AC_CANON" ]]; then
                continue
            fi
            if [[ -n "$ACTIVE_AH_CANON" && "$real_d" == "$ACTIVE_AH_CANON" ]]; then
                continue
            fi
            for idx in "${!_EXPOSED_BIND_DST[@]}"; do
                exp_dst="${_EXPOSED_BIND_DST[$idx]}"
                exp_src="${_EXPOSED_BIND_SRC[$idx]}"
                if [[ "$real_d" == "$exp_src" || "$real_d" == "$exp_src"/* ]]; then
                    _add_worker_tmpfs "${exp_dst}${real_d#"$exp_src"}"
                elif [[ "$exp_src" == "$real_d"/* || "$exp_dst" == "$real_d"/* ]] \
                    || { [[ -n "$norm_d" && "$norm_d" != "/" && "$norm_d" != "$REAL_HOME_CANON" ]] \
                         && [[ "$exp_dst" == "$norm_d" || "$exp_dst" == "$norm_d"/* ]]; }; then
                    _add_worker_tmpfs "$exp_dst"
                fi
            done
            if [[ -z "$REAL_HOME_CANON" || "$REAL_HOME_CANON" == "/" \
                || "$real_d" != "$REAL_HOME_CANON"/* ]]; then
                _add_worker_tmpfs "$real_d"
            fi
        fi
    done

    if [[ "$MODE" == "agent" ]]; then
        if [[ -n "$AGENT_CONFIG_DIR" ]]; then
            mkdir -p "$AGENT_CONFIG_DIR"
            BWRAP_ARGS+=(--bind "$AGENT_CONFIG_DIR" "$AGENT_CONFIG_DIR")
        fi
        if [[ -n "$AGENT_HOME" ]]; then
            mkdir -p "$AGENT_HOME"
            BWRAP_ARGS+=(--bind "$AGENT_HOME" "$AGENT_HOME")
        fi
    fi

    # Honor explicit caller-supplied quarantine masks too.
    if [[ -n "${HARNESS_QUARANTINE_FILES:-}" ]]; then
        IFS=':' read -ra EXTRA_Q <<< "$HARNESS_QUARANTINE_FILES"
        for f in "${EXTRA_Q[@]}"; do
            _add_mask "$f"
        done
    fi

    EFFECTIVE_HOME="$REAL_HOME"
    if [[ "$MODE" == "agent" && -n "$AGENT_HOME" ]]; then
        EFFECTIVE_HOME="$AGENT_HOME"
    fi

    CLEAN_ENV=(
        env -i
        PATH="${PATH:-/usr/local/bin:/usr/bin:/bin}"
        HOME="$EFFECTIVE_HOME"
        USER="${USER:-$(id -un)}"
        LANG="${LANG:-C.UTF-8}"
        LC_ALL="${LC_ALL:-C.UTF-8}"
        TZ="${TZ:-America/Chicago}"
        HARNESS_STATE="$STATE"
        HARNESS_PHASE="$PHASE"
        HARNESS_WORKER_PACK="$WORKER_PACK"
        HARNESS_STUDY_S="${HARNESS_STUDY_S:-}"
        HARNESS_RESERVATION_ID="${HARNESS_RESERVATION_ID:-}"
        ACADEMIC_PAPERS_DB="$ACAD_DB"
        PYTHONPATH="${PYTHONPATH:-$WS/src:$WS}"
        PYTHONUSERBASE="$REAL_HOME_CANON/.local"
        PYTHONDONTWRITEBYTECODE=1
        NUMBA_NUM_THREADS="$NUMBA_THREADS"
        OMP_NUM_THREADS=1
        OPENBLAS_NUM_THREADS=1
        DOTNET_ROOT="$REAL_HOME/.dotnet-sdk"
        DOTNET_CLI_HOME="$DOTNET_HOME_BIND"
        DOTNET_PROCESSOR_COUNT=3
        DOTNET_EnableDiagnostics=0
        COMPlus_EnableDiagnostics=0
        DOTNET_CLI_TELEMETRY_OPTOUT=1
        DOTNET_NOLOGO=1
        NUMBA_CACHE_DIR="$NUMBA_BIND"
        TMPDIR="$TMP_BIND"
    )
    if (( ! DEV_TRAIN )); then
        CLEAN_ENV+=(HARNESS_CODE_VERSION="$CODE_VERSION" HARNESS_REVISION="$HARNESS_REVISION")
    fi
    if [[ "$MODE" == "agent" ]]; then
        CLEAN_ENV+=(
            CLAUDE_CODE_DISABLE_AUTO_MEMORY=1
            HARNESS_AGENT_CONCURRENCY="$AGENT_CONCURRENCY"
        )
        if [[ -n "$AGENT_CONFIG_DIR" ]]; then
            CLEAN_ENV+=(
                CLAUDE_CONFIG_DIR="$AGENT_CONFIG_DIR"
                CLAUDE_DA_HOME="$AGENT_CONFIG_DIR"
                CLAUDE_DA3_HOME="$AGENT_CONFIG_DIR"
                CODEX_HOME="$AGENT_CONFIG_DIR"
            )
        fi
    fi

    (( PRIVATE_EXAM )) && CLEAN_ENV+=(HARNESS_PRIVATE_EXAM=1)
    if [[ "$MODE" == "agent" ]]; then
        AGENT_CWD="$PACK_DIR"
        AGENT_SCOPE=(systemd-run --user --scope --quiet
            -p "CPUQuota=$AGENT_CPU_QUOTA" -p CPUWeight=10 -p "RuntimeMaxSec=$LIMIT"
            -p "MemoryHigh=$AGENT_MEM_HIGH" -p "MemoryMax=$AGENT_MEM_MAX" -p MemorySwapMax=0
            nice -n 16 ionice -c 3)
        if (( DEV_TRAIN )); then
            _frontier() {
                # Host-side claim checks load the active grids and share the agent's resource tier.
                "${AGENT_SCOPE[@]}" env PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" HARNESS_PASS1_ONLY="$PASS1_ONLY" \
                    HARNESS_CODE_VERSION="$CODE_VERSION" OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
                    NUMBA_NUM_THREADS="$AGENT_NUMBA_THREADS" python3 -B -P - "$@" <<'PY'
import os, subprocess, sys, time
from pathlib import Path
from harness import phase1_frontier, registry

try:
    if sys.argv[1] in ("claim", "screen", "consume"):
        # Enumerate mounts in the same host process that verifies hashes, bounds and finite inputs.
        from harness.datasets import train_data_paths
        if "--unscored" in sys.argv:
            print()
        else:
            from harness import studies
            try:
                os.environ["HARNESS_CODE_VERSION"] = studies.code_version(harness_only=True)
            except (OSError, subprocess.CalledProcessError, ValueError) as exc:
                print(exc, file=sys.stderr)
                raise SystemExit(45)
            print(os.environ["HARNESS_CODE_VERSION"])
        registry.Phase1Registry().init()
        for phase in registry.PHASE_CONFIGS:
            reg = registry.Phase1Registry(phase=phase)
            if phase != "phase1" and reg.path.is_file():
                reg.verify_chain()
        for path in train_data_paths(pass1_only=os.environ["HARNESS_PASS1_ONLY"] == "1"):
            if not path.is_file() or path.is_symlink():
                raise SystemExit(f"ERROR: missing or invalid dev_train dataset {path.name}")
            print(path)
    phase1_frontier.main()
except (SystemExit, ValueError, OSError) as exc:
    if sys.argv[1] == "claim" and os.environ.get("HARNESS_DISPATCH_PATH"):
        dispatch = Path(os.environ["HARNESS_DISPATCH_PATH"])
        start, *args = dispatch.read_bytes().decode().split("\0")[:-1]
        rc = exc.code if isinstance(exc, SystemExit) and isinstance(exc.code, int) else 1
        phase1_frontier.main(["attempt", sys.argv[2], *args, "--exit-code", str(rc),
                              "--wall-seconds", str(time.monotonic() - float(start))])
        dispatch.with_name("recorded").touch(exist_ok=False)
    raise
PY
            }
            ACTION=claim
            if (( FROZEN || SCREEN )); then
                ACTION=screen
                (( FROZEN )) && ACTION=consume
                AGENT_CWD="$WS"
                CLEAN_ENV+=(PYTHONSAFEPATH=1 PATH=/usr/local/bin:/usr/bin:/bin
                    HARNESS_FROZEN_VALIDATION_MANIFEST="$PACK_DIR/FREEZE_TRANSITION.json")
            else
                CLEAN_ENV+=(HARNESS_MECHANISM_FAMILY="${CLAIM_FAMILY:-$CLAIM_MECHANISM}")
            fi
            PENDING_SIG=0
            trap 'PENDING_SIG=130' INT
            trap 'PENDING_SIG=143' TERM
            ADMISSION=$(trap '' INT TERM; _frontier "$ACTION" "$PACK_DIR" "${CLAIM_ARGS[@]}" "${ATTEMPT_ARGS[@]}")
            CODE_VERSION="${ADMISSION%%$'\n'*}"
            ADMISSION="${ADMISSION#*$'\n'}"
            CLAIM_ID="${ADMISSION##*$'\n'}"
            _finish_dispatch() {
                local rc="$1"
                trap '' INT TERM
                if (( SCREEN && rc == 0 )) && [[ -f "$PACK_DIR/reports/PASS1.json" ]]; then
                    _frontier freeze "$PACK_DIR"
                else
                    _frontier finish "$PACK_DIR" --claim-id "$CLAIM_ID" --exit-code "$rc"
                fi
            }
            trap '_finish_dispatch "$?"' EXIT
            while IFS= read -r path; do
                BWRAP_ARGS+=(--ro-bind "$path" "$path")
            done <<< "${ADMISSION%$'\n'*}"
            if (( FROZEN )); then
                (set -o noclobber; : > "$RECEIPT")
            fi
            CLEAN_ENV+=(HARNESS_DEV_TRAIN=1 HARNESS_PASS1_ONLY="$PASS1_ONLY"
                HARNESS_CODE_VERSION="$CODE_VERSION" HARNESS_REVISION="$CODE_VERSION"
                HARNESS_CLAIM_ID="$CLAIM_ID" PYTHONPATH="$WS/src")
        fi
        AGENT_CMD=("${AGENT_SCOPE[@]}" bwrap "${BWRAP_ARGS[@]}" "${QUARANTINE_MASKS[@]}" "${RESOURCE_MASKS[@]}"
            --chdir "$AGENT_CWD" "${NET_FLAGS[@]}" -- "${CLEAN_ENV[@]}" "$@")
        if (( ! DEV_TRAIN )); then
            exec "${AGENT_CMD[@]}"
        fi
        (( PENDING_SIG == 0 )) || exit "$PENDING_SIG"
        "${AGENT_CMD[@]}" <&0 &
        AGENT_PID=$!
        _interrupt_dispatch() {
            trap '' INT TERM
            kill -TERM "$AGENT_PID" 2>/dev/null || true
            wait "$AGENT_PID" || true
            exit "$1"
        }
        trap '_interrupt_dispatch 130' INT
        trap '_interrupt_dispatch 143' TERM
        (( PENDING_SIG == 0 )) || _interrupt_dispatch "$PENDING_SIG"
        wait "$AGENT_PID"
        exit $?
    elif [[ "$MODE" == "sweep" && -n "$RESERVE_SPEC" ]]; then
        # Capture INT/TERM before reservation creation so any handoff-window signal still reconciles RES_ID.
        PENDING_SIG=0
        RES_ID=""
        STUDY_S=""
        RES_LEDGER=""
        PRE_COMPLETED=0
        FINALIZED=0
        trap 'PENDING_SIG=130' INT
        trap 'PENDING_SIG=143' TERM

        # Reserve atomically AFTER flock + disk + headroom + code-drift + load admission gates pass.
        # Ignore INT/TERM inside the reservation helper so a process-group signal cannot abort it after
        # persistence and bypass reconciliation; the parent still records PENDING_SIG and reconciles cleanly.
        RES_JSON=$(trap '' INT TERM; PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B - --phase "$PHASE" "$RESERVE_SPEC" "$CODE_VERSION" "$$" "$PACK_DIR" <<'PY'
import json, sys
from pathlib import Path
from harness.datasets import verified_dataset_hashes, verified_exam_hashes, verified_quote_hashes
from harness.registry import Phase1Registry

phase, spec_arg, cver, pid, pack_dir = sys.argv[2:]
pack = Path(pack_dir)
spec = json.loads(spec_arg) if spec_arg.lstrip().startswith("{") else json.loads(Path(spec_arg).read_text(encoding="utf-8"))
if spec.get("phase", phase) != phase or spec["pack_id"] != pack.name:
    raise SystemExit("ERROR: reservation phase or pack differs from worker")
locked = phase == "phase1" and (pack / "DEV_ADMISSION_RECEIPT.json").exists()
hashes = verified_exam_hashes() if locked else verified_dataset_hashes(phase)
quotes = verified_quote_hashes(phase)
lpath = Path(spec["pack_ledger_path"])
if locked and lpath.resolve() != pack / "ledger/trials.jsonl":
    raise SystemExit("ERROR: registered ledger differs from worker pack")
pre_completed = 0
if lpath.is_file() and lpath.stat().st_size > 0:
    pre_completed = sum(
        1 for ln in lpath.read_text(encoding="utf-8").splitlines()
        if ln.strip() and json.loads(ln).get("status") in ("COMPLETED", "FAILED")
    )
reg = Phase1Registry(phase=phase)
row = reg.reserve(
    spec["mechanism_key"], spec["params"], pack_id=spec["pack_id"],
    dataset_hashes=hashes, quote_hashes=quotes, code_version=cver,
    hypothesis_family=spec.get("hypothesis_family"), require_design=phase != "phase1",
    delta_min=float(spec["delta_min"]), max_ruin_prob=float(spec["max_ruin_prob"]),
    max_outlay=float(spec["max_outlay"]), family_tag=spec.get("family_tag") or None,
    slot=spec.get("slot"), pack_ledger_path=lpath, owner_pid=int(pid),
)
print(f"{row['reservation_id']}\t{row['study_s']}\t{lpath}\t{pre_completed}")
PY
        )
        IFS=$'\t' read -r RES_ID STUDY_S RES_LEDGER PRE_COMPLETED <<< "$RES_JSON"
        finalize_reserved_sweep() {
            local exit_rc="$1"
            (( FINALIZED == 1 )) && return 0
            FINALIZED=1
            PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B - --phase "$PHASE" "$RES_ID" "$exit_rc" "$RES_LEDGER" "$PRE_COMPLETED" <<'PY'
import json, sys
from pathlib import Path
from harness.registry import Phase1Registry
from harness.stats import TrialLedger

phase, rid, rc, lpath, pre_done = sys.argv[2:]
rc, lpath, pre_done = int(rc), Path(lpath), int(pre_done)
reg = Phase1Registry(phase=phase)
if rc != 0:
    reg.reconcile_abandoned(rid, reason=f"stage2_exit_{rc}", force=True)
    raise SystemExit(0)
if not lpath.is_file() or lpath.stat().st_size == 0:
    reg.reconcile_abandoned(rid, reason="missing_pack_ledger_on_zero_exit", force=True)
    raise SystemExit("ERROR: Stage-2 sweep exited 0 without writing pack trial ledger")
head = TrialLedger(path=lpath).verify_chain()
rows = [json.loads(ln) for ln in lpath.read_text(encoding="utf-8").splitlines() if ln.strip()]
opened = {r["trial_id"] for r in rows if r.get("status") == "PRE_REGISTERED"}
done = {r["trial_id"] for r in rows if r.get("status") in ("COMPLETED", "FAILED")}
if opened - done:
    reg.reconcile_abandoned(rid, reason="open_trials_left_on_zero_exit", force=True)
    raise SystemExit(f"ERROR: Stage-2 sweep left open trials: {sorted(opened - done)}")
if len(done) <= pre_done:
    reg.reconcile_abandoned(rid, reason="no_completed_trials_recorded", force=True)
    raise SystemExit("ERROR: Stage-2 sweep exited 0 without completing any new trial")
reg.complete(rid, "COMPLETED", {"exit_code": 0, "new_trials": len(done) - pre_done}, status="COMPLETED", ledger_head=head)
PY
        }

        # Arm live handoff traps BEFORE checking PENDING_SIG so no signal can slip between check and re-arm.
        trap 'finalize_reserved_sweep 130 || true; exit 130' INT
        trap 'finalize_reserved_sweep 143 || true; exit 143' TERM
        if (( PENDING_SIG != 0 )); then
            finalize_reserved_sweep "$PENDING_SIG" || true
            exit "$PENDING_SIG"
        fi

        # Update CLEAN_ENV with host-assigned HARNESS_STUDY_S and HARNESS_RESERVATION_ID.
        SWEEP_ENV=()
        for kv in "${CLEAN_ENV[@]}"; do
            case "$kv" in
                HARNESS_STUDY_S=*) SWEEP_ENV+=("HARNESS_STUDY_S=$STUDY_S") ;;
                HARNESS_RESERVATION_ID=*) SWEEP_ENV+=("HARNESS_RESERVATION_ID=$RES_ID") ;;
                *) SWEEP_ENV+=("$kv") ;;
            esac
        done

        _run_supervised_sweep finalize_reserved_sweep \
            bwrap "${BWRAP_ARGS[@]}" "${QUARANTINE_MASKS[@]}" "${RESOURCE_MASKS[@]}" \
                --chdir "$WS" \
                "${NET_FLAGS[@]}" \
                -- \
            "${SWEEP_ENV[@]}" "$@"
        exit $?
    elif [[ "$MODE" == "sweep" ]]; then
        _run_supervised_sweep "" \
            bwrap "${BWRAP_ARGS[@]}" "${QUARANTINE_MASKS[@]}" "${RESOURCE_MASKS[@]}" \
                --chdir "$WS" \
                "${NET_FLAGS[@]}" \
                -- \
            "${CLEAN_ENV[@]}" "$@"
        exit $?
    else
        exec systemd-run --user --scope --quiet \
            -p CPUQuota=400% \
            -p CPUWeight=10 \
            -p "RuntimeMaxSec=${LIMIT}" \
            -p MemoryHigh=6G \
            -p MemoryMax=8G \
            -p MemorySwapMax=0 \
            nice -n 19 ionice -c 3 \
            bwrap "${BWRAP_ARGS[@]}" "${QUARANTINE_MASKS[@]}" "${RESOURCE_MASKS[@]}" \
                --chdir "$WS" \
                "${NET_FLAGS[@]}" \
                -- \
            "${CLEAN_ENV[@]}" "$@"
    fi
fi

# Default (non-worker-pack) mode: backward-compatible kernel quarantine + resource caps.
shopt -s nullglob
for md_root in "${MARKET_DATA_ROOTS[@]}"; do
    for f in \
        "$md_root"/.env* \
        "$md_root"/bundles/*/year=2026/*
    do
        _add_mask "$f"
    done
done
for md_hub in "${MARKET_DATA_HUBS[@]}"; do
    for f in \
        "$md_hub"/derived/mnq-context/holdout/* \
        "$md_hub"/derived/qqq-orderflow-1m/*2026* \
        "$md_hub"/thetadata-gdrive/*/*/*/year=2026/* \
        "$md_hub"/futures/cme-1s/*/*2026-08-01* \
        "$md_hub"/futures/cme-1s/*/*20261028* \
        "$md_hub"/futures/databento/*20261028* \
        "$md_hub"/futures/databento/*/*20261028* \
        "$md_hub"/futures/databento/GLBX-20261029-SPNFT74EBM/*
    do
        _add_mask "$f"
    done
    if [[ "$MODE" == "sweep" ]]; then
        for f in \
            "$md_hub"/futures/ninjatrader-1m/bars/*_m1.parquet \
            "$md_hub"/futures/ninjatrader-1m/bars/*_Minute1_*.csv
        do
            if [[ -f "$f" ]]; then
                _add_mask "$f"
            fi
        done
    fi
done
for f in \
    /mnt/data/cme-futures-1s/*/*2026-08-01* \
    "$REAL_HOME/git/reverse-engineered-trading/data/market-data/derived/es_session_volume_2010_20261028.parquet" \
    "$REAL_HOME/git/reverse-engineered-trading/data/market-data/derived/mes_session_volume_2010_20261028.parquet" \
    "$REAL_HOME/git/reverse-engineered-trading/data/market-data/derived/mnq_session_volume_2010_20261028.parquet" \
    "$REAL_HOME/git/reverse-engineered-trading/data/market-data/derived/nq_session_volume_2010_20261028.parquet"
do
    _add_mask "$f"
done
for root in "${BACKTESTS_ROOTS[@]}"; do
    _add_mask "$root/2026-12-03-regime-research/data/bars2/NQ_m1.parquet"
    if [[ "$MODE" == "sweep" || "$MODE" == "quick" ]]; then
        for f in \
            "$root"/2026-12-08-per-future/data/bars/*_m1.parquet \
            "$root"/2026-12-08-per-future/data/bars/*_Minute1_*.csv \
            "$root"/2026-11-24-replication/_data/*_1min.csv
        do
            if [[ -f "$f" ]]; then
                _add_mask "$f"
            fi
        done
    fi
done
if [[ -n "${HARNESS_QUARANTINE_FILES:-}" ]]; then
    IFS=':' read -ra EXTRA_Q <<< "$HARNESS_QUARANTINE_FILES"
    for f in "${EXTRA_Q[@]}"; do
        _add_mask "$f"
    done
fi
# Always mask raw drift files in general mode across active state, default state, and workspace.
for raw_dir in "$STATE/inputs" "$DEFAULT_STATE/inputs" "$WS/inputs"; do
    _add_mask "$raw_dir/drift_latest.json"
    _add_mask "$raw_dir/drift_cumulative.json"
done
shopt -u nullglob

STATE_ACCESS=--bind
if (( DEPLOYMENT_VALIDATION )); then
    STATE_ACCESS=--ro-bind
    TMP_BIND=/tmp
    NUMBA_BIND=/tmp/numba
fi
STATE_BINDS=("$STATE_ACCESS" "$WS" "$WS")
if [[ "$STATE" != "$WS" ]]; then
    STATE_BINDS+=("$STATE_ACCESS" "$STATE" "$STATE")
fi

GEN_BWRAP_ARGS=(
    --ro-bind / /
    --dev /dev
    --proc /proc
    --tmpfs /tmp
    --tmpfs /run
)
for d in "$REAL_HOME/.ssh" "$REAL_HOME/.config" "$REAL_HOME/.local/state"; do
    [[ -d "$d" ]] && GEN_BWRAP_ARGS+=(--tmpfs "$d")
done
GEN_BWRAP_ARGS+=(
    "${STATE_BINDS[@]}"
    --tmpfs "$STATE/.build/workers"
    --tmpfs "$STATE/inputs" "${INPUT_BINDS[@]}"
)
if [[ "$MODE" == "sweep" ]]; then
    GEN_BWRAP_ARGS+=(--tmpfs "$STATE/data")
    if (( ! DEPLOYMENT_VALIDATION )); then GEN_BWRAP_ARGS+=(--tmpfs "$STATE/registry"); fi
    GEN_BWRAP_ARGS+=("${PHASE_BINDS[@]}")
    if (( DEPLOYMENT_VALIDATION )); then
        # Preserve the real registry directory inode for the cross-phase admission lock.
        phase_ledger="$STATE/registry/phase1_lucid_mnq.jsonl"
        GEN_BWRAP_ARGS+=(--bind "$phase_ledger" "$phase_ledger" --bind "$STATE/deployment" "$STATE/deployment")
    fi
    if (( PRIVATE_EXAM == 1 )); then
        mkdir -p "$STATE/registry/private_exam"
        GEN_BWRAP_ARGS+=(--bind "$STATE/registry/private_exam" "$STATE/registry/private_exam")
    fi
    if [[ "$STATE" != "$DEFAULT_STATE" && -d "$DEFAULT_STATE/data" ]]; then
        GEN_BWRAP_ARGS+=(--tmpfs "$DEFAULT_STATE/data")
    fi
elif [[ ( "$MODE" == "quick" || "$MODE" == "build" ) && "$PHASE" != phase3 ]]; then
    [[ -d "$STATE/data/phase3" ]] && GEN_BWRAP_ARGS+=(--tmpfs "$STATE/data/phase3")
    [[ -d "$STATE/registry" ]] && GEN_BWRAP_ARGS+=(--ro-bind "$STATE/registry" "$STATE/registry")
    if [[ "$STATE" != "$DEFAULT_STATE" && -d "$DEFAULT_STATE/data/phase3" ]]; then
        GEN_BWRAP_ARGS+=(--tmpfs "$DEFAULT_STATE/data/phase3")
    fi
fi
# Also unconditionally prepare and mask worker auth roots in default/workspace roots so launch order
# across distinct HARNESS_STATE values (e.g. ci_local.sh temporary state vs default/workspace workers) never leaks credentials.
for wroot in "$DEFAULT_STATE" "$WS"; do
    wdir="$wroot/.build/workers"
    if [[ "$wdir" != "$STATE/.build/workers" && -d "$wroot" ]]; then
        if [[ ! -d "$wdir" && -w "$wroot" ]]; then
            mkdir -p "$wdir" && chmod 700 "$wdir"
        fi
        [[ -d "$wdir" ]] && GEN_BWRAP_ARGS+=(--tmpfs "$wdir")
    fi
done
GEN_BWRAP_ARGS+=(
    "${QUARANTINE_MASKS[@]}" "${RESOURCE_MASKS[@]}"
    --chdir "$WS"
    --unshare-net
    --unshare-pid
    --die-with-parent
    --
)

GEN_ENV=(env -u HARNESS_PRIVATE_EXAM -u HARNESS_PASS1_ONLY -u HARNESS_DEV_TRAIN)
if (( DEPLOYMENT_VALIDATION )); then
    GEN_ENV=(env -i HOME="$REAL_HOME" PATH=/usr/local/bin:/usr/bin:/bin PYTHONSAFEPATH=1
        HARNESS_DEPLOYMENT_VALIDATION=1 HARNESS_DEPLOYMENT_OWNER_PID="$$"
        HARNESS_REVISION="$HARNESS_REVISION" GIT_OPTIONAL_LOCKS=0)
fi
GEN_ENV+=(
    HARNESS_STATE="$STATE"
    HARNESS_PHASE="$PHASE"
    HARNESS_CODE_VERSION="$CODE_VERSION"
    PYTHONDONTWRITEBYTECODE=1
    NUMBA_NUM_THREADS="$NUMBA_THREADS"
    OMP_NUM_THREADS=1
    OPENBLAS_NUM_THREADS=1
    DOTNET_ROOT="$REAL_HOME/.dotnet-sdk"
    DOTNET_CLI_HOME="$DOTNET_HOME_BIND"
    DOTNET_PROCESSOR_COUNT=3
    DOTNET_EnableDiagnostics=0
    COMPlus_EnableDiagnostics=0
    DOTNET_CLI_TELEMETRY_OPTOUT=1
    DOTNET_NOLOGO=1
    NUMBA_CACHE_DIR="$NUMBA_BIND"
    TMPDIR="$TMP_BIND"
)

(( PRIVATE_EXAM )) && GEN_ENV+=(HARNESS_PRIVATE_EXAM=1)
if [[ "$MODE" == "sweep" ]]; then
    finalizer=""
    if (( DEPLOYMENT_VALIDATION )); then
        finalize_deployment() {
            (( $1 != 0 )) || return 0
            PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B -c \
                'import sys; from harness.studies import reconcile_deployment; reconcile_deployment(int(sys.argv[1]))' \
                "$$" </dev/null
        }
        finalizer=finalize_deployment
    fi
    _run_supervised_sweep "$finalizer" bwrap "${GEN_BWRAP_ARGS[@]}" "${GEN_ENV[@]}" "$@"
    exit $?
fi

exec systemd-run --user --scope --quiet \
    -p CPUQuota=400% \
    -p CPUWeight=10 \
    -p "RuntimeMaxSec=${LIMIT}" \
    -p MemoryHigh=6G \
    -p MemoryMax=8G \
    -p MemorySwapMax=0 \
    nice -n 19 ionice -c 3 \
    bwrap "${GEN_BWRAP_ARGS[@]}" "${GEN_ENV[@]}" "$@"
