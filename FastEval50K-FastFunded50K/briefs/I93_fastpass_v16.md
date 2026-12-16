You are implementing version 16 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v15; an untouched copy is `FastPass50K_v15_original.cs`, the v15 notes are `v15_CHANGES.md`, `v15_SCENARIOS.md`,
`v15_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v15 harness is `v15_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v15 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v15_compile_receipt.txt`; `v15_compile_SHA256SUMS` = v15). The twelfth independent review of v15 is
`R92_twelfth_review.md`: v15 may be installed for the regressions and flat-account tests; its section 8 lists narrow live
order-handling corrections (items 1-6, with C# 7.3 corrections in sections 3 and 4) needed before the first one-micro calibration
trade. Earlier reviews: `R91_eleventh_review.md` ... `R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`,
`NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`,
`src_ref/`. Do not start other agents. Do not use the network. Write only inside this folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v15. Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target arithmetic,
   `BacktestExecution`, or the trade CSV.
3. Keep every existing public property; no new properties.
4. Narrow round: exactly R92 section 8 items 1-6, using the reviewer's corrections (sections 3.1-3.4, 4.1, 4.2) where they fit,
   with the smallest change; nothing else.

## What to implement

1. R92 3.1: FPX authorization cannot survive stale order or market evidence during the final inspections (no competing exit
   after an account-side protective fill, either direction).
2. R92 3.2: distinguish the initial assignment of a protective order id from a genuinely conflicting alias (a valid protective
   order must not prevent a timed exit).
3. R92 3.3: defer the missing-entry-handle alarm until the managed submission returns.
4. R92 3.4: close the second drill authorization interval.
5. R92 4.1: preserve synchronous duplicate-callback observations and managed cancellation vetoes.
6. R92 4.2: reject silently changed terminal entry identities and contradictory returned order types.

Run the extended harness on R92's cases, on all v15 cases, and on the overnight pattern from R92 section 6 (one nine-micro
market entry filled 3 + 4 + 2 with three OCO pairs, both directions); report the outcomes, including the 3,853-row evaluation
comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v16), compilable, v16 changes in the header comment.
- `CHANGES.md` (one row per item), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `v16_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
