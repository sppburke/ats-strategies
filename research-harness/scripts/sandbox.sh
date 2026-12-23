#!/usr/bin/env bash
# Kernel-enforced isolation, quarantine masking, admission queue, and resource cap wrapper.
# Works from any research-harness checkout; keeps build/cache/data in HARNESS_STATE so the git repo stays clean.
# Usage:
#   scripts/sandbox.sh --mode=<quick|build|sweep|agent> [--allow-high-load] \
#       [--worker-pack <pack>] [--agent-config-dir <dir>] [--code-version <sha>] [--] <command...>
set -euo pipefail

WS=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
if [[ -n "${HARNESS_STATE:-}" ]]; then
    STATE="$HARNESS_STATE"
elif [[ ! -d "$WS/data" && -d "/mnt/data/ats-strategies-backtests/2026-12-22-research-harness" ]]; then
    STATE="/mnt/data/ats-strategies-backtests/2026-12-22-research-harness"
else
    STATE="$WS"
fi

MODE=""
ALLOW_HIGH_LOAD=0
WORKER_PACK=""
AGENT_CONFIG_DIR=""
CODE_VERSION="${HARNESS_CODE_VERSION:-}"

while [[ $# -gt 0 ]]; do
    case "$1" in
        --mode=*)
            MODE="${1#--mode=}"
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
        --agent-config-dir)
            [[ $# -ge 2 ]] || { echo "ERROR: --agent-config-dir requires a directory" >&2; exit 2; }
            AGENT_CONFIG_DIR="$2"
            shift 2
            ;;
        --agent-config-dir=*)
            AGENT_CONFIG_DIR="${1#--agent-config-dir=}"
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
        --)
            shift
            break
            ;;
        *)
            break
            ;;
    esac
done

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
if [[ -n "$WORKER_PACK" && ! "$WORKER_PACK" =~ ^[a-z0-9][a-z0-9_-]{0,63}$ ]]; then
    echo "ERROR: invalid --worker-pack name '$WORKER_PACK'" >&2
    exit 2
fi

if [[ -n "$WORKER_PACK" ]]; then
    PACK_DIR="$WS/packs/$WORKER_PACK"
    mkdir -p "$PACK_DIR" "$PACK_DIR/ledger" "$PACK_DIR/reports"
    WORKER_BUILD="$STATE/.build/workers/$WORKER_PACK"
    mkdir -p "$WORKER_BUILD/tmp" "$WORKER_BUILD/dotnet" "$WORKER_BUILD/numba" "$STATE/.locks"
    TMP_BIND="$WORKER_BUILD/tmp"
    DOTNET_HOME_BIND="$WORKER_BUILD/dotnet"
    NUMBA_BIND="$WORKER_BUILD/numba"
else
    mkdir -p "$STATE/.build/tmp" "$STATE/.build/dotnet" "$STATE/.cache/numba" "$STATE/.locks"
    TMP_BIND="$STATE/.build/tmp"
    DOTNET_HOME_BIND="$STATE/.build/dotnet"
    NUMBA_BIND="$STATE/.cache/numba"
fi

# R3: Host-side flock sweep admission queue BEFORE time/load/disk checks (lock fd stays open across exec).
if [[ "$MODE" == "sweep" ]]; then
    SWEEP_SLOTS="${HARNESS_SWEEP_SLOTS:-1}"
    if [[ ! "$SWEEP_SLOTS" =~ ^[12]$ ]]; then
        echo "ERROR: HARNESS_SWEEP_SLOTS must be 1 or 2 (got '$SWEEP_SLOTS')" >&2
        exit 2
    fi
    LOCK_DIR="${HARNESS_LOCK_DIR:-$STATE/.locks}"
    mkdir -p "$LOCK_DIR"
    if (( SWEEP_SLOTS == 1 )); then
        exec 9>"$LOCK_DIR/sweep_slot_0.lock"
        flock 9
    else
        ACQUIRED=0
        while (( ACQUIRED == 0 )); do
            for s in 0 1; do
                exec 9>"$LOCK_DIR/sweep_slot_${s}.lock"
                if flock -n 9; then
                    ACQUIRED=1
                    break
                fi
                exec 9>&-
            done
            if (( ACQUIRED == 0 )); then
                sleep 1
            fi
        done
    fi
fi

# Disk cap check (< 18 GiB headroom under 20 GiB limit) — checked AFTER admission.
STATE_KB=$(du -sk "$STATE" | awk '{print $1}')
if (( STATE_KB > 18 * 1024 * 1024 )); then
    echo "BLOCKED_DISK_CAP: state size $((STATE_KB / 1024)) MiB exceeds 18 GiB limit" >&2
    exit 42
fi

# Revalidate clean committed code_version AFTER acquiring sweep lock so queue-wait edits cannot slip through.
if [[ "$MODE" == "sweep" && -n "$CODE_VERSION" ]] && git -C "$WS" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    LIVE_VER=$(PYTHONPATH="$WS/src" python3 -B -c 'from harness import studies; print(studies.code_version())')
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
        LIMIT=120
        ;;
    agent)
        LIMIT=1800
        ;;
    sweep)
        # Enforce US trading/deploy hours (08:25-17:05 CT Mon-Fri) and 1-min load <= 16.0 (unless --allow-high-load)
        LIMIT=$(ALLOW_HIGH_LOAD="$ALLOW_HIGH_LOAD" HARNESS_NOW_CT="${HARNESS_NOW_CT:-}" python3 - << 'PY'
import datetime as dt, os, sys
from zoneinfo import ZoneInfo

tz = ZoneInfo("America/Chicago")
override = os.environ.get("HARNESS_NOW_CT", "").strip()
now = dt.datetime.fromisoformat(override).astimezone(tz) if override else dt.datetime.now(tz)
hhmm = now.hour * 100 + now.minute
if now.weekday() < 5 and 825 <= hhmm <= 1705:
    print(f"BLOCKED_TRADING_HOURS: {now.strftime('%F %T %Z')} inside 08:25-17:05 CT Mon-Fri", file=sys.stderr)
    sys.exit(43)
load1 = os.getloadavg()[0]
if load1 > 16.0 and os.environ.get("ALLOW_HIGH_LOAD") != "1":
    print(f"BLOCKED_HOST_LOAD: 1-min load={load1:.2f} > 16.0", file=sys.stderr)
    sys.exit(44)
target = now.replace(hour=8, minute=25, second=0, microsecond=0)
if now >= target:
    target += dt.timedelta(days=1)
while target.weekday() >= 5:
    target += dt.timedelta(days=1)
secs = int((target - now).total_seconds()) - 30
if secs < 60:
    print(f"BLOCKED_TRADING_HOURS: only {secs}s remain before 08:25 CT", file=sys.stderr)
    sys.exit(43)
print(min(secs, 43200))
PY
        ) || exit $?
        ;;
    *)
        echo "ERROR: unknown mode '$MODE' (expected quick|build|sweep|agent)" >&2
        exit 2
        ;;
esac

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

if [[ -n "$WORKER_PACK" ]]; then
    # Positive allowlist confinement over /mnt/data and sensitive home paths.
    BWRAP_ARGS=(
        --ro-bind / /
        --dev /dev
        --proc /proc
        --tmpfs /tmp
        --tmpfs /run
        --tmpfs /mnt/data
        --tmpfs "$HOME/.ssh"
        --tmpfs "$HOME/.config"
        --tmpfs "$HOME/.local/state"
        --tmpfs "$HOME/.gemini"
        --tmpfs "$HOME/.claude-da"
        --tmpfs "$HOME/.claude-da2"
        --tmpfs "$HOME/.claude-da3"
        --tmpfs "$HOME/.claude-da4"
    )
    # Create parent dirs inside tmpfs /mnt/data and selectively RO-bind harness code & configs.
    BWRAP_ARGS+=(--dir "$WS" --dir "$WS/packs")
    for sub in src configs scripts PLAYBOOK.md README.md; do
        if [[ -e "$WS/$sub" ]]; then
            BWRAP_ARGS+=(--ro-bind "$WS/$sub" "$WS/$sub")
        fi
    done
    if [[ -d "$WS/packs/example_orb" ]]; then
        BWRAP_ARGS+=(--ro-bind "$WS/packs/example_orb" "$WS/packs/example_orb")
    fi

    # Hide post-cutoff derived datasets under ~/git/reverse-engineered-trading if present.
    if [[ -d "$HOME/git/reverse-engineered-trading" ]]; then
        BWRAP_ARGS+=(--tmpfs "$HOME/git/reverse-engineered-trading")
    fi

    # Read-only academic papers DB (queried via query_papers_ro.py using immutable=1).
    ACAD_DB="${ACADEMIC_PAPERS_DB:-$HOME/git/academic-papers/rag/academic.db}"
    if [[ -f "$ACAD_DB" ]]; then
        BWRAP_ARGS+=(--ro-bind "$ACAD_DB" "$ACAD_DB")
    fi

    # State allowlist: execution_physics.json (RO), registry JSONL (RO), and worker's own build/cache (RW).
    BWRAP_ARGS+=(--dir "$STATE" --dir "$STATE/inputs" --dir "$STATE/registry" --dir "$STATE/.build" --dir "$STATE/.build/workers")
    if [[ -f "$STATE/inputs/execution_physics.json" ]]; then
        BWRAP_ARGS+=(--ro-bind "$STATE/inputs/execution_physics.json" "$STATE/inputs/execution_physics.json")
    fi
    if [[ -f "$STATE/registry/phase1_lucid_mnq.jsonl" ]]; then
        BWRAP_ARGS+=(--ro-bind "$STATE/registry/phase1_lucid_mnq.jsonl" "$STATE/registry/phase1_lucid_mnq.jsonl")
    fi
    BWRAP_ARGS+=(--bind "$WORKER_BUILD" "$WORKER_BUILD")

    if [[ "$MODE" == "agent" ]]; then
        # Stage 1 (agent): ZERO real-bar parquets mounted; pack directory is RW; isolated auth config dir RW.
        BWRAP_ARGS+=(--bind "$PACK_DIR" "$PACK_DIR")
        if [[ -n "$AGENT_CONFIG_DIR" ]]; then
            mkdir -p "$AGENT_CONFIG_DIR"
            BWRAP_ARGS+=(--bind "$AGENT_CONFIG_DIR" "$AGENT_CONFIG_DIR")
        fi
        NET_FLAGS=(--unshare-pid --die-with-parent)
    else
        # Stage 2 (quick/build/sweep): network isolated; approved dev slices ONLY (RO); strategy RO during sweep!
        BWRAP_ARGS+=(--dir "$STATE/data")
        for df in \
            mnq_unadj_dev_2019_20260731.parquet \
            mnq_nt_backadj_dev_2019_20260731.parquet \
            mnq_tbbo_windows_202601_05.parquet \
            mnq_tbbo_boundaries_202601_05.parquet \
            MANIFEST.sha256
        do
            if [[ -f "$STATE/data/$df" ]]; then
                BWRAP_ARGS+=(--ro-bind "$STATE/data/$df" "$STATE/data/$df")
            fi
        done
        if [[ "$MODE" == "sweep" ]]; then
            BWRAP_ARGS+=(
                --ro-bind "$PACK_DIR" "$PACK_DIR"
                --bind "$PACK_DIR/ledger" "$PACK_DIR/ledger"
                --bind "$PACK_DIR/reports" "$PACK_DIR/reports"
            )
        else
            BWRAP_ARGS+=(--bind "$PACK_DIR" "$PACK_DIR")
        fi
        NET_FLAGS=(--unshare-net --unshare-pid --die-with-parent)
    fi

    # Honor explicit caller-supplied quarantine masks too.
    if [[ -n "${HARNESS_QUARANTINE_FILES:-}" ]]; then
        IFS=':' read -ra EXTRA_Q <<< "$HARNESS_QUARANTINE_FILES"
        for f in "${EXTRA_Q[@]}"; do
            _add_mask "$f"
        done
    fi

    CLEAN_ENV=(
        env -i
        PATH="${PATH:-/usr/local/bin:/usr/bin:/bin}"
        HOME="$HOME"
        USER="${USER:-$(id -un)}"
        LANG="${LANG:-C.UTF-8}"
        LC_ALL="${LC_ALL:-C.UTF-8}"
        TZ="${TZ:-America/Chicago}"
        HARNESS_STATE="$STATE"
        HARNESS_WORKER_PACK="$WORKER_PACK"
        HARNESS_CODE_VERSION="$CODE_VERSION"
        HARNESS_STUDY_S="${HARNESS_STUDY_S:-}"
        HARNESS_RESERVATION_ID="${HARNESS_RESERVATION_ID:-}"
        ACADEMIC_PAPERS_DB="$ACAD_DB"
        PYTHONPATH="${PYTHONPATH:-$WS/src:$WS}"
        PYTHONDONTWRITEBYTECODE=1
        NUMBA_NUM_THREADS="${NUMBA_NUM_THREADS:-4}"
        OMP_NUM_THREADS=1
        OPENBLAS_NUM_THREADS=1
        DOTNET_ROOT="$HOME/.dotnet-sdk"
        DOTNET_CLI_HOME="$DOTNET_HOME_BIND"
        DOTNET_PROCESSOR_COUNT=3
        DOTNET_EnableDiagnostics=0
        COMPlus_EnableDiagnostics=0
        DOTNET_CLI_TELEMETRY_OPTOUT=1
        DOTNET_NOLOGO=1
        NUMBA_CACHE_DIR="$NUMBA_BIND"
        TMPDIR="$TMP_BIND"
    )
    if [[ "$MODE" == "agent" ]]; then
        CLEAN_ENV+=(CLAUDE_CODE_DISABLE_AUTO_MEMORY=1)
        if [[ -n "$AGENT_CONFIG_DIR" ]]; then
            CLEAN_ENV+=(
                CLAUDE_CONFIG_DIR="$AGENT_CONFIG_DIR"
                CLAUDE_DA4_HOME="$AGENT_CONFIG_DIR"
                CLAUDE_DA3_HOME="$AGENT_CONFIG_DIR"
                CLAUDE_DA_HOME="$AGENT_CONFIG_DIR"
                CODEX_HOME="$AGENT_CONFIG_DIR"
            )
        fi
    fi

    if [[ "$MODE" == "agent" ]]; then
        exec systemd-run --user --scope --quiet \
            -p CPUQuota=400% \
            -p CPUWeight=10 \
            -p "RuntimeMaxSec=${LIMIT}" \
            -p MemoryHigh=6G \
            -p MemoryMax=8G \
            -p MemorySwapMax=0 \
            nice -n 16 ionice -c 3 \
            bwrap "${BWRAP_ARGS[@]}" "${QUARANTINE_MASKS[@]}" \
                --chdir "$PACK_DIR" \
                "${NET_FLAGS[@]}" \
                -- \
            "${CLEAN_ENV[@]}" "$@"
    else
        exec systemd-run --user --scope --quiet \
            -p CPUQuota=400% \
            -p CPUWeight=10 \
            -p "RuntimeMaxSec=${LIMIT}" \
            -p MemoryHigh=6G \
            -p MemoryMax=8G \
            -p MemorySwapMax=0 \
            nice -n 19 ionice -c 3 \
            bwrap "${BWRAP_ARGS[@]}" "${QUARANTINE_MASKS[@]}" \
                --chdir "$WS" \
                "${NET_FLAGS[@]}" \
                -- \
            "${CLEAN_ENV[@]}" "$@"
    fi
fi

# Default (non-worker-pack) mode: backward-compatible kernel quarantine + resource caps.
BACKTESTS_ROOTS=("/mnt/data/ats-strategies-backtests")
if [[ -n "${HARNESS_BACKTESTS_DIR:-}" && "$HARNESS_BACKTESTS_DIR" != "/mnt/data/ats-strategies-backtests" ]]; then
    BACKTESTS_ROOTS+=("$HARNESS_BACKTESTS_DIR")
fi
shopt -s nullglob
for f in \
    /mnt/data/cme-futures-1s/*/*2026-08-01* \
    "$HOME/git/reverse-engineered-trading/data/market-data/derived/mnq_session_volume_2010_20261028.parquet" \
    "$HOME/git/reverse-engineered-trading/data/market-data/derived/nq_session_volume_2010_20261028.parquet"
do
    _add_mask "$f"
done
for root in "${BACKTESTS_ROOTS[@]}"; do
    _add_mask "$root/2026-12-03-regime-research/data/bars2/NQ_m1.parquet"
    if [[ "$MODE" == "sweep" ]]; then
        for f in "$root"/2026-12-08-per-future/data/bars/*_m1.parquet "$root"/2026-12-08-per-future/data/bars/*_Minute1_*.csv; do
            if [[ -f "$f" && "$(basename "$f")" != "MNQ_m1.parquet" ]]; then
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
shopt -u nullglob

STATE_BINDS=(--bind "$WS" "$WS")
if [[ "$STATE" != "$WS" ]]; then
    STATE_BINDS+=(--bind "$STATE" "$STATE")
fi

exec systemd-run --user --scope --quiet \
    -p CPUQuota=400% \
    -p CPUWeight=10 \
    -p "RuntimeMaxSec=${LIMIT}" \
    -p MemoryHigh=6G \
    -p MemoryMax=8G \
    -p MemorySwapMax=0 \
    nice -n 19 ionice -c 3 \
    bwrap \
        --ro-bind / / \
        --dev /dev \
        --proc /proc \
        --tmpfs /tmp \
        --tmpfs /run \
        --tmpfs "$HOME/.ssh" \
        --tmpfs "$HOME/.config" \
        --tmpfs "$HOME/.local/state" \
        "${STATE_BINDS[@]}" \
        "${QUARANTINE_MASKS[@]}" \
        --chdir "$WS" \
        --unshare-net \
        --unshare-pid \
        --die-with-parent \
        -- \
    env \
        HARNESS_STATE="$STATE" \
        HARNESS_CODE_VERSION="$CODE_VERSION" \
        PYTHONDONTWRITEBYTECODE=1 \
        NUMBA_NUM_THREADS=4 \
        OMP_NUM_THREADS=1 \
        OPENBLAS_NUM_THREADS=1 \
        DOTNET_ROOT="$HOME/.dotnet-sdk" \
        DOTNET_CLI_HOME="$DOTNET_HOME_BIND" \
        DOTNET_PROCESSOR_COUNT=3 \
        DOTNET_EnableDiagnostics=0 \
        COMPlus_EnableDiagnostics=0 \
        DOTNET_CLI_TELEMETRY_OPTOUT=1 \
        DOTNET_NOLOGO=1 \
        NUMBA_CACHE_DIR="$NUMBA_BIND" \
        TMPDIR="$TMP_BIND" \
        "$@"
