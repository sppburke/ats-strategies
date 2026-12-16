Context (please read first): the owner's own NinjaTrader 8 strategy and the owner's own test machine; simulated DEMO account only; no
real account or money. You write tests only, in your current folder (`bot/impl_drills_verify`); you run nothing on any machine except
offline tests with stubs. Do not start other agents. Do not use the network.

The drill kit (the owner's "All drills": connection cut + NinjaTrader restart during DEMO trades, paper/forward charts closed and
restored) was reviewed in `/mnt/data/ats-strategies-backtests/2026-12-08-per-future/reports/R150_drills.md`: NOT READY, required fixes
F1-F12. Another agent is applying those fixes right now in `bot/impl_drills/drills/` (do not read or depend on its work in progress).
The reviewed copy is `bot/review_drills/drills/` (with `bot/review_drills/approved/`, `ref/`, `reviews/`). Your job is an INDEPENDENT
acceptance suite that the session will run against the fixed kit, so that the fixes are confirmed by tests the implementer did not write.

Build `verify/` with one runner `verify/run.sh <path to a drills/ folder>`:
1. Isolation first (R150 F1): the runner refuses to start unless it runs without network access and with every box path redirected to
   stubs; it sets every `DRILL_TEST_*` override the kit's scripts read (find them all in the reviewed copy) and fails any case that
   would reach `/mnt/data/orderflox-research/box/a7`, `ssh` or the real guard. It must never call the real box helpers.
2. One case for each row of R150 section 1's second table ("Additional case" / "Actual result": e.g. a disconnect that clicks and then
   times out must still end with the connection restored; `nt_recover_drill.sh` without recorded consent must not start NinjaTrader;
   an unknown or dangerous dialog text must not be answered Yes; a fault while ARMED without an entry is not accepted; ... POST with $55
   reported commission and $1.88 inferred charges is not RECONCILED), asserting the behaviour R150 requires, not the delivered one.
3. One or more cases for each of F1-F12's stated requirements (read each fix's text), named `F<n>_<short>`.
4. Run it against the reviewed copy: every adverse case must FAIL there (record the list); write `verify/EXPECTED_ON_REVIEWED.txt` with
   each case and its result on the reviewed copy. A case that passes on the reviewed copy is wrong or not adverse: fix or drop it, and
   say so.
5. `verify/README.md`: how to run it (`bwrap --unshare-net` with the box folder masked, as the session runs it), what each case proves,
   and which interfaces of the kit each case relies on (so that a fixed kit with a changed interface can be matched quickly).
End your final message with "IMPLEMENTED" or "NOT COMPLETE" (and exactly what is missing).
