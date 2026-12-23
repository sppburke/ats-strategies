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
PROMPT_FILE="$FORENSIC_DIR/.prompt_${STAMP}.md"
OUT_FILE="$FORENSIC_DIR/FORENSIC_${STAMP}.md"
LATEST_LINK="$FORENSIC_DIR/LATEST.md"
LATEST_JSON="$FORENSIC_DIR/latest_recommendations.json"
HISTORY_LOG="$FORENSIC_DIR/history.log"

cleanup() {
    rm -f "$PROMPT_FILE"
}
trap cleanup EXIT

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

# Gather fresh local structured telemetry evidence only (strictly offline, sanitized, zero raw log lines or balances)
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

BAL_RE = re.compile(
    r"\b(?:confirmed\s+cash|cash\s+expected|cash\s+observed|cash\s+confirmed|cash|from|update|start|balance)\s*[:=]?\s*\$?-?\d[\d,]*\.\d{2}\b",
    re.I,
)

def scrub_text(text: str) -> str:
    return schema.sanitize_text(BAL_RE.sub("[BALANCE_REDACTED]", text))

# 1. Latest telemetry report summary
reports = sorted((state / "reports").glob("*.md"))
if reports:
    out.append(f"### Latest Telemetry Report ({reports[-1].name})")
    out.append(scrub_text(reports[-1].read_text(errors="ignore")[:3500]))

# 2. Latest drift audit JSON (balance-free projection)
drift = state / "drift_latest.json"
if drift.exists():
    try:
        doc = json.loads(drift.read_text(errors="ignore"))
        safe_sessions = [{k: v for k, v in s.items() if k not in ("start", "session_eod")} for s in doc.get("sessions", [])]
        safe_doc = {
            "scope": doc.get("scope"),
            "bars": doc.get("bars"),
            "problem": doc.get("problem"),
            "summary": doc.get("summary"),
            "sessions": safe_sessions,
        }
        out.append("### Latest 1-for-1 Live vs Backtest Drift Audit (structured, balance-free)")
        out.append(scrub_text(json.dumps(safe_doc, indent=2))[:4000])
    except Exception:
        pass

# 3. Allowlisted structured TELEMETRY_V1 records (validated via schema.parse_wire) and numeric timing fields only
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

# 4. Previous forensic recommendations (structured, balance-free)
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
            out.append(json.dumps(safe_items, indent=2)[:3500])
    except Exception:
        pass

print("\n\n".join(out))
PY
)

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

# Run strictly read-only multicodex (launcher default = gpt-6.3-astra / ultra)
RUN_BUDGET=$(remaining_sec)
RC=1
if (( RUN_BUDGET >= 30 )); then
    RC=0
    timeout -k 5 "$RUN_BUDGET" multicodex exec --sandbox read-only --ephemeral --color never --skip-git-repo-check -C "$REPO_DIR" -o "$OUT_FILE" - < "$PROMPT_FILE" >/dev/null 2>&1 || RC=$?
else
    echo "forensic_speed_agent: deadline reached before run, skipping cycle"
    exit 0
fi

POST_BUDGET=$(remaining_sec)
if [[ $RC -eq 0 && -s "$OUT_FILE" ]] && (( POST_BUDGET >= 1 )); then
    ln -sf "$OUT_FILE" "$LATEST_LINK"
    # Extract trailing JSON recommendation block into latest_recommendations.json (if present)
    timeout -k 5 "$POST_BUDGET" python3 -B - "$OUT_FILE" "$LATEST_JSON" <<'PY' || true
import json, re, sys
from pathlib import Path
text = Path(sys.argv[1]).read_text(errors="ignore")
blocks = re.findall(r"```json\s*(.*?)\s*```", text, flags=re.S)
for blk in reversed(blocks):
    try:
        data = json.loads(blk)
        Path(sys.argv[2]).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
        break
    except Exception:
        continue
PY
    echo "$ISO_CT RC=0 report=$OUT_FILE" >> "$HISTORY_LOG"
else
    echo "$ISO_CT RC=$RC FAILED" >> "$HISTORY_LOG"
    exit "${RC:-1}"
fi
