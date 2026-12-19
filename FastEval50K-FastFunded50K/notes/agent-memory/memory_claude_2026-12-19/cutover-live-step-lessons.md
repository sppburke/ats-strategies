---
name: cutover-live-step-lessons
description: "Box cutover scripts fail on steps never executed live (2026-12-10: trace file name, unzip rc 1); dry-run every remaining step on real artifacts and pre-decide approval with the owner"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-11T03:50:09.139Z
---

On 2026-12-10 the reviewed Eurex release session failed twice on steps no review could exercise without live data:
(1) the FGBL trace is named `Name + "_" + Instrument.FullName`, which NinjaTrader reports as `FGBL MAR27`, not the
queue's `FGBL 03-27`; (2) the box's `Compress-Archive` zip uses backslash paths, so `unzip` returns 1 (warning) even
though extraction is complete, which stops a `set -e` script. Each stop cost a drain and a manual handoff.

**Why:** reviews (R19-R21) checked logic against specs and synthetic data; only real box artifacts reveal naming and
tool-exit conventions.

**How to apply:** as soon as a session's first real artifacts exist (or after a failed attempt), run every remaining
step offline on them before re-running: the trace check, unzip, listings, manifests, and the migration's own verify
functions in a library mirror (set each mirrored module's WORK to the study folder). Run box-side helpers read-only
first (e.g. the trace lookup .ps1). When a pre-committed approval threshold turns out miscalibrated on real data, do not
waive it yourself: ask the owner with the evidence (they waived the FGBS gap limit at 21:10). Related: [[box-never-idle]],
[[nt-chart-job-lessons]], [[ask-with-options]].

2026-12-11: the a7-max Windows clock is NOT synced (w32tm "Source: Local CMOS Clock", "Last Successful Sync Time:
unspecified"; configured for time.windows.com, MaxAllowedPhaseOffset 1 so a resync would step the clock) and ran +2.0 to
+2.5 s ahead of this NTP-synced machine. Any box step gated on the exact Windows second (bounded F5) must measure the
offset first: `results/box_clock_1211.sh` (causal bounds from PowerShell process start/read times, 3 readbacks). The
owner chose to allow a measured offset (refuse beyond +-5 s or >1 s from +2.2 s) rather than resync the box mid-session.
Also: a shell function under `set -e` without `set -E` exits inside the function on failure, skipping the caller's ERR
trap; end helper functions with `|| return 1`.
Update 2026-12-11 15:1x: Windows Time on a7-max synced with time.windows.com at 11:03:11 (stepped -2.138 s; offset since then +0.25..+0.6 s); the owner then chose 'Accept synced clock': refuse beyond +-1 s. A clock check anchored to a measured offset breaks when the clock gets fixed: anchor such checks to the reference clock, not to a past reading.
Technique, 2026-12-18 (FastEval50K v45 Friday sequence): the bot's kits resolve their own folder (`I=$(dirname $0)`,
`B=${I%/*}`, `Path(__file__).parent`), so a `cp -a` of the deployed kits into a scratch `bot/` rehearses state-changing
local steps for real (identity freeze, pin, `stage_fe.sh`) with every output kept in the copy, plus the read-only box
checks (A0a read, RETAINED_ACCOUNT reconcile, sealed recovery reader, row scans). Copy every kit a tool imports
(`recovery.py` loads install_fe + impl_recrec + impl_recswap: a missing one fails as ModuleNotFoundError, a rehearsal
artefact, not a real fault). The freeze leaves a read-only archive: `chmod u+w` the scratch dirs before `rm -rf`. Never
rehearse a step that writes to the box (record swap) this way. Afterwards check the deployed kits are unchanged.
