"""Run the original offline suites, then the current tests against the old checker."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
bot = here.parents[1]
with tempfile.TemporaryDirectory(dir=here) as scratch:
    # The supplied prev/bot contains only impl_readiness. Copy adjacent kits
    # so Path.resolve() in startup_pin and the installer tests stays in this tree.
    base = Path(scratch) / "prev/bot"
    shutil.copytree(bot.parent / "prev/bot/impl_readiness", base / "impl_readiness")
    for name in ("cal_fe", "ord_fe", "drills", "rehearsal_fe", "session_off", "install_fe", "impl_recrec"):
        shutil.copytree(bot / name, base / name, ignore=shutil.ignore_patterns("run_*", "__pycache__"))
    python = [sys.executable, "-IB"]
    review_test = "impl_readiness/checks/test_review.py"
    for test in (review_test, "install_fe/tests/test_flat_env.py"):
        subprocess.run([*python, test], cwd=base, check=True)
    if "--original-only" not in sys.argv:
        for name in ("test_review.py", "samples.py", "dual_samples.py", "cases.py", "drill_samples.py"):
            shutil.copyfile(here / name, base / "impl_readiness/checks" / name)
        sys.exit(subprocess.call([*python, review_test], cwd=base))
