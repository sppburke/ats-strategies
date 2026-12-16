Context (please read first): these are the owner's own operational tools for a simulated (DEMO) futures account on the owner's own
Windows machine running NinjaTrader 8.1.9.1: UI automation of the owner's NinjaTrader desktop, read-only state reads and a file-based
hold switch that the owner's own trading strategy honours. No third-party system is touched and no real money is involved.

You are correcting the FastEval50K tools in your current folder after their independent review. Do not start other agents. Do not
use the network. Write only inside this folder. Never contact the trading machine (no ssh, `job.sh`, `run.sh` or `box_ps.sh` against
the real host); everything is tested offline with mocks. Do not modify any strategy source.

This folder is the previous round's output (`I111_report.md`, `CHANGES.md`, `SUPERVISOR.md`, `tools/` with `install_next/`,
`cal_supervisor.sh`, `cal_check.py`, `cal_click.py` and `RUNBOOK_cal.md`, `tests_i111/`), with the review `reviews/R129_tools_review.md`
(RESULT: NOT READY) and the code reviews `reviews/R122`...`R130`/`R131` (when present). The builds: `v35/` (reviewed for the tools last
round), `v36/` (FastEval50K v36, namespace FastEval, approved by R130 for regressions and flat tests and preferred for the next
installation) and `v37/` when present. The owner's rules for these tools are in the previous brief (`implementation_brief.md` if
present, else `I111_report.md` and `SUPERVISOR.md`): no human at the machine during the calibration; never an automated Close of a
position or an automated press of a confirmation dialog; never an automated action that removes live protection from an open
position; OFF, verified shutdown and stopped reconciliation before the route ends; residual cases go to the owner with a finding.

Do this:
1. Correct every finding of R129, each as its "smallest fix" states, keeping the previous version of each changed file as
   `<name>.before_i116`: the installer findings I1-I4 and the other Decision A requirements (executable A-checklist commands,
   explicit cash-event evidence, safe enable-failure handling, the correct installation-abort procedure, the configuration-job
   dialog risk); the remaining B3/B4 chronology and B5 protective-callback evidence defects; the supervisor findings S1 (CRITICAL:
   one shared OFF predicate that vetoes any outstanding signed exposure, unmatched fill, pending execution, contradictory terminal
   observation, missing return or unresolved order, matched across the strategy, the account view and a fresh database read and
   repeated at dispatch) through S9; the deadline and timing corrections of sections 5-6; and the two housekeeping items of
   section 1. Make the build a parameter pinned at staging (the next installation will be v36, or v37 if it is approved for
   installation first); do not hard-code v35.
2. Add the negative retests R129 section 7 asks for: conflicting signed exposure, a stale R2 shutdown, unverified submissions,
   expired workers, an interrupted service, a failed transport and uncertain queued jobs must never produce an OFF while exposure
   is possible or a completed recovery verdict; run the supervisor mocks with an adversarial clock (backward jump, stall) and with
   real termination of the service process between steps. Keep every earlier test and report any verdict that changes.
3. Update `CHANGES.md` (per finding: what changed, file and lines, the tests), `SUPERVISOR.md` and `tools/RUNBOOK_cal.md`.
End your final message with `IMPLEMENTED` or `BLOCKED: <reason>` with what you did.
