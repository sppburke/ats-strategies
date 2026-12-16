# timeout=60
# 16 Dec (install_1216 step 12): set the v31 record, log, heartbeat and lock of the ONE demo account aside (suffix .v31_1216), only when
# exactly those four active files exist and they are the stopped diagnostic run of 15 Dec 20:36 as the 20:41 state read showed it
# (bot/rehearsal/1215_sr_diag_stop_204059.txt). Nothing deleted, nothing else touched. Opening lines as in install_1215/12_state_aside.py.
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
d = DOCS / "FastPass50K"
demo = sorted(p.name for p in d.iterdir() if re.match(r"DEMO\d+\.", p.name))
print("demo files before:", demo)
want = {ACCOUNT + ".txt", ACCOUNT + ".log", ACCOUNT + ".txt.heartbeat", ACCOUNT + ".lock"}
active = [n for n in demo if re.fullmatch(r"DEMO\d+\.(txt|log|lock|txt\.heartbeat|manual|manual\.gate)", n)]
if set(active) != want:
    print("STOP: expected exactly the selected account's record, log, heartbeat and lock (no manual switch or gate)"); sys.exit(1)
import hashlib, time
RUN = "72dda778fd5f4a3c8fcc59a9de9cd9e2"
# R123 I1: the complete files, byte for byte, as v31 writes them (SaveState: UTF-8 without BOM, LF; the watchdog: WriteAllText, LF) with
# the values of the 15 Dec 20:41 state read (bot/rehearsal/1215_sr_diag_stop_204059.txt): a blank or duplicate line, a changed flag,
# time or run id, or any other difference refuses.
V31_REC = ("format=9\naccount=%s\nmode=evaluation\nFundedVersion=10\nstart=50565.08\nfloor=-2000\nstatus=\nlastEod=2026-12-16\n"
           "confirmedProfit=0\nconfirmedDate=2026-12-16\nmodelProfit=0\nmodelDate=2026-12-16\ndayPnl=0\ndayPnlDate=2026-12-16\n"
           "recoveryRequired=0\npendingSignal=\npendingDate=\n" % ACCOUNT).encode("utf-8")
V31_HB = ("dispatchUtc=2026-12-16T02:38:45.9929454Z\nlastCompletedAuditUtc=2026-12-16T02:38:45.9929454Z\ncompleted=True\nheld=True\n"
          "run=" + RUN + "\nmanualHold=False\nstateOk=True\nvalidated=True\nrecoveryRequired=False\n").encode("ascii")
LOG_SHA = "6a79f8c9dfa39e8b8b638c4672b47c3299d3ee77262703ca3575a518497db25e"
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
LOCKER = _lock_exclusive   # the mock tests replace this line
def _check():   # the record, log and heartbeat exactly as the 20:41 state read showed them (one read each)
    raw = (d / (ACCOUNT + ".txt")).read_bytes()
    lraw = (d / (ACCOUNT + ".log")).read_bytes()
    ok_log = hashlib.sha256(lraw).hexdigest() == LOG_SHA and lraw.endswith(b"\n") and len([l for l in re.split(rb"\r\n|\n", lraw) if l]) == 10 \
        and ("run=" + RUN).encode() in lraw.splitlines()[-1]
    return raw == V31_REC, ok_log, raw
def _inventory():
    return sorted(p.name for p in d.iterdir() if re.fullmatch(r"DEMO\d+\.(txt|log|lock|txt\.heartbeat|manual|manual\.gate)", p.name))
ok_rec, ok_log, raw = _check()
hb1 = (d / (ACCOUNT + ".txt.heartbeat")).read_bytes(); time.sleep(7); hb2 = (d / (ACCOUNT + ".txt.heartbeat")).read_bytes()
ok_hb = hb1 == V31_HB and hb2 == V31_HB
print("v31 record exact: %s | v31 log exact: %s | heartbeat exact in both samples (7 s apart): %s" % (ok_rec, ok_log, ok_hb))
print("record sha256 %s, heartbeat sha256 %s" % (hashlib.sha256(raw).hexdigest(), hashlib.sha256(hb2).hexdigest()))
if not (ok_rec and ok_log and ok_hb): print("STOP: not the documented v31 files of the stopped diagnostic run; nothing moved"); sys.exit(1)
# R125 I1: again after the second heartbeat sample, immediately before the archival, under the exclusive instance lock (no instance can
# start or hold it meanwhile): the inventory, the record, the log and a third heartbeat read; the lock itself is moved last.
release = LOCKER(d / (ACCOUNT + ".lock"))
if release is None: print("STOP: the instance lock is held or unavailable; nothing moved"); sys.exit(1)
try:
    ok_rec2, ok_log2, _ = _check()
    ok_hb3 = (d / (ACCOUNT + ".txt.heartbeat")).read_bytes() == V31_HB
    ok_inv = set(_inventory()) == want
    print("under the instance lock: inventory exact: %s | record exact: %s | log exact: %s | heartbeat exact: %s" % (ok_inv, ok_rec2, ok_log2, ok_hb3))
    if not (ok_inv and ok_rec2 and ok_log2 and ok_hb3): print("STOP: the files changed before the archival; nothing moved"); sys.exit(1)
    dst = {n: d / (n + ".v31_1216") for n in sorted(want)}
    if any(p.exists() for p in dst.values()): print("STOP: a destination already exists; nothing moved"); sys.exit(1)
    for n in sorted(want - {ACCOUNT + ".lock"}):
        (d / n).rename(dst[n]); print("moved aside:", n)
finally:
    release()
(d / (ACCOUNT + ".lock")).rename(dst[ACCOUNT + ".lock"]); print("moved aside:", ACCOUNT + ".lock")
left = _inventory()
print("DEMO files now:", len(left))
sys.exit(0 if not left else 1)
