"""C10 offline integration tests. Only fixed fixture IDs and verdicts reach the terminal."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = ROOT.parent / "vps_bundle"
PWSH = Path.home() / ".local/pwsh/pwsh"
DOTNET = Path.home() / ".dotnet-sdk"
PIN = "6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a"
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT.parents[1] / "impl_livewatch/live_watch/tests"))
from fixture import LiveFixture, safe_stem, sha256_bytes

# ID, synthetic raw account, expected verifier reason in cases 1 and 2.
# M1 maps the hyphen to the underscore in section 2C.
ROWS = [
    ("M1", "LUCIDPRO50K-12345", None, None),
    ("M2", "SIMPRO50K12345", "sim", None),
    ("M3", "Sim101", "sim", "local"),
    ("M4", "DEMOPRO50K12345", "demo", None),
    ("M5", "DEMO12345", "demo", None),
    ("M6", "012345678", "plain_numeric", "plain_numeric"),
    ("M7", "Playback101", None, "local"),
    ("X1", "sIm101", "sim", "local"),
    ("X2", "pLaYbAcK101", None, "local"),
    ("X3", "dEmOforbid", "demo", None),
    ("X4", "sIMforbid", "sim", None),
    ("X5", "Sim1019", "sim", None),
    ("X6", "Playback101-Desk", None, None),
]
OTHER = ("DEMO91827364", "Sim82736491")
TOKENS = {v.casefold() for _, raw, *_ in ROWS for v in (raw, safe_stem(raw), *OTHER)}


class Failed(Exception):
    """Use only fixed messages, never the accounts, paths or captured output."""


def require(condition, message):
    if not condition:
        raise Failed(message)


def fixture(home, raw):
    nt = home / "Documents/NinjaTrader 8"
    fx = LiveFixture(raw_account=raw, build="v45")
    fx.source_bytes = (BUNDLE / "FastEval50K.cs").read_bytes()
    require(sha256_bytes(fx.source_bytes) == PIN, "v45 source pin")
    fx.hb_overrides = {"held": "True", "manualHold": "True"}
    fx.note(fx.start_dt, f"MANUAL ON UTC 2026-12-20T23:04:00.0000000Z {fx._win_manual_path()}, "
            f"run={fx.rid}, HOLD, no authored orders until reconciliation and restart")
    fx.note(fx.start_dt, f"mask probe {raw.swapcase()} {fx.stem.swapcase()} {' '.join(OTHER)}")
    # Complete stopped-run evidence, as in test_handoff.ps1.
    fx.note(fx.start_dt, "watchdog stopped, recovery required=False , stateOk=True, "
            f"validated=True, run={fx.rid}")
    now = datetime(2026, 12, 20, 23, 4, tzinfo=timezone.utc)
    state = fx.write_disk(nt, now, now)

    # A separate installation with only an unrecognized suffix exercises the
    # verifier's leading-token branch without any recognized files to trip it.
    fallback = home / "fallback"
    shutil.copytree(nt / "bin", fallback / "bin")
    (fallback / fx.bot).mkdir()
    (fallback / fx.bot / f"{fx.stem}.other").touch()
    return state, fx.stem


def invoke(home, case):
    config = home / ".config"
    config.mkdir()
    (config / "user-dirs.dirs").write_text('XDG_DOCUMENTS_DIR="$HOME/Documents"\n')
    env = dict(os.environ, HOME=str(home), TMPDIR=str(home), XDG_CONFIG_HOME=str(config),
               PATH=str(DOTNET) + os.pathsep + os.environ["PATH"],
               XDG_CACHE_HOME=str(home / ".cache"), XDG_DATA_HOME=str(home / ".local/share"),
               DOTNET_ROOT=str(DOTNET), DOTNET_CLI_HOME=str(home), DOTNET_EnableDiagnostics="0",
               DOTNET_CLI_TELEMETRY_OPTOUT="1", POWERSHELL_TELEMETRY_OPTOUT="1",
               POWERSHELL_UPDATECHECK="Off")
    p = subprocess.run([PWSH, "-NoLogo", "-NoProfile", "-NonInteractive", "-File",
                        ROOT / "tests/invoke_fixture.ps1", "-Case", case, "-Pin", PIN],
                       cwd=home, env=env, text=True, capture_output=True, timeout=90)
    observed = (p.stdout + "\n" + p.stderr).casefold()
    require(not any(v in observed for v in TOKENS), "account or stem in output")
    require(str(home).casefold() not in observed, "home in output")
    require(p.returncode == 0 and not p.stderr, "fixture harness or stderr")
    return json.loads(p.stdout)


def check_verifier(lines, reason, case, other):
    flags = ["plain_numeric"] + (["demo", "sim"] if case == "case1" else ["local"])
    for flag in flags:
        want = "yes" if flag == reason else "no"
        require(lines.count(f"state_{flag}_stem_present: {want}") == 1, "verifier flag")
    failures = [line for line in lines if line.startswith("failed_check:")]
    require(failures == ([f"failed_check: {reason}_stem_present"] if reason else []),
            "verifier reason")
    expected = ["source_sha256_match: yes", "dll_has_build_text: yes", "dll_has_namespace: yes",
                f"failed_checks_count: {int(bool(reason))}", "RESULT: FAIL" if reason else "RESULT: PASS"]
    expected += (["state_distinct_account_stems: 0", "state_count_other: 1", "state_file: <OTHER_FILE_1>"]
                 if other else ["state_distinct_account_stems: 1", "state_file: <ACCT_1>.txt"])
    require(all(line in lines for line in expected), "verifier inventory or verdict")


def check_reader(lines, reason):
    if reason:
        flag = {"plain_numeric": "numeric", "local": "sim"}.get(reason, reason)
        require("error=forbidden_stem" in lines and
                all(f"forbidden.{key}={key == flag}" in lines for key in ("demo", "sim", "numeric")),
                "reader refusal reason")
        require(not any(s.startswith(("rec.", "log:")) for s in lines), "partial reader output")
    else:
        for line in ("rec.account=LIVE", "recmeta.accountMatchesStem=True", "rec.changed=False",
                     "id.startup=1/1", "id.watchdog=1/1", "id.manual=1/1"):
            require(line in lines, "reader record or log identity")
        for text in ("startup LIVE MNQ", "heartbeat NT8_STATE/LIVE.txt.heartbeat",
                     "NT8_STATE/LIVE.manual", "mask probe LIVE LIVE DEMO_REDACTED SIM_REDACTED"):
            require(any(text in line for line in lines if line.startswith("log: ")), "reader log masking")


def run(job):
    case, (label, raw, reason1, reason2) = job
    reason = reason1 if case == "case1" else reason2
    prefix = f"{case}  {label}"
    try:
        with tempfile.TemporaryDirectory(dir=ROOT, prefix=".matrix-") as tmp:
            home = Path(tmp)
            state, stem = fixture(home, raw)
            before = {p: p.read_bytes() for p in state.iterdir()}
            results = invoke(home, case)
            actions = ("verify", "other", "read", "request", "check", "release")
            for action in actions:
                require(results[action]["code"] == int(bool(reason)), action + " exit")
            for name in ("verify", "other"):
                check_verifier(results[name]["lines"], reason, case, name == "other")
            check_reader(results["read"]["lines"], reason)
            for name, success in (("request", "LIVE request created UTC "),
                                  ("check", "LIVE stop captured in this session"),
                                  ("release", "LIVE switch removed after 20 seconds still")):
                who = "request" if name == "request" else "release"
                lines = results[name]["lines"]
                want = f"LIVE {who} REFUSED - invalid or excluded account file" if reason else success
                require(len(lines) == 1 and lines[0].startswith(want), name + " result")
            before[state / f"{stem}.manual.gate"] = b""
            if reason:
                before[state / f"{stem}.manual"] = b""
            require(before == {p: p.read_bytes() for p in state.iterdir()}, "final file set or content")
            cells = ["REFUSE" if results[key]["code"] else "ACCEPT" for key in actions]
            return True, prefix + "    " + "   ".join(cells) + "   clean"
    except Failed as e:
        return False, f"{prefix}    FAIL {e}"
    except Exception as e:
        return False, f"{prefix}    FAIL {type(e).__name__}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=["case1", "case2", "both"], nargs="?", default="both")
    choice = parser.parse_args().case
    cases = ["case1", "case2"] if choice == "both" else [choice]
    jobs = [(case, row) for case in cases for row in ROWS]
    print("case   ID    verify   other    read     request  check    release  output")
    failures = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        for ok, summary in pool.map(run, jobs):
            print(summary, flush=True)
            failures += int(not ok)
    print(f"{len(jobs)} rows, {failures} failures")
    sys.exit(int(bool(failures)))
