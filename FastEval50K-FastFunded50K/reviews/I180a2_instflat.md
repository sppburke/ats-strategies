Fixed both deployed-layout failures in `bot/`.

- `08_fwd/` is recursively archived with per-file hashes. Both `outclear/` jobs remain active and separately pinned.
- Step 12 restores the original strict default and output while preserving explicit retained-state verification. `impl_archive` remains unchanged.

**All 11 requested suites passed before and after**, including both PowerShell suites. No skips or sandbox failures.

| Run | Passed |
|---|---:|
| Pre-I180a | 483 |
| Patched | 508 |

Both runs also passed the separate reconciliation shell check.

[CHANGES.md](CHANGES.md) contains all seven verified diffs. [TEST_RESULTS.txt](TEST_RESULTS.txt) contains the commands, results and additional verification.

Original seeds and private evidence remain intact. The V45 pin remains intentionally invalid pending review. No network access, machine contact or deployment occurred.

IMPLEMENTED