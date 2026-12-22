#!/usr/bin/env bash
# Mirror recent MNQ minute files from one preconfigured SSH host alias, then restitch the live bars.
# Never echo remote output, names or diagnostics. The only output is one line of counts.
set -eu
exec 2>/dev/null
umask 077
LC_ALL=C
cd -- "$(dirname -- "$0")"
export ATS_TELEMETRY_DIR="${ATS_TELEMETRY_DIR:-$HOME/.local/state/ats_telemetry}"
map="${ATS_TELEMETRY_PULL_MAP:-$ATS_TELEMETRY_DIR/pull_map.tsv}"
target="${ATS_TELEMETRY_SSH_HOST:-}"
if [[ -z "$target" && -f "$map" ]]; then
    # Every host stores the same exchange bars, so the first mapped host is enough.
    while IFS=$'\t' read -r host _ || [[ -n "$host" ]]; do
        [[ "$host" =~ ^[[:space:]]*(#|$) ]] || { target=$host; break; }
    done < "$map"
fi
exec python3 -B - "$target" <<'PY'
import base64
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import schema
import store

MAX_COMMAND = 8000  # cmd.exe, the default Windows SSH shell, stops at 8191 characters.
MAX_REPLY = 16 * 1024 * 1024
NAME = re.compile(r"MNQ (03|06|09|12)-([0-9]{2})/([0-9]{8})\.Last\.ncd")


def remote_command(since):
    """Send the script without comments or indentation. Only an eight-digit date joins it."""
    source = re.sub(r"(?s)<#.*?#>", "", Path("vps_bars_pull.ps1").read_text(encoding="ascii"))
    lines = [s for s in map(str.strip, source.splitlines()) if s and not s.startswith("#")]
    script = "& {\n" + "\n".join(lines) + "\n} -SinceDate '" + since.strftime("%Y%m%d") + "'"
    encoded = base64.b64encode(script.encode("utf-16le")).decode("ascii")
    command = "powershell.exe -NoLogo -NoProfile -NonInteractive -EncodedCommand " + encoded
    if len(command) > MAX_COMMAND:
        raise ValueError("command too long")
    return command


def fetch(target, since):
    ssh = os.environ.get("ATS_TELEMETRY_SSH_BIN") or "ssh"
    command = ["timeout", "-k", "5", "120", ssh, "-T", "-oBatchMode=yes", "-oConnectionAttempts=1",
               "-oConnectTimeout=5", "-oStrictHostKeyChecking=yes",
               "-oUpdateHostKeys=no", "-oControlPath=none", "-oClearAllForwardings=yes",
               "-oForwardAgent=no", "-oForwardX11=no", target, remote_command(since)]
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        raw = proc.stdout.read(MAX_REPLY + 1)
    if proc.returncode or len(raw) > MAX_REPLY:
        raise ValueError("no usable reply")
    data = schema.strict_json(raw.decode("ascii"))
    unread = data.get("unread", 0)
    if not isinstance(data["files"], dict) or type(unread) is not int:
        raise ValueError("unexpected reply")
    return data["files"], unread


def keep(root, name, text):
    """Store one file. Only a valid file that is at least as complete replaces the cached one."""
    import ncd_bars

    match = NAME.fullmatch(name)
    if not match:
        raise ValueError("unexpected name")
    month, year, day = match.groups()
    if datetime.strptime(day, "%Y%m%d").weekday() == 5:
        return False  # The market is closed on Saturday.
    raw = base64.b64decode(text, validate=True)
    bars = len(ncd_bars.check_file(raw, day))
    path = root / f"MNQ_{month}-{year}" / f"{day}.Last.ncd"
    if path.exists():
        cached = path.read_bytes()
        try:
            if cached == raw or len(ncd_bars.check_file(cached, day)) > bars:
                return False
        except ValueError:
            pass
    store.write_private(path, raw)
    return True


def run(target):
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,62}", target):
        return 2
    import ncd_bars

    folder = store.state_dir() / "bars"
    root = folder / "ncd"
    root.mkdir(mode=0o700, parents=True, exist_ok=True)
    hist = Path(os.environ.get("ATS_TELEMETRY_HIST_PARQUET") or ncd_bars.HIST)
    result = {"ok": False, "pulled": 0, "skipped": 0, "errors": 0, "bars_through": None}
    try:
        hist_end = None
        if hist.is_file():
            import pandas as pd

            ts_max = pd.read_parquet(hist, columns=["time"])["time"].max()
            if pd.notna(ts_max):
                hist_end = ts_max.date()
        since = ncd_bars.pull_since(root, datetime.now(schema.CT).date(), hist_end=hist_end)
        files, result["errors"] = fetch(target, since)
        for name, text in files.items():
            try:
                result["pulled" if keep(root, name, text) else "skipped"] += 1
            except (ValueError, TypeError, OSError):
                result["errors"] += 1
    except Exception:
        result["errors"] += 1
    # Cached files still extend the history while the host is unreachable.
    if any(root.glob("*/*.ncd")):
        try:
            stitched = ncd_bars.build_stitched_bars(hist, root, folder / "MNQ_live_1m.parquet")
            result["bars_through"] = stitched["through"]
            result["errors"] += stitched["refused_files"]
        except Exception:
            result["errors"] += 1
    result["ok"] = not result["errors"]
    print(json.dumps(schema.sanitize_obj(result)))
    return 0 if result["ok"] else 1


try:
    sys.exit(run(sys.argv[1]))
except Exception:
    # A missing Python package or an unwritable folder. Diagnostics may name private paths.
    print('{"ok": false, "error": "unavailable"}')
    sys.exit(1)
PY
