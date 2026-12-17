Implemented both helpers and all supporting files in `bot/impl_livehandoff`.

- `manual_on_live.ps1` and `manual_release_live.ps1`
- `HANDOFF_LIVE.md` with operator instructions and protocol comparison
- `INSTALL_LIVE.diff` and `RECOVERY.diff`
- Offline tests and `TEST_RESULTS.txt`

**Verification passed.** 84 helper calls across 49 fixtures, including 67 expected refusals, two real 20-second release checks, zero unmasked results and zero failures. Both documentation diffs applied cleanly to disposable copies.

Release requires a prior `-CheckStop` invocation in the same PowerShell window to preserve the DEMO accepted-stop digest check. Removal holds both the gate and instance lock exclusively.

Original files remain unchanged. Windows-specific behavior and the R6 delta review remain outstanding before live use.

IMPLEMENTED