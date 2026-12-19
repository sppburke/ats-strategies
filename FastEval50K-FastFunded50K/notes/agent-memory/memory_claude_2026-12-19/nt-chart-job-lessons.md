---
name: nt-chart-job-lessons
description: "Lessons from chart UI jobs on a7-max NinjaTrader 8.1.9.1 (bar spacing, stale dialogs, masks, readiness), learned 2026-12-09"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-09T16:20:06.805Z
---

Learned on 2026-12-09 while building the open Market Profile smoke test (orderflox-research tools/rework/jobs_1208/ofx_mp_smoke.py, notes ofx_mp_smoke.md):

- Chart Properties in NinjaTrader 8.1.9.1 has **no bar-distance editor** (111 editors, none for it). The copied `set_bar_distance` helper never worked. To change bar spacing, press NinjaTrader's own Ctrl+Up / Ctrl+Down keys after one click in the chart. Each Ctrl+Up makes the spacing about 0.9× the previous one; 13 presses show about 27 hours of 3-minute bars.
- NinjaTrader can leave a stale "Error" dialog in the middle of the codexops desktop, for example after an unhandled exception in its own UI code during Analyzer runs (trace file). Make the chart topmost while capturing a picture. Before any click, check that the click point really belongs to the chart (WindowFromPoint). Never send a blind ESC: on 2026-12-09 one closed such a dialog.
- The black label band (the license-key mask) also hides the open indicators' status line, which they centre at the top of the chart panel. Use the mask only when a keyed vendor indicator is on the chart.
- After changing an indicator's settings, wait until the indicator is back before taking a picture. For the open Market Profile, its "OrderFloxProfile" toolbar button goes away and comes back, about 35 s with 3 days of Tick Replay.
- Check which source version is actually installed (hash of bin\Custom file) before reading code to explain behaviour. On 2026-12-09 the box ran round 3, not round 4.

Related: [[da2-session-notes]], [[per-future-optimization-50m]]
- A cut-down copy of a Control Center grid reader must keep the reader's window setup (fp_5_*: enlarge to 1900x950, set_focus, scan, restore in finally). Without it the Strategies grid realizes ~3 rows and the 5% pages stop overlapping (archive tool, 16 Dec 18:38). Stub-grid offline tests cannot catch this: run a read-only diagnostic job on the box first.
