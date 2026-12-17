# R154 fixes for the FastEval50K DEMO archive

## Offline results

Both runs used the expanded `archive/test_archive.py` in `bot/impl_archive`. Only the source of the mover and wrapper changed between runs. All 22 existing tests passed on both copies. All 30 new tests failed on the reviewed copy and passed on the fixed copy.

| Mover and wrapper | Run | Passed | Failed | Errors |
| --- | ---: | ---: | ---: | ---: |
| `../review_archive/archive` | 52 | 22 | 30 | 0 |
| `archive` | 52 | 52 | 0 | 0 |

```text
Reviewed copy
Ran 52 tests in 144.764s
FAILED (failures=30)

Fixed copy
Ran 52 tests in 141.068s
OK
```

With the longest proof, the UTF-16LE mover encoded to **7,768 base64 characters**, below the 8,100 limit. The check-only call used 7,516. Bash syntax and ShellCheck passed. Six additional parser checks passed. They covered two run reports, a wrong total, trailing output, a zero-byte file with a compound suffix, counts for just the three required extensions, and a subtotal below the archived total.

## Regression coverage

| R154 | New tests | What they check |
| --- | ---: | --- |
| 1 | 3 | A second numbered, unnumbered or hidden log with an open run prevents a move. The mover requires the only matching log to belong to the record stem. |
| 2 | 6 | Redirected or linked Documents, a hard link, a symbolic link or extra check output prevents the state read. A hard link added after the read prevents the move. |
| 3 | 10 | A STOP, an unknown field, duplicate log counts or heartbeat IDs, inconsistent heartbeat samples, missing or repeated empty cutoff fields, and mismatched, missing or malformed run reports prevent the move. |
| 4 | 11 | Four malformed predecessor inventory responses and seven absent, incomplete, repeated, unordered or excessive extension count responses prevent confirmation. |

The check-only call uses the fixed token `CHECK`. The guard reserves 220 seconds for the check and the full read together. The mover repeats the path and link checks before moving. The tests simulate Windows hidden-file visibility under Linux and use local temporary homes, fake state and stub transports. No network, remote job, live account or actual state was used.

## Reproduce from `bot/impl_archive`

The reviewed run selects the reviewed scripts through the test module's `HERE` variable. The state reader, run checker and step 12 remain unchanged.

```bash
TMPDIR="$PWD" DOTNET_ROOT="$HOME/.dotnet-sdk" PATH="$HOME/.local/pwsh:$PATH" python3 -IB - <<'PY'
import sys, unittest
from pathlib import Path
sys.path.insert(0, "archive")
import test_archive as suite
suite.HERE = Path("../review_archive/archive").resolve()
unittest.main(module=suite, verbosity=2)
PY

TMPDIR="$PWD" DOTNET_ROOT="$HOME/.dotnet-sdk" PATH="$HOME/.local/pwsh:$PATH" python3 -IB archive/test_archive.py -v
```

## Unified diffs

Each diff compares the reviewed file with the corresponding fixed file. The runbook is unchanged.

### `archive/archive_state_fe.ps1`

```diff
--- a/archive/archive_state_fe.ps1
+++ b/archive/archive_state_fe.ps1
@@ -2,25 +2,34 @@
 # box_ps.sh supplies the tag, checks, box time and SHA256 from the full read.
 $why='proof'
 try {
- if('__SINCE__' -cnotmatch '\A(v[0-9]{1,6}_[0-9]{4}):OFF:STOPPED:([0-9]{10}):([a-f0-9]{64})\z'){throw}
- $tag=$Matches[1]; $stamp=[long]$Matches[2]; $sha=$Matches[3]
+ $proof='__SINCE__'
+ if($proof -cne 'CHECK'){
+  if($proof -cnotmatch '\A(v[0-9]{1,6}_[0-9]{4}):OFF:STOPPED:([0-9]{10}):([a-f0-9]{64})\z'){throw}
+  $tag=$Matches[1]; $stamp=[long]$Matches[2]; $sha=$Matches[3]
+ }
  $why='paths'
- $nt=Join-Path ([Environment]::GetFolderPath('MyDocuments')) 'NinjaTrader 8'
+ $docs=[Environment]::GetFolderPath('MyDocuments')
+ if(!$env:USERPROFILE -or $docs -ne (Join-Path $env:USERPROFILE Documents)){throw}
+ $nt=Join-Path $docs 'NinjaTrader 8'
  $d=Join-Path $nt FastEval50K
  $a=$d+'_archive'
- $dest=Join-Path $a $tag
- foreach($p in $nt,$d,$a){
+ foreach($p in $docs,$nt,$d,$a){
   if((Test-Path -LiteralPath $p) -and ([IO.File]::GetAttributes($p) -band 1024)){throw}
  }
- $why='destination exists'
- if(Test-Path -LiteralPath $dest){throw}
  $why='ambiguous state'
  function Files { Get-ChildItem -LiteralPath $d -Force | Where-Object Name -match '^DEMO\d*\.' }
  $f=@(Files)
- if($f.Where({$_.Attributes -band 1040})){throw} # directory or reparse point
+ if($f.Where({$_.Attributes -band 1040 -or $_.LinkType})){throw}
+ if($proof -ceq 'CHECK'){'PATHS OK'; return}
+ $why='destination exists'
+ $dest=Join-Path $a $tag
+ if(Test-Path -LiteralPath $dest){throw}
+ $why='ambiguous state'
  $r=$f.Where({$_.Name -match '^DEMO\d+\.txt$'})
  if($r.Count -ne 1){throw}
  $stem=$r[0].BaseName
+ $logs=$f.Where({$_.Name -match '^DEMO\d*\.log$'})
+ if($logs.Count -ne 1 -or $logs[0].BaseName -ne $stem){throw}
  $locks=$f.Where({$_.Name -match '^DEMO\d*\.lock$'})
  $why='lock'
  if($locks.Name -notcontains "$stem.lock"){throw}
```

### `archive/archive_state_fe.sh`

```diff
--- a/archive/archive_state_fe.sh
+++ b/archive/archive_state_fe.sh
@@ -53,7 +53,7 @@
             done {bad=1}
             $0==want {seen++; next}
             $0=="[exit 0]" {done=1; next}
-            want=="DEMO files now: 0" && /^FastPass50K: / && !seen {next}
+            want=="DEMO files now: 0" && !seen && /^FastPass50K: DEMO\.[A-Za-z0-9_.-]+ [0-9]+ bytes$/ {next}
             {bad=1}
             END {exit (bad || seen!=1 || !done)}'
 }
@@ -87,17 +87,82 @@
 guard_clear 395
 check_job "$tmp/rows.py" 300 'FastEval50K OFF' || stop 'enabled row or incomplete grid check'
 
+# Reserve both calls. The reader follows links, so check before it opens files.
+guard_clear 220
+check=$(timeout -k 5 90 bash "$H/box_ps.sh" "$mover" 60 CHECK 2>&1); rc=$?
+[[ $check != 'STOP: ambiguous state' ]] || stop 'ambiguous state'
+[[ $rc == 0 && $check == 'PATHS OK' ]] || stop 'paths'
+
 # box_ps.sh already strips CR and applies both masks. Keep the full read in
 # memory and give runs_check.py a private stream, with no SINCE cutoff.
-guard_clear 125
 state=$(timeout -k 5 120 bash "$H/box_ps.sh" "$H/state_read.ps1" 90 "" 2>&1) || stop 'state read failed'
 result=$(printf '%s\n' "$state" | python3 -IB "$H/runs_check.py" /dev/stdin 2>&1) || stop 'runs not verified stopped'
-[[ ${result##*$'\n'} =~ ^ALL\ RUNS\ STOPPED\ \([1-9][0-9]*\ runs\)$ ]] || stop 'missing stopped result'
-field() { printf '%s\n' "$state" | sed -n "s/^$1=//p"; }
-digest=$(field 'log\.sha256') || stop 'missing digest'
-utc=$(field nowUtc2) || stop 'missing timestamp'
-[[ $digest =~ ^[0-9a-f]{64}$ && $utc =~ ^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{7}Z$ &&
-   $(field records) == 1 && $(field 'stem\.lock') == True && $(field 'stem\.log') == True ]] || stop 'ambiguous state read'
+printf '%s\n' "$result" | awk '
+    !done && /^run [0-9a-f]{8}: stop [0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{3} \(recovery required=(True|False), stateOk=(True|False), validated=(True|False)\)$/ {runs++; next}
+    !done && runs && $0=="ALL RUNS STOPPED ("runs" runs)" {done=1; next}
+    {bad=1}
+    END {exit (bad || !done)}' || stop 'missing stopped result'
+
+# Consume the state_read.ps1 fields in order. runs_check verifies the log
+# contents and counts but keeps only the first occurrence of each key.
+fields=$(printf '%s\n' "$state" | python3 -I - 3<&0 2>/dev/null <<'PY'
+import re, sys
+from collections import deque
+lines = deque(open(3, encoding="utf-8").read().split("\n")[:-1])
+def field(key, pattern):
+    name, sep, value = lines.popleft().partition("=")
+    if not sep or name != key or not re.fullmatch(pattern, value):
+        sys.exit(1)
+    return value
+
+utc = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}\.[0-9]{7}Z"
+number, flag = r"[0-9]+", "True|False"
+field("nowUtc", utc)
+field("records", "1")
+suffixes = ("txt.heartbeat", "log", "lock", "manual", "manual.gate")
+for suffix in suffixes:
+    field("files." + suffix, number)
+for suffix in suffixes:
+    field("stem." + suffix, "True" if suffix in ("log", "lock") else flag)
+count = int(field("recmeta.lines", number))
+accounts = int(field("recmeta.accountLines", "0|1"))
+for _ in range(count):
+    if lines[0].startswith("rec."):
+        lines.popleft()  # opaque record line
+    else:
+        field("recmeta.accountMatchesStem", flag)
+        accounts -= 1
+if accounts:
+    sys.exit(1)
+
+def heartbeat(prefix):
+    seen = {}
+    while lines[0].startswith(prefix):
+        name = lines[0].partition("=")[0]
+        key = name[len(prefix):]
+        if not key or key in seen:
+            sys.exit(1)
+        seen[key] = field(name, r"[0-9a-f]{32}" if key == "run" else ".*")
+    if "missing" in seen and seen != {"missing": "True"}:
+        sys.exit(1)
+    return seen.get("run")
+
+if heartbeat("hb1.") != heartbeat("hb2."):
+    sys.exit(1)
+stamp = field("nowUtc2", utc)
+field("log.count", number)
+field("log.terminated", "True")
+digest = field("log.sha256", "[0-9a-f]{64}")
+for kind in ("startup", "drill", "manualOn"):
+    field("id." + kind, r"[0-9]+/[0-9]+")
+field("log.since", "")
+field("log.sent", number)
+if any(not line.startswith("log: ") for line in lines):
+    sys.exit(1)
+print(digest, stamp)
+PY
+) || stop 'ambiguous state read'
+read -r digest utc <<< "$fields"
 stamp=$(date -u -d "$utc" +%s 2>/dev/null) || stop 'invalid state time'
 [[ $stamp =~ ^[0-9]{10}$ ]] || stop 'invalid state time'
 unset state result
@@ -114,8 +179,21 @@
     esac
 fi
 printf '%s\n' "$out" | awk -v tag="$tag" '
-    !moved && /^\.(txt|log|lock|manual|gate|heartbeat) [1-9][0-9]*$/ {next}
-    !moved && $2~/^[1-9][0-9]*$/ && $0=="ARCHIVED "$2" files to FastEval50K_archive\\"tag {moved=1; next}
+    BEGIN {
+        split(".txt .log .lock .manual .gate .heartbeat", ext)
+        for (i in ext) rank[ext[i]]=i+0
+    }
+    !moved && ($1 in rank) && $2~/^[1-9][0-9]*$/ && $0==$1" "$2 {
+        if (rank[$1]<=last || $2>2147483647) bad=1
+        last=rank[$1]
+        if (last<=3) required++
+        subtotal+=$2
+        next
+    }
+    !moved && $2~/^[1-9][0-9]*$/ && $0=="ARCHIVED "$2" files to FastEval50K_archive\\"tag {
+        if (required!=3 || subtotal>$2) bad=1
+        moved=1; next
+    }
     moved && !empty && $0=="DEMO files now: 0" {empty=1; next}
     {bad=1}
     END {exit (bad || !empty)}' || stop 'archive response unconfirmed, inspect both folders'
```

### `archive/test_archive.py`

```diff
--- a/archive/test_archive.py
+++ b/archive/test_archive.py
@@ -20,2 +20,3 @@
 NOW = int(dt.datetime(2026, 12, 17, 20, tzinfo=dt.timezone.utc).timestamp())
+EXTRA_LOG = STEM + "0.log"  # covered by the same privacy assertions
 
@@ -53,2 +54,5 @@
 rc=0
+if [[ $kind == post && -n ${INVENTORY:-} ]]; then
+    echo "FastPass50K: $INVENTORY"
+fi
 python3 -B "$1" || rc=$?
@@ -68,2 +72,7 @@
 HOST = r'''
+# Simulate a Windows hidden file on Linux. Only -Force sees it.
+function Get-ChildItem($LiteralPath, [switch]$Force) {
+    Microsoft.PowerShell.Management\Get-ChildItem -LiteralPath $LiteralPath -Force:$Force |
+        Where-Object { $Force -or $env:FAULT -ne 'hidden' -or $_.Name -ne $env:EXTRA_LOG }
+}
 [Console]::WriteLine('ready')
@@ -71,2 +80,3 @@
     $env:HOME = $dir
+    $env:USERPROFILE = $dir
     $env:CLOCK = [Console]::ReadLine()
@@ -74,2 +84,3 @@
     $env:LOCK = [Console]::ReadLine()
+    $env:DOCS = if ($env:FAULT -eq 'redirected') { "$dir/redirected" } else { "$dir/Documents" }
     $global:LASTEXITCODE = 0
@@ -92,9 +103,18 @@
         [[ -z $3 && $2 == 90 ]] || exit 92
+        edit=${STATE_EDIT:-}
         export CLOCK=$READ_TIME ;;
     "$HOME"/bot/impl_archive/archive/archive_state_fe.ps1)
-        echo move >> "$HOME/calls"
         [[ $2 == 60 ]] || exit 93
         export CLOCK=$MOVE_TIME
-        if [[ $FAULT == proof ]]; then set -- "$1" "$2" ""; fi
-        if [[ $FAULT == changed ]]; then echo change >> "$LOG"; fi ;;
+        if [[ $3 == CHECK ]]; then
+            echo check >> "$HOME/checks"
+            edit=${CHECK_EDIT:-}
+            if [[ $FAULT == held ]]; then export FAULT=; fi
+        else
+            echo move >> "$HOME/calls"
+            edit=${MOVE_EDIT:-}
+            if [[ $FAULT == proof ]]; then set -- "$1" "$2" ""; fi
+            if [[ $FAULT == changed ]]; then echo change >> "$LOG"; fi
+            if [[ $FAULT == late_link ]]; then ln "$LOG" "$HOME/alias"; fi
+        fi ;;
     *) exit 94 ;;
@@ -104,4 +124,4 @@
 read -r -t 20 rc <&"$PS_OUT"
-tr -d '\r' < "$HOME/out" | python3 -I "$HOME/tools/playback/mask.py" | sed -E 's/DEMO[0-9]+/DEMO/g'
-if [[ $2 == 60 && $FAULT == noisy ]]; then echo 'PRIVATE.txt'; fi
+tr -d '\r' < "$HOME/out" | python3 -I "$HOME/tools/playback/mask.py" | sed -E 's/DEMO[0-9]+/DEMO/g' | sed "$edit"
+if [[ $2 == 60 && $3 != CHECK && $FAULT == noisy ]]; then echo 'PRIVATE.txt'; fi
 exit "$rc"
@@ -120,3 +140,3 @@
         env = dict(PATH=dotnet + os.pathsep + os.environ["PATH"], HOME=temp.name, TMPDIR=temp.name,
-                   DOTNET_ROOT=dotnet, DOTNET_CLI_TELEMETRY_OPTOUT="1",
+                   DOTNET_ROOT=dotnet, DOTNET_CLI_TELEMETRY_OPTOUT="1", EXTRA_LOG=EXTRA_LOG,
                    POWERSHELL_TELEMETRY_OPTOUT="1", POWERSHELL_UPDATECHECK="Off")
@@ -164,3 +184,3 @@
         wrapper = (HERE / self.launch.name).read_text()
-        wrapper = wrapper.replace("/mnt/data/orderflox-research", str(tools))
+        wrapper = wrapper.replace("/mnt/data/orderflox-research", '"$HOME/tools"')
         wrapper = wrapper.replace("dt.datetime.now(ct)", 'dt.datetime.fromisoformat(__import__("os").environ["GUARD_CT"]).replace(tzinfo=ct)')
@@ -192,3 +212,3 @@
             self.assertIn(docs, ps)
-            ps = ps.replace(docs, '"$env:HOME/Documents"').replace("Start-Sleep -Seconds 7", "")
+            ps = ps.replace(docs, '$env:DOCS').replace("Start-Sleep -Seconds 7", "")
             clock = "([DateTimeOffset]::FromUnixTimeSeconds([long]$env:CLOCK))"
@@ -320,2 +340,90 @@
 
+    def extra_log(self, name, **kwargs):
+        (self.src / name).write_text(START.replace(RUN, "b" * 32))
+        self.before = self.snapshot()
+        self.refused(**kwargs)
+
+    def test_extra_numbered_log(self):
+        self.extra_log(EXTRA_LOG)
+
+    def test_extra_unnumbered_log(self):
+        self.extra_log("DEMO.log")
+
+    def test_extra_hidden_log(self):
+        self.extra_log(EXTRA_LOG, FAULT="hidden")
+
+    def before_read(self, **kwargs):
+        self.before = self.snapshot()
+        self.refused(**kwargs)
+        self.assertEqual(self.calls, ["rows"])
+        self.assertTrue((self.root / "checks").is_file())
+
+    def test_redirected_documents(self):
+        # Leave step 12's DB in place but move the source to the shell folder.
+        self.nt = self.root / "redirected/NinjaTrader 8"
+        self.nt.mkdir(parents=True)
+        self.src = self.src.rename(self.nt / "FastEval50K")
+        self.dest = self.nt / "FastEval50K_archive" / TAG
+        self.before_read(FAULT="redirected")
+
+    def test_linked_documents(self):
+        docs = self.nt.parent
+        target = docs.rename(self.root / "target")
+        docs.symlink_to(target, target_is_directory=True)
+        self.before_read()
+
+    def test_hard_link_before_read(self):
+        os.link(self.log, self.root / "alias")
+        self.before_read()
+
+    def test_symlink_before_read(self):
+        target = self.log.rename(self.root / "target")
+        self.log.symlink_to(target)
+        self.before_read()
+
+    def test_hard_link_after_read(self):
+        self.refused(FAULT="late_link")
+        self.assertEqual(self.calls, ["rows", "read", "move"])
+
+    def test_noisy_precheck(self):
+        self.before_read(CHECK_EDIT="$a PRIVATE")
+
+    def test_trailing_state_stop(self):
+        self.refused(STATE_EDIT="$a STOP: PRIVATE")
+
+    def test_unexpected_state_field(self):
+        self.refused(STATE_EDIT="1a unknown=PRIVATE")
+
+    def test_duplicate_log_count(self):
+        self.refused(STATE_EDIT="/^log[.]count=/a log.count=0")
+
+    def test_duplicate_heartbeat_run(self):
+        self.refused(STATE_EDIT="/^hb2[.]run=/a hb2.run=" + "b" * 32)
+
+    def test_conflicting_heartbeat_samples(self):
+        self.refused(STATE_EDIT="/^hb1[.]run=/s/" + RUN + "/" + "b" * 32 + "/")
+
+    def test_missing_since(self):
+        self.refused(STATE_EDIT="/^log[.]since=/d")
+
+    def test_duplicate_since(self):
+        self.refused(STATE_EDIT="/^log[.]since=/p")
+
+    def run_report_fault(self, edit):
+        # Filter the private checker's output, preserving its exit status.
+        code = self.launch.read_text()
+        call = 'python3 -IB "$H/runs_check.py" /dev/stdin 2>&1'
+        self.assertIn(call, code)
+        self.launch.write_text(code.replace(call, call + " | sed '" + edit + "'"))
+        self.refused()
+
+    def test_wrong_run_total(self):
+        self.run_report_fault("s/(1 runs)/(2 runs)/")
+
+    def test_missing_run_report(self):
+        self.run_report_fault("/^run /d")
+
+    def test_invalid_run_report(self):
+        self.run_report_fault("s/^run .*/STOP: PRIVATE/")
+
     def test_bad_tags(self):
@@ -344,2 +452,48 @@
 
+    def bad_inventory(self, line):
+        self.invoke(INVENTORY=line)
+        self.assertNotEqual(self.rc, 0)
+        self.assertEqual(self.output, "STOP: files moved but step 12 did not confirm zero\n")
+        self.assertTrue(self.dest.exists())
+
+    def test_inventory_prefix_only(self):
+        self.bad_inventory("STOP: PRIVATE")
+
+    def test_inventory_wrong_name(self):
+        self.bad_inventory("PRIVATE.log 3 bytes")
+
+    def test_inventory_bad_size(self):
+        self.bad_inventory("DEMO.log unknown bytes")
+
+    def test_inventory_trailing_text(self):
+        self.bad_inventory("DEMO.txt.heartbeat 3 bytes PRIVATE")
+
+    def bad_counts(self, edit):
+        self.invoke(MOVE_EDIT=edit)
+        self.assertNotEqual(self.rc, 0)
+        self.assertEqual(self.output, "STOP: archive response unconfirmed, inspect both folders\n")
+        self.assertNotIn("post", self.calls)
+        self.assertTrue(self.dest.exists())
+
+    def test_no_counts(self):
+        self.bad_counts("/^[.]/d; s/ARCHIVED 8/ARCHIVED 1/")
+
+    def test_missing_txt_count(self):
+        self.bad_counts("/^[.]txt /d")
+
+    def test_missing_log_count(self):
+        self.bad_counts("/^[.]log /d")
+
+    def test_missing_lock_count(self):
+        self.bad_counts("/^[.]lock /d")
+
+    def test_repeated_count(self):
+        self.bad_counts("/^[.]gate /p")
+
+    def test_unordered_counts(self):
+        self.bad_counts("s/^[.]gate /.swap /; s/^[.]heartbeat /.gate /; s/^[.]swap /.heartbeat /")
+
+    def test_excess_subtotal(self):
+        self.bad_counts("s/ARCHIVED 8/ARCHIVED 6/")
+
     def test_step12_evidence(self):
```
