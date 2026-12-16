You are implementing version 22 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v21; an untouched copy is `FastPass50K_v21_original.cs`, the v21 notes are `v21_CHANGES.md`, `v21_SCENARIOS.md`,
`v21_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v21 harness is `v21_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v21 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v21_compile_receipt.txt`; `v21_compile_SHA256SUMS` = v21). The eighteenth independent review of v21 is
`R98_eighteenth_review.md`: all six R97 corrections were applied correctly and the FPX limit works; v21 may be installed for the
regressions and flat-account tests; its section 9 lists five corrections before the first one-micro calibration trade, each with
a C# 7.3 correction in section 3 (3.1-3.5, both parts of 3.5) that the reviewer tested in memory, and recommends the explicit
second-refusal exhaustion notice of section 3.6. Earlier reviews: `R97_seventeenth_review.md` ... `R83_third_review.md`. Other
files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`,
`rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start other agents. Do not use the network. Write only inside this
folder.

## How to work this round (as the last three, which the reviewer confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R98 sections 3.1, 3.2, 3.3, 3.4, 3.5 (A and B) and 3.6 as written, adapting only names or line
   positions where a snippet must fit the actual code. Do not add any other mechanism, logging path, field or refactoring. If a
   snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit unchanged.
2. Add R98's additional adverse cases and clean release controls to the maintained harness.
3. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must stay identical to v21.

Run the extended harness on R98's cases, all v21 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v22), compilable, v22 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v22_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
