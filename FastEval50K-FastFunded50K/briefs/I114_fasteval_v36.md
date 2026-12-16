You are implementing version 36 of the NinjaTrader 8 strategy `FastEval50K.cs` (until v34 named FastPass50K) in your current
folder. Edit that file in place. It is v35; an untouched copy is `FastEval50K_v35_original.cs`, the v35 notes are `v35_CHANGES.md`
(with the rename section and the literal audit), `v35_SCENARIOS.md`, `v35_ANALYZER.md`, the operator procedure is `RECOVERY.md`,
and the v35 harness is `v35_harness.zip` (unpack it into a scratch folder inside this folder and extend it). v35 compiled against the
installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0 warnings (`v35_compile_receipt.txt`; `v35_compile_SHA256SUMS` = v35).
The thirty-second independent review of v35 is `R128_thirty-second_review.md`: all R126 corrections and the rename were applied
correctly, the historical results are preserved, and v35 is approved for the evaluation regressions and supervised flat-account
tests and preferred to v34. It withholds the first one-micro calibration until its sections 2.1-2.6 (both parts of 2.2) are
corrected, and ordinary one-micro observations until 2.7 is also corrected; it found one more funded-only HIGH defect (section 3.3)
and recommends the identifier `FastEval50K v36`. Earlier reviews: `R126_thirty-first_review.md` ... `R83_third_review.md`. The two
live starts of 15 Dec are in `evidence_1215/` with the evening tools' exact log grammar `evidence_1215/log_grammar.py`. Other files:
`FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`,
`funded_chain_v10.csv`, `funded_payouts_v10.csv`, `compare_funded.py`, `rehearsal_settings_fp_*_v18.py`, `src_ref/`.
Do not start other agents. Do not use the network. Write only inside this folder.

Context: every "payout", "account", "floor" and "reserve" in the funded sections is a variable or a row of the strategy's own
historical simulation on recorded market data; no real account, money or third-party system is involved.

## How to work this round (as the last seventeen, which the reviewers confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R128 sections 2.1 to 2.7 (both parts of 2.2), every part of each, as written, and R128 section
   3.3's HIGH funded correction exactly as written; leave the inherited funded MEDIUM item (section 3.4) unchanged. Adapt only names
   or line positions where a snippet must fit the actual code. Do not add any other mechanism, logging path, field or refactoring.
   Do not touch the startup connection handling: a scheduled start stays ineligible for the startup exemption (R128 section 4.1:
   no scheduled-start exemption on the current evidence). If a snippet cannot be applied as written, apply the smallest equivalent
   and explain it. Keep the FPX limit and the exhaustion notice unchanged, and change no existing log message.
2. Complete the owner's rename: the namespace `NinjaTrader.NinjaScript.Strategies.FastPass` becomes
   `NinjaTrader.NinjaScript.Strategies.FastEval` (R128 section 1.3 noted it still carried the old product name). Nothing else
   changes for it; the class name, `Name`, the state folder and all texts already use FastEval50K.
3. Any new log text a correction needs must keep the evening tools working: it must contain none of these words in any letter
   case or spacing: `startup`, `watchdog`, `MANUAL`, `Simulation drills`, `HOLD` (except where R128's snippet writes a HOLD through
   the existing Hold path), `FPX`, `order`, `pending`, `reconnect`, `execution`, `signed strategy`, and no second time stamp; and no
   new text may begin with `connection`. Quote every new text exactly in CHANGES.md.
4. The build-identifying message reads `FastEval50K v36, module <id>, Calculate=OnBarClose` in both places, with nothing else
   changed in the message.
5. Add R128's adverse cases (each section's scenarios and section 3.3's funded cases) and its clean controls to the maintained
   harness; keep every v35 case.
6. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v35, and the funded Analyzer path with `Funded=true, FundedVersion=10` must
   still match `funded_chain_v10.csv` and `funded_payouts_v10.csv` (with the four documented historical data exceptions).

Run the extended harness on R128's cases, all v35 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings and the funded v10 comparison.

## Deliverables

- `FastEval50K.cs` (v36), compilable, v36 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation; the namespace change; an exact text
  audit of every string literal added or changed), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed),
  `v36_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
