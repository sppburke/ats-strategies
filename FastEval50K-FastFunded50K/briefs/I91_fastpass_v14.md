You are implementing version 14 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v13; an untouched copy is `FastPass50K_v13_original.cs`, the v13 notes are `v13_CHANGES.md`, `v13_SCENARIOS.md`,
`v13_ANALYZER.md`, the working copy of the operator procedure is `RECOVERY.md`, and the v13 harness is `v13_harness.zip` (unpack
it into a scratch folder inside this folder and extend it). v13 compiled against the installed NinjaTrader 8.1.9.1 assemblies
with 0 errors and 0 warnings (`v13_compile_receipt.txt`; `v13_compile_SHA256SUMS` = v13). The tenth independent review of v13
is `R90_tenth_review.md`: v13 may be installed for the Analyzer regressions and flat-account tests; its section 6.2 lists the
source corrections needed before the first one-micro calibration trade. Earlier reviews: `R89_ninth_review.md` ...
`R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`,
`funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start other agents. Do not
use the network. Write only inside this folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v13. Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target arithmetic,
   `BacktestExecution`, or the trade CSV.
3. Keep every existing public property (name, type, default, order); no new properties unless unavoidable.
4. This round is deliberately narrow: make exactly the corrections below with the smallest change that closes each, reuse the
   reviewer's proposed patches where they fit, and do not add new mechanisms or restructure working code.

## What to implement: R90 section 6.2

1. R90 3.1: prevent self-contention with the manual gate during entry callbacks, including exceptional submission returns (the
   strategy must never block its own necessary cancellation or liquidation while it is not in manual hold).
2. R90 3.2: freeze and verify duplicate execution identity, including the order-object identity and attribution.
3. R90 4.1 and 4.2: preserve ambiguous null-return FPX and protective alias observations until a matching terminal refresh.
4. R90 4.3: strengthen the remaining entry, cancellation and FPX final checks.
5. R90 4.4: freeze the authorized drill duration (the value read when drills are authorized is the one used).
6. R90 4.5 (small): the impossible-floor prevalidation before any first-start artifact.
Funded-only findings (R90 3.3, 5.3, 5.4) only if the change is small and local; otherwise list them as not done.

Run the extended harness on R90's cases and on all v13 cases; report the outcomes, including the 3,853-row evaluation
comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v14), compilable, v14 changes in the header comment; `RECOVERY.md` updated only if behaviour changed.
- `CHANGES.md` (one row per item above), `SCENARIOS.md`, `ANALYZER.md`, and the harness as `v14_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
