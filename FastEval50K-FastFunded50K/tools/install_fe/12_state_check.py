# timeout=60
# Step 12. Report the predecessor files and require a fresh folder or the sealed R3 inventory. Read only.
import hashlib, os, re, sqlite3, sys, time
R3 = None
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
    # The standalone job and archive caller count only DEMO. and DEMO<digits>. stems.
    if R3 is None:
        return sorted(p for p in folder.iterdir() if re.match(r"DEMO\d*\.", p.name, re.I))
    return sorted(p for p in folder.iterdir() if p.name.upper().startswith("DEMO"))

for p in demo_files(DOCS / "FastPass50K"):
    print("FastPass50K:", p.name, p.stat().st_size, "bytes")
try:
    found = demo_files(DOCS / "FastEval50K")
except FileNotFoundError:
    found = []
print("DEMO files now:", len(found))
if R3 is not None:
    folder = DOCS / "FastEval50K"
    expected = {ACCOUNT + "." + k for k in ("txt", "txt.heartbeat", "log", "lock", "manual.gate")}
    def stopped():
        paths = list(folder.iterdir())
        if (folder.is_symlink() or {entry.name for entry in paths} != expected or
                any(not p.is_file() or p.is_symlink() or p.stat().st_nlink != 1
                    or getattr(p.stat(), "st_file_attributes", 0) & 1024 for p in paths)):
            sys.exit("STOP: unexpected retained inventory")
        record, heartbeat, log_hash = R3
        def contents(ext):
            return (folder / (ACCOUNT + ext)).read_bytes()
        if (contents(".txt") != record.replace("@", ACCOUNT).encode() or
                contents(".txt.heartbeat") != heartbeat.encode() or
                hashlib.sha256(contents(".log")).hexdigest() != log_hash):
            sys.exit("STOP: retained state changed")
        return sorted((p.name, p.stat().st_mtime_ns, p.stat().st_size) for p in paths)
    before = stopped()
    time.sleep(7)
    if before != stopped():
        sys.exit("STOP: retained files changed during read")
    print("RETAINED R3 VERIFIED")
elif found:
    sys.exit("STOP: FastEval50K already contains DEMO files")
