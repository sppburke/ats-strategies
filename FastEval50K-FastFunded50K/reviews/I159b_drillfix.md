All four requested fixes are implemented in `impl_drillfix/drills`.

| Offline verification | Unchanged kit | Fixed kit |
|---|---:|---:|
| Suites passed | 4/8 | 8/8 |
| New regressions passed | 0/19 | 19/19 |
| Total checks passed | 331/350 | 352/352 |

All 13 unified diffs reproduced the edited kit byte for byte.

- [TEST_RESULTS.txt](./TEST_RESULTS.txt) contains exact commands, totals and individual before-and-after results.
- [FIXES_MONDAY.md](./FIXES_MONDAY.md) contains one unified diff per changed file.

The runbook documents the signed B8 `COST` input and the owner-only `owner_extra_hold.ok` authorization. No operational authorization was created.

All work remained offline in the working folder. The deployed kit was untouched.

IMPLEMENTED