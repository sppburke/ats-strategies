#!/usr/bin/env bash
# Host-controlled research launcher (Slots 1-10 and auxiliary 12-111: 40/40/20 Deeper/Adjacent/Different; Slot 11 reserved for Forensic).
# Confines Stage-1 agent design inside `sandbox.sh --mode=agent --worker-pack <pack>` (isolated
# credential-only dir / isolated effective HOME, Pass 1 only for development agents) and routes Stage-2 real-bar
# studies strictly through host-admitted `sandbox.sh --mode=sweep --worker-pack <pack>` with verified
# code_version, measured disk/memory headroom freeze/thaw, and atomic registry reservation.
#
# Usage:
#   scripts/run_phase1_worker.sh [--phase phase1|phase2|phase3] --slot <1..10|12..111> --pack <pack> [--prompt-file <path>] \
#       [--runner auto|claude|claude-da3|claude-da|multicodex|agy-neon-xhigh] [--dev-train] [--concurrency <N>] [--min-mem-gib <gib>] \
#       [--pass1-only --mechanism <key> --params-json <design> [--unscored] | --validate-frozen] \
#       [--pipeline-version <version>] [--mechanism-family <family>] [--idea-source <source>] [--design-id <id>] \
#       [--component <name>]... [--unlock-cooled --changed-premise <text>] [--unlock-frozen <digest>] [--token-count <n>] \
#       [--study-script registered|<pack_rel_script.py> --mechanism <key> --params-json <design> --hypothesis-family <family>] \
#       [--allow-high-load|--strict-load] [--dry-run]
set -euo pipefail

WS=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)
STATE="${HARNESS_STATE:-/mnt/data/ats-strategies-backtests/2026-12-22-research-harness}"
[[ -n "${HARNESS_STATE:-}" || -d "$STATE" ]] || STATE="$WS"

PHASE=phase1
SLOT=""
PACK=""
PROMPT_FILE=""
STUDY_SCRIPT=""
MECHANISM_KEY=""
PARAMS_JSON="{}"
FAMILY_TAG=""
HYPOTHESIS_FAMILY=""
DELTA_MIN="500"
MAX_RUIN="0.05"
MAX_OUTLAY="5000"
ALLOW_HIGH_LOAD=1
DRY_RUN=0
OUT_FILE=""
AGENT_RUNNER="auto"
DEV_TRAIN=0
VALIDATE_FROZEN=0
FROZEN_OVERRIDE=""
UNSCORED=0
MIN_MEM_GIB=""
CONCURRENCY=1
IDENTITY_ARGS=()
DISCOVERY_ARGS=()
TOKEN_COUNT=""

_require_val() {
    local opt="$1"
    if [[ $# -lt 2 || -z "$2" || "$2" == --* ]]; then
        echo "ERROR: $opt requires a value" >&2
        exit 2
    fi
}

while [[ $# -gt 0 ]]; do
    case "${1%%=*}" in
        --phase|--slot|--pack|--dev-train|--validate-frozen|--concurrency|--min-mem-gib|--token-count|--dry-run) ;;
        *) FROZEN_OVERRIDE="${1%%=*}" ;;
    esac
    case "$1" in
        --phase) _require_val "$1" "${2:-}"; PHASE="$2"; shift 2 ;;
        --phase=*) PHASE="${1#--phase=}"; _require_val --phase "$PHASE"; shift ;;
        --slot) _require_val "$1" "${2:-}"; SLOT="$2"; shift 2 ;;
        --slot=*) SLOT="${1#--slot=}"; _require_val --slot "$SLOT"; shift ;;
        --pack) _require_val "$1" "${2:-}"; PACK="$2"; shift 2 ;;
        --pack=*) PACK="${1#--pack=}"; _require_val --pack "$PACK"; shift ;;
        --prompt-file) _require_val "$1" "${2:-}"; PROMPT_FILE="$2"; shift 2 ;;
        --prompt-file=*) PROMPT_FILE="${1#--prompt-file=}"; _require_val --prompt-file "$PROMPT_FILE"; shift ;;
        --study-script) _require_val "$1" "${2:-}"; STUDY_SCRIPT="$2"; shift 2 ;;
        --study-script=*) STUDY_SCRIPT="${1#--study-script=}"; _require_val --study-script "$STUDY_SCRIPT"; shift ;;
        --mechanism) _require_val "$1" "${2:-}"; MECHANISM_KEY="$2"; shift 2 ;;
        --mechanism=*) MECHANISM_KEY="${1#--mechanism=}"; _require_val --mechanism "$MECHANISM_KEY"; shift ;;
        --params-json) _require_val "$1" "${2:-}"; PARAMS_JSON="$2"; shift 2 ;;
        --params-json=*) PARAMS_JSON="${1#--params-json=}"; _require_val --params-json "$PARAMS_JSON"; shift ;;
        --pipeline-version|--mechanism-family|--idea-source|--design-id)
            _require_val "$1" "${2:-}"; IDENTITY_ARGS+=("$1" "$2"); shift 2 ;;
        --component|--changed-premise|--unlock-frozen)
            _require_val "$1" "${2:-}"; DISCOVERY_ARGS+=("$1" "$2"); shift 2 ;;
        --token-count) _require_val "$1" "${2:-}"; TOKEN_COUNT="$2"; shift 2 ;;
        --pipeline-version=*|--mechanism-family=*|--idea-source=*|--design-id=*|--component=*|--changed-premise=*|--unlock-frozen=*|--token-count=*)
            opt="${1%%=*}"; value="${1#*=}"; shift; set -- "$opt" "$value" "$@" ;;
        --unlock-cooled) DISCOVERY_ARGS+=("$1"); shift ;;
        --family-tag) _require_val "$1" "${2:-}"; FAMILY_TAG="$2"; shift 2 ;;
        --family-tag=*) FAMILY_TAG="${1#--family-tag=}"; _require_val --family-tag "$FAMILY_TAG"; shift ;;
        --hypothesis-family) _require_val "$1" "${2:-}"; HYPOTHESIS_FAMILY="$2"; shift 2 ;;
        --hypothesis-family=*) HYPOTHESIS_FAMILY="${1#--hypothesis-family=}"; _require_val --hypothesis-family "$HYPOTHESIS_FAMILY"; shift ;;
        --delta-min) _require_val "$1" "${2:-}"; DELTA_MIN="$2"; shift 2 ;;
        --delta-min=*) DELTA_MIN="${1#--delta-min=}"; _require_val --delta-min "$DELTA_MIN"; shift ;;
        --max-ruin) _require_val "$1" "${2:-}"; MAX_RUIN="$2"; shift 2 ;;
        --max-ruin=*) MAX_RUIN="${1#--max-ruin=}"; _require_val --max-ruin "$MAX_RUIN"; shift ;;
        --max-outlay) _require_val "$1" "${2:-}"; MAX_OUTLAY="$2"; shift 2 ;;
        --max-outlay=*) MAX_OUTLAY="${1#--max-outlay=}"; _require_val --max-outlay "$MAX_OUTLAY"; shift ;;
        --out) _require_val "$1" "${2:-}"; OUT_FILE="$2"; shift 2 ;;
        --out=*) OUT_FILE="${1#--out=}"; _require_val --out "$OUT_FILE"; shift ;;
        --runner) _require_val "$1" "${2:-}"; AGENT_RUNNER="$2"; shift 2 ;;
        --runner=*) AGENT_RUNNER="${1#--runner=}"; _require_val --runner "$AGENT_RUNNER"; shift ;;
        --dev-train|--pass1-only) DEV_TRAIN=1; shift ;;
        --validate-frozen) DEV_TRAIN=1; VALIDATE_FROZEN=1; shift ;;
        --unscored) UNSCORED=1; shift ;;
        --concurrency) _require_val "$1" "${2:-}"; CONCURRENCY="$2"; shift 2 ;;
        --concurrency=*) CONCURRENCY="${1#--concurrency=}"; _require_val --concurrency "$CONCURRENCY"; shift ;;
        --min-mem-gib) [[ $# -ge 2 && -n "${2:-}" && "${2:-}" != --* ]] || { echo "ERROR: --min-mem-gib requires a positive finite number" >&2; exit 2; }; MIN_MEM_GIB="$2"; shift 2 ;;
        --min-mem-gib=*) MIN_MEM_GIB="${1#--min-mem-gib=}"; [[ -n "$MIN_MEM_GIB" && "$MIN_MEM_GIB" != --* ]] || { echo "ERROR: --min-mem-gib requires a positive finite number" >&2; exit 2; }; shift ;;
        --allow-high-load) ALLOW_HIGH_LOAD=1; shift ;;
        --strict-load) ALLOW_HIGH_LOAD=0; shift ;;
        --dry-run) DRY_RUN=1; shift ;;
        *) echo "ERROR: unknown arg '$1'" >&2; exit 2 ;;
    esac
done

RUNNER=harness.prop_bridge.run_prop_study
case "$PHASE" in
    phase1)
        MISSION="Phase 1 only. LucidPro \$50,000 (lucid, 5 slots) on MNQ only. No ES/RTY features. Compare against unchanged FastEval50K v48 + FastFunded50K v9 and no_trade."
        MISSION+=" Locked Phase 1 packs use --study-script registered after private batch grading. The host builds the design with harness.lucid_bridge.build_phase1_reservation_payload and runs harness.lucid_bridge.run_phase1_lucid_study."
        ;;
    phase2)
        MISSION='Phase 2 only. MNQ only, no ES/RTY features. Select BoxcarPrime (boxcar, 5 slots), LucidPro + BoxcarPrime (combined, 10 slots) or MyFundedFutures Rapid EOD (mffu, 3 slots). The same arm must beat the unchanged firm incumbent and no_trade.'
        ;;
    phase3)
        MISSION='Phase 3 only. Standalone MES or MGC against no_trade on LucidPro (lucid), BoxcarPrime (boxcar) or MyFundedFutures (mffu). Use MNQ only for mandatory trading-date-aligned diversification diagnostics. MES partial confirmation and MGC single-feed coverage block actionable CHANGE.'
        ;;
    *) echo "ERROR: --phase must be phase1, phase2 or phase3" >&2; exit 2 ;;
esac

case "$AGENT_RUNNER" in
    auto|claude|claude-da3|claude-da|multicodex|agy-neon-xhigh) ;;
    *) echo "ERROR: --runner must be auto, claude, claude-da3, claude-da, multicodex or agy-neon-xhigh (got '$AGENT_RUNNER')" >&2; exit 2 ;;
esac

if [[ -n "$STUDY_SCRIPT" && "$AGENT_RUNNER" != "auto" ]]; then
    echo "ERROR: --runner cannot be set with --study-script" >&2
    exit 2
fi
if (( DEV_TRAIN == 1 )) && [[ -n "$STUDY_SCRIPT" || "$PHASE" != "phase1" ]]; then
    echo "ERROR: --dev-train requires Stage-1 --phase phase1 without --study-script" >&2
    exit 2
fi
if (( VALIDATE_FROZEN )); then
    if [[ -n "$FROZEN_OVERRIDE" ]]; then
        echo "ERROR: --validate-frozen only admits the frozen host evaluation (unexpected $FROZEN_OVERRIDE)" >&2
        exit 2
    fi
elif (( DEV_TRAIN )); then
    if [[ -z "$MECHANISM_KEY" ]]; then
        echo "ERROR: --dev-train discovery requires --mechanism and --params-json" >&2
        exit 2
    fi
elif (( UNSCORED || ${#IDENTITY_ARGS[@]} || ${#DISCOVERY_ARGS[@]} )) || [[ -n "$TOKEN_COUNT" ]]; then
    echo "ERROR: --unscored or dispatch metadata requires --dev-train" >&2
    exit 2
fi
if [[ -n "$TOKEN_COUNT" && ! "$TOKEN_COUNT" =~ ^[0-9]+$ ]]; then
    echo "ERROR: --token-count must be a non-negative integer" >&2
    exit 2
fi

if [[ ! "$CONCURRENCY" =~ ^[1-9][0-9]*$ ]]; then
    echo "ERROR: --concurrency must be a positive integer (got '$CONCURRENCY')" >&2
    exit 2
fi
export HARNESS_AGENT_CONCURRENCY="$CONCURRENCY"
if (( CONCURRENCY == 1 )); then
    CONCURRENCY_MODE="FLAGSHIP_DEEP_1X (90m, 8 cores, 12G RAM) for deep structural work on one primary arm, maximum two."
elif (( CONCURRENCY <= 5 )); then
    CONCURRENCY_MODE="ORTHOGONAL_PILLAR_WAVE_${CONCURRENCY}X (45m, 4 cores, 8G RAM) for one strictly orthogonal mechanism."
else
    CONCURRENCY_MODE="FAST_SCOUT_SWARM_${CONCURRENCY}X (30m, 2 cores, 6G RAM) for one sharply defined mechanism. Require t >= 3.0, clock invariance and delay resistance before requesting validation."
fi

if [[ -n "$MIN_MEM_GIB" ]]; then
    python3 -B - "$MIN_MEM_GIB" <<'PY'
import math, sys
raw = sys.argv[1]
try:
    val = float(raw)
except ValueError:
    print(f"ERROR: --min-mem-gib must be a positive finite float (got {raw!r})", file=sys.stderr)
    sys.exit(2)
if not math.isfinite(val) or val <= 0.0:
    print(f"ERROR: --min-mem-gib must be a positive finite float (got {raw!r})", file=sys.stderr)
    sys.exit(2)
PY
fi

if [[ "$SLOT" == "11" ]]; then
    echo "ERROR: --slot 11 is reserved for continuous Forensic (use 1..10 or 12..111)" >&2
    exit 2
fi
if [[ ! "$SLOT" =~ ^([1-9]|10|1[2-9]|[2-9][0-9]|10[0-9]|11[01])$ ]]; then
    echo "ERROR: --slot must be 1..10 or 12..111 (Slot 11 is reserved for continuous Forensic)" >&2
    exit 2
fi
if [[ ! "$PACK" =~ ^[a-z0-9][a-z0-9_-]{0,63}$ ]]; then
    echo "ERROR: invalid --pack '$PACK'" >&2
    exit 2
fi

SLOT_MOD=$(( SLOT <= 10 ? SLOT : ((SLOT - 12) % 10) + 1 ))
if (( SLOT_MOD <= 4 )); then
    ROLE="DEEPER"
    ROLE_BRIEF="Investigate structural improvements to sizing, funded payout policy or fleet coordination under the chosen contract. Never reopen inner-rule micro-tweaks, account grids or Q2."
elif (( SLOT_MOD <= 8 )); then
    ROLE="ADJACENT"
    ROLE_BRIEF="Design slippage-resilient single-instrument intraday entries or exits. Respect the instrument calendar and firm limits. No SPD-011 passive breakout limit orders."
else
    ROLE="DIFFERENT"
    ROLE_BRIEF="Investigate independent non-VORB/non-VBreak2 mechanisms. Measure trade-day overlap, joint downside and incremental bank-settled net payouts per day."
fi

PACK_DIR="$WS/packs/$PACK"
TMP_PROMPT=""
AUTH_TMP=""
ATTEMPT_ARGS=()
cleanup() {
    local rc=$? wall
    trap '' INT TERM
    if [[ -n "$TMP_PROMPT" ]]; then rm -f "$TMP_PROMPT"; fi
    if [[ -n "$AUTH_TMP" && -f "$AUTH_TMP/recorded" ]]; then ATTEMPT_ARGS=(); fi
    if [[ -n "$AUTH_TMP" ]]; then rm -rf "$AUTH_TMP"; fi
    if (( ${#ATTEMPT_ARGS[@]} )); then
        wall=$(python3 -B -P -c 'import sys,time; print(time.monotonic() - float(sys.argv[1]))' "$START_TIME")
        PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" OPENBLAS_NUM_THREADS=1 python3 -B -P -m harness.phase1_frontier \
            attempt "$PACK_DIR" "${ATTEMPT_ARGS[@]}" --wall-seconds "$wall" --exit-code "$rc" </dev/null
    fi
}
trap cleanup EXIT
if (( DEV_TRAIN && ! DRY_RUN )); then
    START_TIME=$(python3 -B -P -c 'import time; print(time.monotonic())')
    # Frontier timestamps have second precision. Bind starts between records even on a busy host.
    FRONTIER="$STATE/registry/phase1_frontier.jsonl"
    DISPATCH_INDEX=0
    [[ ! -f "$FRONTIER" ]] || DISPATCH_INDEX=$(wc -l < "$FRONTIER")
    ATTEMPT_ID=$(< /proc/sys/kernel/random/uuid)
    ATTEMPT_ARGS=(--attempt-id "$ATTEMPT_ID" --dispatch-index "$DISPATCH_INDEX")
    if (( VALIDATE_FROZEN )); then
        ATTEMPT_ARGS+=(--validation)
    else
        IDENTITY_ARGS+=(--mechanism "$MECHANISM_KEY" --params-json "$PARAMS_JSON")
        ATTEMPT_ARGS+=("${IDENTITY_ARGS[@]}")
        (( UNSCORED )) && ATTEMPT_ARGS+=(--unscored)
    fi
    [[ -z "$TOKEN_COUNT" ]] || ATTEMPT_ARGS+=(--token-count "$TOKEN_COUNT")
fi

if (( DEV_TRAIN && ! VALIDATE_FROZEN )) && [[ "$PARAMS_JSON" == "{}" ]]; then
    echo "ERROR: --dev-train discovery requires --mechanism and --params-json" >&2
    exit 48
fi
if [[ -n "$PROMPT_FILE" && ! -f "$PROMPT_FILE" ]]; then
    echo "ERROR: missing prompt file $PROMPT_FILE" >&2
    exit 2
fi
if [[ -n "$PROMPT_FILE" ]]; then
    PROMPT_FILE=$(realpath -e -- "$PROMPT_FILE")
    # A pack's reports and ledger can include later passes even when discovery created them.
    case "$PROMPT_FILE" in
        "$WS"/README.md|*/research-harness/README.md|*/DEV_TRAIN_PRIORS.md|*/HANDOFF_TO_LIVE_OPS.md|\
        */study_report.md|*/V1_DECISION_REPORT.md|*/packs/*/RESULT.md|*/ledger/trials.jsonl|*/reports/*|\
        */DEV_ADMISSION_RECEIPT*|*/DEV_REJECTED*|*/REGISTRATION*|*/FREEZE_TRANSITION*|\
        */execution_physics*|*/deployment/*|*/private_exam/*|*/registry/phase1_frontier.jsonl|\
        */archive/*|*/fixtures/*)
            echo "ERROR: validation and private registry files cannot supply development prompts" >&2
            exit 48 ;;
    esac
fi

SPEC_JSON=""
if [[ -n "$STUDY_SCRIPT" ]]; then
    if [[ "$PHASE" == phase1 && "$STUDY_SCRIPT" == registered ]]; then
        # Check the private grade on the host before creating any pack or reserving a study.
        export PYTHONPATH="$WS/src:$WS"
        HARNESS_STATE="$STATE" python3 -B - "$PACK_DIR" "$PARAMS_JSON" <<'PY'
import json, sys
from harness.lucid_bridge import verify_phase1_dispatch
verify_phase1_dispatch(sys.argv[1], json.loads(sys.argv[2]))
PY
        STUDY_CMD=(python3 -B -c 'from harness.lucid_bridge import run_registered_phase1; run_registered_phase1()')
    else
        if [[ "$PHASE" == phase1 && -e "$PACK_DIR/DEV_ADMISSION_RECEIPT.json" ]]; then
            echo "ERROR: locked Phase-1 packs require --study-script registered" >&2
            exit 2
        fi
        STUDY_PATH="$PACK_DIR/$STUDY_SCRIPT"
        [[ -f "$STUDY_PATH" ]] || { echo "ERROR: missing study script $STUDY_PATH" >&2; exit 2; }
        STUDY_CMD=(python3 -B "$STUDY_PATH")
    fi
    [[ -n "$MECHANISM_KEY" ]] || { echo "ERROR: --study-script requires --mechanism <key> for atomic registry reservation" >&2; exit 2; }
    SPEC_JSON=$(python3 -B - --phase "$PHASE" "$MECHANISM_KEY" "$PARAMS_JSON" "$PACK" "$DELTA_MIN" "$MAX_RUIN" "$MAX_OUTLAY" "$FAMILY_TAG" "$HYPOTHESIS_FAMILY" "$SLOT" "$PACK_DIR/ledger/trials.jsonl" <<'PY'
import json, math, sys

phase, mkey, pjson, pack, dmin, mruin, mout, ftag, family, slot, lpath = sys.argv[2:]
if not mkey.strip():
    print("ERROR: --mechanism must not be blank", file=sys.stderr)
    sys.exit(2)
try:
    params = json.loads(pjson)
    dmin_f, mruin_f, mout_f = float(dmin), float(mruin), float(mout)
except (json.JSONDecodeError, ValueError, TypeError) as exc:
    print(f"ERROR: invalid Stage-2 study arguments: {exc}", file=sys.stderr)
    sys.exit(2)
if not (math.isfinite(dmin_f) and dmin_f > 0.0):
    print("ERROR: --delta-min must be a positive finite number", file=sys.stderr)
    sys.exit(2)
if not (math.isfinite(mruin_f) and 0.0 < mruin_f <= 1.0):
    print("ERROR: --max-ruin must be in (0, 1]", file=sys.stderr)
    sys.exit(2)
if not (math.isfinite(mout_f) and mout_f > 0.0):
    print("ERROR: --max-outlay must be a positive finite number", file=sys.stderr)
    sys.exit(2)
print(json.dumps({
    "phase": phase,
    "mechanism_key": mkey,
    "params": params,
    "pack_id": pack,
    "delta_min": dmin_f,
    "max_ruin_prob": mruin_f,
    "max_outlay": mout_f,
    "family_tag": ftag or None,
    "hypothesis_family": family or None,
    "slot": int(slot),
    "pack_ledger_path": lpath,
}))
PY
    )
fi

OUT_FILE="${OUT_FILE:-$PACK_DIR/reports/worker_slot${SLOT}_latest.md}"
if (( DRY_RUN == 0 && ! VALIDATE_FROZEN )) && [[ -z "$STUDY_SCRIPT" ]]; then
    if (( DEV_TRAIN )) && [[ -e "$OUT_FILE" || -L "$OUT_FILE" ]] &&
        [[ "$(realpath -m -- "$OUT_FILE")" == "$PACK_DIR"/* || -L "$OUT_FILE" ]]; then
        echo "ERROR: Clean discovery requires a new output file" >&2
        exit 47
    fi
    rm -f "$OUT_FILE"
fi

mkdir -p "$PACK_DIR" "$PACK_DIR/ledger" "$PACK_DIR/reports"

# The development sandbox verifies the registry and active pass together under its resource cap.
if (( ! DEV_TRAIN )); then
    PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B -m harness.registry --phase "$PHASE" init >/dev/null
fi

# Stage 2 only mode: host verifies committed code_version, reserves atomically in Phase1Registry,
# enforces assigned study_s, runs --mode=sweep (which revalidates code_version post-lock), and finalizes reservation.
if [[ -n "$STUDY_SCRIPT" ]]; then
    CODE_VER=$(PYTHONPATH="$WS/src" HARNESS_STATE="$STATE" python3 -B -c '
from harness import studies
v = studies.code_version()
if "+uncommitted" in v or not v or v == "unknown":
    raise SystemExit(f"REFUSED_UNCOMMITTED_CODE: {v}")
print(v)
' --phase "$PHASE")
    SWEEP_FLAGS=(--mode=sweep --phase "$PHASE" --worker-pack "$PACK" --code-version "$CODE_VER")
    (( ALLOW_HIGH_LOAD == 1 )) && SWEEP_FLAGS+=(--allow-high-load)
    if (( DRY_RUN == 1 )); then
        echo "DRY_RUN STAGE2: mechanism=$MECHANISM_KEY sandbox.sh ${SWEEP_FLAGS[*]} -- ${STUDY_CMD[*]}"
        exit 0
    fi
    if [[ -n "$MIN_MEM_GIB" ]]; then
        export HARNESS_MIN_MEM_AVAIL_GIB="$MIN_MEM_GIB"
    fi
    exec env HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" "${SWEEP_FLAGS[@]}" --reserve-spec "$SPEC_JSON" -- "${STUDY_CMD[@]}"
fi

export HARNESS_AGENT_MIN_MEM_GIB="${MIN_MEM_GIB:-${HARNESS_AGENT_MIN_MEM_GIB:-8}}"

AGENT_SB_FLAGS=(--mode=agent --phase "$PHASE" --worker-pack "$PACK")
if (( DEV_TRAIN && ! DRY_RUN )); then
    AGENT_SB_FLAGS+=(--attempt-id "$ATTEMPT_ID")
fi
if (( VALIDATE_FROZEN )); then
    if (( DRY_RUN )); then
        echo "DRY_RUN STAGE1: phase=$PHASE pack=$PACK frozen validation"
        exit 0
    fi
    HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" "${AGENT_SB_FLAGS[@]}" --dev-train -- \
        python3 -B -m harness.research_lab
    exit 0
fi

# Stage 1 discovery. Keep the pass contract ahead of every operator prompt.
if (( DEV_TRAIN )) || [[ -z "$PROMPT_FILE" ]]; then
    TMP_PROMPT=$(mktemp "/tmp/ats_${PHASE}_slot${SLOT}.XXXXXX.md")
    if (( DEV_TRAIN )); then
        AGENT_SB_FLAGS+=(--dev-train --pass1-only "${IDENTITY_ARGS[@]}" "${DISCOVERY_ARGS[@]}")
        (( UNSCORED )) && AGENT_SB_FLAGS+=(--unscored)
        cat > "$TMP_PROMPT" <<EOF
# Phase 1 research contract — Pass 1 only through 2021-12-31
Slot $SLOT ($ROLE), pack $PACK. $CONCURRENCY_MODE
Improve strategy entries, exits, or signals for LucidPro \$50,000 (DLL_OFF) MNQ. Keep lucid_phase1_policy() fixed. No private exam, holdout, measured friction, deployment, or account-policy tuning.
Use modify_native_events to change native trades. Keep generate_events for generic additions. Record both +/-15% single-axis neighbors against stock and no trade on both development feeds for a single-arm registration.
Your claimed mechanism is $MECHANISM_KEY. Stay within its registered inputs and components ($PARAMS_JSON).
Read $WS/packs/DEV_TRAIN_PASS1_PRIORS.md and $WS/PLAYBOOK.md first. Before coding, query the verified pre-2022 snapshot with python3 -B $WS/scripts/query_papers_ro.py query --query "<topic>" --top-k 8. Record citations, mechanism, counterparty, non-overlap and falsifier in HYPOTHESIS.md.
Use harness.data.load_unadj_train(), load_nt_backadj_train(), verified development context and harness.research_lab only through 2021-12-31. Test parameter neighbors, clock shifts, delay, and causality before requesting a freeze. Write RESULT.md with the actual evidence, including failures.
EOF
        if (( UNSCORED )); then
            echo "Explicit unscored work only. Do not score candidates or request a freeze." >> "$TMP_PROMPT"
        else
            cat >> "$TMP_PROMPT" <<EOF
Use harness.research_lab.scout_pass1 with the complete param_grid, retaining rejected arms for joint verification. Use harness.pass1_components where applicable. Preregister every scored trial in ledger/trials.jsonl under HARNESS_CLAIM_ID or that value followed by a hyphen and label. Keep the same arm names and parameters on retries. Use registry.PRIOR_MNQ_TRIALS for incumbent descendants and {} only for verified independent families. Close every trial and record at least one new terminal result.
To request host screening, write strategy.py and reports/FREEZE.json with the full param_grid, selected arms, mode, eval_mode, kill_rule="all_dev_gates" and settings={}. Include settings.eval_risk_scale_bps matching EVAL_RISK_SCALE_BPS if exported and settings.hypothesis_family for verified independent ancestry. The host checks both feeds before freezing and running one immutable Pass 2 evaluation. Do not open validation, register a winner, or change the design after requesting screening.
EOF
        fi
        if [[ -n "$PROMPT_FILE" ]]; then
            printf '\n## Additional instructions within this contract\n' >> "$TMP_PROMPT"
            cat "$PROMPT_FILE" >> "$TMP_PROMPT"
        fi
    else
        cat > "$TMP_PROMPT" <<EOF
# $PHASE Research Worker — Slot $SLOT ($ROLE) | Pack: $PACK

**Owner mission** — $MISSION Phase 4, holdout access and deployment remain locked.
**Slot Role ($ROLE):** $ROLE_BRIEF

## Mandatory Workflow Inside Your Confined Workspace
1. Query the read-only 14,214-paper local library first (fast, immutable SQLite):
   - \`python3 -B $WS/scripts/query_papers_ro.py query --query "<your mechanism query>" --top-k 8\`
   - \`python3 -B $WS/scripts/query_papers_ro.py research-brief --query "<your topic>" --top-k 12\`
2. Read the mounted registries in \`$STATE/registry/\` and outcome-blind \`$STATE/inputs/execution_physics.json\`. Avoid closed families and tested cells. Preregister hypothesis_family. Each mechanism keeps its family and shares that family's study counter across phases, including transfers. Use >= 113,231 prior trials for mnq_incumbent. Only a genuinely new independent mechanism may start a distinct family, with zero prior trials even on retries.
3. Author inside \`$PACK_DIR/\`:
   - \`HYPOTHESIS.md\` (mechanism, who takes the other side, literature citations, <= 2 monotonic params / <= 4 actable arms, preregistered \`delta_min\`, \`max_ruin_prob\`, \`max_outlay\`, falsifier);
   - \`strategy.py\` (causal \`generate_events(grid, instrument, params)\` returning \`GENERIC_EVENT_COLUMNS\` with whole-tick \`stop_ticks >= 1\`. Both scheduled and actual exits must respect session end, firm flat time and news blackouts. Never transfer measured MNQ slippage to another instrument);
   - \`run_study.py\` calling \`$RUNNER\`. For new reservations use \`build_prop_reservation_payload\` and pass primary_grid=None for host-bound feeds. Rank after-tax bank-settled payouts per day and year. Apply risk and cost gates, B >= max(1000, 10*s*(s+1)), blocks 21 and 63, and unrounded adjusted p <= 0.10/(s*(s+1)). Preserve adverse verdicts. Incomplete news or feed coverage and exploratory transfers block actionable CHANGE.
4. Verify your strategy on **synthetic bars** inside your workspace (causality on every feed including truncation and a peeking negative test, six hand-worked trades, relative_half_edge=False for back-adjusted prices). The host admits real-bar execution separately after code review and commit.
5. Output a concise summary of your hypothesis, literature citations, synthetic verification, and exact \`run_study.py\` path.
EOF
    fi
    PROMPT_FILE="$TMP_PROMPT"
fi

if (( DRY_RUN == 1 )); then
    echo "DRY_RUN STAGE1: phase=$PHASE slot=$SLOT role=$ROLE pack=$PACK runner=$RUNNER agent_runner=$AGENT_RUNNER dev_train=$DEV_TRAIN concurrency=$CONCURRENCY prompt=$PROMPT_FILE out=$OUT_FILE"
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

    python3 -B - --phase "$PHASE" "$src_mc" "$src_def" "$iso_home" <<'PY'
import json, os, shutil, sys
from pathlib import Path

src_mc, src_def, iso_home = map(Path, sys.argv[3:])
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
if (( DEV_TRAIN )); then
    # A refused claim can close its receipt in the already-loaded host interpreter.
    export HARNESS_DISPATCH_PATH="$AUTH_TMP/dispatch"
    printf '%s\0' "$START_TIME" "${ATTEMPT_ARGS[@]}" > "$HARNESS_DISPATCH_PATH"
fi

_is_sandbox_admission_refusal() {
    local rc="$1"
    local err_file="$2"
    [[ -f "$err_file" ]] || return 1
    case "$rc" in
        2) grep -qE '^ERROR: HARNESS_(MIN_MEM_AVAIL_GIB|MIN_DISK_FREE_GIB|HEADROOM_POLL_SEC) ' "$err_file" ;;
        42) grep -qE '^BLOCKED_DISK_(CAP|HEADROOM):' "$err_file" ;;
        46) grep -qE '^BLOCKED_MEMORY_HEADROOM:' "$err_file" ;;
        *) return 1 ;;
    esac
}

RUNNER_USED="none"
RC=1

# Primary (`auto` -> `claude-da3`) or explicit (`claude` / `claude-da3` / `claude-da`) Claude runner (Opus 5.6 max).
CLAUDE_BIN=""
SRC_CLAUDE=""
if [[ "$AGENT_RUNNER" == "auto" || "$AGENT_RUNNER" == "claude-da3" ]]; then
    CLAUDE_BIN="claude-da3"
    SRC_CLAUDE="${CLAUDE_DA3_HOME:-$HOME/.claude-da3}"
elif [[ "$AGENT_RUNNER" == "claude-da" ]]; then
    CLAUDE_BIN="claude-da"
    SRC_CLAUDE="${CLAUDE_DA_HOME:-$HOME/.claude-da}"
elif [[ "$AGENT_RUNNER" == "claude" ]]; then
    CLAUDE_BIN="claude"
    SRC_CLAUDE="${CLAUDE_HOME:-$HOME/.claude}"
fi
if [[ -n "$CLAUDE_BIN" ]]; then
    if ! command -v "$CLAUDE_BIN" >/dev/null 2>&1; then
        [[ "$AGENT_RUNNER" == "$CLAUDE_BIN" ]] && echo "ERROR: $CLAUDE_BIN binary not found in PATH" >"$STDERR_TMP"
    else
        ISO_AUTH="$AUTH_TMP/claude"
        _stage_auth "$SRC_CLAUDE" "$ISO_AUTH" .credentials.json
        RC=0
        HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" \
            "${AGENT_SB_FLAGS[@]}" --agent-config-dir "$ISO_AUTH" -- \
            "$CLAUDE_BIN" -p \
                --model claude-opus-5-6 \
                --effort max \
                --no-session-persistence \
                --strict-mcp-config \
                --disable-slash-commands \
                --permission-mode bypassPermissions \
                --disallowedTools WebFetch,WebSearch \
            < "$PROMPT_FILE" > "$AUTH_TMP/stdout" 2>"$STDERR_TMP" || RC=$?
        if _is_sandbox_admission_refusal "$RC" "$STDERR_TMP"; then
            cat "$STDERR_TMP" >&2 || true
            exit "$RC"
        fi
        if [[ $RC -eq 0 && -s "$AUTH_TMP/stdout" ]] && ! grep -qiE 'hit your limit|rate limit|quota exceeded|credit balance' "$AUTH_TMP/stdout" "$STDERR_TMP"; then
            mv "$AUTH_TMP/stdout" "$OUT_FILE"
            RUNNER_USED="${CLAUDE_BIN}:opus-5.6-max"
        else
            [[ $RC -eq 0 ]] && RC=1
            # A spent claim may not be replayed under a second provider.
            if (( DEV_TRAIN )); then
                cat "$STDERR_TMP" >&2
                exit "$RC"
            fi
        fi
    fi
fi

# Failover or explicit runner: isolated effective-HOME multicodex (Astra 6.3 Ultra).
if [[ "$AGENT_RUNNER" == "multicodex" || ( "$AGENT_RUNNER" == "auto" && $RC -ne 0 ) ]] && command -v multicodex >/dev/null 2>&1; then
    ISO_AUTH="$AUTH_TMP/codex"
    ISO_HOME="$AUTH_TMP/mc_home"
    _stage_auth "${CODEX_HOME:-$HOME/.codex}" "$ISO_AUTH" credentials.json auth.json
    _stage_multicodex_home "${MULTICODEX_HOME:-$HOME/multicodex}" "${MULTICODEX_DEFAULT_CODEX_HOME:-$HOME/.codex-da}" "$ISO_HOME"
    RC=0
    HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" \
        "${AGENT_SB_FLAGS[@]}" --agent-config-dir "$ISO_AUTH" --agent-home "$ISO_HOME" -- \
        multicodex exec --sandbox workspace-write --ephemeral --color never --skip-git-repo-check \
            -C "$PACK_DIR" -o "$OUT_FILE" - < "$PROMPT_FILE" >/dev/null 2>"$STDERR_TMP" || RC=$?
    if _is_sandbox_admission_refusal "$RC" "$STDERR_TMP"; then
        rm -f "$OUT_FILE"
        cat "$STDERR_TMP" >&2 || true
        exit "$RC"
    fi
    if [[ $RC -eq 0 && -s "$OUT_FILE" ]]; then
        RUNNER_USED="multicodex:astra-6.3-ultra"
    else
        rm -f "$OUT_FILE"
        [[ $RC -eq 0 ]] && RC=1
    fi
fi

# Explicit auxiliary runner: embedded-server Antigravity Gemini Neon Extra-High over native stream-json stdin.
if [[ "$AGENT_RUNNER" == "agy-neon-xhigh" ]]; then
    ISO_HOME="$AUTH_TMP/agy_home"
    SRC_AGY="${AGY_HOME:-$HOME/.gemini/antigravity-cli}"
    if ! command -v agy >/dev/null 2>&1; then
        echo "ERROR: agy binary not found in PATH" >"$STDERR_TMP"
        RC=1
    elif [[ ! -f "$SRC_AGY/antigravity-oauth-token" ]]; then
        echo "ERROR: missing antigravity-oauth-token in $SRC_AGY" >"$STDERR_TMP"
        RC=1
    else
        mkdir -p "$ISO_HOME/.gemini"
        chmod 700 "$ISO_HOME" "$ISO_HOME/.gemini"
        _stage_auth "$SRC_AGY" "$ISO_HOME/.gemini/antigravity-cli" antigravity-oauth-token installation_id
        AGY_IN="$AUTH_TMP/agy_in.jsonl"
        AGY_OUT="$AUTH_TMP/agy_out.jsonl"
        python3 -B - "$PROMPT_FILE" "$AGY_IN" <<'PY'
import json, os, sys
from pathlib import Path

prompt_path, out_path = Path(sys.argv[1]), Path(sys.argv[2])
payload = {"event": "user", "message": {"content": prompt_path.read_text(encoding="utf-8")}}
out_path.write_text(json.dumps(payload, ensure_ascii=False) + "\n", encoding="utf-8")
os.chmod(out_path, 0o600)
PY
        RC=0
        HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" \
            "${AGENT_SB_FLAGS[@]}" --agent-home "$ISO_HOME" -- \
            agy --no-server -p "" --input-format stream-json --output-format stream-json \
                --model gemini-4-neon-xhigh --effort xhigh --mode auto \
                --dangerously-skip-permissions --disable-slash-commands \
            < "$AGY_IN" > "$AGY_OUT" 2>"$STDERR_TMP" || RC=$?
        if _is_sandbox_admission_refusal "$RC" "$STDERR_TMP"; then
            rm -f "$OUT_FILE"
            cat "$STDERR_TMP" >&2 || true
            exit "$RC"
        fi
        if [[ $RC -eq 0 && -s "$AGY_OUT" ]]; then
            PARSE_RC=0
            python3 -B - "$AGY_OUT" "$OUT_FILE" "$STDERR_TMP" <<'PY' || PARSE_RC=$?
import json, re, sys
from pathlib import Path

out_jsonl, report_path, stderr_path = map(Path, sys.argv[1:4])
quota_re = re.compile(
    r"hit your limit|rate[-_ ]?limit|quota.{0,24}(?:exceeded|exhausted)"
    r"|(?:exceeded|exhausted).{0,24}quota|resource[-_ ]?exhausted|too many requests"
    r"|credit balance|(?:five|5)[- ]?hour limit",
    re.I,
)
lines = [ln.strip() for ln in out_jsonl.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
if not lines:
    raise SystemExit(1)
try:
    last_obj = json.loads(lines[-1])
except json.JSONDecodeError:
    raise SystemExit(1)
if not isinstance(last_obj, dict) or last_obj.get("event") != "result" or not isinstance(last_obj.get("result"), dict):
    raise SystemExit(1)
result_obj = last_obj["result"]
if result_obj.get("status") != "SUCCESS":
    raise SystemExit(1)
resp = result_obj.get("response")
err = result_obj.get("error") or ""
stderr_txt = stderr_path.read_text(encoding="utf-8", errors="replace") if stderr_path.is_file() else ""
if not isinstance(resp, str) or not resp.strip():
    raise SystemExit(1)
if quota_re.search(resp) or quota_re.search(str(err)) or quota_re.search(stderr_txt):
    raise SystemExit(1)
report_path.write_text(resp, encoding="utf-8")
PY
            if [[ $PARSE_RC -eq 0 && -s "$OUT_FILE" ]]; then
                RUNNER_USED="agy:gemini-4-neon-xhigh"
            else
                rm -f "$OUT_FILE"
                RC=1
            fi
        else
            rm -f "$OUT_FILE"
            [[ $RC -eq 0 ]] && RC=1
        fi
    fi
fi

if [[ $RC -eq 0 && -s "$OUT_FILE" ]]; then
    if (( DEV_TRAIN && ! UNSCORED )) && [[ -f "$PACK_DIR/reports/FREEZE.json" ]]; then
        HARNESS_STATE="$STATE" "$WS/scripts/sandbox.sh" --mode=agent --phase phase1 --worker-pack "$PACK" \
            --dev-train --pass1-only -- python3 -B -m harness.research_lab --screen-pass1
    fi
    echo "${PHASE^^}_WORKER_OK slot=$SLOT role=$ROLE pack=$PACK runner=$RUNNER_USED out=$OUT_FILE"
else
    echo "${PHASE^^}_WORKER_FAILED slot=$SLOT role=$ROLE pack=$PACK rc=$RC" >&2
    cat "$STDERR_TMP" >&2 || true
    exit $(( RC != 0 ? RC : 1 ))
fi
