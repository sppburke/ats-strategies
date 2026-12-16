Context (please read first): the owner's own NinjaTrader 8 strategy FastEval50K and the owner's own test machine; simulated DEMO
account only; no real account or money. You change copies of the owner's test tools in your current folder (`bot/impl_tools44`) and
run offline tests with stubs only; you run nothing on any machine. Do not start other agents. Do not use the network.

Another agent is building FastEval50K v44 = v43 + go-live item C4 (`bot/impl_livehost/../review_golive/GOLIVE.md` C4; brief
`/mnt/data/ats-strategies-backtests/2026-12-08-per-future/prompts/I141_fasteval_v44.md`): the documented startup connection pair
`Status=Connecting, PriceStatus=Connecting` with the live services Connected/Connected is deferred and cleared at the first check on
EVERY start (ordinary and scheduled drill), not only on empty-schedule DrillOnly starts; all log texts stay as in v43. Tonight's first
start of v43 on the test machine logged that pair (deferred, then cleared).

Make the tools match, smallest changes only, each listed in `DELTA_tools44.md` with its reason (copies of the approved tools are in
`bot/rehearsal_fe/`, `bot/cal_fe/`, `bot/ord_fe/`, `bot/ord_ff/`, `bot/drills/`, `bot/install_fe/`, `bot/install_ff/`; copy what
you change into this folder under the same relative paths and change only those copies):
1. `log_grammar.py` `conn_problems(lines, scheduled=...)` in every copy that has it: accept the documented deferral on a scheduled run
   exactly as on an unscheduled one (the same pair, cleared once, live services Connected/Connected); everything else it rejects stays
   rejected. Check every caller (`state_eval.py`, `cal_eval.py`, `diag_conn.py`, the ordinary and drill evaluators) for any other
   place that refuses a deferred-and-cleared startup pair on scheduled or ordinary runs, and align it the same way.
2. The upgrade install: `install_fe/install_fe.sh` step 4 refuses an existing `FastEval50K.cs` that is not NEW (it was built for the
   first installation). Allow exactly one more case: the installed file equals a pinned earlier build from `install_fe/pins.env`
   (V43, V41, V40); then replace it with NEW, keeping the existing checks of `FastPass50K.cs` and the compile, DLL and module checks;
   record the replaced file's hash.
3. `install_fe/stage_fe.sh`: a `v44` arm (pin `V44` from `pins.env`, review folder `review_live41`, as the v43 arm) and an empty
   `V44=` line in `pins.env`.
4. `install_ff/install_ff.sh`: accept a pinned `V44` as the installed FastEval50K predecessor, as V43 today.
5. Tests: for each change, cases that fail on the approved copy and pass on yours (in particular: a scheduled start with the cleared
   pair passes, an uncleared or renewed deferral or a non-Connected live service still fails; the upgrade install accepts exactly
   V43/V41/V40 predecessors and refuses any other file; v43/v41/v40 staging unchanged); rerun the approved suites you touch (the
   calibration, ordinary, drill and installer test suites), all passing, with the box helpers unavailable.
Box and privacy rules (unchanged): masked box output, never account names or numbers, never NinjaTrader log lines, guard windows,
`# timeout=N` on line 1 of every box job, never `pkill -f` a pattern in your own command line; tools never switch anything off.
Deliver the changed copies, `DELTA_tools44.md` (with unified diffs) and the test results. End your final message with "IMPLEMENTED"
or "NOT COMPLETE".
