#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")/.."
mkdir -p .tmp tests_i116/results
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.tmp"
for f in tools/*.sh tools/install_next/*.sh tools/install_1216/*.sh tests_i116/*.sh; do bash -n "$f"; done
python3 - <<'PY'
from pathlib import Path
for root in ('tools','tests_i116','tests_i111'):
    for p in Path(root).rglob('*.py'):
        compile(p.read_bytes(),str(p),'exec')
PY
out=tests_i116/results
bash tools/cal_supervisor.sh --dry-run 2026-12-18 18:30 50565.08 22222222222222222222222222222222 r2 4e30931a-0000-4000-8000-123456789abc v37 > "$out/plan.txt"
python3 tests_i116/test_install.py | tee "$out/installation.txt"
python3 tests_i116/test_events.py | tee "$out/events.txt"
python3 tests_i116/test_flat.py | tee "$out/flat.txt"
python3 tests_i116/replay.py
python3 tests_i116/test_service.py | tee "$out/service.txt"
