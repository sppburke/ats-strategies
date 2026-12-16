You are reviewing FastFunded50K v4, the funded-account version of the NinjaTrader 8 strategy FastEval50K, and the small change to its
Analyzer-check tools, on the owner's own machine (offline review; no live trading). Your current folder holds everything. Work
read-only. Do not start other agents. Do not use the network.

Context: every "payout", "account", "floor" and "reserve" is a variable or a row of the strategy's own historical simulation on
recorded market data; no real account, money or third-party system is involved. You approved v3 in review R142
(`reviews/R142_review_ff3.md`: v3 for the single Analyzer check after one exact patch, `ff3_notes/R142_PATCH.md`; the tools "DELTA
READY"). v4 re-applies the same funded transformation to the evaluation bot's newest code, FastEval50K v43 (its notes and diffs in
`v43_notes/`; its review `reviews/R144_review_v43.md` required one exact correction, section 2.1 in `MatchedPartial`, which the
session applied to v43 (`FastEval50K_v43.cs` = the corrected file, sha256 f46772fd..., byte-identical to R144's tested source; the
reviewed original is `FastEval50K_v43_as_reviewed.cs`) and in the same words to v4's shared code (`FastFunded50K_v4.cs`; the
implementer's file before it is `FastFunded50K_v4_as_built.cs`)), so that the funded bot inherits the
corrected shared live implementation (review R143: "The funded successor must inherit the corrected shared live implementation and
receive its own qualification after transformation"), plus go-live item C8 (`GOLIVE_1216.md`: identity text) and the tools change C8
needs. The owner's rules (16 Dec): both bots "ready as soon as possible"; "Make sure to avoid review churn": this is the only review
of v4 and of this tools change; the owner's decisions are not reopened; required fixes must be small and exact (the session applies
them and confirms them with the harness and the offline tests; there is no second review); the rest goes to notes. The next funded
Analyzer check runs in a 16:00-16:50 CT break with the newest approved build (v4 if it passes this review, otherwise v3).

## Part 1: FastFunded50K v4 (code)

Files: `FastFunded50K_v4.cs`, notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (if present), harness `harness_ff4.zip`,
queue `queue_fastfunded50k_v4.json`, `implementation_brief.md`, `implementer_report.md`; `FastFunded50K_v3.cs` with `ff3_notes/`;
`FastEval50K_v41.cs` and `FastEval50K_v43.cs`; diffs `v41_to_ff3.diff` (the approved transformation), `v43_to_ff4.diff` and
`ff3_to_ff4.diff`; references in `ref/`, reviews in `reviews/`. It compiles against the installed NinjaTrader 8.1.9.1 assemblies:
`compile_receipt.txt`, `compile_SHA256SUMS` (check it is the hash of `FastFunded50K_v4.cs`).
1. Is R144 section 2.1 present in v4 exactly as in v43? Is the transformation faithful: `v43_to_ff4.diff` = the approved `v41_to_ff3.diff` (transformation, RFF1b, RFF2 3.1-3.5, R142's
   patch) re-applied where v42/v43 moved or changed the code, plus C8, with every difference explained and nothing else changed? Is
   C8 limited to identity and help text (no property name, type, default, order, group or other attribute changed; the functional
   sibling-folder list kept)? Does the preset 11 reference reproduce exactly (3,173 trades, 45 payouts, $110,612.00, the four
   documented exceptions)? Re-run the harness, including the shared live cases in funded mode.
2. Required fixes: defects the transformation or C8 introduce (in particular where v43's live engine meets funded-only code:
   `FundedFillView`, the funded FPX binding, the funded state folder), and anything that affects the Analyzer check or the
   historical funded results, each with an exact small patch.
3. Verdict: v4 for the next single Analyzer check YES or NO (preferable to v3?); and, for the code alone, what separates v4 from
   ordinary supervised funded DEMO observations and from real-money funded use (besides the evaluation bot's open items).

## Part 2: install_ff v4 delta (tools)

Files in `tools/`: `install_ff/` (changed) and `install_ff_orig/` (as approved in R142 part 2, with the v3 pin); `tools_delta.diff`.
1. Is the change limited to: `stage_ff.sh` accepting `v4` (pin `V4`, both `review_ff4/FastFunded50K_v4.cs` and
   `impl_ff4/FastFunded50K.cs` checked as for v3), an empty `V4=` line in `pins_ff.env`, `check_funded.py --build vN` (prefix
   `FastFunded50K:` for v4 and later, `FastEval50K:` for v2, v3 and when absent), `install_ff.sh` passing `--build "$BUILD"`,
   `RUNBOOK_ff.md`, and the box-side Output readers `outclear/output_read.py` and `outclear/output_clear.py` (they hard-code
   `FUNDED_PREFIX = "FastEval50K:"`; the brief missed them, so their change is in scope where C8's prefix needs it)? Do v3 and v2
   stage and check exactly as before? Does the v4 prefix match what `FastFunded50K_v4.cs` prints?
2. Re-run the offline tests. Required fixes: only defects the change introduces, each as an exact small patch.

End with exactly two lines:
`RESULT CODE: V4 FOR THE ANALYZER CHECK` or `RESULT CODE: V4 AFTER FIXES` (small patches listed) or `RESULT CODE: V3 FOR THE ANALYZER CHECK`
`RESULT TOOLS: DELTA READY` or `RESULT TOOLS: DELTA READY AFTER FIXES` or `RESULT TOOLS: NOT READY`
