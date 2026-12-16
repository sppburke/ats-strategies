# timeout=60
# lock_probe.py (R125 I1 evidence): the exclusive-lock primitive of install_1216/12_state_aside_v31.py on the real Windows box, on a
# scratch file in a new temp folder only (no NinjaTrader file is opened). Checks: a free file is granted; while held, a second open
# (ctypes, share 0), Python's open() and a rename are refused; after release the rename works; a lock held by another process with
# no sharing (as the bot's FileStream(..., FileShare.None)) is refused. Prints one line per check and ALL PASS / SOME FAIL.
import os, sys, time, tempfile, subprocess, textwrap
from pathlib import Path
def _lock_exclusive(p):
    """Open the instance lock as the bot does (FileShare.None): refused while any other handle is open (a running instance), and
    while it is held no instance can open it. Returns a function that closes it, or None (with the Windows error) if refused."""
    import ctypes
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    k32.CreateFileW.restype = wintypes.HANDLE
    k32.CloseHandle.argtypes = [wintypes.HANDLE]
    h = k32.CreateFileW(str(p), 0x80000000 | 0x40000000, 0, None, 3, 0x80, None)   # GENERIC_READ|WRITE, no sharing, OPEN_EXISTING
    if h is None or h == wintypes.HANDLE(-1).value:
        print("lock refused, Windows error", ctypes.get_last_error()); return None
    return lambda: k32.CloseHandle(h)
res = []
def check(name, cond): res.append(bool(cond)); print(("PASS " if cond else "FAIL ") + name)
d = Path(tempfile.mkdtemp(prefix="lockprobe_")); p = d / "X.lock"; p.write_bytes(b"")
rel = _lock_exclusive(p); check("free file granted", rel is not None)
check("second exclusive open while held refused", _lock_exclusive(p) is None)
try: open(p, "rb").close(); check("python open while held refused", False)
except OSError: check("python open while held refused", True)
try: p.rename(d / "Y.lock"); check("rename while held refused", False)
except OSError: check("rename while held refused", True)
check("release returns nonzero", rel() != 0)
try: p.rename(d / "Y.lock"); p = d / "Y.lock"; check("rename after release works", p.exists())
except OSError as e: check("rename after release works (%s)" % e, False)
holder = textwrap.dedent('''
    import ctypes, sys, time
    from ctypes import wintypes
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    k32.CreateFileW.restype = wintypes.HANDLE
    h = k32.CreateFileW(sys.argv[1], 0x80000000 | 0x40000000, 0, None, 3, 0x80, None)
    print("holder", "ok" if h not in (None, wintypes.HANDLE(-1).value) else "failed", flush=True); time.sleep(6)
''')
hp = d / "holder.py"; hp.write_text(holder)
proc = subprocess.Popen([sys.executable, str(hp), str(p)], stdout=subprocess.PIPE, text=True)
line = proc.stdout.readline().strip(); check("other process holds the file with no sharing (%s)" % line, line == "holder ok")
check("lock held by another process refused", _lock_exclusive(p) is None)
proc.wait(timeout=30)
rel2 = _lock_exclusive(p); check("granted again after the other process ended", rel2 is not None)
if rel2: rel2()
for f in list(d.iterdir()): f.unlink()
d.rmdir()
print("ALL PASS" if all(res) else "SOME FAIL")
sys.exit(0 if all(res) else 1)
