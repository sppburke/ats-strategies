#!/usr/bin/env bash
# Install the staged FastEval50K once in the CT break. Steps 2-3 and 5-10 follow R127.
umask 077
export TZ=America/Chicago
set -uCo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; PB=/mnt/data/orderflox-research/playback
R0=/mnt/data/ats-strategies-backtests/2026-12-03-regime-research; F=$R0/fwd; P=$R0/playback; U=$R0/paper/box/upkeep; R=$R0/paper/box/restore
PFW=/mnt/data/ats-strategies-backtests/2026-12-08-per-future; B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
D=$(cd -- "$(dirname -- "$0")" && pwd)
H=$(dirname "$D")
[[ ${1:-} == "$(date +%F)" && $# == 3 ]] || exit 2
I=$D/$1
tag=${1//-/}
export TMPDIR=$I
M() { python3 -I $PB/mask.py | sed -E 's/DEMO[0-9]+/DEMO/g'; }
say() { echo "$(TZ=America/Chicago date +%H:%M:%S) CT  $*"; }
stop() { say "STOP at step ${STEP:-?}: $*"; exit 9; }
job_ok() {   # R102 7.7: the box script's own result is the LAST non-empty line "[exit 0]"; a job.sh timeout line fails
  [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]
}
step() { STEP=$1; shift; say "$STEP $*"; }

. "$H/guard_clear.sh" || exit 7
accepted=$(python3 "$D/pins.py" verify_stage "$@") || stop "unexpected stage"
read -r prev r audit pin module <<<"$accepted"
. "$I/target.env" || stop "no target.env"
guard_clear
hm=$(TZ=America/Chicago date +%H%M); dow=$(TZ=America/Chicago date +%u)
if { [ "$dow" -gt 5 ] || [ "$hm" -lt 1600 ] || [ "$hm" -gt 1650 ]; }; then stop "outside the 16:00-16:50 CT weekday break"; fi

[[ ! -e $I/10_loaded_mvid.txt && ! -e $I/10_seed_attempt.txt && ! -e $I/qualified ]] || stop "installation evidence already exists"
mkdir "$I/started" || stop "installation already attempted"
if step 1 "verify stopped predecessor and remove the old disabled DEMO row"; then
  bash "$H/box_ps.sh" "$I/old_read.ps1" 90 > "$I/01_old.txt" || stop "old SR"
  python3 "$H/runs_check.py" "$I/01_old.txt" || stop "old shutdown"
  python3 "$I/old_eval.py" stopped "$I/01_old.txt" --day "$prev" --run "$r" --route r2 --expect-recovery False --min-audit "$audit" --mvid "$module" --build v33 || stop "v33 A12"
  python3 "$D/pins.py" bind "$I" "$I/01_old.txt" "$BUILD" || stop "predecessor continuity"
  sed -e 's/FastEval50K/FastPass50K/g' -e 's/__MODE__/FLAT/' -e 's/^FLAT_PROOF = None/FLAT_PROOF = "v33"/' -e "s/__DAY__/$prev/" -e "s/__RUN__/$r/" -e "s/__STOP_PIN__/$pin/" "$H/demo_reconcile2.py" > "$I/old_flat.py" || stop "old job preparation"
  guard_clear
  timeout 400 bash "$T/job.sh" "$I/old_flat.py" 300 2>&1 | tr -d '\r' | M > "$I/01_flat.txt" || stop "old account pipeline"
  job_ok "$I/01_flat.txt" && grep -Fx 'RESULT: RECONCILED' "$I/01_flat.txt" || stop "old FLAT"
  bash "$H/box_ps.sh" "$D/empty.ps1" 60 | grep -x 'DEMO files now: 0' || stop "new state folder"
  for a in remove check; do
    f=$I/01_$a.txt
    guard_clear
    timeout 400 bash "$T/job.sh" "$I/old_$a.py" 300 2>&1 | tr -d '\r' | M > "$f" || stop "$a pipeline"
    job_ok "$f" || stop "old row $a"
  done
  grep -Fx -e 'Old row already absent, require CHECK' -e 'RESULT: old DEMO FastPass50K row removed; rows 271 -> 270; every other row unchanged and off' "$I/01_remove.txt" &&
    grep -Fx 'DEMO FastPass50K rows: 0 | rows 270' "$I/01_check.txt" &&
    grep -Fx 'enabled accounts: []' "$I/01_check.txt" || stop "old row check"
fi

if step 2 "forward charts close"; then
  t=$(mktemp -d) || stop "forward directory"; sed -e 's/^KEEP = "__KEEP__"$/KEEP = "NONE"/' "$F/win/fwd_chart_close.py" > "$t/close.py" || stop "forward template"
  grep -q '^KEEP = "NONE"$' $t/close.py || stop "KEEP not set"
  guard_clear
  timeout 900 bash $T/job.sh $t/close.py 600 2>&1 | tr -d '\r' | M > $I/02_fwd_close.txt; jr=$?; rm -rf $t; [ $jr -eq 0 ] || stop "job pipeline failed (02_fwd_close.txt)"
  job_ok $I/02_fwd_close.txt && grep -q '^closed:' $I/02_fwd_close.txt || stop "forward close not confirmed"; grep -E '^closed:|^kept:' $I/02_fwd_close.txt
  # R113 I3: an unreadable chart configuration is kept open by the close script; nothing is compiled while any one-minute ES or NQ chart remains
  ! grep -qE '^chart [0-9]+ .*\| configured: None[[:space:]]*$' $I/02_fwd_close.txt || stop "forward close met an unreadable chart configuration (chart kept open)"
  grep -qx 'kept: \[\]' $I/02_fwd_close.txt || stop "a one-minute ES or NQ chart is still open after the forward close"
  # R114 I3: positive evidence: exactly the ES and NQ MAR27 capture charts were closed (a chart whose interval cannot be read is skipped silently)
  python3 -I - $I/02_fwd_close.txt <<'PY2' || stop "forward close: no positive evidence that exactly the ES and NQ MAR27 capture charts were closed"
import ast, sys
L = [l for l in open(sys.argv[1]) if l.startswith("closed: ")]
c = ast.literal_eval(L[0][len("closed: "):]) if len(L) == 1 else None
t = sorted(x[0] for x in c) if isinstance(c, list) and all(isinstance(x, tuple) and len(x) == 2 for x in c) else None
print("closed charts:", t)
sys.exit(0 if t == ["Chart - ES MAR27", "Chart - NQ MAR27"] else 1)
PY2
fi

if step 3 "paper chart close"; then
  guard_clear
  timeout 300 bash $T/job.sh $P/chart_close.py 120 2>&1 | tr -d '\r' | M > $I/03_paper_close.txt || stop "job pipeline failed (03_paper_close.txt)"
  job_ok $I/03_paper_close.txt && grep -q "^label charts after: 0" $I/03_paper_close.txt || stop "paper chart did not close"; echo "label charts after: 0"
fi

if step 4 "archive old strategy and place new file"; then
  guard_clear
  bash "$T/put.sh" "$I/$NAME.cs" "C:/ats/${NAME}_$EVENING.cs" 2>&1 | M > "$I/04_put.log" || stop "upload"
  bash "$H/box_ps.sh" "$I/04_place.ps1" 90 > "$I/04_place.txt" || stop "archive or placement"
  grep -Fx "placed: $NEW" "$I/04_place.txt" || stop "placement hash"
fi

if step 5 "compile and check the build"; then
  guard_clear
  timeout 500 bash $T/job.sh $S/a7/win/ns_compile5.py 360 2>&1 | tr -d '\r' | M > $I/05_compile.txt || stop "job pipeline failed (05_compile.txt)"
  grep -E "compiled|not rewritten" $I/05_compile.txt
  job_ok $I/05_compile.txt && grep -q "compiled: Custom.dll rewritten" $I/05_compile.txt || stop "Custom.dll not rewritten"
  timeout 60 tail -f /dev/null                                    # NinjaTrader may write the DLL a second time; let it settle
  cat > "$I/05_strings.ps1" <<PS || stop "build string script"
\$ErrorActionPreference = 'Stop'
\$dll = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll'
\$fs = New-Object IO.FileStream(\$dll, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite); \$ms = New-Object IO.MemoryStream; \$fs.CopyTo(\$ms); \$fs.Close(); \$b = \$ms.ToArray()
\$u0 = [Text.Encoding]::Unicode.GetString(\$b, 0, \$b.Length - (\$b.Length % 2)); \$u1 = [Text.Encoding]::Unicode.GetString(\$b, 1, \$b.Length - 1 - ((\$b.Length - 1) % 2))
function Has(\$t) { return \$u0.Contains(\$t) -or \$u1.Contains(\$t) }
"dll written " + (Get-Item -LiteralPath \$dll).LastWriteTime.ToString('HH:mm:ss')
"new text: " + (Has '$CHECK')
PS
  # R105 7.3: every producer's whole pipeline is checked before its output is used, and nothing truncates a producer.
  guard_clear
  o=$(A7_TIMEOUT=60 bash $T/run.sh $I/05_strings.ps1 2>&1 | tr -d '\r' | grep -v -E '<Objs|^#< CLIXML' | M) || stop "build string read failed"; echo "$o" | tail -2
  grep -q "^new text: True" <<<"$o" || stop "new build does not contain the new text"
  guard_clear
  A7_TIMEOUT=60 bash $T/run.sh $S/ofx/dll.ps1 2>&1 | tr -d '\r' | M > $I/05_dll_raw.txt || stop "DLL hash read failed"
  dll_identity() {
    python3 -I - "$I/05_dll_raw.txt" <<'PYDLL'
import re, sys
raw = open(sys.argv[1], 'rb').read().decode('ascii')
tokens = re.findall('[0-9a-fA-F]{64}', raw)
if len(tokens)!=1 or not re.match(r'^[a-f0-9]{64}(?:[ \t]|\n|$)', raw) or '\0' in raw:
    sys.exit('ambiguous DLL capture')
print(tokens[0])
PYDLL
  }
  DG=$(dll_identity) || stop "DLL raw"
  cat "$I/05_dll_raw.txt" > "$I/05_dll.txt" || stop "DLL copy"
  [[ "$DG" =~ ^[0-9a-f]{64}$ ]] || stop "no DLL hash"
  # R104 7.3: the module version id of the DLL on disk, for the build line the strategy writes at startup (state_eval --mvid).
  bash $H/box_ps.sh $D/mvid.ps1 60 > $I/05_mvid_raw.txt || stop "DLL module version id read failed"
  disk=$(grep '^dll module version id: ' "$I/05_mvid_raw.txt") || stop "MVID raw"
  [[ $disk =~ ^dll\ module\ version\ id:\ [0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$ ]] || stop "ambiguous MVID"
  printf '%s\n' "$disk" > "$I/05_mvid.txt" || stop "MVID copy"
  verify_compile() {
    cmp "$I/05_dll_raw.txt" "$I/05_dll.txt" &&
    grep '^dll module version id: ' "$I/05_mvid_raw.txt" | cmp - "$I/05_mvid.txt" &&
    [[ $(dll_identity) == "$DG" && $(cat "$I/05_mvid.txt") == "$disk" ]] ||
      stop "compile evidence changed"
  }
  verify_compile
fi

if step 6 "paper test expects the new build"; then
  verify_compile
  [[ ! -e $I/06_expected_before.txt && ! -L $I/06_expected_before.txt ]] &&
    cat "$U/expected_dll_sha256.txt" > "$I/06_expected_before.txt" &&
    cmp -s "$U/expected_dll_sha256.txt" "$I/06_expected_before.txt" || stop "paper configuration backup"
  printf '%s\n' "$DG" > $U/expected_dll_sha256.txt.tmp && chmod --reference=$U/expected_dll_sha256.txt $U/expected_dll_sha256.txt.tmp && mv -f $U/expected_dll_sha256.txt.tmp $U/expected_dll_sha256.txt || stop "expected DLL not written"
  echo "paper expected now: $(cut -c1-16 $U/expected_dll_sha256.txt)"
fi

if step 7 "paper restore"; then
  # R102 7.3: read the paper settings in a subshell. Sourcing common.sh here redefined B, T, R, U, L and say() for every later step.
  pc=$( . "$U/common.sh" > /dev/null 2>&1; printf '%s\n%s' "$ATS_LABEL_TITLE" "$ATS_LABEL_INSTRUMENT" ) || stop "paper configuration unavailable"
  ATS_LABEL_TITLE=$(sed -n 1p <<<"$pc"); ATS_LABEL_INSTRUMENT=$(sed -n 2p <<<"$pc")
  [ -n "$ATS_LABEL_TITLE" ] && [ -n "$ATS_LABEL_INSTRUMENT" ] || stop "paper label settings empty"
  guard_clear
  ATS_LABEL_TITLE="$ATS_LABEL_TITLE" ATS_LABEL_INSTRUMENT="$ATS_LABEL_INSTRUMENT" timeout 1500 bash $R/restore.sh 2>&1 | tr -d '\r' | M > $I/07_paper_restore.txt; rs=("${PIPESTATUS[@]}"); echo "restore.sh exit ${rs[0]}"
  [ "${rs[0]}" -eq 0 ] && [ "${rs[1]}" -eq 0 ] && [ "${rs[2]}" -eq 0 ] || stop "paper restore pipeline failed (${rs[*]})"   # R107 2.3
  chk=$I/07_check.py; sed -e 's/__TITLE__/'"$ATS_LABEL_TITLE"'/' $R/rf_chart_check.py > "$chk" || stop "paper check template"
  guard_clear
  timeout 240 bash $T/job.sh $chk 90 2>&1 | tr -d '\r' | M > $I/07_paper_check.txt; jr=$?; [ $jr -eq 0 ] || stop "job pipeline failed (07_paper_check.txt)"
  grep -E "INDICATOR|still open" $I/07_paper_check.txt
  job_ok $I/07_paper_check.txt && grep -qx 'INDICATOR=1' $I/07_paper_check.txt || stop "paper indicator not confirmed"
fi

if step 8 "forward repair"; then
  repair_log=$F/logs/repair_fasteval_$(TZ=America/Chicago date +%Y%m%d_%H%M%S).log
  # R110 2.3: check close, setup and mode jobs, leaving prompts alone
  bash $D/fwd_repair_checked.sh 03-27 MAR27 $I/08_fwd "$repair_log" > $I/08_fwd_repair_checked.txt 2>&1; rr=$?
  [ $rr -eq 0 ] || [ $rr -eq 3 ] || stop "forward repair capture"
  cat $I/08_fwd_repair_checked.txt | M | cut -c1-160; echo "checked repair exit $rr"
  grep -E '^(ES|NQ) (already Live|[0-9]+ applied)|^one-minute charts:|ROLLOVER_WARNINGS' "$repair_log" | M | cut -c1-200
  [[ ! -e "$I/08_fwd_repair.log" && ! -L "$I/08_fwd_repair.log" ]] &&
    cat "$repair_log" > "$I/08_fwd_repair.log" &&
    cmp -s "$repair_log" "$I/08_fwd_repair.log" || stop "forward evidence copy"
  grep -qE '^ES (already Live|[0-9]+ applied)' "$repair_log" && grep -qE '^NQ (already Live|[0-9]+ applied)' "$repair_log" || stop "forward charts not confirmed Live"
  guard_clear
  if o=$(bash $R0/paper/box/tools/run.sh "$F/hb_preflight.ps1" 2>&1 | tr -d '\r'); then echo "$o" | grep '^FWD2' | M | cut -c1-230   # information only
  else echo "forward heartbeat preflight did not complete (its output is not used)"; fi   # R109 2.3
fi

if step 9 "build snapshot and fresh Analyzer"; then
  guard_clear
  timeout 700 bash $PFW/lib/build_snap.sh --wait > $I/09_build_snap.txt 2>&1 || stop "snapshot capture"; tail -1 $I/09_build_snap.txt | cut -c1-160
  # R103 7.3: the snapshot must show the intended source and the DLL compiled in step 5.
  raw=$(sed -n 's/^RAW //p' $I/09_build_snap.txt | tail -1) || stop "snapshot path"
  verify_compile
  python3 - "$PFW/$raw" "$NEW" "$DG" <<'PY' > $I/09_snapshot_check.txt 2>&1 || { cat $I/09_snapshot_check.txt; stop "snapshot does not show the intended build"; }
import json, sys
d = json.load(open(sys.argv[1])); src = d["strategies"].get("Strategies/FastEval50K.cs", {}).get("sha256", "")
if "Strategies/FastPass50K.cs" in d["strategies"]: sys.exit("legacy strategy remains")
dll = d["dll"]["sha256"]
print("snapshot FastEval50K.cs", src[:16], "| DLL", dll[:16])
if src.lower() != sys.argv[2].lower(): print("FastEval50K.cs in the snapshot is not NEW"); sys.exit(1)
if dll.lower() != sys.argv[3].lower(): print("DLL in the snapshot is not the step-5 DLL"); sys.exit(1)
print("SNAPSHOT OK")
PY
  cat $I/09_snapshot_check.txt
  guard_clear
  timeout 400 bash $T/job.sh $H/sa_reopen_fastpass.py 240 2>&1 | tr -d '\r' | M > $I/09_sa_reopen.txt || stop "job pipeline failed (09_sa_reopen.txt)"
  grep -E "FOUND|MISSING|PICKER" $I/09_sa_reopen.txt
  job_ok "$I/09_sa_reopen.txt" && ! grep -Eq '^(STOP|MISSING |PF PICKER MISSING)' "$I/09_sa_reopen.txt" &&
    [[ $(grep -cFx 'PF PICKER OK' "$I/09_sa_reopen.txt") == 1 ]] || stop "FastEval50K not in the fresh Analyzer"
fi

run_queue() {
  local role=$1 src=$I/$1.json t0 sfx rid csv dir q1
  t0=$(date -d '2 minutes ago' '+%Y-%m-%d %H:%M')
  sfx=$(date +%Y%m%d%H%M%S%N | cut -c1-17)
  rid=fasteval_eval_${role}_${tag}_$sfx
  dir=$I/$rid
  mkdir "$dir" || stop "attempt destination exists"
  q1=$dir/eval_queue_attempt.json
  csv="C:/ats/results/fp_eval_${role}_${tag}_$sfx.csv"
  python3 "$D/pins.py" attempt "$src" "$q1" "$role" "$tag" "$sfx" || stop "wrong queue"
  set -- "$q1" "$rid" "$csv" "$dir/eval.csv"
  if [[ $role == base ]]; then
    [[ ! -e $I/10_loaded_mvid.txt && ! -e $I/10_seed_output_verified.txt ]] || stop "unexpected seed"
    printf '%s\n' "$rid" > "$I/10_seed_attempt.txt" || stop "first attempt not pinned"
  else
    python3 "$D/pins.py" seed "$I" "$BUILD" || stop "missing or changed first Output"
  fi
  python3 "$D/pins.py" verify "$1" "$role" "$tag" "$sfx" || stop "attempt changed"
  guard_clear
  bash $T/put.sh "$1" C:/ats/queue.json > /dev/null || stop "queue upload failed ($2)"
  # R107 2.1: the Output window is cleared and verified free of any "FastEval50K v" line right before this attempt
  guard_clear
  timeout 150 bash $T/job.sh $D/outclear/output_clear.py 90 2>&1 | tr -d '\r' | M > "${4%.csv}_outclear.txt" || stop "job pipeline failed (output clear, $2)"
  grep -E "^before clear|^after clear|^OUTPUT CLEARED|^STOP" "${4%.csv}_outclear.txt" | cut -c1-160
  job_ok "${4%.csv}_outclear.txt" && grep -q "^OUTPUT CLEARED" "${4%.csv}_outclear.txt" || stop "NinjaScript Output not verified clear ($2)"
  local wh; wh=$(sed -n 's/^window handle: //p' "${4%.csv}_outclear.txt"); [[ "$wh" =~ ^[0-9]+$ ]] || stop "no Output window handle ($2)"
  local lsince luntil proof baseline=${4%.csv}_ntlog_before.txt
  lsince=$(date -d '2 seconds ago' '+%Y-%m-%d %H:%M:%S') || stop "attempt start"
  bash "$H/box_ps.sh" "$D/ntlog_count.ps1" 60 "$lsince,before" > "$baseline" || stop "platform log baseline"
  proof=$(python3 "$D/coverage.py" - "$lsince" before "$baseline") || stop "invalid platform log baseline"
  guard_clear
  local so; so=$(timeout 120 bash $T/job.sh $F/upkeep/start_runner.py 50 2>&1 | tr -d '\r' | M) || stop "runner start pipeline failed ($2)"
  grep -E "started|pid" <<<"$so" | cut -c1-120
  grep -q "^runner started, pid" <<<"$so" && [ "$(grep -v '^[[:space:]]*$' <<<"$so" | tail -1)" = "[exit 0]" ] || stop "runner not confirmed started ($2)"
  local end=$(( $(date +%s) + 2400 )) o=""
  while [ "$(date +%s)" -lt "$end" ]; do
    guard_clear
    local po; if po=$(A7_TIMEOUT=60 bash $T/run.sh $F/upkeep/status_runner.ps1 2>&1 | tr -d '\r'); then o=$(grep -E 'PROGRESS' <<<"$po"); fi   # R109 2.3: only a completed read counts
    grep -q "done=1 of 1" <<<"$o" && break; timeout 20 tail -f /dev/null
  done
  guard_clear
  local sro sr; sro=$(A7_TIMEOUT=120 bash $T/run.sh "$F/upkeep/stop_runner.ps1" 2>&1 | tr -d '\r') || stop "runner stop command failed ($2)"   # R105 7.3
  sr=$(grep "alive after" <<<"$sro"); echo "$sr"
  grep -q "^alive after wait: 0$" <<<"$sr" || stop "runner not confirmed stopped ($2)"   # R103 7.7
  # R107 2.2: relevant errors over the complete unfiltered NinjaTrader log window of this attempt (counts only)
  luntil=$(date -d '3 seconds' '+%Y-%m-%d %H:%M:%S') || stop "attempt end"
  bash "$H/box_ps.sh" "$D/ntlog_count.ps1" 60 "$lsince,$luntil,$proof" > "${4%.csv}_ntlog_count.txt" || stop "NinjaTrader log count failed ($2)"
  python3 "$D/coverage.py" "${4%.csv}_ntlog_count.txt" "$lsince" "$luntil" "$baseline" || stop "unverified platform log interval ($2)"
  grep -q "done=1 of 1" <<<"$o" || stop "Analyzer run $2 did not finish"
  for evidence in "$4" "${4%.csv}_meta.json" "${4%.csv}_output.txt"; do
    [[ ! -e "$evidence" && ! -L "$evidence" ]] || stop "existing download"
  done
  guard_clear
  bash $T/get.sh "$3" "$4" > /dev/null 2>&1 || stop "CSV download failed ($2: $3)"
  guard_clear
  bash $T/get.sh "C:/ats/results/$2/meta.json" "${4%.csv}_meta.json" > /dev/null 2>&1 || stop "metadata download failed ($2)"
  guard_clear
  bash $T/get.sh "C:/ats/results/$2/output.txt" "${4%.csv}_output.txt" > /dev/null 2>&1 || stop "output download failed ($2)"
  python3 "$D/coverage.py" "${4%.csv}_ntlog_count.txt" "$lsince" "$luntil" "$baseline" "${4%.csv}_meta.json" || stop "uncovered Analyzer metadata ($2)"
  # R110 2.1: our own read of Output 1 after the run, with the clear helper's checks, in the same window; only "FastEval50K v" lines
  guard_clear
  timeout 150 bash $T/job.sh $D/outclear/output_read.py 90 2>&1 | tr -d '\r' | M > "${4%.csv}_outread.txt" || stop "job pipeline failed (output read, $2)"
  grep -E "^window handle|^chars|^OUTPUT READ|^STOP" "${4%.csv}_outread.txt" | cut -c1-120
  job_ok "${4%.csv}_outread.txt" && grep -q "^OUTPUT READ" "${4%.csv}_outread.txt" && grep -qx "window handle: $wh" "${4%.csv}_outread.txt" || stop "Output 1 not read in the cleared window ($2)"
  sed -n 's/^LINE //p' "${4%.csv}_outread.txt" > "${4%.csv}_output_verified.txt" || stop "output extraction failed ($2)"   # R112 I1
  local nk ne; nk=$(sed -n "s/^chars [0-9]*, 'FastEval50K v' lines \([0-9]*\)$/\1/p" "${4%.csv}_outread.txt"); ne=$(wc -l < "${4%.csv}_output_verified.txt")
  [[ "$nk" =~ ^[0-9]+$ ]] && [ "$nk" = "$ne" ] || stop "Output read reports $nk build lines, $ne extracted ($2)"
  local mv
  if [[ $role == base ]]; then
    python3 "$D/pins.py" seed "$I" "$BUILD" "$rid" || stop "cannot establish first loaded id"
  fi
  mv=$(python3 "$D/pins.py" seed "$I" "$BUILD") || stop "lost seed provenance"
  verify_compile
  echo "loaded module id: $mv | DLL file id from step 5: $(sed -n 's/^dll module version id: //p' $I/05_mvid.txt)"
  # R101 7.2: fresh metadata, status ok, queued instrument and dates, every queued setting applied as requested, nothing missing.
  python3 $D/check_meta.py "${4%.csv}_meta.json" "$1" "$t0" "${4%.csv}_output_verified.txt" "$BUILD" "$mv" "$role" "$tag" "$sfx" > "${4%.csv}_meta_check.txt" 2>&1 || stop "metadata capture or settings mismatch"
  grep -E "^FAIL|^META" "${4%.csv}_meta_check.txt" | cut -c1-200
  python3 "$H/compare_full.py" "$4" > "$dir/compare.txt" 2>&1 &&
    grep -Fx "RESULT: IDENTICAL" "$dir/compare.txt" || stop "archive or $role bytes differ"
}

if step 10 "Analyzer: evaluation regressions (baseline and extreme settings) against the installed v3 archive"; then
  # R105 7.3: the runner copies the NinjaScript Output window; open it first (box session only).
  guard_clear
  timeout 200 bash $T/job.sh $T/win/open_output.py 120 2>&1 | tr -d '\r' | M > $I/10_open_output.txt || stop "job pipeline failed (10_open_output.txt)"
  grep -E "^output windows:" $I/10_open_output.txt | cut -c1-120
  job_ok $I/10_open_output.txt && grep -qE "^output windows: \[.+\]" $I/10_open_output.txt || stop "NinjaScript Output window not open"
  run_queue base
  run_queue extreme
fi

if step 12 "reconcile and verify unused FastEval50K state directory"; then
  bash "$H/reconcile.sh" ACCOUNT - > "$I/12_account_check.txt" 2>&1 && grep -Fx "RESULT: RECONCILED" "$I/12_account_check.txt" || stop "account check"
  bash "$H/box_ps.sh" "$D/empty.ps1" 60 > "$I/12_empty.txt" && grep -Fx "DEMO files now: 0" "$I/12_empty.txt" || stop "DEMO evidence exists or unreadable"
fi
mv=$(python3 "$D/pins.py" seed "$I" "$BUILD") || stop "seed continuity"
printf '%s %s %s\n' "$NAME" "$BUILD" "$mv" > "$I/qualified" || stop "receipt"
say "INSTALL $EVENING DONE"
