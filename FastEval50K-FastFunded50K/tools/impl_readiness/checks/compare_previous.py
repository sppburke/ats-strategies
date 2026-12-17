"""Run the unchanged baseline and the new regression cases with its parsers."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
bot = here.parents[1]
with tempfile.TemporaryDirectory(dir=here) as scratch:
    # The old adapter resolves the adjacent kits relative to its own file.
    # Its original suite creates scratch directories beside itself, too.
    base = Path(scratch)
    for name in ("cal_fe", "ord_fe", "drills", "rehearsal_fe", "session_off"):
        (base / name).symlink_to(bot / name, target_is_directory=True)
    old = base / "impl_readiness"
    shutil.copytree(bot / "prev/impl_readiness", old)
    python = [sys.executable, "-IB"]
    subprocess.run([*python, old / "checks/test_review.py"], check=True)
    if "--original-only" not in sys.argv:
        sys.exit(subprocess.call([*python, here / "regressions.py", old]))
