"""Replay both MFFU suites' persisted startup logs and format-9 records."""
from datetime import timedelta
import json
from pathlib import Path
import re
import subprocess
import sys

fleet = Path(__file__).resolve().parents[2] / "impl_fleet"
sys.path.insert(0, str(fleet / "tests"))
import test_fleet as fixture


def replay(request):
    result = subprocess.run(
        [sys.executable, "-I", "-B", str(fleet / "windows/fleet_replay.py")],
        input=json.dumps(request, allow_nan=False), text=True, capture_output=True, check=True,
    )
    output = json.loads(result.stdout)
    assert output["count"] == len(request["log"].splitlines())
    return output["issues"]


def check(alias, case, now):
    timing = Path("timing.log").read_text()
    assert [timing.count(f"waiting: {kind} timing ms ") for kind in ("dispatch", "exit")] == [2, 2]
    log = Path(case + ".log").read_text() + timing
    config = fixture.profile(alias)
    assert config["build"] == "v3" and f"{config['bot']} v3, module " in log
    config["loadedMvid"] = re.search(r"module ([a-f0-9-]+),", log)[1]
    request = fixture.request(config, now=now)
    request["record"] = Path(case + ".txt").read_text()
    # Match the synthetic host clock, run and heartbeat path. Keep the emitted diagnostics intact.
    day = now.astimezone(fixture.CT).date()
    run = re.search(r"run=([a-f0-9]{32}),", log)[1]
    for sample in request["samples"]:
        sample["text"] = sample["text"].replace(fixture.RID, run)
    log = re.sub(r"(?<=watchdog started, heartbeat ).+?(?=, run=)",
                 lambda _: request["base"] + ".txt.heartbeat", log)
    request["log"] = re.sub(r"(?m)^.{23} ", f"{day} 09:15:00.000 ", log)
    issues = replay(request)
    assert issues == [], (alias, case, issues)
    if case == "rollover":
        # Reverting only the session_eod prefix must reproduce B4.
        previous = request["log"].replace(
            'no entry: CT session awaiting validation, TELEMETRY_V1 {"v":1,"event":"session_eod"',
            'waiting: TELEMETRY_V1 {"v":1,"event":"session_eod"',
        )
        # The CLI projects unexpected pre-reconciliation activity as INCOMPLETE.
        assert replay(dict(request, log=previous)) == ["INCOMPLETE"]
    print(f"PASS fleet_replay.py {config['bot']} {case} issues=[]")


if __name__ == "__main__":
    check(sys.argv[1], "startup", fixture.NOW - timedelta(days=3))
    check(sys.argv[1], "rollover", fixture.NOW)
