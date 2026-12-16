You are implementing version 13 of the NinjaTrader 8 strategy `FastPass50K.cs` in your current folder. Edit that file in place.
It is v12; an untouched copy is `FastPass50K_v12_original.cs`, the v12 notes are `v12_CHANGES.md`, `v12_SCENARIOS.md`,
`v12_ANALYZER.md`, `v12_RECOVERY.md` (a working copy to update is `RECOVERY.md`), and the v12 harness is `v12_harness.zip`
(unpack it into a scratch folder inside this folder and extend it). v12 compiled against the installed NinjaTrader 8.1.9.1
assemblies with 0 errors and 0 warnings (`v12_compile_receipt.txt`; `v12_compile_SHA256SUMS` = v12). The ninth independent
review of v12 is `R89_ninth_review.md` (result: READY FOR DRILLS AFTER FIXES). Earlier reviews: `R88_eighth_review.md` ...
`R83_third_review.md`. Other files: `FastPass50K_v3_installed.cs`, `NOTES.md`, `README.md`, `twin.py`, `funded.py`,
`funded_select.py`, `funded_versions.json`, `rehearsal_settings_fp_1_configure.py`, `src_ref/`. Do not start other agents. Do not
use the network. Write only inside this folder.

## Hard constraints (unchanged)

1. C# 7.3 and the NinjaTrader 8.1.9.1 NinjaScript API only; everything inside `FastPass50K.cs`; only members you are sure exist.
2. The evaluation Analyzer path (`BacktestChain=true`, `Funded=false`, `State.Historical`) must stay behaviourally identical to
   v12. Do not change the signal code, the clock, the yardstick, the evaluation sizing, stop and target arithmetic,
   `BacktestExecution`, or the trade CSV.
3. Keep every existing public property (name, type, default, order); new ones default to behaviour-neutral values.
4. Fail safe as before. Prefer the smallest change that closes each finding; do not restructure working code. This is meant
   to be the last code round before installation: favour simple, verifiable mechanisms over clever ones.

## What to implement: R89 section 10, items 1-4, and section 5 where it is code

1. R89 3.2-3.5: serialize the manual handoff with every authored order action and with final marker retirement (one lock or
   one gate that both the switch probe and every submission, change, cancellation and retirement pass through, with the probe
   repeated immediately before the platform call); update `RECOVERY.md` to match, including what the operator sees.
2. R89 4.1 and 4.2: retain late-proven FPX aliases and contradictory managed entry and protective-order evidence until a valid
   refresh.
3. R89 4.3: repeat the final account, fee, cash and authorization checks after any potentially blocking switch operation.
4. R89 4.4-4.6: capture the cash sequence before installing the reservation; duplicate execution identity not based on mutable
   order fields; first-start handling.
5. Funded Analyzer (R89 5.3-5.5): contradictory historical execution ids, funded order identity, funded execution economics
   validated; never an unearned payout.

Run the extended harness on R89's new cases, the v12 cases and the switch races; report the outcomes.

## Deliverables

- `FastPass50K.cs` (v13), compilable, v13 changes in the header comment; `RECOVERY.md` updated.
- `CHANGES.md` (one row per R89 finding 3.2-3.5, 4.1-4.6, 5.3-5.5), `SCENARIOS.md`, `ANALYZER.md`, and the extended harness as
  `v13_harness.zip`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
