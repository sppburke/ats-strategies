Context (please read first): the owner's own NinjaTrader 8 strategies FastEval50K and FastFunded50K. They will run on the owner's
own Windows VPS on a prop-firm evaluation account. You write two small PowerShell helpers, notes and offline tests in your current
folder (`bot/impl_livehandoff`) only. Do not start other agents. Do not use the network. Run nothing on any machine except offline
tests with stubs in your folder.

The owner's decision (16 Dec ~18:20, verbatim label "Live helpers (Recommended)"): `manual_on_live.ps1` and `manual_release_live.ps1`
for FastEval50K or FastFunded50K, which find the single live account without printing it and follow the same gate and lock protocol
as `RECOVERY.md`; reviewed once; the owner runs them on the VPS in an emergency. Background: `NOTES/GOLIVE_1216.md` M2 and R6
(/mnt/data/ats-strategies-backtests/NOTES/GOLIVE_1216.md). The DEMO originals to generalize (read in place, do not edit):
`bot/rehearsal_fe/manual_on.ps1` and `bot/rehearsal_fe/manual_release.ps1` (they hard-code `DEMO\d+` and `FastEval50K`). The protocol:
`bot/review_live41/RECOVERY.md` sections 1-3 and 6 (the `.manual` switch, holding `<stem>.manual.gate` exclusively while creating or
removing it, the lock-still check, what the bot does when it sees the switch). The strategy code that reads the switch:
`bot/review_live41/FastEval50K_v44.cs` (search `.manual`), FastFunded50K: `bot/review_ff4/FastFunded50K_v4.cs`. Live host notes:
`bot/impl_livehost/SETUP_HOST.md`, `INSTALL_LIVE.md`.

Deliver:
1. `manual_on_live.ps1 -Bot FastEval50K|FastFunded50K` and `manual_release_live.ps1 -Bot ...`: find the single live account stem in
   `Documents\NinjaTrader 8\<Bot>\` (refuse none or several; refuse DEMO*, Sim* and digits-only stems; refuse links/reparse points);
   apply exactly the gate, lock and timing protocol of RECOVERY.md (and of the DEMO scripts) for creating and for releasing the
   switch; never print the stem or any account name (print `LIVE`), file contents or log lines; print one clear result line and exit
   non-zero on any refusal. They never touch orders, NinjaTrader settings or any other file.
2. `HANDOFF_LIVE.md`: when and how the owner runs them on the VPS (with NinjaTrader running), what to expect, and the exact text to add
   to `INSTALL_LIVE.md` and `RECOVERY.md` (as unified diffs `INSTALL_LIVE.diff`, `RECOVERY.diff`).
3. Offline tests with `pwsh` (`~/.local/pwsh/pwsh`, `DOTNET_ROOT=~/.dotnet-sdk`) in a fake Documents folder: normal switch on and
   release for each bot, no stem, two stems, DEMO or digits-only stem, a held gate, an existing switch, a reparse point, and output
   never containing the synthetic stem. Show that the protocol steps match the DEMO scripts (a side-by-side table in
   `HANDOFF_LIVE.md`). `TEST_RESULTS.txt` with the exact commands and totals.
End your final message with "IMPLEMENTED" or "NOT COMPLETE".
