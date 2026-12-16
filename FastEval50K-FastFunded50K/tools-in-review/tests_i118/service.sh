#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1
mkdir -p .tmp
export TMPDIR="$PWD/.tmp"
# Isolate all entrypoints and transports in a private working tree.
python3 - "$@" <<'PY'
import tempfile,shutil,sys,subprocess,os
from pathlib import Path
with tempfile.TemporaryDirectory(dir=Path.cwd()/'.tmp') as tmp:
    d=Path(tmp)
    for src in ('tests_i118','tests_i116','tests_i111','harness','v37','tools'):
        shutil.copytree(src,d/src,ignore=shutil.ignore_patterns('results','*.before*','rc107_*','cal_evidence'))
    (d/'.tmp').mkdir()
    r=subprocess.run([sys.executable,d/'tests_i118/test_service.py',*sys.argv[1:]],cwd=d)
    sys.exit(r.returncode)
PY
