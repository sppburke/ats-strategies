You are building the first version of a NinjaTrader 8 strategy, **FastFunded50K**, in your current folder: the funded-account
counterpart of the evaluation bot FastPass50K. Do not start other agents. Do not use the network. Write only inside this folder.

## Why

The owner trades the evaluation with FastPass50K and, once it passes, the funded account. FastPass50K (`FastPass50K.cs` here, the
reviewed build installed for the evaluation; its notes `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` and harness
`harness.zip` are beside it) contains a funded mode inside it: `Funded` on switches the evaluation logic off, `FundedVersion`
selects preset 10, 5, 1 or 0 (`SetFundedPreset`, `FundedSize`). On 15 Dec the owner chose the **two-level variant, preset 11**:
preset 10 (VORB at the open and VBreak2 at midday only, a 2R target capped by the strategy's own, at least one micro, day cap
$300, no stop after a loss, reserve $2,000) except that a trade risks 7.5% of the room while the floor is below its lock
(`FloorLock`, +$100) and 10% once it is locked. It was prepared as a patch, never built: `ref/apply_two_level.py` (seven anchored
edits), `ref/funded_v11_README.md`, reference chain `ref/funded_chain_v11.csv` (3,173 trades, one account) and payouts
`ref/funded_payouts_v11.csv` (45 payouts, $110,612.00) from `ref/funded_two.py` (= `ref/funded.py` with the one risk-share line
changed; with both shares 0.10 it reproduces `ref/funded_chain_v10.csv` and `ref/funded_payouts_v10.csv` byte for byte), the
comparison `ref/compare_funded.py`, the Analyzer queue `ref/queue_fastpass_funded_v11.json`, and the analysis `ref/DECISION.md`.
The owner now wants the funded side as its own bot, named FastFunded50K, optimized for the funded account.

## What to build (`FastFunded50K.cs`)

1. A new class `FastFunded50K` (same namespace), `Name = "FastFunded50K"`, built from `FastPass50K.cs`. Its build-identifying
   message (the State.DataLoaded Print and the Note just before the live startup line) reads `FastFunded50K v1, module ` where
   FastPass50K writes `FastPass50K vNN, module `; nothing else in those messages changes.
2. Its own files: every state file (record, log, heartbeat, lock, manual switch and gate) lives under
   `Documents\NinjaTrader 8\FastFunded50K\`, never in FastPass50K's folder, so the two bots can never read or overwrite each
   other's state. Say in CHANGES.md exactly which paths changed.
3. Funded only, preset 11 only: the evaluation mode (target at the missing amount) and the other presets must not be reachable.
   Choose the smallest safe way (for example: keep the internal flags but fix them to funded and preset 11 and remove the two
   properties from the grid, or keep them read-only), apply the seven edits of `ref/apply_two_level.py` as the preset 11
   definition, and justify the choice. Every other funded parameter stays exactly as preset 10/11 defines it.
4. Everything else identical to `FastPass50K.cs`: live order handling, connection handling (including the startup deferral),
   recovery, manual switch, the FPX limit and its notice, drills, all other log texts (the evening tools parse them), all other
   properties and their defaults. No other mechanism, field or refactoring.
5. The Analyzer path (`BacktestChain=true`) must reproduce the preset 11 reference exactly: run the funded chain with the extended
   harness offline and compare with `ref/funded_chain_v11.csv` and `ref/funded_payouts_v11.csv` as `ref/compare_funded.py` does
   (every trade by entry time: side, micros, entry and exit price, exit time, strategy, account, balance; payouts by date). Also
   show that the same harness on `FastPass50K.cs` with `Funded=true, FundedVersion=10` still matches the v10 reference.
6. Write `queue_fastfunded50k_v1.json` for the box's Analyzer check (one job like `ref/queue_fastpass_funded_v11.json`, strategy
   FastFunded50K, only the parameters that still exist).
7. The base is FastPass50K v33 (`BASE.txt`), whose code review `reviews/R124_code_review_v33.md` section 3.3 reproduced two
   inherited funded defects with FundedVersion=10. Correct the HIGH one exactly as section 3.3 states (capture
   `int countBefore = fundedOrders.Count;` immediately before the managed FPX call and, immediately after assigning `fundedFpx`,
   `if (fundedOrders.IndexOf(fundedFpx) < countBefore) FailFundedRun("Reused funded FPX");`) and reproduce R124's three cases
   (reused cancelled FPX ID: payout withheld; distinct retry without acknowledgment: failed, withheld; distinct retry filled:
   complete, payout). The MEDIUM one (an execution inside the managed exit call before `fundedFpx` is bound fails with `Unbound
   funded FPX`) fails conservatively: do not change it; describe in CHANGES.md how the box's Analyzer check would show it.
   This is the only exception to item 4. R124 section 2 lists live corrections for the evaluation bot's successor v34; they are
   out of scope here, and CHANGES.md must state that FastFunded50K v1 is not for live use until it has absorbed them.

## Deliverables

`FastFunded50K.cs` (C# 7.3, compilable against NinjaTrader 8.1.9.1; header comment listing the differences from FastPass50K),
`CHANGES.md` (one row per difference with the reason), `SCENARIOS.md`, `ANALYZER.md` (the funded comparison, verbatim counts),
`RECOVERY.md` (the operator procedure, changed only where paths or names differ), `harness_ff1.zip`, `queue_fastfunded50k_v1.json`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
