#!/usr/bin/env bash
# Slot 11: Continuous Forensic Execution-Speed, Live-Fill-vs-Model-Drift, and Strategy Performance Sub-Agent
# Primary: claude-da4 (Claude Opus 5.6 max) -> failover: claude-da3 -> claude-da -> Codex Astra 6.3 Ultra (multicodex)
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
PROMPT_FILE="$FORENSIC_DIR/.prompt_${STAMP}.md"
OUT_FILE="$FORENSIC_DIR/FORENSIC_${STAMP}.md"
STDERR_FILE="$FORENSIC_DIR/.stderr_${STAMP}.log"
RUN_SCRATCH=$(mktemp -d "/tmp/ats_forensic_${STAMP}.XXXXXX")
LATEST_LINK="$FORENSIC_DIR/LATEST.md"
LATEST_JSON="$FORENSIC_DIR/latest_recommendations.json"
HISTORY_LOG="$FORENSIC_DIR/history.log"

cleanup() {
    rm -f "$PROMPT_FILE" "$STDERR_FILE"
    rm -rf "$RUN_SCRATCH"
}
trap cleanup EXIT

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

# 2. Gather fresh local structured telemetry and 1-for-1 drift evidence (never forwarding raw logs or balances)
SCRIPT_DIR="$(cd -- "$(dirname -- "$0")" && pwd)"
SNAP_SUMMARY=$(timeout -k 5 "$SCAN_BUDGET" python3 -B - "$STATE_DIR" "$SCRIPT_DIR" <<'PY'
import json, re, sys
from pathlib import Path

state = Path(sys.argv[1])
script_dir = Path(sys.argv[2])
for cand in (script_dir, Path.home() / ".local/lib/ats_telemetry"):
    if (cand / "schema.py").is_file():
        if str(cand) not in sys.path:
            sys.path.insert(0, str(cand))
        break
import schema

out = []

# Redact any absolute account cash/balance figures in text summaries or prior notes.
BAL_RE = re.compile(
    r"\b(?:confirmed\s+cash|cash\s+expected|cash\s+observed|cash\s+confirmed|cash|from|update|start|balance)\s*[:=]?\s*\$?-?\d[\d,]*\.\d{2}\b",
    re.I,
)

def scrub_text(text: str) -> str:
    return schema.sanitize_text(BAL_RE.sub("[BALANCE_REDACTED]", text))

reports = sorted((state / "reports").glob("*.md"))
if reports:
    out.append(f"### Latest Telemetry & Strategy Performance Report ({reports[-1].name})")
    out.append(scrub_text(reports[-1].read_text(errors="ignore")[:5000]))

drift = state / "drift_latest.json"
if drift.exists():
    try:
        doc = json.loads(drift.read_text(errors="ignore"))
        safe_sessions = []
        for s in doc.get("sessions", []):
            safe_s = {k: v for k, v in s.items() if k not in ("start", "session_eod")}
            safe_sessions.append(safe_s)
        safe_doc = {
            "scope": doc.get("scope"),
            "bars": doc.get("bars"),
            "problem": doc.get("problem"),
            "summary": doc.get("summary"),
            "sessions": safe_sessions,
        }
        out.append("### Latest 1-for-1 Live Fills vs Backtest Model Drift Audit (structured, balance-free)")
        out.append(scrub_text(json.dumps(safe_doc, indent=2))[:6000])
    except Exception:
        pass

# Extract strictly whitelisted structured TELEMETRY_V1 records (validated via schema.parse_wire) and numeric timing fields only.
ALLOW_KEYS = {
    "trade_complete": ("ts", "bot", "build", "tradingDate", "slot", "side", "qtyRequested", "qtyFilled", "fillCount",
                       "entrySpanMs", "entrySlipTicks", "exitReason", "exitSlipTicks", "mfeTicks", "maeTicks",
                       "actualFeeUSD", "modeledFeeUSD", "driftUSD", "holdSeconds", "yardstick", "stopTicks", "targetTicks"),
    "signal_blocked": ("ts", "bot", "build", "tradingDate", "slot", "side", "reason", "cappedQty", "barMinute"),
    "safety_event": ("ts", "bot", "build", "tradingDate", "kind", "detail"),
}
TIMING_HDR_RE = re.compile(r"^(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d+)\s+(?:waiting:\s+)?(dispatch|exit)\s+timing\s+ms\s+(.+)$")
TIMING_KV_RE = re.compile(r"\b(total|save|brackets|check|enter|barToSub|watch|recon|barLag|barToExit|prep|exitCall|cancel|submit)=(-?\d+(?:\.\d+)?)\b")

snaps = sorted((state / "snapshots").glob("*.log"))
for s in snaps:
    structured = []
    for ln in s.read_text(errors="ignore").splitlines():
        if "TELEMETRY_V1 " in ln:
            try:
                payload = schema.parse_wire(ln, {})
                ev = payload.get("event")
                if ev in ALLOW_KEYS:
                    proj = {"event": ev, **{k: payload.get(k) for k in ALLOW_KEYS[ev] if k in payload}}
                    if ev == "safety_event" and "detail" in proj:
                        proj["detail"] = proj["detail"] if proj["detail"] in schema.PUBLIC_SAFETY_DETAILS else "Other"
                    structured.append(json.dumps(proj))
            except Exception:
                continue
        else:
            m = TIMING_HDR_RE.match(ln)
            if m:
                metrics = {k: float(v) for k, v in TIMING_KV_RE.findall(m.group(3))}
                if metrics:
                    structured.append(json.dumps({"event": f"{m.group(2)}_timing_ms", "ts": m.group(1), **metrics}))
    if structured:
        out.append(f"### Structured Execution & Timing Telemetry ({s.name}, last {min(len(structured), 40)} records)")
        out.append("\n".join(structured[-40:]))

prev = state / "forensic" / "latest_recommendations.json"
if prev.exists():
    try:
        items = json.loads(prev.read_text(errors="ignore"))
        if isinstance(items, list):
            safe_items = [
                {
                    k: (scrub_text(v) if isinstance(v, str) else v)
                    for k, v in item.items()
                    if k in ("id", "status", "layer", "title", "est_ms_saved", "est_ticks_saved_per_rt", "risk", "parity_impact", "ready_to_dev_cycle_now")
                }
                for item in items if isinstance(item, dict)
            ]
            out.append("### Previous Forensic Backlog (structured, balance-free)")
            out.append(json.dumps(safe_items, indent=2)[:4000])
    except Exception:
        pass

print("\n\n".join(out))
PY
)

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

# 3. Execute strictly read-only with automatic failover: claude-da4 -> claude-da3 -> claude-da -> Codex Astra 6.3 Ultra
RUNNER_USED="none"
RC=1

for prof in claude-da4 claude-da3 claude-da; do
    RUN_BUDGET=$(remaining_sec)
    if (( RUN_BUDGET < 30 )); then
        break
    fi
    if command -v "$prof" >/dev/null 2>&1; then
        RC=0
        (
            cd "$BACKTESTS_DIR"
            timeout -k 5 "$RUN_BUDGET" env CLAUDE_CODE_DISABLE_AUTO_MEMORY=1 \
            "$prof" -p \
                --model claude-opus-5-6 \
                --effort max \
                --no-session-persistence \
                --strict-mcp-config \
                --disable-slash-commands \
                --permission-mode bypassPermissions \
                --disallowedTools Edit,Write,NotebookEdit,WebFetch,WebSearch \
                --add-dir "$REPO_DIR" \
                --add-dir "$BACKTESTS_DIR" \
                < "$PROMPT_FILE" > "$OUT_FILE" 2>"$STDERR_FILE"
        ) || RC=$?
        if [[ $RC -eq 0 && -s "$OUT_FILE" ]] && ! grep -qiE 'hit your limit|rate limit|quota exceeded|credit balance' "$OUT_FILE"; then
            RUNNER_USED="$prof:opus-5.6-max"
            break
        fi
        rm -f "$OUT_FILE"
        RC=1
    fi
done

RUN_BUDGET=$(remaining_sec)
if [[ $RC -ne 0 ]] && (( RUN_BUDGET >= 30 )) && command -v multicodex >/dev/null 2>&1; then
    RC=0
    timeout -k 5 "$RUN_BUDGET" multicodex exec --sandbox read-only --ephemeral --color never --skip-git-repo-check \
        -C "$BACKTESTS_DIR" --add-dir "$REPO_DIR" -o "$OUT_FILE" - < "$PROMPT_FILE" >/dev/null 2>"$STDERR_FILE" || RC=$?
    if [[ $RC -eq 0 && -s "$OUT_FILE" ]]; then
        RUNNER_USED="multicodex:astra-6.3-ultra"
    fi
fi

POST_BUDGET=$(remaining_sec)
if [[ $RC -eq 0 && -s "$OUT_FILE" ]] && (( POST_BUDGET >= 1 )); then
    ln -sf "$OUT_FILE" "$LATEST_LINK"
    timeout -k 5 "$POST_BUDGET" python3 -B - "$OUT_FILE" "$LATEST_JSON" <<'PY' || true
import json, re, sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(errors="ignore")
blocks = re.findall(r"```json\s*(.*?)\s*```", text, flags=re.S)
for blk in reversed(blocks):
    try:
        data = json.loads(blk)
        if isinstance(data, list):
            Path(sys.argv[2]).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
            break
    except Exception:
        continue
PY
    echo "$ISO_CT RC=0 runner=$RUNNER_USED report=$OUT_FILE" >> "$HISTORY_LOG"
else
    echo "$ISO_CT RC=$RC runner=$RUNNER_USED FAILED" >> "$HISTORY_LOG"
    exit "${RC:-1}"
fi
