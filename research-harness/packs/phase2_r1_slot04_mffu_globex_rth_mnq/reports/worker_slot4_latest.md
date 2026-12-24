**Phase 2 Slot 4 is ready for host reservation. All 16 synthetic tests passed (100%).**

The strategy follows gradual MNQ trends across four regional trading windows, requiring confirmation after excluding the largest favorable five-minute movement. It uses two monotonic parameters and four arms.

| Verification | Result |
|---|---|
| Causality and additive shift invariance | PASS |
| Whole-tick stops, early closes and SafetyFlat | PASS |
| Funded news blackout and uncapped payouts | PASS |
| Synthetic bridge against MFFU v3 and `no_trade` | PASS |
| Canonical reservation JSON | PASS |

**Synthetic power is weak at moderate drift.** Only 1/399 draws cleared both cash comparisons across both eras using 21-session blocks, and 0/399 using 63-session blocks. The second simulated history and slippage stress produced zero successes.

The pack contains `HYPOTHESIS.md`, `strategy.py`, `run_study.py` and `test_synthetic.py`.

**Runner:** `research-harness/packs/phase2_r1_slot04_mffu_globex_rth_mnq/run_study.py`

The reservation uses `B=2000`, a $1,500 annual advantage threshold, 10% maximum ruin probability and $4,500 maximum worst-5% outlay.

No real-bar study was executed because the host reservation is absent. Both holdouts and the pack ledger remain untouched.

**PROVISIONAL_INCOMPLETE_NEWS** blocks actionable promotion regardless of statistical outcome.