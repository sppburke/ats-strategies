---
name: shared-notes-any-agent
description: owner 2026-12-15: claude-da2 no longer used; everything must be accessible to any agent, not tied to one account/session; shared notes at /mnt/data/ats-strategies-backtests/NOTES
metadata:
  type: feedback
---

Owner, 2026-12-15 ~22:35 CT: "i won't be using claude-da2 again for this work. i'm currently using claude. so just make sure that
wahtever you do it is accessible to any agent and not tied to 1".

**Why:** the FastPass50K takeover needed da2's private memory and session scratch folders; the owner switches accounts and wants any
agent to be able to continue.

**How to apply:** keep the authoritative state in shared files, not in one account's memory: `/mnt/data/ats-strategies-backtests/NOTES/`
(README.md, FASTPASS50K_STATE.md, archive/ with da2's frozen notes); update FASTPASS50K_STATE.md at each milestone; memory entries
only point to it. Tools, tests and evidence go in the project folders, never only in a session scratchpad or /tmp (test kits:
bot/tests_harness; box helpers: /mnt/data/orderflox-research/box/a7, with the old /tmp paths recreated by ats-tmp-links.timer).
Schedules that must survive the session are systemd user timers (lingering is on); agent wake-ups use box/wake.sh FINDING files,
session crons are only a convenience. Related: [[fast-pass-50k-takeover]], [[reboot-helper-restore]], [[da2-session-notes]].

**Repos (owner 15 Dec ~23:00):** "all of this work does need to be saved into a repo so saving it into all 3 would be fine for now,
i'll consolidate later" + "call this new ultimate algo out, along with its purpose, in the README for each and have it stored in a
special folder". Done 23:0x: folder `FastEval50K-FastFunded50K/` + README section (markers fast50k-bots) in ats-strategies, ninja-bot,
orderflox-strategies (branch fast50k-bots, fast-forwarded into main, pushed). Refresh at milestones with
NOTES/build_repo_folder.sh then NOTES/save_to_repos.sh (refuses unless clean, on main, level with origin; never forces).
Note: `uv run ats verify` in /mnt/data/ats-strategies rewrites the tracked data/manifests/verify-report.json; a run without the
HAR files records a weaker secret check than the committed one, so restore that file (git checkout) unless the report is meant to
be committed (16 Dec 00:1x: it blocked the repo refresh until restored).
