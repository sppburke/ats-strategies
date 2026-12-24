#!/usr/bin/env bash
# Continuous Telemetry & Forensic Execution-Speed Sub-Agent (Astra 6.3 Ultra via multicodex)
# Strictly read-only on repos; writes timestamped forensic reports under ~/.local/state/ats_telemetry/forensic/.
# No desktop notifications; zero PII/secrets printed.
set -euo pipefail
umask 077

STATE_DIR="${ATS_TELEMETRY_DIR:-$HOME/.local/state/ats_telemetry}"
FORENSIC_DIR="$STATE_DIR/forensic"
LOCK_FILE="$FORENSIC_DIR/.forensic.lock"
REPO_DIR="/mnt/data/ats-strategies-backtests"
mkdir -p "$FORENSIC_DIR"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "forensic_speed_agent: already running, skipping cycle"
    exit 0
fi

# SPD-077: Block weekday trading hours [08:20, 17:05) CT and bound weekday pre-08:20 starts to finish before 08:25 CT.
GATE_OUT=$(DEFAULT_TIMEOUT=1500 python3 - <<'PY'
import datetime as dt, os, sys
from zoneinfo import ZoneInfo

tz = ZoneInfo("America/Chicago")
check_only = os.environ.get("ATS_FORENSIC_CHECK_ONLY") == "1"
allow_override = os.environ.get("ATS_FORENSIC_ALLOW_TRADING_HOURS") == "1"
raw_override = os.environ.get("ATS_FORENSIC_NOW_CT", "").strip()
if check_only and raw_override:
    try:
        parsed = dt.datetime.fromisoformat(raw_override.replace("Z", "+00:00"))
    except ValueError:
        print("INVALID_CLOCK", file=sys.stderr)
        sys.exit(2)
    if parsed.tzinfo is None:
        print("INVALID_CLOCK_NAIVE", file=sys.stderr)
        sys.exit(2)
    now = parsed.astimezone(tz)
else:
    now = dt.datetime.now(tz)

default_timeout = int(os.environ.get("DEFAULT_TIMEOUT", "1500"))
hhmm = now.hour * 100 + now.minute
if not allow_override and now.weekday() < 5:
    if 820 <= hhmm < 1705:
        print(f"BLOCKED_TRADING_HOURS {now.strftime('%Y-%m-%dT%H:%M:%S%z')}")
        sys.exit(0)
    if hhmm < 820:
        cutoff = now.replace(hour=8, minute=25, second=0, microsecond=0)
        rem = int((cutoff - now).total_seconds()) - 15
        if rem < 60:
            print(f"BLOCKED_TRADING_HOURS {now.strftime('%Y-%m-%dT%H:%M:%S%z')}")
            sys.exit(0)
        print(f"ALLOW {min(default_timeout, rem)}")
        sys.exit(0)
print(f"ALLOW {default_timeout}")
PY
) || exit $?

if [[ "$GATE_OUT" == BLOCKED_TRADING_HOURS* ]]; then
    echo "forensic_speed_agent: $GATE_OUT, skipping cycle"
    exit 0
fi
MAX_RUN_SEC="${GATE_OUT#ALLOW }"
if [[ "${ATS_FORENSIC_CHECK_ONLY:-0}" == "1" ]]; then
    echo "forensic_speed_agent: ALLOW budget=${MAX_RUN_SEC}s"
    exit 0
fi
DEADLINE_EPOCH=$(( $(date +%s) + MAX_RUN_SEC ))
remaining_sec() {
    local rem=$(( DEADLINE_EPOCH - $(date +%s) ))
    echo $(( rem > 0 ? rem : 0 ))
}

STAMP=$(TZ=America/Chicago date +%Y%m%d_%H%M)
ISO_CT=$(TZ=America/Chicago date -Iseconds)
PROMPT_FILE="$FORENSIC_DIR/.prompt_${STAMP}_$$.md"
RUN_SCRATCH=$(mktemp -d "/tmp/ats_forensic_speed_${STAMP}.XXXXXX")
STAGE_DIR=$(mktemp -d "$FORENSIC_DIR/.stage_${STAMP}.XXXXXX")
LATEST_LINK="$FORENSIC_DIR/LATEST.md"
LATEST_JSON="$FORENSIC_DIR/latest_recommendations.json"
HISTORY_LOG="$FORENSIC_DIR/history.log"

cleanup() {
    rm -f "$PROMPT_FILE"
    rm -rf "$RUN_SCRATCH" "$STAGE_DIR"
}
trap cleanup EXIT

alloc_report_path() {
    local base="$FORENSIC_DIR/SPEED_${STAMP}"
    local cand="${base}.md"
    if ( set -o noclobber; : > "$cand" ) 2>/dev/null; then
        printf '%s\n' "$cand"
        return 0
    fi
    local seq=1
    while (( seq <= 100 )); do
        cand="${base}_$$_${seq}.md"
        if ( set -o noclobber; : > "$cand" ) 2>/dev/null; then
            printf '%s\n' "$cand"
            return 0
        fi
        seq=$((seq + 1))
    done
    return 1
}

# Refresh live masked snapshots fail-open first so each forensic cycle inspects current evidence
SYNC_BUDGET=$(remaining_sec)
if (( SYNC_BUDGET < 30 )); then
    echo "forensic_speed_agent: deadline reached before pull, skipping cycle"
    exit 0
fi
timeout -k 5 "$SYNC_BUDGET" env ATS_TELEMETRY_DIR="$STATE_DIR" bash "$HOME/.local/lib/ats_telemetry/log_pull.sh" >/dev/null 2>&1 || true

SCAN_BUDGET=$(remaining_sec)
if (( SCAN_BUDGET < 30 )); then
    echo "forensic_speed_agent: deadline reached after pull, skipping cycle"
    exit 0
fi

# Gather fresh local structured telemetry evidence via shared report helper
SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
REPORT_PY="$SCRIPT_DIR/report.py"
if [[ ! -f "$REPORT_PY" ]]; then
    REPORT_PY="$HOME/.local/lib/ats_telemetry/report.py"
fi
SNAP_SUMMARY=$(timeout -k 5 "$SCAN_BUDGET" python3 -B "$REPORT_PY" --forensic-context --state-dir "$STATE_DIR" --mode speed)

# Always rotate deep research focus across cycles so continuous hourly runs never repeat stale analysis
CYCLE_COUNT=$(wc -l < "$HISTORY_LOG" 2>/dev/null || echo 0)
FOCUS_IDX=$(( CYCLE_COUNT % 5 ))
case "$FOCUS_IDX" in
    0) CYCLE_FOCUS="Live Fill Millisecond Waterfalls & 1-for-1 Drift Audit Regression Check (verify every recent fill's dispatch timing ms and slippage vs backtest model)" ;;
    1) CYCLE_FOCUS="Sub-Second Signal Trigger & Order-Type Microstructure on /mnt/data/cme-futures-1s (OnEachTick vs OnBarClose, pre-close early-fire, marketable limit/chase vs market EV)" ;;
    2) CYCLE_FOCUS="Windows Server 2022 + NIC + .NET CLR / GC / JIT / NT8 Config Internals (timer resolution, GCSettings.LatencyMode, Server GC, ThreadPool, WPF Print overhead, TCP/VirtIO tuning)" ;;
    3) CYCLE_FOCUS="NinjaTrader Managed vs Unmanaged Order Path & State Persistence (SubmitOrderUnmanaged, bracket attach speed, SaveState NTFS fsync latency, multi-account VPS contention)" ;;
    4) CYCLE_FOCUS="Prop-Firm Execution Pipe & Feed Latency Optimization (Tradovate GCP vs Rithmic Aurora IL vs ProjectX/CQG across LucidPro, BoxcarPrime, MFFU, FundedNext; direct API compliance)" ;;
esac

cat > "$PROMPT_FILE" <<EOF
# Continuous Telemetry & Forensic Execution-Speed Sub-Agent — Cycle #$((CYCLE_COUNT + 1)) ($STAMP, $ISO_CT)

You are the always-on **Telemetry & Forensic Execution-Speed Sub-Agent** (Astra 6.3 Ultra) for the owner's systematic MNQ prop-firm trading fleet (\`FastEval50K\` / \`FastFunded50K\` / \`MFFU\` on Chicago ChartVPS \`chi1\` running NinjaTrader 8.1.9.3 + Tradovate).

**This Cycle's Primary Deep-Dive Lens:** $CYCLE_FOCUS
*(Always ALSO check for any NEW live fills, latency regressions, or drift anomalies first before diving into the primary lens.)*

Your mission: Continuously dissect every live fill, millisecond execution waterfall, 1-for-1 backtest drift audit, OS/NIC/CLR/NT8 telemetry signal, and 1-second CME MNQ market microstructure dataset (\`/mnt/data/cme-futures-1s/\`) to find **new, concrete, empirically verified ways to make our execution engine as fast and low-slippage as physically possible**.

## Hard Constraints
- **STRICTLY READ-ONLY:** Never modify repository files. Write your complete report to stdout only.
- **ZERO LEAKS:** Never print any IP address, account ID, login, password, username, or private MVID.
- **NO CHURN / NO REPEATS:** Check the Previous Forensic Backlog below. Do NOT repeat already-implemented or already-rejected items unless NEW live telemetry evidence changes the numbers! Focus on:
  1. **New live fill latency & drift regressions or anomalies** since the last cycle,
  2. **Empirical verification** of whether recent deployments (e.g. \`High\` priority, NIC RSC off, \`v48\` hot-path trim) achieved their predicted millisecond savings on live fills,
  3. **Next highest-EV unimplemented speedups** (CLR GC tuning, \`OnEachTick\` / sub-second trigger, unmanaged orders, order-type microstructure, Rithmic/broker pipe, OS/network kernel tuning, multi-account contention).

## Fresh Masked Live Evidence (as of $ISO_CT)
$SNAP_SUMMARY

## Required Output Structure
1. **Cycle Delta Summary:** What new live fills, latency measurements, or drift data arrived since last cycle? Did prior optimizations hit their ms targets?
2. **Anomalies & Bottlenecks Found:** Exact millisecond or tick deltas with file/line or data citations.
3. **Ranked Actionable Recommendations:** Table + machine-readable fenced \`\`\`json block at the very end containing a JSON array of objects with keys:
   \`id\`, \`status\` (\`NEW\`|\`UPDATED\`|\`VERIFIED\`), \`layer\`, \`title\`, \`est_ms_saved\`, \`est_ticks_saved_per_rt\`, \`est_ev_usd_per_slot_yr\`, \`risk\`, \`parity_impact\`, \`ready_to_dev_cycle_now\`, \`exact_implementation_spec\`.
EOF

# Run strictly read-only multicodex into private scratch and validate before publishing.
RUN_BUDGET=$(remaining_sec)
RC=1
CANDIDATE_FILE=$(mktemp "$STAGE_DIR/speed.XXXXXX.md")
CANDIDATE_JSON=$(mktemp "$STAGE_DIR/recs.XXXXXX.json")
if (( RUN_BUDGET >= 30 )); then
    RC=0
    timeout -k 5 "$RUN_BUDGET" multicodex exec --sandbox read-only --ephemeral --color never --skip-git-repo-check -C "$REPO_DIR" -o "$CANDIDATE_FILE" - < "$PROMPT_FILE" >/dev/null 2>&1 || RC=$?
else
    echo "forensic_speed_agent: deadline reached before run, skipping cycle"
    exit 0
fi

POST_BUDGET=$(remaining_sec)
if [[ $RC -eq 0 && -s "$CANDIDATE_FILE" ]] && (( POST_BUDGET >= 1 )) \
    && timeout -k 5 "$POST_BUDGET" python3 -B "$REPORT_PY" --extract-recommendations "$CANDIDATE_FILE" --write-json "$CANDIDATE_JSON" \
    && (( $(remaining_sec) >= 1 )); then
    FINAL_REPORT=""
    if FINAL_REPORT=$(alloc_report_path); then
        TMP_LINK=$(mktemp -u "$STAGE_DIR/latest.XXXXXX")
        PREV_LINK_TARGET=$(readlink "$LATEST_LINK" 2>/dev/null || true)
        chmod 600 "$CANDIDATE_FILE" "$CANDIDATE_JSON"
        # Defer INT/TERM across the two same-filesystem renames so graceful stops never tear LATEST.md from latest_recommendations.json.
        trap '' INT TERM
        if mv -f "$CANDIDATE_FILE" "$FINAL_REPORT" && ln -s "$FINAL_REPORT" "$TMP_LINK" && mv -fT "$TMP_LINK" "$LATEST_LINK"; then
            if mv -f "$CANDIDATE_JSON" "$LATEST_JSON"; then
                echo "$ISO_CT RC=0 report=$FINAL_REPORT" >> "$HISTORY_LOG"
                exit 0
            fi
            if [[ -n "$PREV_LINK_TARGET" ]]; then
                ln -sfn "$PREV_LINK_TARGET" "$LATEST_LINK" || true
            else
                rm -f "$LATEST_LINK" || true
            fi
            rm -f "$FINAL_REPORT" || true
        else
            rm -f "$FINAL_REPORT" "$TMP_LINK"
        fi
    fi
    echo "$ISO_CT RC=1 PUBLISH_FAILED" >> "$HISTORY_LOG"
    exit 1
else
    FAIL_RC=$(( RC != 0 ? RC : 1 ))
    echo "$ISO_CT RC=$FAIL_RC FAILED" >> "$HISTORY_LOG"
    exit "$FAIL_RC"
fi
