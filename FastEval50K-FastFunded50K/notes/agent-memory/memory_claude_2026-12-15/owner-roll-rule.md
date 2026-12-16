---
name: owner-roll-rule
description: "Owner's standing rule since 2026-12-07: futures contracts roll on NinjaTrader's rollover-table date, not CME's Thursday convention"
metadata:
  node_type: memory
  type: user
  originSessionId: f4b160ba-6738-4718-a2c0-255acd4f7058
  modified: 2026-12-08T01:06:46.014Z
---

The owner's standing rule (stated in the OrderFlox handoff note of 2026-12-07, `/mnt/data/orderflox-research/handoff/PROMPT_prop_agent_redo.md`, fact 9): every futures roll happens on NinjaTrader's rollover-table date, not on CME's Thursday convention. For NQ and ES DEC26 to MAR27 that is Monday 2026-12-14; a NinjaTrader rollover table saved on 2026-12-05 (`/mnt/data/ats-strategies-backtests/2026-12-03-regime-research/fwd/preflight_1205/nt_rollovers_all_1205.txt`) gives the same date for MNQ and MES.

**Why:** the owner set it as a rule for all plans; the handoff said it applies to the prop-firm plan's MNQ roll too.

**How to apply:** in any plan or instruction that involves a roll, give NinjaTrader's rollover date and tell the reader to confirm it in NinjaTrader's own table; do not use the CME Thursday convention. Related: [[prop-firm-plan-2026-12-02]].
