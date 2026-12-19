---
name: da2-session-notes
description: "The OrderFlox replication/optimization and the regime paper/forward tests were run from account da2 (session 009b0163); their detailed notes live in da2's memory folder, and a session on this account took over the remaining dated work on 2026-12-08"
metadata:
  node_type: memory
  type: project
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-08T21:07:44.243Z
---

The long da2 session `009b0163-9357-4af0-9f3b-29d56c30b290` (transcript `~/.claude-da2/projects/-mnt-data-ats-strategies/009b0163-….jsonl`, 800 MB, read with a streaming script, never whole) ran out of weekly usage on 2026-12-08. Its detailed notes stay in `/home/<user>/.claude-da2/projects/-mnt-data-ats-strategies/memory/`: `orderflox-replication.md` (OrderFlox open versions, optimization, tools, Playback, install procedure, lessons), `regime-allweather-research.md` (paper test and forward labels on a7-max, timers, rolls), `futures-rollover-official-date.md` (same rule as [[owner-roll-rule]]), `ask-with-options.md`, `work-style-parallel-and-data.md`, `times-in-central.md`. Read the relevant one before touching that work, and update it there.

On 2026-12-08 the owner asked a session on this account to "complete the work that is left to be done". Remaining dated work and its scripts:
- Tue 2026-12-08 16:00 CT tools install (`/mnt/data/orderflox-research/opt/box/install_1208.sh close|install|restore`, run from a copy), pictures from 17:15.
- Sat 2026-12-12 10:22 CT Playback pass 3, twelve rows incl. the owner's cap-one VORB pair (`/mnt/data/orderflox-research/playback/ofxpb3.sh`, PLAYBACK.md "Pass 3").
- Mon 2026-12-14 checks of the forward roll (00:20) and paper roll (08:40) to MAR27; before 2027-03-05 the JUN27 roll dates.
- Market-profile fixes of the nine non-default-mode findings (`/mnt/data/orderflox-research/tools/rework/marketprofile_r4/`): five Codex passes with four independent reviews, frozen 2026-12-08 as `final/` (sha256 59a8281d…, offline compile 0 errors); install Wed 2026-12-09 16:00 CT with `/mnt/data/orderflox-research/opt/box/install_1209.sh`, which since 2026-12-08 evening installs `final_1209/` (sha256 67e869d5…: final + the previous day's POC line), then vendor pictures and non-default smoke tests. The capital ladder is in the optimized README (uncommitted until the owner approves).

Watcher of the remaining work (owner, 2026-12-08: "set a watcher for remaining work"): systemd user service `ats-watch.service` runs `/mnt/data/orderflox-research/box/watch/ats_watch.py` until 2027-03-06. It replaced `alert_watch.sh`, whose background shell Claude Code kept stopping when memory ran short. Every 60 s it checks the 8 ATS timers' jobs and the RDP keeper: alerts, status lines, failed, hung or missing runs, timer and schedule changes, and the March rollover date for ES and NQ. Each problem becomes `findings/FINDING_*`; move it to `findings/handled/` once reported. The session side is `wait_finding.sh` (run from a copy `.wait_finding_run.sh`) plus daily pickup crons at 08:41 and 18:13. Stop it with `systemctl --user disable --now ats-watch.service`. Tests: `/mnt/data/orderflox-research/box/watch/tests/test_watch.py` and `test_watch2.py` (54 + 9 checks, fake systemctl and clock); first version kept as `ats_watch.v1.py`.

The schedule lives only in the running session (CronCreate): after a restart, recreate it from these notes. The scripts use the old /tmp scratchpad; a lasting copy of its `a7/` and `ofx/` is `/mnt/data/orderflox-research/scratch-009b0163-backup`.

**Why:** a later session on this account would otherwise not know this work exists or where its notes are.

**How to apply:** for anything about OrderFlox, the NinjaTrader box a7-max, the paper test or the forward labels, start from the da2 notes above, then check the current state (timers, STATUS logs, repo HEAD) before acting. Related: [[prop-firm-plan-2026-12-02]], [[backtest-data-locations]].

**Update 2026-12-15 ~22:45:** the owner no longer uses the claude-da2 account for this work. Its notes for this project are copied
verbatim (frozen) to /mnt/data/ats-strategies-backtests/NOTES/archive/memory_claude-da2_2026-12-15/; read them there. The old /tmp
scratchpad paths are now links recreated at boot and hourly by ats-tmp-links.timer (box/tmp_links.sh); neutral helper aliases:
/mnt/data/orderflox-research/box/a7 and box/ofx. See [[shared-notes-any-agent]].
