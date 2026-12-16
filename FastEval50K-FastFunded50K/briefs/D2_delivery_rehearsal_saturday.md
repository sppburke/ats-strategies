# D2: rehearse Saturday's delivery chain, including the new classes and the branch commit (scratch only)

Work only in your current directory (scratch). Nothing you do may write to the study folder, the three strategy
repositories or the NinjaTrader box: no network, no ssh, no git push, no commits outside your own scratch clones.
Reading anything is fine.

## Context

Study folder W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future (PLAN.md: Stage 1 screen, Stage 2 optimize the
best classes per future, Stage 3 finalists = one-contract native backtests of each future's top 3, Stage 4 basket for
$50M). Delivery is Saturday 2026-12-12 about noon. Wednesday's rehearsal D1 (prompts/D1_delivery_rehearsal.md, result
prompts/RESULT_D1_delivery_rehearsal.md, its workspace /tmp/claude-1000/s/991184597325/scratchpad/rehearsal_d1 with a
10 GB mirror you may READ and reuse in place) ran the chain on Stage 2 data and passed downstream of finalist
selection. Since then:

- Tonight (2026-12-11, 15:30-16:45 CT) the install of six new published-rule classes runs: Strategy182PortfolioAcceleration,
  Strategy184PortfolioMomentum8, Strategy185PortfolioMomentum36, Strategy223WednesdayShort, Strategy287AdaptiveCrude,
  Strategy292ConfirmedFlow (ATS repo, folder independent-strategies/published-rules/, plus the updated
  independent-strategies/Strategy210AIndep.cs that 292 depends on). Reviewed bundle: W/newclasses_1211.r21 (RUNBOOK.md,
  install_sources/ with SHA256SUMS, ports/ats/*.json, source_sets.json, patches/study_lib.diff). During the install the
  study library is patched: Saturday's library = W/lib as it is now + `patch -p1 --fuzz=0 -i
  W/newclasses_1211.r21/patches/study_lib.diff`. Build your mirror library exactly that way.
- W/lib/basket.py and basket_report.py were changed today (K2, owner decision): each pair is filled to its capacity
  while the others keep growing; the report states the capacity limit and adds a full-$50M reference table.
- The owner decided (2026-12-11): the 8 reviewed source files (already written byte-exact into the working tree of
  /mnt/data/ats-strategies at 09:17:15, which is on branch main with another agent's unrelated uncommitted archive work)
  are committed on branch per-future-optimization on Saturday with the delivery; push only with the owner's OK. The
  emitter (W/lib/emit_versions.py, RepositorySources) requires each emitted class's source bytes to be present in the
  approved per-future-optimization tree AND equal to the research working tree. The commit must therefore be made
  without switching or disturbing the research checkout's main working tree: the plan is a separate `git worktree` of
  per-future-optimization (or an equivalent plumbing commit).

## Do

1. Mirror: reuse D1's mirror where it is still valid, refreshing from W what changed (lib as above, reports, queues,
   finals inputs); copies of the three repositories (`git clone --local --no-hardlinks` of /mnt/data/ats-strategies,
   /mnt/data/ninja-bot, /mnt/data/orderflox-strategies with branch per-future-optimization). For the ats copy, reproduce
   the real situation: a working tree on main whose eight files hold the reviewed bytes (copy them from
   W/newclasses_1211.r21/install_sources to the paths in source_sets.json and the port specs) while
   per-future-optimization lacks them.
2. Branch commit rehearsal: in the ats copy, add a worktree of per-future-optimization in a separate folder, copy the
   eight reviewed files into it, commit, and show that the research copy's main working tree, index and HEAD are
   untouched. Then run the emitter's branch check (RepositorySources / research_source_hashes as emit_versions.py uses
   them, pointed at the copy) for the six new classes and for 210A. Write the exact command sequence that worked as
   `saturday-commit.sh` (parameterized by repository path; the real run will be by the operator).
3. Emission of the new classes: emit (to the repository copies) a per-future version of each of the six new classes on
   two futures each (e.g. NQ and ZN), using settings from their Stage 1 grids (W/newclasses_1211.r21/queues/
   stage1_published_ready.json) as stand-in winners, through the same code path Saturday will use. Report what the
   emitter writes for the fixed parameters, especially InputCsvPath (C:\ats\inputs\published-rules\*.csv is a box path):
   is the delivered version usable by a reader, do the CSV inputs need to ship with the repository, and what does the
   bundle's RUNBOOK say about emitted examples. Compile-check every emitted C# file as D1 did (.NET 8 SDK at
   ~/.dotnet-sdk/dotnet, DOTNET_CLI_HOME in scratch; only syntax errors count).
4. Rerun D1's chain end to end with Saturday's library: provisional finals (as D1, Stage 2 winners where Stage 3 is not
   available; say exactly what you stubbed), basket_report.py / basket.py with AUM 50,000,000 (new sizing), emission
   for the winners, repo_record.py for the PER-FUTURE-OPTIMIZATION.md records and README pointers in all three copies.
   Check that the strategy-to-future mapping is prominent in each README and that every required statistic is present
   for every pair and for the basket.
5. Time each step and give the total, so Saturday's morning schedule can be planned.

## Result

Plain and short: what ran end to end; every failure with file:line, input and error, and a minimal fix as a patch in
your working directory (d2-*.patch, applicable with `patch -p1` from the study folder) or the missing data; the verified
`saturday-commit.sh`; the InputCsvPath finding and a recommendation; provisional basket headline (marked provisional);
timings; what you stubbed and could not test.
