#!/usr/bin/env python3
"""Validate the Thursday B0 handoff without evaluating shell input."""
from datetime import date, time, timedelta
from pathlib import Path
import re
import sys

BOT = "/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot"
FIXED = {
    "EVENING": "2026-12-17", "DAY": "2026-12-18", "BUILD": "v44", "PREV_ROUTE": "r2",
    "H": BOT + "/rehearsal_fe", "CH": BOT + "/cal_fe/tools",
    "START_CASH": "50565.08", "BASE_EXEC": "5",
}
TIMES = {
    "START_BY": "18:24:30", "PACE_UNTIL": "18:27", "WINDOW_OPEN": "18:29:30",
    "DRILL": "18:30", "ENTRY_LATEST": "18:33:00", "EXIT_LATEST": "18:45:00",
    "END_BY": "18:55:00",
}
FORMATS = {"PREV_RUN": r"[0-9a-f]{32}", "MVID": r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}"}


def settings(path):
    keys = FIXED.keys() | TIMES.keys() | FORMATS.keys()
    env = {}
    # In particular, reject CRLF. The watch's shell reader would retain the CR.
    for n, line in enumerate(path.read_bytes().decode("ascii").removesuffix("\n").split("\n"), 1):
        key, _, value = line.partition("=")
        if key not in keys or key in env or not re.fullmatch(r"[A-Za-z0-9_./:-]+", value):
            raise ValueError(f"invalid or repeated assignment on line {n}")
        env[key] = value
    if keys != env.keys():
        raise ValueError("missing " + ", ".join(sorted(keys - env.keys())))
    for key, pattern in FORMATS.items():
        if not re.fullmatch(pattern, env[key]) or not env[key].strip("0-"):
            raise ValueError(f"invalid {key}")
    if date.fromisoformat(env["EVENING"]) + timedelta(days=1) != date.fromisoformat(env["DAY"]):
        raise ValueError("wrong trading date")
    times = [time.fromisoformat(env[k]) for k in TIMES]
    if any(a >= b for a, b in zip(times, times[1:])):
        raise ValueError("deadlines out of order")
    for key, expected in (FIXED | TIMES).items():
        if env[key] != expected:
            raise ValueError(f"{key} disagrees with Thursday's runbook")
    return env


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("usage: check_env.py <run>/cal.env")
    try:
        settings(Path(sys.argv[1]))
    except (OSError, ValueError) as exc:
        sys.exit(f"STOP: cal.env: {exc}")
    print("B0 OK: 17 calibration settings")
