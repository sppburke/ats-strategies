---
name: a7-box-cleanup-safety
description: "a7-max cleanup (owner 18 Dec \"clean up a7-max as needed\"): archive-then-remove tool and the PowerShell 5.1 junction hazard proven on the box"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-18T23:15:36.020Z
---

Owner, 18 Dec ~14:46 CT: "clean up a7-max as needed". Done 17:14 CT, after the v45 install and record swap. Old outbox receipts (before 12-11),
compile-check `addcheck_*` folders and zips, wait lists (before 12-11) and old staging `.cs` copies were zipped into `C:\ats\cleanup_20261218\`
and then removed. Tool, tests, R164 review and receipts: `2026-12-08-per-future/review_boxclean_1218/` (`box_clean2.ps1` + `launch_clean2.ps1`).

**Why:**
- `C:\ats` is shared by several workflows: ats-strategies-backtests, orderflox, ninja-bot and 0dte. Only provably disposable items were touched.
- These were left alone:
  - Other workflows' data.
  - NinjaTrader folders and windows.
  - Chrome, the Recycle Bin and the big backups. Those went to the owner as a question.
- The box test at 15:22 proved that Windows PowerShell 5.1 `Get-ChildItem -Recurse` and `Remove-Item -Recurse` follow directory junctions. The first script deleted a junction target outside its selection.

**How to apply:**
- For any later box deletion:
  - Select exact names.
  - Walk folders explicitly and refuse reparse points.
  - Archive first and verify every SHA-256.
  - Re-check that the box is idle and that the selection is unchanged.
  - Delete only re-verified files, then remove folders bottom-up without recursion.
- Run box deletions only with the box idle, never during an install or swap window.
- Install receipts reopen Strategy Analyzer windows, which reached 8 again after the install. Leave NinjaTrader window management to the install procedures.
- Local PowerShell 7.7.1 is available at `/mnt/data/tools/powershell-7.7.1/pwsh` for testing scripts offline. The final test must still run under 5.1 on the box.

Owner decisions 39-40 (18 Dec ~17:25-17:35):
- Done, with these results:
  - The Recycle Bin was emptied with Clear-RecycleBin (+8.0 GB).
  - `C:\ats\backup_nt8172_docs` (1.45M files) and `NinjaTrader 8\db_eastern_backup` were deleted with `rd /s /q`. A box test first proved that rd removes a junction without following it.
  - Chrome was exited fully. It runs in background mode (HKCU Run GoogleChromeAutoLaunch), so WM_CLOSE only closes its window, and it needed `taskkill /F /T`. Its settings were kept.
  - Commit headroom went from 4.2 to 6.8 GB.
- Lesson: a box check built with printf collapsed `''` quotes, so a WQL filter matched nothing and reported 0 processes. That was a false report, later corrected to the owner. Write box PowerShell with quoted heredocs, and count processes with Get-Process.

Related: [[clean-up-after-yourself]], [[box-never-idle]], [[nt-memory-restart]].
