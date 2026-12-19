Context (please read first): the owner's own NinjaTrader 8 strategies FastEval50K and FastFunded50K and their offline checkers;
every account here is the owner's simulated DEMO account; every "payout", "account", "floor" and "reserve" is a variable of the
strategy's own model; no real account or money is involved.

You are applying the required fixes of the one scoped review R165 (`ref/R165_ff6.md`, RESULT: V6 READY AFTER FIXES) in your current
folder (`bot/impl_ff6fix`). Owner's rule: required fixes are applied with failing tests first and no re-review. Work alone (start no
other agents). No network. `bot/` and `prev/bot/` are exact mirrors of the deployed kits: edit only `bot/` (editable: `ord_ff`,
`install_ff`, `ord_fe`); `prev/bot/` stays the reference. References: `ref/FastFunded50K_v6.cs` (v6 candidate, sha256 2100caea...,
unchanged by this round), `ref/FastEval50K_v45.cs` (v45, installed on DEMO 18 Dec), `ref/offline-ff6/` (v6 harness, e.g.
`Burst45.cs:278-313`), `ref/I183_ff6.md`, `ref/CHANGES_ff6.md`, `I179_v45_plan.md`, `R149_cal_evidence.md`.

## 1. FastFunded: apply R165 required fixes 1-5 exactly as written there
- Fix 1 in `install_ff` (`stage_ff.sh`, `install_ff.sh`): parse complete pin declarations as data; reject malformed or duplicate V6
  assignments (both orders and a semicolon-separated variant), with the tests R165 names in `install_ff/tests/test_v6.py`.
- Fixes 2-5 in `ord_ff/state_eval.py` with the failing tests R165 names in `ord_ff/tests/` (bracket migration evidence; incomplete
  split-entry dispatch; valid combined exit settlement after a split entry; the `exit (...) waiting for unresolved account evidence`
  diagnostic). Keep every valid control R165 names.

## 2. FastEval: the same checker defects in `ord_fe` (owner decision 26 precedent: "Fix everywhere")
`ord_fe/state_eval.py` (FastEval's ordinary checker, used from Sunday 20 Dec) shares this code: for example the combined-exit rule
`elif entry_moves > 1 and rate > 0` at line 709 and the `waiting: unresolved account evidence` grammar; v45 emits the same exit-wait
diagnostic (`ref/FastEval50K_v45.cs:6456`, logged through `ExitDecision` as `exit (<reason>) ...`). For each of R165 fixes 2-5:
reproduce it against `ord_fe` with v45's evidence; where the defect exists, apply the equivalent fix with the equivalent failing tests
in `ord_fe/tests/`; where it does not, add a test proving the correct behaviour and say why. Both `ord_fe/tests/test_ord.py` and
`ord_fe/tests/test_sunmon.py` must keep passing.

## 3. Live watcher: report only
`bot/impl_livewatch/live_watch/live_eval.py` must NOT be edited (the live package is pinned by Saturday's C10 step). For each of
R165 fixes 2-5, state whether the same defect exists there, with path:line, the reproduction and the fix and tests to apply in a
later round.

## 4. Wednesday's operational gate (R165 note)
In `install_ff/RUNBOOK_ff.md` make Wednesday's A0 an explicit required step (fresh predecessor and target checks before the
FastFunded install; the retained v5 target and the legacy predecessor fallback do not satisfy Wednesday). Documentation only.

## Rules
Nothing else changes: no strategy source, no FastEval install tools, no other kit. Never reuse a variable name an enclosing scope
uses. Each new test must FAIL on `prev/bot` and pass on `bot`; every existing test keeps passing: `ord_ff/tests/test_ord.py` (152),
`ord_fe/tests/test_ord.py` (123), `ord_fe/tests/test_sunmon.py` (56), `install_ff/tests/test_install_ff.py` (9),
`install_ff/tests/test_v6.py` (4). Tests must use only paths inside the kits (no workspace-only paths).

Deliverables here: `CHANGES.md` (per fix: file:line, the reproduction, the test that failed before), `TEST_RESULTS.txt`, the
live-watcher report for section 3, and `CHANGED_FILES.sha256`. End your final message with "IMPLEMENTED" or "NOT COMPLETE".
