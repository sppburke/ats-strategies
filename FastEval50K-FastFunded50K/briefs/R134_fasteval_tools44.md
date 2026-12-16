Context (please read first): these are the owner's own operational tools for a simulated (DEMO) futures account on the owner's own
Windows machine (a7-max) running NinjaTrader 8.1.9.1: UI automation of the owner's NinjaTrader desktop, read-only state reads and a
file-based hold switch that the owner's own trading strategy honours. No third-party system is touched, no real money is involved,
and this review is read-only and offline.

This is a confirmation review of the corrections to your last tools review (R132, `reviews/R132_tools_review.md`, RESULT: NOT READY;
the one before it is `reviews/R129_tools_review.md`)
of the FastEval50K tools: the renamed evening tools, the next installer `tools/install_next/`, the calibration evidence checks and
the automated calibration supervisor (`tools/cal_supervisor.sh`, `cal_check.py`, `cal_click.py`, `SUPERVISOR.md`,
`tools/RUNBOOK_cal.md`). Work read-only. Do not start other agents. Do not use the network. The correction brief is
`implementation_brief_i118.md` and the implementer's report `implementation_report_i118.md`; the earlier rounds' briefs and reports
are `implementation_brief_i116.md`, `I116_report.md`, `implementation_brief.md` and `I111_report.md`. Every changed file is beside its
previous version (`*.before_i118`, earlier `*.before_i116`); `CHANGES.md` lists every change with its tests and every changed verdict;
the tests are `tests_i118/` (results in `tests_i118/results/`, including `verdict_changes.txt`) with the earlier `tests_i116/`,
`tests_i111/`, `tests_1216/` and `harness/`. The new rehearsal procedure is `tools/REHEARSAL.md`. Builds: `v37/` (the staged installation target) and
`v38/` (FastEval50K v38, approved by R133 for regressions and conditional flat tests and preferred to v37 for the next
installation; calibration still withheld by R133). The code reviews are in `reviews/` up to R133.

The owner's rules for these tools (verbatim where quoted): the calibration backstop "Automate it, no one needed": no human at the
machine during the calibration; never an automated Close of a position and never an automated press of a confirmation dialog;
never an automated action that removes live protection from an open position; OFF, verified shutdown and stopped reconciliation
before the route ends; any residual case goes to the owner with a finding. R123 B7 and R128 section 1.4 (the old and new classes
take separate instance locks) apply as before.

Do this:
1. For every R132 finding (F1-F12, the Decision A requirements and the rehearsal procedure): corrected, partly, or not? Reproduce
   your earlier adverse cases against the corrected code, above all F1 (OFF after the strategy's own exposure faults), F2 (a regressed
   emergency audit) and F4 (the ordinary timed exit), and R129's S1 and S2 again.
2. Defects introduced or still present that can change an installation, flat-test or calibration outcome, certify a wrong state,
   produce an OFF while exposure is possible, press a dialog or close a position automatically, or remove live protection: each
   with severity, file and line, scenario and the smallest fix. Are the changed verdicts in CHANGES.md correct?
3. Decisions: are these tools acceptable (a) for the next installation of FastEval50K (v37 as staged, or v38) and its flat-account tests,
   and (b) for the automated calibration with an approved build (including an unattended rehearsal before the first real one)?
   Answer each separately; if not, exactly what must change first.
End with "RESULT: TOOLS READY", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
