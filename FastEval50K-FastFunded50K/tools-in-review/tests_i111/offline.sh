#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
mkdir -p .tmp tests_i111/results
export TMPDIR="$PWD/.tmp" TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1
for f in tools/*.sh tools/install_next/*.sh tools/install_1216/*.sh; do bash -n "$f"; done
python3 - <<'PY'
from pathlib import Path
for root in ("tools","tests_i111"):
    for p in Path(root).rglob("*.py"):
        compile(p.read_bytes(),str(p),"exec")
PY
bash tools/cal_supervisor.sh --dry-run 2026-12-18 18:30 50565.08 22222222222222222222222222222222 r2 4e30931a-0000-4000-8000-123456789abc v35 > tests_i111/results/plan.txt
python3 tests_i111/test_install.py | tee tests_i111/results/installation.txt
python3 tests_i111/test_findings.py | tee tests_i111/results/findings.txt
python3 tests_i111/replay.py
python3 tests_i111/test_supervisor.py | tee tests_i111/results/supervisor.txt
