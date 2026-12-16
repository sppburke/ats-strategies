This is your fortieth look at the live mode of a NinjaTrader 8 strategy, FastEval50K (until v34 named FastPass50K). Your
thirty-ninth review is `R143_thirty-ninth_review.md` in your current folder: v42 "READY FOR ORDINARY DEMO OBSERVATIONS AFTER FIXES",
seven required corrections (section 3.1-3.7), the twenty changed expectations accepted, and your "Later list before real money".
v43 is the round that applies exactly those seven corrections plus three items of the go-live analysis `GOLIVE_1216.md` (C2:
`CashOnlyEntryPerMicro` / `CashOnly` for ordinary trades, so that a cash-only fee posting model established by the calibration can
reconcile ordinary trades too, the default -1 keeping today's behaviour; C3: refuse an account whose name is only digits, with the
owner's decision "Numeric refusal only", no new property; C5: the order of the 60-second cash wait in `ReconcileCore`). Its work list is `implementation_brief.md`.
Files: `FastEval50K_v43.cs`, notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (if present), harness `v43_harness.zip`,
diff `v42_to_v43.diff`, `FastEval50K_v42.cs`, the compile receipts (`compile_receipt.txt`; `compile_SHA256SUMS` must be the hash of
`FastEval50K_v43.cs`), your earlier reviews back to `R83_...`, and the usual references (`twin.py`, the funded v10 reference,
`compare_funded.py`, `src_ref/`, `evidence_1215/`, `reviews_funded/`).
Every "payout", "account", "floor" and "reserve" in the funded sections is a variable or a row of the strategy's own historical
simulation on recorded market data; no real account, money or third-party system.

The owner's rules (16 Dec): both bots "ready as soon as possible"; "Make sure to avoid review churn": this is the only review of v43,
scoped to the v42 -> v43 change; the owner's decisions are not reopened. Required fixes are only defects that v43 introduces, or a
section 3 correction applied wrongly, that are reachable with ordinary Simulation-connection callbacks and can add exposure or lose
protection; each as a small, exact C# 7.3 patch (the session applies it and confirms it with the harness; there is no second review).
Everything else goes to the later list (merge it with R143's; at most fifteen lines). Full approval is still required before any
real money. Tonight's one-micro DEMO calibration runs v41 (your R140) and is not part of this review.

Work read-only. Do not start other agents. Do not use the network.

1. Check each work-list item (R143 3.1-3.7, C2, C3, C5) against the code: applied exactly, partly, or not (a table with lines); the
   drill path (type 4) unchanged except where an item requires it; no existing log message changed; every new text keeps the tools'
   grammar (`evidence_1215/log_grammar.py`). Re-run your section 3.8 combined verification on v43.
2. Defects v43 introduces (any path), with severity, line, scenario and a small patch (required fixes), plus the merged later list.
3. Anything reachable with BacktestChain=true that could change the evaluation regression or the funded v10 chain (re-run them).
4. For the strategy code alone, YES or NO for each: the evaluation regressions; the flat-account tests; a one-micro DEMO calibration
   with v43; ordinary supervised one-micro DEMO observations; ordinary supervised multi-micro DEMO observations; whether v43 should
   replace v41 at the next installation; and what exactly still separates v43 from real-money use (besides the calibration evidence,
   its fee verification and the demonstrations of your R143 section 5).
5. The stager (`tools/`): the owner decided (16 Dec, verbatim) "v43 if approved, else v41 (Recommended)": today's 16:00 installation
   uses v43 if this review approves it by 14:30 (with any required patches applied by the session and a clean compile), otherwise v41.
   `tools/stage_fe_v43.diff` adds a `v43` arm to the approved stager (`tools/stage_fe.sh.approved_r141`, approved in
   `tools/R141_review_stagev41.md`) and `tools/pins_v43.diff` an empty `V43=` line (the session fills the hash of the approved file).
   Is the delta limited to that, and do v41, v40 and v39 stage exactly as before? Note: if you require patches, the session applies
   them to `impl_v43/FastEval50K.cs` and to `review_live40/FastEval50K_v43.cs` (the stager checks both against the pin) and keeps
   the reviewed file as `FastEval50K_v43_as_reviewed.cs`.
End with exactly two lines:
"RESULT: V43 READY FOR ORDINARY DEMO OBSERVATIONS", "RESULT: V43 READY FOR ORDINARY DEMO OBSERVATIONS AFTER FIXES" (only the small
patches of item 2) or "RESULT: NOT READY";
"RESULT STAGER: DELTA READY", "RESULT STAGER: DELTA READY AFTER FIXES" or "RESULT STAGER: NOT READY".
