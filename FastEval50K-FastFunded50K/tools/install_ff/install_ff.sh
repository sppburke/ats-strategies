#!/usr/bin/env bash
# Install the reviewed FastFunded50K at the 16:00 CT break on a7-max (diagnostic Analyzer check only, no DEMO row). Keep FastEval50K, FastPass50K and their state.
# Steps: demo bot off -> forward + paper charts closed -> new FastFunded50K.cs placed -> compile -> build checked -> paper test told the
# new build -> paper + forward charts restored -> build snapshot + fresh Analyzer -> single funded Analyzer check against the v11
# reference -> no FastFunded50K DEMO state confirmed. Stops at the first failed check.
# The file to install and one text only it contains come from target.env next to this script (NEW=<sha256>, CHECK=<text>).
# Usage: install_ff.sh [from_step]   (steps 1-12; a later start skips the earlier steps)
set -uo pipefail
S=/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-9357-4af0-9f3b-29d56c30b290/scratchpad; T=$S/a7; PB=/mnt/data/orderflox-research/playback
R0=/mnt/data/ats-strategies-backtests/2026-12-03-regime-research; F=$R0/fwd; P=$R0/playback; U=$R0/paper/box/upkeep; R=$R0/paper/box/restore
PFW=/mnt/data/ats-strategies-backtests/2026-12-08-per-future; B=/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot
I=$B/install_ff; O=$B/install_1216; H=$B/rehearsal_fe
M() { python3 -I $PB/mask.py; }
say() { echo "$(TZ=America/Chicago date +%H:%M:%S) CT  $*"; }
stop() { say "STOP at step ${STEP:-?}: $*"; exit 9; }
job_ok() {   # R102 7.7: the box script's own result is the LAST non-empty line "[exit 0]"; a job.sh timeout line fails
  [ -s "$1" ] && ! grep -q '^\[job.sh\] still running' "$1" && [ "$(grep -v '^[[:space:]]*$' "$1" | tail -1)" = "[exit 0]" ]
}
FROM=${1:-1}
[[ "$FROM" =~ ^([1-9]|1[0-3])$ ]] || stop "invalid start step"
step() { STEP=$1; shift; if [ "$STEP" -lt "$FROM" ]; then return 1; fi; say "$STEP $*"; return 0; }

. $I/target.env || stop "no target.env"
V33=f357f723f00b8a43220310f5923cb164059cbbc6de4b3029fcf2505bb99dcdbd
V32=f5717ac3230476be3e1829915af5d8ef8c2ee45f3eb56fb607f4dab9dfa64d81
V31=dcffcf43fdd50ed78fc4caab6cf71878b871c6be4f4b2e1e7a50beafdd1e6f9f
[ -r "$B/install_fe/pins.env" ] || stop "no install_fe/pins.env"
# Validate every pin in isolation. Only an absent V45 permits a legacy predecessor.
newest_eval_pin() {
  unset V40 V41 V43 V44 V45
  # Parse data only. Sourcing can hide a bad assignment behind a later one.
  fe_value_pattern="([[:alnum:]_]*|\"[[:alnum:]_]*\"|'[[:alnum:]_]*')"
  fe_assignment="^[[:blank:]]*(export[[:blank:]]+)?(V[0-9]+)=$fe_value_pattern([[:blank:]]+#.*)?[[:blank:]]*$"
  while IFS= read -r fe_line || [[ -n "$fe_line" ]]; do
    [[ "$fe_line" =~ ^[[:blank:]]*(#.*)?$ ]] && continue
    [[ "$fe_line" =~ $fe_assignment ]] || stop "malformed sha256 declaration in install_fe/pins.env (check V45)"
    fe_name=${BASH_REMATCH[2]}
    fe_value=${BASH_REMATCH[3]}
    case "$fe_name" in
      V45) [[ ! -v V45 ]] || stop "V45 in install_fe/pins.env is duplicated" ;;
      V44|V43|V41|V40) ;;
      *) continue ;;
    esac
    case "$fe_value" in
      \"*|\'*) fe_value=${fe_value:1:-1} ;;
    esac
    printf -v "$fe_name" '%s' "$fe_value"
  done < "$B/install_fe/pins.env" || stop "cannot read install_fe/pins.env (check V45)"
  if [[ -v V45 && ( -z "$V45" || "$V45" == UNREVIEWED_DO_NOT_INSTALL ) ]]; then
    stop "V45 in install_fe/pins.env is not pinned"
  fi
  for fe_version in V45 V44 V43 V41 V40; do
    fe_pin=${!fe_version:-}
    [[ -z "$fe_pin" || "$fe_pin" =~ ^[0-9a-f]{64}$ ]] || stop "$fe_version in install_fe/pins.env is not a sha256"
  done
  newest=${V45:-${V44:-${V43:-${V41:-${V40:-}}}}}
  [[ -n "$newest" ]] || stop "no pinned FastEval50K build in install_fe/pins.env"
  printf '%s' "$newest"
}
FE_NEWEST=$(newest_eval_pin) || { echo "$FE_NEWEST"; exit 9; }
[[ "${NEW:-}" =~ ^[0-9a-f]{64}$ ]] || stop "NEW is not a sha256"
[ -n "${CHECK:-}" ] || stop "CHECK text is empty"
[[ "${BUILD:-}" =~ ^v[0-9]+$ ]] || stop "BUILD is not vNN"                     # R105 7.3: the build name the strategy prints
[ "$CHECK" = "FastFunded50K $BUILD, module " ] || stop "CHECK is not 'FastFunded50K $BUILD, module '"
[ "$(sha256sum $B/src/FastFunded50K.cs | cut -c1-64)" = "$NEW" ] || stop "local src/FastFunded50K.cs is not the reviewed file"
if [[ $BUILD == v6 ]]; then
  # Repeat the complete declaration check even for a resume or local header check.
  pin=$(LC_ALL=C awk '
    /^[[:blank:]]*(#.*)?$/ { next }
    !/^V[0-9]+=[A-Za-z0-9_]+$/ { exit 1 }
    /^V6=/ { if (++seen > 1) exit 1; print }
  ' "$I/pins_ff.env") || stop "malformed declarations or duplicate V6 in pins_ff.env"
  [[ "$pin" == "V6=$NEW" ]] || stop "V6 in pins_ff.env does not match NEW"
fi
if bash /mnt/data/orderflox-research/box/guard.sh; then stop "guard window"; fi
hm=$(TZ=America/Chicago date +%H%M); dow=$(TZ=America/Chicago date +%u)
if [ -z "${ANYTIME:-}" ] && { [ "$dow" -gt 5 ] || [ "$hm" -lt 1600 ] || [ "$hm" -gt 1650 ]; }; then stop "outside the 16:00-16:50 CT weekday break (ANYTIME=1 overrides)"; fi

# R163 item 14. A retry must prove the same placement before any further
# work. Step 13 is stage_ff.sh's local header check, before placement.
check_placement_receipts() {
  [[ -f "$I/04_fe_sha256.txt" && ! -L "$I/04_fe_sha256.txt" ]] &&
    cmp -s "$I/04_fe_sha256.txt" <(printf '%s\n' "$FE_NEWEST") ||
    stop "saved FastEval50K.cs hash from step 4 does not match newest pin"
  [[ -f "$I/04_fp_sha256.txt" && ! -L "$I/04_fp_sha256.txt" ]] &&
    cmp -s "$I/04_fp_sha256.txt" <(printf '%s\n' "$saved_fp") ||
    stop "invalid step 4 FastPass50K.cs hash"
}
if (( FROM > 4 && FROM <= 12 )); then
  [[ -f "$I/04_fp_sha256.txt" && ! -L "$I/04_fp_sha256.txt" ]] || stop "missing step 4 FastPass50K.cs hash"
  saved_fp=$(cat "$I/04_fp_sha256.txt") || stop "missing step 4 FastPass50K.cs hash"
  [[ "$saved_fp" == "$V33" || "$saved_fp" == "$V32" || "$saved_fp" == "$V31" ]] ||
    stop "invalid step 4 FastPass50K.cs hash"
  check_placement_receipts
  cat > "$I/04_resume.ps1" <<PS || stop "cannot prepare placement check"
\$ErrorActionPreference = 'Stop'
\$dir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\bin\Custom\Strategies'
foreach (\$item in @{'FastEval50K.cs'='$FE_NEWEST'; 'FastPass50K.cs'='$saved_fp'; 'FastFunded50K.cs'='$NEW'}.GetEnumerator()) {
    \$actual = (Get-FileHash -LiteralPath (Join-Path \$dir \$item.Key) -Algorithm SHA256).Hash.ToLowerInvariant()
    if (\$actual -ne \$item.Value) { throw ("changed since step 4: " + \$item.Key) }
}
'PLACEMENT OK'
PS
  o=$(A7_TIMEOUT=90 bash "$T/run.sh" "$I/04_resume.ps1" 2>&1 | tr -d '\r' | M) ||
    stop "cannot verify installed sources on resume"
  grep -qx 'PLACEMENT OK' <<<"$o" || stop "step 4 placement not confirmed on resume"
  # Revalidate against the values actually checked, even if staging changed during the read.
  resume_pin=$(newest_eval_pin) && [[ "$resume_pin" == "$FE_NEWEST" ]] ||
    stop "FastEval50K.cs pin changed during resume"
  check_placement_receipts
fi

if step 1 "demo bot off: read-only check, no row enabled, no DEMO FastFunded50K row"; then
  timeout 400 bash $T/job.sh $I/fp_5_fastfunded_check.py 300 2>&1 | tr -d '\r' | M > $I/01_disable.txt || stop "job pipeline failed (01_disable.txt)"
  grep -E "^DEMO FastFunded50K rows:|^enabled accounts:|^STOP" $I/01_disable.txt | tail -2
  job_ok $I/01_disable.txt && grep -q "^DEMO FastFunded50K rows: 0 |" $I/01_disable.txt && grep -q "^enabled accounts: \[\]" $I/01_disable.txt || stop "demo bot not confirmed off"
fi

if step 2 "forward charts close"; then
  t=$(mktemp -d); sed -e 's/^KEEP = "__KEEP__"$/KEEP = "NONE"/' "$F/win/fwd_chart_close.py" > "$t/close.py"
  grep -q '^KEEP = "NONE"$' $t/close.py || stop "KEEP not set"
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
  timeout 300 bash $T/job.sh $P/chart_close.py 120 2>&1 | tr -d '\r' | M > $I/03_paper_close.txt || stop "job pipeline failed (03_paper_close.txt)"
  job_ok $I/03_paper_close.txt && grep -q "^label charts after: 0" $I/03_paper_close.txt || stop "paper chart did not close"; echo "label charts after: 0"
fi

if step 4 "place the new strategy file alongside FastEval50K and FastPass50K"; then
  bash $T/put.sh $B/src/FastFunded50K.cs C:/ats/fastfunded_FastFunded50K_${TAG}.cs > $I/04_put.log 2>&1 || stop "upload failed"
  cat > $I/04_place.ps1 <<PS
\$ErrorActionPreference = 'Stop'
\$dir = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\bin\Custom\Strategies'
\$fe = (Get-FileHash -LiteralPath (Join-Path \$dir 'FastEval50K.cs') -Algorithm SHA256).Hash.ToLowerInvariant()
"installed FastEval50K before: \$fe"
\$fp = (Get-FileHash -LiteralPath (Join-Path \$dir 'FastPass50K.cs') -Algorithm SHA256).Hash.ToLowerInvariant()
"installed FastPass50K before: \$fp"
if (\$fe -ne '$FE_NEWEST') { throw 'installed FastEval50K.cs does not match newest pin' }
if (\$fp -notin '$V33', '$V32', '$V31') { throw 'unknown installed FastPass50K.cs' }
\$dst = Join-Path \$dir 'FastFunded50K.cs'
if (Test-Path -LiteralPath \$dst) {
    if ((Get-FileHash -LiteralPath \$dst -Algorithm SHA256).Hash.ToLowerInvariant() -ne '$NEW') { throw 'existing FastFunded50K.cs is not NEW' }
} else {
    [IO.File]::Copy('C:\ats\fastfunded_FastFunded50K_${TAG}.cs', \$dst, \$false)
}
"placed: " + (Get-FileHash -LiteralPath \$dst -Algorithm SHA256).Hash.ToLowerInvariant()
PS
  o=$(A7_TIMEOUT=90 bash $T/run.sh $I/04_place.ps1 2>&1 | tr -d '\r' | grep -v -E 'CLIXML|<Objs' | M) || { echo "$o" | grep -E "^installed (FastEval50K|FastPass50K) before: "; stop "file placement command failed"; }; echo "$o" | tail -3   # R107 2.3
  grep -xE 'installed FastEval50K before: [0-9a-f]{64}' <<<"$o" | cut -d' ' -f4 > $I/04_fe_sha256.txt || stop "FastEval50K source hash not saved"
  grep -xE 'installed FastPass50K before: [0-9a-f]{64}' <<<"$o" | cut -d' ' -f4 > $I/04_fp_sha256.txt || stop "FastPass50K source hash not saved"
  [ "$(wc -l < $I/04_fe_sha256.txt)" = 1 ] && [ "$(wc -l < $I/04_fp_sha256.txt)" = 1 ] || stop "existing source hashes not saved"
  grep -q "^placed: $NEW" <<<"$o" || stop "file not placed"
fi

if step 5 "compile and check the build"; then
  timeout 500 bash $T/job.sh $S/a7/win/ns_compile5.py 360 2>&1 | tr -d '\r' | M > $I/05_compile.txt || stop "job pipeline failed (05_compile.txt)"
  grep -E "compiled|not rewritten" $I/05_compile.txt
  job_ok $I/05_compile.txt && grep -q "compiled: Custom.dll rewritten" $I/05_compile.txt || stop "Custom.dll not rewritten"
  timeout 60 tail -f /dev/null                                    # NinjaTrader may write the DLL a second time; let it settle
  cat > $I/05_strings.ps1 <<PS
\$ErrorActionPreference = 'Stop'
\$dll = Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8\bin\Custom\NinjaTrader.Custom.dll'
\$fs = New-Object IO.FileStream(\$dll, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::ReadWrite); \$ms = New-Object IO.MemoryStream; \$fs.CopyTo(\$ms); \$fs.Close(); \$b = \$ms.ToArray()
\$u0 = [Text.Encoding]::Unicode.GetString(\$b, 0, \$b.Length - (\$b.Length % 2)); \$u1 = [Text.Encoding]::Unicode.GetString(\$b, 1, \$b.Length - 1 - ((\$b.Length - 1) % 2))
function Has(\$t) { return \$u0.Contains(\$t) -or \$u1.Contains(\$t) }
"dll written " + (Get-Item -LiteralPath \$dll).LastWriteTime.ToString('HH:mm:ss')
"new text: " + (Has '$CHECK')
"namespace: " + [Text.Encoding]::UTF8.GetString(\$b).Contains('NinjaTrader.NinjaScript.Strategies.FastFunded')
PS
  # R105 7.3: every producer's whole pipeline is checked before its output is used, and nothing truncates a producer.
  o=$(A7_TIMEOUT=60 bash $T/run.sh $I/05_strings.ps1 2>&1 | tr -d '\r' | grep -v -E '<Objs|^#< CLIXML' | M) || stop "build string read failed"; echo "$o" | tail -3
  grep -q "^new text: True" <<<"$o" || stop "new build does not contain the new text"
  grep -q "^namespace: True" <<<"$o" || stop "new build does not contain the FastFunded namespace"
  A7_TIMEOUT=60 bash $T/run.sh $S/ofx/dll.ps1 2>&1 | tr -d '\r' | grep -v -E 'CLIXML|<Objs' | M > $I/05_dll_raw.txt || stop "DLL hash read failed"
  head -2 $I/05_dll_raw.txt > $I/05_dll.txt; cat $I/05_dll.txt
  DG=$(awk 'NR==1{print $1}' $I/05_dll.txt); [[ "$DG" =~ ^[0-9a-f]{64}$ ]] || stop "no DLL hash"
  # R104 7.3: the module version id of the DLL on disk, for the build line the strategy writes at startup (state_eval --mvid).
  bash $H/box_ps.sh $O/mvid.ps1 60 > $I/05_mvid_raw.txt || stop "DLL module version id read failed"
  grep '^dll module version id: ' $I/05_mvid_raw.txt > $I/05_mvid.txt; cat $I/05_mvid.txt
  [ "$(wc -l < $I/05_mvid.txt)" = 1 ] && grep -qE '^dll module version id: [0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$' $I/05_mvid.txt || stop "not exactly one DLL module version id"
fi

if step 6 "paper test expects the new build"; then
  DG=$(awk 'NR==1{print $1}' $I/05_dll.txt); [[ "$DG" =~ ^[0-9a-f]{64}$ ]] || stop "no DLL hash from step 5"
  cp -p $U/expected_dll_sha256.txt $I/06_expected_before.txt
  printf '%s\n' "$DG" > $U/expected_dll_sha256.txt.tmp && chmod --reference=$U/expected_dll_sha256.txt $U/expected_dll_sha256.txt.tmp && mv -f $U/expected_dll_sha256.txt.tmp $U/expected_dll_sha256.txt || stop "expected DLL not written"
  echo "paper expected now: $(cut -c1-16 $U/expected_dll_sha256.txt)"
fi

if step 7 "paper restore"; then
  # R102 7.3: read the paper settings in a subshell. Sourcing common.sh here redefined B, T, R, U, L and say() for every later step.
  pc=$( . "$U/common.sh" > /dev/null 2>&1; printf '%s\n%s' "$ATS_LABEL_TITLE" "$ATS_LABEL_INSTRUMENT" ) || stop "paper configuration unavailable"
  ATS_LABEL_TITLE=$(sed -n 1p <<<"$pc"); ATS_LABEL_INSTRUMENT=$(sed -n 2p <<<"$pc")
  [ -n "$ATS_LABEL_TITLE" ] && [ -n "$ATS_LABEL_INSTRUMENT" ] || stop "paper label settings empty"
  ATS_LABEL_TITLE="$ATS_LABEL_TITLE" ATS_LABEL_INSTRUMENT="$ATS_LABEL_INSTRUMENT" timeout 1500 bash $R/restore.sh 2>&1 | tr -d '\r' | M > $I/07_paper_restore.txt; rs=("${PIPESTATUS[@]}"); echo "restore.sh exit ${rs[0]}"
  [ "${rs[0]}" -eq 0 ] && [ "${rs[1]}" -eq 0 ] && [ "${rs[2]}" -eq 0 ] || stop "paper restore pipeline failed (${rs[*]})"   # R107 2.3
  chk=$(mktemp --suffix=.py); sed -e 's/__TITLE__/'"$ATS_LABEL_TITLE"'/' $R/rf_chart_check.py > $chk
  timeout 240 bash $T/job.sh $chk 90 2>&1 | tr -d '\r' | M > $I/07_paper_check.txt; jr=$?; rm -f $chk; [ $jr -eq 0 ] || stop "job pipeline failed (07_paper_check.txt)"
  grep -E "INDICATOR|still open" $I/07_paper_check.txt
  job_ok $I/07_paper_check.txt && grep -qx 'INDICATOR=1' $I/07_paper_check.txt || stop "paper indicator not confirmed"
fi

if step 8 "forward repair"; then
  repair_log=$F/logs/repair_fastfunded${TAG}_$(TZ=America/Chicago date +%Y%m%d_%H%M%S).log
  # R110 2.3: the same five forward jobs, each captured whole and checked ([exit 0], pipelines, census + done); 3 = warning dismissed
  bash $O/fwd_repair_checked.sh 03-27 MAR27 $I/08_fwd "$repair_log" > $I/08_fwd_repair_checked.txt 2>&1; rr=$?
  cat $I/08_fwd_repair_checked.txt | M | cut -c1-160; echo "checked repair exit $rr"
  [ $rr -eq 0 ] || [ $rr -eq 3 ] || stop "forward repair not confirmed (exit $rr)"
  grep -E '^(ES|NQ) (already Live|[0-9]+ applied)|^one-minute charts:|ROLLOVER_WARNINGS' "$repair_log" | M | cut -c1-200
  cp "$repair_log" $I/08_fwd_repair.log
  grep -qE '^ES (already Live|[0-9]+ applied)' "$repair_log" && grep -qE '^NQ (already Live|[0-9]+ applied)' "$repair_log" || stop "forward charts not confirmed Live"
  if o=$(bash $R0/paper/box/tools/run.sh "$F/hb_preflight.ps1" 2>&1 | tr -d '\r'); then echo "$o" | grep '^FWD2' | M | cut -c1-230   # information only
  else echo "forward heartbeat preflight did not complete (its output is not used)"; fi   # R109 2.3
fi

if step 9 "build snapshot and fresh Analyzer"; then
  timeout 700 bash $PFW/lib/build_snap.sh --wait > $I/09_build_snap.txt 2>&1; bs=$?; tail -1 $I/09_build_snap.txt | cut -c1-160
  [ $bs -eq 0 ] || stop "build snapshot failed (exit $bs)"   # R102 7.3
  # R103 7.3: the snapshot must show the intended source and the DLL compiled in step 5.
  raw=$(sed -n 's/^RAW //p' $I/09_build_snap.txt | tail -1); DG=$(awk 'NR==1{print $1}' $I/05_dll.txt)
  python3 - "$PFW/$raw" "$NEW" "$DG" "$I/04_fe_sha256.txt" "$I/04_fp_sha256.txt" <<'PY' > $I/09_snapshot_check.txt 2>&1 || { cat $I/09_snapshot_check.txt; stop "snapshot does not show the intended build"; }
import json, sys
d = json.load(open(sys.argv[1])); src = d["strategies"].get("Strategies/FastFunded50K.cs", {}).get("sha256", "")
fe = d["strategies"].get("Strategies/FastEval50K.cs", {}).get("sha256", "")
fp = d["strategies"].get("Strategies/FastPass50K.cs", {}).get("sha256", "")
dll = d["dll"]["sha256"]
print("snapshot FastFunded50K.cs", src[:16], "| FastEval50K.cs", fe[:16], "| FastPass50K.cs", fp[:16], "| DLL", dll[:16])
if src.lower() != sys.argv[2].lower(): print("FastFunded50K.cs in the snapshot is not NEW"); sys.exit(1)
if not fe or fe.lower() != open(sys.argv[4]).read().strip(): print("FastEval50K.cs in the snapshot differs from step 4"); sys.exit(1)
if not fp or fp.lower() != open(sys.argv[5]).read().strip(): print("FastPass50K.cs in the snapshot differs from step 4"); sys.exit(1)
if dll.lower() != sys.argv[3].lower(): print("DLL in the snapshot is not the step-5 DLL"); sys.exit(1)
print("SNAPSHOT OK")
PY
  cat $I/09_snapshot_check.txt
  timeout 400 bash $T/job.sh $I/sa_reopen_fastfunded.py 240 2>&1 | tr -d '\r' | M > $I/09_sa_reopen.txt || stop "job pipeline failed (09_sa_reopen.txt)"
  grep -E "FOUND|MISSING|PICKER" $I/09_sa_reopen.txt
  job_ok $I/09_sa_reopen.txt && grep -q "PF PICKER OK" $I/09_sa_reopen.txt || stop "FastFunded50K not in the fresh Analyzer"
fi

run_queue() {   # $1 queue file, $2 run id, $3 bot CSV path on the box (TradeLogPath), $4 local copy, $5 "seed" for the baseline queue only
  local role=${5:-}
  # 16 Dec (R125 I2): an existing seed must be exactly one module id line before anything of this attempt is written or launched
  # (an empty or partial file, e.g. from an interrupted write, stops here instead of admitting another runner).
  if [ -e $I/10_loaded_mvid.txt ]; then
    local seedc; seedc=$(cat $I/10_loaded_mvid.txt; printf x)
    [[ "$seedc" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'\n'x$ ]] \
      || stop "10_loaded_mvid.txt is not exactly one module id line; nothing of this attempt written or launched ($2)"
  fi
  local t0=$(TZ=America/Chicago date -d '2 minutes ago' '+%Y-%m-%d %H:%M')
  # R102 7.4: a unique run id and CSV path for every attempt (suffix HHMMSS), so a rerun can never certify an earlier result.
  local sfx=$(TZ=America/Chicago date +%Y%m%d%H%M%S%N | cut -c1-17) q1="${4%.csv}_queue_attempt.json"
  python3 - "$1" "$q1" "$sfx" "$TAG" <<'PY' || stop "attempt queue not written ($2)"
import json, sys
q = json.load(open(sys.argv[1])); s = sys.argv[3]
q[0]["run_id"] = q[0]["run_id"].replace("<TAG>", sys.argv[4]) + "_" + s
p = q[0]["params"].get("TradeLogPath", "").replace("<TAG>", sys.argv[4])
assert p.endswith(".csv"), "TradeLogPath must end in .csv"
q[0]["params"]["TradeLogPath"] = p[:-4] + "_" + s + ".csv"
q[0]["capture_output"] = True   # R105 7.3: the run's NinjaScript output (State.DataLoaded build line) is saved as output.txt
json.dump(q, open(sys.argv[2], "w"), indent=1)
PY
  set -- "$q1" "${2}_${sfx}" "${3%.csv}_${sfx}.csv" "$4"
  echo "attempt: run id $2, box CSV ${3##*/}"
  # 16 Dec (R123 I2): with no loaded module id yet, only the FIRST baseline attempt may establish it: it is pinned here, before its runner
  # starts; a later attempt (a rerun after a stop, or the extreme queue) finds the seed or stops. Its evidence stays in place.
  if [ ! -e $I/10_loaded_mvid.txt ]; then
    [ "$role" = seed ] || stop "no loaded module id before this queue ($2); only the pinned first baseline attempt may establish it"
    [ -e $I/10_seed_attempt.txt ] && stop "the pinned first attempt $(cat $I/10_seed_attempt.txt) did not establish the loaded module id; no other attempt may (keep its evidence; the review decides)"
    printf '%s\n' "$2" > $I/10_seed_attempt.txt || stop "first attempt not pinned ($2)"
    echo "first baseline attempt pinned for the loaded module id: $2"
  fi
  bash $T/put.sh "$1" C:/ats/queue.json > /dev/null || stop "queue upload failed ($2)"
  # R107 2.1: the Output window is cleared and verified free of any "FastFunded50K v" line right before this attempt
  timeout 150 bash $T/job.sh $I/outclear/output_clear.py 90 2>&1 | tr -d '\r' | M > "${4%.csv}_outclear.txt" || stop "job pipeline failed (output clear, $2)"
  grep -E "^before clear|^after clear|^OUTPUT CLEARED|^STOP" "${4%.csv}_outclear.txt" | cut -c1-160
  job_ok "${4%.csv}_outclear.txt" && grep -q "^OUTPUT CLEARED" "${4%.csv}_outclear.txt" || stop "NinjaScript Output not verified clear ($2)"
  local wh; wh=$(sed -n 's/^window handle: //p' "${4%.csv}_outclear.txt"); [[ "$wh" =~ ^[0-9]+$ ]] || stop "no Output window handle ($2)"
  local lsince; lsince=$(TZ=America/Chicago date -d '1 minute ago' '+%Y-%m-%d %H:%M:%S')   # R107 2.2: the run's log window starts here (box clock = CT)
  local so; so=$(timeout 120 bash $T/job.sh $F/upkeep/start_runner.py 50 2>&1 | tr -d '\r' | M) || stop "runner start pipeline failed ($2)"
  grep -E "started|pid" <<<"$so" | cut -c1-120
  grep -q "^runner started, pid" <<<"$so" && [ "$(grep -v '^[[:space:]]*$' <<<"$so" | tail -1)" = "[exit 0]" ] || stop "runner not confirmed started ($2)"
  local end=$(( $(date +%s) + 2400 )) o=""
  while [ "$(date +%s)" -lt "$end" ]; do
    local po; if po=$(A7_TIMEOUT=60 bash $T/run.sh $F/upkeep/status_runner.ps1 2>&1 | tr -d '\r'); then o=$(grep -E 'PROGRESS' <<<"$po"); fi   # R109 2.3: only a completed read counts
    grep -q "done=1 of 1" <<<"$o" && break; timeout 20 tail -f /dev/null
  done
  local sro sr; sro=$(A7_TIMEOUT=120 bash $T/run.sh "$F/upkeep/stop_runner.ps1" 2>&1 | tr -d '\r') || stop "runner stop command failed ($2)"   # R105 7.3
  sr=$(grep "alive after" <<<"$sro"); echo "$sr"
  grep -q "^alive after wait: 0$" <<<"$sr" || stop "runner not confirmed stopped ($2)"   # R103 7.7
  # R107 2.2: relevant errors over the complete unfiltered NinjaTrader log window of this attempt (counts only)
  sed 's/FastPass50K/FastFunded50K/g' $O/ntlog_count.ps1 > $I/ntlog_count.ps1 &&
  bash $H/box_ps.sh $I/ntlog_count.ps1 60 "$lsince" > "${4%.csv}_ntlog_count.txt" || stop "NinjaTrader log count failed ($2)"
  grep -E "^window lines|^unparsed lines|^relevant error lines|^log acquired|^untimed lines" "${4%.csv}_ntlog_count.txt"   # I156 F1: show the untimed-lines check too
  grep -qx "log acquired: True" "${4%.csv}_ntlog_count.txt" && grep -qx "relevant error lines: 0" "${4%.csv}_ntlog_count.txt" \
    && grep -qx "unparsed lines in the window: 0" "${4%.csv}_ntlog_count.txt" && grep -qx "untimed lines at the window boundary: 0" "${4%.csv}_ntlog_count.txt" \
    || stop "NinjaTrader log shows a FastFunded50K error, an unparsed record or was not read ($2)"   # R109 2.2 / R110 2.2
  grep -q "done=1 of 1" <<<"$o" || stop "Analyzer run $2 did not finish"
  echo 'done=1 of 1'   # I156 F1: the runbook's acceptance line, printed once the check passed
  rm -f "$4"; bash $T/get.sh "$3" "$4" > /dev/null 2>&1 || stop "CSV download failed ($2: $3)"
  rm -f "${4%.csv}_payouts.csv"; bash $T/get.sh "${3%.csv}_payouts.csv" "${4%.csv}_payouts.csv" > /dev/null 2>&1 || stop "payouts CSV download failed ($2: ${3%.csv}_payouts.csv)"
  rm -f "${4%.csv}_meta.json"; bash $T/get.sh "C:/ats/results/$2/meta.json" "${4%.csv}_meta.json" > /dev/null 2>&1 || stop "metadata download failed ($2)"
  rm -f "${4%.csv}_output.txt"; bash $T/get.sh "C:/ats/results/$2/output.txt" "${4%.csv}_output.txt" > /dev/null 2>&1 || stop "output download failed ($2)"
  # R110 2.1: our own read of Output 1 after the run, with the clear helper's checks, in the same window; build and funded lines
  timeout 150 bash $T/job.sh $I/outclear/output_read.py 90 2>&1 | tr -d '\r' | M > "${4%.csv}_outread.txt" || stop "job pipeline failed (output read, $2)"
  grep -E "^window handle|^chars|^funded lines|^OUTPUT READ|^STOP" "${4%.csv}_outread.txt" | cut -c1-120
  job_ok "${4%.csv}_outread.txt" && grep -q "^OUTPUT READ" "${4%.csv}_outread.txt" && grep -qx "window handle: $wh" "${4%.csv}_outread.txt" || stop "Output 1 not read in the cleared window ($2)"
  sed -n 's/^LINE //p' "${4%.csv}_outread.txt" > "${4%.csv}_output_verified.txt" || stop "output extraction failed ($2)"   # R112 I1
  local nk ne; nk=$(sed -n "s/^chars [0-9]*, 'FastFunded50K v' lines \([0-9]*\)$/\1/p" "${4%.csv}_outread.txt"); ne=$(wc -l < "${4%.csv}_output_verified.txt")
  [[ "$nk" =~ ^[0-9]+$ ]] && [ "$nk" = "$ne" ] || stop "Output read reports $nk build lines, $ne extracted ($2)"
  sed -n 's/^FUNDED //p' "${4%.csv}_outread.txt" > "${4%.csv}_status_verified.txt" || stop "funded output extraction failed ($2)"
  local fnk fne; fnk=$(sed -n 's/^funded lines \([0-9]*\)$/\1/p' "${4%.csv}_outread.txt"); fne=$(wc -l < "${4%.csv}_status_verified.txt")
  [[ "$fnk" =~ ^[0-9]+$ ]] && [ "$fnk" = "$fne" ] || stop "Output read reports $fnk funded lines, $fne extracted ($2)"
  # 15 Dec 16:11 (STOP at the first attempt): NinjaTrader 8.1.9.1 runs its own in-memory compilation of the NinjaScript, whose module id differs
  # from the DLL file's (loaded v31 printed 86c158b4..., the file read in step 5 bc3dedd2...; no other NinjaTrader.Custom DLL written since 16:00).
  # The loaded module id is fixed by the first attempt's own build line (10_loaded_mvid.txt, seeded from the 16:09 attempt); every attempt and the
  # live runs (A4/A11 --mvid) must show that same id; the build name, unique per version, binds it to the installed source.
  # 16 Dec: a new build loads under a new id. The FIRST attempt of this install seeds 10_loaded_mvid.txt from its own verified Output:
  # exactly one line, exactly "FastFunded50K <BUILD>, module <guid>, Calculate=OnBarClose"; never reseeded once present.
  local mv
  if [ ! -e $I/10_loaded_mvid.txt ]; then
    [ "$(cat $I/10_seed_attempt.txt 2>/dev/null)" = "$2" ] || stop "this attempt ($2) is not the pinned first attempt; it cannot establish the loaded module id"
    [ "$(grep -c . "${4%.csv}_output_verified.txt")" = 1 ] || stop "first attempt: not exactly one build line in Output 1 ($2)"
    mv=$(sed -n "s/^FastFunded50K $BUILD, module \([0-9a-f]\{8\}-[0-9a-f]\{4\}-[0-9a-f]\{4\}-[0-9a-f]\{4\}-[0-9a-f]\{12\}\), Calculate=OnBarClose$/\1/p" "${4%.csv}_output_verified.txt")
    [[ "$mv" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]] || stop "first attempt: its build line is not 'FastFunded50K $BUILD, module <id>, Calculate=OnBarClose' ($2)"
    # R125 I2: the pinned attempt's verified Output kept under its own name (a later attempt of this queue reuses the per-queue names),
    # and the seed written whole (temporary file, then rename).
    [ -e $I/10_seed_output_verified.txt ] || cp -p "${4%.csv}_output_verified.txt" $I/10_seed_output_verified.txt || stop "first attempt: verified Output not preserved ($2)"
    cmp -s "${4%.csv}_output_verified.txt" $I/10_seed_output_verified.txt || stop "first attempt: preserved verified Output differs ($2)"
    printf '%s\n' "$mv" > $I/10_loaded_mvid.txt.part && mv $I/10_loaded_mvid.txt.part $I/10_loaded_mvid.txt || stop "loaded module id not written ($2)"
    echo "loaded module id seeded from this install's first attempt ($2): $mv"
  fi
  mv=$(cat $I/10_loaded_mvid.txt 2>/dev/null)
  [[ "$mv" =~ ^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$ ]] || stop "no loaded module id (10_loaded_mvid.txt)"
  echo "loaded module id: $mv | DLL file id from step 5: $(sed -n 's/^dll module version id: //p' $I/05_mvid.txt)"
  # R101 7.2: fresh metadata, status ok, queued instrument and dates, every queued setting applied as requested, nothing missing.
  python3 $I/check_meta.py "${4%.csv}_meta.json" "$1" "$t0" "${4%.csv}_output_verified.txt" "$BUILD" "$mv" > "${4%.csv}_meta_check.txt" 2>&1; local mrc=$?
  grep -E "^FAIL|^META" "${4%.csv}_meta_check.txt" | cut -c1-200
  [ $mrc -eq 0 ] || stop "Analyzer settings not confirmed ($2)"
}

if step 10 "Analyzer: single funded diagnostic check (RFF2 section 6) against the v11 reference"; then
  # R105 7.3: the runner copies the NinjaScript Output window; open it first (box session only).
  timeout 200 bash $T/job.sh $T/win/open_output.py 120 2>&1 | tr -d '\r' | M > $I/10_open_output.txt || stop "job pipeline failed (10_open_output.txt)"
  grep -E "^output windows:" $I/10_open_output.txt | cut -c1-120
  job_ok $I/10_open_output.txt && grep -qE "^output windows: \[.+\]" $I/10_open_output.txt || stop "NinjaScript Output window not open"
  run_queue $I/queue_fastfunded_funded.json fastfunded_funded_${TAG} "C:/ats/results/ff_funded_${TAG}.csv" $I/10_funded.csv seed
  rm -f $I/10_compare_funded.txt; python3 $I/check_funded.py $I/10_funded.csv $I/10_funded_payouts.csv $I/10_funded_output.txt $I/10_funded_status_verified.txt $I/10_funded_meta.json --build "$BUILD" > $I/10_compare_funded.txt 2>&1; crc=$?; cut -c1-260 $I/10_compare_funded.txt | tail -20
  [ $crc -eq 0 ] && grep -qx "RESULT: IDENTICAL" $I/10_compare_funded.txt || stop "funded check or v11 comparison failed (exit $crc)"
fi

if step 11 "no additional Analyzer queues"; then
  echo "skipped (funded diagnostic check ran in step 10)"
fi

if step 12 "no FastFunded50K DEMO state (a funded DEMO row is not part of this)"; then
  timeout 150 bash $T/job.sh $I/12_state_check.py 60 2>&1 | tr -d '\r' | M > $I/12_state_check.txt || stop "job pipeline failed (12_state_check.txt)"
  cat $I/12_state_check.txt
  job_ok $I/12_state_check.txt && grep -qx "DEMO files now: 0" $I/12_state_check.txt || stop "fresh FastFunded50K DEMO state not confirmed"
fi
say "INSTALL $TAG DONE (review the comparisons above before calling it a pass)"
