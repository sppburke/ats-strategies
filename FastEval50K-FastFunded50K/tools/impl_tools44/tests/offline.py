"""Run the local test drivers in a fresh directory with no access to desktop helpers."""
import ctypes
import os
import site
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent.parent
BOT = HERE.parent
LIB = site.getusersitepackages()
KITS = ('rehearsal_fe', 'cal_fe', 'ord_fe', 'ord_ff', 'drills', 'install_fe', 'install_ff',
        'impl_toolsfe', 'impl_toolsff', 'review_ffpred', 'impl_v40', 'impl_v41', 'impl_v43',
        'review_live37', 'review_live38', 'review_live40')

def restrict():
    # Landlock on Linux x86_64, inherited by every test subprocess, including Bash.
    libc = ctypes.CDLL(None, use_errno=True)
    def checked(rc):
        if rc < 0:
            raise OSError(ctypes.get_errno(), 'offline sandbox unavailable')
        return rc
    read = 1 | 4 | 8   # execute, read file, read directory
    fd = checked(libc.syscall(444, ctypes.byref(ctypes.c_uint64(read)), 8, 0))
    for path in [HERE, *(BOT / k for k in KITS), LIB, '/usr', '/etc', '/dev', '/proc', '/sys']:
        parent = os.open(path, os.O_PATH)
        rule = (ctypes.c_uint64 * 2)(read, parent)
        checked(libc.syscall(445, fd, 1, ctypes.byref(rule), 0))
        os.close(parent)
    checked(libc.prctl(38, 1, 0, 0, 0))
    checked(libc.syscall(446, fd, 0))
    os.close(fd)
    for helper in ('job.sh', 'run.sh', 'put.sh'):
        # access(2) need not consult Landlock. Test open without reading or executing.
        try:
            with open('/mnt/data/orderflox-research/box/a7/' + helper, 'rb'):
                raise SystemExit('desktop helpers accessible')
        except (PermissionError, FileNotFoundError):
            pass

if __name__ == '__main__':
    restrict()
    with tempfile.TemporaryDirectory(dir=HERE) as scratch:
        env = dict(PATH='/usr/bin:/bin', TMPDIR=scratch, HOME=scratch,
                   PYTHONDONTWRITEBYTECODE='1', LANG='C.UTF-8', TZ='America/Chicago', PYTHONPATH=LIB,
                   TOOLS44_OFFLINE='1')
        sys.exit(subprocess.call(sys.argv[1:], cwd=HERE, env=env))
