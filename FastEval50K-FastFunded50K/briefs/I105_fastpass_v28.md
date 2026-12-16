You are implementing version 28 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v27; an untouched copy is `FastPass50K_v27_original.cs`, the v27 notes are `v27_CHANGES.md`, `v27_SCENARIOS.md`,
`v27_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v27 harness is `v27_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v27 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v27_compile_receipt.txt`; `v27_compile_SHA256SUMS` = v27). The twenty-fourth independent review of v27 is
`R104_twenty-fourth_review.md`: all six R103 corrections were applied correctly, the FPX limit works, and v27 may be installed for
the regressions and flat-account tests. Its section 9 lists the corrections before the first one-micro calibration trade
(sections 3.1-3.6) and one more before ordinary verified observations (section 3.7), each with a C# 7.3 correction in section 3
that the reviewer tested (combined qualification in 3.8), and it recommends putting all seven into one successor build. Its
section 7.3 also proposes a build-identifying runtime message. Earlier reviews: `R103_twenty-third_review.md` ...
`R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`,
`funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure_v18.py`, `rehearsal_settings_fp_2_press_ok_v18.py`,
`src_ref/`. Do not start other agents. Do not use the network. Write only inside this folder.

## How to work this round (as the last nine, which the reviewer confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R104 sections 3.1, 3.2, 3.3, 3.4, 3.5, 3.6 and 3.7 as written, every part of each, adapting
   only names or line positions where a snippet must fit the actual code. Do not add any other mechanism, logging path, field or
   refactoring. If a snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit and
   the exhaustion notice unchanged.
2. Add the build-identifying message of R104 section 7.3 as written, in `State.DataLoaded`, with the candidate identifier
   `FastPass50K v28` (the module version id and the effective Calculate value). Also write the same text once with the existing
   `Note()` at live startup, immediately before the existing `startup ...` line, so that it reaches the account log; change no
   other message.
3. Add R104's additional adverse cases and clean, recovery and release controls to the maintained harness.
4. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v27 (the DataLoaded message is the only addition there).

Run the extended harness on R104's cases, all v27 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v28), compilable, v28 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v28_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
