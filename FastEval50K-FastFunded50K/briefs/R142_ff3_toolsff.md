You are reviewing two things for Thursday's diagnostic Strategy Analyzer check of the NinjaTrader 8 strategy FastFunded50K on the
owner's own machine (compile + one historical Analyzer job, no live trading, simulated environment only). Your current folder holds
everything. Work read-only. Do not start other agents. Do not use the network.

Context: every "payout", "account", "floor" and "reserve" is a variable or a row of the strategy's own historical simulation on
recorded market data; no real account, money or third-party system is involved. The owner decided (16 Dec): "Thursday 16:00 break
(Recommended)": FastFunded50K's Analyzer check in Thursday's 16:00-16:50 CT break, v3 if it passes this review, otherwise v2 (which
review RFF2, `reviews/RFF2_review_ff2.md`, approved for that check). The owner also asked to avoid review churn: this is the only
review of both items before Thursday; required fixes must be small and exact, the rest goes to notes.

## Part 1: FastFunded50K v3 (code)

Files: `FastFunded50K_v3.cs`, its notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (if present), harness
`harness_ff3.zip`, queue `queue_fastfunded50k_v3.json`, `implementation_brief.md`, `implementer_report.md`, diffs `v41_to_ff3.diff` and
`ff2_to_ff3.diff`, the base `FastEval50K_v41.cs` (approved by its own review for today's installation), v2 `FastFunded50K_v2.cs` and
its notes in `ff2_notes/`, references in `ref/`, reviews in `reviews/`. It compiles against the installed NinjaTrader 8.1.9.1
assemblies: `compile_receipt.txt`, `compile_SHA256SUMS` (check it is the hash of `FastFunded50K_v3.cs`).
v3 = v2's funded transformation and RFF1b corrections re-applied on FastEval50K v41, plus RFF2 section 3's historical funded
corrections; RFF2 sections 4-5 (ordinary live) are deliberately left for a later shared round.
1. Is the transformation faithful (every difference from v41 explained; nothing else changed), are RFF2 3.1-3.5 applied as stated,
   and does the preset 11 reference reproduce exactly (3,173 trades, 45 payouts, $110,612.00, the four documented exceptions)?
   Re-run the harness.
2. Required fixes: only defects that affect the Analyzer check or the historical funded results, each with an exact small patch.
3. Verdict: v3 for Thursday's single Analyzer check YES or NO; preferable to v2 for it?

## Part 2: install_ff (tools)

Files in `tools/`: `install_ff/` (stage_ff.sh, launch_ff.sh, install_ff.sh, check_meta, queue, helpers, RUNBOOK_ff.md), the approved
base `approved/install_fe/` (review R138: "DELTA READY"; `reviews/` holds R138), the implementer's notes (`DELTA_ff.md`, the
normalization output, tests) and `implementation_brief_tools.md` (rules a-g).
1. Is the change limited to rules a-g? Look for any behaviour change hidden in a rename hunk and any missing approved dependency.
2. Is it correct and safe for Thursday: no enabled row and no DEMO FastFunded50K row before the compile; FastFunded50K.cs placed as
   a new file with FastEval50K.cs and FastPass50K.cs preserved and their hashes checked; compiled identity and namespace; the funded
   job with RFF2 section 6's box acceptance conditions, both CSVs and the exact comparison; the empty state-folder check; the pins.
   Re-run the offline tests.
3. Required fixes: only defects the change introduces, each as an exact small patch; pre-existing behaviour goes to notes.

End with exactly two lines:
`RESULT CODE: V3 FOR THE ANALYZER CHECK` or `RESULT CODE: V3 AFTER FIXES` (small patches listed) or `RESULT CODE: V2 FOR THE ANALYZER CHECK`
`RESULT TOOLS: DELTA READY` or `RESULT TOOLS: DELTA READY AFTER FIXES` or `RESULT TOOLS: NOT READY`
