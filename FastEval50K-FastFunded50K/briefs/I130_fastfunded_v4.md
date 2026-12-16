Context (please read first): this is the owner's own trading strategy code and its offline test harness. Every "payout", "account",
"floor" and "reserve" below is a variable or a row of the strategy's own historical simulation on recorded market data; no real
account, money or third-party system is involved.

You are building version 4 of the NinjaTrader 8 strategy **FastFunded50K** (the funded-account bot) in your current folder. Work
alone: do not start, invoke or delegate to any other agent or tool that runs agents (no multicodex, no subagents, no workflows), even
if other instructions you have suggest it. Do not use the network (your commands have none). Write only inside this folder; the rest
of the file system is read-only for you. Put any build or tool cache inside this folder (for example `export DOTNET_CLI_HOME=$PWD/.home
NUGET_PACKAGES=$PWD/.nuget TMPDIR=$PWD/.tmp`).

What exists:
- `ff3/FastFunded50K.cs` = version 3 as approved (notes `ff3/CHANGES.md`, `ff3/SCENARIOS.md`, `ff3/ANALYZER.md`, `ff3/RECOVERY.md`,
  harness `ff3/harness_ff3.zip`, queue `ff3/queue_fastfunded50k_v3.json`). It is the evaluation bot FastEval50K v41
  (`base_v41/FastEval50K.cs`) plus the funded transformation (class and `Name` FastFunded50K, namespace
  `NinjaTrader.NinjaScript.Strategies.FastFunded`, own state folder, funded-only preset 11 = 7.5% of the room until the floor locks at
  +$100, then 10%, the evaluation mode and the other presets unreachable; `ref/apply_two_level.py`), the corrections of review RFF1b
  (sections 4.2, 5.2-5.5, 5.7), RFF2 section 3's historical funded corrections (3.1-3.5) and review R142's one required patch
  (`ff3/R142_PATCH.md`: the intermediate-average check in `FundedFillView`). Its review: `reviews/R142_review_ff3.md`.
- The evaluation bot has since moved to FastEval50K v43 (`base_v43/FastEval50K.cs`; notes `base_v43/CHANGES.md` and the others;
  harness `base_v43/v43_harness.zip`; diffs `base_v43/v41_to_v42.diff` and `base_v43/v42_to_v43.diff`). v42 generalized the ordinary
  live protection and the multi-micro handling (RFF2 sections 4 and 5, written for the funded bot but about the shared code); v43
  applies review R143's corrections (`reviews/R143_code_review_v42.md` section 3.1-3.7) and three go-live items (C2, C3, C5 in
  `GOLIVE_1216.md`). R143: "The funded successor must inherit the corrected shared live implementation and receive its own
  qualification after transformation."
- `tools/install_ff/` = the tools that stage and run FastFunded50K's single Strategy Analyzer check on the test box (reviewed in R142
  part 2; `tools/install_ff_orig/` is an untouched copy for your diff). They are never run here.

Build `FastFunded50K.cs` (v4) as follows:
1. Base it on FastEval50K v43: carry every v42 and v43 change into the funded bot. Start from `base_v43/FastEval50K.cs` and apply the
   same transformation and corrections that turned v41 into v3 (funded transformation, RFF1b, RFF2 3.1-3.5, R142's patch), or
   equivalently apply the v41 -> v43 changes to v3; the result must be the same. Where a v42 or v43 change touches code that one of
   v3's corrections also changed, keep both intents and explain. Label `FastFunded50K v4, module <id>, Calculate=OnBarClose` in both
   identifying messages; keep the namespace, class, `Name`, state folder and preset 11 exactly as in v3.
2. Go-live item C8 (`GOLIVE_1216.md` C8), identity text only: the `Description`, every `Print` and chart-text prefix that still says
   "FastEval50K", and any other message that names the evaluation bot as itself, now name FastFunded50K (funded wording in the
   `Description` and in the `AccountStartBalance` help text). The help text of each evaluation-only property that the funded mode ignores
   (for example `ProfitTarget`, `AbandonBelowRoom`, `DeadRoom`, `NewAccountDelayMinutes`, `ShareNight`, `ShareOpen`, `ShareMidday`,
   `Drill*`; list exactly which) says "Evaluation only; not used by FastFunded50K." Change no property name, type, default, order,
   group or other attribute. Keep the functional sibling-folder list `new[] { "FastEval50K", "FastPass50K" }` (it refuses trade logs
   inside an evaluation strategy's folder) and any other string that refers to the evaluation bot as a different program.
3. The tools in lockstep (C8 says the Output prefix must not change without `check_funded.py`), smallest change only, in
   `tools/install_ff/`: `stage_ff.sh` also accepts `v4` (pin `V4` from `pins_ff.env`; both `review_ff4/FastFunded50K_v4.cs` and
   `impl_ff4/FastFunded50K.cs` must match it, as for v3; usage text `v4|v3|v2`); `pins_ff.env` gets a second line `V4=` (empty: the
   session fills it after the review); `check_funded.py` takes an optional `--build vN` and expects the completion line and filters
   the captured Output with the prefix `FastFunded50K:` for v4 and later, `FastEval50K:` for v2 and v3 and when `--build` is absent;
   `install_ff.sh` passes `--build "$BUILD"` to it; `RUNBOOK_ff.md` mentions v4 where it names v3. Staging and checking v3 and v2 must
   behave exactly as before. Nothing else in the tools changes.
4. Out of scope: go-live C4 (the startup deferral is decided after tonight's diagnostics), fees (`VerifiedRoundTurn` stays -1),
   R143's "Later list before real money", RFF2 3.6 (deliberate conservative failures). Do not change live order handling beyond items
   1-2.
5. The Analyzer path must still reproduce the preset 11 reference exactly: `ref/funded_chain_v11.csv` (3,173 trades) and
   `ref/funded_payouts_v11.csv` (45 payouts, $110,612.00) as `ref/compare_funded.py` compares them (with the four documented
   historical data exceptions), as v3's harness does. Keep every v3 harness case, carry over the v42/v43 harness cases that apply to
   the funded path (the ordinary live protection and multi-micro cases run with the funded transformation), add cases for item 2's
   prefixes and item 3's tool changes (v4 staging refuses an empty or mismatched pin; v3 staging and checking unchanged;
   `check_funded.py` with and without `--build` on a v3-style and a v4-style Output), and run the replay. Write
   `queue_fastfunded50k_v4.json` like v3's (only the run id changes).
6. In `CHANGES.md`: every difference between your v4 and FastEval50K v43, each traced to the transformation, RFF1b, RFF2 3.1-3.5,
   R142's patch or C8; an exact text audit of every string literal added or changed; and the unified diff of `tools/install_ff/`
   against `tools/install_ff_orig/` with the reason for each hunk.
One round only (the owner, 16 Dec: "Make sure to avoid review churn"): apply what is specified, nothing more; no new mechanism,
logging path, property or refactoring.

Deliverables: `FastFunded50K.cs` (v4, C# 7.3, compilable against NinjaTrader 8.1.9.1, header listing the differences from FastEval50K
v43), `CHANGES.md`, `SCENARIOS.md`, `ANALYZER.md`, `RECOVERY.md` (only if behaviour changed), `harness_ff4.zip`,
`queue_fastfunded50k_v4.json`, the changed `tools/install_ff/`. End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and what
is missing).
