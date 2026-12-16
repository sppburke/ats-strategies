Context (please read first): these are the owner's own operational tools for a simulated (DEMO) futures account on the owner's own
Windows machine running NinjaTrader 8.1.9.1: UI automation of the owner's NinjaTrader desktop, read-only state reads and a file-based
hold switch that the owner's own trading strategy honours. No third-party system is touched and no real money is involved.

You are correcting the FastEval50K installation and flat-test tools in your current folder after their third independent review.
Do not start other agents. Do not use the network. Write only inside this folder. Never contact the trading machine (no ssh,
`job.sh`, `run.sh` or `box_ps.sh` against the real host); everything is tested offline with mocks. Do not modify any strategy source.

This folder is the previous round's output (`I118_report.md`, `implementation_brief_i118.md` and the earlier briefs with the owner's
rules, `CHANGES.md`, `SUPERVISOR.md`, `tools/` with `install_next/`, the flat-test route, `cal_*` and `RUNBOOK_cal.md`,
`tools/REHEARSAL.md`, `tests_i118/` and earlier tests), with the review `reviews/R134_tools_review.md` (RESULT: NOT READY) and the
code reviews up to R133/R135. Builds: `v37/`, `v38/` (approved by R133 for regressions and conditional flat tests, preferred to v37)
and `v39/` when present.

Scope of this round: **Decision A only** (the next installation and the supervised flat-account tests, no calibration). The owner
is asked separately how the automated calibration should be designed; leave the calibration-only findings (R134 sections 3.2-3.7)
and the calibration supervisor's B route unchanged, except where an A-route fix touches shared code (then keep the B route's
behaviour and tests as they are).

Do this:
1. Correct, as R134 section 7 Decision A lists them and each as its smallest fix states, keeping the previous version of each
   changed file as `<name>.before_i120`: the final OFF authorisation interval of section 3.1 as it applies to the A route (no
   automated OFF may follow a fault that arrives after the last check; recheck at the instant of dispatch and veto on any change),
   the preservation of accepted session, heartbeat, record, gate and switch evidence through stopped A, release and final
   qualification (3.8), the remaining installation UI and evidence issues (3.9-3.10), and independent staging support for v38 (and
   v39 when present): the reviewed source pin and a fresh selection, with the build chosen at staging.
2. Negative retests through the actual generated invocations and the affected wrappers for each of these, plus R134's
   reproductions that concern the A route. Keep every earlier test and report any verdict that changes.
3. Keep the machine-only preconditions of R134 Decision A item 6 (the accepted v33 predecessor evidence from Wednesday's flat tests,
   the installed 3,853-row reference archive, the reviewed production dependencies, the independent account and cash recorder) as
   explicit, checked preconditions in the runbook's section A.
4. Update `CHANGES.md` (per finding: what changed, file and lines, the tests) and the runbook's section A.
End your final message with `IMPLEMENTED` or `BLOCKED: <reason>` with what you did.
