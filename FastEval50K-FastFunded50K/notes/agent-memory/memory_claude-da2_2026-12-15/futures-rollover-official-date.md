---
name: futures-rollover-official-date
description: "Owner's standing rule (2026-12-07): every futures contract roll (equity index now, commodities if added) happens on the official rollover date"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 009b0163-9357-4af0-9f3b-29d56c30b290
  modified: 2026-12-07T23:51:19.777Z
---

Owner's words (2026-12-07 ~17:50 CT, while the ES/NQ DEC26 -> MAR27 roll was being scheduled): "keep a note somewhere that
you will read it that all rollover dates for all futures (and if we expand into commodities as well) should happen on the
official rollover date".

**Why:** a roll timed by convenience (after a label, inside a guard window, "when the machine is free") is a different
trade and data history from the one tested; the owner wants one rule for every market.

**How to apply:** for every chart, strategy, capture, paper or live test that holds a futures contract, plan the switch to
the next contract on the official rollover date for that contract, and say which date source that is. Before scheduling
any roll, check the date in the source the owner confirmed. For ES/NQ DEC26 the two candidate sources differed: CME's
convention (Thursday eight days before expiration: Thu 2026-12-10) and NinjaTrader's rollover table (Mon 2026-12-14),
which its merged back-adjusted history follows (forward test amendment A1, `R0/fwd/FWD2/AMENDMENTS.md`). **Confirmed 2026-12-07 ~17:55 CT (AskUserQuestion): "NinjaTrader's date"** = the date in NinjaTrader's rollover table for that contract (Control Center > Tools > Instruments; read it on the test machine, e.g. `R0/fwd/win/nt_rollovers_all.py`), which NinjaTrader's merged, back-adjusted charts and strategies follow. Not CME's Thursday convention. Commodities roll on different conventions (first notice
or last trading day): look the official date up per contract, never assume the equity-index rule.

Related: [[regime-allweather-research]] (forward-label and paper rolls), [[orderflox-replication]], [[ats-ninjatrader-backtests]].
