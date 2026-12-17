#!/usr/bin/env bash
# Only the sanitized summary reaches the terminal. Never trace state or job output.
set +x
set -uo pipefail
umask 077
stop() { printf 'STOP: %s\n' "$1"; exit "${2:-9}"; }
[[ $# == 1 && $1 =~ ^v[0-9]{1,6}_[0-9]{4}$ ]] || stop 'expected a version_date tag like v43_1216' 2
tag=$1
here=$(cd -- "$(dirname -- "$0")" && pwd -P) || stop 'archive location'
bot=$(cd "$here/../.." && pwd -P) || stop 'bot location'
H=$bot/rehearsal_fe
post=$bot/install_fe/12_state_check.py
tools=/mnt/data/orderflox-research
guard=$tools/box/guard.sh
job=$tools/box/a7/job.sh
mask=$tools/playback/mask.py
mover=$here/archive_state_fe.ps1
reader=$H/fp_5_remove_old_check.py
for file in "$guard" "$job" "$mask" "$H/box_ps.sh" "$H/state_read.ps1" "$H/runs_check.py" "$reader" "$mover" "$post"; do
    [[ -f $file && -r $file && -s $file ]] || stop 'required check or transport unavailable'
done
IFS= read -r header < "$post" || stop 'step 12 job unreadable'
[[ $header == '# timeout=60' ]] || stop 'unexpected step 12 job'

# guard.sh has inverted exit codes. Also reserve enough time to finish the call.
guard_clear() {
    local msg rc
    msg=$(bash "$guard" 2>&1); rc=$?
    [[ $rc == 1 && -z $msg ]] || stop 'guard active or unreadable' 7
    python3 -I - "$1" 2>/dev/null <<'PY' || stop 'guard window or clock error' 7
import datetime as dt, sys
from zoneinfo import ZoneInfo
ct = ZoneInfo("America/Chicago")
start = dt.datetime.now(ct)
for minute in range((start.second + int(sys.argv[1])) // 60 + 1):
    t = dt.datetime.fromtimestamp(start.timestamp() + 60 * minute, ct)
    m = t.hour * 100 + t.minute
    if (t.weekday() < 5 and (625 <= m <= 645 or 725 <= m <= 745 or 810 <= m <= 830)
        or t.weekday() == 5 and 955 <= m <= 1020 or str(t.date()) == "2026-12-14" and m <= 640):
        sys.exit(7)
PY
}

# job.sh can return zero on a timeout. Require exactly one positive result
# and its final exit marker. Discard step 12's predecessor inventory privately.
check_job() {
    local first
    IFS= read -r first < "$1" && [[ $first == "# timeout=$2" ]] || return 1
    timeout -k 5 "$(($2+90))" bash "$job" "$1" "$2" 2>&1 |
        tr -d '\r' | python3 -I "$mask" 2>/dev/null | sed -E 's/DEMO[0-9]+/DEMO/g' |
        awk -v want="$3" '
            /^[[:space:]]*$/ {next}
            done {bad=1}
            $0==want {seen++; next}
            $0=="[exit 0]" {done=1; next}
            want=="DEMO files now: 0" && !seen && /^FastPass50K: DEMO\.[A-Za-z0-9_.-]+ [0-9]+ bytes$/ {next}
            {bad=1}
            END {exit (bad || seen!=1 || !done)}'
}

# Use just the existing read-only account lookup, Grid and scan. Stop before
# audit/report and all row actions. Accept disabled rows and removed rows alike.
tmp=$(mktemp -d) || stop 'local scratch unavailable'
trap 'rm -f -- "$tmp/rows.py"; rmdir -- "$tmp"' EXIT
awk '/^def audit\(/ {found=1; exit} {print} END {exit !found}' "$reader" > "$tmp/rows.py" || stop 'grid reader unavailable'
cat >> "$tmp/rows.py" <<'PY' || stop 'grid check unavailable'
import contextlib, io, ntui

class ArchiveGrid(Grid):
    def read(self, index):
        row, box = super().read(index)
        if row.state is None:
            raise Stop("unreadable checkbox")
        if row.state:
            # The rehearsal reader normally gets the strategy only for DEMO.
            name = row.strategy or cell_text(self.cell(index, "strategy"))
            if not name.strip() or STRATEGY.casefold() in name.casefold():
                raise Stop("enabled or unidentified strategy")
        return row, box

# As the reader's run(): enlarge the Control Center for the scan and restore its size afterwards.
# In a small window the grid realizes ~3 rows and the 5% pages stop overlapping (found live 16 Dec 18:38).
import win32gui
cc = ntui.control_center()
h = cc.handle
old = win32gui.GetWindowRect(h)
win32gui.MoveWindow(h, 0, 0, 1900, 950, True)
time.sleep(1.5)
try:
    cc.set_focus()
    with contextlib.redirect_stdout(io.StringIO()):
        rows, _, count, error = scan(ArchiveGrid(cc))
finally:
    win32gui.MoveWindow(h, old[0], old[1], old[2] - old[0], old[3] - old[1], True)
if error or not count or len(rows) != count:
    sys.exit("STOP: enabled or unreadable row")
print("FastEval50K OFF")
PY
guard_clear 395
check_job "$tmp/rows.py" 300 'FastEval50K OFF' || stop 'enabled row or incomplete grid check'

# Reserve both calls. The reader follows links, so check before it opens files.
guard_clear 220
check=$(timeout -k 5 90 bash "$H/box_ps.sh" "$mover" 60 CHECK 2>&1); rc=$?
[[ $check != 'STOP: ambiguous state' ]] || stop 'ambiguous state'
[[ $rc == 0 && $check == 'PATHS OK' ]] || stop 'paths'

# box_ps.sh already strips CR and applies both masks. Keep the full read in
# memory and give runs_check.py a private stream, with no SINCE cutoff.
state=$(timeout -k 5 120 bash "$H/box_ps.sh" "$H/state_read.ps1" 90 "" 2>&1) || stop 'state read failed'
result=$(printf '%s\n' "$state" | python3 -IB "$H/runs_check.py" /dev/stdin 2>&1) || stop 'runs not verified stopped'
printf '%s\n' "$result" | awk '
    !done && /^run [0-9a-f]{8}: stop [0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3} \(recovery required=(True|False), stateOk=(True|False), validated=(True|False)\)$/ {runs++; next}
    !done && runs && $0=="ALL RUNS STOPPED ("runs" runs)" {done=1; next}
    {bad=1}
    END {exit (bad || !done)}' || stop 'missing stopped result'

# Consume the state_read.ps1 fields in order. runs_check verifies the log
# contents and counts but keeps only the first occurrence of each key.
fields=$(printf '%s\n' "$state" | python3 -I - 3<&0 2>/dev/null <<'PY'
import re, sys
from collections import deque
lines = deque(open(3, encoding="utf-8").read().split("\n")[:-1])
def field(key, pattern):
    name, sep, value = lines.popleft().partition("=")
    if not sep or name != key or not re.fullmatch(pattern, value):
        sys.exit(1)
    return value

utc = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{7}Z"
number, flag = r"[0-9]+", "True|False"
field("nowUtc", utc)
field("records", "1")
suffixes = ("txt.heartbeat", "log", "lock", "manual", "manual.gate")
for suffix in suffixes:
    field("files." + suffix, number)
for suffix in suffixes:
    field("stem." + suffix, "True" if suffix in ("log", "lock") else flag)
count = int(field("recmeta.lines", number))
accounts = int(field("recmeta.accountLines", "0|1"))
for _ in range(count):
    if lines[0].startswith("rec."):
        lines.popleft()  # opaque record line
    else:
        field("recmeta.accountMatchesStem", flag)
        accounts -= 1
if accounts:
    sys.exit(1)

def heartbeat(prefix):
    seen = {}
    while lines[0].startswith(prefix):
        name = lines[0].partition("=")[0]
        key = name[len(prefix):]
        if not key or key in seen:
            sys.exit(1)
        seen[key] = field(name, r"[0-9a-f]{32}" if key == "run" else ".*")
    if "missing" in seen and seen != {"missing": "True"}:
        sys.exit(1)
    return seen.get("run")

if heartbeat("hb1.") != heartbeat("hb2."):
    sys.exit(1)
stamp = field("nowUtc2", utc)
field("log.count", number)
field("log.terminated", "True")
digest = field("log.sha256", "[0-9a-f]{64}")
for kind in ("startup", "drill", "manualOn"):
    field("id." + kind, r"[0-9]+/[0-9]+")
field("log.since", "")
field("log.sent", number)
if any(not line.startswith("log: ") for line in lines):
    sys.exit(1)
print(digest, stamp)
PY
) || stop 'ambiguous state read'
read -r digest utc <<< "$fields"
stamp=$(date -u -d "$utc" +%s 2>/dev/null) || stop 'invalid state time'
[[ $stamp =~ ^[0-9]{10}$ ]] || stop 'invalid state time'
unset state result

# Only these validated characters enter box_ps.sh's __SINCE__ substitution.
proof="$tag:OFF:STOPPED:$stamp:$digest"
guard_clear 255
out=$(timeout -k 5 90 bash "$H/box_ps.sh" "$mover" 60 "$proof" 2>&1); rc=$?
if [[ $rc != 0 ]]; then
    case $out in
        'STOP: proof'|'STOP: paths'|'STOP: destination exists'|'STOP: ambiguous state'|'STOP: lock'|'STOP: log'|'STOP: guard or stale read')
            printf '%s\n' "$out"; exit 9 ;;
        *) stop 'archive unconfirmed, inspect both folders before retrying' ;;
    esac
fi
printf '%s\n' "$out" | awk -v tag="$tag" '
    BEGIN {
        split(".txt .log .lock .manual .gate .heartbeat", ext)
        for (i in ext) rank[ext[i]]=i+0
    }
    !moved && ($1 in rank) && $2~/^[1-9][0-9]*$/ && $0==$1" "$2 {
        if (rank[$1]<=last || $2>2147483647) bad=1
        last=rank[$1]
        if (last<=3) required++
        subtotal+=$2
        next
    }
    !moved && $2~/^[1-9][0-9]*$/ && $0=="ARCHIVED "$2" files to FastEval50K_archive\\"tag {
        if (required!=3 || subtotal>$2) bad=1
        moved=1; next
    }
    moved && !empty && $0=="DEMO files now: 0" {empty=1; next}
    {bad=1}
    END {exit (bad || !empty)}' || stop 'archive response unconfirmed, inspect both folders'

guard_clear 155
check_job "$post" 60 'DEMO files now: 0' || stop 'files moved but step 12 did not confirm zero'
printf '%s\n' "$out"
