Updated the readiness fixtures to use synthetic Friday v45 receipts for Monday drills while preserving the v44 calibration archive. No production checks were changed.

| Offline suite | Before | After |
|---|---:|---:|
| Readiness | 106/117 | 118/118 |
| Drills | 8/8 on retry | 8/8 |
| Installation | 32/32 | 32/32 |
| Ordinary | 123/123 | 123/123 |

All 11 original failures are fixed. All 38 dual-chain negative checks rejected the intended evidence. The readiness audit confirmed zero accesses to mirrored private receipts.

The initial before-run wrapper failure passed on an unchanged rerun. Its cause remains unconfirmed.

Reports are in [CHANGES.md](./CHANGES.md) and [TEST_RESULTS.txt](./TEST_RESULTS.txt).

IMPLEMENTED