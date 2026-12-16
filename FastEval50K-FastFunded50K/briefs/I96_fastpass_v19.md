You are implementing version 19 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v18; an untouched copy is `FastPass50K_v18_original.cs`, the v18 notes are `v18_CHANGES.md`, `v18_SCENARIOS.md`,
`v18_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v18 harness is `v18_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v18 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v18_compile_receipt.txt`; `v18_compile_SHA256SUMS` = v18). The fifteenth independent review of v18 is
`R95_fifteenth_review.md`: v18 may be installed for the regressions and flat-account tests; its section 8 lists four corrections
needed before the first one-micro calibration trade, each with a C# 7.3 correction in section 3 that the reviewer already tested
in memory. Earlier reviews: `R94_fourteenth_review.md` ... `R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`,
`NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`,
`src_ref/`. Do not start other agents. Do not use the network. Write only inside this folder.

## How to work this round (different from earlier rounds)

The last rounds kept introducing a new defect in the code added to fix the previous one (for example v18's retention log, which
R95 3.1 found can erase a competing closing fill). This round therefore applies the reviewer's own corrections and nothing
else:

1. Apply the C# 7.3 corrections of R95 sections 3.1, 3.2 (including "Related inherited quantity gap"), 3.3 and 3.4 as written,
   adapting only names or line positions where the reviewer's snippet must fit the actual code. Do not add any other mechanism,
   logging path, field or refactoring. If a snippet cannot be applied as written, apply the smallest equivalent and explain it.
2. Correct the four inherited protective-type fixtures in the harness as R95 section 8 says, keeping their assertions.
3. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must stay identical to v18.

Run the extended harness on R95's cases (especially the one-micro, one-fill, one-OCO cases), all v18 cases and the overnight
3 + 4 + 2 pattern; report the outcomes, including the 3,853-row evaluation comparison with baseline and extreme settings.

## Deliverables

- `FastPass50K.cs` (v19), compilable, v19 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation), `SCENARIOS.md`, `ANALYZER.md`,
  `RECOVERY.md` (only if behaviour changed), `v19_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
