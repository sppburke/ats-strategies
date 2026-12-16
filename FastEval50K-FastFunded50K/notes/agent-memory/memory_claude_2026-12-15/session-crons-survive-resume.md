---
name: session-crons-survive-resume
description: "after this machine reboots and the session is resumed, session-only crons come back; run CronList before recreating any, or every job fires twice"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-10T15:52:29.687Z
---

On 2026-12-10 the machine died at 09:17 CT; after the resume I recreated all nine session crons from a restore list, but the
nine originals had come back with the session too, so every job (check-ins, the 15:23 cutover prep, Saturday's Playback
pass) was scheduled twice until I found it at 10:00 and deleted the older copies. /tmp, transient systemd timers and
background shells are lost on a reboot; session crons are not.

**Why:** a doubled one-shot job such as a cutover prep or a Playback pass would run two copies of the same box operation at once.

**How to apply:** after any reboot or resume, `CronList` first and recreate only what is missing; if duplicates exist,
keep the copy with the newest prompt (find it with the CronCreate calls in the session transcript) and delete the rest.
Related: [[box-never-idle]], [[da2-session-notes]].
