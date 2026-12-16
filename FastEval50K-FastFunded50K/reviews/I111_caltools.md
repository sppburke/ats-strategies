Implemented the FastEval50K tooling rename, next installer, B1–B6 corrections and B7 automated supervisor. All 55 edited originals are preserved alongside their replacements.

**Offline verification passed:**
- 48 focused regression checks
- 19 mock supervisor scenarios, including deadline overruns
- 307 state-evaluator and 26 reconciliation cases using v35 evidence
- Installer staging and build-identity checks

The original fixtures produced 27 expected verdict differences under the stricter checks, documented in [CHANGES.md](CHANGES.md).

The supervisor treats OFF as potentially cancelling protection. It leaves unresolved exposure for the owner's manual route and issues findings without automatically closing positions or confirming dialogs.

**Calibration remains unapproved under R128.** No trading machine was contacted, no live service was installed, and the strategy source hash is unchanged.

- [Evening runbook](tools/RUNBOOK_cal.md)
- [Supervisor rules and recovery](SUPERVISOR.md)
- [Changes and line-by-line audit](CHANGES.md)
- [Offline test results](tests_i111/results/)

IMPLEMENTED