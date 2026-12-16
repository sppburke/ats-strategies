You are implementing version 10 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v9; an untouched copy is `FastPass50K_v9_original.cs`, and the v9 notes are `v9_CHANGES.md`, `v9_SCENARIOS.md`,
`v9_ANALYZER.md`. v9 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0 warnings
(`v9_compile_receipt.txt`; `v9_compile_SHA256SUMS` is the hash of the exact source compiled, = v9). The sixth independent
review of v9 is `R86_sixth_review.md` (result: READY FOR DRILLS AFTER FIXES; it already allows a supervised one-micro
calibration rehearsal on v9). Earlier reviews: `R85_fifth_review.md`, `R84_fourth_review.md`, `R83_third_review.md` (drill
list). Other files: `FastPass50K_v3_installed.cs` (the version whose Analyzer back-test matches the Python twin on all 3,853
trades), `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py` and `funded_versions.json` (the funded preset
selection), `rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start other agents. Do not use the network. Write only
inside this folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v9 (R86 6.1: equivalent to v3). Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target
   arithmetic, `BacktestExecution`, or the trade CSV. Funded Analyzer changes only as R86 6.2-6.4 ask.
3. Keep every existing public property (name, type, default, order); new ones default to behaviour-neutral values.
4. Fail safe: bounded settling, then HOLD with one clear live-log line; orders against existing exposure only with established
   ownership; never act against unidentified exposure; monotonic clocks.

## What to implement: R86 section 8, items 1-7, and section 6

1. Preserve contradictory and disappearing FPX/account observations (R86 3.1): once an FPX was observed (callback or account
   snapshot), its disappearance or a contradictory later state is never treated as absence; HOLD until reconciled.
2. Proven order identity when resolving temporary and amended identifiers (R86 3.2): OCO membership alone never establishes
   identity; keep the identity veto when two unproven orders share an OCO.
3. The account-visible entry after a null return (R86 3.3) gets verified cancellation or an explicit actionable intervention
   alarm; conflicting terminal entry states (R86 4.4, e.g. Cancelled callback vs Rejected snapshot) never retire cleanly.
4. Trustworthy reconnect synchronization (R86 3.4): after a disconnection, liquidation authority and normal trading return only
   after fresh position, order and cash evidence newer than the reconnect (an unchanged cash refresh or stale positions are not
   enough); a pending entry that completes on the first reconnect audit keeps its exit intention.
5. Corrected commission evidence (R86 4.1): a corrected commission on an existing execution id is detected and blocks
   automatic PASSED and marker clearance until reconciled; keep the provider's final cash semantics conservative.
6. The final recovery-marker commit race (R86 4.3): a cash or connection event just before the final replacement cannot produce
   a stale clean commit.
7. R86 4.5 A: the realtime chain-mode refusal uses `Print` only and creates no live persistence artifacts (no `PreparePaths`,
   no `Note`, no log, lock or heartbeat); verify the session-close failure handling (R86 5.2) and keep R86 5.3 logging.
8. Funded Analyzer (R86 6.2, 6.3, 6.4): settlement cannot bypass the declared end-date guard; a final historical position update
   after the last completion observation still yields exactly one eligible final payout; the historical partial-fill
   qualification as R86 describes.
9. R86 6.6 (preset 10 vs the selection file): do NOT change the preset economics (the owner chose this version and the
   reference CSVs depend on it). Add a code comment at the preset stating its provenance: it is the setting with the most payouts
   kept per year among those near 10% dead (recorded A 10.76%, B 5.35%), not the strict "within 10% in both halves" winner,
   which equals the 5% preset; the owner decides on 15 Dec whether to change it.

Also run in your own temporary harness the eleven cases of R86 "Additional mandatory adversarial cases" and your v9 harness
again; report the outcomes.

## Deliverables

- `FastPass50K.cs` (v10), compilable, v10 changes listed in the header comment.
- `CHANGES.md`: one row per R86 finding (3.1-3.4, 4.1, 4.3, 4.4, 4.5 A/B, 5.1-5.3, 6.2-6.4, 6.6): what changed, where (v10
  line numbers), anything not done with the reason.
- `SCENARIOS.md`: R86's failure sequences and the eleven adversarial cases, what v10 does step by step.
- `ANALYZER.md`: every edit reachable with BacktestChain=true and why it cannot change a historical evaluation result; the
  funded Analyzer changes and their effect.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
