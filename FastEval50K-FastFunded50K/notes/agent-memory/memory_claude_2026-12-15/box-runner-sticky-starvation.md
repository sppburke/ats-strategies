---
name: box-runner-sticky-starvation
description: "a7-max par_runner can starve front-of-queue jobs for hours: windows stick to their last class within a 160-job lookahead and memory limits concurrent optimizations; use priority-only queues for critical work"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-11T17:03:57.575Z
---

2026-12-11 (per-future study): 92 Eurex PF optimizations at the front of the box queue did not start for 1.5 h (09:31 to
11:03) while dated optimizations behind them ran. Read-only checks showed why (`runner_fast/box/par_runner.py`):
`choose()` returns the first job of the class a free window ran last if one lies within the first `LOOKAHEAD = 160` to-do
jobs ("a window stays with the class it worked on last"); "two runs of one class never overlap"; and `room_for()` lets a
second optimization start only with load + size <= 5e8 and `free_gb() > 3.5`, where free_gb is min(free RAM, free commit).
NinjaTrader (up since 12-09 20:30) held ~19 GB private, commit free swung 1.1-7.9 GB, so starts were scarce and always
went to a window sticky to a dated class. No markers, lost or .err folders were involved; the runner logs nothing about it.

**Why:** "put it first in the queue" does not mean "runs next" on this runner; the critical path (Stage 2a, Stage 3)
can silently wait behind a large low-priority block.

**How to apply:** for critical-path jobs, promote a queue that holds only them (plus backtests), and restore the full
queue once they are done (before any session that copies `results/current_queue`). After promoting priority work, check
within ~10 min that it actually started (`C:\ats\results\_progress.json` "running", `_runner.log`). Related:
[[box-never-idle]], [[per-future-optimization-50m]].
