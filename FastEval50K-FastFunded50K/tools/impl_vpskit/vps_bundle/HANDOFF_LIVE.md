# Manual handoff on the live VPS

**Owner only. Keep NinjaTrader open for the emergency request and stopped-row checks. Close it before replacing any durable record.** Use this for emergency intervention on the one verified running row. A normal flat shutdown follows INSTALL_LIVE §7A. A switch request cannot cancel orders, flatten the account, recall an earlier action or prove that the bot has stopped. Manual HOLD also suppresses the strategy's emergency exits and cancellations.

## Prepare once

- Review `R156` (`LIVE TOOLS READY AFTER FIXES`) and its R156 fixes are complete and verified offline (85/85 handoff helper calls passed on Linux PowerShell 7.4.6); actual Windows/NTFS sharing, junctions, installed PowerShell 7 execution, and NinjaTrader `MANUAL ON` acknowledgment still require verification on the VPS before live reliance. `docs/RECOVERY.md` in this live kit is updated for `FastEval50K v44` and `FastFunded50K v5` (`v43`/`v4` are superseded). Verify the actual installed build and user-data directory locally. This packet grants no purchase, installation or start approval. Check the reference source SHA-256 hashes below.
  - `FastEval50K.cs` (v44) — `5457cd1bab60d972ea15a314412b52871a8a81d1b49d9e95543cc05e005f64f4`
  - `later_funded/FastFunded50K.cs` (v5) — `ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376`
- Keep the two reviewed scripts together with this guide (`manual_on_live.ps1`, `manual_release_live.ps1`, `HANDOFF_LIVE.md`) in a private owner-only local tools folder outside NinjaTrader's data tree AND outside the read-only SSH agent folder `C:\ats-live\` (standardized example: `C:\ats-owner-tools\`; NO access for `livewatch_ro`). **Install official PowerShell 7 (`pwsh`) on the VPS on Saturday** and ALWAYS use a clean **PowerShell 7 console (`pwsh -NoProfile`)** as the Windows desktop user running NinjaTrader — built-in Windows PowerShell 5.1 (`powershell.exe`) fails immediately on line 4 (`Set-StrictMode -Version 3`; see `OPEN_FOR_SESSION.md` C5). Change to `C:\ats-owner-tools\`. Run scripts with `.\`, never dot-source them. Use no remote agent, redirection or script logging. Keep account data, paths, log text, balances and the full run ID private on the VPS.
- Verify an independent emergency route and one designated operator before exposure. Check the Control Center account, contract, connection, strategy and exact run against the startup and watchdog evidence, record and advancing heartbeat (RECOVERY §1). Verify no other row, instance or legacy strategy can submit. The scripts see files only. A filename cannot prove provider, account identity or live status. Two different account names can map to the same filename.
- Use exactly one bot throughout. The commands below show evaluation. For funded, replace **every** `FastEval50K` with `FastFunded50K`. Each call prints one masked `LIVE` result line. Check `$LASTEXITCODE` immediately. Zero means that step completed. Treat a refusal, interruption, missing line or nonzero exit as unresolved. Do not bypass a failed check.

## Request while the row is running

```powershell
.\manual_on_live.ps1 -Bot FastEval50K
```

1. Expect `LIVE request created UTC … to … - verify acknowledgment`. An action already holding the gate can finish first. If busy, establish outstanding outcomes independently before retrying. For an existing switch or uncertain creation, flush or close, inspect the switch locally and leave it in place. Never overwrite, backdate, rename or delete it. The gate's existence says nothing about ownership.
2. Confirm the switch exists. In Output or the log, verify the **fresh** `MANUAL ON UTC` event for the exact path and previously recorded run ID. Compare its embedded UTC time against the request start. Detection can precede completion. Neither an ordinary HOLD nor a gate or switch access failure proves acknowledgment.
3. Under RECOVERY §3 require two successive fresh heartbeat samples for that run, with advancing UTC dispatch and completed audit times after detection. Require `completed=True`, `held=True`, `manualHold=True`, `stateOk=True` and `validated=True` for a running validated handoff. For clean flat require `recoveryRequired=False`. For a marked handoff require `recoveryRequired=True` and match RECOVERY status, pending date and signal to the reservation. A stale or incomplete sample leaves authority uncertain.
4. Verify exclusive control independently before assuming sole authority. Existing orders, late fills, attached protection, OCO, provider actions and platform shutdown or liquidation can still change exposure. If acknowledgment or connectivity fails, use the tested independent emergency route without waiting on a stalled heartbeat. Establish whether the strategy can still act. Follow RECOVERY §§3–4 for all orders and positions.

## Stop and capture, then reconcile

Keep the switch installed. Once independently safe and flat with no outstanding orders, **disable the exact strategy row**, leaving NinjaTrader running. Recheck the account after shutdown. Verify the last log entry is that run's complete watchdog stop, with no intervening startup, and the matching heartbeat is stationary (two identical reads at least seven seconds apart per INSTALL_LIVE §7A). Compare the recovery flag, pending signal, state and validation evidence under §5. The helpers require a complete timestamped stop line and the same 32-hex run ID in the nine heartbeat fields. A quiet heartbeat by itself can indicate a stall.

In the owner PowerShell 7 (`pwsh -NoProfile`) console, capture the accepted stop **before** stopped reconciliation.

```powershell
.\manual_release_live.ps1 -Bot FastEval50K -CheckStop
```

Expect `LIVE stop captured in this session - switch kept, reconcile before release`. This read-only step records the log line count and SHA-256, digests of the exact account and heartbeat, heartbeat and switch last-write times, and the selected bot in the current PowerShell 7 session. It creates no receipt file. Keep that console open. Do not launch separate `-File` processes for these two steps.

After `-CheckStop`, **close NinjaTrader before replacing any durable record** (INSTALL_LIVE §6C). Keep the PowerShell 7 console open and the switch in place. Complete RECOVERY §5 independently. Reconcile positions, orders, executions, fees, cash, history, dates, balances and the full 17-key durable record. Preserve evidence and resolve any marker while stopped under that procedure. Never clear flags alone. The helpers do no reconciliation. Leave the switch in place and the row disabled if anything remains uncertain.

## Release only after reconciliation

With the replacement configuration ready and the row still disabled, use the **same PowerShell 7 console**.

```powershell
.\manual_release_live.ps1 -Bot FastEval50K
```

Allow the full 20 seconds. Expect `LIVE switch removed after 20 seconds still - lock and gate kept`. A missing or changed stop, held handle or other failed check prevents removal. The captured proof is single-use. After any failure verify actual switch state and restart the stopped review before trying again. If the console closed or a new stop superseded the first one, repeat capture and reconciliation. Preserve the gate and lock. Never remove the switch by hand.

Normal stopped removal produces no OFF acknowledgment. If a running instance observes removal, HOLD stays latched. Restore the request through the gate if recovery continues. Removal neither restarts nor rearms a bot. Follow RECOVERY §6 before relying on a separately authorized restart. Verify the intended row, new run ID, connected services, flatness, balances, floor, status, live-on and watchdog startup evidence, absent switch, and two recent advancing successful audits with state and validation true and recovery, held and manualHold false.

## Protocol comparison

| Step | DEMO original | Live helper |
| --- | --- | --- |
| Identify | `manual_on.ps1` selects one DEMO record in FastEval50K and checks exact format 9 and account lines. | Both select a single consistent stem across the six recognized filenames. Check exact format and account keys against the bot's filename mapping. |
| Gate for request | Refuse an existing switch. Open sibling gate with OpenOrCreate, ReadWrite, FileShare.None. | Same. Never acquire the bot's instance lock for a request. |
| Install | CreateNew, Write, FileShare.None, Flush(true), dispose request, then dispose gate. | Same ordering, with both UTC times on one masked line. |
| Stop and inventory | `manual_release.ps1` requires an accepted A8 line count and SHA-256, matching record, switch, heartbeat, lock, log and retained gate. | `-CheckStop` captures the equivalent proof in memory under the two existing exclusive handles. Match the complete stop suffix to the heartbeat run. Recheck all six files for release. |
| Release handles | Open the existing instance lock with Open, ReadWrite, FileShare.None. Check the gate exists. | Open the same lock first, then open the **existing gate** exclusively as explicitly required for live removal. Keep both through verification and removal. The DEMO release itself only tests gate existence. |
| Still check | Under lock compare count, digest and final stop to A8. Sample heartbeat LastWriteTimeUtc, wait 20 seconds, compare timestamp and log digest again. | Same interval and comparisons. Also match heartbeat bytes, run, switch timestamp and file set. Require the exact prior account, all 17 record keys, no pending marker and no RECOVERY status on release. |
| Removal | Remove only the literal switch under lock. Keep both persistent files. | Same, dispose gate then lock even on refusal. No strategy or order API calls. |

## Scope and verification

Each helper looks in `NinjaTrader 8\<Bot>\` beneath the current user's local Documents folder. The helpers count hidden entries too. A second or mismatched stem among `.txt`, `.log`, `.lock`, `.txt.heartbeat`, `.manual.gate` and `.manual` blocks the operation. They reject `DEMO` and `Sim` prefixes case-insensitively, digits-only stems, reparse points in the path, and linked entries including hard links. Because Lucid's issued Tradovate account-name prefix is `unknown` until activation, check privately on Saturday whether the Lucid account name starts with `DEMO` or `Sim` (if it does, these helpers will refuse it; see `OPEN_FOR_SESSION.md` C10 before live exposure, and use the fallback local owner-entered path procedure in `docs/RECOVERY.md` §2/§6 only if an immediate emergency ever occurred before a fix). Both strategies preserve letters and decimal digits and map each other UTF-16 character to an underscore. Verify the original account locally. Keep this directory private, stationary and free of sync, redirects or competing file changes. Path checks cannot protect against concurrent replacement by an unrelated writer.

The documentation updates from `bot/impl_livehandoff/INSTALL_LIVE.diff` and `RECOVERY.diff` are already applied and reconciled in `bot/impl_vpskit/docs/` (with untouched upstream snapshots in `docs/orig/`). See `bot/impl_livehandoff/TEST_RESULTS.txt` for the isolated Linux PowerShell 7.4.6 tests. Actual Windows sharing, junctions, installed PowerShell 7 execution, and NinjaTrader acknowledgment remain host-side verification items on the VPS before live reliance.
