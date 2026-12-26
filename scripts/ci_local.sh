#!/usr/bin/env bash
# Unified 1-to-1 local and GitHub Actions CI runner for ats-strategies.
# Always run and pass locally before every push so GitHub Actions credits are never wasted.
#
# Usage:
#   bash scripts/ci_local.sh [--scope auto|contracts|archive|harness|all] [--ci] [--no-contracts]
#                            [--serial] [--print-scopes] [--base origin/main] [--head HEAD]
set -euo pipefail

REPO_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$REPO_ROOT"

SCOPE="auto"
CI_MODE=0
NO_CONTRACTS=0
SERIAL=0
PRINT_SCOPES=0
BASE_REF="origin/main"
HEAD_REF="HEAD"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope) SCOPE="${2:?missing scope}"; shift 2 ;;
    --ci) CI_MODE=1; shift ;;
    --no-contracts) NO_CONTRACTS=1; shift ;;
    --serial) SERIAL=1; shift ;;
    --print-scopes) PRINT_SCOPES=1; shift ;;
    --base) BASE_REF="${2:?missing base ref}"; shift 2 ;;
    --head) HEAD_REF="${2:?missing head ref}"; shift 2 ;;
    -h|--help)
      sed -n '2,7p' "$0"
      exit 0 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

case "$SCOPE" in
  auto|contracts|archive|harness|all) ;;
  *) echo "Invalid --scope: $SCOPE (expected auto|contracts|archive|harness|all)" >&2; exit 2 ;;
esac

WORKERS="${CI_WORKERS:-4}"
if ! [[ "$WORKERS" =~ ^[1-9][0-9]*$ ]]; then
  echo "Invalid CI_WORKERS=$WORKERS (must be a positive integer)" >&2
  exit 2
fi
(( SERIAL )) && WORKERS=1

detect_scopes() {
  local run_contracts=1
  local run_archive=0
  local run_harness=0

  if [[ -z "$BASE_REF" || "$BASE_REF" == "0000000000000000000000000000000000000000" ]] \
     || ! git cat-file -e "${BASE_REF}^{commit}" 2>/dev/null; then
    echo "1:1:1"
    return
  fi

  local changed
  if [[ $CI_MODE -eq 1 || $PRINT_SCOPES -eq 1 ]]; then
    changed="$(git diff --name-only --no-renames "$BASE_REF" "$HEAD_REF" | sed '/^$/d' | sort -u)"
  else
    changed="$(
      {
        git diff --name-only --no-renames "$BASE_REF"..."$HEAD_REF"
        git diff --name-only --no-renames
        git diff --cached --name-only --no-renames
        git ls-files --others --exclude-standard
      } | sed '/^$/d' | sort -u
    )"
  fi

  if [[ -z "$changed" ]]; then
    run_archive=1
    run_harness=1
  else
    if grep -Eq '^(src/ats/|tests/|pyproject\.toml$|uv\.lock$|\.python-version$|scripts/ci_local\.sh$|\.github/workflows/ci\.yml$)' <<< "$changed"; then
      run_archive=1
    fi
    if grep -Eq '^(research-harness/|scripts/ci_local\.sh$|\.github/workflows/ci\.yml$)' <<< "$changed"; then
      run_harness=1
    fi
  fi
  echo "${run_contracts}:${run_archive}:${run_harness}"
}

if (( PRINT_SCOPES )); then
  IFS=':' read -r _ a h <<< "$(detect_scopes)"
  printf 'archive=%s\n' "$( (( a )) && echo true || echo false )"
  printf 'harness=%s\n' "$( (( h )) && echo true || echo false )"
  exit 0
fi

run_contracts() {
  echo "=== [CI contracts] Agent contracts, skills, symlinks, links, CI YAML, hygiene ==="
  python3 -B scripts/check_agent_contracts.py
  if [[ $CI_MODE -eq 0 ]]; then
    git diff --check
    git diff --cached --check
    if git cat-file -e "${BASE_REF}^{commit}" 2>/dev/null; then
      git diff --check "$BASE_REF"...HEAD
    fi
  fi
}

run_archive() {
  echo "=== [CI archive] Archive & retrieval test suite (workers=$WORKERS) ==="
  local py_bin=""
  local pytest_bin=""
  local common_root=""
  common_root="$(cd -- "$(git rev-parse --git-common-dir)/.." && pwd -P)"

  if [[ -x "$REPO_ROOT/.venv/bin/pytest" ]]; then
    py_bin="$REPO_ROOT/.venv/bin/python"
    pytest_bin="$REPO_ROOT/.venv/bin/pytest"
  elif [[ -x "$common_root/.venv/bin/pytest" ]]; then
    py_bin="$common_root/.venv/bin/python"
    pytest_bin="$common_root/.venv/bin/pytest"
  elif command -v uv >/dev/null 2>&1; then
    uv sync --frozen --dev --quiet
    py_bin="$REPO_ROOT/.venv/bin/python"
    pytest_bin="$REPO_ROOT/.venv/bin/pytest"
  elif command -v pytest >/dev/null 2>&1; then
    py_bin="$(command -v python3)"
    pytest_bin="$(command -v pytest)"
  else
    echo "ERROR: pytest / uv environment not found" >&2
    exit 1
  fi

  # Guarantee candidate worktree src/ats is imported (never primary checkout editable install).
  export PYTHONPATH="$REPO_ROOT/src${PYTHONPATH:+:$PYTHONPATH}"
  export PYTHONDONTWRITEBYTECODE=1
  "$py_bin" -B - "$REPO_ROOT/src/ats" <<'PY'
import sys
from pathlib import Path
import ats
expected = Path(sys.argv[1]).resolve()
actual = Path(ats.__file__).resolve().parent
assert actual == expected, f"ats imported from {actual}, expected candidate worktree {expected}"
PY

  printf '%s\n' tests/test_*.py | xargs -P "$WORKERS" -n 1 "$pytest_bin" -q -p no:cacheprovider
}

run_harness() {
  echo "=== [CI harness] Research harness unit suite (workers=$WORKERS, ci=$CI_MODE) ==="
  (
    tmp_state="$(mktemp -d)"
    trap 'rm -rf "$tmp_state"' EXIT
    cd "$REPO_ROOT/research-harness"

    # Run every module with an isolated cold per-module Numba cache and empty state so local CI
    # matches clean GitHub checkouts 1-to-1 and stale Numba caches can never mask sim_core edits.
    local modules
    modules="$(python3 -B -c '
from pathlib import Path
ts = sorted(Path("tests").glob("test_*.py"))
heavy = lambda p: (any(k in p.read_text(encoding="utf-8") for k in ("fleet_sim", "studies", "lucid_bridge")), p.stat().st_size)
print("\n".join(p.stem for p in sorted(ts, key=heavy, reverse=True)))
')"
    local runner='
      set -euo pipefail
      workers="$1"
      cache_root="$2"
      run_one() {
        mod="$1"
        mkdir -p "$cache_root/$mod"
        NUMBA_CACHE_DIR="$cache_root/$mod" NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 \
          python3 -B -m unittest "$mod"
      }
      export -f run_one
      export cache_root
      shift 2
      printf "%s\n" "$@" | xargs -P "$workers" -n 1 bash -ec '\''run_one "$1"'\'' _
    '

    local -a tests
    mapfile -t tests <<< "$modules"
    if [[ $CI_MODE -eq 1 ]]; then
      HARNESS_STATE="$tmp_state" HARNESS_BACKTESTS_DIR="$tmp_state/none" \
        PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="src:tests" \
        bash -ec "$runner" _ "$WORKERS" "$tmp_state/numba" "${tests[@]}"
    else
      # The build limit applies to one cold parallel batch. Never overlap sandbox resource budgets.
      for ((i = 0; i < ${#tests[@]}; i += WORKERS)); do
        HARNESS_STATE="$tmp_state" HARNESS_BACKTESTS_DIR="$tmp_state/none" \
          scripts/sandbox.sh --mode=build -- env PYTHONPATH="src:tests" \
          bash -ec "$runner" _ "$WORKERS" "/tmp/numba" "${tests[@]:i:WORKERS}"
      done
    fi
  )
}

RUN_CONTRACTS=0
RUN_ARCHIVE=0
RUN_HARNESS=0

case "$SCOPE" in
  auto)
    IFS=':' read -r RUN_CONTRACTS RUN_ARCHIVE RUN_HARNESS <<< "$(detect_scopes)"
    ;;
  contracts)
    RUN_CONTRACTS=1
    ;;
  archive)
    RUN_CONTRACTS=1
    RUN_ARCHIVE=1
    ;;
  harness)
    RUN_CONTRACTS=1
    RUN_HARNESS=1
    ;;
  all)
    RUN_CONTRACTS=1
    RUN_ARCHIVE=1
    RUN_HARNESS=1
    ;;
esac

(( NO_CONTRACTS )) && RUN_CONTRACTS=0

echo "=== ci_local.sh scope=$SCOPE (contracts=$RUN_CONTRACTS archive=$RUN_ARCHIVE harness=$RUN_HARNESS ci=$CI_MODE workers=$WORKERS) ==="
(( RUN_CONTRACTS )) && run_contracts
(( RUN_ARCHIVE )) && run_archive
(( RUN_HARNESS )) && run_harness
echo "=== ALL SELECTED CI CHECKS PASSED ==="
