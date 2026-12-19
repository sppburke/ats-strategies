---
name: nt-memory-restart
description: "a7-max runner runs one optimization at a time when NinjaTrader's private memory leaves <3.5 GB commit free; an attended NT restart (nt_exit.py + lib/nt_recover.sh) fixed it on 2026-12-11"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-11T23:50:51.879Z
---

2026-12-11 17:0x (per-future study): the box ran ~2 jobs/min with 8 windows open. Causes, read from
`runner_fast/box/par_runner.py`: `room_for()` lets a second *optimization* start only when `free_gb()` (min of free
RAM and free commit) > 3.5 GB; backtests are not gated; window set-up is serialized (~4 s same class, ~20 s other
class). NinjaTrader up since 12-09 20:30 held 15.8 GB private; commit limit 29.7 GB (RAM 27.8 + 2 GB system-managed
pagefile) left 0.7 GB free. Check with Win32_OperatingSystem FreeVirtualMemory and Get-Process NinjaTrader
PrivateMemorySize64.

Owner decision that evening (AskUserQuestion, for that occasion only): "Restart at next gap (Recommended)". Done with
`results/nt_restart_1211.sh` in the study folder: pause ats-boxctl.timer, stop runner (stop_runner file), exit NT via
`a7/win/nt_exit.py` (answers "continue without saving" workspace prompt), then `lib/nt_recover.sh` (first live run,
worked: restore.sh login/Simulation/paper chart, forward repair, runner start). 17:33 -> 17:40; afterwards NT 1.6 GB,
15.5 GB commit free, several optimizations at once; DLL unchanged (capture). nt_recover writes an "ntcrash" finding
that wakes the session waiter: move it to findings/handled/.

**Why:** the gate silently throttles the box; a restart is a box-level action that touches the paper and forward-test
charts.
**How to apply:** when optimizations run one at a time, check free commit first; propose a restart at a queue gap with
options (markets closed = no capture at stake), do not restart unasked. Related: [[box-never-idle]],
[[box-runner-sticky-starvation]], [[ask-with-options]].
