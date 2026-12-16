Context (please read first): this is the owner's own trading strategy code and its offline test harness. Every "payout", "account",
"floor" and "reserve" below is a variable or a row of the strategy's own historical simulation on recorded market data; no real
account, money or third-party system is involved.

You are building version 2 of the NinjaTrader 8 strategy **FastFunded50K** (the funded-account bot) in your current folder. Do not
start other agents. Do not use the network. Write only inside this folder.

Version 1 (`ff1/FastFunded50K.cs`, its notes `ff1/CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`, harness
`ff1/harness_ff1.zip`, brief `ff1/FF1_brief.md`) was built from the evaluation bot FastPass50K v33 (`ff1/FastPass50K_v33_base.cs`):
funded-only, preset 11 only (7.5% of the room until the floor locks at +$100, then 10%), its own state folder
`Documents\NinjaTrader 8\FastFunded50K\`, the label `FastFunded50K v1, module `, and R124 section 3.3's HIGH guard. Its review
`reviews/RFF1b_review_ff1.md` found it faithful and ready for the Analyzer check, and listed funded defects to correct before live use
(sections 4.2 and 5.2-5.7) and, in section 7, that it must absorb the evaluation bot's live corrections. Since then the evaluation
bot, renamed **FastEval50K**, has gone through v34-v39 (`base_v39/FastEval50K.cs`, notes in `base_v39/`, harness
`base_v39/v39_harness.zip`; its latest review `reviews/R135_code_review_v39.md`: approved for regressions and supervised flat-account
tests, calibration not yet), including the funded-only HIGH guards of R124-R135 section 3.3 in its funded code path.

Build `FastFunded50K.cs` (v2) as follows:
1. Start from `base_v39/FastEval50K.cs` and apply exactly the funded transformation that produced v1 from v33 (as v1's CHANGES.md
   lists it: class and `Name` FastFunded50K, own state folder, funded-only preset 11 with the evaluation mode and the other presets
   unreachable, the seven anchored edits of `ref/apply_two_level.py`). Namespace `NinjaTrader.NinjaScript.Strategies.FastFunded`
   (the evaluation bot's is `...FastEval`; each file declares only its own strategy class). Label `FastFunded50K v2, module <id>,
   Calculate=OnBarClose` in both identifying messages. Nothing else from v1 that v39 already contains differently.
2. Apply RFF1b's corrections, each as its smallest fix states: section 4.2 (file isolation for explicit Analyzer export paths) and
   sections 5.2, 5.3, 5.4, 5.5 and 5.7; leave 5.6 (conservative failure) and the inherited funded MEDIUM item unchanged and say so.
3. Do not change the evaluation-independent live order handling inherited from v39 beyond what items 1-2 require. In CHANGES.md,
   add an analysis section for RFF1b section 7: which of v39's live protections apply to the funded bot's ordinary trade types (2
   and 3) and which are gated to the one-micro drill (type 4) only; list the gaps without changing them.
4. The Analyzer path must reproduce the preset 11 reference exactly: `ref/funded_chain_v11.csv` (3,173 trades) and
   `ref/funded_payouts_v11.csv` (45 payouts, $110,612.00) as `ref/compare_funded.py` compares them (with the four documented
   historical data exceptions); add RFF1b's adverse cases for 4.2 and 5.2-5.7 and keep v1's cases. Write
   `queue_fastfunded50k_v2.json` like v1's queue.
Deliverables: `FastFunded50K.cs` (v2, C# 7.3, compilable against NinjaTrader 8.1.9.1, header listing the differences from FastEval50K
v39), `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md`, `harness_ff2.zip`, `queue_fastfunded50k_v2.json`.
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
