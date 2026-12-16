# timeout=60
# Step 12. Report the predecessor files and require no FastFunded50K DEMO files. Read only.
import os, re, sqlite3, sys
from pathlib import Path
DOCS = Path(os.path.expanduser("~")) / "Documents" / "NinjaTrader 8"
def _demo():
    con = sqlite3.connect((DOCS / "db" / "NinjaTrader.sqlite").resolve().as_uri() + "?mode=ro", uri=True, timeout=2)
    rows = [r for r in con.execute("SELECT Name, DisplayName FROM Accounts") if re.fullmatch(r"DEMO\d+", r[0] or "")]
    con.close()
    if len(rows) != 1 or rows[0][0] != rows[0][1]: sys.exit("STOP: exactly one demo account with an unchanged display name expected")
    return rows[0][0]
ACCOUNT = _demo()
class _Mask:
    def __init__(self, f): self._f = f
    def write(self, x): return self._f.write(re.sub(r"DEMO\d+", "DEMO", x.replace(ACCOUNT, "DEMO")) if isinstance(x, str) else x)
    def flush(self): return self._f.flush()
    def __getattr__(self, n): return getattr(self._f, n)
sys.stdout = _Mask(sys.stdout); sys.stderr = _Mask(sys.stderr)
def demo_files(folder):
    return sorted(p for p in folder.iterdir() if re.match(r"DEMO\d*\.", p.name, re.I))

for name in ("FastPass50K", "FastEval50K"):
    try:
        for p in demo_files(DOCS / name):
            print(name + ":", p.name, p.stat().st_size, "bytes")
    except FileNotFoundError:
        pass
try:
    found = demo_files(DOCS / "FastFunded50K")
except FileNotFoundError:
    found = []
print("DEMO files now:", len(found))
if found:
    sys.exit("STOP: FastFunded50K already contains DEMO files")
