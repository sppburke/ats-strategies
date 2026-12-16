---
name: box-never-idle
description: "Owner's standing rule (2026-12-09): the a7-max box is the bottleneck; always maximize work running on it at any one time and never let it sit idle"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-10T14:48:59.049Z
---

The owner, 2026-12-09 12:4x CT: "we should always, always always be maximizing the amount of work being done at any one time on the box because it is a bottleneck, it can never be idle, save that as a rule".

**Why:** the NinjaTrader box (a7-max) is the only machine that can run the backtests, so every idle or under-used box minute delays every result. That day's audit found it stopped about 24% of the time and about 85% idle while running: the runner types each job's settings one window at a time, 16-27 s per job.

**How to apply:**
- Keep the box queue full and ahead of need. Queue the next stage the moment its inputs exist: Stage 2a per future when its field completes, PF jobs at the front as soon as they are released, finals and the holdout queued before the previous stage drains. Never let the queue run dry overnight.
- Use the smallest safe stop margins (decided: lead 10 min / free 15 min). End holds the moment their job is done. Never extend a hold beyond its job; my 2026-12-09 morning extension wasted about 30 min.
- Put my own chart or UI jobs inside stops that already exist (guard windows, install holds), not new holds. Batch them, and run them fast.
- Keep pushing throughput: more work per set-up, less serial UI typing (the diff-typing runner chosen 2026-12-09), and a queue order that gives the runner many different strategy classes to overlap.
- At every check-in, confirm the box is busy (runners > 0, jobs finishing). If it is idle or stalled outside a guard or hold, fix that first.
- The owner's own guard windows (paper/forward tests, snapshots) and their holds stay unless they say otherwise. When removing one would gain box time, ask them, with the gain in box-hours.
- A live runner process is not proof of work. On 2026-12-09 NinjaTrader crashed at 20:01 (a WPF UI exception), and the runner then waited forever with "waiting for a window to become idle". The box sat idle for 27 minutes. At check-ins look at C:\ats\results\_progress.json (its time), the tail of _runner.out and box CPU, not only the runner count. lib/boxctl.sh now probes NinjaTrader every 5 min and runs lib/nt_recover.sh (restore.sh, forward repair, runner start, and a finding that wakes the session).
- On 2026-12-10 the owner approved tightening the weekday morning guard to 06:25–06:45, 07:25–07:45 and 08:10–08:30 (it was 06:25–08:35). The guard windows live in both guard.sh and lib/boxctl.py windows(); change both together and run `boxctl.py --selftest`.
- The link to a7-max can drop to about 22 KB/s (seen on 2026-12-10). put.sh has a 120 s limit, so big queue uploads failed and the runner couldn't restart after a guard (box idle 08:31–08:46). lib/boxrun.sh now uploads gzip copies (about 17x smaller) and expands them on the box. Keep box queues compact: pending jobs only, no JSON indentation.
- During a manual NinjaTrader restore, set results/BOXCTL_OFF and C:\ats\PAUSE. Otherwise boxctl starts a runner while the chart jobs run; it did at 20:30.

- On 2026-12-10 10:4x the owner chose: (1) no box stops for the rollover snapshots (ats-fwd-rollwatch only copies NinjaTrader.sqlite and reads the copy), removed from guard.sh and boxctl.py SNAPSHOTS; (2) the weekday morning windows pause the runner (C:\ats\PAUSE via boxctl PAUSE decision, marker results/.boxctl_paused) instead of stopping it. The box runs near its ceiling (~3 small jobs/min, one-window-at-a-time set-up; CPU ~18% is normal for that); idle time comes from stops, so question every guard window by what its job really touches.

Related: [[per-future-optimization-50m]], [[ask-with-options]], [[nt-chart-job-lessons]]

2026-12-12 lesson: an AskUserQuestion blocks this session until the owner answers (asked 00:5x, answered ~08:2x); the probes finished at 01:32 and the box idled about 7 hours because the next step waited on the session. Before asking anything, chain every box step that does not depend on the answer in a systemd unit (collect, score, rank, build and promote the next queue), or ask only when nothing box-related is pending.
