Applied all four R154 fixes and added 30 regression tests.

| Offline suite | Passed | Failed |
|---|---:|---:|
| Reviewed copy | 22 | 30 |
| Fixed copy | 52 | 0 |

All 22 original tests remain unchanged and passing. The encoded mover is **7,768 characters**, below the 8,100 limit. Bash syntax and ShellCheck passed.

[FIXES_R154.md](FIXES_R154.md) contains the three verified unified diffs, regression coverage, and both test runs.

Testing used local stubs with simulated Windows hidden-file visibility. No network or remote machine was used.

IMPLEMENTED