Context (please read first): these are the owner's own operational tools for a simulated (DEMO) futures account on the owner's own
Windows machine running NinjaTrader 8.1.9.1: UI automation of the owner's NinjaTrader desktop, read-only state reads and a file-based
hold switch that the owner's own trading strategy honours. No third-party system is touched and no real money is involved.

You are correcting the FastEval50K tools in your current folder after their second independent review. Do not start other agents.
Do not use the network. Write only inside this folder. Never contact the trading machine (no ssh, `job.sh`, `run.sh` or `box_ps.sh`
against the real host); everything is tested offline with mocks. Do not modify any strategy source.

This folder is the previous round's output (`I116_report.md`, `implementation_brief_i116.md`, the first round's
`implementation_brief.md` with the owner's rules, `CHANGES.md`, `SUPERVISOR.md`, `tools/` with `install_next/`, `cal_supervisor.sh`,
`cal_check.py`, `cal_click.py`, `cal_service.py` and `RUNBOOK_cal.md`, `tests_i116/`, `tests_i111/`), with the confirmation review
`reviews/R132_tools_review.md` (RESULT: NOT READY) and the code reviews up to R131/R133. Builds: `v37/` (approved by R131 for
regressions and conditional flat tests; the installation target as staged) and `v38/` when present. The owner's rules: no human at
the machine during the calibration; never an automated Close of a position or an automated press of a confirmation dialog; never an
automated action that removes live protection from an open position; OFF, verified shutdown and stopped reconciliation before the
route ends; residual cases go to the owner with a finding.

Do this:
1. Correct every finding of R132, each as its smallest fix states, keeping the previous version of each changed file as
   `<name>.before_i118`. Decision A first: F8 and F9 (dialog-safe installation operations, exclusive evidence handling) and the
   A-route parts of F1 and F7 (fault-aware OFF, accepted run continuity, session reconciliation and advancing post-reconciliation
   audits). Then F1 completely (the shared OFF predicate enforces the complete permitted history for each route including the exact
   expected HOLD reasons and manual transitions; any exposure or ownership fault permanently vetoes automated OFF for the attempt;
   revalidation at preparation and dispatch), F2-F7 and F10-F11 (including F4: the ordinary v37 timed exit must be accepted), and
   F12: a separate procedure for an independently authorised first unattended operational rehearsal, before any real calibration.
2. Negative retests through the actual wrappers and generated jobs (not only the Python predicates): a later ownership fault, an
   intermediate database contradiction, lost protection, a regressed emergency audit, changed switch history, a guard failure and a
   changed stopped record must never authorise an OFF while exposure is possible or certify completion; R132's reproductions each
   as a test. Keep every earlier test and report any verdict that changes.
3. Note what can only be supplied on the machine (R132 Decision A item 4: the independently accepted v33 predecessor evidence from
   Wednesday's installation and flat tests, the installed reference archive, production dependencies, the independent cash and
   account evidence source) as explicit preconditions in the runbook, with the check that verifies each.
4. Update `CHANGES.md` (per finding: what changed, file and lines, the tests), `SUPERVISOR.md` and `tools/RUNBOOK_cal.md`.
End your final message with `IMPLEMENTED` or `BLOCKED: <reason>` with what you did.
