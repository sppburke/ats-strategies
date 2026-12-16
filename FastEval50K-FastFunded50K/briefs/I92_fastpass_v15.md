You are implementing version 15 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v14; an untouched copy is `FastPass50K_v14_original.cs`, the v14 notes are `v14_CHANGES.md`, `v14_SCENARIOS.md`,
`v14_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v14 harness is `v14_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v14 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v14_compile_receipt.txt`; `v14_compile_SHA256SUMS` = v14). The eleventh independent review of v14 is
`R91_eleventh_review.md`: v14 may be installed for the regressions and flat-account tests; its section 6 lists four narrow
corrections (each with a small C# 7.3 correction in section 3) needed before the first one-micro calibration trade. Earlier
reviews: `R90_tenth_review.md` ... `R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`,
`twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start
other agents. Do not use the network. Write only inside this folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v14. Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target arithmetic,
   `BacktestExecution`, or the trade CSV.
3. Keep every existing public property; no new properties.
4. Narrow round: make exactly R91 section 6 items 1-4, using the reviewer's corrections in section 3 (3.1-3.4) where they fit,
   with the smallest change; nothing else.

## What to implement

1. R91 3.1: preserve synchronous order observations while deferring watchdog actions.
2. R91 3.2: validate managed entry returns even when a synchronous callback has already established an order.
3. R91 3.3: retain pre-binding protective alias evidence when OCO information is incomplete.
4. R91 3.4: recheck entry and FPX authorization after potentially blocking account inspections.

Run the extended harness on R91's cases and on all v14 cases (including the 3,853-row evaluation comparison with baseline and
extreme settings); report the outcomes.

## Deliverables

- `FastPass50K.cs` (v15), compilable, v15 changes in the header comment.
- `CHANGES.md` (one row per item), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `v15_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
