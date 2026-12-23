#!/usr/bin/env bash
# Kernel-enforced isolation, quarantine masking, and resource cap wrapper.
# Works from any research-harness checkout; keeps build/cache/data in HARNESS_STATE so the git repo stays clean.
# Usage: scripts/sandbox.sh --mode=<quick|build|sweep> [--allow-high-load] [--] <command...>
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
if [[ "${1:-}" == --mode=* ]]; then
    MODE="${1#--mode=}"
    shift
else
    echo "ERROR: first argument must be --mode=<quick|build|sweep>" >&2
    exit 2
fi
if [[ "${1:-}" == "--allow-high-load" ]]; then
    ALLOW_HIGH_LOAD=1
    shift
fi
if [[ "${1:-}" == "--" ]]; then shift; fi
if [[ $# -eq 0 ]]; then
    echo "ERROR: missing command" >&2
    exit 2
fi

mkdir -p "$STATE/.build/tmp" "$STATE/.build/dotnet" "$STATE/.cache/numba"

# Disk cap check (< 18 GiB headroom under 20 GiB limit)
STATE_KB=$(du -sk "$STATE" | awk '{print $1}')
if (( STATE_KB > 18 * 1024 * 1024 )); then
    echo "BLOCKED_DISK_CAP: state size $((STATE_KB / 1024)) MiB exceeds 18 GiB limit" >&2
    exit 42
fi

case "$MODE" in
    quick)
        LIMIT=10
        ;;
    build)
        LIMIT=120
        ;;
    sweep)
        # Enforce US trading/deploy hours (08:25-17:05 CT Mon-Fri) and 1-min load <= 16.0 (unless --allow-high-load)
        LIMIT=$(ALLOW_HIGH_LOAD="$ALLOW_HIGH_LOAD" python3 - << 'PY'
import datetime as dt, os, sys
from zoneinfo import ZoneInfo

tz = ZoneInfo("America/Chicago")
now = dt.datetime.now(tz)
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
        echo "ERROR: unknown mode '$MODE' (expected quick|build|sweep)" >&2
        exit 2
        ;;
esac

# Build kernel-enforced quarantine mask arguments (--ro-bind /dev/null <file>)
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
    # During sweeps, also mask non-MNQ full-range parquets and raw NinjaTrader CSV exports (through 2026-12-08)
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
        PYTHONDONTWRITEBYTECODE=1 \
        NUMBA_NUM_THREADS=4 \
        OMP_NUM_THREADS=1 \
        OPENBLAS_NUM_THREADS=1 \
        DOTNET_ROOT="$HOME/.dotnet-sdk" \
        DOTNET_CLI_HOME="$STATE/.build/dotnet" \
        DOTNET_PROCESSOR_COUNT=3 \
        DOTNET_EnableDiagnostics=0 \
        COMPlus_EnableDiagnostics=0 \
        DOTNET_CLI_TELEMETRY_OPTOUT=1 \
        DOTNET_NOLOGO=1 \
        NUMBA_CACHE_DIR="$STATE/.cache/numba" \
        TMPDIR="$STATE/.build/tmp" \
        "$@"
