You are implementing version 21 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v20; an untouched copy is `FastPass50K_v20_original.cs`, the v20 notes are `v20_CHANGES.md`, `v20_SCENARIOS.md`,
`v20_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v20 harness is `v20_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v20 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v20_compile_receipt.txt`; `v20_compile_SHA256SUMS` = v20). The seventeenth independent review of v20 is
`R97_seventeenth_review.md`: every R96 correction was applied correctly; v20 may be installed for the regressions and
flat-account tests; its section 8 lists five corrections before the first one-micro calibration trade and a sixth before
ordinary observations, each with a C# 7.3 correction in section 2 (2.1-2.6) that the reviewer tested in memory. Earlier reviews:
`R96_sixteenth_review.md` ... `R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`,
`twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start
other agents. Do not use the network. Write only inside this folder.

## How to work this round (as the last two, which the reviewer confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R97 sections 2.1 to 2.6 as written, adapting only names or line positions where a snippet
   must fit the actual code. Also add R97 section 3.1's missing safeguard in its simplest form if the reviewer's text gives one:
   an independent numerical limit so that one entry reservation can never be followed by more than one outstanding FPX request
   at a time and never by more FPX requests than the reviewer allows. Do not add any other mechanism, logging path, field or
   refactoring. If a snippet cannot be applied as written, apply the smallest equivalent and explain it.
2. Add R97's new adverse sequences and clean release controls to the maintained harness.
3. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must stay identical to v20.

Run the extended harness on R97's cases (including the repeated-FPX experiment of section 3.1, which must now produce at most
one executable exit request per entry reservation), all v20 cases and the overnight 3 + 4 + 2 pattern; report the outcomes,
including the 3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v21), compilable, v21 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v21_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
