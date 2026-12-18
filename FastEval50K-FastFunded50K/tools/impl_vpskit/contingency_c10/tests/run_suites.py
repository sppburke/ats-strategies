"""Run the reviewed offline suites in fresh local copies, optionally updating C10 tests."""
import argparse
from contextlib import chdir
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BOT = ROOT.parents[1]


def run(case, suite, reviewed):
    watch = suite == "watch"
    name = "impl_livewatch" if watch else "impl_livehandoff"
    adjusted = case == "case2" and not reviewed
    label = f"{case} {suite} " + ("C10 test update" if adjusted else "original tests")
    with tempfile.TemporaryDirectory(dir=ROOT, prefix=".suite-") as scratch:
        work = Path(scratch) / name
        shutil.copytree(BOT / name, work, ignore=shutil.ignore_patterns("__pycache__"))
        if watch:
            # Live watch now replays the shared bracket fixture and verifies SETUP_HOST.diff.
            for dependency in ("ord_fe/tests/bracket_fixture.py", "impl_livehost/SETUP_HOST.md",
                               "impl_vpskit/vps_bundle/FastEval50K.cs"):
                target = work.parent / dependency
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(BOT / dependency, target)
            shutil.copytree(BOT / "cal_fe/run_20261217", work.parent / "cal_fe/run_20261217")
        dest = work / "live_watch" if watch else work
        for script in (["live_state_read.ps1"] if watch else ["manual_on_live.ps1", "manual_release_live.ps1"]):
            shutil.copyfile(ROOT / case / script, dest / script)
        if adjusted:
            update = "test_live_watch.py.diff" if watch else "test_handoff.ps1.diff"
            subprocess.run(["patch", "--batch", "--fuzz=0", "-s", "-p1", "-i",
                            ROOT / case / "tests" / update],
                           cwd=dest / "tests" if watch else dest, check=True)

        home = Path.home()
        local = work / ".scratch"
        local.mkdir(mode=0o700)
        # The workspace has an empty .git mount. Give the offline fixtures a
        # path rooted at the disposable copy, leaving the repository guard
        # and its negative test intact. Keep this path stable as mkdir -p
        # changes its own cwd while creating the nested evidence directories.
        env = dict(os.environ, TMPDIR=f"/proc/{os.getpid()}/cwd/.scratch",
                   XDG_CACHE_HOME=str(local / "cache"), XDG_CONFIG_HOME=str(local / "config"),
                   XDG_DATA_HOME=str(local / "data"), DOTNET_CLI_HOME=str(local),
                   DOTNET_ROOT=str(home / ".dotnet-sdk"), DOTNET_CLI_TELEMETRY_OPTOUT="1",
                   POWERSHELL_TELEMETRY_OPTOUT="1", POWERSHELL_UPDATECHECK="Off",
                   DOTNET_EnableDiagnostics="0", PYTHONDONTWRITEBYTECODE="1")
        cmd = (["python3", "-B", "live_watch/tests/test_live_watch.py"] if watch else
               ["bash", "test_offline.sh", home / ".local/pwsh/pwsh"])
        with chdir(work):
            result = subprocess.run(cmd, env=env, capture_output=True, text=True)
        # Never relay raw failure output from the reviewed fixtures.
        print(f"{label}  exit {result.returncode}")
        if watch:
            for line in result.stderr.splitlines():
                if re.fullmatch(r"Ran \d+ tests in [0-9.]+s|OK|FAILED \([a-z0-9=, ]+\)", line):
                    print(line)
                elif line.startswith(("FAIL:", "ERROR:")):
                    print(line.split()[0], line.split()[1], *re.findall(r"case='([a-z_]+)'", line))
        elif result.returncode == 0:
            print(result.stdout.strip().splitlines()[-1])
        else:
            failure = re.search(r"FAIL in fixture (\d+)", result.stderr)
            if failure:
                print("First failed fixture", failure[1])
        return result.returncode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["case1", "case2"])
    parser.add_argument("suite", choices=["watch", "handoff", "both"], default="both", nargs="?")
    parser.add_argument("--reviewed", action="store_true", help="Use original test expectations even for case2")
    args = parser.parse_args()
    suites = ["watch", "handoff"] if args.suite == "both" else [args.suite]
    results = [run(args.case, suite, args.reviewed) for suite in suites]
    sys.exit(int(any(results)))
