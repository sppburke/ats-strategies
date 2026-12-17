Updated the Monday DEMO runbook, decision table, drill scripts, and tests for session-only supervision, standing restart consent, exposure resolution, guarded switch-off, and the extra-HOLD exception.

**All eight offline suites passed before and after.**

| | Before | After |
|---|---:|---:|
| Checks and cases passed | 352/352 | 369/369 |

- [TEST_RESULTS.txt](TEST_RESULTS.txt) contains exact commands and totals.
- [CHANGES.md](CHANGES.md) contains explanations and 16 verified unified diffs.

The existing recovery startup is assumed to handle login because the referenced December 11 helper was absent from the offline copy. Remaining login prompts now trigger an immediate STOP. Existing credential restrictions remain intact.

Reference files are unchanged. No network or live machine access occurred.

IMPLEMENTED