Implemented decision 26 across all six checkers. Temporary entry and FPX return IDs now require a unique name, a later matching final order ID, and consistent evidence. CAL arithmetic remains gated on every identity check.

**All 175 new regression cases passed.** Of those, 152 failed against the unchanged checkers. No previously passing case regressed.

All 24 requested suite runs were executed. Two Thursday suites passed on supplemental runs with the missing local fixtures restored in disposable copies. Livewatch’s wrapper remained blocked by the sandbox’s `/tmp/.git` guard, and the unsandboxed approval request failed. All 32 new livewatch cases passed directly through the evaluator.

I treated differing all-numeric IDs as mismatches, including 32-digit values.

- [CHANGES.md](CHANGES.md) — per-file summaries and verified unified diffs
- [TEST_RESULTS.txt](TEST_RESULTS.txt) — exact commands, totals, regression results and sandbox limitations

IMPLEMENTED