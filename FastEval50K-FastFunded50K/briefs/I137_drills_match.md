Context (please read first): the owner's own NinjaTrader 8 strategy and the owner's own test machine; simulated DEMO account only; no
real account or money. You change test files only, in your current folder (`bot/impl_drills_verify`); you run nothing on any machine
except offline tests with stubs. Do not start other agents. Do not use the network.

Two independent pieces exist:
- the FIXED drill kit `bot/impl_drills/drills/` (read it; do not change it): R150's twelve required fixes applied by another agent
  (I134; its notes `drills/FIXES_I134.md`, `drills/DELTA_drills.md`; the review is
  `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R150_drills.md`);
- your earlier independent acceptance suite `verify/` (130 cases, all FAIL on the reviewed copy `bot/review_drills/drills/`), and the
  session's adapted copy `verify_adapted/` (four documented adaptations marked "session 16 Dec": the non-path switches `CT` and `MODE`,
  `transport.sh`'s refusal check, the quoted restart command in the runbook, `ps_run` in `transport.sh` as the PowerShell wrapper).

Run against the fixed kit, `verify_adapted/` gives 49 PASS, 2 FAIL, 79 ERROR; most errors are "initial working bracket did not qualify":
the fixed kit's stricter qualification (R150 F8: a genuinely open, protected trade at injection, 90 seconds with the same two Working
legs and healthy advancing audits) no longer accepts your fixture's starting evidence.

Task, in `verify_adapted/` only:
1. Match the fixtures and the kit interfaces to the FIXED kit (its documented commands, evidence formats, timings and overrides) so that
   every case reaches its assertion. Never weaken, remove or invert an assertion; never accept a behaviour R150 forbids. Each
   adaptation gets a comment "session match 16 Dec" and a line in `verify_adapted/MATCH.md` (case, what changed, why it is the fixed
   kit's documented interface and not a weakening).
2. Run it against the fixed kit and against the reviewed copy (command in `verify/README.md`, with `verify_adapted` instead of `verify`;
   the box folder masked, no network). Required end state: every case passes on the fixed kit and fails on the reviewed copy.
3. For every case that still fails on the fixed kit: decide, quoting R150, whether the KIT is wrong (then give the exact smallest
   patch to the kit in `verify_adapted/KIT_FIXES.md`; do not apply it) or the case's expectation goes beyond R150 (then say so and keep
   the case, marked).
End your final message with the two result lines ("fixed kit: N PASS, N FAIL, N ERROR"; "reviewed copy: N PASS, N FAIL, N ERROR") and
"IMPLEMENTED" or "NOT COMPLETE".
