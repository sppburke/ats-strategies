# R156 handoff corrections

Each unified diff compares the reviewed copy in `../review_livetools/handoff/` with the corresponding file in `bot/impl_livehandoff/`.

## `manual_on_live.ps1`

```diff
--- a/manual_on_live.ps1
+++ b/manual_on_live.ps1
@@ -9,6 +9,27 @@
     throw 'refused'
 }
 
+function Read-LinesShared($path) {
+    # Allow the running strategy to replace the record during discovery.
+    $share = [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
+    for ($attempt = 1; $attempt -le 3; $attempt++) {
+        $stream = $reader = $null
+        try {
+            $stream = [IO.FileStream]::new($path, [IO.FileMode]::Open, [IO.FileAccess]::Read, $share)
+            $reader = [IO.StreamReader]::new($stream)
+            $lines = [Collections.Generic.List[string]]::new()
+            while ($null -ne ($line = $reader.ReadLine())) { $lines.Add($line) }
+            return ,$lines
+        } catch [IO.IOException] {
+            if ($attempt -eq 3) { throw }
+            Start-Sleep -Milliseconds 100
+        } finally {
+            if ($null -ne $reader) { $reader.Dispose() }
+            if ($null -ne $stream) { $stream.Dispose() }
+        }
+    }
+}
+
 function Get-LiveBase {
     $docs = [Environment]::GetFolderPath('MyDocuments')
     if ($docs -notmatch '\A(?:[a-z]:\\|/(?!/))') { Refuse 'local Documents unavailable' }
@@ -46,7 +67,7 @@
 
     $base = [IO.Path]::Combine($dir.FullName, $stem)
     $record = [Collections.Generic.Dictionary[string,string]]::new([StringComparer]::Ordinal)
-    foreach ($line in [IO.File]::ReadAllLines("$base.txt")) {
+    foreach ($line in (Read-LinesShared "$base.txt")) {
         if ($line -cnotmatch '\A([^=]+)=([^=]*)\z' -or $record.ContainsKey($Matches[1])) {
             Refuse 'malformed or duplicate record field'
         }
```

## `test_handoff.ps1`

```diff
--- a/test_handoff.ps1
+++ b/test_handoff.ps1
@@ -164,6 +164,15 @@
     Assert-True (![IO.File]::Exists("$b.manual")) 'bad record got switch'
 }
 
+New-Case 'record open with delete sharing'
+$share = [IO.FileShare]::ReadWrite -bor [IO.FileShare]::Delete
+$held = [IO.File]::Open("$b.txt", 'Open', 'ReadWrite', $share)
+try {
+    Invoke-Checked on 'request created UTC'
+    Assert-True ([IO.FileInfo]::new("$b.manual").Length -eq 0) 'missing or nonempty switch'
+} finally { $held.Dispose() }
+Assert-True ([IO.File]::ReadAllText("$b.txt") -ceq $record) 'shared record changed'
+
 New-Case 'held gate'
 $held = [IO.File]::Open("$b.manual.gate",'OpenOrCreate','ReadWrite','None')
 try { Invoke-Checked on 'REFUSED - gate busy' } finally { $held.Dispose() }
```

## `HANDOFF_LIVE.md`

```diff
--- a/HANDOFF_LIVE.md
+++ b/HANDOFF_LIVE.md
@@ -1,10 +1,12 @@
 # Manual handoff on the live VPS
 
-**Owner only. Keep NinjaTrader open.** Use this for emergency intervention on the one verified running row. A normal flat shutdown follows INSTALL_LIVE §7A. A switch request cannot cancel orders, flatten the account, recall an earlier action or prove that the bot has stopped. Manual HOLD also suppresses the strategy's emergency exits and cancellations.
+**Owner only. Keep NinjaTrader open for the emergency request and stopped-row checks. Close it before replacing any durable record.** Use this for emergency intervention on the one verified running row. A normal flat shutdown follows INSTALL_LIVE §7A. A switch request cannot cancel orders, flatten the account, recall an earlier action or prove that the bot has stopped. Manual HOLD also suppresses the strategy's emergency exits and cancellations.
 
 ## Prepare once
 
-- Complete the M2/R6 delta review of these two scripts, notes and tests before live use. The reference code is FastEval50K v44 and FastFunded50K v4. The recovery text in `review_live41` still names v43. Verify the actual installed build and user-data directory locally. This packet grants no purchase, installation or start approval.
+- Complete the M2/R6 delta review of these two scripts, notes and tests before live use. The recovery text in `review_live41` still names v43. Verify the actual installed build and user-data directory locally. This packet grants no purchase, installation or start approval. Check the reference source SHA-256 hashes below.
+  - FastEval50K v44 — `5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4`
+  - FastFunded50K v5 — `ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`
 - Keep the two reviewed scripts together with this guide in a private local tools folder outside NinjaTrader's data tree. Use a clean PowerShell 7 console (`pwsh -NoProfile`) as the Windows desktop user running NinjaTrader. Change to that tools folder. Run scripts with `.\`, never dot-source them. Use no remote agent, redirection or script logging. Keep account data, paths, log text, balances and the full run ID private on the VPS.
 - Verify an independent emergency route and one designated operator before exposure. Check the Control Center account, contract, connection, strategy and exact run against the startup and watchdog evidence, record and advancing heartbeat (RECOVERY §1). Verify no other row, instance or legacy strategy can submit. The scripts see files only. A filename cannot prove provider, account identity or live status. Two different account names can map to the same filename.
 - Use exactly one bot throughout. The commands below show evaluation. For funded, replace **every** `FastEval50K` with `FastFunded50K`. Each call prints one masked `LIVE` result line. Check `$LASTEXITCODE` immediately. Zero means that step completed. Treat a refusal, interruption, missing line or nonzero exit as unresolved. Do not bypass a failed check.
@@ -32,7 +34,7 @@
 
 Expect `LIVE stop captured in this session - switch kept, reconcile before release`. This read-only step records the log line count and SHA-256, digests of the exact account and heartbeat, heartbeat and switch last-write times, and the selected bot in the current PowerShell session. It creates no receipt file. Keep that console open. Do not launch separate `-File` processes for these two steps.
 
-Complete RECOVERY §5 independently. Reconcile positions, orders, executions, fees, cash, history, dates, balances and the full 17-key durable record. Preserve evidence and resolve any marker while stopped under that procedure. Never clear flags alone. The helpers do no reconciliation. Leave the switch in place and the row disabled if anything remains uncertain.
+After `-CheckStop`, **close NinjaTrader before replacing any durable record** (INSTALL_LIVE §6C). Keep the PowerShell console open and the switch in place. Complete RECOVERY §5 independently. Reconcile positions, orders, executions, fees, cash, history, dates, balances and the full 17-key durable record. Preserve evidence and resolve any marker while stopped under that procedure. Never clear flags alone. The helpers do no reconciliation. Leave the switch in place and the row disabled if anything remains uncertain.
 
 ## Release only after reconciliation
 
```

## `INSTALL_LIVE.diff`

```diff
--- a/INSTALL_LIVE.diff
+++ b/INSTALL_LIVE.diff
@@ -1,6 +1,29 @@
 --- a/impl_livehost/INSTALL_LIVE.md
 +++ b/impl_livehost/INSTALL_LIVE.md
-@@ -221,6 +221,16 @@
+@@ -195,7 +195,7 @@
+ | 7 | **`session` reconciliation line** (`<stem>.log`) | `session <YYYY-MM-DD>, confirmed cash 50000.00, model 0.00, floor -2000.00, room 2000.00, daily 0.00, status trading` *(proves USD `CashValue` read succeeded and matches `$50,000.00`)* | `bot/impl_v41/FastEval50K.cs:4456-4457`; `bot/impl_v41/RECOVERY.md:28`; `NOTES/GOLIVE_1216.md` I2, P5 |
+ | 8 | **`live on` line** (`<stem>.log`) | `live on MNQ 03-27, start 50000.00, yardstick <positive>, active contract True, mode evaluation, status trading` | `bot/impl_v41/FastEval50K.cs:3698-3700`; `bot/rehearsal_fe/state_eval.py:327-330` |
+ | 9 | **`watchdog started` line** (`<stem>.log`) | `watchdog started, heartbeat <path>\<stem>.txt.heartbeat, run=<same 32-hex>` | `bot/impl_v41/FastEval50K.cs:3705`; `bot/rehearsal_fe/state_eval.py:149,155` |
+-| 10 | **Connection diagnostics (`C4` check)** (`<stem>.log`) | Ideal: zero `connection update` lines with `Connecting`/`ConnectionLost`/`Disconnected`, and zero `connection lost` lines. **If `connection update Status=Connecting, PriceStatus=Connecting, ..., deferred=True` appears** (even if later cleared by `connection confirmed, deferred update cleared`), **STOP before Stage 2**: ordinary `DrillOnly=False` starts do not defer `Connecting / Connecting` and will HOLD immediately until `GOLIVE_1216.md` C4 is addressed. | `bot/impl_v41/FastEval50K.cs:5789-5790`; `bot/impl_v41/RECOVERY.md:36-38`; `bot/cal_fe/diag_conn.py:19-32`; `NOTES/GOLIVE_1216.md` C4 |
++| 10 | **Connection diagnostics (`C4` check)** (`<stem>.log`) | For FastEval50K v44 and FastFunded50K v5, expect both services `Connected`. The only exception is a startup `Status=Connecting, PriceStatus=Connecting` report before the first timer check with `live Status=Connected, live PriceStatus=Connected, deferred=True`. Repeated qualifying reports may share one deferral. If deferred, require exactly one `connection confirmed, deferred update cleared` from that first check. This cleared pair is no reason to stop, including on ordinary starts. **STOP** for any other non-Connected status, a missing clearance, a renewed deferral or any disconnect. | `bot/impl_v44/FastEval50K.cs:6704-6735,6816-6835` and `bot/impl_ff5/FastFunded50K.cs:6815-6846,6927-6946` |
+ | 11 | **Format-9 state record** (`<stem>.txt`) | Exactly **17 lines/keys**: `format=9`, `account=<exact>`, `mode=evaluation`, `FundedVersion=10`, `start=50000`, `floor=-2000`, `status=`, `confirmedProfit=0`, `modelProfit=0`, `dayPnl=0`, `recoveryRequired=0`, `pendingSignal=`, `pendingDate=`, and all four dates (`lastEod`, `confirmedDate`, `modelDate`, `dayPnlDate`) equal to the current Chicago trading date `YYYY-MM-DD` | `bot/rehearsal_fe/state_eval.py:27-28,34,79-83,332`; `bot/impl_v41/RECOVERY.md:28` |
+ | 12 | **Heartbeat** (`<stem>.txt.heartbeat`) | Two reads >= `7` s apart: all 9 keys present, advancing UTC timestamps (`d1 <= c1 < d2 <= c2`), same `run`, and flags `completed=True`, `held=False`, `manualHold=False`, `stateOk=True`, `validated=True`, `recoveryRequired=False` | `bot/impl_v41/FastEval50K.cs:5805-5809`; `bot/rehearsal_fe/state_eval.py:19,98-124` |
+ | 13 | **Cleanliness** | Zero `HOLD:` lines, zero `additional safety fault:` lines, `0` orders/executions/positions in Control Center, and `0` relevant error lines in `Documents\NinjaTrader 8\log\log.<YYYYMMDD>*.txt` | `bot/rehearsal_fe/state_eval.py:168,293`; `bot/install_1216/ntlog_count.ps1:28,41` |
+@@ -210,17 +210,28 @@
+        1. In **`Documents\NinjaTrader 8\FastEval50K\<stem>.log`** (or `FastFunded50K\<stem>.log` for funded) and echoed in **`New > NinjaScript Output`**, verify the startup `LogSettings()` line prints **`MaxMicros 1`** (`trading hours CME US Index Futures ETH / CME US Index Futures ETH, cash sessions 120, ranges <N >= 20>, MaxMicros 1, quantity Strategy, brackets PerEntryExecution`, `bot/impl_v43/FastEval50K.cs:4564-4565`; `bot/impl_ff4/FastFunded50K.cs:4678-4679`) and Settings line 1 prints `fees per micro=unknown, first fill requires reconciliation`. If `MaxMicros` is not `1`, disable immediately (Section 7A).
+        2. In Control Center **`Strategies` tab** (`Properties` / row parameters) and **`Orders` / `Executions` tabs**, confirm trade 1 submits and fills at quantity **`1`** micro.
+      - The owner must supervise trade 1 continuously with both independent emergency controls available. With `VerifiedRoundTurn=-1`, an entry-side cash movement can prevent a strategy-requested exit before the reconciliation HOLD. Do not assume the strategy will close the trade. Verify flatness and zero working orders independently.
+-     - Allow one ordinary trade to open and close. Because `VerifiedRoundTurn = -1`, the bot intentionally HOLDS after closing (`HOLD: commission unverified, reconcile calibration trade and cash manually`; `bot/impl_v43/FastEval50K.cs:5020`; `bot/impl_ff4/FastFunded50K.cs:5134`). Switch off (Section 7A), inspect Control Center + Tradovate statement to measure exact per-MNQ round-turn fees (`U1`) and whether `Execution.Commission` is non-zero or cash-only (`U2`), verify order/execution IDs and `e.Order != null` (`C9`), and reconcile `<stem>.txt` while stopped (`bot/impl_v41/RECOVERY.md` §5).
++     - Allow one ordinary trade to open and close. Because `VerifiedRoundTurn = -1`, the bot intentionally HOLDS after closing (`HOLD: commission unverified, reconcile calibration trade and cash manually`; `bot/impl_v43/FastEval50K.cs:5020`; `bot/impl_ff4/FastFunded50K.cs:5134`). Switch off (Section 7A), inspect Control Center + Tradovate statement to measure exact per-MNQ round-turn fees (`U1`) and whether `Execution.Commission` is non-zero or cash-only (`U2`), verify order/execution IDs and `e.Order != null` (`C9`), and close NinjaTrader before reconciling or replacing the durable record `<stem>.txt` (`bot/impl_v41/RECOVERY.md` §5).
+   2. **Stage 3 (Verified live run — full size `MaxMicros = 40` ONLY after Stage 2 fee reconciliation):**
+      - **Precondition:** Do **not** raise `MaxMicros` above `1` until Stage 2 trade 1's fee reconciliation and stopped `<stem>.txt` update are complete. Complete reconciliation with NinjaTrader stopped. Verify `recoveryRequired=0`, cleared pending fields, reconciled cash, model and daily balances, correct dates and floor, and no terminal status before restarting.
+      - **Where `MaxMicros` is changed (row disabled):** In NinjaTrader Control Center -> **`Strategies` tab** -> open the disabled strategy row's **`Properties`** dialog -> **`Size` -> `MaxMicros`**, change `1` -> **`40`** (alongside setting `VerifiedRoundTurn = <verified>` and `CashOnlyEntryPerMicro = <verified or -1>`), click `OK`, and check `Enabled`.
+      - **Where `MaxMicros = 40` is checked (immediately on enable):** Verify **`MaxMicros 40`** in the startup `LogSettings()` line of **`<stem>.log`** and **`New > NinjaScript Output`** (`..., MaxMicros 40, quantity Strategy, brackets PerEntryExecution`), confirm Settings line 1 prints `fees per micro=<verified>` (not `unknown`), confirm clean startup and advancing heartbeats, and observe the first `17:00 CT` session rollover to confirm Tradovate/CQG does not trip `IdleHistory` (`NOTES/GOLIVE_1216.md` C9, P5).
+-  3. **Daily & holiday checks (`NOTES/GOLIVE_1216.md` P6):** Check flat & zero working orders after slot flats (`08:35`, `11:20`, `14:35`, and **`15:35 CT`** — 10 min before Lucid's `15:45 CT` cutoff; funded has no `08:35` slot), supervise or disable on shortened holidays (e.g., Dec 24, 2026), roll contract on NinjaTrader's rollover date while flat, and ensure at least one trade with `>= $1` net P&L every 30 calendar days (`firm-rules/lucid-report.md:91,96`; `NOTES/GOLIVE_1216.md` P6).
++  3. **Daily & holiday checks (`NOTES/GOLIVE_1216.md` P6):** Check flat & zero working orders after slot flats (`08:35`, `11:20`, `14:35`, and **`15:35 CT`** — 10 min before Lucid's `15:45 CT` cutoff; funded has no `08:35` slot), roll contract on NinjaTrader's rollover date while flat, and ensure at least one trade with `>= $1` net P&L every 30 calendar days (`firm-rules/lucid-report.md:91,96`; `NOTES/GOLIVE_1216.md` P6).
++     - **Off for shortened days (Recommended)** (owner decision, 16 Dec 2026). The owner must switch the live row off before each shortened session (§7A) and leave it off for that session. Agents remind the owner in the session the day before. For Thu 24 Dec 2026, switch off **before 17:00 CT Wed 23 Dec**. Check CME's holiday calendar before enabling monitoring, especially if starting after the 08:31 CT reminder on Wed 23 Dec.
+ 
+ ---
  
  ## 7. Switch-Off and Evaluation End (`NOTES/GOLIVE_1216.md` P7; `bot/impl_v41/RECOVERY.md` §§2–6)
  
@@ -8,8 +31,8 @@
 +
 +Before exposure, complete the M2/R6 delta review of `bot/impl_livehandoff`. Keep the reviewed `manual_on_live.ps1`, `manual_release_live.ps1` and `HANDOFF_LIVE.md` together in a private local tools directory outside NinjaTrader data and the read-only agent route. Verify local Documents, the single account, the loaded bot and independent emergency access. Open a clean PowerShell window as the NinjaTrader desktop user in that tools directory. Use the same window for both release steps. Substitute `FastFunded50K` throughout for the funded row.
 +
-+- For an emergency handoff, verify the exact running row, stem and run locally. Run `.\manual_on_live.ps1 -Bot FastEval50K` once. A successful request still requires the current run's acknowledgment and both heartbeat checks in RECOVERY §3. Manual HOLD suppresses strategy exits too.
-+- Keep the switch through shutdown and reconciliation. After verifying the disabled row and its final stop, run `.\manual_release_live.ps1 -Bot FastEval50K -CheckStop`. This keeps the switch and captures the stopped evidence in memory.
++- Keep NinjaTrader open for the emergency request and stopped-row checks. Verify the exact running row, stem and run locally. Run `.\manual_on_live.ps1 -Bot FastEval50K` once. A successful request still requires the current run's acknowledgment and both heartbeat checks in RECOVERY §3. Manual HOLD suppresses strategy exits too.
++- Keep the switch through shutdown and reconciliation. After verifying the disabled row and its final stop, run `.\manual_release_live.ps1 -Bot FastEval50K -CheckStop`. This keeps the switch and captures the stopped evidence in memory. Then close NinjaTrader before replacing any durable record (§6C). Keep the PowerShell window open.
 +- Only after independent reconciliation under RECOVERY §5 and replacement setup, run `.\manual_release_live.ps1 -Bot FastEval50K`. Allow the full 20 seconds. Follow RECOVERY §6 before any restart.
 +
 +Expect one masked LIVE line per call and `$LASTEXITCODE` zero on success. Treat failure or missing evidence as unresolved. Preserve files and follow HANDOFF_LIVE.md. Never use the DEMO scripts on this host.
```

## `RECOVERY.diff`

```diff
--- a/RECOVERY.diff
+++ b/RECOVERY.diff
@@ -1,21 +1,42 @@
 --- a/review_live41/RECOVERY.md
 +++ b/review_live41/RECOVERY.md
+@@ -53,9 +53,9 @@
+ 
+ **Wait for the first timer check on every live start.** No reservation, stop or target setup, entry, cancellation or FPX is authorized while waiting. Bar audits and Connected reports cannot complete the check. A missed scheduled minute stays skipped. Confirm the run and both advancing heartbeat samples before relying on the next authorized time.
+ 
+-**Read each `connection update` in the current run.** Only an observation run with `DrillOnly=true` and empty `DrillTimes` may show `deferred=True`. The event must report Connecting for both services while the original account and connection remain bound, both live values read Connected, no loss is latched and the first timer sample has yet to begin. After a successful check with no intervening loss, expect one `connection confirmed, deferred update cleared`. The timestamp records the log flush. Clearance cannot establish whether the original report was stale or a genuine interruption.
++**Read each `connection update` in the current run.** For FastEval50K v44 and FastFunded50K v5, C4 permits one startup deferral on observation, scheduled and ordinary starts. Only before the first timer check may `Status=Connecting, PriceStatus=Connecting` show `deferred=True`. Require the original account and connection to remain bound, `live Status=Connected, live PriceStatus=Connected` and no latched loss. Repeated qualifying reports may share this one deferral. If deferred, require exactly one `connection confirmed, deferred update cleared` from that first timer check. This cleared pair alone is no reason to stop. The timestamp records the log flush. Clearance cannot establish whether the original report was stale or a genuine interruption.
+ 
+-**Require a clean scheduled start.** A Connecting / Connecting event on a scheduled or ordinary trade-enabled start latches a loss immediately. A single adverse service, an explicit disconnection or an adverse report during or after sampling also latches a loss. A `?` means the live status was unavailable. Preserve all event, previous and live values. Check the account binding, services and logs even when the event reports Connected.
++**Stop qualification** for any other non-Connected status, a missing clearance, a renewed deferral or any disconnect. This includes a single adverse service, an unavailable live status (`?`) or a Connecting pair during or after the first check. Preserve all event, previous and live values. Check the account binding, services and logs even when the event reports Connected.
+ 
+ A failed first sample, including a read exception, latches a loss with the saved pair or `order or price connection unavailable`. Shutdown with an outstanding deferral also records a loss. Check Output if the account lock was unavailable. Messages can appear on a later flush. After the first check, a failed account or service binding, an unavailable service or an exception reading it also latches loss, even during a flat audit, cancellation, exit or final cash check. A later healthy reading cannot rearm the instance. Do not rely on an automatic exit or marker clearance after that loss. On HOLD or an unexplained connection exception, stop qualification and reconcile orders, executions, positions and cash before restarting. Preserve any marker and follow the handoff below if an action may have reached the account.
+ 
 @@ -99,6 +99,10 @@
  
  ## 2. Request the handoff
  
-+**Owner on the live VPS.** For FastEval50K or FastFunded50K, use the reviewed helpers from `bot/impl_livehandoff` and follow HANDOFF_LIVE.md. Keep NinjaTrader open. In a clean PowerShell window under the same user, from the private tools directory, run `.\manual_on_live.ps1 -Bot FastEval50K` after §1. Substitute `FastFunded50K` throughout for funded. The helper derives the path and performs the gated request below. Use only one request method. Its single LIVE line gives the UTC request interval on success. Require exit zero and continue with §3. A refusal, gate failure or old switch cannot prove acknowledgment.
++**Owner on the live VPS.** For FastEval50K or FastFunded50K, use the reviewed helpers from `bot/impl_livehandoff` and follow HANDOFF_LIVE.md. Keep NinjaTrader open for the emergency request and stopped-row checks through `-CheckStop`. In a clean PowerShell window under the same user, from the private tools directory, run `.\manual_on_live.ps1 -Bot FastEval50K` after §1. Substitute `FastFunded50K` throughout for funded. The helper derives the path and performs the gated request below. Use only one request method. Its single LIVE line gives the UTC request interval on success. Require exit zero and continue with §3. A refusal, gate failure or old switch cannot prove acknowledgment.
 +
 +### Original rehearsal procedure
 +
  For a first-start rehearsal, verify the clean baseline record before requesting a handoff. A switch arriving during initial setup can leave prior-use files without a baseline. Treat that condition as missing state and reconcile it while stopped.
  
  Run the entire PowerShell block together on the strategy host after checking the path. It stops on the first error. Enter the absolute .manual filename when prompted. Do not create the switch with Explorer, an editor, a redirected command or another process that bypasses the gate.
-@@ -324,6 +328,10 @@
+@@ -292,6 +296,8 @@
+ 
+ Here validated records the value just before shutdown. Compare the stopped recovery flag and signal to the record, run and heartbeat. A clean stop requires an empty signal. A marked stop must identify the same reservation and date. A genuine fault can leave the instance stopped with reconciliation unresolved. A false recovery flag cannot certify a clean record, particularly when stateOk or validated is false. Preserve original files. Never edit an in-use record.
+ 
++**Live handoff.** With NinjaTrader open, verify the disabled row, stopped run and stationary heartbeat and capture the stop with `-CheckStop` as described in §6. Then **close NinjaTrader before replacing any durable record** (INSTALL_LIVE §6C). Keep the switch installed and the same PowerShell window open through reconciliation.
++
+ - Verify terminal evidence and matched executions for entries, protective legs, FPX, platform and manual orders. Confirm flatness across instruments. Include outages, amendments, late fills and commissions.
+ - Reconstruct each Chicago trading date, actual gross proceeds, fees, final USD cash and modeled results using the configured cost. Verify the original baseline, confirmed profit, floor, daily results, funded cap if applicable and resulting status.
+ - If marked, install the independently reconciled format-9 record only while stopped. Retain all 17 keys and the correct account, mode, preset, baseline, dates and balances. A reconciled unmarked record has recoveryRequired=0, empty pendingSignal and pendingDate, and the proper resulting status. Never clear flags alone, delete history or reset the baseline. Missing state with prior lock, log or heartbeat evidence requires reconciliation. If any history is uncertain, keep the strategy disabled.
+@@ -324,6 +330,10 @@
  
  ## 6. Release and restart
  
-+**Owner on the live VPS.** Use the same bot as in §2. In the owner PowerShell window, after independently verifying the disabled row, stationary heartbeat and exact stopped run in §5, run `.\manual_release_live.ps1 -Bot FastEval50K -CheckStop`. Leave the switch installed and complete stopped reconciliation. Only then, with the replacement ready, run `.\manual_release_live.ps1 -Bot FastEval50K` in that same window. For funded, use `FastFunded50K` twice. The second call requires the saved log count and SHA-256, matching stop and unchanged heartbeat. It holds both the existing instance lock and gate exclusively through the 20-second check and removal of only the switch. Verify one LIVE success line and exit zero at each step. After any failure preserve the files, verify switch state and review the stop again. See HANDOFF_LIVE.md. No call restarts the row.
++**Owner on the live VPS.** Use the same bot as in §2. In the owner PowerShell window, after independently verifying the disabled row, stationary heartbeat and exact stopped run in §5, run `.\manual_release_live.ps1 -Bot FastEval50K -CheckStop`. Leave the switch installed and close NinjaTrader before replacing any durable record. Complete stopped reconciliation under §5. Only then, with the replacement ready, run `.\manual_release_live.ps1 -Bot FastEval50K` in that same window. For funded, use `FastFunded50K` twice. The second call requires the saved log count and SHA-256, matching stop and unchanged heartbeat. It holds both the existing instance lock and gate exclusively through the 20-second check and removal of only the switch. Verify one LIVE success line and exit zero at each step. After any failure preserve the files, verify switch state and review the stop again. See HANDOFF_LIVE.md. No call restarts the row.
 +
 +### Rehearsal and restart checks
 +
```

## `TEST_RESULTS.txt`

```diff
--- a/TEST_RESULTS.txt
+++ b/TEST_RESULTS.txt
@@ -14,9 +14,16 @@
 Refusal scenarios passed (67 refusals). Starting real timed runs.
 FastEval50K request, stopped read and release passed
 FastFunded50K request, stopped read and release passed
-PASS 84 helper calls in 49 fixtures, 67 refusals, 2 real 20 s waits, 16 dual lock probes, 2 removals, 0 unmasked results, 0 failures
+PASS 85 helper calls in 50 fixtures, 67 refusals, 2 real 20 s waits, 16 dual lock probes, 2 removals, 0 unmasked results, 0 failures
 suite exit 0
 
+All 84 original calls and 1 new call passed. The new fixture held the
+record open for ReadWrite with FileShare.ReadWrite and FileShare.Delete
+while manual_on_live.ps1 read the record and created the empty switch.
+The record content was unchanged. Linux tests concurrent access only.
+They cannot prove Windows/NTFS File.Replace behavior or NinjaTrader
+acknowledgment.
+
 All calls checked the exit code and exactly one masked LIVE line across all
 PowerShell streams. Checks covered both bots, a new and a retained gate,
 the strategy holding its lock during a request, absent or ambiguous records,
@@ -32,25 +39,93 @@
 The switch was retained on refusals. Successful releases preserved the gate,
 lock, log, heartbeat and reconciled record.
 
-Documentation patch test on disposable copies
----------------------------------------------
-(
-  set -eu
-  copies=$(mktemp -d "$PWD/.diff-test.XXXXXXXX")
-  trap 'rm -rf -- "$copies"' EXIT
+R156 reference files and document generation
+-------------------------------------------
+sha256sum ../impl_v44/FastEval50K.cs ../impl_ff5/FastFunded50K.cs
+sha256sum ../impl_livehost/INSTALL_LIVE.md ../review_live41/RECOVERY.md
+
+5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4  ../impl_v44/FastEval50K.cs
+ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376  ../impl_ff5/FastFunded50K.cs
+4e1ca74a05b3c8b6f8da87aaa3f880f8554c2f16e02990f3009deff4399245c9  ../impl_livehost/INSTALL_LIVE.md
+ea4c18d18a512fb3b165fd1b629c144703a3e7349cd242870bba21a1a310e9b4  ../review_live41/RECOVERY.md
+
+Both source hashes match HANDOFF_LIVE.md. Both original guide hashes were
+unchanged after patching. The following commands used disposable copies
+of the guides with the reviewed insertions and R156 corrections applied.
+
+set -eu
+edits=.r156-edits.sZJnih7w
+for path in impl_livehost/INSTALL_LIVE.md review_live41/RECOVERY.md; do
+  name=$(basename "$path" .md)
+  diff -u --label "a/$path" --label "b/$path" "../$path" "$edits/$path" > "$name.diff" || test "$?" -eq 1
+done
+grep '^@@' INSTALL_LIVE.diff RECOVERY.diff
+sha256sum "$edits"/*/*.md
+
+INSTALL_LIVE.diff:@@ -195,7 +195,7 @@
+INSTALL_LIVE.diff:@@ -210,17 +210,28 @@
+RECOVERY.diff:@@ -53,9 +53,9 @@
+RECOVERY.diff:@@ -99,6 +99,10 @@
+RECOVERY.diff:@@ -292,6 +296,8 @@
+RECOVERY.diff:@@ -324,6 +330,10 @@
+299d86a68080437eda76fbf3116f9ed8c6871cbfe3829ba6d6ca18941ffc2b0a  .r156-edits.sZJnih7w/impl_livehost/INSTALL_LIVE.md
+942a6d0f1b32387735b93ae31a4664c2218f42ba10b9ead2c483ad8e8790d8dd  .r156-edits.sZJnih7w/review_live41/RECOVERY.md
+
+Documentation patch test on fresh disposable copies
+---------------------------------------------------
+python3 -B - <<'PY'
+from pathlib import Path
+from tempfile import TemporaryDirectory
+import subprocess
+with TemporaryDirectory(dir=Path.cwd(), prefix='.diff-test.') as copies:
+    subprocess.run(['bash', '-eu', '-c', r"""
+  copies=$1
   mkdir "$copies/impl_livehost" "$copies/review_live41"
   cp ../impl_livehost/INSTALL_LIVE.md "$copies/impl_livehost/"
   cp ../review_live41/RECOVERY.md "$copies/review_live41/"
-  patch --batch --fuzz=0 -d "$copies" -p1 < INSTALL_LIVE.diff
-  patch --batch --fuzz=0 -d "$copies" -p1 < RECOVERY.diff
-  grep -q 'Owner emergency helpers' "$copies/impl_livehost/INSTALL_LIVE.md"
-  test "$(grep -c 'Owner on the live VPS' "$copies/review_live41/RECOVERY.md")" -eq 2
-)
+  patch --batch --verbose --fuzz=0 -d "$copies" -p1 < INSTALL_LIVE.diff > "$copies/patch.log"
+  patch --batch --verbose --fuzz=0 -d "$copies" -p1 < RECOVERY.diff >> "$copies/patch.log"
+  grep -E '^(patching file|Hunk #)' "$copies/patch.log"
+  test "$(grep -c '^Hunk #.*succeeded' "$copies/patch.log")" -eq 6
+  if grep -Ei 'offset|fuzz|failed' "$copies/patch.log"; then exit 1; fi
+  cd "$copies"
+  install=impl_livehost/INSTALL_LIVE.md
+  recovery=review_live41/RECOVERY.md
+  grep -q 'Owner emergency helpers' "$install"
+  test "$(grep -c 'Owner on the live VPS' "$recovery")" -eq 2
+  for doc in "$install" "$recovery"; do
+    grep -Fq 'FastEval50K v44 and FastFunded50K v5' "$doc"
+    grep -Fq 'Status=Connecting, PriceStatus=Connecting' "$doc"
+    grep -Fq 'live Status=Connected, live PriceStatus=Connected' "$doc"
+    grep -Fq 'connection confirmed, deferred update cleared' "$doc"
+    grep -Fq 'renewed deferral or any disconnect' "$doc"
+    grep -Fq 'Keep NinjaTrader open for the emergency request and stopped-row checks' "$doc"
+    grep -Fiq 'close NinjaTrader before replacing any durable record' "$doc"
+  done
+  grep -Fq 'Off for shortened days (Recommended)' "$install"
+  grep -Fq 'before 17:00 CT Wed 23 Dec' "$install"
+  grep -Fq 'Agents remind the owner in the session the day before' "$install"
+  if grep -E 'supervise or disable|starts do not defer|Only an observation run|Require a clean scheduled start' "$install" "$recovery"; then exit 1; fi
+  sha256sum --check <<'SHA'
+299d86a68080437eda76fbf3116f9ed8c6871cbfe3829ba6d6ca18941ffc2b0a  impl_livehost/INSTALL_LIVE.md
+942a6d0f1b32387735b93ae31a4664c2218f42ba10b9ead2c483ad8e8790d8dd  review_live41/RECOVERY.md
+SHA
+""", 'patch-test', copies], check=True)
+PY
 printf 'diff test exit %s\n' "$?"
 
 patching file impl_livehost/INSTALL_LIVE.md
+Hunk #1 succeeded at 195.
+Hunk #2 succeeded at 210.
 patching file review_live41/RECOVERY.md
+Hunk #1 succeeded at 53.
+Hunk #2 succeeded at 99.
+Hunk #3 succeeded at 296.
+Hunk #4 succeeded at 330.
+impl_livehost/INSTALL_LIVE.md: OK
+review_live41/RECOVERY.md: OK
 diff test exit 0
 
-2 patches, 3 hunks applied, 0 failures. Originals untouched.
-Linux link and sharing tests cannot verify Windows/NTFS or installed bot behavior.
+2 patches, 6 hunks applied (2 INSTALL_LIVE, 4 RECOVERY), 0 offsets,
+0 fuzz, 0 failures. Both results matched the staged documents by SHA-256.
+The original guides were untouched.
```
