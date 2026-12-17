# flat_env.sh: Thursday 17 Dec flat tests with v44 (FLAT_fe_checklist.md, DAY = the evening session's trading date)
DAY=2026-12-18
B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
H=$B/rehearsal_fe; C=$B/cal_fe
MVID=$(cat $B/install_fe/10_loaded_mvid.txt 2>/dev/null)   # I153 1.1: only after A1 has seeded v44's loaded module id
BUILD=$(sed -n 's/^BUILD=//p' $B/install_fe/target.env)
TAG=$(sed -n 's/^TAG=//p' $B/install_fe/target.env)
M() { python3 /mnt/data/orderflox-research/playback/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
# I153 1.5: SR returns box_ps.sh's own status (not echo's); SE keeps the accepted audit, the A10 release argument, every FAIL and the
# VERDICT (the evaluator prints the audit/release lines first) and returns the evaluator's status (not cut's).
SR() { f=$H/${TAG}_sr_$1_$(TZ=America/Chicago date +%H%M%S).txt; bash $H/box_ps.sh $H/state_read.ps1 90 "" > $f 2>&1; local rc=$?; echo "SR $1 exit $rc -> ${f##*/}"; return $rc; }
SE() { local stage=$1; shift; python3 $H/state_eval.py $stage $f --day $DAY "$@" 2>&1 | grep -E '^(accepted audit |A10 release argument |FAIL|VERDICT )' | cut -c1-220; return "${PIPESTATUS[0]}"; }
LOGF() { printf -- '- %s: %s\n' "$(TZ=America/Chicago date '+%H:%M CT %-d %b')" "$*" >> /mnt/data/ats-strategies-backtests/2026-12-08-per-future/LOG.md; }
