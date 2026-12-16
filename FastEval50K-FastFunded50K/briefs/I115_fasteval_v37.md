You are implementing version 37 of the NinjaTrader 8 strategy `FastEval50K.cs` (until v34 named FastPass50K) in your current
folder. Edit that file in place. It is v36; an untouched copy is `FastEval50K_v36_original.cs`, the v36 notes are `v36_CHANGES.md`
(with the literal audit), `v36_SCENARIOS.md`, `v36_ANALYZER.md`, the operator procedure is `RECOVERY.md`,
and the v36 harness is `v36_harness.zip` (unpack it into a scratch folder inside this folder and extend it). v36 compiled against the
installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0 warnings (`v36_compile_receipt.txt`; `v36_compile_SHA256SUMS` = v36).
The thirty-third independent review of v36 is `R130_thirty-third_review.md`: all R128 corrections and the namespace rename
were applied correctly, the historical results are preserved, and v36 is approved for the evaluation regressions and supervised
flat-account tests and preferred to v35. It withholds the first one-micro calibration until its sections 2.1-2.6 are corrected
(including every part of 2.2 and 2.5), and found one more funded-only HIGH defect (section 3.3). Earlier reviews:
`R128_thirty-second_review.md` ... `R83_third_review.md`. The two live starts of 15 Dec are in `evidence_1215/` with the evening
tools' exact log grammar `evidence_1215/log_grammar.py`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`,
`twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `funded_chain_v10.csv`, `funded_payouts_v10.csv`,
`compare_funded.py`, `rehearsal_settings_fp_*_v18.py`, `src_ref/`.
Do not start other agents. Do not use the network. Write only inside this folder.

Context: every "payout", "account", "floor" and "reserve" in the funded sections is a variable or a row of the strategy's own
historical simulation on recorded market data; no real account, money or third-party system is involved.

## How to work this round (as the last eighteen, which the reviewers confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R130 sections 2.1 to 2.6 (every part of 2.2 and 2.5), every part of each, as written, and R130
   section 3.3's HIGH funded correction exactly as written; leave the inherited funded MEDIUM item (section 3.4) unchanged and do
   not implement sections 2.7-2.9 beyond what 2.1-2.6 require. Adapt only names or line positions where a snippet must fit the
   actual code. Do not add any other mechanism, logging path, field or refactoring. Do not touch the startup connection handling:
   a scheduled start stays ineligible for the startup exemption (R130 section 4.2: no scheduled-start exemption on the supplied
   evidence). If a snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit and the
   exhaustion notice unchanged, and change no existing log message.
2. Keep the namespace `NinjaTrader.NinjaScript.Strategies.FastEval`, the class name, `Name`, the state folder and all names as in v36.
3. Any new log text a correction needs must keep the evening tools working: it must contain none of these words in any letter
   case or spacing: `startup`, `watchdog`, `MANUAL`, `Simulation drills`, `HOLD` (except where R130's snippet writes a HOLD through
   the existing Hold path), `FPX`, `order`, `pending`, `reconnect`, `execution`, `signed strategy`, and no second time stamp; and no
   new text may begin with `connection`. Quote every new text exactly in CHANGES.md.
4. The build-identifying message reads `FastEval50K v37, module <id>, Calculate=OnBarClose` in both places, with nothing else
   changed in the message.
5. Add R130's adverse cases (each section's scenarios and section 3.3's funded cases) and its clean controls to the maintained
   harness; keep every v36 case.
6. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v36, and the funded Analyzer path with `Funded=true, FundedVersion=10` must
   still match `funded_chain_v10.csv` and `funded_payouts_v10.csv` (with the four documented historical data exceptions).

Run the extended harness on R130's cases, all v36 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings and the funded v10 comparison.

## Deliverables

- `FastEval50K.cs` (v37), compilable, v37 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation; an exact text
  audit of every string literal added or changed), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed),
  `v37_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
