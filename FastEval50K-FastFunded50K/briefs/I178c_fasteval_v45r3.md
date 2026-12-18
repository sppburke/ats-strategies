Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and its offline test harness; every account here is
the owner's simulated DEMO account; every "payout", "account", "floor" and "reserve" is a variable of the strategy's own model; no real
account or money is involved.

You are finishing FastEval50K v45 in your current folder (`bot/impl_v45c`). `FastEval50K.cs` here = v45 round 2 as reviewed (sha256
9ced66e4d72468a2720c21391d43ec8c8a0e4e0980052a201ef106f8e63ae53c; untouched copy `FastEval50K_v45r2_reviewed.cs`; round 1
`FastEval50K_v45r1_reviewed.cs`; v44 `FastEval50K_v44_original.cs`); harness `v45_harness.zip` (with `Round2.cs`); notes
`CHANGES_v45r2.md`, `SCENARIOS_v45r2.md`; the round-2 scoped review `R162_v45r2_review.md` (RESULT: V45 NOT READY); the round-1 review
`R161_v45_review.md`; the real 17 Dec evidence `evidence_1217/` (masked). Work alone: do not start other agents. Do not use the network.
Build label stays `FastEval50K v45, module <id>, Calculate=OnBarClose`.

## Apply exactly (owner's rule: required fixes are applied with failing tests, no re-review)

- R162 §8 required fixes 1-5, exactly as written there: (1) one-way bracket migration: permanently disqualify a temporary observation
  that reappears after its provider ID was observed on the same order (test dispatch and retirement); (2) count only completely agreeing
  watchdog passes (a contradictory nested observation invalidates the whole current timer sample); (3) reset the ordinary confirmation
  count on an unsuccessful audit while preserving the provisional reduction and the existing HOLD; (4) while recovery is provisional, a
  missing required terminal entry row keeps the existing unresolved-evidence timeout escalation (never release the veto because the row
  is absent); (5) check the fee authorization before accepting a second debit (reject a continuation with changed verified fee or
  entry-debit settings even before `SplitEntry`; keep the original material-change hint on that observation).
- Owner decision 35 (17 Dec ~23:45, verbatim label "Treat as close evidence (Recommended)", R162 §1.1): during the decision-33 provisional
  recovery window ONLY, a profit-target quote that satisfies the existing `pendingClose` test, combined with the observed position
  reduction, counts as independent closing evidence: promote the provisional reduction to `minimumClosed` (the veto stays exactly as in
  v44), including when the discrepancy triggers the abbreviated protection check; target behaviour outside that window is unchanged.
- R162 §8 item 6: a failing control for each item above in `Round2.cs` (or a new `Round3.cs`), including R162's delayed-target scenario
  (long and short): zero FPX submissions before the target callback, no FPX pending after the target execution.
Leave R162 §9 and R161 §6 backlog items alone. Nothing else changes: calibration/DrillOnly path, record format 9, funded chain,
strategy properties, every HOLD call and every log text (add none). Evaluation regressions identical (3,853 trades, all five
configurations); funded v10 files identical; C# 7.3 with warnings as errors. Never reuse a variable name an enclosing scope already uses.
Each new control must FAIL on `FastEval50K_v45r2_reviewed.cs` and pass on yours; every earlier case (v44, round 1, round 2, R161/R162
cases) still passes. If /tmp is read-only, build in memory as R161/R162 did and say so.

Deliverables here: `FastEval50K.cs` (v45 final, header listing rounds 1-3), `CHANGES.md` (round-3 delta with line numbers + cumulative
v44 -> v45 log-text audit), `SCENARIOS.md`, `v45_harness.zip` (updated, manifest verified), and the "Calibration evidence for v45" section
restated. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
