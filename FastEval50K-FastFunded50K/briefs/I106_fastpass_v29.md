You are implementing version 29 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v28; an untouched copy is `FastPass50K_v28_original.cs`, the v28 notes are `v28_CHANGES.md`, `v28_SCENARIOS.md`,
`v28_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v28 harness is `v28_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v28 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v28_compile_receipt.txt`; `v28_compile_SHA256SUMS` = v28). The twenty-fifth independent review of v28 is
`R105_twenty-fifth_review.md`: all seven R104 corrections and the build message were applied correctly, and v28 may be installed for
the regressions and flat-account tests. Its section 9 lists the corrections before the first one-micro calibration trade
(sections 3.1-3.7) and one more before ordinary verified observations (section 3.8), each with a C# 7.3 correction in section 3
that the reviewer tested (combined qualification in 3.9), and it recommends putting all eight into one successor build. Its
section 7.3 confirms the build-identifying message. Earlier reviews: `R104_twenty-fourth_review.md` ...
`R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`,
`funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure_v18.py`, `rehearsal_settings_fp_2_press_ok_v18.py`,
`src_ref/`. Do not start other agents. Do not use the network. Write only inside this folder.

## How to work this round (as the last ten, which the reviewer confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R105 sections 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.7 and 3.8 as written, every part of each, adapting
   only names or line positions where a snippet must fit the actual code. Do not add any other mechanism, logging path, field or
   refactoring. If a snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit and
   the exhaustion notice unchanged.
2. Keep the build-identifying message (DataLoaded Print and the Note just before the live startup line) and change only its candidate identifier
   from `FastPass50K v28` to `FastPass50K v29`, in both places, with nothing else changed in the message. The rest of this item from
   v28 stays as it is: the same text once with `Note()` immediately before the existing `startup ...` line; change no
   other message.
3. Add R105's additional adverse cases and clean, recovery and release controls to the maintained harness.
4. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v28.

Run the extended harness on R105's cases, all v28 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v29), compilable, v29 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v29_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
