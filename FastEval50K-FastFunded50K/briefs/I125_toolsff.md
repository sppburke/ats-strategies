Work alone: do not start, invoke or delegate to any other agent or tool that runs agents (no multicodex, no subagents, no workflows),
even if other instructions you have suggest it. Your commands have no network and the file system outside this folder is read-only;
put any cache inside this folder (for example `export TMPDIR=$PWD/.tmp`).

You are preparing the installation tool for one diagnostic Strategy Analyzer check of a NinjaTrader 8 strategy, as a small change
to an installer that an independent review has already approved. Work only in your current folder (`impl_toolsff`). Do not start
other agents. Do not use the network. Write only inside this folder.

Context: everything runs on the owner's own Windows machine (a7-max) and NinjaTrader's simulated environment; no real money, no
broker, no third-party system. "Payout", "account", "floor" are variables or rows of the strategy's own historical simulation.

## What exists

- `approved/install_fe/`: the installer approved by review R138 (`reviews/R138_toolsfe.md`, "DELTA READY"; its delta notes
  `reviews/DELTA_install_fe.md`) for FastEval50K: stage_fe.sh, launch_fe.sh, install_fe.sh (steps 1-12), check_meta.py, queues,
  outclear/, sa_reopen_fasteval.py, 12_state_check.py, pins.env. It uses existing helpers by absolute path
  (`approved/install_1216_helpers/` holds copies of mvid.ps1, fwd_repair_checked.sh, ntlog_count.ps1 for reference) and
  `bot/rehearsal_fe/` jobs (copies of the row-check jobs and box_ps.sh in `approved/`).
- The strategy to install: FastFunded50K (class `FastFunded50K`, namespace `NinjaTrader.NinjaScript.Strategies.FastFunded`, state
  folder `Documents\NinjaTrader 8\FastFunded50K`, build line `FastFunded50K vN, module <id>, Calculate=OnBarClose`; source v2 in
  `src/FastFunded50K_v2.cs`; v3, built on FastEval50K v41, is being made now and keeps all those names). Its review
  `reviews/RFF2_fastfunded50k_v2.md` approves v2 for "the single diagnostic Analyzer check on the box" and gives the job (section 6,
  `funded/queue_fastfunded50k_v2.json`) and the box acceptance conditions (section 6, "Box acceptance conditions"; also
  `funded/ANALYZER_v2.md` "Installed check"). The reference: `funded/ref/funded_chain_v11.csv` (3,173 trades),
  `funded/ref/funded_payouts_v11.csv` (45 payouts, $110,612.00), `funded/ref/compare_funded.py`, four documented historical data
  exceptions; the offline harness `funded/harness_ff2.zip` holds the exact comparison used offline.
- The owner's decision (16 Dec, verbatim): "Thursday 16:00 break (Recommended)": FastFunded50K's Analyzer check (compile + historical
  comparison, no DEMO trading) in Thursday's 16:00-16:50 CT break. FastEval50K is installed today and stays installed; FastPass50K's
  file stays as evidence.

## What to produce: `install_ff/` (paths `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/install_ff`), the approved
install_fe with these changes only

a. Names: everything that selects, places, checks or reads the strategy being installed becomes FastFunded50K (file, picker,
   Output and DLL texts, namespace text, build line, queue strategy, state folder); file and run names use `ff`/`fastfunded` + TAG.
b. Step 1: no enabled row at all and no DEMO FastFunded50K row (complete scans; a renamed copy of the approved check job for the
   new name). A disabled FastEval50K row may exist and does not stop the install.
c. Step 4: place `FastFunded50K.cs` as a NEW file beside the existing `FastEval50K.cs` and `FastPass50K.cs`; refuse if a
   FastFunded50K.cs other than NEW is there; read and print both other files' SHA-256 and refuse unless FastEval50K.cs is a pinned
   FastEval50K build (V41 or V40 from `bot/install_fe/pins.env`) and FastPass50K.cs is v31, v32 or v33 (the hashes in install_fe).
   Step 9's snapshot requires FastFunded50K.cs = NEW and the other two unchanged from step 4; the picker requires FastFunded50K.
d. Step 5: the DLL contains the new build text and the namespace `NinjaTrader.NinjaScript.Strategies.FastFunded`.
e. Step 10: instead of the two evaluation queues, RFF2 section 6's single funded job, with `capture_output` and an explicit
   `TradeLogPath` `C:/ats/results/ff_funded_<TAG>.csv` (the strategy writes its payouts beside it as `<name>_payouts.csv`; the
   existing per-attempt suffix logic applies to both); download both CSVs, the metadata and the Output; accept only when every RFF2
   box acceptance condition holds: the loaded module and exactly one `FastFunded50K <BUILD>, module <id>, Calculate=OnBarClose`
   line, Last data, Tick Replay off, OnBarClose, the reference economic settings, the completion message `FastEval50K: funded range
   COMPLETE, requested 2026-12-08, primary 2026-12-08, secondary 2026-12-08, historical data exceptions=True` (the inherited prefix
   is expected), no callback exception, FAILED result, unconfirmed submission, `Unbound funded FPX`, `Reused funded FPX`, and an
   exact comparison of both CSVs with the v11 reference (compare_funded.py plus the harness's exact comparison, the four documented
   exceptions). Adapt check_meta.py only for the names and the funded queue's settings.
f. Step 12: confirm that `Documents\NinjaTrader 8\FastFunded50K` holds no `DEMO.*` file (a funded DEMO row is not part of this).
g. `stage_ff.sh <v3|v2>`: like stage_fe.sh, pins v2 = 30451279a695a0d27e219d5f66f5684f2a19ed0b735815b26dd57ba649191bd4 (review pack
   `bot/review_ff2/FastFunded50K_v2.cs` if present, else `bot/impl_ff2/FastFunded50K.cs`, which must both match) and v3 from
   `install_ff/pins_ff.env` (`V3=` empty until its review; then `bot/review_ff3/FastFunded50K_v3.cs` and `bot/impl_ff3/FastFunded50K.cs`).
   `launch_ff.sh` like launch_fe.sh.
Nothing else: no new mechanism, retry, timing or message beyond what a-g require; pre-existing behaviour you think is wrong goes to a
notes section, not into the code. A short `RUNBOOK_ff.md` (A0 stage, A1 launch before 16:00, what passes, what stops; no flat tests,
no DEMO row).

Also: `DELTA_ff.md` with every changed file and hunk against `approved/install_fe` and the rule (a-g) it follows, the list of files
copied unchanged, and the output of a normalization check like the earlier one (map the new names back and diff). Offline tests:
`bash -n`, Python compile checks, and small cases for the new refusals (an unknown FastEval50K.cs or FastPass50K.cs hash, a
FastFunded50K.cs other than NEW, a DEMO.* file in the FastFunded50K folder, a comparison difference, a missing completion line, a
`Reused funded FPX` line). End your final message with "IMPLEMENTED" or "NOT COMPLETE".
