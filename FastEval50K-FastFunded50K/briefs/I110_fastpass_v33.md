You are implementing version 33 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v32; an untouched copy is `FastPass50K_v32_original.cs`, the v32 notes are `v32_CHANGES.md`, `v32_SCENARIOS.md`,
`v32_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v32 harness is `v32_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v32 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v32_compile_receipt.txt`; `v32_compile_SHA256SUMS` = v32). The twenty-ninth independent review of v32 is
`R122_twenty-ninth_review.md`: all five R111 corrections were applied correctly, the evaluation regression is unchanged, and v32
is approved for the evaluation regressions and supervised flat-account tests with an empty drill schedule. It withholds the first
one-micro calibration until its sections 2.4-2.7 (the startup connection exception: §2.7 is the cumulative C# 7.3 startup
correction the reviewer exercised, deliberately narrower than v32's item 5) and 3.1-3.7 are corrected, and ordinary one-micro
observations until 3.8 is also corrected. It asks for one successor build with the unique identifier `FastPass50K v33`. Earlier
reviews: `R111_twenty-eighth_review.md` ... `R83_third_review.md`. The two live starts of 15 Dec are in `evidence_1215/` with the
evening tools' exact log grammar `evidence_1215/log_grammar.py`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`,
`README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_*_v18.py`, `src_ref/`.
Do not start other agents. Do not use the network. Write only inside this folder.

## How to work this round (as the last fourteen, which the reviewers confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R122 section 2.7 (all its parts; it replaces v32's item 5 mechanism where it says so) and
   sections 3.1 to 3.8, every part of each, as written, adapting only names or line positions where a snippet must fit the actual
   code. Do not add any other mechanism, logging path, field or refactoring. If a snippet cannot be applied as written, apply the
   smallest equivalent and explain it. Keep the FPX limit and the exhaustion notice unchanged, and change no existing log message.
2. Any new log text a correction needs must keep the evening tools working: it must contain none of these words in any letter
   case or spacing: `startup`, `watchdog`, `MANUAL`, `Simulation drills`, `HOLD` (except where R122's snippet writes a HOLD through
   the existing Hold path), `FPX`, `order`, `pending`, `reconnect`, `execution`, `signed strategy`, and no second time stamp.
   Quote every new text exactly in CHANGES.md.
3. Keep the build-identifying message (DataLoaded Print and the Note just before the live startup line) and change only its
   candidate identifier from `FastPass50K v32` to `FastPass50K v33`, in both places, with nothing else changed in the message.
4. Add R122's adverse cases (each section's scenarios) and its clean controls to the maintained harness; keep every v32 case.
5. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v32, and the funded Analyzer path with `Funded=true, FundedVersion=10`
   must still match `funded_chain_v10.csv` (the funded-only successor bot will be built from this file next).

Run the extended harness on R122's cases, all v32 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings and the funded v10 comparison.

## Deliverables

- `FastPass50K.cs` (v33), compilable, v33 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v33_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
