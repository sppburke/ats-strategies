Context (please read first): these are the owner's own operational tools for a simulated (DEMO) futures account on the owner's own
Windows machine (a7-max) running NinjaTrader 8.1.9.1: UI automation of the owner's NinjaTrader desktop, read-only state reads and a
file-based hold switch that the owner's own trading strategy honours. No third-party system is touched, no real money is involved,
and this review is read-only and offline.

This is a confirmation review, scoped to **Decision A only**: the next installation of FastEval50K and its supervised flat-account
tests (no calibration). Your last tools review is R134 (`reviews/R134_tools_review.md`, RESULT: NOT READY), with R132 and R129 before
it. This round corrected R134's Decision A items: section 3.1 as it applies to the flat-test route, 3.8, 3.9, 3.10, and independent
staging for v38 and v39. The calibration-only items (R134 sections 3.2-3.7) and the calibration supervisor's B route were left
unchanged on purpose: the owner is being asked how the automated calibration should be designed. Work read-only. Do not start other
agents. Do not use the network.

Files: the correction brief `implementation_brief_i120.md` and report `implementation_report_i120.md` (earlier rounds' briefs and
reports beside them), `CHANGES.md` (every change with its tests and every changed verdict), the tools under `tools/` (each changed
file beside its previous version `*.before_i120`, earlier `*.before_i118`, `*.before_i116`, `*.before_i111`), the next installer
`tools/install_next/`, the runbook `tools/RUNBOOK_cal.md` (section A: installation and flat tests, with the machine-only
preconditions), the tests `tests_i120/` with the earlier `tests_i118/`, `tests_i116/`, `tests_i111/`, `tests_1216/` and `harness/`, and
the builds `v37/`, `v38/`, `v39/` (v39 approved by R135 for regressions and conditional flat tests and preferred to v38 for the next
installation; the code reviews up to R135 are in `reviews/`). Note the report's design change: the flat-test OFF steps A8 and A12
now default to a supervised OFF by the owner, because a fully safe automated OFF would need an interlock in the strategy.

Do this:
1. For each Decision A item of R134 section 7 (3.1 for the A route, 3.8, 3.9, 3.10, the v38/v39 staging pin and fresh selection,
   the machine-only preconditions of item 6): corrected, partly, or not? Reproduce your earlier adverse cases that concern the A
   route against the corrected code.
2. Defects introduced or still present that can change the installation or flat-test outcome, certify a wrong state, select the
   wrong build or module, address an unintended window or dialog, or produce an OFF while exposure is possible: each with
   severity, file and line, scenario and the smallest fix. Is the supervised owner OFF at A8 and A12 correctly specified and safe
   (who does what, what the tools verify before and after)?
3. Decision A: are these tools acceptable for the next installation of FastEval50K (v39 as staged, or v38) and its supervised
   flat-account tests, given the machine-only preconditions are met on the day? If not, exactly what must change first.
End with "RESULT: TOOLS READY FOR DECISION A", "RESULT: READY AFTER FIXES" (list them) or "RESULT: NOT READY".
