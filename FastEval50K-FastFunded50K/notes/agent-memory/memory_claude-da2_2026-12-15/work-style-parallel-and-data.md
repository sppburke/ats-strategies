---
name: work-style-parallel-and-data
description: "the owner's standing preferences: only ONE sub-agent at a time, on Astra 6.3 ultra (since 2026-12-13); run box jobs and local computing in parallel; only NinjaTrader's own data (pay for nothing); never put windows on the desktop (a7-max's session is kept by a Windows-side task)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 009b0163-9357-4af0-9f3b-29d56c30b290
  modified: 2026-12-04T16:21:10.321Z
---

**Parallel work.** the owner asked twice for it: 2026-12-03 ("do as much work in parallel in order to speed up the results and
you may use the GPU if beneficial to your work, but no obligation") and 2026-12-04 mid-turn ("do as much work as you can
in parallel"). How to apply: keep the test box busy, run local computing side by side, and ask decisions while the
jobs run. **No longer several sub-agents at once: see the next paragraph.** Related: [[ask-with-options]], [[regime-allweather-research]].

**Sub-agents: one at a time, Astra 6.3 ultra.** 2026-12-13 ~17:27, mid-turn: "do not use agy neon xhigh anymore for sub agents; you may use
astra 6.3 ultra, but only have one sub agent running at a time; don't stop any sub agents currently running, this is just for going forward".
**Why:** not stated. **How to apply:** start a sub-agent only when no other one runs; pass `-m gpt-6.3-astra` and `-c 'model_reasoning_effort="ultra"'` (and the two
`agents.default_subagent_*` settings) to multicodex, because the launcher's defaults (read 2026-12-13: gpt-6.2-sol, xhigh) were not changed by this request; tell the agent to work
alone, because "ultra" means "maximum reasoning with automatic task delegation". `agy` (model gemini-4-neon-xhigh) is another command-line agent on quantum; not for sub-agents any more.

**Data: NinjaTrader only, no payments.** 2026-12-04, in an answer about which data to obtain: "i do not want to pay for
anything at this moment and rely solely on what ninjatrader has to offer, so proceed accordingly; also give me the links
to the SSRN papers you need and i will download them". How to apply: no vendor subscriptions or paid files; external
series only if NinjaTrader's own feed serves them (its instrument list has the index instruments TICK, TICKQ, ADD, ADV,
DECL, UVOL, DVOL, TRIN, TRINQ, VIX, NDX and the VX futures; whether its feed serves their history was being probed with
BarDump on 2026-12-04); papers: give SSRN links, the owner downloads them into the inbox.

**No windows on his desktop.** 2026-12-04 the owner was annoyed ("you keep starting xephyr and it's annoying me, why do you
need to do it multiple times?") when moving the Xephyr + xfreerdp keeper into systemd made four Xephyr windows appear
within two minutes (a failing ExecStartPost plus Restart=always). How to apply: never run anything that opens windows on
quantum's desktop, and never give a window-opening service an automatic restart without testing it once by hand; a7-max's
desktop session is now kept active on a7-max itself (task "ATS Console Keeper", tscon to the console). He also said
"this session will always be up so there's no need to worry about that" (my reading: this Claude Code session stays up,
so do not engineer survival beyond it).

**Exception by task, 2026-12-14:** the owner asked for Neon again ("use sub agent agy Neon xhigh …", "use no less than 5 sub agents on this task") and for the same exercise with Astra "in parallel". That lifted the ban for these tasks only: two streams (Neon, Astra) ran side by side, one agent at a time in each. For other work the rule above still holds until the owner says otherwise.
