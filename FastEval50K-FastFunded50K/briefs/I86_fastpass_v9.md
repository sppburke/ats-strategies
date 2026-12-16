You are implementing version 9 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v8, which you (or another implementer) wrote from the fourth review; an untouched copy is `FastPass50K_v8_original.cs`, and
the v8 notes are `v8_CHANGES.md`, `v8_SCENARIOS.md`, `v8_ANALYZER.md`. The fifth independent review of v8 is
`R85_fifth_review.md` (result: READY FOR DRILLS AFTER FIXES). v8 compiled against the installed NinjaTrader 8.1.9.1 assemblies
with 0 errors and 0 warnings: `v8_compile_receipt.txt` (its SHA256 line is the installed DLL, unchanged) together with
`v8_compile_SHA256SUMS` (the hash of the exact source compiled, which is v8). Other files: `R84_fourth_review.md`,
`R83_third_review.md` (drill list, section 6), `FastPass50K_v3_installed.cs` (the version whose Analyzer back-test matches the
Python twin on all 3,853 trades), `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `rehearsal_settings_fp_1_configure.py`,
`src_ref/`. Do not start other agents. Do not use the network. Write only inside this folder.

## Hard constraints (unchanged from v8)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`. Use only members you are sure
   exist; I compile it against the installed assemblies, and a guessed member name in a safety gate is worse than none.
2. The Analyzer path (`BacktestChain=true`, `State.Historical`) must stay behaviourally identical to v8 for evaluation runs
   (R85 6.1 found it equivalent to v3). Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and
   target arithmetic, `BacktestExecution`, or the trade CSV. Funded Analyzer changes only as R85 6.2 asks.
3. Keep every existing public property (name, type, default, order). New properties default to behaviour-neutral values.
4. Fail safe: after a bounded settling period, HOLD with one clear live-log line; send orders against existing exposure only
   when ownership is established; never act against unidentified exposure; monotonic clocks.

## What to implement: R85 section 8, items 1-9, and section 6

1. Drill eligibility (R85 5.1), failing closed. A simulated status alone cannot separate the demo from a prop-firm evaluation
   account (those are simulated accounts too), so bind drills to identity: a new property `DrillAccount` (string, default
   empty) must equal `Account.Name` exactly (ordinal); `Account.Name` must also match `^DEMO[0-9]+$`; and the account's
   connection must be the one named "Simulation" (use `Account.Connection` and its options' name only if you are sure of the
   member names in NT 8.1; otherwise leave that part out and say so in CHANGES.md). Check this when drills are configured, in
   `TryDrill()`, in the live entry checks, and again immediately before the managed entry call for a drill (`type == 4`):
   failure there is a HOLD. Add `DrillOnly` (bool, default false): when true in live mode, ordinary signals do not enter
   (drills only). Drills stay impossible in the Analyzer.
2. No time-based artificial settlement of an unacknowledged FPX (R85 2.2): an ignored or null FPX is never replaced until it is
   positively established that no such order exists or it is terminal with its executions reconciled; otherwise HOLD.
3. Ambiguous OCO sibling cancellation (R85 3.2): a cancelled stop or target sibling never authorizes another liquidation until
   the other sibling's outcome (fill and executions, or cancel) and the position are reconciled.
4. Protection supervision continues during a pending FPX (R85 2.4) with an independent alarm, and residual per-fill protection
   is reconciled after partial FPX settlement (R85 3.4); closing-order identity cannot be stranded (R85 3.3).
5. Emergency exits do not depend on another successful state-file write (R85 2.5): the recovery marker written before the entry
   is enough; a failed write raises HOLD but must not block a supervised exit of owned exposure.
6. Refusal clocks reset between trades (R85 2.3); a Strategy 6 reversal that arrives before its entry execution is kept and
   handled, not consumed (R85 2.6 A); a recovered connection does not permanently disable authored exits (R85 2.6 B).
7. Commission-aware final cash confirmation (R85 4.1 A-C): an intermediate posting (gross before commission, or the entry
   commission alone) must not confirm the trade or set PASSED/FAILED; a genuine zero-net round trip gets an explicit outcome;
   and the recovery marker is not cleared during unresolved recovery (R85 4.3).
8. Missing state never silently becomes a fresh account when a lock, log or heartbeat shows the account was used (R85 4.4);
   legacy and rollback handling per R85 4.5 (an older reader must not resume ordinary trading on an outstanding v9 record);
   disconnection and platform-recovery handling as R85 asks.
9. Session-close handoff without assuming one platform configuration (R85 5.2), pending-entry cut-offs, the cross-date
   confirmation defect (R85 5.3), later safety failures recorded behind the first HOLD (R85 5.4), and the remaining evidence in
   the live log.
10. R85 6.1: validate `FundedVersion` only when `Funded` is true, and compare the saved preset only on funded accounts. R85 6.2:
    funded final-session completion and the rollover defect as R85 describes (no final payout on incomplete final-session data;
    a funded rollover with unsettled exposure is an explicit failed run, not a silent daily reset).

Also run in your own temporary harness the cases of R85 "Additional mandatory adversarial cases" (all thirteen) and the v8
harness cases again; report the outcomes.

## Deliverables

- `FastPass50K.cs` (v9), compilable, with the v9 changes listed in the header comment.
- `CHANGES.md`: one row per R85 finding (2.2-2.6, 3.2-3.4, 4.1, 4.3-4.5, 5.1-5.4, 6.1, 6.2) and per new property: what
  changed, where (v9 line numbers), anything not done with the reason.
- `SCENARIOS.md`: the R85 failure sequences and the thirteen adversarial cases, what v9 does step by step.
- `ANALYZER.md`: every edit reachable with BacktestChain=true, and why it cannot change a historical evaluation result; the
  funded Analyzer changes and their effect.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
