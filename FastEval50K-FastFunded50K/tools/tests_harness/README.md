# Offline test kits for the FastPass50K evening tools

Shared, account-independent: any agent can run these. Nothing here touches a7-max, NinjaTrader or an account; every case is a
synthetic file set built in a temporary or test folder. Written by an earlier agent session (15 Dec 2026), moved here from its
temporary scratch folder the same evening (`tests_harness_da2` is a compatibility link to this folder).

| Kit | Tool under test | Run | Expected (15 Dec 2026, after R125's fixes) |
|---|---|---|---|
| `rc107/harness.py` | `rehearsal/demo_reconcile2.py` (stopped reconciliation; fake NinjaTrader database, record and log in a temporary HOME) | `cd rc107 && python3 harness.py` | `cases 26, as intended 26` |
| `rc107/t113.py` | the same, record-format cases (R113 F2), new script and its pre-R113 copy | `cd rc107 && python3 t113.py` | `new: 6 of 6 as intended` (the `old:` lines show the pre-R113 copy failing, as intended) |
| `se113/gen.py` + `se113/new_cases.py` | `rehearsal/state_eval.py` (synthetic state reads for A4, A7, A8, A11, A12, B3, B5 and adverse variants) | through `tests_1216/se_conn_run.py` (it redirects gen.py's two hard-coded session paths to `tests_1216/se_cases/` and this folder, then adds the connection-history cases) | `TOTAL cases 307, as intended 307` (232 + 75) |
| `se113/rc_test.py` | `rehearsal/runs_check.py` | `python3 se113/rc_test.py ../tests_1216/se_cases ../rehearsal/runs_check.py` (after se_conn_run.py has written the fixtures) | `runs_check cases 31, as intended 31` |

The `out*.txt` files are the original runs' outputs, kept for comparison.
