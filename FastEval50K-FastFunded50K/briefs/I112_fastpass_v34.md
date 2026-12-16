You are implementing version 34 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v33; an untouched copy is `FastPass50K_v33_original.cs`, the v33 notes are `v33_CHANGES.md`, `v33_SCENARIOS.md`,
`v33_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v33 harness is `v33_harness.zip` (unpack it into a scratch
folder inside this folder and extend it). v33 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0
warnings (`v33_compile_receipt.txt`; `v33_compile_SHA256SUMS` = v33). The thirtieth independent review of v33 is
`R124_thirtieth_review.md`: all R122 corrections were applied correctly, the log texts are compatible, the evaluation regression and
the funded v10 reference are unchanged, and v33 is approved for the evaluation regressions and supervised flat-account tests
(it is installed for those on Wednesday 16 Dec). It withholds the first one-micro calibration until its sections 2.1-2.7 are
corrected, including the inspection and retained-reference support of 2.8 A-B, and ordinary one-micro observations until 2.8 C-D
are also corrected; it recommends one successor incorporating all live corrections with the unique identifier `FastPass50K v34`.
Earlier reviews: `R122_twenty-ninth_review.md` ... `R83_third_review.md`. The two live starts of 15 Dec are in `evidence_1215/`
with the evening tools' exact log grammar `evidence_1215/log_grammar.py`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`,
`README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `funded_chain_v10.csv`, `funded_payouts_v10.csv`,
`compare_funded.py`, `rehearsal_settings_fp_*_v18.py`, `src_ref/`.
Do not start other agents. Do not use the network. Write only inside this folder.

## How to work this round (as the last fifteen, which the reviewers confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R124 sections 2.1 to 2.8 (2.8 Corrections A, B, C and D), every part of each, as written,
   adapting only names or line positions where a snippet must fit the actual code. Also apply R124 section 3.3's HIGH funded guard
   exactly as written (the `countBefore` capture before the managed funded FPX call and the `IndexOf` check after assigning
   `fundedFpx`), so that the funded-only successor bot built from this file and this file stay alike; leave section 3.3's MEDIUM
   item unchanged. Do not add any other mechanism, logging path, field or refactoring. Do not touch the startup connection
   handling beyond what these sections say: a scheduled start stays ineligible for the startup exemption (R124 section 4). If a
   snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit and the exhaustion
   notice unchanged, and change no existing log message.
2. Any new log text a correction needs must keep the evening tools working: it must contain none of these words in any letter
   case or spacing: `startup`, `watchdog`, `MANUAL`, `Simulation drills`, `HOLD` (except where R124's snippet writes a HOLD through
   the existing Hold path), `FPX`, `order`, `pending`, `reconnect`, `execution`, `signed strategy`, and no second time stamp;
   and no new text may begin with `connection` (the evening grammar reads every line that begins with it as a connection report;
   the existing connection-update and clearance texts stay exactly as they are). Quote every new text exactly in CHANGES.md.
3. Keep the build-identifying message (DataLoaded Print and the Note just before the live startup line) and change only its
   candidate identifier from `FastPass50K v33` to `FastPass50K v34`, in both places, with nothing else changed in the message.
4. Add R124's adverse cases (each section's scenarios, and section 3.3's three funded cases) and its clean controls to the
   maintained harness; keep every v33 case.
5. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v33, and the funded Analyzer path with `Funded=true, FundedVersion=10`
   must still match `funded_chain_v10.csv` and `funded_payouts_v10.csv` (with the four documented historical data exceptions).

Run the extended harness on R124's cases, all v33 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings and the funded v10 comparison.

## Deliverables

- `FastPass50K.cs` (v34), compilable, v34 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation; an exact text audit of every
  string literal added or changed), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `v34_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
