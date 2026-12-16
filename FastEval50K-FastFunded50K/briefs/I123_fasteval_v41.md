You are implementing version 41 of the NinjaTrader 8 strategy `FastEval50K.cs` (until v34 named FastPass50K) in your current
folder. Edit that file in place. It is v40; an untouched copy is `FastEval50K_v40_original.cs`, the v40 notes are `v40_CHANGES.md`
(with the literal audit), `v40_SCENARIOS.md`, `v40_ANALYZER.md`, the operator procedure is `RECOVERY.md`,
and the v40 harness is `v40_harness.zip` (unpack it into a scratch folder inside this folder and extend it). v40 compiled against the
installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0 warnings (`v40_compile_receipt.txt`; `v40_compile_SHA256SUMS` = v40).
The thirty-seventh independent review of v40 is `R137_thirty-seventh_review.md`: every R135 correction was applied correctly, the
historical results are preserved, and v40 is approved for the evaluation regressions and supervised flat-account tests and
preferred to v39. It withholds the first one-micro calibration until its sections 2.1-2.5 are corrected and ordinary
observations until 2.6 is too, found one more funded-only HIGH defect (section 3.3), and recommends `FastEval50K v41`. Earlier
reviews: `R135_thirty-sixth_review.md` ... `R83_third_review.md`. The two live starts of 15 Dec are in `evidence_1215/` with the evening
tools' exact log grammar `evidence_1215/log_grammar.py`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`,
`twin.py`, `funded.py`, `funded_select.py`, `funded_versions.json`, `funded_chain_v10.csv`, `funded_payouts_v10.csv`,
`compare_funded.py`, `rehearsal_settings_fp_*_v18.py`, `src_ref/`.
Do not start other agents. Do not use the network. Write only inside this folder.

Context: every "payout", "account", "floor" and "reserve" in the funded sections is a variable or a row of the strategy's own
historical simulation on recorded market data; no real account, money or third-party system is involved.

## How to work this round (as the last twenty-one, which the reviewers confirmed were applied correctly)

1. Apply the C# 7.3 corrections of R137 sections 2.1 to 2.6 (every part of each, including the original initial-execution checks
   of 2.5; 2.6 is for ordinary observations) as written, and R137 section 3.3's HIGH funded correction exactly as written; leave the
   inherited funded MEDIUM item (section 3.4) unchanged and do not implement sections 2.7-2.9 beyond what 2.1-2.6 require. Adapt only names or line positions where a snippet must fit the
   actual code. Do not add any other mechanism, logging path, field or refactoring. Do not touch the startup connection handling:
   a scheduled start stays ineligible for the startup exemption (no scheduled-start exemption on the supplied evidence, as in every
   review since R122). If a snippet cannot be applied as written, apply the smallest equivalent and explain it. Keep the FPX limit and the
   exhaustion notice unchanged, and change no existing log message.
2. Keep the namespace `NinjaTrader.NinjaScript.Strategies.FastEval`, the class name, `Name`, the state folder and all names as in v40.
3. Any new log text a correction needs must keep the evening tools working: it must contain none of these words in any letter
   case or spacing: `startup`, `watchdog`, `MANUAL`, `Simulation drills`, `HOLD` (except where R137's snippet writes a HOLD through
   the existing Hold path), `FPX`, `order`, `pending`, `reconnect`, `execution`, `signed strategy`, and no second time stamp; and no
   new text may begin with `connection`. Quote every new text exactly in CHANGES.md.
4. The build-identifying message reads `FastEval50K v41, module <id>, Calculate=OnBarClose` in both places, with nothing else
   changed in the message.
5. Add R137's adverse cases (each section's scenarios and section 3.3's funded cases) and its clean controls to the maintained
   harness; keep every v40 case.
6. Keep every existing public property; no new properties. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`,
   `State.Historical`) must produce identical trades to v40, and the funded Analyzer path with `Funded=true, FundedVersion=10` must
   still match `funded_chain_v10.csv` and `funded_payouts_v10.csv` (with the four documented historical data exceptions).

Run the extended harness on R137's cases, all v40 cases and the overnight 3 + 4 + 2 pattern; report the outcomes, including the
3,853-row evaluation comparison with baseline and extreme settings and the funded v10 comparison.

## Deliverables

- `FastEval50K.cs` (v41), compilable, v41 changes in the header comment.
- `CHANGES.md` (one row per item, quoting which reviewer snippet was applied and any adaptation; an exact text
  audit of every string literal added or changed), `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed),
  `v41_harness.zip`.

One round only (the owner, 16 Dec: "Make sure to avoid review churn" and "i want both FastEval50K and FastFunded50K to be ready as soon
as possible"): apply exactly what R137 specifies, nothing more; where a snippet needs adaptation, keep it minimal and explain it. The
FastFunded50K successor is built on your v41 right after you finish, so keep every name and the funded paths unchanged.

End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
