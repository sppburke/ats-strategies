The scratch rehearsal passed from provisional finals through $50M sizing, C# emission, and repository records. All **30 emitted C# files** passed the .NET 8 Roslyn syntax check: 18 provisional winners and 12 new-class NQ/ZN stand-ins. The README mappings are near the top in ATS, NinjaBot, and OrderFlox, with 14, 1, and 3 strategies respectively. All basket statistics and all available pair statistics were present. [Record checks](/tmp/claude-1000/s/991184597325/scratchpad/rehearsal_d2/delivery-checks.json)

**Branch commit.** [saturday-commit.sh](/tmp/claude-1000/s/991184597325/scratchpad/rehearsal_d2/saturday-commit.sh) committed exactly the eight reviewed files to scratch `per-future-optimization` at `2f713c9`. The emitter’s source checks passed for all six new classes and 210A. The research copy’s main HEAD, index, status, and file hashes matched before and after. All writes stayed in scratch.

**CSV delivery.** The emitter writes `C:\ats\inputs\published-rules\seven_hourly.csv` for 182, 184, and 185, and `C:\ats\inputs\published-rules\cl_example_hourly.csv` for 287. It preserves one-contract defaults, 223’s Wednesday enum, and the fixed settings for 287 and 292, including 292’s market-specific clocks and risk limits. The four CSV-fed classes need the exact inputs at runtime. Deliver the two verified CSVs and their checksums with the repository or as a companion release artifact, and tell readers to set `InputCsvPath` to their local absolute path. The [README patch](/tmp/claude-1000/s/991184597325/scratchpad/rehearsal_d2/d2-csv-input-note.patch) adds that instruction and names the required file beside each affected strategy. The bundle RUNBOOK calls its emitted examples syntax-test fixtures and says to keep the two runtime CSVs immutable through delivery. [Fixed settings](/tmp/claude-1000/s/991184597325/scratchpad/rehearsal_d2/smoke-results.json)

**Provisional $50M basket.** Seven selected pairs filled to capacity, using **19 contracts and $231,131.43**, with **$49,768,868.57** in cash. Annualized P&L was **$15,073**, return on AUM **0.0301%**, volatility **0.0169%**, Sharpe **1.79**, and maximum drawdown **$19,541**. The report includes the separate full-$50M reference table. [Basket report](/tmp/claude-1000/s/991184597325/scratchpad/rehearsal_d2/mirror/basket/basket_report.md)

**Missing inputs and rehearsal limits**

- `select_finals.py:1043` stopped on missing `queues/stage3.json`. I substituted the top eligible Stage 2 setting for 12 futures and Stage 1 settings for UB, ZC, FGBL, FGBM, FGBS, and FESX. Daily P&L and capacity came from collected data. All 18 planned Stage 3 jobs generated successfully.
- `emit_versions.py:283` raised `FileNotFoundError` for `finals/selection_manifest.json` through the basket, emitter, and record CLIs. I ran their production functions with provisional inputs and left the receipt gate intact. Native Stage 3 fills, qualification, walk-forward and holdout results, installation parity, and NinjaTrader compilation and runtime remain untested.
- `capacity.py:94,169` left FGBM and ZQ at zero capacity where execution-minute volume coverage was missing. FGBM had 26 affected orders at 16:00 CT, and ZQ had 18 across six minutes. The smoke harness also initially supplied a float margin and decimal-valued integer settings, rejected at `emit_versions.py:191` and `:1286`. Both fixture types were corrected in scratch.

| Step | Time |
|---|---:|
| Mirror and three clones, in parallel | 25.5s |
| ATS worktree commit and source checks | 36.4s |
| Branch exports | 19.7s |
| New-class emission and syntax checks | 20.8s |
| Provisional finals, Stage 3 job generation, source binding | 72.9s |
| Basket and report | 11.5s |
| Winner emission, records, verification, and syntax checks | 54.0s |
| **Total measured delivery steps** | **4m 01s** |

Elapsed scratch time through the final syntax check was **8m 05s**, including setup and retries. [Timing log](/tmp/claude-1000/s/991184597325/scratchpad/rehearsal_d2/timings.tsv)