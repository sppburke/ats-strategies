#!/usr/bin/env bash
# I153: exercise the real wrapper with synthetic job output. Never execute the rendered database job.
set -euo pipefail
tools=$(cd "$(dirname "$0")/../tools" && pwd)
td=$(mktemp -d)
trap 'rm -rf -- "$td"' EXIT
export TMPDIR="$td"
mkdir "$td/H" "$td/run"
printf 'exit 1\n' > "$td/guard.sh"
printf 'import sys\nsys.stdout.write(sys.stdin.read())\n' > "$td/mask_stub.py"
sed -e "s|^S=/tmp/.*|T=$td; H=$td/H|" -e "s|^HS=/mnt/.*|HS=$tools|" \
    -e "s|/mnt/data/orderflox-research/box/guard.sh|$td/guard.sh|" \
    -e "s|/mnt/data/orderflox-research/playback/mask.py|$td/mask_stub.py|" "$tools/reconcile.sh" > "$td/reconcile.sh"
if grep -Eq '/mnt/data/orderflox-research|/tmp/claude-' "$td/reconcile.sh"; then exit 2; fi
cat > "$td/job.sh" <<'JOB'
grep -q '^MODE = "CAL"$' "$1" || exit 1
sed 's/DEMO/DEMO123456/g' "$TMPDIR/expected"
JOB
cat > "$td/expected" <<'ROWS'
account DEMO
new executions 2, new orders 2
   exec ['1', '0', '1', '21000', '0.52', '0', 'entry', '900001', '900001_1', '0', 'MNQ'] | time 639332082010000000
   exec ['0', '1', '1', '21005', '0.52', '0', 'exit', '900002', '900002_1', '2', 'MNQ'] | time 639332088020000000
   order ['900001', 'entry', '0', '1', '1', '1', '2', '', '0', '0', '639332082010000000', 'MNQ', '21000']
   order ['900002', 'exit', '2', '1', '1', '1', '2', '', '0', '0', '639332088020000000', 'MNQ', '21005']
RESULT: RECONCILED
[exit 0]
ROWS
CAL_EVIDENCE_DIR="$td/run" bash "$td/reconcile.sh" CAL 2026-12-18 50565.08 R3abc > "$td/summary"
file=$(sed -n 's/^evidence: //p' "$td/summary")
if [[ "$file" == "$td/run/"*_reconcile_CAL_*.txt ]] && cmp "$td/expected" "$file"; then
  echo "ok   complete masked execution and order rows in run folder"
else
  echo "FAIL full CAL evidence expected in run folder, got ${file#"$td"/}"
  exit 1
fi

python3 -IB "$tools/../tests/test_submission.py"
