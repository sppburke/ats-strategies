---
name: clean-up-after-yourself
description: "Owner rule (16 Dec 2026): constantly clean up after yourself; delete disposable scratch, test and review copies as soon as their results are recorded; the root drive filled to 94% with 188 GB of one session's scratchpad"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-17T01:28:31.839Z
---

Owner, 16 Dec 2026 ~19:30 CT: "be sure to be constantly cleaning up after yourself, put that in your memory" (after "clean up anything
else that you don't need which is part of your project"). That evening the root drive (/) was at 91-94% because this session's
scratchpad held 188 GB of review packs, agent lanes and study-data copies from 10-12 Dec; clearing it (records archived first) freed
195.8 GB.

**Why:** / is the small drive (916 GB, shared by every session and the system); /mnt/data has the space. Leftover working copies
silently fill / and can stop every session on the machine.

**How to apply:**
- Clean up as part of finishing each step, not at the end of the project: once a review, test run, compile or agent round has its
  result recorded (LOG.md, reports/, the state doc), delete its temporary copies at once (sandbox test copies like `bot/t_*`, review-pack
  copies in the scratchpad, lane working folders, built repo folders after the push, diagnostic one-offs).
- Put large working data on /mnt/data (e.g. under the project folder), not in the /tmp scratchpad; give agents work folders there.
- Before deleting: check no process, systemd unit, timer or cron uses the path, no plan/runbook/script in use refers to it, and copy
  any result found only there (notes, RESULT/REVIEW files, agent stdout, small logs) to
  /mnt/data/ats-strategies-backtests/scratch_archive/ (README there describes the 16 Dec archive).
- Check `du -sh` of the scratchpad and `df -h /` at each milestone (and at the morning check); keep the scratchpad small.
- Never delete another session's scratchpad unless it is clearly this project's and inactive (no process, no recent writes); the live
  ones are not ours to touch. Keep the backups made before edits (`*.before_*`) and the reviewed copies (`review_*`): they are records.

Related: [[shared-notes-any-agent]], [[box-never-idle]].
