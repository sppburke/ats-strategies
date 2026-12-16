You are implementing version 30 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v29; an untouched copy is `FastPass50K_v29_original.cs`, the v29 notes are `v29_CHANGES.md`, `v29_SCENARIOS.md`,
`v29_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v29 harness is `v29_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v29 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v29_compile_receipt.txt`; `v29_compile_SHA256SUMS` = v29). The twenty-sixth independent review of v29 is
`R106_twenty-sixth_review.md`: all eight R105 corrections and the build identifier were applied correctly, the evaluation
regression is unchanged, and v29 may be installed for the regressions and flat-account tests. Its section 4 lists the corrections
before the first one-micro calibration trade (sections 2.1-2.6 and 2.8) and one more before ordinary supervised observations
(section 2.7), each with a C# 7.3 correction in section 2 that the reviewer tested together (cumulative patches; qualification in
"Qualification of these corrections"), and it recommends putting all eight into one successor build with a unique identifier
`FastPass50K v30`. Earlier reviews: `R105_twenty-fifth_review.md` ... `R83_third_review.md`. Other files:
`FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`,
`rehearsal_settings_fp_1_configure_v18.py`, `rehearsal_settings_fp_2_press_ok_v18.py`, `src_ref/`. Do not start other agents.
Do not use the network. Write only inside this folder. Time matters: the installation candidate is chosen this afternoon.

## How to work this round (as the last eleven, which the reviewer confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R106 sections 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7 and 2.8 as written, every part of each, adapting
   only names or line positions where a snippet must fit the actual code. Do not add any other mechanism, logging path, field or
   refactoring. If a snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit and
   the exhaustion notice unchanged.
2. Keep the build-identifying message (DataLoaded Print and the Note just before the live startup line) and change only its
   candidate identifier from `FastPass50K v29` to `FastPass50K v30`, in both places, with nothing else changed in the message.
3. Add R106's additional adverse cases (including the zero-fill cancellation variants with a delayed actual entry execution) and
   clean, recovery and release controls to the maintained harness.
4. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v29.

Run the extended harness on R106's cases, all v29 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v30), compilable, v30 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v30_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
