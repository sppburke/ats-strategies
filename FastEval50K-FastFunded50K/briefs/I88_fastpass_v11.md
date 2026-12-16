You are implementing version 11 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v10; an untouched copy is `FastPass50K_v10_original.cs`, and the v10 notes are `v10_CHANGES.md`, `v10_SCENARIOS.md`,
`v10_ANALYZER.md`. v10 compiled against the installed NinjaTrader 8.1.9.1 assemblies with 0 errors and 0 warnings
(`v10_compile_receipt.txt`; `v10_compile_SHA256SUMS` = hash of the exact source, v10). The seventh independent review of v10
is `R87_seventh_review.md` (result: READY FOR DRILLS AFTER FIXES; its independent C# replay kept all 3,853 evaluation trades
identical, also with its proposed fixes). Earlier reviews: `R86_sixth_review.md`, `R85_fifth_review.md`, `R84_fourth_review.md`,
`R83_third_review.md` (drill list). Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`,
`funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start other agents. Do not
use the network. Write only inside this folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v10. Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target arithmetic,
   `BacktestExecution`, or the trade CSV.
3. Keep every existing public property (name, type, default, order); new ones default to behaviour-neutral values.
4. Fail safe: bounded settling, then HOLD with one clear live-log line; orders against existing exposure only with established
   ownership; never act against unidentified exposure; monotonic clocks. Prefer the smallest change that closes each finding;
   do not restructure working code.

## What to implement: R87 section 6, items 1-5, the code part of item 6, and section 4

1. Live FPX names unique across strategy restarts (R87 3.1): a previous instance's FPX can never be taken for the current one
   or destroy current ownership.
2. Partial-FPX evidence (R87 3.3, BLOCKER): a Working FPX observation is never forgotten during partial settlement; and
   ordinary delayed entry snapshots reconcile within the settling period without permanent ownership loss (R87 3.2).
3. Proven entry aliases (R87 3.5: no identity by silent object mutation) and cancellation of a verified partly filled working
   entry remainder (R87 3.4).
4. Cash: the idle commission correction before another entry (R87 3.6), the zero-net stale baseline refresh (R87 3.7) and the
   inherited zero-fill defect it describes.
5. Platform session-close handoff latched independently of closing-order vetoes (R87 3.8).
6. Rehearsal configuration enforced in code: when drills are configured (DrillTimes not empty), live trading is refused with a
   HOLD unless `MaxMicros == 1`, `DrillOnly == true`, `Funded == false` and `DrillSide` is 1 or -1 (explicit). Also set
   `TraceOrders = true` in live (non-Analyzer) mode only.
7. Funded Analyzer (R87 4.2-4.5): keep qualification strict by default. Add `FundedDataExceptions` (string, default empty): a
   comma-separated list of Chicago trading dates (yyyy-MM-dd) on which a day that did not end on its session-end bar may still
   settle once, only if the next trading date has begun, the internal and strategy positions are flat and no order, execution or
   instruction is outstanding; each such settlement writes one line to the payout log marking the run as containing historical
   data exceptions; an unresolved position or instruction across such a gap still fails the run. Also R87 4.3 (final funded
   position evidence cannot be overwritten) and 4.4 (historical entry overfills validated, funded only).

Also run in your temporary harness R87's new failure cases and your v10 harness again; report the outcomes.

## Deliverables

- `FastPass50K.cs` (v11), compilable, v11 changes in the header comment.
- `CHANGES.md`: one row per R87 finding (3.1-3.8, 4.2-4.5) and per new property or rule: what changed, where (v11 lines),
  anything not done with the reason.
- `SCENARIOS.md`: R87's failure sequences, what v11 does step by step.
- `ANALYZER.md`: every edit reachable with BacktestChain=true and why it cannot change a historical evaluation result; the funded
  Analyzer changes, and how to run the funded parity check with `FundedDataExceptions` set to the four dates R87 found.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
