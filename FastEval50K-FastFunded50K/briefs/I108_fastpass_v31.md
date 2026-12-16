You are implementing version 31 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v30; an untouched copy is `FastPass50K_v30_original.cs`, the v30 notes are `v30_CHANGES.md`, `v30_SCENARIOS.md`,
`v30_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v30 harness is `v30_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v30 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v30_compile_receipt.txt`; `v30_compile_SHA256SUMS` = v30). The twenty-seventh independent review of v30 is
`R108_twenty-seventh_review.md`: all eight R106 corrections and the build identifier were applied correctly, the evaluation
regression is unchanged, and v30 may be installed for the regressions and flat-account tests. Its section 4 lists the corrections
before the first one-micro calibration trade (sections 2.1-2.5), each with a C# 7.3 correction in section 2 that the reviewer tested
together (cumulative patches), and it recommends putting all five into one successor build with a unique identifier
`FastPass50K v31`. Earlier reviews: `R106_twenty-sixth_review.md` ... `R83_third_review.md`. Other files:
`FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`,
`rehearsal_settings_fp_1_configure_v18.py`, `rehearsal_settings_fp_2_press_ok_v18.py`, `src_ref/`. Do not start other agents.
Do not use the network. Write only inside this folder. Time matters: the installation candidate is chosen this afternoon.

## How to work this round (as the last twelve, which the reviewer confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R108 sections 2.1, 2.2, 2.3, 2.4 and 2.5 as written, every part of each, adapting only names or
   line positions where a snippet must fit the actual code. Do not add any other mechanism, logging path, field or refactoring. If
   a snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit and the exhaustion
   notice unchanged, and change no existing log message (the evening tools parse them).
2. Keep the build-identifying message (DataLoaded Print and the Note just before the live startup line) and change only its
   candidate identifier from `FastPass50K v30` to `FastPass50K v31`, in both places, with nothing else changed in the message.
3. Add R108's additional adverse cases (including the zero-fill cancellation cases with a delayed actual entry execution) and
   clean, recovery and release controls to the maintained harness.
4. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v30.

Run the extended harness on R108's cases, all v30 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v31), compilable, v31 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v31_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
