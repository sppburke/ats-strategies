#!/usr/bin/env bash
# run_all.sh: execute every offline test suite and static policy gate in drills/tests/ (no box access, no network).
set -uo pipefail
export DRILL_TEST_MODE=offline
HERE="$(cd "$(dirname "$0")" && pwd)"
# A suite must replace these inert defaults to dispatch even to a stub.
isolated="$(mktemp -d)" || exit 2
trap 'rm -rf "$isolated"' EXIT
printf 'exit 0\n' > "$isolated/blocked" || exit 2
export DRILL_TEST_T="$isolated" DRILL_TEST_GUARD="$isolated/blocked" DRILL_TEST_MASK="$HERE/stub_mask.py"
fail=0
run_suite() {
  local label="$1"; shift
  echo "=== $label ==="
  if "$@"; then
    echo "--- PASS: $label"
  else
    echo "--- FAIL: $label"
    fail=$((fail + 1))
  fi
}
run_suite "Static policy & box hygiene" python3 -I -B "$HERE/test_policy.py"
run_suite "nt_exit_drill.py dialog safety" python3 -I -B "$HERE/test_nt_exit_drill.py"
run_suite "drill_state_eval.py (D1/D2/post-ordinary)" python3 -I -B "$HERE/test_drill_state_eval.py"
run_suite "drill_eval.py state machine & regressions" python3 -I -B "$HERE/test_drill_eval.py"
# I177 (17 Dec, decision 26): the submission-ID cases run inside the drill_reconcile suite, so the runbook's eight suites stay eight.
reconcile_suites() { python3 -I -B "$HERE/test_drill_reconcile.py" && python3 -I -B "$HERE/test_submission.py"; }
run_suite "drill_reconcile.py (SQLite + tabs PRE/POST)" reconcile_suites
run_suite "drill_watch.sh end-to-end" bash "$HERE/test_drill_watch_e2e.sh"
run_suite "drill_post.sh post-drill checks" bash "$HERE/test_drill_post.sh"
run_suite "Box wrappers & guard/consent/chart checks" bash "$HERE/test_wrappers.sh"
echo "========================================"
if [ "$fail" -eq 0 ]; then
  echo "ALL 8 TEST SUITES PASSED"
  exit 0
else
  echo "$fail TEST SUITE(S) FAILED"
  exit 1
fi
