# Promote a passed eval to funded

Moves `lucid_e1` on FastEval50K v49 to `lucid_f1` on FastFunded50K v10 (preset 11) in one 16:00–16:50 CT break. It also works for `boxcar` and `fundednext`: change the firm, the aliases and, for FundedNext, the fees (1.88 and 0.94) in both tools and in the row. MFFU uses different bots and is refused.

- `promote_eval_to_funded_v8.ps1` runs on the VPS. Its file name and `StagedV8Path` predate v10 and still work. It installs and compiles v10, archives the evaluation's state files, updates the two Fleet config files and grants `fleetwatch_ro` read access.
- `fleet_promote_cutover.py` runs on Linux after the funded row is live. It retires the evaluation and enrolls the funded account in Fleet.

Neither tool enables, disables, adds or edits a strategy row. You do that by hand. Both change nothing until every check passes, and restore the original config and archived evaluation state files on a later failure (including rolling back `profiles.json` if `-PinLoadedMvid` verification fails; once NinjaTrader compiles `v10`, the compiled `v10` build remains installed until a rerun succeeds).

## Before pass day

1. Copy `impl_ff8/FastFunded50K.cs` to `C:\ats-staging\v10\` and the script to `C:\ats-staging\promote\`.
2. Save these settings as `C:\ats-staging\promote\settings.ps1`.

   ```powershell
   $promote = @{
       Firm = 'lucid'; EvalAlias = 'lucid_e1'; FundedAlias = 'lucid_f1'
       FundedAccount = 'env:ATS_FUNDED_ACCOUNT'
       StagedV8Path  = 'C:\ats-staging\v10\FastFunded50K.cs'
       CompileScript = 'C:\ats-staging\gui\nt_compile_v46.py'
   }
   ```

3. Rehearse at any time with a made-up account name. A dry run changes nothing.

   ```powershell
   cd C:\ats-staging\promote
   . .\settings.ps1
   $env:ATS_FUNDED_ACCOUNT = 'REHEARSAL-1'
   .\promote_eval_to_funded_v8.ps1 @promote -DryRun -SkipWindowCheck
   ```

   While the evaluation is still trading, expect three refusals: it holds its lock, its status is not PASSED, and its log does not end with a clean stop. With a trade open, it also reports an unreconciled trade and a log that does not end flat. Fix anything else now.

4. Rehearse the Linux side from this folder with made-up values. It must end with `RESULT=DRY_RUN_OK`. If it asks for a different revision, use that number.

   ```bash
   python3 -I -B fleet_promote_cutover.py --dry-run \
     --state-dir ~/.local/state/live_watch_fleet \
     --eval-alias lucid_e1 --funded-alias lucid_f1 \
     --funded-binding $(openssl rand -hex 16) --new-revision 2 \
     --dll-sha256 $(openssl rand -hex 32) --disk-mvid $(uuidgen) \
     --loaded-mvid $(uuidgen) --trade-date <next trading date, YYYY-MM-DD>
   ```

## 16:00–16:50 CT, on the VPS desktop

Use the desktop session, not SSH, because the compile helper presses F5 in NinjaTrader. Leave NinjaTrader running.

1. **16:00** Confirm no open positions or working orders. Disable every strategy row on this host.
2. Enter the real funded account. The prompt hides it and keeps it out of the command history.

   ```powershell
   cd C:\ats-staging\promote
   . .\settings.ps1
   $env:ATS_FUNDED_ACCOUNT = Read-Host -MaskInput 'Funded account ID'
   .\promote_eval_to_funded_v8.ps1 @promote -DryRun
   ```

3. When that ends with `RESULT=DRY_RUN_OK`, run it for real.

   ```powershell
   .\promote_eval_to_funded_v8.ps1 @promote
   ```

   Allow five minutes for the compile. `Test-BreakWindow` enforces the `16:00–16:48 CT` clock window at both startup and pre-config cutover; the operator must also confirm the host is flat and that the next session is not a holiday or on Fleet's shortened-session list. Without `CompileScript`, press F5 in the NinjaScript Editor when it asks.
4. Wait for `RESULT=OK`. The last line is the handoff JSON, also saved as `handoff.json` in the archive folder it names. That folder holds the real account names, so keep it on the VPS.
5. Remove the old FastEval50K row. Add a FastFunded50K row with the **Dry start** settings below. Leave it disabled, then reopen it to check every value.

If the run ends without `RESULT=OK`, leave every row disabled. Fix the cause and rerun before 16:48, or wait for the next break.

## FastFunded50K row

Values in bold differ from the strategy's defaults.

| Platform setting | Value |
|---|---|
| Instrument, data series | The registry's contract (`MNQ 03-27`), Last, 1 minute |
| Trading hours | Use instrument settings (CME US Index Futures ETH) |
| Days to load | **300** (the strategy needs 120 full cash sessions) |
| Account | **The new funded account** |
| Calculate, start behavior | On bar close, Wait until flat |
| Maximum bars look back, bars required to trade | 256, 20 |
| Entries per direction, entry handling | 1, Unique entries |
| Exit on session close | On, 30 seconds |
| Stop and target submission | Per entry execution |
| Set order quantity, time in force, slippage | Strategy, GTC, 0 |

| Strategy property | Dry start | Live | Note |
|---|---|---|---|
| `MaxMicros` | **1** | 40 | |
| `DrillOnly` | **true** | false | true blocks normal entries |
| `VerifiedRoundTurn` | -1 | **1.00** | |
| `CashOnlyEntryPerMicro` | -1 | **0.50** | HOLDs at startup if `DrillOnly` is true |
| `AccountStartBalance` | 50000 | 50000 | |
| `FloorOverride` | 0 | 0 | Any other value HOLDs the first start |
| `TrailingDrawdown` | 2000 | 2000 | |
| `FloorLock` | 100 | 100 | |
| `CostPerMicro` | 2.0 | 2.0 | |
| `BacktestChain` | false | false | |
| `DrillTimes` | empty | empty | |
| `DrillAccount` | empty | empty | |
| `ChainStart` | default | default | Analyzer only |
| `TradeLogPath` | empty | empty | Analyzer only |
| `FundedEndDate` | empty | empty | Analyzer only |
| `FundedDataExceptions` | empty | empty | Analyzer only |
| `ProfitTarget` | 3000 | 3000 | Not used by this bot |
| `AbandonBelowRoom` | 1000 | 1000 | Not used by this bot |
| `DeadRoom` | 60 | 60 | Not used by this bot |
| `NewAccountDelayMinutes` | 30 | 30 | Not used by this bot |
| `ShareNight` | 0.20 | 0.20 | Not used by this bot |
| `ShareOpen` | 0.30 | 0.30 | Not used by this bot |
| `ShareMidday` | 0.20 | 0.20 | Not used by this bot |
| `DrillSide` | 0 | 0 | Not used by this bot |
| `DrillStopTicks` | 40 | 40 | Not used by this bot |
| `DrillTargetTicks` | 80 | 80 | Not used by this bot |
| `DrillHoldMinutes` | 10 | 10 | Not used by this bot |

There is no preset to select. v10 fixes preset 11 in code, and the log shows it as `mode funded 11`.

## After 17:00 CT

If the next trading date is on Fleet's shortened list, leave the row off until the reopen before the next full session.

**Dry start**

1. In the Accounts tab, confirm the funded account is connected and its cash value is exactly $50,000.00. The first start HOLDs on anything else.
2. Enable the row and open `FastFunded50K\<stem>.log`. Wait for all four lines, with no `HOLD` or `warning`:
   - `startup ... stateOk=True, orders and prices connected=True, flat=True, recovery required=False`
   - `session <date>, confirmed cash 50000.00 ... status trading`
   - `live on MNQ 03-27 ... active contract True, mode funded 11, status trading`
   - `watchdog started`
3. **Do not disable the row before the `session` line.** The account record is saved just before it. Without that record, the next start HOLDs.
4. Disable the row. The log must end with `watchdog stopped, recovery required=False , stateOk=True`.

**Live**

5. Change the four bold rows to their **Live** values, reopen the row to check them, then enable it. Expect the same four lines, plus `MaxMicros 40` and `fees per micro=1`.
6. After about 20 seconds, pin the loaded build. Fleet rejects every read until this is done.

   ```powershell
   .\promote_eval_to_funded_v8.ps1 -Firm lucid -FundedAlias lucid_f1 -PinLoadedMvid
   ```

   Expect `FLEET_VERIFY=OK`, `issues=[]` and `RESULT=OK`.
7. On Linux, run this with `--dry-run`, then again with `--apply`. The first four values come from the handoff JSON, and `loadedMvid` from step 6. The first funded date is the next trading date: for a row enabled on Tuesday evening, Wednesday.

   ```bash
   python3 -I -B fleet_promote_cutover.py --dry-run \
     --state-dir ~/.local/state/live_watch_fleet \
     --eval-alias lucid_e1 --funded-alias lucid_f1 \
     --funded-binding <fundedBinding> --new-revision <newHostRevision> \
     --dll-sha256 <dllSha256> --disk-mvid <diskMvid> \
     --loaded-mvid <loadedMvid> --trade-date <first funded date, YYYY-MM-DD>
   ```

   Check that the binding on the `RETIRE` line equals `retiredBinding` in the handoff.
8. Run `linux/fleet_check.sh evidence lucid_f1` from the Fleet folder. It must exit 0 with `"issues":[]`.

If step 6, 7 or 8 fails, disable the row while you fix it. Always complete the dry start cleanly before enabling live settings; if time runs out inside the eligible window, leave the row disabled until the next eligible `16:00–16:50 CT` CME break.

## If something fails

| Message | What to do |
|---|---|
| `still holds its lock` | Disable that strategy row. |
| `status is '', not PASSED` | The account's own cash record is below $3,000. Do not promote. |
| `does not end with a clean stop` | Enable the evaluation row, wait for `watchdog started`, then disable it. |
| `unreconciled trade`, `does not end flat` or `unreleased manual HOLD` | Reconcile first. See Desktop handoff in the Fleet README. |
| `unregistered file(s)` | Move files that belong to no enrolled account out of the state folders. |
| `no verified FastFunded50K v10 build` | Fix the compile error shown in the NinjaScript Editor, then rerun. |
| `ROLLED_BACK` | The config and state files are restored. Fix the cause and rerun. An already compiled v10 is reused. |
| `ROLLBACK_INCOMPLETE`, or the window was closed mid-run | Copy `config_before\*.json` back to `C:\ats-fleet\private\` and the `<stem>.*` files back to `FastEval50K\`. |
| The first funded start HOLDs and left no `<stem>.txt` | Disable the row, fix the cause, move `FastFunded50K\<stem>.*` out of the folder, then enable. |
| Linux `BUSY` | A Fleet pass is running. Retry in a minute. |

The Linux tool saves the original files in `promote_backups/` inside the config folder.

## Limits

- **`-Stage observe`** enrolls the account at one micro with unknown fees, for a firm whose fees are not verified yet. Going live from there means editing the stage, sizing, fees and revision on both sides by hand. For LucidPro, use the default, `verified`.
- **Older `live_watch` watcher:** it still expects FastEval50K, so its checks fail after the archive. Stop or repoint it separately.
- **Telemetry log pull (`~/.local/state/ats_telemetry/pull_map.tsv`):** replace the retired `lucid_e1` / `FastEval50K` row with `lucid_f1` / `FastFunded50K` after promotion so daily telemetry stops polling the archived eval folder and ingests funded `TELEMETRY_V1` events cleanly.
- **Other accounts on the same host** must be stopped for the compile. Fleet reports `RESTART` for them afterwards and needs its state reconciled, as its README describes.
- **Restarting NinjaTrader** can change the loaded build ID. Repeat step 6 and update `LIVE_EXPECTED_MVID` on Linux.
- The Windows script is tested on Linux with PowerShell 7.4 and 7.7, a simulated `icacls` and a synthetic DLL. The live dry run is the first test on real Windows.

## Tests

From `bot/`. The suites are independent, so they can run at the same time.

```bash
cd impl_promote/tests
for s in Cutover Promotion Refusal Rollback Chain Runbook; do python3 -B -m unittest test_promote.${s}Tests & done; wait
```
