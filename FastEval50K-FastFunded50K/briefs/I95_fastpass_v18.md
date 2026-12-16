You are implementing version 18 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v17; an untouched copy is `FastPass50K_v17_original.cs`, the v17 notes are `v17_CHANGES.md`, `v17_SCENARIOS.md`,
`v17_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v17 harness is `v17_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v17 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v17_compile_receipt.txt`; `v17_compile_SHA256SUMS` = v17). The fourteenth independent review of v17 is
`R94_fourteenth_review.md`: v17 may be installed for the regressions and flat-account tests; its section 8 lists five narrow
live corrections (C# 7.3 corrections in section 3) needed before the first one-micro calibration trade, and its section 4.4 a
cash-only fee adaptation needed before ordinary observations, because the DEMO connection posts fees to cash while every
execution reports zero commission. Earlier reviews: `R93_thirteenth_review.md` ... `R83_third_review.md`. Other files:
`FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`,
`rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start other agents. Do not use the network. Write only inside this
folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v17. Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target arithmetic,
   `BacktestExecution`, or the trade CSV.
3. Keep every existing public property; the only new property allowed is R94's `CashOnlyEntryPerMicro` (default -1), added after
   the existing ones.
4. Narrow round: exactly the items below, using the reviewer's corrections where they fit, with the smallest change. Before
   finishing, re-read every place your changes touch for the classes of defect the last rounds kept finding (evidence released,
   overwritten or lost before a matching terminal refresh; authorization or cash read before a blocking query and used after
   it; a handle or term that can change between observation and use) and close any instance in the code you changed.

## What to implement

1. R94 3.1 (BLOCKER): the released first-ID path cannot dispatch FPX despite contrary protective evidence; preserve contradictory
   protective callback arguments, mutable closing fills and post-binding term changes.
2. R94 3.2: construct terminal refresh evidence from the callback's actual terms and require proven protective identity.
3. R94 3.3 (BLOCKER): inspect previously settled closing handles despite account collection contention; no transient fill lost.
4. R94 3.4: close the final drill authorization and prior-commission inspection intervals.
5. R94 3.5: freeze both managed entry handles before return logging and independently validate the terminal callback handle.
6. R94 4.4: the cash-only fee adaptation exactly as the reviewer specifies (property, validation, `CashOnly`, `FeesAgree()` at
   both comparison sites, the entry-posting ambiguity guard), keeping every listed check.

Run the extended harness on R94's cases, all v17 cases, the overnight 3 + 4 + 2 pattern and R94 section 4.5's cash cases; report
the outcomes, including the 3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v18), compilable, v18 changes in the header comment.
- `CHANGES.md` (one row per item), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `v18_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
