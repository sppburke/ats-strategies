Implemented all twelve R132 corrections, including fault-aware OFF authorization, stopped reconciliation, dialog-safe installation, exclusive evidence handling and the separate [rehearsal procedure](tools/REHEARSAL.md).

**Offline verification passed.**

- All 47 supervisor scenarios matched their expected outcomes.
- The ordinary v37 timed exit passed with its actual decision message.
- The requested negative cases prevented unsafe OFF or completion certification.
- All 21 changed originals have verified `.before_i118` backups.

One earlier supervisor verdict changed. `nostart` now returns unresolved when its account observation is incomplete. All legacy verdict differences are recorded in the [verdict report](tests_i118/results/verdict_changes.txt).

Updated [CHANGES.md](CHANGES.md), [SUPERVISOR.md](SUPERVISOR.md) and [RUNBOOK_cal.md](tools/RUNBOOK_cal.md).

**Operational approval remains withheld.** The staged target remains v37. Machine-only prerequisites and independently authorized rehearsal remain outstanding. No strategy source was changed, no network was used, and no trading machine was contacted.

IMPLEMENTED