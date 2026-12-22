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
ATS_TELEMETRY_DIR="$STATE_DIR" bash "$HOME/.local/lib/ats_telemetry/log_pull.sh" >/dev/null 2>&1 || true

# Gather fresh local masked telemetry evidence (strictly offline & sanitized)
SNAP_SUMMARY=$(python3 - "$STATE_DIR" <<'PY'
import json, os, re, sqlite3, sys
from pathlib import Path

state = Path(sys.argv[1])
out = []

# 1. Latest telemetry report summary
reports = sorted((state / "reports").glob("*.md"))
if reports:
    out.append(f"### Latest Telemetry Report ({reports[-1].name})")
    out.append(reports[-1].read_text(errors="ignore")[:3500])

# 2. Latest drift audit JSON (if built/present)
drift = state / "drift_latest.json"
if drift.exists():
    out.append("### Latest 1-for-1 Live vs Backtest Drift Audit (drift_latest.json)")
    out.append(drift.read_text(errors="ignore")[:4000])

# 3. Latest dispatch timing & fill timestamps from masked strategy snapshots
snaps = sorted((state / "snapshots").glob("*.log"))
for s in snaps:
    lines = s.read_text(errors="ignore").splitlines()
    interesting = [
        ln for ln in lines
        if any(k in ln for k in (
            "submitting ", "entry return ", "dispatch timing", "Submitted ",
            "Filled ", "PartFilled ", "TELEMETRY_V1 ", "stop coverage", "HOLD"
        ))
    ][-40:]
    if interesting:
        out.append(f"### Masked Execution Events ({s.name}, last {len(interesting)} lines)")
        out.append("\n".join(interesting))

# 4. Previous forensic recommendations (avoid repeating already-implemented items)
prev = state / "forensic" / "latest_recommendations.json"
if prev.exists():
    out.append("### Previous Forensic Backlog (latest_recommendations.json)")
    out.append(prev.read_text(errors="ignore")[:3500])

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
RC=0
multicodex exec --sandbox read-only --ephemeral --color never --skip-git-repo-check -C "$REPO_DIR" -o "$OUT_FILE" - < "$PROMPT_FILE" >/dev/null 2>&1 || RC=$?

if [[ $RC -eq 0 && -s "$OUT_FILE" ]]; then
    ln -sf "$OUT_FILE" "$LATEST_LINK"
    # Extract trailing JSON recommendation block into latest_recommendations.json (if present)
    python3 - "$OUT_FILE" "$LATEST_JSON" <<'PY'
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
