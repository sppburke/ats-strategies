---
name: transient-timers-vanish-on-stop
description: "ats-* timers made with systemd-run are transient; `systemctl --user stop` deletes them, so \"start it again\" fails; recreate with the original command (ats-buildsnap's is recorded here)"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-18T00:37:05.377Z
---

The project's `ats-*` timers (ats-buildsnap, ats-boxctl, ats-wake-*, ats-cal-morning ...) are transient units created with `systemd-run`. Stopping one removes it: on 2026-12-17 the calibration plan said "stop ats-buildsnap.timer before B0, `systemctl --user start` it after B6", and the start failed with "Unit ats-buildsnap.timer not found".

**Why:** transient units live only until stopped (or a reboot); nothing on disk recreates them, and the creation command was only in a session transcript.

**How to apply:** before stopping a transient timer for a quiet hour, record its exact `systemd-run` command; to bring it back, rerun that command (never plan on `systemctl start`). Check afterwards with `systemctl --user list-timers <name>.timer`. ats-buildsnap (lib/build_snap.sh, read-only box snapshot every 30 min):

`W=/mnt/data/ats-strategies-backtests/2026-12-08-per-future; systemd-run --user --unit=ats-buildsnap --on-calendar='*:05,35' --timer-property=Persistent=false --working-directory=$W /usr/bin/bash $W/lib/build_snap.sh`

Related: [[reboot-helper-restore]], [[session-crons-survive-resume]].
