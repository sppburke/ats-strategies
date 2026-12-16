#!/usr/bin/env bash
# caltools_prep.sh: assemble bot/impl_caltools for I111 (calibration tools B1-B7 + automated supervisor + the rename of every tool to
# FastEval50K + the next installer, for FastEval50K v35) from the CURRENT rehearsal
# tools, right before the agent starts (so that any Wednesday corrections are included). Refuses to overwrite an existing folder.
set -euo pipefail
W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future; B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
H=$B/rehearsal; P=$B/impl_caltools
[ -e $P ] && { echo "exists: $P"; exit 1; }
[ -s $B/impl_v35/FastEval50K.cs ] && grep -q 'FastEval50K v35, module ' $B/impl_v35/FastEval50K.cs || { echo "no FastEval50K v35 yet"; exit 1; }
mkdir -p $P/tools/install_1216/outclear $P/v35 $P/reviews $P/evidence
for f in $H/*.py $H/*.sh $H/*.ps1; do cp -p "$f" $P/tools/; done
cp -p $H/RUNBOOK_1216_evening.md $H/FLAT_1216_checklist.md $P/tools/
I6=$B/install_1216; cp -p $I6/*.sh $I6/*.py $I6/*.json $I6/*.ps1 $P/tools/install_1216/; cp -p $I6/outclear/*.py $P/tools/install_1216/outclear/
cp -p $B/install_1214/sa_reopen_fastpass.py $B/compare_full.py $P/tools/
cp -p $H/1215_sr_*.txt $P/evidence/ 2>/dev/null || true
cp -p $B/impl_v35/FastEval50K.cs $P/v35/FastEval50K.cs; cp -p $B/impl_v35/FastPass50K_v34_original.cs $P/v35/FastPass50K_v34.cs
for f in CHANGES.md RECOVERY.md SCENARIOS.md ANALYZER.md; do cp -p $B/impl_v35/$f $P/v35/ 2>/dev/null; done
for x in R121_fastpass_tools38:R121_tools_review R123_fastpass_tools39:R123_tools_review R125_fastpass_tools40:R125_tools_review \
         R127_fastpass_tools41:R127_tools_review R122_fastpass_live29:R122_code_review_v32 R124_fastpass_live30:R124_code_review_v33 \
         R126_fastpass_live31:R126_code_review_v34 R128_fasteval_live32:R128_code_review_v35; do
  [ -s $W/reports/${x%%:*}.md ] && cp -p $W/reports/${x%%:*}.md $P/reviews/${x#*:}.md; done
cp -rp $B/tests_1216 $P/tests_1216
cp -rp $B/tests_harness $P/harness
echo "prepared $P: $(find $P -type f | wc -l) files"
