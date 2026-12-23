#!/usr/bin/env bash
# Kernel-enforced isolation, quarantine masking, and resource cap wrapper.
# Usage: scripts/sandbox.sh --mode=<quick|build|sweep> [--allow-high-load] [--] <command...>
set -euo pipefail

WS="/mnt/data/ats-strategies-backtests/2026-12-22-research-harness"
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

mkdir -p "$WS/.build/tmp" "$WS/.build/dotnet" "$WS/.cache/numba" "$WS/data" "$WS/inputs"

# Disk cap check (< 18 GiB headroom under 20 GiB limit)
WS_KB=$(du -sk "$WS" | awk '{print $1}')
if (( WS_KB > 18 * 1024 * 1024 )); then
    echo "BLOCKED_DISK_CAP: workspace size $((WS_KB / 1024)) MiB exceeds 18 GiB limit" >&2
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
# Compute exact seconds until next weekday 08:25 CT (hard RuntimeMaxSec ceiling)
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
shopt -s nullglob
for f in \
    /mnt/data/cme-futures-1s/*/*2026-08-01* \
    "$HOME/git/reverse-engineered-trading/data/market-data/derived/mnq_session_volume_2010_20261028.parquet" \
    "$HOME/git/reverse-engineered-trading/data/market-data/derived/nq_session_volume_2010_20261028.parquet" \
    /mnt/data/ats-strategies-backtests/2026-12-03-regime-research/data/bars2/NQ_m1.parquet
do
    if [[ -f "$f" ]]; then
        QUARANTINE_MASKS+=(--ro-bind /dev/null "$f")
    fi
done
shopt -u nullglob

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
        "${QUARANTINE_MASKS[@]}" \
        --bind "$WS" "$WS" \
        --unshare-net \
        --unshare-pid \
        --die-with-parent \
        -- \
    env \
        PYTHONDONTWRITEBYTECODE=1 \
        NUMBA_NUM_THREADS=4 \
        OMP_NUM_THREADS=1 \
        OPENBLAS_NUM_THREADS=1 \
        DOTNET_ROOT="$HOME/.dotnet-sdk" \
        DOTNET_CLI_HOME="$WS/.build/dotnet" \
        DOTNET_PROCESSOR_COUNT=3 \
        DOTNET_EnableDiagnostics=0 \
        COMPlus_EnableDiagnostics=0 \
        DOTNET_CLI_TELEMETRY_OPTOUT=1 \
        DOTNET_NOLOGO=1 \
        NUMBA_CACHE_DIR="$WS/.cache/numba" \
        TMPDIR="$WS/.build/tmp" \
        "$@"
