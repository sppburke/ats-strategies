Implemented the receipt and cash-path fixes in both kits and updated the operating guides for the post-v45-install swap and Sunday A4 rollover.

**All 94 tests passed**, including 41 private-evidence mutations in each suite. The expanded regression suites also failed against the unchanged implementations as expected.

The private replay produced the expected replacement values, including confirmed profit −22.38 and model and daily P&L −22.50. M4’s standalone result remains optional.

All testing was offline. The full PowerShell write tests used a synthetic account path and recomputed log digests. No machine was contacted or deployed state changed.

- [TEST_RESULTS.txt](TEST_RESULTS.txt) — exact commands and before/after totals
- [CHANGES.md](CHANGES.md) — per-file summaries and verified diffs

IMPLEMENTED