# Shared notes for every agent working on the owner's trading projects

Account-independent on purpose (owner, 15 Dec 2026 ~22:35: "make sure that whatever you do it is accessible to any agent and not
tied to 1"). Any agent, on any account, starts here; nothing needed for the work lives only in one account's memory, one session's
scratch folder or one session's schedule. This folder is local (not in git); its state document, the agents' notes and the work itself are
copied into the folder `FastEval50K-FastFunded50K/` of all three repositories (owner, 15 Dec ~23:00) with `build_repo_folder.sh`.

| File | What |
|---|---|
| `PROP_FIRM_STRATEGY_MAP.md` | **Master Prop Firm → Algorithm Mapping:** exact table mapping LucidPro, BoxcarPrime, MFFU Rapid EOD, FundedNext, and Tradeify to their exact NinjaTrader 8 strategy class, SHA-256 hash, C# namespace, state folder, parameter overrides, Fleet v2 alias prefix, and pre-live qualification gates. |
| `FASTEVAL50K_STATE.md` (link `FASTPASS50K_STATE.md`) | FastEval50K (formerly FastPass50K) / FastFunded50K: goal, the owner's decisions, builds, reviews, Wednesday's plan, the calibration's preconditions, what runs, where everything is, the rules. Kept current. |
| `archive/memory_claude-da2_2026-12-15/` | Verbatim copy of the claude-da2 account's notes for this project (that account is no longer used; frozen). Covers FastPass50K up to 15 Dec 20:41, OrderFlox and NinjaBot replication, the regime research, the per-future study, catalogues, work style. |
| `HANDOVER_1219.md` | **Start here if you are taking over (19 Dec 2026):** the full handover of the FastEval50K/FastFunded50K work: state, what was stopped, open work in order with exact commands, the timeline to the holidays, the owner's decisions, rules, pitfalls. |
| `HANDOVER_1219_check.md` | The independent check of that handover: 63 runbook details, 8 corrections, 13 unclear points, each with source lines. Corrections are applied in the handover; read the details with each day's runbook. |
| `archive/memory_claude_2026-12-15/` | Snapshot of the main account's notes for this project (15 Dec 22:40). |
| `archive/memory_claude_2026-12-19/` | Snapshot of the main account's notes at the 19 Dec handover (26 files; start with `MEMORY.md`, then `fast-pass-50k-takeover.md`). |
| `sunday_recheck_1220.sh` | Sunday 20 Dec 15:30 gate (record-recovery procedure 7.1-7.5 against the swap receipt), rehearsed 19 Dec. |

Shared infrastructure (all on this machine, usable by any agent):

- Study log, prompts, reports and the one-agent slot: `/mnt/data/ats-strategies-backtests/2026-12-08-per-future` (`LOG.md`,
  `prompts/`, `reports/`, `lib/agent_run_one.sh`, `lib/perfuture_wait.sh`).
- Chains and schedules run as systemd user services (lingering is on, so they run without a login or an agent):
  `systemctl --user list-units 'ats-*'`, `systemctl --user list-timers 'ats-*'`. Scheduled wake-ups for an agent are timers that
  run `/mnt/data/orderflox-research/box/wake.sh`, which writes a `FINDING_*_wake_*` file that the waiter reports.
- Box helpers: `/mnt/data/orderflox-research/box/a7` and `box/ofx`; the old `/tmp/claude-1000/-mnt-data-ats-strategies/009b0163-.../scratchpad`
  paths that many scripts use are links recreated at boot and hourly (`ats-tmp-links.timer`, `box/tmp_links.sh`).
- Offline test kits: `/mnt/data/ats-strategies-backtests/2026-12-14-fast-pass/bot/tests_harness` (README there).
