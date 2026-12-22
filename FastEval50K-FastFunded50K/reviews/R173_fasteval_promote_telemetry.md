**VERDICT: GO**

**Blocking findings: none**, in either kit.

## Fix before 08:31 CT today (outside both kits)
**The Fleet watcher can't start.** `fleet-watch@.service` runs `~/.local/share/ats-fleet/linux/fleet_check.sh`, but the files are installed one level up, with no `linux/` folder. `systemd-analyze` reports "No such file or directory".

All four timers are enabled, and the first fires at 08:31. The alert hook is inside `fleet_eval.py:852`, so a failed start sends no alert. Moving both files into `linux/` fixes it. I changed nothing.

## `impl_promote`
- **Tests:** 31/31 pass on PowerShell 7.7. The Windows-script suites also pass on 7.4.
- **Safety gates:** the break window (`promote_eval_to_funded_v8.ps1:50-53`, `276-277`) and the v8 hash check (`:281-283`) both refuse before anything changes. The hash matches `impl_ff8`.
- **Archive and config:** archived files are hash-checked (`:401-407`), config files are swapped atomically (`:88-97`), and failures roll back (`:172-193`).
- **Account ID:** it is accepted only through `env:` or `file:` and is masked in all output (`:55-81`).
- **Linux cutover:** retirement, cursor, revision and permission rules match `fleet_eval.py`. A dry run against your real config, with made-up values and an empty state folder, ended in `DRY_RUN_OK`.
- **README table:** all 27 properties match v8.
- **Extra check:** Windows line endings plus a dry start followed by a live start, which your tests don't cover, ended with `issues=[]`.

## `impl_telemetry`
- **Tests:** 42/42 pass.
- **No blocking of NinjaTrader:** the log opens with `ReadWrite|Delete` sharing (`vps_log_pull.ps1:40-41`). .NET Framework appends with `FileShare.Read`, so the two are compatible. This matters because a failed append makes the bot HOLD (`FastEval50K.cs:7922-7928`).
- **Command length:** 7,271 characters at most, including the `cmd.exe` wrapper, which leaves 920 spare.
- **Pull script:** the allowlist, SSH flags, leak guard, atomic `0600` write and fail-open behavior all hold.
- **Real snapshot:** the leak scan found nothing, and re-ingesting it gave `rejected=0`.
- **Schema fixes:** `safety_event` accepts no nulls. The `RECOVERY` filter drops only routine lines, and every fault line I tried still registers.

## Frozen files and privacy
No frozen file has changed since the 2026-12-19 freeze, and the bundle's `SHA256SUMS` verify. Both kits contain only the public v8 source hash and synthetic placeholders.

## Non-blocking
1. **`impl_promote/README.md`, Limits section:** it doesn't mention the telemetry pull map. After a promotion, the `lucid_e1` pull fails daily with status 3 and marks reports incomplete. The funded log isn't collected until you add a `lucid_f1` / `FastFunded50K` row to `pull_map.tsv`.
2. **`fleet_promote_cutover.py:29`:** the default Fleet path doesn't exist on this machine, so it uses the repo copy. The two are identical today, and the `linux/` fix resolves this too.
3. **`snapshots/lucid_e1_v46.log`:** this older snapshot holds two unmasked MVIDs. It is outside both kits but still being ingested.

## Not verified
- **`chi1`:** I did not connect to it, and I did not run Windows PowerShell 5.1 or 7.6.11. For 5.1 I relied on your live pull and a syntax check.
- **First real use:** `icacls`, the F5 compile, the archive move and the config swap have only run against Linux stand-ins. The README's live dry run stops before them, so they first run for real inside the break window.
