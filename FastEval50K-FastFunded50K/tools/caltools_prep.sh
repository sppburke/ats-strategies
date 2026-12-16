#!/usr/bin/env bash
# caltools_prep.sh: assemble bot/impl_caltools for I111 (calibration tools B1-B7 + automated supervisor) from the CURRENT rehearsal
# tools, right before the agent starts (so that any Wednesday corrections are included). Refuses to overwrite an existing folder.
set -euo pipefail
W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future; B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
H=$B/rehearsal; P=$B/impl_caltools
[ -e $P ] && { echo "exists: $P"; exit 1; }
mkdir -p $P/tools $P/v33 $P/reviews $P/evidence
for f in $H/*.py $H/*.sh $H/*.ps1; do cp -p "$f" $P/tools/; done
cp -p $H/RUNBOOK_1216_evening.md $H/FLAT_1216_checklist.md $P/tools/
cp -p $H/1215_sr_*.txt $P/evidence/ 2>/dev/null || true
cp -p $B/impl_v33/FastPass50K.cs $P/v33/FastPass50K_v33.cs
cp -p $B/impl_v33/CHANGES.md $B/impl_v33/RECOVERY.md $B/impl_v33/SCENARIOS.md $B/impl_v33/ANALYZER.md $P/v33/
cp -p $W/reports/R123_fastpass_tools39.md $P/reviews/R123_tools_review.md
cp -p $W/reports/R121_fastpass_tools38.md $P/reviews/R121_tools_review.md
cp -p $W/reports/R122_fastpass_live29.md $P/reviews/R122_code_review_v32.md
[ -s $W/reports/R124_fastpass_live30.md ] && cp -p $W/reports/R124_fastpass_live30.md $P/reviews/R124_code_review_v33.md
[ -s $W/reports/R125_fastpass_tools40.md ] && cp -p $W/reports/R125_fastpass_tools40.md $P/reviews/R125_tools_review.md
cp -rp $B/tests_1216 $P/tests_1216
cp -rp $B/tests_harness $P/harness
[ "$(sha256sum $P/v33/FastPass50K_v33.cs | cut -c1-64)" = f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd ] || { echo "v33 copy differs"; exit 1; }
echo "prepared $P: $(find $P -type f | wc -l) files"
