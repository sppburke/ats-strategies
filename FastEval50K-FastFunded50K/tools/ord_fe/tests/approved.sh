#!/usr/bin/env bash
# Replay the original R138 evaluator, runs, reconciliation, format and A3 fixtures and all R139 tests.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
bot=${1:-$(cd "$here/../../.." && pwd)}
export PYTHONDONTWRITEBYTECODE=1 TMPDIR="$here"
scratch=$(mktemp -d)
trap 'rm -rf -- "$scratch"' EXIT
export TMPDIR=$scratch
cd "$scratch"
python3 - "$bot" "$here" <<'PY'
import sys, tempfile
from pathlib import Path
bot = Path(sys.argv[1]).resolve()
src = bot / "impl_toolsfe/offline_tests.py"
g = {"__file__":str(src), "__name__":"replay"}
exec(compile(src.read_bytes(), str(src), "exec"), g)
g.update(tmp=Path.cwd(), H=bot / "rehearsal_fe")
g['replay']()
for p in (g["TEST"] / "a3_cases").glob("*.txt"):
    g["run"](sys.executable, Path(sys.argv[2]).parent / "notice.py", p, rc=int(p.name.startswith("n_")))
print("A3 synthetic notices", len(list((g["TEST"] / "a3_cases").glob("*.txt"))))
PY
mkdir -p cal_fe/tools
cp -r "$bot/cal_fe/tests" cal_fe/
cp "$bot/cal_fe/"{cal_watch.sh,cal_morning.sh,cal_eval.py} cal_fe/
cp "$bot/cal_fe/tools/"{state_eval.py,demo_reconcile2.py} cal_fe/tools/
# Redirect only the watch's absolute evaluator path and both production masks. Never load keys.
printf 'import sys\nsys.stdout.write(sys.stdin.read())\n' > mask_stub.py
sed -i -e "s|^C=/mnt/.*|C=$scratch/cal_fe|" -e "s|/mnt/data/orderflox-research/playback/mask.py|$scratch/mask_stub.py|g" cal_fe/*.sh
python3 cal_fe/tests/test_cal_eval.py | tail -1
bash cal_fe/tests/test_morning.sh
bash cal_fe/tests/test_watch_e2e.sh
