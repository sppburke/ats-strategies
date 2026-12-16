You are implementing version 20 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v19; an untouched copy is `FastPass50K_v19_original.cs`, the v19 notes are `v19_CHANGES.md`, `v19_SCENARIOS.md`,
`v19_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v19 harness is `v19_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v19 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v19_compile_receipt.txt`; `v19_compile_SHA256SUMS` = v19). The sixteenth independent review of v19 is
`R96_sixteenth_review.md`: every R95 correction was applied correctly; v19 may be installed for the regressions and flat-account
tests; its section 8 lists corrections needed before the first one-micro calibration trade, each with a C# 7.3 correction in
section 2 (2.1-2.4) that the reviewer tested in memory, plus section 2.6 on qualifying them together. Earlier reviews:
`R95_fifteenth_review.md` ... `R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`,
`twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start
other agents. Do not use the network. Write only inside this folder.

## How to work this round (as the last one, which R96 confirmed was applied correctly)

1. Apply the C# 7.3 corrections of R96 sections 2.1, 2.2, 2.3 (A and B) and 2.4 as written, adapting only names or line
   positions where a snippet must fit the actual code, and follow section 2.6 for qualifying them together. If R96 offers a
   correction for 2.5, apply it too. Do not add any other mechanism, logging path, field or refactoring. If a snippet cannot be
   applied as written, apply the smallest equivalent and explain it.
2. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must stay identical to v19.

Run the extended harness on R96's cases (especially one entry execution, one micro, one protective pair, no contention), all v19
cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the 3,853-row evaluation comparison with baseline and
extreme settings.

## Deliverables

- `FastPass50K.cs` (v20), compilable, v20 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v20_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
