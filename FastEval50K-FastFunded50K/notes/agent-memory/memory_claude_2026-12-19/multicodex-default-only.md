---
name: multicodex-default-only
description: "Owner 2026-12-17: sub-agents only via multicodex (Codex) on its launcher defaults; never agy Neon xhigh, never a -m or effort override"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-19T17:23:56.047Z
---

Owner, 17 Dec 2026 ~13:08 CT: "make sure to not usage agy neon xhigh anymore for sub agents and that you only use the default
multicodex sub agent now going forward". This replaces the 16 Dec second lane ("you may also add another sub agent of agy Neon
xhigh") and the 11/13 Dec "astra 6.3 ultra" pin. It is the second time the owner has stopped agy (13 Dec ~17:27: "do not use agy
neon xhigh anymore"; re-allowed 16 Dec), so never bring agy back without a new explicit request from the owner.

**Why:** delegated work belongs on the multicodex defaults. Per the global CLAUDE.md, DEFAULT_MODEL and DEFAULT_EFFORT in
~/.local/bin/multicodex are the only place the model or effort is set.

**How to apply:**
- Start sub-agents only through the Codex lanes in 2026-12-08-per-future/lib: `agent_run_one_bw.sh` and `agent_run_par_bw.sh` (the
  plain `agent_run_one.sh`/`agent_run_par.sh` too). Since 17 Dec they pass no -m and no effort. Shown on a stub: the launcher adds
  -m, effort, service tier and the nested-subagent model/effort, with nothing overriding them.
- Accounts: da/da2 by default (owner 16 Dec: "No, use da and da2 only"). When both were near their weekly limit (19 Dec: da 96%,
  da2 100% until Mon 21 Dec ~19:22 CT), the owner answered "multicodex works now, just do the work" (decision 42). So a lane may
  name another profile with headroom (`systemd-run ... --setenv=AGENT_PROFILE=da4 ...`; the launcher accepts da..da5 when named).
  With no profile named it still picks only da/da2 under 95%. Check `multicodex monitor doctor` before each launch. The weekly
  reset time is in a profile's latest Codex session rollout (`rate_limits.primary.resets_at`).
- `lib/agy_run_one.sh` now refuses at once with exit 4 (backup `.before_retire_1217`). Do not rerun the finished 16 Dec agy chains in
  bot/ (chain_ff4, agy_chain_ff, chain_livehost, ...).
- agy sessions open in terminal tabs are interactive, not lanes: leave them alone.

Related: [[avoid-review-churn]], [[stale-automount-sandbox]], [[codex-readonly-prompt-wording]], [[fast-pass-50k-takeover]].
