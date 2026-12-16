Context (please read first): these are the owner's own operational tools for a simulated (DEMO) futures account on the owner's own
Windows machine (a7-max) running NinjaTrader 8.1.9.1: UI automation of the owner's NinjaTrader desktop, read-only state reads and a
file-based hold switch that the owner's own trading strategy honours. No third-party system is touched, no real money is involved,
and this review is read-only and offline.

This is a confirmation review of the corrections to your last tools review (R129, `reviews/R129_tools_review.md`, RESULT: NOT READY)
of the FastEval50K tools: the renamed evening tools, the next installer `tools/install_next/`, the calibration evidence checks and
the automated calibration supervisor (`tools/cal_supervisor.sh`, `cal_check.py`, `cal_click.py`, `SUPERVISOR.md`,
`tools/RUNBOOK_cal.md`). Work read-only. Do not start other agents. Do not use the network. The correction brief is
`implementation_brief_i116.md` and the implementer's report `implementation_report_i116.md`; the previous round's brief and report
are `implementation_brief.md` and `I111_report.md`. Every changed file is beside its previous version (`*.before_i116`); `CHANGES.md`
lists every change with its tests and every changed verdict; the tests are `tests_i116/` (runner `tests_i116/offline.sh`, results in
`tests_i116/results/`) with the earlier `tests_i111/`, `tests_1216/` and `harness/`. Builds: `v35/`, `v36/` and `v37/` (FastEval50K
v37, approved by R131 for regressions and conditional flat tests and preferred for the next installation; calibration still
withheld by R131). The code reviews are in `reviews/` up to R131.

The owner's rules for these tools (verbatim where quoted): the calibration backstop "Automate it, no one needed": no human at the
machine during the calibration; never an automated Close of a position and never an automated press of a confirmation dialog;
never an automated action that removes live protection from an open position; OFF, verified shutdown and stopped reconciliation
before the route ends; any residual case goes to the owner with a finding. R123 B7 and R128 section 1.4 (the old and new classes
take separate instance locks) apply as before.

Do this:
1. For every R129 finding (installer I1-I4 and the other Decision A requirements; B3/B4 chronology; B5 protective callbacks;
   supervisor S1-S9; the deadline and timing items of sections 5-6; the runbook; the two housekeeping items of section 1):
   corrected, partly, or not? Reproduce your earlier adverse cases against the corrected code, above all S1 (OFF despite evidence of
   an open position) and S2 (emergency completion using R2's old stop).
2. Defects introduced or still present that can change an installation, flat-test or calibration outcome, certify a wrong state,
   produce an OFF while exposure is possible, press a dialog or close a position automatically, or remove live protection: each
   with severity, file and line, scenario and the smallest fix. Are the changed verdicts in CHANGES.md correct?
3. Decisions: are these tools acceptable (a) for the next installation of FastEval50K (v37 as staged) and its flat-account tests,
   and (b) for the automated calibration with an approved build (including an unattended rehearsal before the first real one)?
   Answer each separately; if not, exactly what must change first.
End with "RESULT: TOOLS READY", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
