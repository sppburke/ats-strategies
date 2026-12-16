---
name: overnight-ninjatrader-run
description: Overnight 2026-11-16→17 NinjaTrader backtest run on a7-max; finished 07:40 CT, GNOME settings on quantum already restored
metadata:
  node_type: memory
  type: project
  originSessionId: 009b0163-9357-4af0-9f3b-29d56c30b290
  modified: 2026-11-17T13:40:38.790Z
---

On 2026-11-16 (~22:00 CT) the owner authorized an overnight run: verify the ATS license key on every licensed build, backtest every ATS strategy in NinjaTrader's Strategy Analyzer on a7-max, compare with what the posts claim, find each strategy's best instruments, and build the best risk-adjusted portfolio with one strategy per instrument. All runs finished 2026-11-17 07:40 CT; the report is described in [[ats-ninjatrader-backtests]].

**Done:** the GNOME settings on quantum that were changed for the night (idle suspend, idle blank, lock) were restored on 2026-11-17 ~07:42 to the values saved in `~/.config/ats/gnome-settings-before-overnight.txt`; the RDP window to a7-max was closed and the backtest runner stopped (NinjaTrader left open in codexops's session).

**Still on a7-max:** the license key file `C:\ats\secret\license-key` (the owner was told to delete it when no longer wanted); the 55 contract-patched strategy files (originals in `C:\ats\backup_cs_contract`).

a7-max access: `ssh -6 -i ~/.ssh/id_ed25519_codex_nt8_windows -o UserKnownHostsFile=~/.ssh/known_hosts_a7_max codexops@a7-max`; the codexops password was set to never expire that night (it had expired 2026-10-10). Credentials live only in `~/.config/ats/` (license-key, ninjatrader-login.json, a7-max-windows-login.json); never print them.
