#!/usr/bin/env bash
# Mirror masked strategy logs from preconfigured SSH host aliases, then ingest each local snapshot.
# Never echo remote output, manifest text or diagnostics. Failures show public labels and a number.
set -eu
exec 2>/dev/null
umask 077
LC_ALL=C
cd -- "$(dirname -- "$0")"
export ATS_TELEMETRY_DIR="${ATS_TELEMETRY_DIR:-$HOME/.local/state/ats_telemetry}"
map="${ATS_TELEMETRY_PULL_MAP:-$ATS_TELEMETRY_DIR/pull_map.tsv}"
snapshots="$ATS_TELEMETRY_DIR/snapshots"
name='[A-Za-z][A-Za-z0-9_-]{0,62}'
row="^($name)"$'\t'"(lucid|boxcar|mffu|fundednext)"$'\t'"($name)"$'\t'
row+='(FastEval50K|FastFunded50K|FastEval50K_MFFU|FastFunded50K_MFFU)$'

# Print one guarded log. Exit 65 when the reply is refused, otherwise the SSH or remote exit code.
fetch() {
    python3 -B - "$@" <<'PY'
import base64
import os
import re
import subprocess
import sys
from pathlib import Path

import schema

BOTS = ("FastEval50K", "FastFunded50K", "FastEval50K_MFFU", "FastFunded50K_MFFU")
MAX_COMMAND = 8000  # cmd.exe, the default Windows SSH shell, stops at 8191 characters.
MAX_REPLY = 32 * 1024 * 1024


def remote_command(bot):
    """Send the script without comments or indentation. Only an allowlisted literal joins it."""
    source = re.sub(r"(?s)<#.*?#>", "", Path("vps_log_pull.ps1").read_text(encoding="ascii"))
    lines = [s for s in map(str.strip, source.splitlines()) if s and not s.startswith("#")]
    script = "& {\n" + "\n".join(lines) + "\n} -Bot '" + BOTS[BOTS.index(bot)] + "'"
    encoded = base64.b64encode(script.encode("utf-16le")).decode("ascii")
    command = "powershell.exe -NoLogo -NoProfile -NonInteractive -EncodedCommand " + encoded
    if len(command) > MAX_COMMAND:
        raise ValueError("command too long")
    return command


def run(target, alias, bot):
    if schema.label(target) != target or schema.label(alias) != alias:
        raise ValueError("private label")
    ssh = os.environ.get("ATS_TELEMETRY_SSH_BIN") or "ssh"
    command = ["timeout", "-k", "5", "120", ssh, "-T", "-oBatchMode=yes", "-oConnectionAttempts=1",
               "-oConnectTimeout=5", "-oStrictHostKeyChecking=yes",
               "-oUpdateHostKeys=no", "-oControlPath=none", "-oClearAllForwardings=yes",
               "-oForwardAgent=no", "-oForwardX11=no", target, remote_command(bot)]
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        raw = proc.stdout.read(MAX_REPLY + 1)
    if proc.returncode:
        return proc.returncode if proc.returncode > 0 else 128 - proc.returncode
    if len(raw) > MAX_REPLY:
        raise ValueError("oversized log")
    sys.stdout.buffer.write(schema.guard_log(raw))
    return 0


try:
    sys.exit(run(*sys.argv[1:]))
except Exception:
    sys.exit(65)
PY
}

scratch=
trap '[[ -z "$scratch" ]] || rm -f -- "$scratch"' EXIT
# Replace the snapshot only after the whole reply passed the guard.
pull() {
    local code=0
    scratch=$(mktemp "$snapshots/.pull.XXXXXXXX") || return 73
    fetch "$1" "$2" "$3" > "$scratch" || code=$?
    if (( ! code )); then
        chmod 600 -- "$scratch" && mv -fT -- "$scratch" "$4" || code=73
    fi
    rm -f -- "$scratch"
    return "$code"
}

mapfile -t rows < "$map" || exit 2
mkdir -p -- "$snapshots"
errors=0
declare -A seen=()
for i in "${!rows[@]}"; do
    [[ ! "${rows[i]}" =~ ^[[:space:]]*(#|$) ]] || continue
    if [[ ! "${rows[i]}" =~ $row ]]; then
        printf '{"error":"invalid pull map row","row":%d}\n' "$((i + 1))"
        errors=1
        continue
    fi
    target=${BASH_REMATCH[1]} firm=${BASH_REMATCH[2]} alias=${BASH_REMATCH[3]} bot=${BASH_REMATCH[4]}
    # Two hosts must never take turns overwriting one snapshot.
    if [[ -n "${seen[$alias/$bot]:-}" ]]; then
        printf '{"error":"duplicate alias and bot","row":%d}\n' "$((i + 1))"
        errors=1
        continue
    fi
    seen[$alias/$bot]=1
    snapshot="$snapshots/${alias}_$bot.log"
    code=0
    # The daily service stops after 10 minutes. Leave time for local evidence and the report.
    if (( SECONDS < 300 )); then
        pull "$target" "$alias" "$bot" "$snapshot" || code=$?
    else
        code=124
    fi
    if (( code )); then
        printf '{"alias":"%s","bot":"%s","error":"pull failed","status":%d}\n' "$alias" "$bot" "$code"
        errors=1
    fi
    # An earlier snapshot is still local evidence while the host is unreachable.
    if [[ -f "$snapshot" ]]; then
        python3 -B ingest.py --strategy-log "$snapshot" --firm "$firm" --alias "$alias" --bot "$bot" --json || errors=1
    fi
done
exit "$errors"
