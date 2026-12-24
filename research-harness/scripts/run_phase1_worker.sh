#!/usr/bin/env bash
# Host-controlled Phase-1 10-worker launcher (Slots 1-10: 4 Deeper, 4 Adjacent, 2 Different).
# Confines Stage-1 agent design inside `sandbox.sh --mode=agent --worker-pack <pack>` (isolated
# credential-only dir / isolated effective HOME, zero real-bar parquets) and routes Stage-2 real-bar
# studies strictly through host-admitted `sandbox.sh --mode=sweep --worker-pack <pack>` with verified
# code_version, measured disk/memory headroom freeze/thaw, and atomic registry reservation.
#
# Usage:
#   scripts/run_phase1_worker.sh --slot <1..10> --pack <pack> [--prompt-file <path>] \
#       [--study-script <pack_rel_script.py> --mechanism <key>] [--allow-high-load|--strict-load] [--dry-run]
set -euo pipefail

WS=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
STATE="${HARNESS_STATE:-/mnt/data/ats-strategies-backtests/2026-12-22-research-harness}"
[[ -d "$STATE" ]] || STATE="$WS"

SLOT=""
PACK=""
PROMPT_FILE=""
STUDY_SCRIPT=""
MECHANISM_KEY=""
PARAMS_JSON="{}"
FAMILY_TAG=""
DELTA_MIN="500"
MAX_RUIN="0.05"
MAX_OUTLAY="5000"
ALLOW_HIGH_LOAD=1
DRY_RUN=0
OUT_FILE=""

while [[ $# -gt 0 ]]; do
    case "$1" in
        --slot) SLOT="$2"; shift 2 ;;
        --pack) PACK="$2"; shift 2 ;;
        --prompt-file) PROMPT_FILE="$2"; shift 2 ;;
        --study-script) STUDY_SCRIPT="$2"; shift 2 ;;
        --mechanism) MECHANISM_KEY="$2"; shift 2 ;;
        --params-json) PARAMS_JSON="$2"; shift 2 ;;
        --family-tag) FAMILY_TAG="$2"; shift 2 ;;
        --delta-min) DELTA_MIN="$2"; shift 2 ;;
        --max-ruin) MAX_RUIN="$2"; shift 2 ;;
        --max-outlay) MAX_OUTLAY="$2"; shift 2 ;;
        --out) OUT_FILE="$2"; shift 2 ;;
        --allow-high-load) ALLOW_HIGH_LOAD=1; shift ;;
        --strict-load) ALLOW_HIGH_LOAD=0; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        *) echo "ERROR: unknown arg '$1'" >&2; exit 2 ;;
    esac
done

if [[ ! "$SLOT" =~ ^([1-9]|10)$ ]]; then
    echo "ERROR: --slot must be 1..10 (Slot 11 is reserved for continuous Forensic)" >&2
    exit 2
fi
if [[ ! "$PACK" =~ ^[a-z0-9][a-z0-9_-]{0,63}$ ]]; then
    echo "ERROR: invalid --pack '$PACK'" >&2
    exit 2
fi

if (( SLOT <= 4 )); then
    ROLE="DEEPER"
    ROLE_BRIEF="Structural, mechanism-backed upgrades to FastEval50K v48 + FastFunded50K v9 (5-slot LucidPro fleet coordination, 40%-consistency daily cap geometry, dynamic room sizing, regime adaptation). Max 2 monotonic params / 4 actable arms. Never re-grind closed inner micro-tweaks or Q2."
elif (( SLOT <= 8 )); then
    ROLE="ADJACENT"
    ROLE_BRIEF="Single-instrument MNQ slippage-resilient intraday structures obeying LucidPro 50K rules (0 < exit_m <= min(1365, session_end) for 15:45 CT flat, 40 micros, \$2,000 EOD trailing floor, 40% consistency). Bans ES/RTY features and SPD-011 passive breakout limit orders."
else
    ROLE="DIFFERENT"
    ROLE_BRIEF="Strictly orthogonal MNQ non-VORB/non-VBreak2 mechanisms designed to reduce funded drawdown/blowups when daytime breakouts stall, measured by overlap, joint downside, and incremental 5-slot LucidPro net payouts/day."
fi

PACK_DIR="$WS/packs/$PACK"
mkdir -p "$PACK_DIR" "$PACK_DIR/ledger" "$PACK_DIR/reports"
OUT_FILE="${OUT_FILE:-$PACK_DIR/reports/worker_slot${SLOT}_latest.md}"

# Ensure host registry is initialized before launching any worker (workers receive it RO).
PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B -m harness.registry init >/dev/null

# Stage 2 only mode: host verifies committed code_version, reserves atomically in Phase1Registry,
# enforces assigned study_s, runs --mode=sweep (which revalidates code_version post-lock), and finalizes reservation.
if [[ -n "$STUDY_SCRIPT" ]]; then
    STUDY_PATH="$PACK_DIR/$STUDY_SCRIPT"
    [[ -f "$STUDY_PATH" ]] || { echo "ERROR: missing study script $STUDY_PATH" >&2; exit 2; }
    [[ -n "$MECHANISM_KEY" ]] || { echo "ERROR: --study-script requires --mechanism <key> for atomic registry reservation" >&2; exit 2; }
    CODE_VER=$(PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B -c '
from harness import studies
v = studies.code_version()
if "+uncommitted" in v or not v or v == "unknown":
    raise SystemExit(f"REFUSED_UNCOMMITTED_CODE: {v}")
print(v)
')
    SWEEP_FLAGS=(--mode=sweep --worker-pack "$PACK" --code-version "$CODE_VER")
    (( ALLOW_HIGH_LOAD == 1 )) && SWEEP_FLAGS+=(--allow-high-load)
    if (( DRY_RUN == 1 )); then
        echo "DRY_RUN STAGE2: mechanism=$MECHANISM_KEY sandbox.sh ${SWEEP_FLAGS[*]} -- python3 -B $STUDY_PATH"
        exit 0
    fi
    SPEC_JSON=$(python3 -B - "$MECHANISM_KEY" "$PARAMS_JSON" "$PACK" "$DELTA_MIN" "$MAX_RUIN" "$MAX_OUTLAY" "$FAMILY_TAG" "$SLOT" "$PACK_DIR/ledger/trials.jsonl" <<'PY'
import json, sys

mkey, pjson, pack, dmin, mruin, mout, ftag, slot, lpath = sys.argv[1:10]
print(json.dumps({
    "mechanism_key": mkey,
    "params": json.loads(pjson),
    "pack_id": pack,
    "delta_min": float(dmin),
    "max_ruin_prob": float(mruin),
    "max_outlay": float(mout),
    "family_tag": ftag or None,
    "slot": int(slot),
    "pack_ledger_path": lpath,
}))
PY
    )
    exec env HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" "${SWEEP_FLAGS[@]}" --reserve-spec "$SPEC_JSON" -- python3 -B "$STUDY_PATH"
fi

# Stage 1 (Design): build default Phase-1 locked prompt if none passed.
TMP_PROMPT=""
AUTH_TMP=""
cleanup() {
    if [[ -n "$TMP_PROMPT" ]]; then rm -f "$TMP_PROMPT"; fi
    if [[ -n "$AUTH_TMP" ]]; then rm -rf "$AUTH_TMP"; fi
}
trap cleanup EXIT

if [[ -z "$PROMPT_FILE" ]]; then
    TMP_PROMPT=$(mktemp /tmp/ats_phase1_slot${SLOT}.XXXXXX.md)
    PROMPT_FILE="$TMP_PROMPT"
    cat > "$PROMPT_FILE" <<EOF
# Phase-1 Research Worker — Slot $SLOT ($ROLE) | Pack: $PACK

**Hard Owner Pivot Lock:** Phase 1 ONLY — five-slot LucidPro \$50,000 Evaluation + Funded on **MNQ ONLY** (never Boxcar, never ES/RTY features).
**Slot Role ($ROLE):** $ROLE_BRIEF

## Mandatory Workflow Inside Your Confined Workspace
1. Query the read-only 14,214-paper local library first (fast, immutable SQLite):
   - \`python3 -B $WS/scripts/query_papers_ro.py query --query "<your mechanism query>" --top-k 8\`
   - \`python3 -B $WS/scripts/query_papers_ro.py research-brief --query "<your topic>" --top-k 12\`
2. Read \`$STATE/registry/phase1_lucid_mnq.jsonl\` (read-only) to avoid every closed family and already-tested cell, and read \`$STATE/inputs/execution_physics.json\` (read-only outcome-blind physics).
3. Author inside \`$PACK_DIR/\`:
   - \`HYPOTHESIS.md\` (mechanism, who takes the other side, literature citations, <= 2 monotonic params / <= 4 actable arms, preregistered \`delta_min\`, \`max_ruin_prob\`, \`max_outlay\`, falsifier);
   - \`strategy.py\` (causal \`generate_events(grid, instrument, params)\` returning \`GENERIC_EVENT_COLUMNS\` with positive whole-tick \`stop_ticks >= 1\` and \`0 < exit_m <= min(1365, session_end)\`);
   - \`run_study.py\` calling \`harness.lucid_bridge.run_phase1_lucid_study\`.
4. Verify your strategy on **synthetic bars** inside your workspace (causality suite, 6 hand-worked trades, zero future look-ahead). Real-bar execution is admitted separately by the host orchestrator after your code is reviewed/committed.
5. Output a concise summary of your hypothesis, literature citations, synthetic verification, and exact \`run_study.py\` path.
EOF
fi

if (( DRY_RUN == 1 )); then
    echo "DRY_RUN STAGE1: slot=$SLOT role=$ROLE pack=$PACK prompt=$PROMPT_FILE out=$OUT_FILE"
    exit 0
fi

# Build isolated per-worker auth config directory containing ONLY requested credential files (never config.toml or history).
_stage_auth() {
    local src_dir="$1"
    local dst_dir="$2"
    shift 2
    rm -rf "$dst_dir"
    mkdir -p "$dst_dir"
    chmod 700 "$dst_dir"
    for f in "$@"; do
        if [[ -f "$src_dir/$f" ]]; then
            cp -p "$src_dir/$f" "$dst_dir/$f"
            chmod 600 "$dst_dir/$f"
        fi
    done
    # Minimal clean onboarding state so Claude starts headless without importing prior project history.
    if [[ -f "$dst_dir/.credentials.json" ]]; then
        printf '{"hasCompletedOnboarding":true}\n' > "$dst_dir/.claude.json"
        chmod 600 "$dst_dir/.claude.json"
    fi
}

# Build ONE isolated effective HOME for multicodex (0700 hierarchy, normalized config.json,
# minimal file-backed config.toml, auth.json only, and symlinked libexec binary; zero host config/history).
_stage_multicodex_home() {
    local src_mc="$1"
    local src_def="$2"
    local iso_home="$3"
    local real_home="$HOME"
    rm -rf "$iso_home"
    mkdir -p "$iso_home/multicodex/profiles" "$iso_home/multicodex/run" \
             "$iso_home/.codex-da" "$iso_home/.local/libexec"
    chmod 700 "$iso_home" "$iso_home/multicodex" "$iso_home/multicodex/profiles" \
              "$iso_home/multicodex/run" "$iso_home/.codex-da" \
              "$iso_home/.local" "$iso_home/.local/libexec"
    if [[ -d "$real_home/.local/libexec/multicodex" ]]; then
        ln -s "$real_home/.local/libexec/multicodex" "$iso_home/.local/libexec/multicodex"
    fi

    python3 -B - "$src_mc" "$src_def" "$iso_home" <<'PY'
import json, os, shutil, sys
from pathlib import Path

src_mc = Path(sys.argv[1])
src_def = Path(sys.argv[2])
iso_home = Path(sys.argv[3])
dst_mc = iso_home / "multicodex"
dst_def = iso_home / ".codex-da"

minimal_toml = 'cli_auth_credentials_store = "file"\n'
def_toml = dst_def / "config.toml"
def_toml.write_text(minimal_toml, encoding="utf-8")
os.chmod(def_toml, 0o600)
if (src_def / "auth.json").is_file():
    shutil.copy2(src_def / "auth.json", dst_def / "auth.json")
    os.chmod(dst_def / "auth.json", 0o600)

cfg_path = src_mc / "config.json"
if cfg_path.is_file():
    raw = json.loads(cfg_path.read_text(encoding="utf-8"))
    out_profiles = {}
    for pname, pval in (raw.get("profiles") or {}).items():
        if not isinstance(pval, dict):
            continue
        pdir = dst_mc / "profiles" / pname
        chome = pdir / "codex-home"
        chome.mkdir(parents=True, exist_ok=True)
        os.chmod(pdir, 0o700)
        os.chmod(chome, 0o700)
        pt = chome / "config.toml"
        pt.write_text(minimal_toml, encoding="utf-8")
        os.chmod(pt, 0o600)
        src_chome = Path(pval["codex_home"]) if pval.get("codex_home") else (src_mc / "profiles" / pname / "codex-home")
        if (src_chome / "auth.json").is_file():
            shutil.copy2(src_chome / "auth.json", chome / "auth.json")
            os.chmod(chome / "auth.json", 0o600)
        new_p = dict(pval)
        new_p["codex_home"] = str(chome)
        out_profiles[pname] = new_p
    out_cfg = dict(raw)
    out_cfg["profiles"] = out_profiles
    dst_cfg = dst_mc / "config.json"
    dst_cfg.write_text(json.dumps(out_cfg, indent=2) + "\n", encoding="utf-8")
    os.chmod(dst_cfg, 0o600)
PY
}

WORKER_BUILD="$STATE/.build/workers/$PACK"
mkdir -p "$WORKER_BUILD"
AUTH_TMP=$(mktemp -d "$WORKER_BUILD/auth.XXXXXX")
chmod 700 "$AUTH_TMP"
STDERR_TMP="$AUTH_TMP/stderr.log"

RUNNER_USED="none"
RC=1

# Primary runner: `claude-da3` wrapper (Opus 5.6 max), staged from CLAUDE_DA3_HOME or ~/.claude-da3.
if command -v claude-da3 >/dev/null 2>&1; then
    rm -f "$OUT_FILE"
    SRC_CLAUDE="${CLAUDE_DA3_HOME:-$HOME/.claude-da3}"
    ISO_AUTH="$AUTH_TMP/claude"
    _stage_auth "$SRC_CLAUDE" "$ISO_AUTH" .credentials.json
    RC=0
    HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" \
        --mode=agent --worker-pack "$PACK" --agent-config-dir "$ISO_AUTH" -- \
        claude-da3 -p \
            --model claude-opus-5-6 \
            --effort max \
            --no-session-persistence \
            --strict-mcp-config \
            --disable-slash-commands \
            --permission-mode bypassPermissions \
            --disallowedTools WebFetch,WebSearch \
        < "$PROMPT_FILE" > "$OUT_FILE" 2>"$STDERR_TMP" || RC=$?
    if [[ $RC -eq 0 && -s "$OUT_FILE" ]] && ! grep -qiE 'hit your limit|rate limit|quota exceeded|credit balance' "$OUT_FILE" "$STDERR_TMP"; then
        RUNNER_USED="claude-da3:opus-5.6-max"
    else
        rm -f "$OUT_FILE"
        RC=1
    fi
fi

# Failover runner: isolated effective-HOME multicodex (Astra 6.3 Ultra).
if [[ $RC -ne 0 ]] && command -v multicodex >/dev/null 2>&1; then
    rm -f "$OUT_FILE"
    ISO_AUTH="$AUTH_TMP/codex"
    ISO_HOME="$AUTH_TMP/mc_home"
    _stage_auth "${CODEX_HOME:-$HOME/.codex}" "$ISO_AUTH" credentials.json auth.json
    _stage_multicodex_home "${MULTICODEX_HOME:-$HOME/multicodex}" "${MULTICODEX_DEFAULT_CODEX_HOME:-$HOME/.codex-da}" "$ISO_HOME"
    RC=0
    HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" \
        --mode=agent --worker-pack "$PACK" --agent-config-dir "$ISO_AUTH" --agent-home "$ISO_HOME" -- \
        multicodex exec --sandbox workspace-write --ephemeral --color never --skip-git-repo-check \
            -C "$PACK_DIR" -o "$OUT_FILE" - < "$PROMPT_FILE" >/dev/null 2>"$STDERR_TMP" || RC=$?
    if [[ $RC -eq 0 && -s "$OUT_FILE" ]]; then
        RUNNER_USED="multicodex:astra-6.3-ultra"
    fi
fi

if [[ $RC -eq 0 && -s "$OUT_FILE" ]]; then
    echo "PHASE1_WORKER_OK slot=$SLOT role=$ROLE pack=$PACK runner=$RUNNER_USED out=$OUT_FILE"
else
    echo "PHASE1_WORKER_FAILED slot=$SLOT role=$ROLE pack=$PACK rc=$RC" >&2
    cat "$STDERR_TMP" >&2 || true
    exit $(( RC != 0 ? RC : 1 ))
fi
