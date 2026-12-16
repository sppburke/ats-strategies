You are implementing the next version of the NinjaTrader 8 strategy FastPass50K in your current folder, and renaming it. The
input is `FastPass50K.cs` (v34); an untouched copy is `FastPass50K_v34_original.cs`, the v34 notes are `v34_CHANGES.md`,
`v34_SCENARIOS.md`, `v34_ANALYZER.md`, the operator procedure is `RECOVERY.md`, and the v34 harness is `v34_harness.zip` (unpack it
into a scratch folder inside this folder and extend it). v34 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0
errors and 0 warnings (`v34_compile_receipt.txt`; `v34_compile_SHA256SUMS` = v34). The thirty-first independent review of v34 is
`R126_thirty-first_review.md`: all R124 corrections were applied correctly, the historical results are preserved, and v34 is
approved for the evaluation regressions and supervised flat-account tests. It withholds the first one-micro calibration until its
sections 2.1-2.8 and 2.9 A are corrected, and ordinary one-micro observations until 2.9 B is also corrected; it found one more
funded-only HIGH defect (section 3.3). Earlier reviews: `R124_thirtieth_review.md` ... `R83_third_review.md`. The two live starts of
15 Dec are in `evidence_1215/` with the evening tools' exact log grammar `evidence_1215/log_grammar.py`. Other files:
`FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`,
`funded_chain_v10.csv`, `funded_payouts_v10.csv`, `compare_funded.py`, `rehearsal_settings_fp_*_v18.py`, `src_ref/`.
Do not start other agents. Do not use the network. Write only inside this folder.

## The rename (owner's decision, 15 Dec 2026)

The owner renamed the strategy **FastEval50K** (it is the evaluation bot; its funded counterpart is FastFunded50K). This build is
the first under the new name: write it as `FastEval50K.cs` (keep `FastPass50K.cs` as the v34 input, unchanged). The rename replaces
the text `FastPass50K` with `FastEval50K` everywhere in the source and nowhere else: the class name and every `typeof`, `Name`, the
build-identifying message (DataLoaded Print and the Note just before the live startup line), the state folder
`Path.Combine(NinjaTrader.Core.Globals.UserDataDir, "FastEval50K")` in both places (live and chain mode), every Print or Note text
that begins with or contains the old name, the TradeLogPath description and the header comments. Nothing else in any message
changes. With the new folder a first live start finds no prior-use files, as on a fresh installation.

## How to work this round (as the last sixteen, which the reviewers confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R126 sections 2.1 to 2.9 (2.9 A and B), every part of each, as written, and R126 section 3.3's
   HIGH funded guard exactly as written (the extended condition at the terminal-average check and the replaced `fundedOrders.Exists`
   expression); leave section 3.3's MEDIUM item unchanged. Adapt only names or line positions where a snippet must fit the actual
   code. Do not add any other mechanism, logging path, field or refactoring. Do not touch the startup connection handling: a
   scheduled start stays ineligible for the startup exemption (R126 section 4: no scheduled-start exemption on the current
   evidence). If a snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit and the
   exhaustion notice unchanged, and change no existing log message other than by the rename.
2. Any new log text a correction needs must keep the evening tools working: it must contain none of these words in any letter
   case or spacing: `startup`, `watchdog`, `MANUAL`, `Simulation drills`, `HOLD` (except where R126's snippet writes a HOLD through
   the existing Hold path), `FPX`, `order`, `pending`, `reconnect`, `execution`, `signed strategy`, and no second time stamp; and no
   new text may begin with `connection`. Quote every new text exactly in CHANGES.md.
3. The build-identifying message reads `FastEval50K v35, module <id>, Calculate=OnBarClose` in both places, with nothing else
   changed in the message.
4. Add R126's adverse cases (each section's scenarios and section 3.3's funded cases) and its clean controls to the maintained
   harness, renamed for the new class; keep every v34 case.
5. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v34 (the trade CSV has no bot-name column), and the funded Analyzer path with
   `Funded=true, FundedVersion=10` must still match `funded_chain_v10.csv` and `funded_payouts_v10.csv` (with the four documented
   historical data exceptions).

Run the extended harness on R126's cases, all v34 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings and the funded v10 comparison.

## Deliverables

- `FastEval50K.cs` (v35), compilable, v35 changes and the rename in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation; a separate rename section listing
  every changed line; an exact text audit of every string literal added or changed, including every literal the rename changed,
  old and new, for the evening tools), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (the state folder and names updated, other
  changes only if behaviour changed), `v35_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
