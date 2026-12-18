Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own live-host tools: a Windows VPS the
owner sets up and operates by hand (agents only ever get restricted read-only SSH there), a local Linux watcher, owner hand-off
helpers, and the test-machine installer of the funded version FastFunded50K (simulated DEMO only). You are the ONE scoped review of
round I182 (owner's rule: one scoped review per change; required fixes are applied without re-review; rare-case items go to a backlog;
an item likely on the normal path that needs a choice goes to the owner first).
You MAY and SHOULD run read-only local commands in this folder (`bot/impl_livepkg`): read every file; compare `bot/` (after) with
`prev/bot/` (before) and `notes/` with `prev/notes/`; if /tmp is writable you may copy trees there and run the suites listed in
`TEST_RESULTS.txt`. Do not modify this folder; no network; no other agents; never print account names or numbers.

## What changed and why

The v45 plan (`I179_v45_plan.md` §2.7 and §5 item 10) found the live package still on v44 and the account-prefix contingency C10
stale. Round I182 (`CHANGES.md`, `TEST_RESULTS.txt`) changed 27 kit files, added `bot/install_ff/tests/test_install_ff.py` and changed
three session notes: the VPS bundle now carries v45 FINAL (`v45/FastEval50K_v45.cs`, sha256
`6f9e36e2cce77addbc51eeff5015a6a3e17f3297c174e5d79af6482f4236ba9a`) with regenerated `SHA256SUMS` and updated guides; C10 rebased (new
base/final manifest hashes, the case-2 watcher test diff regenerated against today's test file); the watcher (`live_eval.py`) gained a
cash-only fee route (fee posted as a short burst of cash components, as the DEMO provider does: four changes within about 1 ms per side,
see `R149_cal_evidence.md`), with an unknown-fee measurement mode for the first live trade; hand-off references; `install_ff.sh` now
requires the installed FastEval build to equal the NEWEST pin (V45 once set; the placeholder `UNREVIEWED_DO_NOT_INSTALL` stops); the
Saturday notes, the combined test runner and the workspace builder.

Owner decisions that bind these tools (never weaken them): separate Windows VPS host; restricted read-only SSH; numeric refusal only;
one micro first, then full size; the first live 1-micro trade only with the owner's explicit go, earliest Tuesday 22 Dec after a VPS
install in the 16:00-16:50 CT break; Order Confirmation kept ON; snapshots + local copy; the owner switches the live row off before
Wednesday 23 Dec 17:00 CT (shortened session); live fees stay unknown until measured and reconciled while stopped (never the DEMO
1.88/0.94 values); the VPS's own module identity, never the test machine's. On Friday 18 Dec 14:35 the session replaces the V45
placeholder in `install_fe/pins.env` with the final hash and installs v45 on the test machine at 16:00; if that fails v44 stays
installed and off and v45 is installed Monday (owner decision 31); the FastFunded install is Wednesday 23 Dec at the earliest.

## Review questions

1. Bundle: is `vps_bundle/` exactly the nine intended files (v45 FINAL, funded v5 unchanged, the five PowerShell scripts byte-identical
   to their source kits, `HANDOFF_LIVE.md`, `README.txt`) with a correct `SHA256SUMS`? Does any CURRENT instruction (bundle README,
   `SATURDAY_RUN.md`, `docs/*.md`, `CHECK.md`, `OPEN_FOR_SESSION.md`, hand-off guides, watcher runbook and `live.env.example`) still name
   v44 or its hash, or mis-state a hash? Historical records (`docs/orig/`, `*.before_*`, earlier `BUILD.txt` sections) must stay as
   they were.
2. C10 (`contingency_c10/APPLY.md` and its manifests, diffs and tests): are the new expected hashes exactly those of the refreshed base
   and of each applied case? Does the block still stop on every mismatch (bundle, payload, source counterparts, both test inputs, both
   patches) and never loosen a check? Is the regenerated case-2 watcher test diff limited to the account-prefix expectations?
3. Watcher cash route (`impl_livewatch/live_watch/live_eval.py`, new `cash_components` and the `evaluate` changes): can it ever accept
   as fees a cash change that is not one (an unrelated debit inside the window, a credit, a partial or duplicated burst, a burst
   attributable to another fill, a second trade)? Can it raise a false alarm on the normal path: exact `Decimal` comparisons against
   values that start as floats (`balance`, `gross`, `before`), NT timestamps with fewer than seven fraction digits or identical ticks,
   the order of the exit-side postings (fee components vs gross settlement), several micros under a verified fee? In unknown-fee mode,
   are the HOLD, recovery and open-reservation alerts preserved, is the measured fee written only on complete clean evidence, and can
   it never clear or advance anything? Any variable reused with a different meaning inside `evaluate` (a previous round broke the
   watcher that way)?
4. `install_ff.sh`: pin loading and validation (newest pin only; placeholder, empty, malformed, duplicated or `export`ed V45; legacy file
   without V45), quoting of the generated PowerShell comparison, and the unchanged step-12 fresh-folder check. Does it behave correctly
   in each Friday outcome (V45 pinned and installed; V45 pinned but the install failed so v44 is still on the machine until Monday)?
5. Notes and runbooks: does anything contradict the decisions above, mis-state the Saturday/Tuesday/Wednesday schedule, ask the owner to
   install, compile, enable or trade on Saturday, or carry DEMO fees into a live setting? `notes/run_all_suites.sh` and
   `notes/mk_ws.sh`: any regression of their existing behaviour?
6. Anything else that would block the owner's Saturday VPS setup or a Tuesday Stage 1/Stage 2 under these tools.

Write the review with file:line references. List required fixes (each small and exact, with the failing test to add) separately from
backlog items and from owner-first items. End with "RESULT: LIVE PACKAGE READY", "RESULT: LIVE PACKAGE READY AFTER FIXES" or
"RESULT: LIVE PACKAGE NOT READY".
