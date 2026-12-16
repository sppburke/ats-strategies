This is your thirty-ninth look at the live mode of a NinjaTrader 8 strategy, FastEval50K (until v34 named FastPass50K). Your
thirty-eighth review is `R140_thirty-eighth_review.md` in your current folder (v41 approved for the evaluation regressions, the
flat-account tests and the first one-micro DEMO calibration, which runs tonight; your "later batch before real money" list). v42 is
the round that generalizes the live protections from the one-micro drill (type 4) to the ORDINARY trades (types 2 and 3, several
micros): its work list is in `implementation_brief.md` (items A-D: the funded review RFF2's sections 4-5 on the shared live code, your
R140 later batch, R135/R137 sections 2.7-2.9, and a multi-micro qualification matrix); the funded reviews it used are in
`reviews_funded/`. Files: `FastEval50K_v42.cs`, notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`, harness
`v42_harness.zip`, diff `v41_to_v42.diff`, v41's notes `v41_CHANGES.md`, `FastEval50K_v41.cs`, the compile receipts
(`compile_receipt.txt`; `compile_SHA256SUMS` must be the hash of `FastEval50K_v42.cs`), your earlier reviews `R140_...` back to
`R83_...`, and the usual references (`twin.py`, the funded v10 reference, `compare_funded.py`, `src_ref/`, `evidence_1215/`).
Every "payout", "account", "floor" and "reserve" in the funded sections is a variable or a row of the strategy's own historical
simulation on recorded market data; no real account, money or third-party system.

The implementer ended with "NOT COMPLETE" for one reason only: fourteen original ordinary harness cases and six instrumented ones
conflict with the new safeguards (all drill cases pass unchanged; the implementer corrected those ordinary fixtures, and the original
failures are preserved in the archive). Rule on each of those twenty: a legitimate stricter behaviour (accept the corrected
expectation) or a regression (a required fix).

The owner's rules (16 Dec): both bots "ready as soon as possible"; "Make sure to avoid review churn": this is the only review of v42;
required fixes must be small, exact C# 7.3 patches for defects reachable with ordinary Simulation-connection callbacks or able to add
exposure or lose protection; cases that need inconsistent provider evidence or several independent faults go to a short "later"
list (at most fifteen lines); full approval is required before any real money.

Work read-only. Do not start other agents. Do not use the network.

1. Check each work-list item (A-D) against the code: applied correctly, partly, or not (a table); the drill path (type 4)
   unchanged; no existing log message changed; every new text keeps the tools' grammar (`evidence_1215/log_grammar.py`).
2. The twenty changed ordinary expectations (above).
3. Defects in v42 on the ordinary live paths (types 2 and 3) and anything v42 introduces on the drill path, with severity, line,
   scenario and a small patch (required fixes), plus the later list.
4. Anything reachable with BacktestChain=true that could change the evaluation regression or the funded v10 chain (re-run them).
5. For the strategy code alone, YES or NO for each: the evaluation regressions; the flat-account tests; the one-micro DEMO
   calibration; ordinary supervised one-micro DEMO observations; ordinary supervised multi-micro DEMO observations; and what exactly
   still separates v42 from real-money use (besides tonight's calibration evidence and its fee verification).
End with exactly one line: "RESULT: READY FOR ORDINARY DEMO OBSERVATIONS", "RESULT: READY FOR ORDINARY DEMO OBSERVATIONS AFTER FIXES"
(only the small patches of item 3) or "RESULT: NOT READY".
