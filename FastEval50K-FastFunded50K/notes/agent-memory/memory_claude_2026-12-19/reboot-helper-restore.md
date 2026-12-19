---
name: reboot-helper-restore
description: after a reboot wiped /tmp, helpers restored from the 12-07 scratch backup were older than the live copies; the 12-10 cutover install stopped twice on a stale ofx/dll.ps1
metadata:
  type: feedback
---

On 2026-12-10 this machine rebooted at 09:17 and /tmp (the da2 scratchpad with a7/ and ofx/ helpers) was lost; I
recreated it with symlinks to /mnt/data/orderflox-research/scratch-009b0163-backup (copied 12-07/12-08). Its ofx/dll.ps1
was the 12-05 version (one line: hash + DLL time), while install_1210.sh expected the newer two-line output (line 2 =
NinjaTrader start time) and a hash readable right after F5. The 16:00 install compiled fine but stopped at 16:02:08
("invalid compiled DLL SHA-256", hash taken while NinjaTrader still wrote the DLL) and again at 16:13:59 in restore
("NinjaTrader start time is unavailable"); the Eurex diagnostics missed their 16:16 gate and moved to an evening session.
dll.ps1 is fixed (retries the hash while locked, prints the start time on line 2).

**Why:** a stale helper only fails at the moment the reviewed procedure calls it, usually inside a time-boxed hold.

**How to apply:** after any reboot or helper restore, before a box procedure, run every helper the procedure calls once
(read-only ones such as dll.ps1, dll_sha_1210.ps1, runner_idle) and compare their output with what the calling script
parses; keep helpers in durable folders, not /tmp. Related: [[session-crons-survive-resume]], [[box-never-idle]].
