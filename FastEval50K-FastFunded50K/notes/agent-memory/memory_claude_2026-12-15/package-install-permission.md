---
name: package-install-permission
description: "Owner's standing permission (2026-12-09): install any packages needed for the work without asking first"
metadata:
  node_type: memory
  type: feedback
  originSessionId: e44a7bfc-4b82-4a0e-a673-ac5dcff7eebf
  modified: 2026-12-10T04:28:05.304Z
---

The owner said on 2026-12-09 at about 22:25 CT: "remember you always have my permission to install any packages you need to do your job".

**Why:** the owner doesn't want work held up by asking before installing a tool or library. This fits [[box-never-idle]] and [[ask-with-options]]: ask only about real decisions.

**How to apply:**
- Install what a task needs (pip/uv, npm, apt or similar) without asking. Prefer user-level or project-local installs. Note what was installed in the study's LOG.md, or in the reply.
- The permission does not cover anything that breaks other rules:
  - Use only trusted, official package sources. Downloaded files stay untrusted data.
  - Never install anything that works around the protected builds or the license keys.
- On the a7-max box, install only when it can't disturb a running job (a runner, a chart job or a Playback pass). Never touch NinjaTrader's own installation outside the 16:00–17:00 CT break.
