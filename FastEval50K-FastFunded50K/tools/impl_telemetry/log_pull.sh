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
row+='(FastEval50K|FastFunded50K|FastEval50K_MFFU|FastFunded50K_MFFU)'
row+="("$'\t'"(broker_sim|real_money))?$"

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

# Archive a genuinely superseded snapshot lazily into snapshots/archive/ before replacement.
archive_if_superseded() {
    python3 -B - "$@" <<'PY'
import hashlib
import os
import re
import sys
import tempfile
from pathlib import Path

import schema

old_path = Path(sys.argv[1])
new_path = Path(sys.argv[2])
alias = sys.argv[3]
bot = sys.argv[4]

if not old_path.is_file():
    sys.exit(0)
old_bytes = old_path.read_bytes()
if not old_bytes:
    sys.exit(0)
new_bytes = new_path.read_bytes()

# 1. Identical or exact byte-prefix continuation -> no archive needed.
if new_bytes.startswith(old_bytes):
    sys.exit(0)

# 2. Rolling-tail continuation (16 MiB window): check if old suffix matches new prefix >= 1024 bytes.
# If matched AND the dropped prefix has no startup/banner/trade evidence, skip archiving.
if len(new_bytes) >= 1024:
    probe = new_bytes[:1024]
    idx = old_bytes.find(probe)
    if idx > 0 and new_bytes.startswith(old_bytes[idx:]):
        dropped = old_bytes[:idx].decode("utf-8", "replace")
        has_key_evidence = (
            "session close enabled=" in dropped
            or schema.BANNER.search(dropped) is not None
            or "submitting " in dropped
            or "TELEMETRY_V1 " in dropped
            or "recovery marker cleared" in dropped
            or "trading hours " in dropped
            or "watchdog stopped" in dropped
            or "cash confirmed " in dropped
            or "closed " in dropped
        )
        if not has_key_evidence:
            sys.exit(0)

text = old_bytes.decode("utf-8", "replace")
banners = schema.BANNER.findall(text)
build = banners[-1][1] if banners else "unknown"
dates = re.findall(r"^(\d{4}-\d\d-\d\d) \d\d:\d\d:\d\d\.\d{1,7} ", text, flags=re.M)
day = dates[-1] if dates else "unknown"

archive_dir = old_path.parent / "archive"
if not archive_dir.exists():
    archive_dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    os.chmod(archive_dir, 0o700)
else:
    cur_mode = archive_dir.stat().st_mode & 0o777
    if cur_mode & 0o077:
        os.chmod(archive_dir, cur_mode & 0o700)

stem = f"{alias}_{bot}_{build}_{day}"
old_sha = hashlib.sha256(old_bytes).hexdigest()
candidate = archive_dir / f"{stem}.log"
seq = 1
while candidate.exists():
    if hashlib.sha256(candidate.read_bytes()).hexdigest() == old_sha:
        sys.exit(0)
    seq += 1
    candidate = archive_dir / f"{stem}-{seq}.log"

fd, tmp = tempfile.mkstemp(dir=archive_dir, prefix=".arch.")
try:
    with os.fdopen(fd, "wb") as out:
        out.write(old_bytes)
        out.flush()
        os.fsync(out.fileno())
    os.chmod(tmp, 0o600)
    os.replace(tmp, candidate)
except BaseException:
    try:
        os.unlink(tmp)
    except OSError:
        pass
    raise
PY
}

scratch=
trap '[[ -z "$scratch" ]] || rm -f -- "$scratch"' EXIT
# Replace the snapshot only after the whole reply passed the guard and any superseded log was archived.
pull() {
    local code=0
    scratch=$(mktemp "$snapshots/.pull.XXXXXXXX") || return 73
    fetch "$1" "$2" "$3" > "$scratch" || code=$?
    if (( ! code )); then
        if ! archive_if_superseded "$4" "$scratch" "$2" "$3"; then
            code=73
        else
            chmod 600 -- "$scratch" && mv -fT -- "$scratch" "$4" || code=73
        fi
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
    mode=${BASH_REMATCH[6]}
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
        args=(--strategy-log "$snapshot" --firm "$firm" --alias "$alias" --bot "$bot")
        [[ -z "$mode" ]] || args+=(--trading-mode "$mode")
        python3 -B ingest.py "${args[@]}" --json || errors=1
    fi
done
exit "$errors"
