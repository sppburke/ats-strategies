"""Replay the strategy's complete on-disk diagnostics with an unmodified Fleet CLI."""
from check_telemetry import decode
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


def scheduled_exit(ledger, emitted, bot, build):
    """Close the fixture's trade with the exit lines this build wrote, in their own order."""
    signal = re.search(r"submitting open entry (\S+)", "".join(ledger))[1]
    name = "FPX1_" + signal
    lines = [re.sub(r"FP[LS][0-9]+_[0-9a-f]{32}", signal, row[24:]) for row in emitted]
    lines = [re.sub(r"(?<= returned order )\S+", "EXIT01", row) for row in lines]
    kinds = ["exit wanted: ", "exit (scheduled CT deadline ", name + " returned order EXIT01", "waiting: exit timing ms "]
    assert [next(k for k in kinds if row.startswith(k)) for row in lines[:4]] == kinds, lines
    # ExitWaterfall jumps from noon to 14:30. Replay the real skipped buckets too.
    gaps = [decode(row[row.index("TELEMETRY_V1 "):], bot, build) for row in lines[4:]]
    assert [(g["slot"], g["reason"], g["barMinute"]) for g in gaps] == [
        ("VBreak2", "BarGap", minute) for minute in (750, 780, 810, 840)
    ], gaps
    result = []
    for row in ledger:
        stamp, body = row[:24], row[24:]
        if body.startswith("order TARGET01 ") and " Filled " in body:
            result.extend(stamp + line + "\n" for line in lines)
            result.append(stamp + f"order EXIT01 {name} ({signal}) Sell Filled qty 1 filled 1 stop 0 limit 0 "
                          f"error NoError  OCO  at {body.rsplit(' at ', 1)[1]}")
            body = body.replace(" Filled qty 1 filled 1 ", " Cancelled qty 1 filled 0 ")
        body = body.replace("order TARGET01 Profit target Sell qty", f"order EXIT01 {name} Sell qty")
        result.append(stamp + body.replace("(Profit target), model", f"({name}), model"))
    return result


def check(directory, suite):
    config = fixture.profile("lucid_e1" if suite == "Eval" else "lucid_f1")
    bot = config["bot"]
    build = "v49" if suite == "Eval" else "v10"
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
    timing = [row[24:] for row in (directory / "timing.log").read_text().splitlines()]
    assert len(timing) == 4
    assert sum(line[24:].startswith("entry return ") for line in ledger) == 1
    for line in ledger:
        rows.append(line)
        if line[24:].startswith("entry return "):
            rows.extend(line[:24] + row + "\n" for row in timing if "dispatch timing" in row)
        if line[24:].startswith("cash expected "):
            rows.append(line[:24] + diagnostics[1] + "\n")
    rows.extend("2026-12-21 11:20:00.000 " + line + "\n" for line in diagnostics)
    request["log"] = "".join(rows)
    result = replay(request)
    assert result["issues"] == [], result["issues"]
    # The same day with the strategy's scheduled exit instead of the target fill.
    exited = scheduled_exit(request["log"].splitlines(keepends=True), (directory / "exit.log").read_text().splitlines(), bot, build)
    result = replay(dict(request, log="".join(exited)))
    assert result["issues"] == [], result["issues"]
    delayed = list(windows_rows((directory / "delayed.log").read_text().splitlines()))
    assert any("signal skipped, TELEMETRY_V1 " in row for row in delayed)
    pending = replay(dict(request, log="".join(delayed + ledger)))
    assert pending["issues"] == [], pending["issues"]
    # Negative control. An unknown message must still be rejected.
    assert replay(dict(request, log=request["log"] + "2026-12-21 11:21:00.000 unknown diagnostic\n"))["issues"]
    print(f"PASS fleet_replay.py {bot} {build} direct, scheduled exit and delayed cash replay exit=0 issues=[]")


if __name__ == "__main__":
    check(Path(sys.argv[1]), sys.argv[2])
