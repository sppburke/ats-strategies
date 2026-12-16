#!/usr/bin/env bash
# Local fixtures and disposable mock transports only. Run the clock-sensitive suite separately.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p .tmp tests_i120/results
export TZ=America/Chicago PYTHONDONTWRITEBYTECODE=1 TMPDIR="$PWD/.tmp"
out=tests_i120/results
python3 - <<'PY' | tee "$out/syntax.txt"
from pathlib import Path
import subprocess, re
for suffix in ('py','sh'):
    files=[p for folder in ['tools','tests_i120','tests_i118','tests_i116','tests_i111'] for p in Path(folder).rglob('*.'+suffix)]
    for p in files:
        if suffix=='py': compile(p.read_bytes(),str(p),'exec')
        else: subprocess.run(['bash','-n',p],check=True)
    print(len(files),suffix,'syntax PASS')
book = Path('tools/RUNBOOK_cal.md')
def service(p):
    return p.read_bytes().split(b'## B ',1)[1]
assert service(book)==service(book.with_suffix('.md.before_i120'))
print('B and C runbook unchanged')
for doc in (book,Path('tools/FLAT_1216_checklist.md')):
    snippets = re.findall(r'```bash\n(.*?)```',doc.read_text().split('## B ')[0],re.S)
    assert snippets
    for bash in snippets:
        subprocess.run(['bash','-n'],input=bash,text=True,check=True)
    print(doc,len(snippets),'A examples syntax PASS')
PY
bash tools/cal_supervisor.sh --dry-run 2026-12-16 18:30 50565.08 22222222222222222222222222222222 r2 11111111-1111-1111-1111-111111111111 v37 > "$out/plan.txt"
cmp "$out/plan.txt" tests_i118/results/plan.txt
if [[ ${1:-} == --syntax ]]; then exit 0; fi
python3 tests_i120/earlier.py
python3 tests_i120/test_stopped.py | tee "$out/stopped.txt"
python3 -u tests_i120/test_install.py | tee "$out/installer.txt"
python3 tests_i120/test_flat.py | tee "$out/checkpoints.txt"
bash tests_i118/service.sh | tee "$out/service.txt"
python3 tests_i120/report.py
