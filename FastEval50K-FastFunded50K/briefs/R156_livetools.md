Context (please read first): the owner's own NinjaTrader 8 strategies FastEval50K and FastFunded50K, which will run on the
owner's own Windows VPS on a prop-firm evaluation account. Your current folder holds two small new tool sets. Work read-only. Do not
start other agents. Do not use the network.

This is the only review of both (owner's rule: "Make sure to avoid review churn"; required fixes must be small and exact; the session
applies them and confirms them with the tests; no second review). The owner decided on 16 Dec ~18:20 (verbatim labels):
- "Slot + morning checks (Recommended)": as for the DEMO sessions, through the restricted read-only SSH an agent checks after each slot
  end (08:35, 11:20, 14:35, 15:35 CT) and each morning and reports in the session; no popups; tools never switch anything off.
  -> `live_watch/` (brief `implementation_brief_live_watch.md`, report `implementer_report_live_watch.md`, tests
  `live_watch/tests/`, `live_watch/TEST_RESULTS.txt`).
- "Live helpers (Recommended)": `manual_on_live.ps1` / `manual_release_live.ps1` for FastEval50K or FastFunded50K, finding the single
  live account without printing it, with the RECOVERY.md gate and lock protocol; the owner runs them on the VPS in an emergency.
  -> `handoff/` (brief `implementation_brief_handoff.md`, report `implementer_report_handoff.md`, tests `handoff/test_offline.sh`).
- "Off for shortened days (Recommended)": the owner switches the row off before each shortened session; agents remind the day before.
The originals they build on (read in place): `../ord_fe/`, `../ord_ff/` (DEMO slot checks, deployed grammar `log_grammar.py`),
`../rehearsal_fe/state_read.ps1`, `manual_on.ps1`, `manual_release.ps1`, `../review_live41/RECOVERY.md`, `../review_live41/FastEval50K_v44.cs`,
`../review_ff5/FastFunded50K_v5.cs`, the live host notes `../impl_livehost/` (SETUP_HOST.md Step 10: forced command, read-only user).
Tests: `pwsh` is at `~/.local/pwsh/pwsh` with `DOTNET_ROOT=~/.dotnet-sdk` (`python3 -B live_watch/tests/test_live_watch.py`;
`bash handoff/test_offline.sh ~/.local/pwsh/pwsh`); if your sandbox cannot run them, say so and judge by reading.

Review, with a concrete failure scenario for anything you require:
1. Safety: nothing writes on the VPS except the hand-off helpers' documented switch files; the SSH dispatcher accepts only the exact
   requests; no tool sends, cancels or changes orders, switches anything off, or raises a desktop notification; failures report
   ATTENTION, never OK.
2. Privacy: the live account is never printed (LIVE), no log lines or file names leave the evaluator, evidence stays private.
3. Correctness: `live_watch/log_grammar.py` is an extended copy of the deployed grammar: does it keep every deployed rule (including
   the 16 Dec corrections: a startup clearance after order activity or a stop is refused) and are the extensions right? Do the slot
   checks prove what the runbook says (flat and no working order after each slot end, heartbeat, HOLD/terminal status, the C4
   startup pair only at startup)? The shortened-day reminder. Are the hand-off helpers' gate, lock and timing steps identical to the
   DEMO scripts and RECOVERY.md (the side-by-side table in `handoff/HANDOFF_LIVE.md`)?
4. Saturday usability: `live_watch/SETUP_HOST.diff`, `handoff/INSTALL_LIVE.diff`, `handoff/RECOVERY.diff`, the runbooks.
Use: set up on the VPS on or after Saturday 19 Dec; in use from the first live trade (Tue 22 or Wed 23 Dec, only with the owner's go).
End with exactly one line: "RESULT: LIVE TOOLS READY" or "RESULT: LIVE TOOLS READY AFTER FIXES" or "RESULT: LIVE TOOLS NOT READY".
