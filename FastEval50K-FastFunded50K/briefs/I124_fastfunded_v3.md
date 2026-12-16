Context (please read first): this is the owner's own trading strategy code and its offline test harness. Every "payout", "account",
"floor" and "reserve" below is a variable or a row of the strategy's own historical simulation on recorded market data; no real
account, money or third-party system is involved.

You are building version 3 of the NinjaTrader 8 strategy **FastFunded50K** (the funded-account bot) in your current folder. Work
alone: do not start, invoke or delegate to any other agent or tool that runs agents (no multicodex, no subagents, no workflows), even
if other instructions you have suggest it. Do not use the network (your commands have none). Write only inside this folder; the rest
of the file system is read-only for you. Put any build or tool cache inside this folder (for example `export DOTNET_CLI_HOME=$PWD/.home
NUGET_PACKAGES=$PWD/.nuget TMPDIR=$PWD/.tmp`).

What exists:
- `ff2/FastFunded50K.cs` = version 2 (notes `ff2/CHANGES.md`, `ff2/SCENARIOS.md`, `ff2/ANALYZER.md`, `ff2/RECOVERY.md`, harness
  `ff2/harness_ff2.zip`, queue `ff2/queue_fastfunded50k_v2.json`). It was built from the evaluation bot FastEval50K v39
  (`ff2/base_v39/FastEval50K.cs`) by the funded transformation of v1 (`ff2/ff1/`, `ref/apply_two_level.py`: class and `Name`
  FastFunded50K, namespace `NinjaTrader.NinjaScript.Strategies.FastFunded`, own state folder, funded-only preset 11 = 7.5% of the room
  until the floor locks at +$100, then 10%, the evaluation mode and the other presets unreachable) plus the corrections of review
  RFF1b (`reviews/RFF1b_review_ff1.md` sections 4.2, 5.2-5.5, 5.7).
- Its review `reviews/RFF2_review_ff2.md`: v2 is faithful, reproduces the preset 11 reference exactly and is approved for the single
  Analyzer check; it lists historical funded defects (section 3) and ordinary live funded defects (sections 4-5) for a successor.
- The evaluation bot has since moved to FastEval50K v41 (`base_v41/FastEval50K.cs`; notes `base_v41/CHANGES.md` and the others;
  harness `base_v41/v41_harness.zip`; diffs `base_v41/v39_to_v40.diff` and `base_v41/v40_to_v41.diff`). v40 applied R135's
  corrections and v41 applies R137's (`reviews/R135_code_review_v39.md`, `reviews/R137_code_review_v40.md`), including each review's
  section 3.3 funded-only HIGH correction in the funded code path.

Build `FastFunded50K.cs` (v3) as follows:
1. Base it on FastEval50K v41: carry every v40 and v41 change into the funded bot (start from `base_v41/FastEval50K.cs` and apply the
   same funded transformation and RFF1b corrections that turned v39 into v2, or equivalently apply the v39 -> v41 changes to v2;
   the result must be the same). Label `FastFunded50K v3, module <id>, Calculate=OnBarClose` in both identifying messages; keep the
   namespace, class, `Name`, state folder and preset 11 exactly as in v2.
2. Apply RFF2 section 3's historical funded corrections (3.1 to 3.5), each exactly as its smallest fix states; leave 3.6 (deliberate
   conservative failures) unchanged and say so. Where a fix overlaps a v40/v41 change, keep both intents and explain.
3. Out of scope for this round (a later shared round covers them for both bots): RFF2 sections 4 and 5 (ordinary funded live
   protection and its generalization). Do not change live order handling beyond items 1-2; live funded use stays withheld.
4. The Analyzer path must still reproduce the preset 11 reference exactly: `ref/funded_chain_v11.csv` (3,173 trades) and
   `ref/funded_payouts_v11.csv` (45 payouts, $110,612.00) as `ref/compare_funded.py` compares them (with the four documented
   historical data exceptions), as v2's harness does. Keep every v2 harness case, add RFF2 section 3's adverse cases, and run the
   replay. Write `queue_fastfunded50k_v3.json` like v2's (only the run id changes).
5. In CHANGES.md: every difference between your v3 and FastEval50K v41, each traced to the transformation, RFF1b or RFF2 section 3;
   and an exact text audit of every string literal added or changed.
One round only (the owner, 16 Dec: "Make sure to avoid review churn"): apply what the reviews specify, nothing more; no new
mechanism, logging path, property or refactoring.

Deliverables: `FastFunded50K.cs` (v3, C# 7.3, compilable against NinjaTrader 8.1.9.1, header listing the differences from FastEval50K
v41), `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `harness_ff3.zip`,
`queue_fastfunded50k_v3.json`. End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what is missing).
