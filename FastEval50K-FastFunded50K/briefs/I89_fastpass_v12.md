You are implementing version 12 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v11; an untouched copy is `FastPass50K_v11_original.cs`, and the v11 notes are `v11_CHANGES.md`, `v11_SCENARIOS.md`,
`v11_ANALYZER.md`. v11 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0 warnings
(`v11_compile_receipt.txt`; `v11_compile_SHA256SUMS` = hash of the exact source, v11). The eighth independent review of v11
is `R88_eighth_review.md` (result: READY FOR DRILLS AFTER FIXES; its offline replay of its proposed corrections kept all 3,853
evaluation trades, all 360 bracket permutations and the four funded diagnostic comparisons). Earlier reviews:
`R87_seventh_review.md` ... `R83_third_review.md` (drill list). Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`,
`README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`,
`src_ref/`. Do not start other agents. Do not use the network. Write only inside this folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v11. Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target arithmetic,
   `BacktestExecution`, or the trade CSV.
3. Keep every existing public property (name, type, default, order); new ones default to behaviour-neutral values.
4. Fail safe as before. Prefer the smallest change that closes each finding; do not restructure working code.

## What to implement

1. R88 section 9, items 1-4, with R88's proposed corrections where they fit: 3.1 (account-first managed partial exit-order
   evidence keeps its refresh requirement), 3.2 (terminal evidence follows callback-proven aliases; duplicate account rows do
   not depend on collection order), 3.3 (execution callback ids captured correctly; no cancellation through a silently changed,
   unproven handle), 3.4 (commission inspection before the final submission checks), 3.5 (a later cash movement cannot reuse
   an earlier return to baseline), 3.6 (static drill restrictions validated before any account file is created).
2. Funded Analyzer: R88 4.3 (COMPLETE cannot include outstanding orders or an incorrect payout), 4.4 (diagnostic order identity
   and date boundaries cannot authorize an invalid gap), 4.5 (funded historical closing executions validated).
3. Operator recovery switch (R88 section 7, drills 11, 14, 15: "a tested procedure ... that authored liquidation cannot
   compete with manual recovery"). While a file named `<account file stem>.manual` exists next to the state file (same folder,
   same stem as the `.txt` state record), the live strategy submits, changes and cancels no order of any kind (entries and
   exits alike), keeps observing and logging, and holds; it checks for the file on every watchdog tick and before every
   submission, change or cancellation, and logs the moment it appears and disappears. Removing the file does not resume
   trading by itself: the HOLD stays until the strategy is restarted after reconciliation. Document the operator procedure in
   a new file `RECOVERY.md` (create the switch file; act on the account in NinjaTrader; reconcile orders, executions,
   positions and cash; remove the file; restart the strategy), including what the strategy logs at each step.

Also run your harness on R88's new cases and on the v11 cases again, and test the recovery switch (appears during a pending
exit, during an open position with working bracket, during a pending entry); report the outcomes.

## Deliverables

- `FastPass50K.cs` (v12), compilable, v12 changes in the header comment.
- `CHANGES.md` (one row per R88 finding 3.1-3.6, 4.3-4.5 and the recovery switch), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
