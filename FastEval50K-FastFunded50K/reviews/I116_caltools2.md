Implemented the R129 corrections across the installer, flat-account checklist, reconciliation checks and calibration supervisor.

- Preserved all 33 changed originals as `.before_i116`.
- Added build selection pinned at staging, with v37 preferred under R131.
- Passed all 39 offline supervisor scenarios, including clock faults, actual process termination, conflicting exposure and uncertain queued jobs.
- Retained earlier tests and documented every changed verdict in [CHANGES.md](CHANGES.md).
- Updated [SUPERVISOR.md](SUPERVISOR.md) and the [runbook](tools/RUNBOOK_cal.md).

The complete offline suite is available through `bash tests_i116/offline.sh`.

**Calibration remains unapproved.** Actual Windows behavior, operational timing and independent predecessor evidence still require qualification. No strategy source was modified, and no network or trading-machine access occurred.

IMPLEMENTED