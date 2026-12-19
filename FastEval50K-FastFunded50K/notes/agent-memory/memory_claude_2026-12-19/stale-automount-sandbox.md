---
name: stale-automount-sandbox
description: bwrap --ro-bind / / (Codex sandbox, agy lane, test sandboxes) fails while the disconnected "Elements" drive's fstab automount is stale; use explicit-bind wrappers
metadata:
  type: project
---

Since 16 Dec 2026 (~17:50 CT, and for every Codex run from ~20:30), any sandbox that binds the whole root (`bwrap --ro-bind / /`)
fails with `Can't bind mount /oldroot/ ... remount "/newroot/media/<user>/Elements": No such device`: /etc/fstab automounts the
owner's external NTFS drive "Elements" (x-systemd.automount, nofail) and the drive is disconnected. It hits Codex's own
workspace sandbox, agy's lane and ad-hoc test sandboxes alike.

**Why:** a broken sandbox makes agents report NOT COMPLETE with no changes (I159/I160 on 16 Dec), which looks like an agent failure.

**How to apply:** use explicit read-only binds (/usr + symlinks, /etc, /home, /mnt/data, /opt, /var, /run, /sys, --dev, --proc,
--tmpfs /tmp) instead of `--ro-bind / /`: `lib/agy_run_one.sh` (fixed 16 Dec), `lib/agent_run_par_bw.sh` and
`lib/agent_run_one_bw.sh` (Codex nested inside an outer bwrap; writable: work folder, reports/, ~/.codex-<profile>,
~/multicodex). The cause goes away when the owner runs `sudo systemctl stop media-<user>-Elements.automount` (agents have no sudo)
or reconnects the drive. The agy lane was retired on 17 Dec (owner): Codex lanes only. Related: [[multicodex-default-only]].

16 Dec ~20:42: the owner ran the sudo stop; the automount is inactive until the next boot (it returns while the drive stays disconnected).
