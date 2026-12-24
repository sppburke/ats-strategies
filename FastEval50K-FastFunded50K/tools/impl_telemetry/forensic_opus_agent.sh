#!/usr/bin/env bash
# Slot 11: Continuous Forensic Execution-Speed, Live-Fill-vs-Model-Drift, and Strategy Performance Sub-Agent
# Primary: claude-da3 (Claude Opus 5.6 max) -> failover: Codex Astra 6.3 Ultra (multicodex)
# Strictly read-only on repositories; writes timestamped reports under ~/.local/state/ats_telemetry/forensic/.
# No desktop notifications; zero PII/secrets printed.
set -euo pipefail
umask 077

STATE_DIR="${ATS_TELEMETRY_DIR:-$HOME/.local/state/ats_telemetry}"
FORENSIC_DIR="$STATE_DIR/forensic"
LOCK_FILE="$FORENSIC_DIR/.forensic.lock"
REPO_DIR="/mnt/data/ats-strategies"
BACKTESTS_DIR="/mnt/data/ats-strategies-backtests"
mkdir -p "$FORENSIC_DIR"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
    echo "forensic_opus_agent: already running, skipping cycle"
    exit 0
fi

# SPD-077: Block weekday trading hours [08:20, 17:05) CT and bound weekday pre-08:20 starts to finish before 08:25 CT.
GATE_OUT=$(DEFAULT_TIMEOUT=1800 python3 - <<'PY'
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

default_timeout = int(os.environ.get("DEFAULT_TIMEOUT", "1800"))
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
    echo "forensic_opus_agent: $GATE_OUT, skipping cycle"
    exit 0
fi
MAX_RUN_SEC="${GATE_OUT#ALLOW }"
if [[ "${ATS_FORENSIC_CHECK_ONLY:-0}" == "1" ]]; then
    echo "forensic_opus_agent: ALLOW budget=${MAX_RUN_SEC}s"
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
STDERR_FILE="$FORENSIC_DIR/.stderr_${STAMP}_$$.log"
RUN_SCRATCH=$(mktemp -d "/tmp/ats_forensic_${STAMP}.XXXXXX")
STAGE_DIR=$(mktemp -d "$FORENSIC_DIR/.stage_${STAMP}.XXXXXX")
LATEST_LINK="$FORENSIC_DIR/LATEST.md"
LATEST_JSON="$FORENSIC_DIR/latest_recommendations.json"
HISTORY_LOG="$FORENSIC_DIR/history.log"

cleanup() {
    rm -f "$PROMPT_FILE" "$STDERR_FILE"
    rm -rf "$RUN_SCRATCH" "$STAGE_DIR"
}
trap cleanup EXIT

alloc_report_path() {
    local base="$FORENSIC_DIR/FORENSIC_${STAMP}"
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

# 1. Refresh masked logs, bars, drift_audit.py (1-for-1 live vs backtest model), and daily report fail-open
SYNC_BUDGET=$(remaining_sec)
if (( SYNC_BUDGET < 30 )); then
    echo "forensic_opus_agent: deadline reached before sync, skipping cycle"
    exit 0
fi
if [[ -x "$HOME/.local/lib/ats_telemetry/telemetry_sync.sh" ]]; then
    if [[ -f "$HOME/.config/ats_telemetry/environment" ]]; then
        set -a
        # shellcheck disable=SC1090
        source "$HOME/.config/ats_telemetry/environment" || true
        set +a
    fi
    timeout -k 5 "$SYNC_BUDGET" env ATS_TELEMETRY_DIR="$STATE_DIR" bash "$HOME/.local/lib/ats_telemetry/telemetry_sync.sh" >/dev/null 2>&1 || true
elif [[ -x "$HOME/.local/lib/ats_telemetry/log_pull.sh" ]]; then
    timeout -k 5 "$SYNC_BUDGET" env ATS_TELEMETRY_DIR="$STATE_DIR" bash "$HOME/.local/lib/ats_telemetry/log_pull.sh" >/dev/null 2>&1 || true
fi

SCAN_BUDGET=$(remaining_sec)
if (( SCAN_BUDGET < 30 )); then
    echo "forensic_opus_agent: deadline reached after sync, skipping cycle"
    exit 0
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
REPORT_PY="$SCRIPT_DIR/report.py"
if [[ ! -f "$REPORT_PY" ]]; then
    REPORT_PY="$HOME/.local/lib/ats_telemetry/report.py"
fi
SNAP_SUMMARY=$(timeout -k 5 "$SCAN_BUDGET" python3 -B "$REPORT_PY" --forensic-context --state-dir "$STATE_DIR" --mode opus)

# Rotate deep forensic lens every cycle while ALWAYS running full model-vs-fills & performance check first
CYCLE_COUNT=$(wc -l < "$HISTORY_LOG" 2>/dev/null || echo 0)
FOCUS_IDX=$(( CYCLE_COUNT % 5 ))
case "$FOCUS_IDX" in
    0) CYCLE_FOCUS="1-for-1 Live Fills vs Backtest Model Drift, Realized vs Expected Strategy Performance, and Millisecond Waterfalls (verify every trade's signal bar, yardstick, entry/exit price, sizing, commissions, room/floor, missed/blocked signals, and any model-vs-live divergence)" ;;
    1) CYCLE_FOCUS="Sub-Second Execution Microstructure & Slippage Optimization on /mnt/data/cme-futures-1s (entry/exit timing, adverse selection, leg-by-leg & size-stratified slippage vs expected model)" ;;
    2) CYCLE_FOCUS="Windows Server 2022 + Network Interface + .NET Runtime / Garbage Collector / NinjaTrader 8 Hot-Path & Config Internals (callback-to-dispatch latency, timer resolution, GC pauses, logging overhead)" ;;
    3) CYCLE_FOCUS="NinjaTrader Order Path, Bracket Attach, State Persistence, Multi-Account Server Contention, and Reliability Edge Cases" ;;
    4) CYCLE_FOCUS="Telemetry & Drift-Audit Completeness (v48 build stamping, QTY_MISMATCH root causes, stopwatch coverage, 30-fill Gate D calibration tracking, and outcome-stripped physics export)" ;;
esac

cat > "$PROMPT_FILE" <<EOF
# Slot 11 Continuous Forensic Sub-Agent — Cycle #$((CYCLE_COUNT + 1)) ($STAMP, $ISO_CT)

You are the always-on **Slot 11 Continuous Forensic Optimization Sub-Agent** (Claude Opus 5.6 max) for the owner's systematic Micro E-mini Nasdaq-100 prop-firm trading system (\`FastEval50K v48/v49\` / \`FastFunded50K v9/v10\` on Chicago ChartVPS \`chi1\` running NinjaTrader 8.1.9.3 + Tradovate).

**Mandatory Priority Checks on EVERY Cycle (before the rotating lens):**
1. **Model vs Live Fills & Full Strategy Performance Audit:** Compare EVERY live fill against the backtest model (\`drift_latest.json\`, telemetry report, and masked snapshots). Check signal timing, yardstick parity, entry and exit price accuracy, fill latency waterfalls, leg-by-leg and size-stratified slippage, actual vs modeled commissions, sizing parity (including any \`QTY_MISMATCH\` or \`parity_status: ALERT\`), room/floor/equity progression, missed or blocked signals, and realized vs expected strategy performance. Diagnose any drift or execution gap and propose concrete fixes/optimizations.
2. **Execution-Speed & Infrastructure Optimization:** Audit the trading engine hot path, host OS, network, .NET runtime, NinjaTrader 8 configuration, logging, and telemetry to make execution as fast, reliable, and low-slippage as physically possible.

**This Cycle's Primary Deep-Dive Lens:** $CYCLE_FOCUS

## Hard Constraints
- **STRICTLY READ-ONLY:** Never modify repository files, system settings, or live servers. Write your complete report to stdout only.
- **CLEAN SCRATCH:** If you run any isolated temporary offline probe or prototype test, place all temporary files strictly inside \`$RUN_SCRATCH\` (which is automatically removed when this cycle ends) and never leave stray directories in \`/tmp\`.
- **ZERO LEAKS:** Never print any IP address, account ID, login, password, username, or private MVID.
- **NO CHURN / NO REPEATS:** Review the Previous Forensic Backlog below. Do NOT repeat already-implemented or already-rejected items unless NEW live telemetry evidence changes the facts.
- **FIREWALL DISCIPLINE:** Keep raw live PnL and win/loss outcomes inside this Slot 11 forensic report ONLY — never write them into research-harness strategy packs.

## Fresh Masked Live Evidence (as of $ISO_CT)
$SNAP_SUMMARY

## Required Output Structure
1. **Model vs Fills & Full Live Performance Audit:** Trade-by-trade parity status, model drift diagnosis, slippage/commission/timing vs expected model, missed/blocked signals, and Gate D 30-fill calibration count.
2. **Cycle Delta & Bottlenecks Found:** New fills, latency regressions, anomalies, or verified speedups with exact file/line or data citations.
3. **Ranked Actionable Recommendations:** Table + machine-readable fenced \`\`\`json block at the very end containing a JSON array of objects with keys:
   \`id\`, \`status\` (\`NEW\`|\`UPDATED\`|\`VERIFIED\`), \`layer\`, \`title\`, \`est_ms_saved\`, \`est_ticks_saved_per_rt\`, \`est_ev_usd_per_slot_yr\`, \`risk\`, \`parity_impact\`, \`ready_to_dev_cycle_now\`, \`exact_implementation_spec\`.
EOF

# Stage candidates in same-filesystem scratch files so validation precedes atomic publication.
RUNNER_USED="none"
RC=1
CANDIDATE_FILE=""
CANDIDATE_JSON=$(mktemp "$STAGE_DIR/recs.XXXXXX.json")

RUN_BUDGET=$(remaining_sec)
if (( RUN_BUDGET >= 30 )) && command -v claude-da3 >/dev/null 2>&1; then
    RC=0
    CANDIDATE_FILE=$(mktemp "$STAGE_DIR/claude.XXXXXX.md")
    (
        cd "$BACKTESTS_DIR"
        timeout -k 5 "$RUN_BUDGET" env CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 \
        claude-da3 -p \
            --model claude-opus-5-6 \
            --effort max \
            --no-session-persistence \
            --strict-mcp-config \
            --disable-slash-commands \
            --permission-mode bypassPermissions \
            --disallowedTools Edit,Write,NotebookEdit,WebFetch,WebSearch \
            --add-dir "$REPO_DIR" \
            --add-dir "$BACKTESTS_DIR" \
            < "$PROMPT_FILE" > "$CANDIDATE_FILE" 2>"$STDERR_FILE"
    ) || RC=$?
    POST_BUDGET=$(remaining_sec)
    if [[ $RC -eq 0 && -s "$CANDIDATE_FILE" ]] && (( POST_BUDGET >= 1 )) \
        && timeout -k 5 "$POST_BUDGET" python3 -B "$REPORT_PY" --extract-recommendations "$CANDIDATE_FILE" --write-json "$CANDIDATE_JSON"; then
        RUNNER_USED="claude-da3:opus-5.6-max"
    else
        rm -f "$CANDIDATE_FILE" "$CANDIDATE_JSON"
        CANDIDATE_FILE=""
        CANDIDATE_JSON=$(mktemp "$STAGE_DIR/recs.XXXXXX.json")
        RC=1
    fi
fi

RUN_BUDGET=$(remaining_sec)
if [[ $RC -ne 0 ]] && (( RUN_BUDGET >= 30 )) && command -v multicodex >/dev/null 2>&1; then
    RC=0
    CANDIDATE_FILE=$(mktemp "$STAGE_DIR/multicodex.XXXXXX.md")
    timeout -k 5 "$RUN_BUDGET" multicodex exec --sandbox read-only --ephemeral --color never --skip-git-repo-check \
        -C "$BACKTESTS_DIR" --add-dir "$REPO_DIR" -o "$CANDIDATE_FILE" - < "$PROMPT_FILE" >/dev/null 2>"$STDERR_FILE" || RC=$?
    POST_BUDGET=$(remaining_sec)
    if [[ $RC -eq 0 && -s "$CANDIDATE_FILE" ]] && (( POST_BUDGET >= 1 )) \
        && timeout -k 5 "$POST_BUDGET" python3 -B "$REPORT_PY" --extract-recommendations "$CANDIDATE_FILE" --write-json "$CANDIDATE_JSON"; then
        RUNNER_USED="multicodex:astra-6.3-ultra"
    else
        rm -f "$CANDIDATE_FILE" "$CANDIDATE_JSON"
        CANDIDATE_FILE=""
        RC=1
    fi
fi

if [[ $RC -eq 0 && -n "$CANDIDATE_FILE" && -s "$CANDIDATE_FILE" && -s "$CANDIDATE_JSON" ]] && (( $(remaining_sec) >= 1 )); then
    FINAL_REPORT=""
    if FINAL_REPORT=$(alloc_report_path); then
        TMP_LINK=$(mktemp -u "$STAGE_DIR/latest.XXXXXX")
        PREV_LINK_TARGET=$(readlink "$LATEST_LINK" 2>/dev/null || true)
        chmod 600 "$CANDIDATE_FILE" "$CANDIDATE_JSON"
        # Defer INT/TERM across the two same-filesystem renames so graceful stops never tear LATEST.md from latest_recommendations.json.
        trap '' INT TERM
        if mv -f "$CANDIDATE_FILE" "$FINAL_REPORT" && ln -s "$FINAL_REPORT" "$TMP_LINK" && mv -fT "$TMP_LINK" "$LATEST_LINK"; then
            if mv -f "$CANDIDATE_JSON" "$LATEST_JSON"; then
                echo "$ISO_CT RC=0 runner=$RUNNER_USED report=$FINAL_REPORT" >> "$HISTORY_LOG"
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
    echo "$ISO_CT RC=1 runner=$RUNNER_USED PUBLISH_FAILED" >> "$HISTORY_LOG"
    exit 1
else
    echo "$ISO_CT RC=$RC runner=$RUNNER_USED FAILED" >> "$HISTORY_LOG"
    exit "${RC:-1}"
fi
