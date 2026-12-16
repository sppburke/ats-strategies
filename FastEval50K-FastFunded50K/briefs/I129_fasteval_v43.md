You are implementing version 43 of the NinjaTrader 8 strategy `FastEval50K.cs` in your current folder. Edit that file in place.
It is v42; an untouched copy is `FastEval50K_v42_original.cs`, the v42 notes are `v42_CHANGES.md`, `v42_SCENARIOS.md`,
`v42_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v42 harness is `v42_harness.zip` (unpack it into a scratch folder
inside this folder and extend it). v42 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0 warnings
(`v42_compile_receipt.txt`, `v42_compile_SHA256SUMS`). Do not start other agents. Do not use the network. Write only inside this folder.

Context: every "payout", "account", "floor" and "reserve" in the funded sections is a variable or a row of the strategy's own
historical simulation on recorded market data; no real account, money or third-party system is involved. The live paths run only on
NinjaTrader's simulated DEMO account until the owner decides otherwise.

## What to apply (one batched round; the owner, 16 Dec: both bots "ready as soon as possible", "Make sure to avoid review churn")

1. `R143_thirty-ninth_review.md` section 3: the corrections 3.1 to 3.7, every part of each, exactly as written (the reviewer tested
   them together: section 3.8). Adapt only names or line positions where a snippet must fit; if a snippet cannot be applied as
   written, apply the smallest equivalent and explain it. Keep section 2's ruling: the corrected fixtures stay, the original failing
   receipts stay archived, and no production check is weakened to restore a superseded expectation.
2. The go-live code items of `GOLIVE_1216.md` section 2 (an analysis of what blocks the first real session), exactly these three:
   a. item 1 (C2): `CashOnlyEntryPerMicro` / `CashOnly` for ordinary trades, so that a cash-only fee posting model established by the
      calibration can be reconciled for ordinary trades too (R143 section 5 notes the current ordinary fee validation cannot);
      the default `-1` keeps today's behaviour;
   b. item 2 (C3): refuse to trade on an account whose name is a plain number (`^[0-9]+$`) with a HOLD; the owner decided (16 Dec,
      verbatim) "Numeric refusal only (Recommended)": no new property (no AllowedAccount);
   c. item 3 (C5): the 60-second wait for unavailable cash in `ReconcileCore` must be reachable (order of the two checks), as the item
      states.
   Not item 4 (the startup deferral: decided after tonight's diagnostics) and not item 5 (the funded fork follows from your v43).
3. Nothing else: no other mechanism, logging path, property or refactoring.

## Rules

- C# 7.3; keep the namespace `NinjaTrader.NinjaScript.Strategies.FastEval`, the class, `Name`, the state folder and all names.
- New log text: none of these words in any letter case or spacing: `startup`, `watchdog`, `MANUAL`, `Simulation drills`, `HOLD`
  (except through the existing Hold path), `FPX`, `order`, `pending`, `reconnect`, `execution`, `signed strategy`; no second time
  stamp; no text beginning with `connection`; change no existing log message; quote every new text exactly in CHANGES.md.
- The build-identifying message reads `FastEval50K v43, module <id>, Calculate=OnBarClose` in both places.
- The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) produces identical trades to v42 (the
  3,853-row comparison with baseline and extreme settings); the funded path with `Funded=true, FundedVersion=10` still matches
  `funded_chain_v10.csv` and `funded_payouts_v10.csv` (four documented exceptions).
- Every v42 harness case (with R143's accepted corrected fixtures) passes; the drill path is unchanged (the reconstructed 195-case
  calibration identical); run R143 section 3.8's suites; add each 3.1-3.7 adverse case with clean controls, and cases for 2a-2c
  (cash-only ordinary reconciliation with the default unchanged; a plain-numeric account refused; an unavailable-cash wait that
  resolves within 60 seconds and one that does not).

## Deliverables

- `FastEval50K.cs` (v43), compilable, v43 changes in the header comment.
- `CHANGES.md` (one row per item: what changed, where, which source section, an exact text audit of every string literal added or
  changed), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `v43_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and exactly which items are missing).
