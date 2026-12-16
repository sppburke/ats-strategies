You are implementing version 25 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v24; an untouched copy is `FastPass50K_v24_original.cs`, the v24 notes are `v24_CHANGES.md`, `v24_SCENARIOS.md`,
`v24_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v24 harness is `v24_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v24 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v24_compile_receipt.txt`; `v24_compile_SHA256SUMS` = v24). The twenty-first independent review of v24 is
`R101_twenty-first_review.md`: all six R100 corrections were applied correctly, the FPX limit works, the independent manual order test was accepted, and v24
may be installed for the regressions and flat-account tests. Its section 11 lists four corrections before the first one-micro
calibration trade (sections 3.1-3.4) and one more before ordinary verified observations (section 3.5), each with a C# 7.3
correction in section 3 that the reviewer tested (combined qualification in 3.6), and it recommends putting all five into the same next build. Earlier reviews:
`R100_twentieth_review.md` ... `R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`,
`twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure_v18.py`,
`rehearsal_settings_fp_2_press_ok_v18.py`, `src_ref/`. Do not start other agents. Do not use the network. Write only inside this
folder.

## How to work this round (as the last six, which the reviewer confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R101 sections 3.1, 3.2, 3.3, 3.4 and 3.5 as written (including the fixture corrections of 3.5 and 3.6), every part of
   each, adapting only names or line positions where a snippet must fit the actual code. Do not add any other mechanism, logging
   path, field or refactoring. If a snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the
   FPX limit and the exhaustion notice unchanged.
2. Add R101's additional adverse cases and clean, recovery and release controls to the maintained harness.
3. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must stay identical to v24.

Run the extended harness on R101's cases, all v24 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v25), compilable, v25 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v25_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
