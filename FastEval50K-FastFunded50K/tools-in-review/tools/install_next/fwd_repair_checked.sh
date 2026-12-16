#!/usr/bin/env bash
# Check chart restoration in supervised A. Leave every rollover prompt for the owner.
# fwd_repair_checked.sh <Q> <M> <outdir> <logfile>
set -uCo pipefail
q="$1"; m="$2"; d="$3"; log="$4"; mkdir "$d" || exit 9
( set -C; : > "$log" ) || exit 9
. /mnt/data/ats-strategies-backtests/2026-12-03-regime-research/fwd/upkeep/fwd_env.sh || exit 9
okjob() { [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]; }
t="$(mktemp -d)" || exit 9
sed -e "s/^KEEP = \"__KEEP__\"$/KEEP = \"$m\"/" "$F/win/fwd_chart_close.py" > "$t/close.py" || exit 9
sed -e 's/^TEST = __TEST__ .*/TEST = False/' -e "s/12-26/$q/g; s/DEC26/$m/g" "$F/win/fwd_chart_up.py" > "$t/up.py" || exit 9
sed -e 's/^LIVE = __LIVE__$/LIVE = True/' -e "s/DEC26/$m/g" "$F/win/fwd_chart_mode.py" > "$t/mode.py" || exit 9
. "$(dirname -- "$0")/../guard_clear.sh" || exit 7
run() {   # run <name> <script> <outer timeout> <inner timeout>
  guard_clear
  timeout "$3" bash "$T/job.sh" "$2" "$4" 2>&1 | tr -d '\r' | python3 -I /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g' > "$d/$1.txt"; local ps=("${PIPESTATUS[@]}")
  cat "$d/$1.txt" >> "$log" || exit 9
  if [[ "${ps[*]}" != "0 0 0 0" ]] || ! okjob "$d/$1.txt"; then echo "forward job $1 not completed with [exit 0] (pipeline ${ps[*]})"; rm -rf "$t"; exit 9; fi
  echo "forward job $1: [exit 0]"
}
run close "$t/close.py" 900 600
run up "$t/up.py" 900 600
run mode "$t/mode.py" 600 300
rm -rf "$t"
grep -q '^one-minute charts:' "$d/mode.txt" && [ "$(grep -v '^[[:space:]]*$' "$d/mode.txt" | tail -2 | head -1)" = "done" ] || { echo "forward mode census or done line missing"; exit 9; }
# R112 I3: what the jobs certify: no unreadable chart configuration in the close; explicit TestCaptures False in any setup; exactly
# one ES and one NQ capture chart with an explicit False (or applied False) in the mode check, and both of those handles in the
# final census as the March 2027 one-minute charts.
python3 - "$d" "$m" <<'PY' || exit 9
import ast, re, sys
d, m = sys.argv[1], sys.argv[2]
close, up, mode = (open("%s/%s.txt" % (d, n), errors="replace").read().splitlines() for n in ("close", "up", "mode"))
bad = [l for l in close if re.match(r"chart \d+ .*\| configured: None\s*$", l)]
if bad: print("forward close met an unreadable chart configuration"); sys.exit(9)
for l in up:
    if " indicator settings: " in l and "'TestCaptures': False" not in l: print("forward setup without an explicit TestCaptures False"); sys.exit(9)
hs = {}
for root in ("ES", "NQ"):
    bl = [re.match(r"%s (\d+) before: .*\| CaptureRoot, TestCaptures = \('%s', (\w+)\)\s*$" % (root, root), l) for l in mode if l.startswith(root + " ") and " before: " in l]
    bl = [x for x in bl if x]
    if len(bl) != 1: print("forward mode: %s not exactly one chart with an explicit False" % root); sys.exit(9)
    hs[root] = int(bl[0].group(1))
    # R113 I3: an applied False counts only for the handle that was inspected
    ap = [l for l in mode if re.match(r"%s %d applied: CaptureRoot, TestCaptures = \('%s', False\)" % (root, hs[root], root), l)]
    if not (bl[0].group(2) == "False" or ap): print("forward mode: %s not exactly one chart with an explicit False" % root); sys.exit(9)
cen = [l for l in mode if l.startswith("one-minute charts: ")]
charts = ast.literal_eval(cen[-1][len("one-minute charts: "):]) if cen else []
for root in ("ES", "NQ"):
    if ("Chart - %s %s" % (root, m), hs[root]) not in [tuple(c) for c in charts]: print("forward census lacks the verified %s %s chart" % (root, m)); sys.exit(9)
print("forward charts verified: ES and NQ %s capture charts Live (explicit), both in the final census" % m)
PY
exit 0
