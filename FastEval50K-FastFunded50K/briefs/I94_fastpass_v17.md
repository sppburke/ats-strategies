You are implementing version 17 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v16; an untouched copy is `FastPass50K_v16_original.cs`, the v16 notes are `v16_CHANGES.md`, `v16_SCENARIOS.md`,
`v16_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v16 harness is `v16_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v16 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v16_compile_receipt.txt`; `v16_compile_SHA256SUMS` = v16). The thirteenth independent review of v16 is
`R93_thirteenth_review.md`: v16 may be installed for the regressions and flat-account tests; its section 7 lists seven narrow
live order-handling corrections (with C# 7.3 corrections in section 3) needed before the first one-micro calibration trade.
Earlier reviews: `R92_twelfth_review.md` ... `R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`,
`README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`,
`src_ref/`. Do not start other agents. Do not use the network. Write only inside this folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v16. Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target arithmetic,
   `BacktestExecution`, or the trade CSV.
3. Keep every existing public property; no new properties.
4. Narrow round: exactly R93 section 7 items 1-7, using the reviewer's corrections in section 3 (3.1-3.7) where they fit, with
   the smallest change; nothing else. Before finishing, re-read every place your changes touch for the same class of defect
   the last rounds kept finding (evidence released or overwritten before a matching terminal refresh; authorization or cash
   read before a blocking query and used after it) and close any instance you find in the code you changed.

## What to implement

1. R93 3.1: preserve contradictory protective prices and order types during observation deduplication.
2. R93 3.2: apply the unchanged first-ID exception consistently during account observation and managed binding.
3. R93 3.3: preserve transient closing fills across unsuccessful FPX inspections and retries.
4. R93 3.4: revalidate drill authorization and cash across the added final queries.
5. R93 3.5: freeze managed cancellation evidence before logging and immediately after the first return binding.
6. R93 3.6: validate the terminal callback handle independently of the returned order.
7. R93 3.7: restore the deferred missing-handle alarm for disappearing account rows.

Run the extended harness on R93's cases, all v16 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v17), compilable, v17 changes in the header comment.
- `CHANGES.md` (one row per item), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `v17_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
