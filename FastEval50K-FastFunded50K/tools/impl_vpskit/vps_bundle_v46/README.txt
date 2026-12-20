VPS Bundle v46 — File Placement Guide (Chicago-Area Windows VPS)
================================================================

Verify every file against SHA256SUMS before copying and after transfer to the VPS:
- On Linux:   sha256sum --strict -c SHA256SUMS
- On Windows: Get-FileHash <file> -Algorithm SHA256  (compare to SHA256SUMS, case-insensitive)

Never copy credentials, account names/numbers, or raw NinjaTrader logs into shared locations.

PowerShell runtime requirements:
- Install official PowerShell 7 (pwsh) on the Chicago Windows VPS (pwsh --version -> 7.x).
- Run manual_on_live.ps1 and manual_release_live.ps1 ONLY in PowerShell 7 (pwsh -NoProfile).
- Keep Windows PowerShell 5.1 (powershell.exe) for verify_live_install.ps1 and sshd_config ForceCommand.

Account Prefix Check (C10) BEFORE Transfer:
- After purchasing LucidPro $50K (DLL OFF, TDV/NT) and connecting in NinjaTrader, check privately
  whether the account name starts with DEMO or Sim (case-insensitive). Report ONLY yes or no to
  the session (never the name). The session applies C10 (case1=no, case2=yes) to vps_bundle_v46
  and gives you the updated SHA256SUMS hash to verify before transfer.

1. Read-only SSH agent scripts -> C:\ats-live   - verify_live_install.ps1
   - live_state_read.ps1
   - ssh_dispatch.ps1
   Permissions: Administrators Full; livewatch_ro Read & Execute ONLY.

2. Owner-only emergency handoff scripts -> C:\ats-owner-tools\ (NO access for livewatch_ro)
   - manual_on_live.ps1
   - manual_release_live.ps1
   - HANDOFF_LIVE.md

3. Strategy source files -> Documents\NinjaTrader 8\bin\Custom\Strategies   - FastEval50K.cs (build v46 — daytime VORB+VBreak2 default, AbandonBelowRoom=300, SafetyFlat 15:05 CT,
     VBreak2 shortened-day guard, Stage-2 bounded unverified entry-fee exit fix)
     SHA-256: 5b1eeadf99b771da44828f0d9e945f31c9588bd2c77bdc9becd233f556282a6c
     Install into Documents\NinjaTrader 8\bin\Custom\Strategies\FastEval50K.cs and press F5 (Compile)
     in NinjaScript Editor while 0 strategy rows exist and markets are closed / flat.

   - later_funded/FastFunded50K.cs (build v7 — keep OUTSIDE Strategies\ until evaluation passes)
     SHA-256: 86acbce5f91cd02e378b7a3e63e9a51ae24f9e2ebe20a55caaa89fec76f1f4ff
