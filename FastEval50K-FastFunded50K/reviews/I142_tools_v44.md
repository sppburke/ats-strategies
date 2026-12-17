Implemented the v44 tool changes in `impl_tools44`, leaving the approved originals unchanged.

- [DELTA_tools44.md](./DELTA_tools44.md) — changes, reasons and verified unified diffs.
- [TEST_RESULTS_tools44.txt](./TEST_RESULTS_tools44.txt) — regression results and reproduction instructions.

All requested offline suites passed, along with 255 connection checks and 43 installer checks. All four grammar copies are identical.

`V44=` remains intentionally empty. Step 12 retains its existing fresh-state requirement. PowerShell placement was verified through stubs, with no network or test-machine access.

IMPLEMENTED