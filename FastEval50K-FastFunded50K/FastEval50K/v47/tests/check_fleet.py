"""Replay the strategy's complete on-disk diagnostics with an unmodified Fleet CLI."""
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
        [sys.executable, "-I", "-B", "-W", "error", str(fleet / "windows/fleet_replay.py")],
        input=json.dumps(request, allow_nan=False), text=True, capture_output=True,
    )
    assert result.returncode == 0 and not result.stderr
    output = json.loads(result.stdout)
    assert output["count"] == len(request["log"].splitlines())
    return output


def check(directory, suite):
    config = fixture.profile("lucid_e1" if suite == "Eval" else "lucid_f1")
    bot = config["bot"]
    build = "v47" if suite == "Eval" else "v8"
    startup = (directory / "startup.log").read_text().splitlines()
    config.update(build=build, maxMicros=5, turn=1, cash=.5,
                  loadedMvid=re.search(r"module ([a-f0-9-]+),", startup[2])[1])
    request = fixture.request(config, trade=True)
    # Match the synthetic Windows identity, run ID, time and heartbeat, as for live_eval.
    def windows_rows(lines):
        run = re.search(r"run=([a-f0-9]{32}),", lines[3])[1]
        for row in lines:
            body = row[24:].replace("startup DEMO1 ", f"startup {fixture.ACCOUNT} ").replace(run, fixture.RID)
            body = re.sub(r"(?<=watchdog started, heartbeat ).+?(?=, run=)",
                          lambda _: request["base"] + ".txt.heartbeat", body)
            yield "2026-12-21 08:00:00.000 " + body + "\n"

    rows = list(windows_rows(startup))
    assert "extra settings: " in rows[4]
    # Include an entire Fleet fixture trade and all four emitted event types, verbatim after the clock.
    ledger = request["log"].splitlines(keepends=True)[8:]
    diagnostics = [row[24:] for name in ("multi", "safety", "signals", "short", "mixed", "consecutive")
                   for row in (directory / (name + ".log")).read_text().splitlines()]
    assert {json.loads(row.split("TELEMETRY_V1 ", 1)[1])["event"] for row in diagnostics} == {
        "trade_complete", "signal_blocked", "session_eod", "safety_event"}
    for line in ledger:
        rows.append(line)
        if line[24:].startswith("cash expected "):
            rows.append(line[:24] + diagnostics[1] + "\n")
    rows.extend("2026-12-21 11:20:00.000 " + line + "\n" for line in diagnostics)
    request["log"] = "".join(rows)
    result = replay(request)
    assert result["issues"] == [], result["issues"]
    delayed = list(windows_rows((directory / "delayed.log").read_text().splitlines()))
    assert any("signal skipped, TELEMETRY_V1 " in row for row in delayed)
    pending = replay(dict(request, log="".join(delayed + ledger)))
    assert pending["issues"] == [], pending["issues"]
    # Negative control. An unknown message must still be rejected.
    assert replay(dict(request, log=request["log"] + "2026-12-21 11:21:00.000 unknown diagnostic\n"))["issues"]
    print(f"PASS fleet_replay.py {bot} {build} direct and delayed cash replay exit=0 issues=[]")


if __name__ == "__main__":
    check(Path(sys.argv[1]), sys.argv[2])
