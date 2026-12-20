VPS Bundle — File Placement Guide (Chicago-Area Windows VPS)
============================================================

Verify every file against SHA256SUMS before copying and after transfer to the VPS:
- On Linux:   sha256sum -c SHA256SUMS
- On Windows: Get-FileHash <file> -Algorithm SHA256  (compare to SHA256SUMS, case-insensitive)

Never copy credentials, account names/numbers, or raw NinjaTrader logs into shared locations.

PowerShell runtime requirements (see OPEN_FOR_SESSION.md C5):
- Install official PowerShell 7 (pwsh) on the Chicago Windows VPS on Saturday 19 Dec and
  confirm `pwsh --version` returns 7.x.
- Run `manual_on_live.ps1` and `manual_release_live.ps1` ONLY in PowerShell 7 (`pwsh -NoProfile`).
  The full helper success path was tested under PowerShell 7 (see the C5 correction).
- Keep Windows PowerShell 5.1 (`powershell.exe`) for `verify_live_install.ps1` (supports
  ReflectionOnlyLoad to report real on-disk `dll_file_mvid`) and for `sshd_config`'s
  `ForceCommand` running `ssh_dispatch.ps1` (verify `state FastEval50K` under `powershell.exe`
  on Saturday Step 20; if a 5.1 issue appears, see OPEN_FOR_SESSION.md C5).

Saturday account check before transfer (SATURDAY_RUN Steps 5, 10 and 15)
- The owner verifies the actual provider privately. Stop for a digits-only name,
  local simulation or playback. Report only whether the name starts with DEMO
  or Sim (case-insensitive). The session applies contingency_c10/APPLY.md once
  on the build machine, case1 for no or case2 for yes. Use the resulting nine-file
  manifest and verify its case hash on both sides. Stop on any mismatch.

1. Read-only SSH agent scripts (install on Saturday — SETUP_HOST Step 10 & SATURDAY_RUN Step 16/18)
   Destination folder: owner-chosen admin-writable folder outside Documents\NinjaTrader 8\
                       (standardized path used across docs and sshd_config: C:\ats-live\)
   - verify_live_install.ps1  -> C:\ats-live\verify_live_install.ps1
     (Note: comment examples in the unchanged reviewed script still mention v43/v4; the code
     accepts any vN build and 64-hex pin, e.g., v45 / v5.)
   - live_state_read.ps1      -> C:\ats-live\live_state_read.ps1
   - ssh_dispatch.ps1         -> C:\ats-live\ssh_dispatch.ps1
   Permissions: Administrators write/full; dedicated non-admin read-only SSH user
   (standardized username: livewatch_ro) Read & Execute ONLY (no Write, Modify, or Delete).

2. Owner-only emergency manual handoff files (docs/INSTALL_LIVE.md §7 & HANDOFF_LIVE.md)
   Destination folder: private owner-only local tools directory outside Documents\NinjaTrader 8\
                       AND outside C:\ats-live\ (standardized path: C:\ats-owner-tools\)
   - manual_on_live.ps1       -> C:\ats-owner-tools\manual_on_live.ps1
   - manual_release_live.ps1  -> C:\ats-owner-tools\manual_release_live.ps1
   - HANDOFF_LIVE.md          -> C:\ats-owner-tools\HANDOFF_LIVE.md
   Permissions: Trading desktop user (<trading_user>) / Administrators only;
                NO access for livewatch_ro.
   Run ONLY locally in a clean PowerShell 7 console (`pwsh -NoProfile`) as `<trading_user>`
   from `C:\ats-owner-tools\`.

3. Strategy source files — DO NOT INSTALL OR COMPILE ON SATURDAY 19 DEC
   Both `.cs` files are already named exactly as NinjaTrader requires them installed.
   Keep both `.cs` files in private owner staging storage OUTSIDE `Documents\NinjaTrader 8\`
   until Monday 21 Dec drills + readiness review pass and explicit owner go-live approval
   (owner 16 Dec ~19:55 decision: "Drills Mon, live Tue 22 (Recommended)").

   - FastEval50K.cs  (current evaluation build: FastEval50K v45 FINAL)
     Pinned SHA-256: 6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a
     Earliest owner-authorized placement and compile Tuesday 22 Dec 16:00-16:50 CT,
     with 0 enabled rows. Verify the VPS build’s own DLL hash and loaded MVID.
     Keep both fee inputs at -1 through the supervised one-micro trade with separate
     owner go. The owner switches off before Wednesday 17:00 CT. Destination:
       Documents\NinjaTrader 8\bin\Custom\Strategies\FastEval50K.cs
     (Copy directly as FastEval50K.cs; never keep a second FastEval50K*.cs or FastPass50K.cs
     inside Strategies\.)

   - later_funded/FastFunded50K.cs  (current funded build: FastFunded50K v5; v4 is superseded)
     Pinned SHA-256: ed483d359a75a59a11f04d6cb7d8c56312ea13aa1145c0e6284d43cc6d474376
     Later destination (ONLY after passing evaluation, completing funded review/approval,
     and preparing the funded account):
       Documents\NinjaTrader 8\bin\Custom\Strategies\FastFunded50K.cs
     (Copy directly as FastFunded50K.cs; never reuse FastEval50K state files for funded.)
