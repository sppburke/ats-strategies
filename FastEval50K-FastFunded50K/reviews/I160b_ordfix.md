Implemented the requested v44 handoff, independent ORD history export, Thursday receipts and readiness fixes.

| Offline suite | Unchanged copy | Updated copy |
|---|---:|---:|
| Ordinary | 36/42 | 42/42 |
| Readiness | 25/31 | 31/31 |
| **Total** | **61/73** | **73/73** |

All 12 new regressions failed before the fixes and passed afterward. All existing tests passed.

- [TEST_RESULTS.txt](./TEST_RESULTS.txt) contains exact commands and totals.
- [FIXES_MONDAY.md](./FIXES_MONDAY.md) contains ten verified unified diffs.

The D1 export uses the independently verified `$ONE/manual_ids.json` input documented in the runbook. The installed holiday template remains an operational verification step.

All work stayed offline within the requested folder. No network, other agents, machine operations or drill-kit edits.

IMPLEMENTED