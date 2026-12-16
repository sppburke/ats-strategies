#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .tmp tests_i118/results
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.tmp"
out=tests_i118/results
python3 - <<'PY' | tee "$out/syntax.txt"
from pathlib import Path
import subprocess
for suffix in ('py','sh'):
    files=[p for folder in ['tools','tests_i118','tests_i116','tests_i111'] for p in Path(folder).rglob('*.'+suffix)]
    for p in files:
        if suffix=='py': compile(p.read_bytes(),str(p),'exec')
        else: subprocess.run(['bash','-n',p],check=True)
    print(len(files),suffix,'syntax PASS')
PY
bash tools/cal_supervisor.sh --dry-run 2026-12-16 18:30 50565.08 22222222222222222222222222222222 r2 11111111-1111-1111-1111-111111111111 v37 | tee "$out/plan.txt"
for test in install flat events final; do
    python3 "tests_i118/test_$test.py" 2>&1 | tee "$out/$test.txt"
done
python3 tests_i118/replay.py | tee "$out/replay.txt"
if [[ ${1:-} != --quick ]]; then bash tests_i118/service.sh | tee "$out/service.txt"; fi
python3 tests_i118/report.py
