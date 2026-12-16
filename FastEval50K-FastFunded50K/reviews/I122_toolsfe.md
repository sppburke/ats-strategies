Prepared `install_fe/` and `rehearsal_fe/` with 41 files, preserving the approved operating sequence and old-class evidence.

- [Runbook](rehearsal_fe/RUNBOOK_fe.md) and [flat-test checklist](rehearsal_fe/FLAT_fe_checklist.md)
- [DELTA.md](DELTA.md) with the dependency inventory, all 150 annotated hunks, and complete normalization output
- [Offline test results](offline_results.txt)

All six headline suites matched their approved counts **391/391**. The six additional switch cases passed. All shell syntax and Python compilation checks passed.

`V40` remains intentionally empty pending review. Three helpers omitted from `approved/` use their existing controller originals, with the log counter mechanically renamed. The approved reconciliation has no new-order strategy-name comparison, so its predicate remains unchanged. PowerShell placement tests used mocks. Native Windows execution remains unverified.

Everything was completed offline within `impl_toolsfe`, without other agents.

IMPLEMENTED