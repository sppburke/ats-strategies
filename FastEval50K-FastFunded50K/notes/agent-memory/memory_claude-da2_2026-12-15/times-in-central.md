---
name: times-in-central
description: "the owner wants every time in Central (CT) - ETAs, report times, and NinjaTrader's platform clock"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 009b0163-9357-4af0-9f3b-29d56c30b290
  modified: 2026-11-18T05:21:41.841Z
---

All times should be in CT (the owner, 2026-11-17: "all time should be in CT").

**Why:** he works on Central time; switching a7-max's NinjaTrader to Eastern to match the author's 2021-2024 backtests was not what he wanted.

**How to apply:**
- Label ETAs and timestamps "CT".
- Keep NinjaTrader on Central. Where the author's settings are Eastern clock times, convert them one hour earlier (the author's own rule for Strategy 120: 8:30 CT = 9:30 ET), and use Central copies for hard-coded clock or weekday rules.
- In reports, quote the author's ET wording exactly but add the CT equivalent.

See [[ats-ninjatrader-backtests]].
