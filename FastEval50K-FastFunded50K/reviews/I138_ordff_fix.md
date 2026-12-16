Applied all six R151 fixes exactly and verified both runtime patches byte for byte.

- **518/518 offline tests passed** — 64 ordinary and 454 approved.
- All 14 new regression tests and two adjusted tests failed on the reviewed copy as expected.
- All 14 Python files compiled, and all six shell scripts passed syntax checks.
- Updated `RUNBOOK_ord_ff.md`, `DELTA_ordff.md` and `FIXES_I138.md`.

Production box helpers were inaccessible during testing. The approved base and reviewed copy remain unchanged. No network or live desktop operations occurred.

Supervised DEMO qualification remains outstanding, as specified in R151.

IMPLEMENTED