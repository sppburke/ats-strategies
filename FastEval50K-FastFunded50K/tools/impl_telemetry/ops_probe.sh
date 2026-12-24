#!/usr/bin/env bash
# One explicit, preconfigured SSH host alias. Never echo remote output or diagnostics.
set -eu
exec 2>/dev/null
umask 077
cd -- "$(dirname -- "$0")"
exec python3 -B - "${1:-${ATS_TELEMETRY_SSH_HOST:-}}" <<'PY'
import base64
import json
import re
import subprocess
import sys
import time
from pathlib import Path

import schema


def run():
    target = sys.argv[1]
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,62}", target):
        return 2
    command = ["ssh", "-T", "-oBatchMode=yes", "-oConnectionAttempts=1",
               "-oConnectTimeout=5", "-oStrictHostKeyChecking=yes",
               "-oUpdateHostKeys=no", "-oControlPath=none", "-oClearAllForwardings=yes",
               "-oForwardAgent=no", "-oForwardX11=no", target]

    def remote(cmd):
        return subprocess.run(command + [cmd], check=True, timeout=15,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL).stdout

    lines = Path("vps_ops_probe.ps1").read_text(encoding="ascii").splitlines()
    ps = "\n".join(line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#"))
    encoded = base64.b64encode(ps.encode("utf-16le")).decode("ascii")
    cmd = "powershell.exe -NoLogo -NoProfile -NonInteractive -EncodedCommand " + encoded
    if len(cmd) > 8000:
        return 1
    started = time.monotonic_ns()
    remote("cmd.exe /d /c exit 0")
    elapsed = (time.monotonic_ns() - started) / 1e6
    raw = remote(cmd)
    data = schema.strict_json(raw.decode("utf-8-sig"))
    keys = [k for k in schema.OPS_FIELDS if k not in ("status", "source", "stale", "watcherLatencyMs", "memberIndex")]
    snapshot = {k: data.get(k) for k in keys}
    snapshot.update(ts=data["ts"], sshRttMs=round(elapsed, 3), alias=target)
    clean, = schema.snapshots(snapshot, "ops_probe", {"alias": target}, None)
    print(json.dumps(schema.sanitize_obj({k: clean.get(k) for k in snapshot}), allow_nan=False))
    return 0


try:
    sys.exit(run())
except Exception:
    sys.exit(1)
PY
