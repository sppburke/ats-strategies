Context (please read first): these are the owner's own operational tools for a simulated (DEMO) futures account on the owner's own
Windows machine (a7-max) running NinjaTrader 8.1.9.1: UI automation of the owner's NinjaTrader desktop, read-only state reads, and a
file-based hold switch that the owner's own trading strategy honours. No third-party system is touched, no real money is involved,
and this review is read-only and offline.

This is your review of the calibration tools and the renamed evening tools of the strategy FastEval50K (until v34 named FastPass50K),
after your earlier tools reviews (`reviews/R121`, `R123` with the calibration findings B1-B7 in its section 5, `R125`, `R127`) and
the code reviews (`reviews/R122` ... `R128`; v36 and its review R130 are in progress). Work read-only. Do not start other agents. Do
not use the network. The implementation brief is `implementation_brief.md`, the implementer's report `implementation_report.md`,
the changes and line-by-line audit `CHANGES.md`, the supervisor design `SUPERVISOR.md`, the tools under `tools/` (each changed
original beside it as `*.before_i111`), the next installer `tools/install_next/`, the evening runbook `tools/RUNBOOK_cal.md`, the
tests `tests_i111/` (results in `tests_i111/results/`, the offline runner `tests_i111/offline.sh`), the build the tools target
`v35/` (FastEval50K v35 with its literal audit; v36 notes are added under `v36/` if available), the earlier tests and kits
(`tests_1216/`, `harness/`), and the 15 Dec state reads (`evidence/`).

The owner's decisions that bind these tools (verbatim where quoted): the calibration backstop "Automate it, no one needed": no human
at the machine during the calibration; a reviewed automated path replaces runbook B2's operator; never an automated Close of a
position and never an automated press of a confirmation dialog; any residual position is left for the owner's own manual route and
the owner is told; the calibration runs on "the first ready evening" once the build, these tools and the automated path are all
approved and that build's flat tests have passed. The rename to FastEval50K takes effect with the next installed build "together
with all tools, runbooks and notes". R123 B7: "Establish an independent clock-driven abort path and require OFF, verified shutdown
and stopped reconciliation unconditionally. For this calibration, remove the automated residual Close fallback and retain the
supervised owner-only route." R128 section 1.4: the old and new classes take separate instance locks, so every old FastPass50K
instance must be stopped before the first FastEval50K start.

Do this:
1. The rename of the tools: complete and correct against v35's literals (state folder, strategy name in the UI and the Analyzer
   queues and picker, build-label and Output patterns, paths in the PowerShell scripts, the reconciliation)? Anything still bound
   to the old name that matters on the next evening, with file and line.
2. The next installer `tools/install_next/`: does it place FastEval50K safely (old row removed and old instance stopped first, old
   file archived out of NinjaTrader's strategy folder, nothing deleted, compile, loaded build and module identity, the evaluation
   regressions against the archive, the new state folder empty before the first start)? Defects with scenario and smallest fix.
3. B1-B6: corrected, partly, or not, each against R123's reproduced scenario; are the 27 changed verdicts of the earlier fixtures
   (CHANGES.md) all correct consequences of the stricter checks?
4. B7 and the supervisor: does `tools/cal_supervisor.sh` with `cal_check.py` and `cal_click.py` meet R123 B7 and the owner's rules
   above (clock-driven protective request independent of the desktop queue; no automated Close or dialog press; no automated
   action that removes live protection from an open position; OFF, verified shutdown and stopped reconciliation before the route
   ends; residual cases left to the owner with a finding)? Check every deadline and abort trigger in SUPERVISOR.md against the code,
   the timing arithmetic, the behaviour on a hung desktop job, a failed or blocked transport, a clock jump, a stop signal and a
   service restart, and the admission checks (approval receipt, guard, predecessor, inventory). Defects with severity, file and
   line, scenario and the smallest fix.
5. The runbook `tools/RUNBOOK_cal.md`: complete and consistent with the tools for installation, flat tests and calibration?
6. Decisions: are these tools acceptable (a) for the next installation of FastEval50K and its flat-account tests, and (b) for the
   automated calibration with an approved build? Answer each separately; if not, exactly what must change first.
End with "RESULT: TOOLS READY", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
